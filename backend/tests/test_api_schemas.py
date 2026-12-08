import json
import re
from copy import deepcopy
from pathlib import Path
from uuid import UUID
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from api.schemas import TurnRequest, TurnResponse, project_turn
from tests.test_candidate_verification import match
from tests.test_kg_rag_routing import application
from tests.test_reverse_presentation import setup_lookup


REQUEST = TurnRequest(conversation_id="chat-1", turn_id=UUID(int=1), expected_version=0, question="Pertanyaan")


def wire(raw):
    response = project_turn(REQUEST, version=1, result=raw)
    envelope = json.loads(response.to_json())
    assert envelope["conversation_id"] == "chat-1" and envelope["turn_id"] == str(REQUEST.turn_id)
    return envelope["result"]


@pytest.mark.parametrize("field,value", [("question", "   "), ("expected_version", -1),
    ("expected_version", True), ("turn_id", "invalid"), ("conversation_id", ""), ("user_context", {})])
def test_request(field, value):
    data = json.loads(REQUEST.model_dump_json())
    data[field] = value
    with pytest.raises(ValidationError):
        TurnRequest.model_validate_json(json.dumps(data))


def test_documented_contract_examples_validate():
    doc = Path(__file__).resolve().parents[1] / "docs" / "API_CONTRACT.md"
    samples = re.findall(r"```json\n(.*?)\n```", doc.read_text(encoding="utf-8"), re.S)
    assert len(samples) == 12
    for req, res in zip(samples[::2], samples[1::2]):
        request = TurnRequest.model_validate_json(req)
        response = TurnResponse.model_validate_json(res)
        assert request.turn_id == response.turn_id and request.conversation_id == response.conversation_id
        assert response.version == request.expected_version + 1


@pytest.mark.parametrize("status", ["MATCH_FOUND", "INCOMPLETE", "AMBIGUOUS", "NO_MATCH",
    "RULES_NOT_ELIGIBLE", "PROVISIONAL_MATCH", "NO_GRAPH_FACTS", "UNVERIFIED_KINSHIP",
    "INFERENCE_ERROR", "RESULT_LIMIT_EXCEEDED"])
def test_inference_branch(status):
    app, _, _ = application()
    decision = status if status not in ("INFERENCE_ERROR", "RESULT_LIMIT_EXCEEDED") else "PIPELINE_FAILED"
    pair = dict(success=decision != "PIPELINE_FAILED", status=decision, result={"selected_term_id": None})
    if status == "RESULT_LIMIT_EXCEEDED":
        pair.update(retrieval_status=status, error={"stage": "FAMILY_RETRIEVAL", "type": status,
                    "partial": True, "message": "private URI"}, stages={"family_retrieval": {"facts": []}})
    app.inference_pipeline = Mock()
    app.inference_pipeline.run.return_value = pair
    raw = app.run("Apa hubungan Ama Very dengan Ama Qelyn?", {})
    public = wire(raw)
    assert public["status"] == raw["status"] and public["inference"]["status"] == decision
    assert public["answer"] and public["inference"]["result"]["selected_term_id"] is None
    if status == "RESULT_LIMIT_EXCEEDED":
        assert public["status"] == public["inference"]["retrieval_status"] == status
        assert "private URI" not in json.dumps(public)


def test_multiple_witnesses_are_pair_bound_without_mutation_or_raw_graph():
    pair = match("T")
    raw = dict(success=True, status="COMPLETED", question="q", message="m", metadata={}, inference=pair,
               evidence_items=pair["result"]["evidence_items"])
    raw["metadata"]["credential"] = "sensitive"
    raw["evidence_items"][0]["ito_path"]["properties"] = {"name":"sensitive"}
    before = deepcopy(raw)
    result = wire(raw)
    hits = result["evidence_items"]
    assert hits == result["inference"]["result"]["evidence_items"]
    assert len({h["path_id"] for h in hits}) == len(hits) == 2
    for w, original in zip(hits, raw["evidence_items"]):
        assert (w["ego_id"], w["target_id"]) == ("E", "T")
        assert all(w[k] == original[k] for k in ("term_id", "rule_id", "fact_id", "source_fact_id", "path_id"))
        assert w["ito_path"]["directions"] == original["ito_path"]["directions"]
    assert raw == before and "sensitive" not in json.dumps(result)
    assert "facts" not in result["inference"]["stages"]["family_retrieval"]
    raw["evidence_items"][0]["ito_path"]["target_id"] = "wrong"
    with pytest.raises(ValueError):
        wire(raw)


@pytest.mark.parametrize("complete", [True, False])
def test_reverse(complete):
    app, _ = setup_lookup(complete)
    ctx = {}
    raw = app.run("Siapa Pariban dari Rini?", ctx)
    pub = wire(raw)
    assert pub["status"] == "REVERSE_LOOKUP" and pub["overall_status"] == ("COMPLETED" if complete else "PARTIAL")
    assert pub["reverse_lookup"] == raw["reverse_lookup"]
    follow = wire(app.run("Jelaskan hasil nomor 3", ctx))
    assert follow["previous_result"] and "reverse_lookup" not in follow and "explanation" in follow


@pytest.mark.parametrize("status", ["GENERAL_QUERY", "KNOWLEDGE_INSUFFICIENT", "KNOWLEDGE_RESPONSE_ERROR"])
def test_rag(status):
    app, _, _ = application()
    if status == "KNOWLEDGE_INSUFFICIENT":
        app.knowledge_base = Mock(search=Mock(return_value=[]))
    elif status == "KNOWLEDGE_RESPONSE_ERROR":
        app.knowledge_response_generator.generate = Mock(return_value=dict(success=True, answer="bad",
            context_sufficient=True, used_knowledge_ids=["unknown"], sources=[], validation={"valid":False}))
    raw = app.run("Apa itu Tunggane?", {})
    assert raw["status"] == status
    knowledge = wire(raw)["knowledge"]
    assert knowledge["sources"] == raw["knowledge"]["sources"]
    assert {s["knowledge_id"] for s in knowledge["sources"]} == set(knowledge["used_knowledge_ids"])


def test_clarification_reset_and_followup():
    from tests.test_multiturn_context import session
    app, ctx = session.__wrapped__()
    for question, status in [("Dia?", "NEEDS_CLARIFICATION"),
            ("Apa hubungan Greis Juniwaty dengan Demak?", "ENTITY_AMBIGUOUS"),
            ("1", "COMPLETED"), ("Kenapa begitu?", "PREVIOUS_RESULT_EXPLAINED"), ("reset", "CONTEXT_RESET")]:
        raw = app.run(question, ctx)
        p = wire(raw)
        assert p["status"] == status and p["answer"] == (raw.get("answer") or raw["message"])
        if status == "ENTITY_AMBIGUOUS":
            assert p["clarification"]["options"] == raw["clarification"]["options"]
        if status == "PREVIOUS_RESULT_EXPLAINED":
            assert p["explanation"]["validation"] == raw["explanation"]["validation"]
            assert p["previous_status"] == "MATCH_FOUND"


def test_reverse_failure():
    app, _ = setup_lookup()
    app.candidate_verifier.verify.return_value.update(overall_status="FAILED", reason="DISCOVERY_FAILED")
    raw = app.run("Siapa Pariban dari Rini?", {})
    p = wire(raw)
    assert p["status"] == "REVERSE_LOOKUP_FAILED" and p["reverse_lookup"]["reason"] == "DISCOVERY_FAILED"


def test_nested_adult_evidence_keeps_own_target_and_path():
    from tests.test_cousin_child import ROWS, graph
    from tests.test_pt013 import run
    pair = run(graph(ROWS[3], "F"))
    out = wire(dict(success=True, status="COMPLETED", question="q", message="m",
                    metadata={}, inference=pair))
    proof = out["inference"]["result"]["evidence_items"][0]["cousin_child_path"]
    assert proof["target_id"] == "T" and proof["adult_evidence"]["target_id"] == "C"
    assert proof["adult_evidence"]["path_id"] != proof["path_id"]
    assert proof["adult_evidence"]["kinship_path"]["witnesses"]["marriage"]["path_id"]


def test_reverse_scopes_each_witness_and_does_not_expose_unused_citations():
    app, _ = setup_lookup()
    raw = app.run("Siapa Pariban dari Rini?", {})
    rows = raw["reverse_lookup"]["verified_candidates"]
    for row in rows:
        row["evidence"] = [{"term_id": "PT015", "fact_id": "f-" + row["target_id"]}]
    out = wire(raw)["reverse_lookup"]
    assert [(r["evidence"][0]["ego_id"], r["evidence"][0]["target_id"]) for r in out["verified_candidates"]] == [
        ("E", r["target_id"]) for r in rows]
    raw = application()[0].run("Apa itu Tunggane?", {})
    raw["knowledge"]["sources"].append({"knowledge_id": "unused", "judul": "secret"})
    raw["knowledge"]["results"].append({"id": "unused", "isi": "secret"})
    assert "secret" not in json.dumps(wire(raw))


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), float("-inf"), object()])
def test_reject_non_json(invalid):
    with pytest.raises(ValueError):
        wire(dict(success=True, status="NEEDS_CLARIFICATION", question="q", message="m",
                  metadata={}, clarification={"candidate_count": invalid}))
