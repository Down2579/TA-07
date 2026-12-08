import threading
import time
from unittest.mock import MagicMock, Mock
from uuid import uuid4

import pytest
from tests.api_test_client import api_client

from api.schemas import TurnResponse
from tests.test_kg_rag_routing import application
from tests.test_multiturn_context import session as conversation_session
from tests.test_reverse_presentation import setup_lookup


def post(client, question, chat="chat-1", version=0, **overrides):
    body = dict(question=question, conversation_id=chat, turn_id=str(uuid4()), expected_version=version)
    return client.post(f"/v1/conversations/{chat}/turns", json=dict(body, **overrides))


@pytest.fixture
def service():
    resources = Mock()
    resources.pipeline = application()[0]
    factory = Mock(return_value=resources)
    with api_client(factory) as client:
        yield client, resources, factory


def test_liveness_readiness_and_shared_bootstrap(service):
    client, resources, factory = service
    assert client.get("/health/live").json() == {"status": "live"}
    factory.assert_not_called()
    for _ in range(2):
        assert client.get("/health/ready").json() == {"status": "ready"}
    factory.assert_called_once()
    assert resources.check.call_count == 2


@pytest.mark.parametrize("question,status", [
    ("Apa hubungan Ama Very dengan Ama Qelyn?", "COMPLETED"), ("Dia?", "NEEDS_CLARIFICATION"),
    ("Apa itu Tunggane?", "GENERAL_QUERY")])
def test_real_conversation_with_fake_dependencies(service, question, status):
    client, _, _ = service
    res = post(client, question)
    assert res.status_code == 200
    dto = TurnResponse.model_validate_json(res.content)
    assert dto.version == 1 and dto.result.status == status
    result = res.json()["result"]
    if status == "COMPLETED":
        assert result["inference"]["status"] == "MATCH_FOUND"
        assert result["evidence_items"][0]["rule_id"] == "PT027-R01"
        assert "facts" not in result["inference"]["stages"]["family_retrieval"]
    elif status == "GENERAL_QUERY":
        assert result["knowledge"]["used_knowledge_ids"]


def test_partial_reverse(service):
    client, resources, _ = service
    resources.pipeline, _ = setup_lookup()
    r = post(client, "Siapa Pariban dari Rini?")
    assert r.status_code == 200
    assert r.json()["result"]["overall_status"] == "PARTIAL"


@pytest.mark.parametrize("decision", ["INCOMPLETE", "AMBIGUOUS"])
def test_inconclusive(service, decision):
    client, resources, _ = service
    pipe, _ = conversation_session.__wrapped__()
    resources.pipeline = pipe
    pipe.inference_pipeline.run.side_effect = None
    pipe.inference_pipeline.run.return_value = dict(status=decision, success=True, result={})
    r = post(client, "Apa hubungan Greis Juniwaty dengan Rezki?")
    assert r.status_code == 200 and r.json()["result"]["inference"]["status"] == decision


def test_root_pending_roundtrip_and_chat_isolation(service):
    client, resources, _ = service
    resources.pipeline, _ = conversation_session.__wrapped__()
    assert post(client, "Apa hubungan Greis Juniwaty dengan Demak?").json()["result"]["status"] == "ENTITY_AMBIGUOUS"
    assert post(client, "Dia?", "other").json()["result"]["status"] == "NEEDS_CLARIFICATION"
    assert post(client, "1").status_code == 409
    second = post(client, "1", version=1).json()
    assert second["version"] == 2 and second["result"]["entities"]["target_id"] == "A"


@pytest.mark.parametrize("overrides", [{"turn_id": "bad"}, {"conversation_id": "other"},
    {"expected_version": True}, {"question": "   "}, {"password": "secret"}])
def test_invalid_request(service, overrides):
    client, _, factory = service
    r = post(client, **dict({"question": "q"}, **overrides))
    assert r.status_code == 422 and "secret" not in r.text
    factory.assert_not_called()


def test_internal_error_rolls_back(service):
    client, resources, _ = service
    def fail(question, user_context):
        user_context["leak"] = "secret"
        raise RuntimeError("private database credentials")
    resources.pipeline = Mock()
    resources.pipeline.run.side_effect = fail
    r = post(client, "q")
    assert r.status_code == 500 and r.json() == {"detail": {"code": "INTERNAL_ERROR"}}
    assert client.app.state.store.client.get("tuturin:context:chat-1") is None


@pytest.mark.parametrize("status,code", [("RESULT_LIMIT_EXCEEDED", 200), ("GRAPH_QUERY_ERROR", 500),
                                          ("INFERENCE_ERROR", 500)])
def test_pipeline_failure_keeps_cause(service, status, code):
    client, resources, _ = service
    resources.pipeline = Mock()
    pair = dict(status="PIPELINE_FAILED")
    if status != "INFERENCE_ERROR":
        pair["retrieval_status"] = status
    resources.pipeline.run.return_value = dict(success=False, status=status, inference=pair,
                                               question="q", message="secret error", metadata={})
    r = post(client, "q")
    assert r.status_code == code and "secret" not in r.text
    assert r.json().get("result", r.json().get("detail"))["status"] == status


def test_hanging_readiness_is_bounded_and_recovers():
    release = threading.Event()
    resources = Mock()
    def probe(phase):
        phase("ollama")
        release.wait(5)
    resources.check.side_effect = probe
    factory = Mock(return_value=resources)
    with api_client(factory, readiness_timeout=0.08) as client:
        try:
            start = time.monotonic()
            r = client.get("/health/ready")
            assert time.monotonic() - start < 1
            assert r.status_code == 503 and r.json()["detail"]["dependency"] == "ollama"
            assert client.get("/health/live").status_code == 200
            assert post(client, "q").status_code == 503
            resources.pipeline.run.assert_not_called()
            resources.check.assert_called_once()
        finally:
            release.set()
        assert client.get("/health/ready").status_code == 200
    resources.close.assert_called_once()
    factory.assert_called_once()


def test_complete_factory_and_driver_lifecycle(monkeypatch):
    import main
    from nlp.ollama_client import OllamaClient
    conn, llm = Mock(), Mock(spec=OllamaClient)
    conn.session.return_value = MagicMock()
    conn.session.return_value.__enter__.return_value.run.return_value.single.return_value = {"ok": 1}
    llm.health_check.return_value = {"model_available": True}
    monkeypatch.setattr(main, "Neo4jConnection", lambda: conn)
    monkeypatch.setattr(main, "initialize_ollama", lambda: (llm, llm.health_check()))
    with api_client() as client:
        assert client.get("/health/ready").status_code == 200
        pipeline = client.app.state.runtime.resources.pipeline
        assert pipeline.knowledge_base.get_knowledge_count() > 0
        assert pipeline.knowledge_response_generator.ollama_client is llm
        assert pipeline.candidate_verifier.pipeline is pipeline.inference_pipeline
        assert post(client, "reset").json()["result"]["status"] == "CONTEXT_RESET"
    conn.close.assert_called_once()


def test_readiness_after_bootstrap_failure_can_retry():
    resources = Mock()
    def broken(phase):
        phase("neo4j")
        raise ConnectionError("private URI")
    factory = Mock(side_effect=broken)
    with api_client(factory) as client:
        r = client.get("/health/ready")
        assert r.status_code == 503 and r.json() == {"detail": {"code": "NOT_READY", "dependency": "neo4j"}}
        assert client.get("/health/live").status_code == 200
        factory.side_effect = None
        factory.return_value = resources
        assert client.get("/health/ready").status_code == 200
    resources.close.assert_called_once()


def test_knowledge_insufficient_is_handled(service):
    client, resources, _ = service
    resources.pipeline.knowledge_base = Mock(search=Mock(return_value=[]))
    r = post(client, "Apa itu Tunggane?")
    assert r.status_code == 200 and r.json()["result"]["status"] == "KNOWLEDGE_INSUFFICIENT"


def test_dependency_lost_during_turn(service):
    client, resources, _ = service
    def down(phase):
        phase("neo4j")
        raise ConnectionError("private URI")
    def fail(question, user_context):
        resources.check.side_effect = down
        return dict(success=False, status="GRAPH_QUERY_ERROR", question=question, message="private URI",
                    inference=dict(status="PIPELINE_FAILED", retrieval_status="GRAPH_QUERY_ERROR"), metadata={})
    resources.pipeline = Mock()
    resources.pipeline.run.side_effect = fail
    r = post(client, "q")
    assert r.status_code == 503
    assert r.json()["detail"] == dict(code="NOT_READY", dependency="neo4j", status="GRAPH_QUERY_ERROR",
                                      inference_status="PIPELINE_FAILED", retrieval_status="GRAPH_QUERY_ERROR")
    assert client.app.state.store.client.get("tuturin:context:chat-1") is None
