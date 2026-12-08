
from unittest.mock import Mock, call

import pytest

from tests.test_kg_rag_routing import application


QUESTION = "Siapa saja Ito dari Greis Juniwaty?"


def outcome(ego, term):
    return dict(ego_id=ego, requested_term_id=term, discovery_complete=True,
                verification_complete=False, overall_status="PARTIAL", candidate_count=3,
                verified_count=1, verified_candidates=[dict(target_id="P168", verification_status="VERIFIED",
                    inferred_term_id=term, rule_ids=["RULE"], fact_ids=["FACT"], path_ids=["PATH"])],
                incomplete_candidates=[{"target_id": "UNCERTAIN"}],
                term_mismatch_candidates=[{"target_id": "OTHER"}], ambiguous_candidates=[],
                unresolved_candidates=[], failed_candidates=[], reason="INCONCLUSIVE_PAIRS")


@pytest.fixture
def service():
    app, resolver, writer = application()
    app.candidate_verifier = Mock()
    app.candidate_verifier.verify.side_effect = outcome
    resolver.resolve.side_effect = lambda name: dict(status="RESOLVED",
        person_id={"Greis Juniwaty": "P056", "Greis": "P056", "Maria": "P087"}[name], person={"name": name})
    return app, {}, writer


@pytest.mark.parametrize("q,name", [(QUESTION, "Greis Juniwaty"),
    ("Greis Juniwaty punya berapa orang Ito?", "Greis Juniwaty"),
    ("Siapa yang disebut Ito oleh Greis?", "Greis"),
    ("Tampilkan orang-orang yang merupakan Ito dari Greis.", "Greis")])
def test_explicit_forms(service, q, name):
    app, ctx, writer = service
    out = app.run(q, ctx)
    app.entity_resolver.resolve.assert_called_once_with(name)
    app.candidate_verifier.verify.assert_called_once_with("P056", "PT013")
    writer.chat.assert_not_called()
    assert out["reverse_lookup"] == outcome("P056", "PT013")
    assert "1 kandidat yang diperiksa belum dapat dipastikan" in out["answer"]
    assert "P168" in out["answer"] and "OTHER" not in out["answer"] and "UNCERTAIN" not in out["answer"]
    assert out["overall_status"] == "PARTIAL" and "belum lengkap" in out["answer"]


def test_followups_and_invalidation(service):
    app, ctx, _ = service
    app.run(QUESTION, ctx)
    for q in ["Berapa jumlahnya?", "Jelaskan salah satu hasilnya."]:
        out = app.run(q, ctx)
        assert out["previous_result"] and out["overall_status"] == "PARTIAL"
    assert all(v in out["answer"] for v in ["P168", "RULE", "FACT", "PATH"])
    app.run("Bagaimana dengan Pariban-nya?", ctx)
    app.run("Kalau Lae?", ctx)
    app.run("Ganti ego menjadi Maria", ctx)
    assert app.candidate_verifier.verify.call_args_list == [
        call("P056", "PT013"), call("P056", "PT015"), call("P056", "PT014"), call("P087", "PT014")]
    assert "Maria" in app.run("Berapa jumlahnya?", ctx)["answer"]
    assert app.run("Apa hubungan Ama Very dengan Ama Qelyn?", ctx)["status"] == "COMPLETED"
    assert app.run("Berapa jumlahnya?", ctx)["status"] == "NEEDS_CLARIFICATION"


@pytest.mark.parametrize("q", ["Siapa Ito saya?", "Siapa Ito?", "Siapa saja Blabla dari Greis?",
                                "Kalau Lae?", "Jelaskan salah satu hasilnya."])
def test_unknown_slots(service, q):
    app, ctx, _ = service
    assert app.run(q, ctx)["status"] == "NEEDS_CLARIFICATION"
    app.candidate_verifier.verify.assert_not_called()


def test_ambiguous_and_explicit_selection(service):
    app, ctx, _ = service
    app.entity_resolver.resolve.side_effect = None
    app.entity_resolver.resolve.return_value = dict(status="AMBIGUOUS", candidates=[
        {"id": i, "name": "Greis"} for i in ["P111", "P056"]])
    assert app.run("Siapa Ito dari Greis?", ctx)["status"] == "ENTITY_AMBIGUOUS"
    assert app.run("99", ctx)["status"] == "ENTITY_AMBIGUOUS"
    app.candidate_verifier.verify.assert_not_called()
    assert app.run("2", ctx)["status"] == "REVERSE_LOOKUP"
    app.candidate_verifier.verify.assert_called_once_with("P056", "PT013")


def test_not_found(service):
    app, ctx, _ = service
    app.entity_resolver.resolve.side_effect = None
    app.entity_resolver.resolve.return_value = {"status": "NOT_FOUND"}
    assert app.run(QUESTION, ctx)["status"] == "ENTITY_NOT_FOUND"
    app.candidate_verifier.verify.assert_not_called()


@pytest.mark.parametrize("failure", [RuntimeError("unavailable"),
                                     {"overall_status": "FAILED", "reason": "GRAPH_QUERY_ERROR"}])
def test_verifier_failure_clears_context(service, failure):
    app, ctx, _ = service
    app.run(QUESTION, ctx)
    verify = app.candidate_verifier.verify
    verify.side_effect = failure if isinstance(failure, Exception) else None
    verify.return_value = failure
    out = app.run("Kalau Lae?", ctx)
    assert not out["success"] and out["status"] == "REVERSE_LOOKUP_FAILED"
    if isinstance(failure, dict):
        assert out["reverse_lookup"] == failure and out["error"]["type"] == "GRAPH_QUERY_ERROR"
    assert app.run("Berapa jumlahnya?", ctx)["status"] == "NEEDS_CLARIFICATION"


def test_pairwise_context_does_not_supply_reverse_ego(service):
    app, ctx, _ = service
    assert app.run("Apa hubungan Ama Very dengan Ama Qelyn?", ctx)["status"] == "COMPLETED"
    assert app.run("Kalau Lae?", ctx)["status"] == "NEEDS_CLARIFICATION"
    app.candidate_verifier.verify.assert_not_called()


def test_definition_remains_grounded(service):
    app, ctx, writer = service
    # A writer citing the wrong document cannot answer an Ito definition.
    out = app.run("Apa itu Ito dalam Partuturan Batak Toba?", ctx)
    writer.chat.assert_called_once()
    assert out["status"] in {"GENERAL_QUERY", "KNOWLEDGE_INSUFFICIENT"}
    app.candidate_verifier.verify.assert_not_called()


def test_empty_complete_and_discovery_partial(service):
    app, ctx, _ = service
    result = outcome("P056", "PT013")
    result.update(verified_count=0, candidate_count=0, verified_candidates=[], incomplete_candidates=[],
                  term_mismatch_candidates=[], verification_complete=True, overall_status="COMPLETED")
    app.candidate_verifier.verify.side_effect = None
    app.candidate_verifier.verify.return_value = result
    out = app.run(QUESTION, ctx)
    assert "0 orang terverifikasi" in out["answer"] and "belum lengkap" not in out["answer"]
    result.update(discovery_complete=False, verification_complete=False, overall_status="PARTIAL")
    assert "Pencarian kandidat juga belum lengkap" in app.run(QUESTION, ctx)["answer"]


def test_inconsistent_result_cannot_be_displayed_as_complete(service):
    app, ctx, _ = service
    invalid = dict(outcome("P056", "PT013"), overall_status="COMPLETED", verification_complete=True)
    app.candidate_verifier.verify.side_effect = None
    app.candidate_verifier.verify.return_value = invalid
    assert app.run(QUESTION, ctx)["status"] == "REVERSE_LOOKUP_FAILED"
    assert "reverse_lookup" not in ctx["conversation"]


def test_reset_clears_explanation(service):
    app, ctx, _ = service
    app.run(QUESTION, ctx)
    app.run("reset", ctx)
    out = app.run("Jelaskan salah satu hasilnya.", ctx)
    assert out["status"] == "NEEDS_CLARIFICATION" and "P168" not in out["message"]
