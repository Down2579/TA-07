
from pprint import pprint
from conversation.cli_status import display_status

from database.neo4j_connection import Neo4jConnection

from graph.family_retriever import FamilyRetriever
from graph.entity_resolver import EntityResolver

from nlp.ollama_client import OllamaClient
from nlp.question_parser import QuestionParser
from nlp.response_generator import ResponseGenerator

from pipeline.inference_pipeline import InferencePipeline
from pipeline.conversation_pipeline import ConversationPipeline


# ============================================================
# CONFIGURATION
# ============================================================

DEBUG_MODE = True


# ============================================================
# DISPLAY FUNCTIONS
# ============================================================

def print_separator(char="=", length=75):
    print(char * length)


def display_result(result):
    """
    Menampilkan hasil akhir ConversationPipeline
    beserta seluruh informasi internal untuk debugging.
    """

    print_separator()
    print("HASIL CONVERSATION PIPELINE")
    print_separator()

    answer = result.get("answer")

    if not answer:
        answer = result.get("message", "Tidak ada jawaban.")

    print("\n[JAWABAN TUTURIN]")
    print(answer)

    display_status(result)

    if result.get("success") is not None:
        print("Success:", result.get("success"))

    if result.get("error"):
        print("Error  :", result.get("error"))

    if result.get("message"):
        print("Message:", result.get("message"))

    if DEBUG_MODE:
        print_separator()
        print("FULL DEBUG RESULT")
        print_separator()

        pprint(
            result,
            sort_dicts=False,
            width=120,
            compact=False
        )

        print_separator()


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    connection = Neo4jConnection()

    try:

        # ----------------------------------------------------
        # 1. VERIFY NEO4J CONNECTION
        # ----------------------------------------------------

        print_separator()
        print("MEMERIKSA KONEKSI NEO4J")
        print_separator()

        if not connection.verify_connection():
            raise RuntimeError("Neo4j tidak terhubung.")

        print("[OK] Neo4j berhasil terhubung.")

        # ----------------------------------------------------
        # 2. INITIALIZE OLLAMA
        # ----------------------------------------------------

        print_separator()
        print("MEMERIKSA MODEL OLLAMA")
        print_separator()

        ollama = OllamaClient()

        health = ollama.health_check()

        if not health.get("model_available", False):
            raise RuntimeError(
                "Model Qwen tidak tersedia. "
                "Pastikan Ollama berjalan dan model sudah tersedia."
            )

        print("[OK] Model tersedia.")
        print("Model:", health.get("model", "Unknown"))

        # ----------------------------------------------------
        # 3. INITIALIZE GRAPH COMPONENTS
        # ----------------------------------------------------

        print_separator()
        print("INISIALISASI KOMPONEN KNOWLEDGE GRAPH")
        print_separator()

        family_retriever = FamilyRetriever(
            connection=connection
        )

        entity_resolver = EntityResolver(
            connection=connection
        )

        print("[OK] FamilyRetriever berhasil diinisialisasi.")
        print("[OK] EntityResolver berhasil diinisialisasi.")

        # ----------------------------------------------------
        # 4. INITIALIZE INFERENCE PIPELINE
        # ----------------------------------------------------

        inference_pipeline = InferencePipeline(
            graph_retriever=family_retriever
        )

        print("[OK] InferencePipeline berhasil diinisialisasi.")

        # ----------------------------------------------------
        # 5. INITIALIZE NLP COMPONENTS
        # ----------------------------------------------------

        question_parser = QuestionParser(
            ollama_client=ollama
        )

        response_generator = ResponseGenerator(
            ollama_client=ollama
        )

        print("[OK] QuestionParser berhasil diinisialisasi.")
        print("[OK] ResponseGenerator berhasil diinisialisasi.")

        # ----------------------------------------------------
        # 6. INITIALIZE CONVERSATION PIPELINE
        # ----------------------------------------------------

        pipeline = ConversationPipeline(
            question_parser=question_parser,
            entity_resolver=entity_resolver,
            inference_pipeline=inference_pipeline,
            response_generator=response_generator,
        )

        print("[OK] ConversationPipeline berhasil diinisialisasi.")

        # ----------------------------------------------------
        # 7. INTERACTIVE CONVERSATION
        # ----------------------------------------------------

        print_separator()
        print("TUTURIN - INTERACTIVE CONVERSATION")
        print("Model:", health.get("model"))
        print("Debug Mode:", DEBUG_MODE)
        print("Ketik 'exit' untuk keluar.")
        print_separator()

        user_context = {}
        while True:

            question = input("\nAnda: ").strip()

            if question.lower() in {
                "exit",
                "quit",
                "keluar"
            }:
                print("\nTuturIn: Sampai jumpa.")
                break

            if not question:
                continue

            print_separator("-")
            print("MEMPROSES PERTANYAAN")
            print_separator("-")

            print("Pertanyaan:", question)

            try:

                # ------------------------------------------------
                # RUN CONVERSATION PIPELINE
                # ------------------------------------------------

                result = pipeline.run(
                    question=question, user_context=user_context
                )

                # ------------------------------------------------
                # VALIDATE RESULT
                # ------------------------------------------------

                if not isinstance(result, dict):
                    print(
                        "\n[ERROR] Hasil pipeline bukan dictionary."
                    )

                    print("Tipe hasil:", type(result))
                    print("Isi hasil:", result)

                    continue

                # ------------------------------------------------
                # DISPLAY RESULT
                # ------------------------------------------------

                display_result(result)

            except Exception as exc:

                print_separator()
                print("[CONVERSATION ERROR]")
                print("Tipe error :", type(exc).__name__)
                print("Pesan error:", str(exc))
                print_separator()

                if DEBUG_MODE:
                    import traceback

                    traceback.print_exc()

    except Exception as exc:

        print_separator()
        print("[APPLICATION ERROR]")
        print("Tipe error :", type(exc).__name__)
        print("Pesan error:", str(exc))
        print_separator()

        if DEBUG_MODE:
            import traceback

            traceback.print_exc()

    finally:

        connection.close()

        print("\nKoneksi Neo4j ditutup.")


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
