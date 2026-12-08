import csv
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
load_dotenv(ROOT / ".env")

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.ollama_client import OllamaClient
from nlp.knowledge_response_generator import KnowledgeResponseGenerator

INPUT_CSV = ROOT / "reports" / "audit_variasi_pt001_pt054.csv"
OUTPUT_CSV = ROOT / "reports" / "audit_live_rag_variation_pt001_pt054.csv"

LIMIT = 5


def normalize_id(value):
    if not value:
        return ""
    value = str(value).strip()
    if value.startswith("knowledge:"):
        return value
    if value.startswith("PT"):
        return f"knowledge:{value}"
    return value


def get_document_id(document):
    if not isinstance(document, dict):
        return ""
    for key in ("document_id", "id", "knowledge_id", "source_id"):
        value = document.get(key)
        if value:
            return normalize_id(value)
    return ""


def main():
    if not INPUT_CSV.exists():
        raise FileNotFoundError(f"File input tidak ditemukan: {INPUT_CSV}")

    with INPUT_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        questions = list(csv.DictReader(f))

    if not questions:
        raise RuntimeError("CSV input tidak memiliki pertanyaan.")

    print("=" * 70)
    print("LIVE RAG VARIATION AUDIT - PT001–PT054")
    print("=" * 70)
    print("Jumlah pertanyaan:", len(questions))

    print("\nMemeriksa koneksi Ollama...")
    ollama = OllamaClient(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        model=os.getenv(
            "OLLAMA_MODEL",
            "qwen3:4b-instruct-2507-q4_K_M"
        ),
        timeout=int(os.getenv("OLLAMA_TIMEOUT", "180")),
    )

    health = ollama.health_check()
    print("Model:", os.getenv(
        "OLLAMA_MODEL",
        "qwen3:4b-instruct-2507-q4_K_M"
    ))
    print("Model tersedia:", health.get("model_available"))

    if not health.get("success") or not health.get("model_available"):
        raise RuntimeError("Ollama atau model tidak tersedia. Audit dihentikan.")

    kb = PartuturanKnowledgeBase(
        default_limit=LIMIT,
        include_unverified=False,
    )
    generator = KnowledgeResponseGenerator(ollama_client=ollama)

    results = []

    for index, item in enumerate(questions, start=1):
        target_id = normalize_id(
            item.get("id_target") or item.get("target_id")
        )
        question = (
            item.get("pertanyaan")
            or item.get("question")
            or ""
        ).strip()

        row = {
            "nomor": index,
            "target_id": target_id,
            "question": question,
            "retrieved_ids": "",
            "target_rank": "",
            "retrieval_success": False,
            "success": False,
            "answer": "",
            "source": "",
            "model": "",
            "used_knowledge_ids": "",
            "context_count": 0,
            "context_sufficient": False,
            "validation_valid": "",
            "validation_reason": "",
            "fallback_used": "",
            "audit_status": "",
            "error": "",
        }

        print(f"\n[{index}/{len(questions)}] {question}")
        print("Target:", target_id)

        try:
            retrieved = kb.search(
                question,
                limit=LIMIT,
                include_unverified=False,
            )

            retrieved_ids = [
                get_document_id(doc) for doc in retrieved
            ]
            retrieved_ids = [x for x in retrieved_ids if x]

            row["retrieved_ids"] = json.dumps(
                retrieved_ids, ensure_ascii=False
            )
            row["retrieval_success"] = target_id in retrieved_ids
            row["target_rank"] = (
                retrieved_ids.index(target_id) + 1
                if target_id in retrieved_ids else ""
            )

            print("Retrieved:", retrieved_ids)
            print("Target rank:", row["target_rank"] or "NOT FOUND")

            result = generator.generate(question, retrieved)

            if not isinstance(result, dict):
                raise TypeError(
                    f"Format hasil generator tidak sesuai: {type(result).__name__}"
                )

            validation = result.get("validation") or {}
            if not isinstance(validation, dict):
                validation = {}

            row["success"] = bool(result.get("success"))
            row["answer"] = result.get("answer", "")
            row["source"] = result.get("source", "")
            row["model"] = result.get("model", "")
            row["used_knowledge_ids"] = json.dumps(
                result.get("used_knowledge_ids", []),
                ensure_ascii=False,
            )
            row["context_count"] = result.get("context_count", 0)
            row["context_sufficient"] = result.get(
                "context_sufficient", False
            )
            row["validation_valid"] = validation.get("valid", "")
            row["validation_reason"] = validation.get("reason", "")
            row["fallback_used"] = result.get("fallback_used", "")

            if not row["retrieval_success"]:
                row["audit_status"] = "RETRIEVAL_MISS"
            elif not row["success"]:
                row["audit_status"] = "GENERATION_FAILED"
            else:
                row["audit_status"] = "REVIEW_MANUAL"

            print("Source:", row["source"])
            print("Success:", row["success"])
            print("Validation:", row["validation_reason"])
            print("Audit status:", row["audit_status"])
            print("Answer:", row["answer"])

        except Exception as exc:
            row["audit_status"] = "GENERATION_ERROR"
            row["error"] = f"{type(exc).__name__}: {exc}"
            print("ERROR:", row["error"])

        results.append(row)

        OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT_CSV.open(
            "w", encoding="utf-8-sig", newline=""
        ) as f:
            writer = csv.DictWriter(
                f,
                fieldnames=list(results[0].keys()),
            )
            writer.writeheader()
            writer.writerows(results)

    print("\n" + "=" * 70)
    print("RINGKASAN LIVE RAG VARIATION AUDIT")
    print("=" * 70)

    statuses = {}
    for row in results:
        status = row["audit_status"]
        statuses[status] = statuses.get(status, 0) + 1

    print("Total pertanyaan:", len(results))
    print("Retrieval berhasil:", sum(
        bool(row["retrieval_success"]) for row in results
    ))
    print("Generation berhasil:", sum(
        bool(row["success"]) for row in results
    ))

    for status, count in sorted(statuses.items()):
        print(f"{status}: {count}")

    print("\nLaporan:", OUTPUT_CSV)


if __name__ == "__main__":
    main()
