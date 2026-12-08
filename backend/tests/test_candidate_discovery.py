from unittest.mock import MagicMock

import pytest

from graph.family_retriever import FamilyRetriever


def discover(nodes, edges=(), depth=8, limit=None, fail_at=None):
    """Small transaction double with distinct graph keys and application IDs."""
    connection = MagicMock()
    tx = connection.session.return_value.__enter__.return_value.begin_transaction.return_value.__enter__.return_value
    expanded = []

    def run(query, **params):
        if "ego_id" in params:
            assert "MATCH (p:Person" in query
            return [{"key": k} for k, pid in nodes.items() if pid == params["ego_id"]][:2]
        assert "(n)-[:PARENT_OF|MARRIED_TO]-(neighbor)" in query
        if len(expanded) == fail_at:
            raise ConnectionError("disconnected")
        frontier = set(params["frontier"])
        expanded.append(frontier)
        neighbors = set()
        for start, kind, end in edges:
            if kind not in {"MARRIED_TO", "PARENT_OF"}:
                continue
            if start in frontier:
                neighbors.add(end)
            if end in frontier:
                neighbors.add(start)
        return [{"key": key, "person_id": nodes.get(key), "is_person": key in nodes}
                for key in sorted(neighbors)]

    tx.run.side_effect = run
    adapter = FamilyRetriever(connection, max_results=1)
    adapter.max_depth = depth
    return adapter.discover_candidates("E", max_candidates=limit), expanded


def test_discovery_traverses_both_directions_and_expands_each_node_once():
    nodes = {key: key for key in "EABCDX"}
    edges = [("A", "PARENT_OF", "E"), ("E", "PARENT_OF", "B"),
             ("C", "MARRIED_TO", "E"), ("E", "MARRIED_TO", "D"),
             ("A", "MARRIED_TO", "B"), ("A", "PARENT_OF", "E"), ("X", "OTHER", "E")]
    result, expanded = discover(nodes, edges)
    assert result == dict(ego_id="E", target_ids=list("ABCD"), candidate_count=4,
                          max_depth=8, max_candidates=None, status="COMPLETED",
                          discovery_complete=True, reason=None)
    assert expanded == [{"E"}, set("ABCD")]


@pytest.mark.parametrize("depth,expected", [(1, []), (2, ["B"]), (3, ["B", "C"])])
def test_depth_and_intermediate_without_person_label(depth, expected):
    result, _ = discover({key: key for key in "EBC"},
                         [("E", "PARENT_OF", "bridge"), ("bridge", "PARENT_OF", "B"),
                          ("C", "MARRIED_TO", "B")], depth=depth)
    assert result["target_ids"] == expected and result["discovery_complete"]


@pytest.mark.parametrize("nodes,status,reason", [
    ({}, "FAILED", "EGO_NOT_FOUND"), ({"A": "A"}, "FAILED", "EGO_NOT_FOUND"),
    ({"E": "E"}, "EMPTY", None), ({"1": "E", "2": "E"}, "FAILED", "AMBIGUOUS_EGO_ID"),
])
def test_empty_and_unresolved_ego(nodes, status, reason):
    result, _ = discover(nodes)
    assert (result["status"], result["reason"]) == (status, reason)
    assert result["discovery_complete"] == (status == "EMPTY") and result["target_ids"] == []


@pytest.mark.parametrize("limit,complete", [(1, False), (2, True)])
def test_cap_needs_an_additional_unique_target_to_prove_truncation(limit, complete):
    result, _ = discover({key: key for key in "EAB"},
                         [("E", "PARENT_OF", "A"), ("A", "MARRIED_TO", "B")], limit=limit)
    assert result["candidate_count"] == limit and result["discovery_complete"] == complete
    assert result["reason"] == (None if complete else "MAX_CANDIDATES_EXCEEDED")


@pytest.mark.parametrize("fail_at,status,expected", [(0, "FAILED", []), (1, "PARTIAL", ["A"])])
def test_interrupted_search_never_claims_completeness(fail_at, status, expected):
    result, _ = discover({"E": "E", "A": "A"}, [("E", "PARENT_OF", "A")], fail_at=fail_at)
    assert result["status"] == status and not result["discovery_complete"]
    assert result["reason"] == "GRAPH_QUERY_ERROR" and result["target_ids"] == expected


@pytest.mark.parametrize("extra_id,reason", [("A", "DUPLICATE_PERSON_ID"), (None, "INVALID_PERSON_ID")])
def test_bad_target_identity_is_not_silently_skipped(extra_id, reason):
    result, _ = discover({"E": "E", "a": "A", "b": extra_id},
                         [("E", "PARENT_OF", "a"), ("E", "MARRIED_TO", "b")])
    assert result["reason"] == reason and result["status"] == "PARTIAL"
    assert not result["discovery_complete"]
