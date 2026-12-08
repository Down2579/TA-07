"""Bounded midpoint retrieval and fail-closed application responses."""
from itertools import product
from unittest.mock import MagicMock, Mock

import pytest

from graph.family_retriever import FamilyRetriever
from pipeline.conversation_pipeline import ConversationPipeline
from pipeline.inference_pipeline import InferencePipeline


def edge(start, end, kind="PARENT_OF"):
    return {"type": kind, "start_id": start, "end_id": end, "properties": {"source": start}}


def row(ids, edges):
    return {"path_nodes": [{"id": key} for key in ids], "path_relationships": edges}


def half(side, ids, edges):
    return dict(row(ids, edges), side=side, node_keys=ids)


def adapter(records, segments=(), limit=200):
    conn = MagicMock()
    session = conn.session.return_value.__enter__.return_value
    edge_table, routes = [], []
    for path in records:
        route = []
        nodes = {n["id"]: n for n in path["path_nodes"]}
        for raw in path["path_relationships"]:
            key = str(len(edge_table))
            edge_table.append([key, nodes[raw["start_id"]], nodes[raw["end_id"]],
                               raw["type"], raw["properties"]])
            route.append(key)
        routes.append(route)
    session.run.side_effect = [
        [{"person_id": pid, "person": {"id": pid}} for pid in ("E", "T")] +
        [{"person_id": None, "edge_table": edge_table, "routes": routes}], segments,
    ]
    return FamilyRetriever(conn, max_results=limit)


def test_exact_limit_and_independent_parent_branches():
    paths = [row(["E", str(i), "T"], [edge(str(i), "E"), edge(str(i), "T")])
             for i in range(200)]
    v = adapter(paths).retrieve("E", "T")
    assert v["success"] and not v["summary"]["truncated"]
    assert len(v["facts"]) == 200 and v["summary"]["segment_count"] is None


def test_dense_pair_two_marriages_and_multiple_parents_preserve_all_identities():
    # Three left prefixes and three right suffixes join in nine distinct ways.
    prefixes = [half("left", ["E", wife, "P"], [edge("E", wife, "MARRIED_TO"), edge("P", wife)])
                for wife in ("A", "B", "C")]
    suffixes = [half("right", ["T", parent, "P"], [edge(parent, "T"), edge("P", parent)])
                for parent in ("X", "Y", "Z")]
    raw = [row(a["node_keys"] + b["node_keys"][-2::-1],
               a["path_relationships"] + b["path_relationships"][::-1])
           for a, b in product(prefixes, suffixes)]
    old = adapter(raw).retrieve("E", "T")
    new = adapter(raw[:7], prefixes + suffixes, limit=6).retrieve("E", "T")
    assert new["success"] and new["summary"]["segment_count"] == 6
    assert len(new["facts"]) == 9
    assert new["facts"] == old["facts"]


def test_midpoint_join_rejects_cycles_wrong_balance_and_excess_depth():
    r = FamilyRetriever(Mock())
    r.max_depth = 3
    left = half("left", ["E", "M"], [edge("M", "E")])
    right = half("right", ["T", "A", "M"], [edge("A", "T"), edge("M", "A")])
    cycle = half("right", ["T", "E", "M"], [edge("E", "T"), edge("M", "E")])
    long = half("right", ["T", "A", "B", "M"], [edge("A","T"),edge("B","A"),edge("M","B")])
    assert len(list(r._join_segments([left, right, cycle, long]))) == 1
    r.max_depth = 2
    assert not list(r._join_segments([left, right]))


def test_compressed_limit_stops_before_analyzer_and_reaches_application():
    rows = [row(["E", str(i), "T"], [edge(str(i), "E"), edge(str(i), "T")])
            for i in range(3)]
    segments = [half("left", ["E", str(i)], [edge(str(i), "E")]) for i in range(3)]
    analyzer, engine = Mock(), Mock()
    pipeline = InferencePipeline(adapter(rows, segments, limit=2),
                                 relationship_analyzer=analyzer, inference_engine=engine)
    parser, resolver = Mock(), Mock()
    parser.parse.return_value = {"success": True, "status": "PARSED", "extraction": {
        "intent": "RELATIONSHIP_QUERY", "ego_name": "E", "target_name": "T"}}
    resolver.resolve_many.return_value = {
        role: {"status": "RESOLVED", "person_id": pid}
        for role, pid in (("ego", "E"), ("target", "T"))}
    output = ConversationPipeline(parser, resolver, pipeline, Mock()).run("Apa hubungan E dengan T?")
    assert not output["success"] and output["status"] == "RESULT_LIMIT_EXCEEDED"
    error = output["error"]
    assert error["partial"] and error["partial_fact_count"] == error["max_results"] == 2
    assert error["retrieved_count"] == error["segment_count_lower_bound"] == 3
    assert output["inference"]["retrieval_status"] == error["type"] == output["status"]
    assert not analyzer.mock_calls and not engine.mock_calls


@pytest.mark.parametrize("exception,status", [
    (ConnectionError("closed"), "GRAPH_QUERY_ERROR"),
    (RuntimeError("unexpected"), "RETRIEVAL_ERROR"),
])
def test_database_failure_and_technical_error_are_distinct(exception, status):
    conn = Mock()
    conn.session.side_effect = exception
    result = InferencePipeline(FamilyRetriever(conn)).run("E", "T")
    assert result["retrieval_status"] == result["error"]["type"] == status
    assert result["error"]["cause"] == type(exception).__name__
    assert not result["error"]["partial"]


@pytest.mark.parametrize("marker,status", [
    ({"evidence_complete": False}, "INCOMPLETE_RETRIEVAL"),
    ({"summary": {"truncated": True}}, "RESULT_LIMIT_EXCEEDED"),
])
def test_success_flag_cannot_override_incomplete_evidence(marker, status):
    retriever, analyzer, engine = Mock(), Mock(), Mock()
    retriever.retrieve.return_value = dict(success=True, status="PATHS_FOUND",
                                           facts=[{"fact_id": "partial"}], **marker)
    pipeline = InferencePipeline(retriever, relationship_analyzer=analyzer, inference_engine=engine)
    result = pipeline.run("E", "T")
    assert not result["success"] and result["error"]["type"] == status
    assert result["error"]["partial_fact_count"] == 1
    assert not analyzer.mock_calls and not engine.mock_calls


@pytest.mark.parametrize("people,status", [
    ([], "EGO_NOT_FOUND"), (["T"], "EGO_NOT_FOUND"),
    (["E"], "TARGET_NOT_FOUND"), (["T", "E"], "NO_PATH_FOUND"),
])
def test_one_read_distinguishes_missing_people_from_missing_paths(people, status):
    conn = MagicMock()
    session = conn.session.return_value.__enter__.return_value
    session.run.return_value = [
        {"person_id": pid, "person": {"id": pid} if pid in people else None}
        for pid in ("T", "E")
    ]
    result = FamilyRetriever(conn).retrieve("E", "T")
    assert result["status"] == status and result["facts"] == []
    session.run.assert_called_once()
    assert session.run.call_args.kwargs == dict(ego_id="E", target_id="T", query_limit=201)


def test_shared_and_parallel_relationships_keep_order_direction_and_properties():
    retriever = FamilyRetriever(Mock())
    a, b, c = [{"id": k, "name": k} for k in "ABC"]
    table = [
        ("first", b, a, "PARENT_OF", {"source": 1}),
        ("second", b, a, "PARENT_OF", {"source": 2}),
        ("shared", b, c, "MARRIED_TO", {"source": 3}),
    ]
    routes = [["first", "shared"], ["second", "shared"]]
    restored = list(retriever._expand_routes("A", table, routes))
    for i, record in enumerate(restored, 1):
        assert record["path_nodes"] == [a, b, c]
        normalized = retriever._normalize_path(**record)
        assert normalized["relationship_sequence"] == ["UP", "SPOUSE"]
        assert [e["properties"]["source"] for e in normalized["edges"]] == [i, 3]
    assert len(restored) == 2


def test_complete_segments_supersede_primary_routes_before_expansion():
    conn = MagicMock()
    session = conn.session.return_value.__enter__.return_value
    session.run.side_effect = [
        [{"person_id": pid, "person": {"id": pid}} for pid in ("E", "T")] +
        [{"person_id": None, "edge_table": [], "routes": [["unused"]] * 3}],
        [half("left", ["E"], []), half("right", ["T", "E"], [edge("E", "T")])],
    ]
    result = FamilyRetriever(conn, max_results=2).retrieve("E", "T")
    assert result["success"] and result["evidence_complete"]
    assert result["summary"]["segment_count"] == 2
    assert [fact["path"]["node_ids"] for fact in result["facts"]] == [["E", "T"]]
