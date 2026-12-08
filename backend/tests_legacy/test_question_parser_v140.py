
import pytest

from nlp.question_parser import QuestionParser


class FakeOllamaClient:

    def __init__(self, content):

        self.content = content

    def chat(self, **kwargs):

        return {
            "success": True,
            "model": "fake-model",
            "content": self.content,
            "prompt_eval_count": 10,
            "eval_count": 20,
        }


def make_payload(
    intent="RELATIONSHIP_QUERY",
    ego_name=None,
    target_name=None,
    ego_reference="USER_REFERENCE",
    target_reference="EXPLICIT_NAME",
    question_type="DIRECT_RELATIONSHIP",
):

    return {
        "intent": intent,
        "ego_name": ego_name,
        "target_name": target_name,
        "ego_reference": ego_reference,
        "target_reference": target_reference,
        "question_type": question_type,
        "needs_clarification": False,
        "clarification_reason": "",
    }


@pytest.fixture
def parser():

    return QuestionParser(
        ollama_client=FakeOllamaClient("{}")
    )


# ======================================================
# TEST EGO RECOVERY
# ======================================================

@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "Saya Hutagurgur, apa hubungan saya dengan Hariara?",
            "Hutagurgur",
        ),
        (
            "Saya adalah Hutagurgur, apa hubungan saya dengan Hariara?",
            "Hutagurgur",
        ),
        (
            "Saya bernama Hutagurgur, apa hubungan saya dengan Hariara?",
            "Hutagurgur",
        ),
        (
            "Saya ingin tahu hubungan Hutagurgur dengan Hariara.",
            None,
        ),
    ],
)
def test_ego_recovery(parser, question, expected):

    result = parser._extract_ego_from_question(question)

    assert result == expected


# ======================================================
# TEST TARGET RECOVERY
# ======================================================

@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "Apa hubungan saya dengan Hariara?",
            "Hariara",
        ),
        (
            "Bagaimana hubungan saya dengan Hutagurgur?",
            "Hutagurgur",
        ),
        (
            "Apa hubungan Hariara dengan Hutagurgur?",
            "Hutagurgur",
        ),
        (
            "Apa hubungan saya dengan dia?",
            None,
        ),
        (
            "Apa hubungan saya dengan keluarga saya?",
            None,
        ),
        (
            "Apa hubungan saya dengan siapa?",
            None,
        ),
    ],
)
def test_target_recovery(parser, question, expected):

    result = parser._extract_target_from_question(question)

    assert result == expected


# ======================================================
# TEST CONTEXT-AWARE PRONOUN DETECTION
# ======================================================

def test_user_reference_detection(parser):

    assert parser._detect_user_reference(
        "Apa hubungan saya dengan Hariara?"
    )

    assert not parser._detect_user_reference(
        "Saya ingin belajar tentang partuturan."
    )


def test_target_pronoun_detection(parser):

    assert parser._detect_target_pronoun(
        "Apa hubungan saya dengan dia?"
    )

    assert not parser._detect_target_pronoun(
        "Dia sedang belajar tentang partuturan."
    )


# ======================================================
# TEST OUTPUT CONSISTENCY
# ======================================================

def test_explicit_ego_recovery(parser):

    payload = make_payload(
        ego_name=None,
        target_name="Hariara",
        ego_reference="USER_REFERENCE",
    )

    result = parser._validate_output(
        payload,
        "Saya Hutagurgur, apa hubungan saya dengan Hariara?",
    )

    assert result["ego_name"] == "Hutagurgur"
    assert result["ego_reference"] == "EXPLICIT_NAME"
    assert result["target_name"] == "Hariara"
    assert result["needs_clarification"] is False


def test_context_ego_resolution(parser):

    payload = make_payload(
        ego_name=None,
        target_name="Hariara",
        ego_reference="USER_REFERENCE",
    )

    result = parser._validate_output(
        payload,
        "Apa hubungan saya dengan Hariara?",
        user_context={
            "ego_name": "Hutagurgur",
        },
    )

    assert result["ego_name"] == "Hutagurgur"
    assert result["context_used"] is True
    assert result["needs_clarification"] is False


def test_missing_ego_requires_clarification(parser):

    payload = make_payload(
        ego_name=None,
        target_name="Hariara",
        ego_reference="UNKNOWN",
    )

    result = parser._validate_output(
        payload,
        "Apa hubungan seseorang dengan Hariara?",
    )

    assert result["needs_clarification"] is True
    assert result["ego_name"] is None


def test_missing_target_requires_clarification(parser):

    payload = make_payload(
        ego_name="Hutagurgur",
        target_name=None,
        ego_reference="EXPLICIT_NAME",
        target_reference="UNKNOWN",
    )

    result = parser._validate_output(
        payload,
        "Apa hubungan Hutagurgur dengan seseorang?",
    )

    assert result["needs_clarification"] is True
    assert result["target_name"] is None


def test_general_knowledge_does_not_require_identity(parser):

    payload = make_payload(
        intent="GENERAL_KNOWLEDGE",
        ego_name=None,
        target_name=None,
        ego_reference="UNKNOWN",
        target_reference="UNKNOWN",
        question_type="CONCEPT_EXPLANATION",
    )

    result = parser._validate_output(
        payload,
        "Apa pengertian Dalihan Natolu?",
    )

    assert result["needs_clarification"] is False
    assert result["ego_name"] is None
    assert result["target_name"] is None


def test_invalid_schema_is_rejected(parser):

    payload = make_payload()

    payload["unexpected_field"] = "invalid"

    with pytest.raises(ValueError):

        parser._validate_output(
            payload,
            "Apa hubungan saya dengan Hariara?",
        )


def test_inconsistent_intent_is_rejected(parser):

    payload = make_payload(
        intent="GENERAL_KNOWLEDGE",
        question_type="DIRECT_RELATIONSHIP",
    )

    with pytest.raises(ValueError):

        parser._validate_output(
            payload,
            "Apa pengertian partuturan?",
        )
