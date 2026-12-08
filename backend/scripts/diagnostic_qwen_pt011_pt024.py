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

from audit_pt001_pt054 import (
    make_question,
    normalize_id,
    run_search,
)

FALLBACK_IDS = {
    "knowledge:PT011",
}


def json_value(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


class DiagnosticGenerator(KnowledgeResponseGenerator):

    def __init__(self, ollama_client):
        super().__init__(ollama_client)

        self.last_generated = None
        self.last_context = None
        self.request_exception = None

    def _request_answer(self, question, context):

        self.last_generated = None
        self.last_context = context
        self.request_exception = None

        try:
            generated = super()._request_answer(
                question,
                context,
            )

            self.last_generated = generated

            return generated

        except Exception as exc:
            self.request_exception = repr(exc)
            raise


def main():

    print("\n========== INISIALISASI DIAGNOSTIK ==========")

    kb = PartuturanKnowledgeBase()
    all_docs = kb.get_all_knowledge()

    docs = {
        normalize_id(doc.get("id")): doc
        for doc in all_docs
    }

    missing = sorted(FALLBACK_IDS - set(docs))

    if missing:
        raise RuntimeError(
            f"Dokumen tidak ditemukan: {missing}"
        )

    client = OllamaClient(timeout=180)
    health = client.health_check()

    print("Server         :", health["server"])
    print("Model          :", health["model"])
    print("Model tersedia :", health["model_available"])
    print("Target         :", len(FALLBACK_IDS))

    if not health["model_available"]:
        raise RuntimeError(
            "Model Qwen tidak tersedia."
        )

    generator = DiagnosticGenerator(client)

    report_dir = PROJECT_ROOT / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = (
        report_dir /
        "diagnostic_qwen_fallback_pt001_pt054.csv"
    )

    fields = [
        "target_id",
        "question",
        "raw_answer",
        "raw_passage",
        "raw_used_knowledge_ids",
        "raw_context_sufficient",
        "raw_model",
        "raw_ollama_content",
        "raw_generated",
        "raw_request_exception",
        "context_ids",
        "final_status",
        "final_source",
        "final_fallback_used",
        "final_answer",
        "final_validation",
        "duration_seconds",
        "exception",
    ]

    print("\n========== MULAI DIAGNOSTIK ==========")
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

        for index, target_id in enumerate(
            sorted(FALLBACK_IDS),
            start=1,
        ):

            doc = docs[target_id]
            question = make_question(doc)

            print(
                f"\n[{index}/{len(FALLBACK_IDS)}] "
                f"{target_id}"
            )

            started = time.perf_counter()

            generator.last_generated = None
            generator.last_context = None
            generator.request_exception = None

            result = {}
            exception = ""

            try:
                retrieved = run_search(
                    kb,
                    question,
                    limit=5,
                )

                result = generator.generate(
                    question=question,
                    knowledge_results=retrieved,
                )

            except Exception as exc:
                exception = repr(exc)

            duration = round(
                time.perf_counter() - started,
                2,
            )

            generated = generator.last_generated or {}
            response = generated.get("response") or {}

            if not isinstance(response, dict):
                response = {}

            raw_content = response.get("content", "")

            validation = result.get("validation") or {}

            context = generator.last_context or []

            print("\n--- KONTEKS YANG DITERIMA GENERATOR ---")
        print(json_value(context))

        print("\n--- PROMPT YANG DIKIRIM KE QWEN ---")

        messages = generator._build_messages(
            question,
            context,
        )

        for message in messages:
            print(f"\n[{message['role'].upper()}]")
            print(message["content"])
            row = {
                "target_id": target_id,
                "question": question,

                "raw_answer": generated.get("answer", ""),
                "raw_passage": generated.get("passage", ""),
                "raw_used_knowledge_ids": json_value(
                    generated.get("used_knowledge_ids")
                ),
                "raw_context_sufficient": generated.get(
                    "context_sufficient"
                ),
                "raw_model": generated.get("model", ""),
                "raw_ollama_content": raw_content,
                "raw_generated": json_value(generated),
                "raw_request_exception": (
                    generator.request_exception or ""
                ),

                "context_ids": json_value([
                    normalize_id(item.get("id"))
                    for item in context
                ]),

                "final_status": (
                    "FALLBACK"
                    if result.get("fallback_used")
                    else result.get("source", "UNKNOWN")
                ),
                "final_source": result.get("source", ""),
                "final_fallback_used": result.get(
                    "fallback_used"
                ),
                "final_answer": result.get("answer", ""),
                "final_validation": json_value(validation),

                "duration_seconds": duration,
                "exception": exception,
            }

            writer.writerow(row)
            file.flush()

            print("Passage       :", row["raw_passage"])
            print("Raw answer    :", row["raw_answer"])
            print("Raw IDs       :", row["raw_used_knowledge_ids"])
            print("Final source  :", row["final_source"])
            print("Fallback      :", row["final_fallback_used"])
            print("Durasi        :", duration, "detik")

            if generator.request_exception:
                print(
                    "Request error :",
                    generator.request_exception,
                )

            if exception:
                print("Exception     :", exception)

    print("\n========== DIAGNOSTIK SELESAI ==========")
    print("Jumlah target :", len(FALLBACK_IDS))
    print("Laporan CSV   :", report_path)


if __name__ == "__main__":
    main()
