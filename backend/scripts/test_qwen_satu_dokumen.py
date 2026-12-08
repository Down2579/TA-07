import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
import json
import time

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.ollama_client import OllamaClient
from nlp.knowledge_response_generator import KnowledgeResponseGenerator


def main():
    kb = PartuturanKnowledgeBase()

    # PT001 sebagai pengujian awal.
    doc = kb.get_knowledge_by_id("PT001")

    if not doc:
        raise RuntimeError("Dokumen PT001 tidak ditemukan.")

    question = f"Apa yang dimaksud dengan {doc['judul'].replace('Pengertian ', '')} dalam Partuturan Batak Toba?"

    print("\n========== KONFIGURASI QWEN ==========")

    client = OllamaClient(timeout=180)
    health = client.health_check()

    print("Server       :", health["server"])
    print("Model        :", health["model"])
    print("Model tersedia:", health["model_available"])

    if not health["model_available"]:
        raise RuntimeError("Model Qwen tidak tersedia di Ollama.")

    generator = KnowledgeResponseGenerator(client)

    print("\n========== PERTANYAAN ==========")
    print(question)

    print("\n========== DOKUMEN SUMBER ==========")
    print("ID     :", doc["id"])
    print("Judul  :", doc["judul"])
    print("Isi    :", doc["isi"])
    print("Status :", doc.get("status_verifikasi"))

    print("\n========== GENERASI JAWABAN ==========")

    started = time.perf_counter()

    result = generator.generate(
        question=question,
        knowledge_results=[doc],
    )

    elapsed = time.perf_counter() - started

    print("Durasi          :", round(elapsed, 2), "detik")
    print("Success         :", result.get("success"))
    print("Source          :", result.get("source"))
    print("Model           :", result.get("model"))
    print("Fallback        :", result.get("fallback_used"))
    print("Context sufficient:", result.get("context_sufficient"))
    print("Used IDs        :", result.get("used_knowledge_ids"))

    print("\n========== JAWABAN AKHIR ==========")
    print(result.get("answer"))

    print("\n========== VALIDASI ==========")
    print(json.dumps(
        result.get("validation"),
        ensure_ascii=False,
        indent=2,
    ))

    print("\n========== METADATA OLLAMA ==========")
    print(json.dumps(
        result.get("ollama_metadata"),
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
