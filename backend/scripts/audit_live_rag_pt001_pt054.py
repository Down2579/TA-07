import csv
import json
import sys
from pathlib import Path
from os import getenv

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.ollama_client import OllamaClient
from nlp.knowledge_response_generator import KnowledgeResponseGenerator


INPUT_CSV = ROOT / "reports" / "audit_variasi_pt001_pt054.csv"
OUTPUT_CSV = ROOT / "reports" / "audit_live_rag_pilot.csv"
PILOT_SIZE = 10


def select_questions():
    if not INPUT_CSV.exists():
        raise FileNotFoundError(f"Laporan tidak ditemukan: {INPUT_CSV}")

    selected = []
    seen_targets = set()

    with INPUT_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required = {"id_target", "pertanyaan"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(
                f"Kolom CSV tidak lengkap. Ditemukan: {reader.fieldnames}"
            )

        for row in reader:
            target = (row.get("id_target") or "").strip()
            question = (row.get("pertanyaan") or "").strip()

            if not target or not question or target in seen_targets:
                continue

            selected.append({
                "target_id": target,
                "question": question,
            })
            seen_targets.add(target)

            if len(selected) >= PILOT_SIZE:
                break

    if not selected:
        raise ValueError("Tidak ada pertanyaan yang dapat diuji.")

    return selected


def serialize(value):
    return json.dumps(value, ensure_ascii=False, default=str)


def main():
    print("=" * 65)
    print("LIVE RAG AUDIT - PILOT")
    print("=" * 65)

    questions = select_questions()

    knowledge_base = PartuturanKnowledgeBase(
        default_limit=5,
        include_unverified=False,
    )

    ollama = OllamaClient(
        base_url=getenv(
            "OLLAMA_BASE_URL",
            OllamaClient.DEFAULT_BASE_URL,
        ),
        model=getenv(
            "OLLAMA_MODEL",
            OllamaClient.DEFAULT_MODEL,
        ),
        timeout=int(getenv(
            "OLLAMA_TIMEOUT",
            str(OllamaClient.DEFAULT_TIMEOUT),
        )),
    )

    print("\nMemeriksa koneksi Ollama...")
    health = ollama.health_check()

    print(f"Server       : {health['server']}")
    print(f"Model        : {health['model']}")
    print(f"Model tersedia: {health['model_available']}")
    print(f"Jumlah JSON  : {knowledge_base.get_knowledge_count()}")
    print(f"Jumlah kasus : {len(questions)}")

    if not health["model_available"]:
        raise RuntimeError(
            "Model yang dikonfigurasi tidak tersedia di Ollama."
        )

    generator = KnowledgeResponseGenerator(
        ollama_client=ollama,
    )

    rows = []

    for index, case in enumerate(questions, start=1):
        question = case["question"]
        target_id = case["target_id"]

        print("\n" + "-" * 65)
        print(f"[{index}/{len(questions)}] {question}")
        print(f"Target: {target_id}")

        retrieved = []
        result = {}
        error = ""

        try:
            # Retrieval aktual dari knowledge base.
            retrieved = knowledge_base.search(
                question,
                limit=5,
                include_unverified=False,
            )

            retrieved_ids = [
                str(item.get("id", ""))
                for item in retrieved
            ]

            target_rank = (
                retrieved_ids.index(target_id) + 1
                if target_id in retrieved_ids
                else None
            )

            # Generasi aktual menggunakan hasil retrieval.
            result = generator.generate(
                question,
                retrieved,
            )

        except Exception as exc:
            retrieved_ids = [
                str(item.get("id", ""))
                for item in retrieved
            ]
            target_rank = (
                retrieved_ids.index(target_id) + 1
                if target_id in retrieved_ids
                else None
            )
            error = f"{type(exc).__name__}: {exc}"

        validation = result.get("validation") or {}
        if not isinstance(validation, dict):
            validation = {}

        success = result.get("success", False)

        if error:
            audit_status = "GENERATION_ERROR"
        elif target_rank is None:
            audit_status = "RETRIEVAL_MISS"
        elif not success:
            audit_status = "GENERATION_FAILED"
        else:
            # Keberhasilan teknis bukan bukti jawaban benar.
            audit_status = "REVIEW_MANUAL"

        row = {
            "question": question,
            "target_id": target_id,
            "retrieved_ids": serialize(retrieved_ids),
            "target_rank": target_rank or "",
            "retrieval_success": target_rank is not None,
            "success": success,
            "answer": result.get("answer", ""),
            "source": result.get("source") or "",
            "model": result.get("model") or "",
            "used_knowledge_ids": serialize(
                result.get("used_knowledge_ids", [])
            ),
            "context_count": result.get("context_count", ""),
            "context_sufficient": result.get("context_sufficient", ""),
            "validation_valid": validation.get("valid", ""),
            "validation_reason": validation.get("reason", ""),
            "fallback_used": result.get("fallback_used", ""),
            "audit_status": audit_status,
            "error": error,
        }

        rows.append(row)

        print(f"Retrieved IDs : {retrieved_ids}")
        print(f"Target rank   : {target_rank}")
        print(f"Source        : {row['source']}")
        print(f"Success       : {success}")
        print(f"Validation    : {row['validation_reason']}")
        print(f"Audit status  : {audit_status}")

        if error:
            print(f"Error         : {error}")

        print(f"Answer        : {row['answer']}")

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

    fields = list(rows[0].keys())

    with OUTPUT_CSV.open(
        "w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 65)
    print("RINGKASAN AUDIT")
    print("=" * 65)

    for status in sorted({row["audit_status"] for row in rows}):
        count = sum(
            row["audit_status"] == status
            for row in rows
        )
        print(f"{status}: {count}")

    print(f"\nTotal pertanyaan : {len(rows)}")
    print(f"Laporan          : {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
