
from nlp.ollama_client import OllamaClient


def main():

    client = OllamaClient()

    print("=" * 65)
    print("TUTURIN - OLLAMA CLIENT TEST")
    print("=" * 65)

    # Test 1: Server and model
    print("\nTEST 1 - HEALTH CHECK")

    health = client.health_check()

    print("SERVER:", health["server"])
    print("MODEL:", health["model"])
    print("MODEL AVAILABLE:", health["model_available"])
    print("AVAILABLE MODELS:", health["available_models"])

    if not health["model_available"]:
        print("\nERROR: Model yang dikonfigurasi tidak ditemukan.")
        return

    # Test 2: Chat
    print("\nTEST 2 - CHAT")

    response = client.chat(
        messages=[
            {
                "role": "system",
                "content": (
                    "Anda adalah asisten sistem TuturIn. "
                    "Jawab menggunakan bahasa Indonesia."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Jelaskan secara singkat apa itu "
                    "hubungan saudara kandung."
                ),
            },
        ],
        temperature=0.1,
        think=False,
    )

    print("SUCCESS:", response["success"])
    print("MODEL:", response["model"])
    print("RESPONSE:")
    print(response["content"])

    print("\nTOKEN INFORMATION:")
    print("PROMPT TOKENS:", response["prompt_eval_count"])
    print("GENERATED TOKENS:", response["eval_count"])

    print("\n" + "=" * 65)
    print("OLLAMA CLIENT TEST COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
