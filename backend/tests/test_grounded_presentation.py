import pytest
from knowledge.claim_grounding import natural_sentence
"""Answer generation must preserve the decision even when the writer fails."""
from tests.test_evidence_explanation import supported
from tests.test_kg_rag_routing import application
from tests.test_claim_grounding import generate


def test_pair_answer_uses_bound_named_path_and_keeps_decision_on_failure():
    app, _, _ = application()
    writer = app.response_generator.ollama_client
    writer.chat.side_effect = supported
    q = "Apa hubungan Ama Very dengan Ama Qelyn?"
    result = app.run(q, {})
    assert result["response"]["source"] == "QWEN"
    assert result["explanation"]["validation"] == "SUPPORTED_CLAIMS"
    assert "Ama Very" in result["answer"] and "PT027-R01" in result["answer"]
    writer.chat.side_effect = ConnectionError()
    fallback = app.run(q, {})
    assert fallback["response"]["fallback_used"]
    assert "Tunggane" in fallback["answer"] and "PT027-R01" in fallback["answer"]
    assert fallback["evidence_items"] == result["evidence_items"]


def test_definition_rephrasing_preserves_actors_and_quote():
    doc = dict(id="knowledge:example", judul="Pengertian Contoh",
               isi="Contoh merupakan sebutan yang digunakan oleh seorang laki-laki untuk menyebut X.",
               status_verifikasi="terverifikasi")
    r = generate("Apa itu Contoh?", [doc], ids=[doc["id"]])
    assert r["source"] == "QWEN" and r["answer"] == "Seorang laki-laki menggunakan sapaan Contoh untuk menyebut X."
    assert r["validation"]["claims"][0]["quote"] == doc["isi"]


def test_two_definitions_require_support_for_both_topics():
    from knowledge.claim_grounding import verify_answer
    from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
    from tests.test_kg_rag_routing import reply
    app, _, writer = application()
    kb = PartuturanKnowledgeBase()
    docs = [kb.get_knowledge_by_id(key) for key in ("PT049", "PT034")]
    ids = [doc["id"] for doc in docs]
    writer.chat.return_value = reply(dict(answer="{{bukti}}", used_knowledge_ids=ids,
                                          context_sufficient=True, passage="lengkap"))
    question = "Apa itu Ito Mangulak dan Tunggane?"
    out = app.run(question, {})
    assert out["status"] == "GENERAL_QUERY" and out["response"]["source"] == "QWEN"
    assert {c["knowledge_id"] for c in out["response"]["validation"]["claims"]} == set(ids)
    assert not verify_answer(out["answer"] + " Tambahan.", question, docs, ids)
    assert not verify_answer(out["answer"], question, docs[:1], ids)


def test_ceremony_question_with_unsupported_premise_abstains_before_writer():
    app, resolver, writer = application("OTHER")
    out = app.run("Apakah Tunggane wajib hadir di pesta?", {})
    assert out["status"] == "KNOWLEDGE_INSUFFICIENT"
    assert out["knowledge"]["used_knowledge_ids"] == []
    resolver.resolve_many.assert_not_called()
    writer.chat.assert_not_called()

@pytest.mark.parametrize(
    "source, expected",
    [
        (
            "Contoh merupakan sebutan yang digunakan oleh seorang laki-laki untuk menyebut X.",
            "Seorang laki-laki menggunakan sapaan Contoh untuk menyebut X.",
        ),
        (
            "Contoh merupakan istilah yang digunakan oleh seorang anak untuk menyebut Y.",
            "Istilah Contoh digunakan oleh seorang anak untuk menyebut Y.",
        ),
        (
            "Contoh merupakan sebutan untuk saudara laki-laki dari istri.",
            "Contoh adalah sebutan untuk saudara laki-laki dari istri.",
        ),
        (
            "Contoh merupakan istilah untuk menjelaskan hubungan kekerabatan.",
            "Istilah Contoh digunakan untuk menjelaskan hubungan kekerabatan.",
        ),
        (
            "Contoh merupakan hubungan antara dua orang dalam keluarga.",
            "Contoh adalah hubungan antara dua orang dalam keluarga.",
        ),
    ],
)
def test_natural_sentence_handles_different_definition_patterns(
    source,
    expected,
):
    doc = {
        "id": "knowledge:example",
        "judul": "Pengertian Contoh",
        "isi": source,
        "status_verifikasi": "terverifikasi",
    }

    result = natural_sentence(source, doc)

    assert result == expected