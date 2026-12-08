
import pytest

from nlp.knowledge_response_generator import (
    KnowledgeResponseGenerator,
)


class MockOllamaClient:

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = 0

    def chat(self, **kwargs):
        self.calls += 1

        if self.error:
            raise self.error

        return self.response


KNOWLEDGE = [
    {
        "id": "PT011",
        "kategori": "istilah_kekerabatan",
        "judul": "Pengertian Hula-hula",
        "isi": (
            "Hula-hula merupakan pihak keluarga "
            "yang memberikan perempuan dalam hubungan "
            "perkawinan menurut adat Batak Toba."
        ),
        "sumber": "Sumber pengujian",
        "url": "https://example.com",
        "cakupan": "Batak Toba",
        "status_verifikasi": "terverifikasi",
    },
    {
        "id": "PT012",
        "kategori": "istilah_kekerabatan",
        "judul": "Pengertian Dongan Tubu",
        "isi": (
            "Dongan Tubu merupakan kelompok kerabat "
            "yang memiliki hubungan satu marga."
        ),
        "sumber": "Sumber pengujian",
        "url": "https://example.com",
        "cakupan": "Batak Toba",
        "status_verifikasi": "terverifikasi",
    },
]


def make_response(
    answer,
    ids,
    sufficient=True,
):
    import json

    return {
        "success": True,
        "model": "qwen3:4b-instruct-2507-q4_K_M",
        "content": json.dumps({
            "answer": answer,
            "used_knowledge_ids": ids,
            "context_sufficient": sufficient,
        }),
        "done": True,
        "total_duration": 100,
        "prompt_eval_count": 100,
        "eval_count": 50,
    }


def test_successful_generation():

    client = MockOllamaClient(
        response=make_response(
            "Hula-hula merupakan pihak keluarga "
            "yang memberikan perempuan dalam perkawinan.",
            ["PT011"],
        )
    )

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Apa itu Hula-hula?",
        knowledge_results=KNOWLEDGE,
    )

    assert result["success"] is True
    assert result["source"] == "QWEN"
    assert result["used_knowledge_ids"] == ["PT011"]
    assert result["context_sufficient"] is True
    assert result["fallback_used"] is False
    assert client.calls == 1


def test_unknown_knowledge_id_rejected():

    client = MockOllamaClient(
        response=make_response(
            "Jawaban pengujian.",
            ["PT999"],
        )
    )

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Apa itu Hula-hula?",
        knowledge_results=KNOWLEDGE,
    )

    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert result["validation"]["valid"] is False


def test_empty_knowledge_fallback():

    client = MockOllamaClient()

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Apa itu Partuturan?",
        knowledge_results=[],
    )

    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert client.calls == 0


def test_ollama_error_fallback():

    client = MockOllamaClient(
        error=RuntimeError("Simulated Ollama error")
    )

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Apa itu Hula-hula?",
        knowledge_results=KNOWLEDGE,
    )

    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert result["sources"][0]["knowledge_id"] == "PT011"


def test_insufficient_context():

    client = MockOllamaClient(
        response=make_response(
            "Informasi yang tersedia belum cukup.",
            ["PT011"],
            sufficient=False,
        )
    )

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Jelaskan sejarah lengkap Hula-hula.",
        knowledge_results=KNOWLEDGE,
    )

    assert result["source"] == "QWEN"
    assert result["context_sufficient"] is False
    assert result["fallback_used"] is False


def test_invalid_question():

    client = MockOllamaClient()

    generator = KnowledgeResponseGenerator(client)

    with pytest.raises(ValueError):

        generator.generate(
            question=" ",
            knowledge_results=KNOWLEDGE,
        )


def test_invalid_knowledge_input():

    client = MockOllamaClient()

    generator = KnowledgeResponseGenerator(client)

    with pytest.raises(ValueError):

        generator.generate(
            question="Apa itu Hula-hula?",
            knowledge_results="invalid",
        )


def test_source_metadata_preserved():

    client = MockOllamaClient(
        response=make_response(
            "Hula-hula merupakan pihak pemberi perempuan.",
            ["PT011"],
        )
    )

    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question="Apa itu Hula-hula?",
        knowledge_results=KNOWLEDGE,
    )

    assert len(result["sources"]) == 1
    assert result["sources"][0]["knowledge_id"] == "PT011"
    assert result["sources"][0]["sumber"] == "Sumber pengujian"
    assert result["sources"][0]["url"] == "https://example.com"
