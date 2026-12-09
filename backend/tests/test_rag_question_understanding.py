import json
from unittest.mock import Mock

import pytest

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.question_parser import QuestionParser
from nlp.relationship_query_normalizer import (
    extract_knowledge_topics,
    routing_hint,
)


def _reply(payload):
    return {
        "success": True,
        "content": json.dumps(payload, ensure_ascii=False),
        "model": "test-fixture",
    }


@pytest.mark.parametrize("question", [
    "Nantulang itu siapa?",
    "Lae itu siapa?",
    "Siapa itu Lae?",
    "Apa hubungan Bou dengan ayah?",
    "Apa arti Amang dalam keluarga Batak Toba?",
    "Siapa yang bisa dipanggil Ito?",
    "Kalau saudara laki-laki ibu saya, saya memanggilnya apa?",
])
def test_known_knowledge_question_routes_without_llm(question):
    client = Mock()
    result = QuestionParser(client).parse(question)
    assert result["success"] is True
    assert result["status"] == "GENERAL_QUERY"
    assert result["extraction"]["intent"] == "GENERAL_KNOWLEDGE"
    client.chat.assert_not_called()


@pytest.mark.parametrize("question,expected", [
    ("Apa perbedaan Tulang dan Namboru?", ["tulang", "namboru"]),
    ("Apa perbedaan Bere dan Ibebere?", ["bere", "ibebere"]),
    ("Apa perbedaan Tarombo dan Martarombo?", ["tarombo", "martarombo"]),
    ("Apa perbedaan Inang Tua dan Inang Uda?", ["inang tua", "inang uda"]),
    ("Apa arti Ripe dan Dongan Saripe?", ["ripe", "dongan saripe"]),
    ("Apa perbedaan Opung Suhut dan Opung Bao?", ["opung suhut", "opung bao"]),
])
def test_multi_concept_extraction(question, expected):
    assert extract_knowledge_topics(question) == expected
    assert routing_hint(question) == ("GENERAL_KNOWLEDGE", "")


@pytest.mark.parametrize("question,expected_ids", [
    ("Apa perbedaan Tulang dan Namboru?", {"knowledge:PT001", "knowledge:PT005"}),
    ("Apa perbedaan Bere dan Ibebere?", {"knowledge:PT014", "knowledge:PT039"}),
    ("Apa perbedaan Tarombo dan Martarombo?", {"knowledge:PT019", "knowledge:PT020"}),
    ("Apa perbedaan Inang Tua dan Inang Uda?", {"knowledge:PT029", "knowledge:PT030"}),
    ("Apa perbedaan Opung Suhut dan Opung Bao?", {"knowledge:PT046", "knowledge:PT047"}),
])
def test_each_comparison_concept_retrieves_its_document(question, expected_ids):
    kb = PartuturanKnowledgeBase()
    found = set()
    for topic in extract_knowledge_topics(question):
        found.update(
            doc["id"]
            for doc in kb.search(f"Apa itu {topic}?", limit=5)
        )
    assert expected_ids <= found


def test_named_person_relationship_is_not_routed_to_rag():
    question = "Apa hubungan Ama Very dengan Bou?"
    assert routing_hint(question) == ("RELATIONSHIP_QUERY", "")

    client = Mock()
    client.chat.return_value = _reply({
        "intent": "GENERAL_KNOWLEDGE",
        "ego_name": None,
        "target_name": None,
        "ego_reference": "UNKNOWN",
        "target_reference": "UNKNOWN",
        "question_type": "CONCEPT_EXPLANATION",
        "needs_clarification": False,
        "clarification_reason": "",
    })
    result = QuestionParser(client).parse(question)
    assert result["extraction"]["intent"] == "RELATIONSHIP_QUERY"
    assert result["status"] == "PARSED"


@pytest.mark.parametrize("question,expected_ids", [
    ("Apa perbedaan Tulang dan Namboru?", {"knowledge:PT001", "knowledge:PT005"}),
    ("Apa perbedaan Bere dan Ibebere?", {"knowledge:PT014", "knowledge:PT039"}),
    ("Apa perbedaan Inang Tua dan Inang Uda?", {"knowledge:PT029", "knowledge:PT030"}),
])
def test_full_pipeline_retrieves_both_comparison_documents_without_kg(question, expected_ids):
    from tests.test_kg_rag_routing import application

    app, resolver, _ = application()
    result = app.run(question)
    retrieved_ids = {
        doc["id"] for doc in result.get("knowledge", {}).get("results", [])
    }
    assert expected_ids <= retrieved_ids
    resolver.resolve_many.assert_not_called()
