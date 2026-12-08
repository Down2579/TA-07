
"""
TuturIn Full Conversation Pipeline Audit
=========================================

Menguji ConversationPipeline menggunakan komponen aplikasi asli.

Cakupan:
1. General knowledge yang tersedia.
2. General knowledge yang diperkirakan tidak tersedia.
3. Pertanyaan di luar ruang lingkup.
4. Pertanyaan ambigu.

Setiap pertanyaan menggunakan user_context baru.
Hasil disimpan ke CSV baru tanpa menimpa laporan lama.
"""

import csv
import logging
import sys
import time
from datetime import datetime
from pathlib import Path


# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# Import aplikasi setelah project path tersedia.
import main as app


# ============================================================
# CONFIGURATION
# ============================================================

REPORT_DIR = BASE_DIR / "reports"

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

REPORT_PATH = (
    REPORT_DIR /
    f"audit_pipeline_luar_cakupan_{TIMESTAMP}.csv"
)

logging.getLogger("tuturin.main").setLevel(logging.WARNING)

QUESTIONS = [
    {
        "id": "AUDIT001",
        "category": "SUPPORTED_KNOWLEDGE",
        "question": "Apa itu hula-hula?",
        "expected_status": "GENERAL_QUERY",
    },
    {
        "id": "AUDIT002",
        "category": "SUPPORTED_KNOWLEDGE",
        "question": "Apa itu dongan tubu?",
        "expected_status": "GENERAL_QUERY",
    },
    {
        "id": "AUDIT003",
        "category": "SUPPORTED_KNOWLEDGE",
        "question": "Apa itu boru?",
        "expected_status": "GENERAL_QUERY",
    },
    {
        "id": "AUDIT004",
        "category": "SUPPORTED_KNOWLEDGE",
        "question": "Apa saja unsur Dalihan Na Tolu?",
        "expected_status": "GENERAL_QUERY",
    },
    {
        "id": "AUDIT005",
        "category": "POSSIBLY_UNAVAILABLE_KNOWLEDGE",
        "question": (
            "Apa makna ulos ragidup "
            "dalam adat Batak Toba?"
        ),
        "expected_status": "KNOWLEDGE_INSUFFICIENT",
    },
    {
        "id": "AUDIT006",
        "category": "OUT_OF_SCOPE",
        "question": "Apa itu fotosintesis?",
        "expected_status": "UNSUPPORTED_INTENT",
    },
    {
        "id": "AUDIT007",
        "category": "OUT_OF_SCOPE",
        "question": "Bagaimana cara menghitung integral?",
        "expected_status": "UNSUPPORTED_INTENT",
    },
    {
        "id": "AUDIT008",
        "category": "AMBIGUOUS",
        "question": "Jelaskan itu.",
        "expected_status": "NEEDS_CLARIFICATION",
    },
]


# ============================================================
# HELPERS
# ============================================================

def safe_dict(value):
    return value if isinstance(value, dict) else {}


def safe_list(value):
    return value if isinstance(value, list) else []


def clean_text(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return str(value)
    return str(value).replace("\r", " ").replace("\n", " ").strip()


def extract_result(result, test_case, duration):
    parser = safe_dict(result.get("parser"))
    knowledge = safe_dict(result.get("knowledge"))
    response = safe_dict(result.get("response"))

    extraction = safe_dict(parser.get("extraction"))

    parser_status = parser.get("status", "")

    if not parser_status:
        parser_status = extraction.get("intent", "")

    actual_status = result.get("status", "UNKNOWN")

    expected_status = test_case["expected_status"]

    knowledge_results = safe_list(knowledge.get("results"))

    used_ids = safe_list(
        knowledge.get("used_knowledge_ids")
    )

    sources = safe_list(
        knowledge.get("sources")
    )

    validation = safe_dict(
        response.get("validation")
    )

    answer = result.get("answer") or result.get("message", "")

    return {
        "test_id": test_case["id"],
        "category": test_case["category"],
        "question": test_case["question"],
        "expected_status": expected_status,
        "actual_status": actual_status,
        "status_match": actual_status == expected_status,
        "pipeline_success": result.get("success"),
        "parser_status": parser_status,
        "parser_intent": extraction.get("intent", ""),
        "knowledge_count": knowledge.get("count", len(knowledge_results)),
        "knowledge_ids": ";".join(
            clean_text(doc.get("id"))
            for doc in knowledge_results
            if isinstance(doc, dict)
        ),
        "used_knowledge_ids": ";".join(
            clean_text(item) for item in used_ids
        ),
        "source_count": len(sources),
        "response_source": response.get("source", ""),
        "response_model": response.get("model", ""),
        "context_sufficient": response.get("context_sufficient"),
        "fallback_used": response.get("fallback_used"),
        "validation_valid": validation.get("valid"),
        "answer": clean_text(answer),
        "error": clean_text(result.get("error")),
        "duration_seconds": round(duration, 3),
    }


# ============================================================
# MAIN AUDIT
# ============================================================

def main():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if REPORT_PATH.exists():
        raise FileExistsError(
            f"Laporan sudah ada: {REPORT_PATH}"
        )

    connection = None

    rows = []

    print("=" * 70)
    print("TUTURIN FULL CONVERSATION PIPELINE AUDIT")
    print("=" * 70)

    print("\nJumlah pertanyaan:", len(QUESTIONS))
    print("Lokasi laporan:", REPORT_PATH)

    try:

        # ----------------------------------------------------
        # 1. NEO4J
        # ----------------------------------------------------

        print("\n[1/6] Menghubungkan Neo4j...")

        connection = app.Neo4jConnection()

        if not connection.verify_connection():
            raise RuntimeError(
                "Koneksi Neo4j tidak berhasil."
            )

        print("[OK] Neo4j terhubung.")

        # ----------------------------------------------------
        # 2. OLLAMA
        # ----------------------------------------------------

        print("\n[2/6] Memeriksa Ollama...")

        ollama, health = app.initialize_ollama()

        print("[OK] Model:", health.get("model"))

        # ----------------------------------------------------
        # 3. GRAPH COMPONENTS
        # ----------------------------------------------------

        print("\n[3/6] Menginisialisasi Graph Components...")

        family_retriever, entity_resolver = (
            app.initialize_graph_components(connection)
        )

        inference_pipeline = app.InferencePipeline(
            graph_retriever=family_retriever
        )

        print("[OK] InferencePipeline.")

        # ----------------------------------------------------
        # 4. KNOWLEDGE BASE
        # ----------------------------------------------------

        print("\n[4/6] Menginisialisasi Knowledge Base...")

        knowledge_base = app.initialize_knowledge_base()

        # ----------------------------------------------------
        # 5. NLP AND CONVERSATION PIPELINE
        # ----------------------------------------------------

        print("\n[5/6] Menginisialisasi NLP Components...")

        (
            question_parser,
            response_generator,
            knowledge_response_generator,
        ) = app.initialize_nlp_components(ollama)

        pipeline = app.initialize_conversation_pipeline(
            question_parser=question_parser,
            entity_resolver=entity_resolver,
            inference_pipeline=inference_pipeline,
            response_generator=response_generator,
            knowledge_base=knowledge_base,
            knowledge_response_generator=(
                knowledge_response_generator
            ),
        )

        # ----------------------------------------------------
        # 6. EXECUTE AUDIT
        # ----------------------------------------------------

        print("\n[6/6] Menjalankan pengujian...")
        print("=" * 70)

        for index, test_case in enumerate(QUESTIONS, start=1):

            question = test_case["question"]

            print(
                f"\n[{index}/{len(QUESTIONS)}] "
                f"{test_case['id']}"
            )

            print("Kategori :", test_case["category"])
            print("Pertanyaan:", question)

            started = time.perf_counter()

            try:

                # Konteks baru untuk setiap pertanyaan.
                result = pipeline.run(
                    question=question,
                    user_context={},
                )

                duration = time.perf_counter() - started

                if not isinstance(result, dict):
                    raise TypeError(
                        "Pipeline tidak menghasilkan dictionary."
                    )

                row = extract_result(
                    result=result,
                    test_case=test_case,
                    duration=duration,
                )

                rows.append(row)

                print("Parser   :", row["parser_status"])
                print("Status   :", row["actual_status"])
                print("Expected :", row["expected_status"])
                print("Match    :", row["status_match"])
                print("Durasi   :", row["duration_seconds"], "detik")
                print("Jawaban  :", row["answer"][:250])

            except Exception as exc:

                duration = time.perf_counter() - started

                rows.append({
                    "test_id": test_case["id"],
                    "category": test_case["category"],
                    "question": question,
                    "expected_status": test_case["expected_status"],
                    "actual_status": "EXECUTION_ERROR",
                    "status_match": False,
                    "pipeline_success": False,
                    "parser_status": "",
                    "parser_intent": "",
                    "knowledge_count": 0,
                    "knowledge_ids": "",
                    "used_knowledge_ids": "",
                    "source_count": 0,
                    "response_source": "",
                    "response_model": "",
                    "context_sufficient": "",
                    "fallback_used": "",
                    "validation_valid": "",
                    "answer": "",
                    "error": f"{type(exc).__name__}: {exc}",
                    "duration_seconds": round(duration, 3),
                })

                print("[ERROR]", type(exc).__name__, str(exc))

        # ----------------------------------------------------
        # SAVE REPORT
        # ----------------------------------------------------

        fieldnames = list(rows[0].keys()) if rows else []

        with REPORT_PATH.open(
            "w",
            newline="",
            encoding="utf-8-sig",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
            )

            writer.writeheader()
            writer.writerows(rows)

        # ----------------------------------------------------
        # SUMMARY
        # ----------------------------------------------------

        print("\n" + "=" * 70)
        print("RINGKASAN AUDIT")
        print("=" * 70)

        total = len(rows)

        matched = sum(
            1 for row in rows
            if row["status_match"] is True
        )

        failed = total - matched

        print("Total pertanyaan :", total)
        print("Status sesuai    :", matched)
        print("Status berbeda   :", failed)

        print("\nDistribusi status:")

        status_counts = {}

        for row in rows:
            status = row["actual_status"]
            status_counts[status] = (
                status_counts.get(status, 0) + 1
            )

        for status, count in sorted(status_counts.items()):
            print(f"- {status}: {count}")

        print("\nLaporan tersimpan:")
        print(REPORT_PATH)

        print("=" * 70)

    finally:

        if connection is not None:

            try:
                connection.close()
                print("\n[OK] Koneksi Neo4j ditutup.")

            except Exception as exc:
                print(
                    "[WARNING] Gagal menutup Neo4j:",
                    str(exc),
                )


if __name__ == "__main__":
    main()
