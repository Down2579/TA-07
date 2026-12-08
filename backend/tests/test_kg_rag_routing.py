"""Acceptance cases use an intentionally incorrect parser intent and a controlled graph."""
import json
from unittest.mock import Mock

import pytest

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.knowledge_response_generator import KnowledgeResponseGenerator
from nlp.question_parser import QuestionParser
from nlp.response_generator import ResponseGenerator
from pipeline.conversation_pipeline import ConversationPipeline
from pipeline.inference_pipeline import InferencePipeline
from tests.test_iteration4_graph_pipeline import FakeRetriever
from tests.test_ito_husband import family
from tuturin_rule_engine import PartuturanRuleEngine


DOC = "knowledge:PT034"
MIXED = "Apa itu Tunggane dan siapa yang disebut Tunggane dalam hubungan saya dengan Ama Qelyn?"


def reply(value):
    return {"success": True, "content": json.dumps(value), "model": "fixture"}


def application(intent="RELATIONSHIP_QUERY", reverse=False):
    llm = Mock()
    parser_type = {"RELATIONSHIP_QUERY": "DIRECT_RELATIONSHIP", "GENERAL_KNOWLEDGE": "CONCEPT_EXPLANATION",
                   "OTHER": "OTHER"}[intent]
    llm.chat.return_value = reply(dict(intent=intent, question_type=parser_type, ego_name=None,
        target_name=None, ego_reference="UNKNOWN", target_reference="UNKNOWN", needs_clarification=False,
        clarification_reason=""))
    resolver = Mock()
    ids = ["P151", "P205", "P501", "P509"]
    if reverse:
        ids.reverse()
    data = family("MMFM" if reverse else "MFMM", "UDS" if reverse else "SUD", ids)
    resolver.resolve_many.return_value = {
        role: {"status": "RESOLVED", "person_id": pid} for role, pid in (("ego", ids[0]), ("target", ids[-1]))}
    writer = Mock()
    writer.chat.return_value = reply(dict(answer="Menurut dokumen, {{bukti}}", passage="lengkap",
                                          used_knowledge_ids=[DOC], context_sufficient=True))
    app = ConversationPipeline(QuestionParser(llm), resolver, InferencePipeline(FakeRetriever(data)),
                               ResponseGenerator(Mock()), PartuturanKnowledgeBase(), KnowledgeResponseGenerator(writer))
    return app, resolver, writer


@pytest.mark.parametrize("question", ["Apa itu Tunggane?", "Apa makna Tunggane dalam Partuturan?"])
def test_definition_uses_document(question):
    app, resolver, writer = application()
    result = app.run(question)
    assert result["status"] == "GENERAL_QUERY"
    assert result["response"]["source"] == "QWEN"
    assert result["knowledge"]["used_knowledge_ids"] == [DOC]
    source, = result["knowledge"]["sources"]
    assert (source["knowledge_id"], source["source_type"]) == (DOC, "knowledge_document")
    resolver.resolve_many.assert_not_called()
    writer.chat.assert_called_once()


@pytest.mark.parametrize("question,reverse,rule", [
    ("Apa hubungan Ama Very dengan Ama Qelyn?", False, "PT027-R01"),
    ("Apakah Ama Very adalah Tunggane dari Ama Qelyn?", True, "PT027-R02")])
def test_personal_query_preserves_rule(question, reverse, rule):
    app, resolver, writer = application("GENERAL_KNOWLEDGE", reverse)
    result = app.run(question)
    names = ["Ama Very", "Ama Qelyn"]
    if reverse:
        names.reverse()
    resolver.resolve_many.assert_called_once_with(dict(zip(("ego", "target"), names)))
    assert (result["status"], result["inference"]["status"]) == ("COMPLETED", "MATCH_FOUND")
    assert result["inference"]["result"]["selected_term_id"] == "PT027"
    assert [(h["rule_id"], bool(h["fact_id"]), bool(h["path_id"])) for h in result["evidence_items"]] == [
        (rule, True, True)]
    writer.chat.assert_not_called()


@pytest.mark.parametrize("q,intent,status", [
    ("Apa hubungan saya dengan dia?", "GENERAL_KNOWLEDGE", "NEEDS_CLARIFICATION"),
    (MIXED, "GENERAL_KNOWLEDGE", "NEEDS_CLARIFICATION"),
    (MIXED, "RELATIONSHIP_QUERY", "NEEDS_CLARIFICATION"),
    ("Apa itu fotosintesis?", "OTHER", "UNSUPPORTED_INTENT")])
def test_neither_service_called(q, intent, status):
    app, resolver, writer = application(intent)
    assert app.run(q)["status"] == status
    resolver.resolve_many.assert_not_called()
    writer.chat.assert_not_called()


def test_corpus_namespace_and_two_definitions():
    kb = PartuturanKnowledgeBase()
    docs = kb.get_all_knowledge()
    assert len({d["id"] for d in docs}) == len(docs) == 54
    assert all(d["id"].startswith("knowledge:") for d in docs)
    doc = kb.get_knowledge_by_id(DOC)
    assert doc == kb.get_knowledge_by_id("PT034")
    assert doc["term_id"] == "PT027"
    assert "saudara laki-laki istrinya" in doc["isi"]
    assert "suami dari perempuan" in doc["isi"] and "bukan saudara kandung" in doc["isi"]
    assert PartuturanRuleEngine().get_term("PT034")["term_name"] == "Opung Suhut"


@pytest.mark.parametrize("scenario", ["insufficient", "empty", "unsafe_generator", "invalid_validation",
                                      "unknown_citation"])
def test_pipeline_discards_unsupported_answer(scenario):
    app, _, writer = application()
    if scenario == "empty":
        app.knowledge_base = Mock(search=Mock(return_value=[]))
    elif scenario == "insufficient":
        writer.chat.return_value = reply(dict(answer="KLAIM", context_sufficient=False, used_knowledge_ids=[]))
    else:
        key = DOC if scenario != "unknown_citation" else "PT034"
        payload = dict(success=True, answer="KLAIM", context_sufficient=scenario != "unsafe_generator",
                       validation={"valid": scenario != "invalid_validation"}, used_knowledge_ids=[key],
                       sources=[{"knowledge_id": key}], source="QWEN")
        app.knowledge_response_generator = Mock(generate=Mock(return_value=payload))
    out = app.run("Apa itu Tunggane?")
    assert out["status"] == ("KNOWLEDGE_RESPONSE_ERROR" if scenario in ("invalid_validation", "unknown_citation")
                             else "KNOWLEDGE_INSUFFICIENT")
    assert "KLAIM" not in out["answer"] and not out["knowledge"]["used_knowledge_ids"]
    assert not out["knowledge"]["sources"]
    if scenario == "empty":
        writer.chat.assert_not_called()


def test_generation_error_can_quote_exact_verified_definition():
    app, _, writer = application()
    writer.chat.return_value = reply(dict(answer="KLAIM", context_sufficient=True, used_knowledge_ids=["PT034"]))
    result = app.run("Apa itu Tunggane?")
    assert result["response"]["source"] == "DETERMINISTIC"
    assert result["knowledge"]["used_knowledge_ids"] == [DOC]
    assert app.knowledge_base.get_knowledge_by_id(DOC)["isi"] in result["answer"]
    assert "KLAIM" not in result["answer"]


# ============================================================
# REGRESSION TEST: BATak KNOWLEDGE RETRIEVAL
# PT011-PT013 DAN PT018
# ============================================================

@pytest.fixture
def batak_kb():
    return PartuturanKnowledgeBase()


@pytest.mark.parametrize(
    "question, expected_ids",
    [
        (
        "Apa itu Dalihan Na Tolu?",
        {"knowledge:PT018"},
        ),
        (
            "Apa saja unsur Dalihan Na Tolu?",
            {
                "knowledge:PT011",
                "knowledge:PT012",
                "knowledge:PT013",
            },
        ),
        (
            "Apa pengertian Hula-hula?",
            {"knowledge:PT011"},
        ),
        (
            "Apa pengertian Dongan Tubu?",
            {"knowledge:PT012"},
        ),
        (
            "Apa pengertian Boru?",
            {"knowledge:PT013"},
        ),
        (
            "Apa peran masing-masing unsur Dalihan Na Tolu?",
            {"knowledge:PT018"},
        ),
        (
            "Apa tugas Hula-hula dalam pesta adat?",
            {"knowledge:PT018"},
        ),
        (
            "Apa fungsi Hula-hula?",
            {"knowledge:PT018"},
        ),
        (
            "Apa peran Dongan Tubu dalam ulaon adat?",
            {"knowledge:PT018"},
        ),
        (
            "Apa fungsi Dongan Sabutuha?",
            {"knowledge:PT018"},
        ),
        (
            "Apa fungsi Boru dalam adat Batak?",
            {"knowledge:PT018"},
        ),
        (
            "Apa kedudukan Hula-hula dalam Dalihan Na Tolu?",
            {"knowledge:PT018"},
        ),
        (
            "Bagaimana hubungan ketiga unsur Dalihan Na Tolu?",
            {"knowledge:PT018"},
        ),
        (
            "Apa hubungan antara Hula-hula dan Boru?",
            {"knowledge:PT018"},
        ),
        (
            "Jelaskan tentang Dalihan Na Tolu.",
            {"knowledge:PT018"},
        ),
    ],
    ids=[
        "pengertian-dalihan-na-tolu",
        "unsur-dalihan-na-tolu",
        "pengertian-hula-hula",
        "pengertian-dongan-tubu",
        "pengertian-boru",
        "peran-seluruh-unsur",
        "tugas-hula-hula",
        "fungsi-hula-hula",
        "peran-dongan-tubu",
        "fungsi-dongan-sabutuha",
        "fungsi-boru",
        "kedudukan-hula-hula",
        "hubungan-ketiga-unsur",
        "hubungan-hula-hula-dan-boru",
        "penjelasan-dalihan-na-tolu",
    ],
)
def test_dalihan_knowledge_retrieval(
    batak_kb,
    question,
    expected_ids,
):
    results = batak_kb.search(question)

    actual_ids = {
        doc["id"]
        for doc in results
    }

    assert actual_ids == expected_ids, (
        f"\nPertanyaan: {question}"
        f"\nExpected: {expected_ids}"
        f"\nActual: {actual_ids}"
    )

@pytest.mark.parametrize(
    "question, expected_id",
    [
        (
            "Apa arti Hula-hula dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT011",
        ),
        (
            "Apa arti Dongan Tubu dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT012",
        ),
        (
            "Apa arti Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT013",
        ),
        (
            "Apa arti Angkang Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT023",
        ),
        (
            "Apa arti Anggi Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT024",
        ),
        (
            "Apa arti Simatua Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT032",
        ),
        (
            "Apa arti Pahompu Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT042",
        ),
        (
            "Apa arti Opung Boru dalam hubungan kekerabatan Batak Toba?",
            "knowledge:PT045",
        ),
    ],
    ids=[
        "arti-hula-hula",
        "arti-dongan-tubu",
        "arti-boru",
        "arti-angkang-boru",
        "arti-anggi-boru",
        "arti-simatua-boru",
        "arti-pahompu-boru",
        "arti-opung-boru",
    ],
)
def test_definition_questions_with_kinship_context_do_not_route_to_pt018(
    batak_kb,
    question,
    expected_id,
):
    results = batak_kb.search(question)

    actual_ids = {
        doc["id"]
        for doc in results
    }

    assert expected_id in actual_ids, (
        f"\nPertanyaan: {question}"
        f"\nExpected: {expected_id}"
        f"\nActual: {actual_ids}"
    )

    assert "knowledge:PT018" not in actual_ids

@pytest.mark.parametrize(
    "question",
    [
        "Apa tugas dalam pesta adat?",
        "Apa fungsi dalam adat Batak?",
        "Bagaimana hubungan dalam keluarga Batak?",
    ],
    ids=[
        "tugas-tanpa-konteks",
        "fungsi-tanpa-unsur",
        "hubungan-keluarga-umum",
    ],
)

def test_ambiguous_questions_do_not_retrieve_pt018(
    batak_kb,
    question,
):
    results = batak_kb.search(question)

    actual_ids = {
        doc["id"]
        for doc in results
    }

    assert "knowledge:PT018" not in actual_ids
    assert results == []
