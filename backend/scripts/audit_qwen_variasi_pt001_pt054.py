
import sys
import csv
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.ollama_client import OllamaClient
from nlp.knowledge_response_generator import KnowledgeResponseGenerator

from audit_variasi_pt001_pt054 import (
    normalize_id,
    make_variants,
    retrieve,
)


def json_value(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


def classify_result(result):
    validation = result.get("validation") or {}

    if result.get("fallback_used"):
        if (
            result.get("success") is False
            and result.get("context_sufficient") is False
            and validation.get("reason") == "INSUFFICIENT_CONTEXT"
        ):
            return "REFUSED_INSUFFICIENT"

        return "FALLBACK"

    if result.get("source") == "QWEN":
        return (
            "QWEN_VALID"
            if validation.get("valid") is True
            else "QWEN_INVALID"
        )

    if result.get("source") == "DETERMINISTIC":
        return "DETERMINISTIC"

    return "OTHER"


def main():
    print("\n========== INISIALISASI AUDIT VARIASI QWEN ==========")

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

    report_dir = ROOT / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = (
        report_dir / "audit_qwen_variasi_pt001_pt054.csv"
    )

    fields = [
        "target_id",
        "judul_target",
        "variation",
        "question",
        "status",
        "success",
        "source",
        "fallback_used",
        "target_retrieved",
        "target_rank",
        "retrieved_ids",
        "target_used",
        "used_knowledge_ids",
        "context_count",
        "context_sufficient",
        "validation_valid",
        "validation_reason",
        "validation_detail",
        "answer",
        "duration_seconds",
        "exception",
    ]

    summary = {
        "QWEN_VALID": 0,
        "QWEN_INVALID": 0,
        "DETERMINISTIC": 0,
        "REFUSED_INSUFFICIENT": 0,
        "FALLBACK": 0,
        "OTHER": 0,
        "FAILED": 0,
    }

    total = 0

    print("\n========== MULAI AUDIT GENERASI QWEN ==========")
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

        for doc_index, doc in enumerate(docs, start=1):

            target_id = normalize_id(doc.get("id"))
            variants = make_variants(doc)

            for variation, question in enumerate(
                variants,
                start=1,
            ):
                total += 1

                print(
                    f"\n[{total}/216] "
                    f"{target_id} | V{variation}"
                )
                print("Pertanyaan:", question)

                started = time.perf_counter()

                try:
                    retrieved = retrieve(kb, question)

                    retrieved_ids = [
                        normalize_id(item.get("id"))
                        for item in retrieved
                    ]

                    target_retrieved = target_id in retrieved_ids

                    target_rank = (
                        retrieved_ids.index(target_id) + 1
                        if target_retrieved
                        else ""
                    )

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

                    used_ids = [
                        normalize_id(item)
                        for item in result.get(
                            "used_knowledge_ids",
                            [],
                        )
                    ]

                    target_used = target_id in used_ids

                    row = {
                        "target_id": target_id,
                        "judul_target": doc.get("judul", ""),
                        "variation": variation,
                        "question": question,
                        "status": status,
                        "success": result.get("success"),
                        "source": result.get("source"),
                        "fallback_used": result.get("fallback_used"),
                        "target_retrieved": target_retrieved,
                        "target_rank": target_rank,
                        "retrieved_ids": json_value(retrieved_ids),
                        "target_used": target_used,
                        "used_knowledge_ids": json_value(used_ids),
                        "context_count": result.get("context_count"),
                        "context_sufficient": result.get(
                            "context_sufficient"
                        ),
                        "validation_valid": validation.get("valid"),
                        "validation_reason": validation.get("reason"),
                        "validation_detail": json_value(validation),
                        "answer": result.get("answer", ""),
                        "duration_seconds": duration,
                        "exception": "",
                    }

                    print("Status      :", status)
                    print("Target rank :", target_rank)
                    print("Target used :", target_used)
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
                        "judul_target": doc.get("judul", ""),
                        "variation": variation,
                        "question": question,
                        "status": "FAILED",
                        "success": False,
                        "source": None,
                        "fallback_used": None,
                        "target_retrieved": None,
                        "target_rank": "",
                        "retrieved_ids": "",
                        "target_used": None,
                        "used_knowledge_ids": "",
                        "context_count": None,
                        "context_sufficient": None,
                        "validation_valid": None,
                        "validation_reason": None,
                        "validation_detail": "",
                        "answer": "",
                        "duration_seconds": duration,
                        "exception": repr(exc),
                    }

                    print("Status      : FAILED")
                    print("Error       :", repr(exc))

                writer.writerow(row)
                file.flush()

        print("\n========== RINGKASAN AUDIT QWEN VARIASI ==========")
    print("Total pertanyaan :", total)

    for status, count in summary.items():
        print(f"{status:22}: {count}")

    successful = (
        summary["QWEN_VALID"]
        + summary["DETERMINISTIC"]
    )

    refused = summary["REFUSED_INSUFFICIENT"]

    print("-----------------------------------------------")
    print("Jawaban tervalidasi  :", successful, "/", total)
    print("Penolakan informasi  :", refused)
    print("Fallback lainnya     :", summary["FALLBACK"])
    print("QWEN tidak valid     :", summary["QWEN_INVALID"])
    print("Hasil lainnya        :", summary["OTHER"])
    print("Gagal                :", summary["FAILED"])

    print("\nLaporan CSV:")
    print(report_path)

    print("\nAudit selesai.")


if __name__ == "__main__":
    main()
