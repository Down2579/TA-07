
"""
TuturIn Conversation Pipeline Tests
Version: 1.0.0

Integration tests using mock dependencies.
"""

from pipeline.conversation_pipeline import ConversationPipeline


# =============================================================
# MOCK COMPONENTS
# =============================================================

class MockQuestionParser:

    def __init__(self, result=None):
        self.result = result
        self.called = False

    def parse(self, question, user_context=None):
        self.called = True

        return self.result


class MockEntityResolver:

    def __init__(self, result=None):
        self.result = result
        self.called = False
        self.last_input = None

    def resolve_many(self, entities):
        self.called = True
        self.last_input = entities

        return self.result


class MockInferencePipeline:

    def __init__(self, result=None):
        self.result = result
        self.called = False
        self.last_ego_id = None
        self.last_target_id = None

    def run(self, ego_id, target_id):
        self.called = True
        self.last_ego_id = ego_id
        self.last_target_id = target_id

        return self.result


class MockResponseGenerator:

    def __init__(self, result=None):
        self.result = result
        self.called = False
        self.last_inference = None

    def generate(self, inference_result, question=""):
        self.called = True
        self.last_inference = inference_result

        return self.result


# =============================================================
# TEST DATA
# =============================================================

QUESTION = (
    "Saya Hutagurgur, apa hubungan saya dengan Hariara?"
)


def build_parser_result():

    return {
        "success": True,
        "status": "PARSED",
        "question": QUESTION,
        "extraction": {
            "intent": "RELATIONSHIP_QUERY",
            "ego_name": "Hutagurgur",
            "target_name": "Hariara",
            "ego_reference": "EXPLICIT_NAME",
            "target_reference": "EXPLICIT_NAME",
            "question_type": "DIRECT_RELATIONSHIP",
            "needs_clarification": False,
            "clarification_reason": "",
            "context_used": False,
        },
        "metadata": {
            "parser_version": "1.1.1",
        },
    }


def build_entity_result():

    return {
        "success": True,
        "status": "ALL_RESOLVED",
        "results": {
            "ego": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P006",
                "person": {
                    "id": "P006",
                    "name": "Hutagurgur",
                },
            },
            "target": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P007",
                "person": {
                    "id": "P007",
                    "name": "Hariara",
                },
            },
        },
    }


def build_inference_result():

    return {
        "success": True,
        "status": "MATCH_FOUND",
        "ego_id": "P006",
        "target_id": "P007",
        "result": {
            "selected_term": "PT021",
            "selected_term_id": "PT021",
            "selected_term_name": "Anggi Baoa",
            "selected_term_detail": (
                "Kerabat laki-laki yang lebih muda."
            ),
            "candidate_count": 1,
            "candidates": [
                {
                    "term_id": "PT021",
                    "term_name": "Anggi Baoa",
                }
            ],
            "evidence": [
                {
                    "rule_id": "PT021-R01",
                    "relationship_type": "YOUNGER_BROTHER",
                    "status": "MATCH",
                }
            ],
            "incomplete": [],
            "unresolved": [],
            "ineligible": [],
            "conflicts": [],
        },
        "engine": {
            "pipeline": "TuturIn Inference Pipeline",
            "pipeline_version": "1.0.0",
            "rule_engine": "PartuturanRuleEngine",
            "rule_engine_version": "3.0.1",
        },
        "summary": {},
        "stages": {},
        "provenance": {
            "source": "NEO4J",
            "inference_status": "MATCH_FOUND",
        },
        "metadata": {
            "pipeline_version": "1.0.0",
        },
    }


def build_response_result():

    return {
        "success": True,
        "generator": "ResponseGenerator",
        "version": "1.0.2",
        "inference_status": "MATCH_FOUND",
        "term_id": "PT021",
        "term_name": "Anggi Baoa",
        "term_detail": (
            "Kerabat laki-laki yang lebih muda."
        ),
        "answer": (
            "Istilah partuturan yang digunakan adalah "
            "Anggi Baoa. Kerabat laki-laki yang lebih muda."
        ),
        "source": "QWEN",
        "model": "qwen3:4b-instruct-2507-q4_K_M",
        "validation": {
            "valid": True,
            "reason": "VALIDATED",
        },
        "fallback_used": False,
    }


def build_pipeline(
    parser_result=None,
    entity_result=None,
    inference_result=None,
    response_result=None,
):

    parser = MockQuestionParser(
        parser_result or build_parser_result()
    )

    resolver = MockEntityResolver(
        entity_result or build_entity_result()
    )

    inference = MockInferencePipeline(
        inference_result or build_inference_result()
    )

    response = MockResponseGenerator(
        response_result or build_response_result()
    )

    pipeline = ConversationPipeline(
        question_parser=parser,
        entity_resolver=resolver,
        inference_pipeline=inference,
        response_generator=response,
    )

    return pipeline, parser, resolver, inference, response


# =============================================================
# TEST RUNNER
# =============================================================

def run_test(name, function):

    print(f"\nTEST - {name}")

    try:
        function()
        print("RESULT: PASS")
        return True

    except Exception as exc:
        print("RESULT: FAIL")
        print(f"ERROR: {type(exc).__name__}: {exc}")
        return False


# =============================================================
# TEST 1 - COMPLETE CONVERSATION
# =============================================================

def test_complete_conversation():

    pipeline, parser, resolver, inference, response = (
        build_pipeline()
    )

    result = pipeline.run(QUESTION)

    assert result["success"] is True
    assert result["status"] == "COMPLETED"

    assert result["answer"]
    assert "Anggi Baoa" in result["answer"]

    assert result["inference"]["status"] == "MATCH_FOUND"

    assert result["inference"]["result"]["selected_term_id"] == "PT021"

    assert result["entities"]["ego_id"] == "P006"
    assert result["entities"]["target_id"] == "P007"

    assert parser.called is True
    assert resolver.called is True
    assert inference.called is True
    assert response.called is True

    assert inference.last_ego_id == "P006"
    assert inference.last_target_id == "P007"

    print("STATUS:", result["status"])
    print("EGO:", result["entities"]["ego_id"])
    print("TARGET:", result["entities"]["target_id"])
    print("TERM:", result["inference"]["result"]["selected_term_name"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST 2 - NEEDS CLARIFICATION
# =============================================================

def test_needs_clarification():

    parser_result = {
        "success": True,
        "status": "NEEDS_CLARIFICATION",
        "extraction": {
            "intent": "RELATIONSHIP_QUERY",
            "ego_name": None,
            "target_name": "Hariara",
            "ego_reference": "USER_REFERENCE",
            "target_reference": "EXPLICIT_NAME",
            "question_type": "DIRECT_RELATIONSHIP",
            "needs_clarification": True,
            "clarification_reason": (
                "Nama orang yang menjadi sudut pandang "
                "pertanyaan belum diketahui."
            ),
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(parser_result=parser_result)
    )

    result = pipeline.run(
        "Apa hubungan saya dengan Hariara?"
    )

    assert result["status"] == "NEEDS_CLARIFICATION"
    assert result["success"] is True

    assert resolver.called is False
    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])
    print("MESSAGE:", result["message"])


# =============================================================
# TEST 3 - ENTITY NOT FOUND
# =============================================================

def test_entity_not_found():

    entity_result = {
        "success": False,
        "status": "NOT_FOUND",
        "results": {
            "ego": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P006",
                "person": {
                    "id": "P006",
                    "name": "Hutagurgur",
                },
            },
            "target": {
                "success": False,
                "status": "NOT_FOUND",
                "person_id": None,
                "person": None,
                "message": "Individu tidak ditemukan.",
            },
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(entity_result=entity_result)
    )

    result = pipeline.run(QUESTION)

    assert result["status"] == "ENTITY_NOT_FOUND"
    assert result["success"] is True

    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])
    print("MISSING:", result["missing_entities"])


# =============================================================
# TEST 4 - AMBIGUOUS ENTITY
# =============================================================

def test_ambiguous_entity():

    entity_result = {
        "success": False,
        "status": "AMBIGUOUS",
        "results": {
            "ego": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P006",
                "person": {
                    "id": "P006",
                    "name": "Hutagurgur",
                },
            },
            "target": {
                "success": False,
                "status": "AMBIGUOUS",
                "person_id": None,
                "person": None,
                "candidate_count": 2,
                "candidates": [
                    {"id": "P007", "name": "Hariara"},
                    {"id": "P020", "name": "Hariara"},
                ],
            },
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(entity_result=entity_result)
    )

    result = pipeline.run(QUESTION)

    assert result["status"] == "ENTITY_AMBIGUOUS"
    assert result["success"] is True

    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])
    print(
        "AMBIGUOUS ROLES:",
        result["clarification"]["ambiguous_roles"],
    )


# =============================================================
# TEST 5 - GENERAL KNOWLEDGE
# =============================================================

def test_general_knowledge():

    parser_result = {
        "success": True,
        "status": "GENERAL_QUERY",
        "extraction": {
            "intent": "GENERAL_KNOWLEDGE",
            "ego_name": None,
            "target_name": None,
            "ego_reference": "UNKNOWN",
            "target_reference": "UNKNOWN",
            "question_type": "CONCEPT_EXPLANATION",
            "needs_clarification": False,
            "clarification_reason": "",
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(parser_result=parser_result)
    )

    result = pipeline.run(
        "Apa itu partuturan Batak Toba?"
    )

    assert result["parser"]["status"] == "GENERAL_QUERY"
    assert result["status"] == "KNOWLEDGE_COMPONENTS_NOT_CONFIGURED"
    assert result["success"] is False
    assert not result.get("answer")

    assert resolver.called is False
    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])
    print("MESSAGE:", result["message"])


# =============================================================
# TEST 6 - UNSUPPORTED INTENT
# =============================================================

def test_unsupported_intent():

    parser_result = {
        "success": True,
        "status": "UNSUPPORTED_INTENT",
        "extraction": {
            "intent": "OTHER",
            "ego_name": None,
            "target_name": None,
            "ego_reference": "UNKNOWN",
            "target_reference": "UNKNOWN",
            "question_type": "OTHER",
            "needs_clarification": False,
            "clarification_reason": "",
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(parser_result=parser_result)
    )

    result = pipeline.run("Berapa harga laptop?")

    assert result["status"] == "UNSUPPORTED_INTENT"
    assert resolver.called is False
    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])


# =============================================================
# TEST 7 - SAME PERSON
# =============================================================

def test_same_person():

    entity_result = {
        "success": True,
        "status": "ALL_RESOLVED",
        "results": {
            "ego": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P006",
                "person": {"id": "P006"},
            },
            "target": {
                "success": True,
                "status": "RESOLVED",
                "person_id": "P006",
                "person": {"id": "P006"},
            },
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(entity_result=entity_result)
    )

    result = pipeline.run(QUESTION)

    assert result["status"] == "INVALID_RELATIONSHIP_QUERY"
    assert inference.called is False
    assert response.called is False

    print("STATUS:", result["status"])


# =============================================================
# TEST 8 - INFERENCE FAILURE
# =============================================================

def test_inference_failure():

    inference_result = {
        "success": False,
        "status": "PIPELINE_FAILED",
        "error": {
            "stage": "FAMILY_RETRIEVAL",
            "message": "Simulated inference failure",
        },
    }

    pipeline, parser, resolver, inference, response = (
        build_pipeline(inference_result=inference_result)
    )

    result = pipeline.run(QUESTION)

    assert result["status"] == "INFERENCE_ERROR"
    assert inference.called is True
    assert response.called is False

    print("STATUS:", result["status"])


# =============================================================
# TEST 9 - DETERMINISTIC RESPONSE
# =============================================================

def test_deterministic_response():

    response_result = build_response_result()

    response_result["source"] = "DETERMINISTIC"
    response_result["fallback_used"] = True

    response_result["answer"] = (
        "Hubungan tersebut menggunakan istilah Anggi Baoa. "
        "Kerabat laki-laki yang lebih muda."
    )

    pipeline, parser, resolver, inference, response = (
        build_pipeline(response_result=response_result)
    )

    result = pipeline.run(QUESTION)

    assert result["status"] == "COMPLETED"
    assert result["response"]["source"] == "DETERMINISTIC"
    assert result["response"]["fallback_used"] is True

    print("STATUS:", result["status"])
    print("RESPONSE SOURCE:", result["response"]["source"])
    print("ANSWER:", result["answer"])


# =============================================================
# MAIN
# =============================================================

def main():

    print("=" * 75)
    print("TUTURIN - CONVERSATION PIPELINE V1.0.0")
    print("=" * 75)

    tests = [
        ("COMPLETE CONVERSATION", test_complete_conversation),
        ("NEEDS CLARIFICATION", test_needs_clarification),
        ("ENTITY NOT FOUND", test_entity_not_found),
        ("AMBIGUOUS ENTITY", test_ambiguous_entity),
        ("GENERAL KNOWLEDGE", test_general_knowledge),
        ("UNSUPPORTED INTENT", test_unsupported_intent),
        ("SAME PERSON", test_same_person),
        ("INFERENCE FAILURE", test_inference_failure),
        ("DETERMINISTIC RESPONSE", test_deterministic_response),
    ]

    passed = 0
    failed = 0

    for name, function in tests:

        if run_test(name, function):
            passed += 1
        else:
            failed += 1

    print("\n" + "=" * 75)
    print("TEST SUMMARY")
    print("=" * 75)
    print(f"TOTAL TESTS : {len(tests)}")
    print(f"PASSED      : {passed}")
    print(f"FAILED      : {failed}")
    print("=" * 75)

    if failed == 0:
        print("STATUS: ALL TESTS PASSED")
    else:
        print("STATUS: TESTS FAILED")

    print("=" * 75)


if __name__ == "__main__":
    main()
