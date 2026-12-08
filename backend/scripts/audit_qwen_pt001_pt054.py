
import sys
import csv
import json
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.ollama_client import OllamaClient
from nlp.knowledge_response_generator import KnowledgeResponseGenerator

# Gunakan pertanyaan dan retrieval dari audit sebelumnya.
from audit_pt001_pt054 import (
    make_question,
    normalize_id,
    run_search,
)


def json_value(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


def classify_result(result):
    if result.get("fallback_used"):
        return "FALLBACK"

    if result.get("source") == "QWEN":
        return "QWEN"

    if result.get("source") == "DETERMINISTIC":
        return "DETERMINISTIC"

    return "OTHER"


def main():
    print("\n========== INISIALISASI ==========")

    kb = PartuturanKnowledgeBase()
    all_docs = kb.get_all_knowledge()

    expected_ids = {
        f"knowledge:PT{i:03d}"
        for i in range(1, 55)
    }

    actual_ids = {
        normalize_id(doc.get("id"))
        for doc in all_docs
    }

    missing_ids = sorted(expected_ids - actual_ids)

    if missing_ids:
        raise RuntimeError(
            f"Dokumen tidak lengkap: {missing_ids}"
        )

    docs = [
        doc
        for doc in all_docs
        if normalize_id(doc.get("id")) in expected_ids
    ]

    docs.sort(
        key=lambda doc: int(
            normalize_id(doc["id"]).split("PT")[-1]
        )
    )

    client = OllamaClient(timeout=180)
    health = client.health_check()

    print("Server          :", health["server"])
    print("Model           :", health["model"])
    print("Model tersedia  :", health["model_available"])
    print("Jumlah dokumen  :", len(docs))

    if not health["model_available"]:
        raise RuntimeError(
            "Model Qwen tidak tersedia. Audit dibatalkan."
        )

    generator = KnowledgeResponseGenerator(client)

    report_dir = PROJECT_ROOT / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = report_dir / "audit_qwen_pt001_pt054.csv"

    fields = [
        "target_id",
        "question",
        "status",
        "success",
        "source",
        "model",
        "fallback_used",
        "retrieved_ids",
        "used_knowledge_ids",
        "context_count",
        "context_sufficient",
        "validation_valid",
        "validation_reason",
        "validation_detail",
        "answer",
        "ollama_metadata",
        "duration_seconds",
        "exception",
    ]

    summary = {
        "QWEN": 0,
        "DETERMINISTIC": 0,
        "FALLBACK": 0,
        "OTHER": 0,
        "FAILED": 0,
    }

    print("\n========== MULAI AUDIT QWEN ==========")
    print("Laporan:", report_path)

    with report_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
        )

        writer.writeheader()
        file.flush()

        for index, doc in enumerate(docs, start=1):

            target_id = normalize_id(doc.get("id"))
            question = make_question(doc)

            print(
                f"\n[{index}/{len(docs)}] "
                f"{target_id}"
            )

            started = time.perf_counter()

            try:
                retrieved = run_search(
                    kb,
                    question,
                    limit=5,
                )

                retrieved_ids = [
                    normalize_id(item.get("id"))
                    for item in retrieved
                ]

                result = generator.generate(
                    question=question,
                    knowledge_results=retrieved,
                )

                duration = round(
                    time.perf_counter() - started,
                    2,
                )

                status = classify_result(result)
                summary[status] += 1

                validation = result.get("validation") or {}

                row = {
                    "target_id": target_id,
                    "question": question,
                    "status": status,
                    "success": result.get("success"),
                    "source": result.get("source"),
                    "model": result.get("model"),
                    "fallback_used": result.get("fallback_used"),
                    "retrieved_ids": json_value(retrieved_ids),
                    "used_knowledge_ids": json_value(
                        result.get("used_knowledge_ids", [])
                    ),
                    "context_count": result.get("context_count"),
                    "context_sufficient": result.get(
                        "context_sufficient"
                    ),
                    "validation_valid": validation.get("valid"),
                    "validation_reason": validation.get("reason"),
                    "validation_detail": json_value(validation),
                    "answer": result.get("answer", ""),
                    "ollama_metadata": json_value(
                        result.get("ollama_metadata")
                    ),
                    "duration_seconds": duration,
                    "exception": "",
                }

                print("Status      :", status)
                print("Source      :", result.get("source"))
                print("Fallback    :", result.get("fallback_used"))
                print("Validasi    :", validation.get("valid"))
                print("Durasi      :", duration, "detik")

            except Exception as exc:
                duration = round(
                    time.perf_counter() - started,
                    2,
                )

                summary["FAILED"] += 1

                row = {
                    "target_id": target_id,
                    "question": question,
                    "status": "FAILED",
                    "success": False,
                    "source": None,
                    "model": None,
                    "fallback_used": None,
                    "retrieved_ids": "",
                    "used_knowledge_ids": "",
                    "context_count": None,
                    "context_sufficient": None,
                    "validation_valid": None,
                    "validation_reason": None,
                    "validation_detail": "",
                    "answer": "",
                    "ollama_metadata": "",
                    "duration_seconds": duration,
                    "exception": repr(exc),
                }

                print("Status      : FAILED")
                print("Error       :", repr(exc))

            writer.writerow(row)
            file.flush()

    print("\n========== RINGKASAN AUDIT ==========")
    print("Total dokumen :", len(docs))

    for status, count in summary.items():
        print(f"{status:15}: {count}")

    print("\nLaporan CSV:")
    print(report_path)

    print("\nAudit selesai.")


if __name__ == "__main__":
    main()
