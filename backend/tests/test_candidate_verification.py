from copy import deepcopy
from unittest.mock import Mock, call

import pytest

from pipeline.candidate_verification import PairwiseCandidateVerifier
from tests.test_iteration4_graph_pipeline import bind_identity
from tests.test_pt013 import family, run


def match(target):
    graph = family("sib", False, "FM", "Manurung", "unknown", False)
    graph["evidence_complete"] = True
    graph["target"]["id"] = target
    for fact in graph["facts"]:
        fact["target_id"] = target
        path = fact["path"]
        path["nodes"][-1]["id"] = path["node_ids"][-1] = target
        path["edges"][-1].update(end_id=target, to_id=target)
        bind_identity(fact)
    return run(graph)


def setup(ids=("T",), status="COMPLETED"):
    retriever, pipe = Mock(), Mock()
    retriever.discover_candidates.return_value = dict(ego_id="E", target_ids=list(ids),
        discovery_complete=status in {"COMPLETED", "EMPTY"}, status=status, candidate_count=len(ids))
    return PairwiseCandidateVerifier(retriever, pipe), pipe


@pytest.mark.parametrize("ids,requested,category", [
    (["T"], "PT013", "verified"), (["U", "T"], "PT013", "verified"),
    (["T"], "PT014", "term_mismatch")])
def test_conclusive_preserves_pairwise(ids, requested, category):
    verifier, pipe = setup(ids)
    pairs = {t: match(t) for t in ids}
    original = deepcopy(pairs)
    pipe.run.side_effect = lambda ego_id, target_id: pairs[target_id]
    out = verifier.verify("E", requested)
    assert out["verification_complete"] and out["overall_status"] == "COMPLETED"
    assert out["verified_count"] == (len(ids) if category == "verified" else 0)
    assert out["reason"] == ("MATCHES_FOUND" if category == "verified" else "NO_MATCHES")
    assert pipe.run.call_args_list == [call(ego_id="E", target_id=t) for t in sorted(ids)]
    for row in out[category + "_candidates"]:
        evidence = original[row["target_id"]]["result"]["evidence_items"]
        assert row["evidence"] == evidence and row["inferred_term_id"] == "PT013"
        for field in ("rule_id", "fact_id", "path_id"):
            assert row[field + "s"] == sorted({h[field] for h in evidence})
        row["evidence"][0]["rule_id"] = "changed"
    assert pairs == original


@pytest.mark.parametrize("status,category", [
    ("INCOMPLETE", "incomplete"), ("AMBIGUOUS", "ambiguous"), ("PIPELINE_FAILED", "failed"),
    ("PROVISIONAL_MATCH", "unresolved"), ("UNKNOWN", "unresolved")])
def test_inconclusive_outcomes(status, category):
    verifier, pipe = setup()
    pipe.run.return_value = dict(status=status, success=status != "PIPELINE_FAILED", ego_id="E", target_id="T")
    out = verifier.verify("E", "PT013")
    assert out[category + "_candidates"][0]["inference_status"] == status
    assert not out["verification_complete"] and out["overall_status"] == "PARTIAL"


@pytest.mark.parametrize("status,ids,overall", [
    ("EMPTY", [], "COMPLETED"), ("PARTIAL", ["T"], "PARTIAL"), ("FAILED", [], "FAILED")])
def test_discovery(status, ids, overall):
    verifier, pipe = setup(ids, status)
    pipe.run.side_effect = lambda ego_id, target_id: match(target_id)
    out = verifier.verify("E", "PT013", max_candidates=1)
    verifier.retriever.discover_candidates.assert_called_once_with("E", max_candidates=1)
    assert out["overall_status"] == overall and out["verification_complete"] == (status == "EMPTY")
    assert pipe.run.call_count == len(ids) == out["verified_count"]


def test_continue_after_pair_exception_and_skip_duplicate_and_ego():
    verifier, pipe = setup(["E", "T", "U", "T"])
    pipe.run.side_effect = [RuntimeError("interrupted"), match("U")]
    out = verifier.verify("E", "PT013")
    assert pipe.run.call_args_list == [call(ego_id="E", target_id="T"), call(ego_id="E", target_id="U")]
    assert out["failed_candidates"][0]["target_id"] == "T" and out["verified_count"] == 1
    assert not out["discovery_complete"] and not out["verification_complete"]


@pytest.mark.parametrize("defect", ["rule_id", "path_id", "fact_id", "absent", "pair", "partial",
                                    "tampered_path", "selected_term_id", "malformed"])
def test_invalid_evidence_never_proves_match_or_mismatch(defect):
    verifier, pipe = setup()
    pair = match("T")
    decision = pair["result"]
    if defect in ("rule_id", "path_id", "fact_id"):
        for hit in decision["evidence_items"]:
            hit[defect] = "wrong"
        decision["candidates"][0]["evidence_items"] = deepcopy(decision["evidence_items"])
    elif defect == "absent":
        decision["evidence_items"] = []
    elif defect == "pair":
        pair["ego_id"] = "other"
    elif defect == "partial":
        pair["stages"]["family_retrieval"]["evidence_complete"] = False
    elif defect == "tampered_path":
        pair["stages"]["family_retrieval"]["facts"][0]["path"]["edges"][0]["properties"]["changed"] = 1
    elif defect == "selected_term_id":
        decision["selected_term_id"] = "PT014"
    else:
        pair = None
    pipe.run.return_value = pair
    out = verifier.verify("E", "PT013")
    assert len(out["unresolved_candidates"]) == 1 and not out["verified_candidates"]
    assert not out["term_mismatch_candidates"] and not out["verification_complete"]


def test_unknown_display_name_rejected_before_discovery():
    verifier, _ = setup()
    with pytest.raises(ValueError):
        verifier.verify("E", "Ito")
    verifier.retriever.discover_candidates.assert_not_called()


def test_complete_discovery_with_interrupted_pair_is_partial():
    verifier, pipe = setup(["T", "U"])
    pipe.run.side_effect = [match("T"), RuntimeError("interrupted")]
    out = verifier.verify("E", "PT013")
    assert out["discovery_complete"] and not out["verification_complete"]
    assert out["verified_count"] == 1 and out["failed_candidates"][0]["target_id"] == "U"
    assert out["overall_status"] == "PARTIAL" and out["reason"] == "INCONCLUSIVE_PAIRS"


def test_candidate_term_does_not_override_selection():
    verifier, pipe = setup()
    pair = match("T")
    pair["result"]["candidates"].append(dict(term_id="PT014", status="MATCH_FOUND"))
    pair["result"]["selected_term_name"] = "Lae"
    pipe.run.return_value = pair
    out = verifier.verify("E", "PT014")
    assert out["verification_complete"] and not out["verified_candidates"]
    assert out["term_mismatch_candidates"][0]["inferred_term_id"] == "PT013"
