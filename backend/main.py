
"""
TuturIn Application Entry Point
Version: 4.0.0

Initializes:
1. Neo4jConnection
2. OllamaClient
3. FamilyRetriever
4. EntityResolver
5. InferencePipeline
6. PartuturanKnowledgeBase
7. QuestionParser
8. ResponseGenerator
9. KnowledgeResponseGenerator
10. ConversationPipeline

Features:
- Persistent session context.
- Entity disambiguation across conversation turns.
- Session reset support.
- Shared OllamaClient through dependency injection.
"""

from pprint import pprint
from conversation.cli_status import display_status
from os import getenv
import logging
import traceback

from database.neo4j_connection import Neo4jConnection

from graph.family_retriever import FamilyRetriever
from graph.entity_resolver import EntityResolver

from nlp.ollama_client import OllamaClient
from nlp.question_parser import QuestionParser
from nlp.response_generator import ResponseGenerator
from nlp.knowledge_response_generator import (
    KnowledgeResponseGenerator,
)

from knowledge.partuturan_knowledge_base import (
    PartuturanKnowledgeBase,
)

from pipeline.inference_pipeline import InferencePipeline
from pipeline.conversation_pipeline import ConversationPipeline


# ============================================================
# CONFIGURATION
# ============================================================

DEBUG_MODE = False

LOG_LEVEL = logging.INFO


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=LOG_LEVEL,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
)

logger = logging.getLogger("tuturin.main")


# ============================================================
# DISPLAY FUNCTIONS
# ============================================================

def print_separator(char="=", length=75):
    print(char * length)


def display_result(result):
    """
    Menampilkan jawaban dan status ConversationPipeline.
    Informasi internal hanya ditampilkan dalam DEBUG_MODE.
    """

    print_separator()
    print("HASIL CONVERSATION PIPELINE")
    print_separator()

    answer = result.get("answer")

    if not answer:
        answer = result.get(
            "message",
            "Tidak ada jawaban.",
        )

    print("\n[TUTURIN]")
    print(answer)

    display_status(result)
    print("Success:", result.get("success", False))

    if result.get("error"):
        print("Error  :", result.get("error"))

    if DEBUG_MODE:

        print_separator()
        print("FULL DEBUG RESULT")
        print_separator()

        pprint(
            result,
            sort_dicts=False,
            width=120,
            compact=False,
        )

        print_separator()


def display_session_state(user_context):
    """
    Menampilkan status session context untuk debugging.
    Tidak menampilkan seluruh data kandidat.
    """

    pending = user_context.get(
        ConversationPipeline.PENDING_ENTITY_KEY
    )

    print_separator()
    print("SESSION STATE")
    print_separator()

    if not isinstance(pending, dict):
        print("Status: NO PENDING DISAMBIGUATION")
        return

    print("Status          : PENDING DISAMBIGUATION")
    print("Active Role     :", pending.get("active_role"))
    print("Remaining Roles :", pending.get("ambiguous_roles", []))


# ============================================================
# COMPONENT INITIALIZATION
# ============================================================

def initialize_ollama():
    """
    Membuat satu OllamaClient untuk digunakan bersama
    oleh seluruh komponen NLP.
    """

    print_separator()
    print("MEMERIKSA MODEL OLLAMA")
    print_separator()

    ollama = OllamaClient(
        base_url=getenv("OLLAMA_BASE_URL", OllamaClient.DEFAULT_BASE_URL),
        model=getenv("OLLAMA_MODEL", OllamaClient.DEFAULT_MODEL),
        timeout=int(getenv("OLLAMA_TIMEOUT", str(OllamaClient.DEFAULT_TIMEOUT))),
    )

    health = ollama.health_check()

    if not isinstance(health, dict):
        raise RuntimeError(
            "OllamaClient menghasilkan respons health check "
            "yang tidak valid."
        )

    if not health.get("model_available", False):
        raise RuntimeError(
            "Model Ollama yang dikonfigurasi tidak tersedia. "
            "Pastikan Ollama berjalan dan model sudah tersedia."
        )

    print("[OK] Model Ollama tersedia.")
    print("Model:", health.get("model", "Unknown"))

    return ollama, health


def initialize_graph_components(connection):
    """
    Inisialisasi komponen Knowledge Graph.
    """

    print_separator()
    print("INISIALISASI KNOWLEDGE GRAPH")
    print_separator()

    family_retriever = FamilyRetriever(
        connection=connection
    )

    entity_resolver = EntityResolver(
        connection=connection
    )

    print("[OK] FamilyRetriever.")
    print("[OK] EntityResolver.")

    return family_retriever, entity_resolver


def initialize_knowledge_base():
    """
    Inisialisasi basis pengetahuan Batak Toba.
    """

    print_separator()
    print("INISIALISASI PARTUTURAN KNOWLEDGE BASE")
    print_separator()

    knowledge_base = PartuturanKnowledgeBase()

    print("[OK] PartuturanKnowledgeBase.")

    try:

        knowledge_count = (
            knowledge_base.get_knowledge_count()
        )

        print(
            "[INFO] Jumlah pengetahuan:",
            knowledge_count,
        )

    except Exception:

        logger.warning(
            "Jumlah pengetahuan tidak dapat diperoleh.",
            exc_info=DEBUG_MODE,
        )

    return knowledge_base


def initialize_nlp_components(ollama):
    """
    Semua komponen NLP menggunakan OllamaClient
    yang sama melalui dependency injection.
    """

    print_separator()
    print("INISIALISASI NLP COMPONENTS")
    print_separator()

    question_parser = QuestionParser(
        ollama_client=ollama
    )

    response_generator = ResponseGenerator(
        ollama_client=ollama
    )

    knowledge_response_generator = (
        KnowledgeResponseGenerator(
            ollama_client=ollama
        )
    )

    print("[OK] QuestionParser.")
    print("[OK] ResponseGenerator.")
    print("[OK] KnowledgeResponseGenerator.")

    return (
        question_parser,
        response_generator,
        knowledge_response_generator,
    )


def initialize_conversation_pipeline(
    question_parser,
    entity_resolver,
    inference_pipeline,
    response_generator,
    knowledge_base,
    knowledge_response_generator,
):
    """
    Menggabungkan seluruh komponen dalam satu pipeline.
    """

    print_separator()
    print("INISIALISASI CONVERSATION PIPELINE")
    print_separator()

    pipeline = ConversationPipeline(
        question_parser=question_parser,
        entity_resolver=entity_resolver,
        inference_pipeline=inference_pipeline,
        response_generator=response_generator,
        knowledge_base=knowledge_base,
        knowledge_response_generator=(
            knowledge_response_generator
        ),
    )

    print(
        "[OK] ConversationPipeline "
        f"v{ConversationPipeline.VERSION}."
    )

    return pipeline


# ============================================================
# INTERACTIVE CONVERSATION
# ============================================================

def run_interactive_conversation(
    pipeline,
    model_name=None,
):
    """
    Menjalankan sesi percakapan interaktif.

    Session context dibuat satu kali untuk satu sesi.
    Semua pesan berikutnya menggunakan context yang sama.

    Hal ini diperlukan untuk:
    - Entity disambiguation.
    - Pending clarification.
    - Konteks percakapan yang dikelola pipeline.
    """

    print_separator()
    print("TUTURIN - INTERACTIVE CONVERSATION")
    print_separator()

    print("Model      :", model_name or "Unknown")
    print("Pipeline   :", ConversationPipeline.VERSION)
    print("Debug Mode :", DEBUG_MODE)

    print_separator()

    print("Jenis pertanyaan yang didukung:")
    print("1. Hubungan kekerabatan berdasarkan tarombo.")
    print("2. Penjelasan istilah dan pengetahuan partuturan.")
    print()
    print("Ketik 'exit' untuk mengakhiri percakapan.")
    print("Ketik 'reset' untuk memulai sesi baru.")

    print_separator()

    # ========================================================
    # SESSION CONTEXT
    # ========================================================

    # PENTING:
    # Dibuat di luar while agar tidak hilang setiap pesan.
    user_context = {}

    # ========================================================
    # CONVERSATION LOOP
    # ========================================================

    while True:

        try:

            question = input("\nAnda: ").strip()

        except (EOFError, KeyboardInterrupt):

            print("\n\nTuturIn: Sesi percakapan diakhiri.")
            break

        # ----------------------------------------------------
        # EXIT
        # ----------------------------------------------------

        if question.lower() in {
            "exit",
            "quit",
            "keluar",
        }:

            print("\nTuturIn: Sampai jumpa.")
            break

        if not question:
            continue

        # ----------------------------------------------------
        # RESET SESSION
        # ----------------------------------------------------

        if question.lower() == "reset":

            user_context.clear()

            print(
                "\nTuturIn: Sesi percakapan berhasil direset."
            )

            continue

        # ----------------------------------------------------
        # PROCESS QUESTION
        # ----------------------------------------------------

        print_separator("-")
        print("MEMPROSES PERTANYAAN")
        print_separator("-")

        print("Pertanyaan:", question)

        try:

            result = pipeline.run(
                question=question,
                user_context=user_context,
            )

            if not isinstance(result, dict):

                print(
                    "\n[ERROR] Hasil pipeline bukan dictionary."
                )

                print("Tipe hasil:", type(result))
                continue

            # -----------------------------------------------
            # DISPLAY RESULT
            # -----------------------------------------------

            display_result(result)

            # -----------------------------------------------
            # DEBUG SESSION STATE
            # -----------------------------------------------

            if DEBUG_MODE:
                display_session_state(user_context)

        except Exception as exc:

            logger.exception(
                "Terjadi kesalahan pada sesi percakapan."
            )

            print_separator()
            print("[CONVERSATION ERROR]")
            print("Tipe error :", type(exc).__name__)
            print("Pesan error:", str(exc))
            print_separator()

            if DEBUG_MODE:
                traceback.print_exc()


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    connection = None

    try:

        # ----------------------------------------------------
        # 1. NEO4J CONNECTION
        # ----------------------------------------------------

        print_separator()
        print("MEMERIKSA KONEKSI NEO4J")
        print_separator()

        connection = Neo4jConnection()

        if not connection.verify_connection():
            raise RuntimeError(
                "Neo4j tidak berhasil terhubung."
            )

        print("[OK] Neo4j berhasil terhubung.")

        # ----------------------------------------------------
        # 2. OLLAMA
        # ----------------------------------------------------

        ollama, health = initialize_ollama()

        # ----------------------------------------------------
        # 3. KNOWLEDGE GRAPH COMPONENTS
        # ----------------------------------------------------

        family_retriever, entity_resolver = (
            initialize_graph_components(connection)
        )

        # ----------------------------------------------------
        # 4. INFERENCE PIPELINE
        # ----------------------------------------------------

        print_separator()
        print("INISIALISASI INFERENCE PIPELINE")
        print_separator()

        inference_pipeline = InferencePipeline(
            graph_retriever=family_retriever
        )

        print("[OK] InferencePipeline.")

        # ----------------------------------------------------
        # 5. PARTUTURAN KNOWLEDGE BASE
        # ----------------------------------------------------

        knowledge_base = initialize_knowledge_base()

        # ----------------------------------------------------
        # 6. NLP COMPONENTS
        # ----------------------------------------------------

        (
            question_parser,
            response_generator,
            knowledge_response_generator,
        ) = initialize_nlp_components(ollama)

        # ----------------------------------------------------
        # 7. CONVERSATION PIPELINE
        # ----------------------------------------------------

        pipeline = initialize_conversation_pipeline(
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
        # 8. INTERACTIVE CHAT
        # ----------------------------------------------------

        run_interactive_conversation(
            pipeline=pipeline,
            model_name=health.get("model"),
        )

    except Exception as exc:

        logger.exception(
            "Aplikasi TuturIn gagal dijalankan."
        )

        print_separator()
        print("[APPLICATION ERROR]")
        print("Tipe error :", type(exc).__name__)
        print("Pesan error:", str(exc))
        print_separator()

        if DEBUG_MODE:
            traceback.print_exc()

    finally:

        if connection is not None:

            try:

                connection.close()
                print("\nKoneksi Neo4j ditutup.")

            except Exception:

                logger.exception(
                    "Gagal menutup koneksi Neo4j."
                )


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
