"""Multi-turn application contract with a real parser adapter and isolated sessions."""
import json
from unittest.mock import Mock, call

import pytest

from tests.test_kg_rag_routing import application


FIRST = "Apa hubungan Greis Juniwaty dengan Rezki?"
NAMES = {"Greis Juniwaty": "P056", "Rezki": "P076", "Maria": "P087",
         "Ama Very": "P151", "Ama Qelyn": "P509"}


@pytest.fixture
def session():
    app, resolver, _ = application()
    def resolve(names):
        results = {}
        for role, name in names.items():
            if name == "Demak":
                results[role] = {"status": "AMBIGUOUS", "candidates": [
                    {"id": pid, "name": name} for pid in ("A", "B")]}
            else:
                results[role] = {"status": "RESOLVED", "person_id": NAMES[name],
                                 "person": {"id": NAMES[name], "name": name}}
        return results
    resolver.resolve_many.side_effect = resolve
    def infer(ego_id, target_id):
        # Synthetic decisions are keyed by pair; never cultural assertions about these people.
        key = ego_id + "-" + target_id
        return {"success": True, "status": "MATCH_FOUND", "result": {
            "selected_term_name": "fixture-" + key, "evidence_items": [
                {"rule_id": "rule-" + key, "fact_id": "fact-" + key, "path_id": "path-" + key}]}}
    app.inference_pipeline = Mock()
    app.inference_pipeline.run.side_effect = infer
    app.response_generator = Mock()
    app.response_generator.generate.return_value = {"success": True, "answer": "Hasil fixture."}
    return app, {}


def test_change_target(session):
    app, ctx = session
    app.run(FIRST, ctx)
    app.run("Kalau dengan Maria?", ctx)
    assert app.inference_pipeline.run.call_args_list == [
        call(ego_id="P056", target_id="P076"), call(ego_id="P056", target_id="P087")]
    assert app.entity_resolver.resolve_many.call_args == call({"target": "Maria"})
    assert "P076" not in json.dumps(ctx)


def test_explain_previous(session):
    app, ctx = session
    app.run(FIRST, ctx)
    out = app.run("Kenapa disebut begitu?", ctx)
    assert out["previous_status"] == "MATCH_FOUND"
    assert out["previous_references"][0]["fact_id"] == "fact-P056-P076"
    assert "rule-P056-P076" in out["answer"] and "Greis" in out["answer"]
    app.inference_pipeline.run.assert_called_once()


def test_general_question_breaks_pair_context(session):
    app, ctx = session
    app.run(FIRST, ctx)
    assert app.run("Apa itu Tunggane?", ctx)["status"] == "GENERAL_QUERY"
    assert app.run("Kalau dengan dia?", ctx)["status"] == "NEEDS_CLARIFICATION"
    app.inference_pipeline.run.assert_called_once()


@pytest.mark.parametrize("query", ["Kalau dengan dia?", "Bagaimana dengan orang itu?", "Mereka?", "Dia?"])
def test_no_context(session, query):
    app, ctx = session
    assert app.run(query, ctx)["status"] == "NEEDS_CLARIFICATION"
    app.inference_pipeline.run.assert_not_called()
    app.knowledge_response_generator.ollama_client.chat.assert_not_called()


def test_replace_both_then_change_ego(session):
    app, ctx = session
    app.run(FIRST, ctx)
    app.run("Kalau Ama Very dengan Ama Qelyn?", ctx)
    app.inference_pipeline.run.assert_called_with(ego_id="P151", target_id="P509")
    app.run("Ganti ego menjadi Maria", ctx)
    app.inference_pipeline.run.assert_called_with(ego_id="P087", target_id="P509")
    assert "P151" not in json.dumps(ctx)


def test_ambiguous_persists(session):
    app, ctx = session
    assert app.run("Apa hubungan Greis Juniwaty dengan Demak?", ctx)["status"] == "ENTITY_AMBIGUOUS"
    assert app.run("99", ctx)["status"] == "ENTITY_AMBIGUOUS"
    assert app.PENDING_ENTITY_KEY in json.loads(json.dumps(ctx))
    app.inference_pipeline.run.assert_not_called()


def test_correct_selection_and_correct_name(session):
    app, ctx = session
    app.run("Apa hubungan Greis Juniwaty dengan Demak?", ctx)
    app.run("1", ctx)
    assert ctx["conversation"]["people"]["target"]["user_confirmed"]
    app.run("Maksud saya nomor 2", ctx)
    app.inference_pipeline.run.assert_called_with(ego_id="P056", target_id="B")
    assert "fact-P056-A" not in json.dumps(ctx)
    app.run("Koreksi target: Maria", ctx)
    app.inference_pipeline.run.assert_called_with(ego_id="P056", target_id="P087")


@pytest.mark.parametrize("decision", ["INCOMPLETE", "AMBIGUOUS", "RESULT_LIMIT_EXCEEDED"])
def test_explain_unconfirmed(session, decision):
    app, ctx = session
    app.run(FIRST, ctx)
    app.inference_pipeline.run.side_effect = None
    app.inference_pipeline.run.return_value = {"success": decision != "RESULT_LIMIT_EXCEEDED",
        "status": decision, "result": {"selected_term_name": "stale"}}
    app.run("Kalau dengan Maria?", ctx)
    out = app.run("Kenapa begitu?", ctx)
    assert out["previous_status"] == decision and "belum dapat dipastikan" in out["answer"]
    assert not out["previous_references"] and "stale" not in json.dumps(ctx)


def test_sessions_do_not_share_roles(session):
    app, ctx = session
    other = {}
    app.run(FIRST, ctx)
    app.run("Kalau Ama Very dengan Ama Qelyn?", other)
    app.run("Bagaimana hubungan mereka?", ctx)
    app.inference_pipeline.run.assert_called_with(ego_id="P056", target_id="P076")
    assert ctx["conversation"]["session_id"] != other["conversation"]["session_id"]
    app.run("Bagaimana dengan orang tersebut?", other)
    app.inference_pipeline.run.assert_called_with(ego_id="P151", target_id="P509")


def test_reset(session):
    app, ctx = session
    app.run(FIRST, ctx)
    app.run("Kalau dengan Maria?", ctx)
    assert app.run("reset", ctx)["status"] == "CONTEXT_RESET" and not ctx
    assert app.run("Kalau dengan dia?", ctx)["status"] == "NEEDS_CLARIFICATION"
    assert app.inference_pipeline.run.call_count == 2


def test_qwen_pronoun_is_bound_only_with_explicit_anchor(session):
    app, ctx = session
    app.run(FIRST, ctx)
    from tests.test_kg_rag_routing import reply
    app.question_parser.client.chat.return_value = reply({
        "intent": "RELATIONSHIP_QUERY", "question_type": "DIRECT_RELATIONSHIP",
        "ego_name": "Greis Juniwaty", "target_name": None, "ego_reference": "EXPLICIT_NAME",
        "target_reference": "PRONOUN", "needs_clarification": True, "clarification_reason": ""})
    out = app.run("Apa hubungan Greis Juniwaty dengan dia?", ctx)
    assert out["status"] == "COMPLETED"
    prompt = app.question_parser.client.chat.call_args.kwargs["messages"][-1]["content"]
    assert "Rezki" in prompt and "P076" not in prompt and "fact-" not in prompt
    app.inference_pipeline.run.assert_called_with(ego_id="P056", target_id="P076")
    app.run("Apa hubungan Maria dengan dia?", ctx)
    assert app.inference_pipeline.run.call_count == 2


def test_parser_cannot_replace_a_name_absent_from_question(session):
    app, ctx = session
    app.question_parser = Mock()
    app.question_parser.parse.return_value = {"success": True, "status": "PARSED",
        "extraction": {"intent": "RELATIONSHIP_QUERY", "ego_name": "Greis Juniwaty", "target_name": "P087"}}
    assert app.run(FIRST, ctx)["status"] == "NEEDS_CLARIFICATION"
    app.entity_resolver.resolve_many.assert_not_called()
