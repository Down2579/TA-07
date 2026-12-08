
"""
TuturIn - Response Generator Tests
Version: 1.0.2

Tests:
1. Valid Qwen response.
2. Missing authoritative term validation.
3. Ollama failure fallback.
4. Ambiguous status handling.
5. Unselected candidate rejection.
"""

import json

from nlp.response_generator import ResponseGenerator
from nlp.ollama_client import OllamaClientError


class MockOllamaClient:
    """Mock Ollama client for isolated unit testing."""

    def __init__(self, content=None, should_fail=False):
        self.content = content
        self.should_fail = should_fail
        self.called = False
        self.last_request = None

    def chat(self, **kwargs):
        self.called = True
        self.last_request = kwargs

        if self.should_fail:
            raise OllamaClientError(
                "Simulated Ollama connection failure"
            )

        return {
            "success": True,
            "model": "mock-qwen",
            "content": self.content,
            "done": True,
            "total_duration": 1000,
            "prompt_eval_count": 50,
            "eval_count": 30,
            "thinking": None,
        }


def build_inference_result(status="MATCH_FOUND"):
    """Build representative InferencePipeline output."""

    return {
        "success": True,
        "status": status,
        "inference": {
            "status": status,
            "results": [
                {
                    "ego_id": "P006",
                    "target_id": "P007",
                    "status": status,
                    "selected_term": "PT021",
                    "selected_term_id": "PT021",
                    "selected_term_name": "Anggi Baoa",
                    "selected_term_detail": (
                        "Kerabat laki-laki yang lebih muda."
                    ),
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
                }
            ],
        },
    }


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
# TEST 1 - VALID QWEN RESPONSE
# =============================================================

def test_valid_qwen_response():

    client = MockOllamaClient(
        content=json.dumps(
            {
                "answer": (
                    "Istilah partuturan yang digunakan adalah "
                    "Anggi Baoa. "
                    "Kerabat laki-laki yang lebih muda."
                )
            },
            ensure_ascii=False,
        )
    )

    generator = ResponseGenerator(client)

    result = generator.generate(
        inference_result=build_inference_result(),
        question=(
            "Saya Hutagurgur, apa hubungan saya dengan Hariara?"
        ),
    )

    assert result["success"] is True
    assert result["source"] == "QWEN"
    assert result["fallback_used"] is False
    assert result["term_id"] == "PT021"
    assert result["term_name"] == "Anggi Baoa"
    assert "Anggi Baoa" in result["answer"]
    assert result["validation"]["valid"] is True
    assert client.called is True

    print("SOURCE:", result["source"])
    print("TERM:", result["term_name"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST 2 - MISSING AUTHORITATIVE TERM
# =============================================================

def test_missing_term_response():

    client = MockOllamaClient(
        content=json.dumps(
            {
                "answer": "Hubungan mereka adalah saudara."
            },
            ensure_ascii=False,
        )
    )

    generator = ResponseGenerator(client)

    result = generator.generate(
        inference_result=build_inference_result(),
        question="Apa hubungan mereka?",
    )

    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert result["validation"]["valid"] is False
    assert "Anggi Baoa" in result["answer"]

    print("FALLBACK REASON:", result["validation"]["reason"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST 3 - OLLAMA FAILURE FALLBACK
# =============================================================

def test_ollama_failure_fallback():

    client = MockOllamaClient(
        should_fail=True
    )

    generator = ResponseGenerator(client)

    result = generator.generate(
        inference_result=build_inference_result(),
        question="Apa hubungan mereka?",
    )

    assert result["success"] is True
    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert "Anggi Baoa" in result["answer"]
    assert client.called is True

    print("SOURCE:", result["source"])
    print("FALLBACK:", result["fallback_used"])
    print("REASON:", result["validation"]["reason"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST 4 - AMBIGUOUS STATUS
# =============================================================

def test_ambiguous_status():

    client = MockOllamaClient(
        content=None
    )

    generator = ResponseGenerator(client)

    result = generator.generate(
        inference_result=build_inference_result("AMBIGUOUS"),
        question="Apa hubungan mereka?",
    )

    assert result["inference_status"] == "AMBIGUOUS"
    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is False
    assert client.called is False

    print("STATUS:", result["inference_status"])
    print("SOURCE:", result["source"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST 5 - UNSELECTED CANDIDATE REJECTION
# =============================================================

def test_unselected_candidate_rejected():

    client = MockOllamaClient(
        content=json.dumps(
            {
                "answer": (
                    "Istilah Anggi Baoa atau istilah "
                    "Pariban digunakan untuk hubungan ini. "
                    "Kerabat laki-laki yang lebih muda."
                )
            },
            ensure_ascii=False,
        )
    )

    inference = build_inference_result()

    inference["inference"]["results"][0]["candidates"].append({
        "term_id": "PT999",
        "term_name": "Pariban",
    })

    generator = ResponseGenerator(client)

    result = generator.generate(
        inference_result=inference,
        question="Apa hubungan mereka?",
    )

    assert result["source"] == "DETERMINISTIC"
    assert result["fallback_used"] is True
    assert "Anggi Baoa" in result["answer"]
    assert (
        result["validation"]["reason"]
        == "UNSELECTED_CANDIDATE_MENTIONED"
    )

    print("VALIDATION:", result["validation"]["reason"])
    print("SOURCE:", result["source"])
    print("ANSWER:", result["answer"])


# =============================================================
# TEST RUNNER
# =============================================================

def main():

    print("=" * 75)
    print("TUTURIN - RESPONSE GENERATOR V1.0.2")
    print("=" * 75)

    tests = [
        ("VALID QWEN RESPONSE", test_valid_qwen_response),
        ("MISSING TERM VALIDATION", test_missing_term_response),
        ("OLLAMA FAILURE FALLBACK", test_ollama_failure_fallback),
        ("AMBIGUOUS STATUS", test_ambiguous_status),
        (
            "UNSELECTED CANDIDATE REJECTION",
            test_unselected_candidate_rejected,
        ),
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

    if failed:
        print("STATUS: TESTS FAILED")
    else:
        print("STATUS: ALL TESTS PASSED")

    print("=" * 75)


if __name__ == "__main__":
    main()
