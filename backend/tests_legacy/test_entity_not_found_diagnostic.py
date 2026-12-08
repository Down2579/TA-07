
"""
TuturIn - Entity Not Found Diagnostic
Purpose:
Identify whether QuestionParser correctly extracts
an unknown ego name before EntityResolver is called.
"""

from nlp.ollama_client import OllamaClient
from nlp.question_parser import QuestionParser


def main():

    print("=" * 70)
    print("TUTURIN - ENTITY NOT FOUND DIAGNOSTIC")
    print("=" * 70)

    ollama = OllamaClient()

    health = ollama.health_check()

    if not health.get("model_available", False):
        raise RuntimeError("Qwen model is unavailable.")

    parser = QuestionParser(
        ollama_client=ollama
    )

    questions = [
        "Saya NamaTidakTerdaftarTuturIn, apa hubungan saya dengan Hariara?",
        "Saya Hutagurgur, apa hubungan saya dengan Hariara?",
    ]

    for index, question in enumerate(questions, start=1):

        print("\n" + "=" * 70)
        print(f"TEST {index}")
        print("=" * 70)

        print("QUESTION:", question)

        result = parser.parse(question)

        print("\nPARSER STATUS:")
        print(result.get("status"))

        extraction = result.get("extraction", {})

        print("\nEXTRACTION:")
        print("Intent:", extraction.get("intent"))
        print("Ego Name:", extraction.get("ego_name"))
        print("Target Name:", extraction.get("target_name"))
        print("Ego Reference:", extraction.get("ego_reference"))
        print("Target Reference:", extraction.get("target_reference"))
        print("Needs Clarification:", extraction.get("needs_clarification"))
        print("Clarification Reason:", extraction.get("clarification_reason"))

        print("\nFULL RESULT:")
        print(result)


if __name__ == "__main__":
    main()
