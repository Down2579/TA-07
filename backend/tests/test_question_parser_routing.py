import json
from unittest.mock import Mock

import pytest

from nlp.question_parser import QuestionParser
from nlp.relationship_query_normalizer import routing_hint


def make_parser(intent="GENERAL_KNOWLEDGE"):
    question_type = {
        "RELATIONSHIP_QUERY": "DIRECT_RELATIONSHIP",
        "GENERAL_KNOWLEDGE": "CONCEPT_EXPLANATION",
        "OTHER": "OTHER",
        "UNCLEAR": "UNCLEAR",
    }[intent]

    llm = Mock()
    llm.chat.return_value = {
        "success": True,
        "content": json.dumps({
            "intent": intent,
            "question_type": question_type,
            "ego_name": None,
            "target_name": None,
            "ego_reference": "UNKNOWN",
            "target_reference": "UNKNOWN",
            "needs_clarification": False,
            "clarification_reason": "",
        }),
        "model": "fixture",
    }

    return QuestionParser(llm)


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Apa itu fotosintesis?", "OTHER"),
        ("Bagaimana cara menghitung integral?", "OTHER"),
        ("Jelaskan itu.", "UNCLEAR"),
        (
            "Apa makna ulos ragidup dalam adat Batak Toba?",
            "GENERAL_KNOWLEDGE",
        ),
        ("Apa itu Hula-hula?", "GENERAL_KNOWLEDGE"),
        (
            "Apa saja unsur Dalihan Na Tolu?",
            "GENERAL_KNOWLEDGE",
        ),
        (
            "Apa hubungan saya dengan dia?",
            "UNCLEAR",
        ),
    ],
)
def test_routing_hint_expected_classification(question, expected):
    result = routing_hint(question)

    assert result is not None
    assert result[0] == expected


@pytest.mark.parametrize(
    "question, expected_intent, expected_status",
    [
        (
            "Apa itu fotosintesis?",
            "OTHER",
            "UNSUPPORTED_INTENT",
        ),
        (
            "Bagaimana cara menghitung integral?",
            "OTHER",
            "UNSUPPORTED_INTENT",
        ),
        (
            "Jelaskan itu.",
            "UNCLEAR",
            "NEEDS_CLARIFICATION",
        ),
        (
            "Apa makna ulos ragidup dalam adat Batak Toba?",
            "GENERAL_KNOWLEDGE",
            "GENERAL_QUERY",
        ),
    ],
)
def test_parser_applies_routing_hint(
    question,
    expected_intent,
    expected_status,
):
    parser = make_parser()

    result = parser.parse(question, user_context={})

    assert result["success"] is True
    assert result["status"] == expected_status
    assert result["extraction"]["intent"] == expected_intent


def test_existing_kinship_definition_remains_general_knowledge():
    parser = make_parser()

    result = parser.parse("Apa itu Hula-hula?", user_context={})

    assert result["status"] == "GENERAL_QUERY"
    assert result["extraction"]["intent"] == "GENERAL_KNOWLEDGE"


def test_existing_relationship_clarification_remains_unclear():
    parser = make_parser()

    result = parser.parse(
        "Apa hubungan saya dengan dia?",
        user_context={},
    )

    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["extraction"]["intent"] == "UNCLEAR"
