"""Run explicitly against the partuturan tarombo: pytest -s tests/live_family_retrieval.py."""
from collections import Counter
from unittest.mock import patch

import pytest

from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.inference_pipeline import InferencePipeline
from tuturin_rule_engine import RuleEvaluator


@pytest.fixture(scope="module")
def connection():
    with Neo4jConnection() as conn:
        yield conn


@pytest.mark.parametrize("target,count,expected_rule,baseline", [
    ("P190", 225, "PT004-R01", None), ("P170", 202, "PT018-R02", None), ("P168", 202, "PT013-R02", None),
    ("P173", 202, "PT018-R02", None), ("P169", 202, "PT013-R02", None), ("P187", 186, "PT003-R01", "Bou"),
    ("P180", 142, "PT038-R03", "Anak"), ("P176", 142, "PT039-R03", "Paraman"),
])
def test_actual_pair(connection, target, count, expected_rule, baseline, monkeypatch):
    adapter = FamilyRetriever(connection)
    evaluated = Counter()
    evaluate = RuleEvaluator.evaluate_rule

    def trace(self, fact, rule, **kwargs):
        evaluated[rule["rule_id"]] += 1
        return evaluate(self, fact, rule, **kwargs)

    monkeypatch.setattr(RuleEvaluator, "evaluate_rule", trace)
    output = InferencePipeline(adapter).run("P056", target)
    stages = output["stages"]
    graph = stages["family_retrieval"]
    assert graph["status"] == "PATHS_FOUND" and not graph["summary"]["truncated"]
    query = adapter._build_path_query().replace("LIMIT $query_limit", "")
    with connection.session() as session:
        oracle = {adapter._normalize_path(rec["path_nodes"], rec["path_relationships"])["path_id"]
                  for rec in session.run(query, ego_id="P056", target_id=target)}
    assert len(oracle) == count
    assert oracle == {fact["path_id"] for fact in graph["facts"]}
    assert all(fact["fact_id"] == adapter.fact_identity("P056", target, fact["path_id"])
               for fact in graph["facts"])
    result = output["result"]
    assert output["status"] == "MATCH_FOUND"
    if baseline:
        assert result["selected_term_name"] == baseline
    winners = {item["rule_id"] for item in result["evidence_items"]}
    assert winners == {expected_rule} and expected_rule in evaluated
    codes = {code for fact in stages["relationship_mapping"]["facts"]
             for code in fact["candidate_relationship_codes"]}
    print(target, sorted(codes), "rules", len(evaluated), "calls", evaluated.total(),
          "evidence", sorted(winners), "term", result["selected_term_name"])


def test_actual_database_query_error(connection):
    adapter = FamilyRetriever(connection)
    # Force an actual server rejection without issuing a write.
    with patch.object(adapter, "_build_path_query", return_value="RETURN missing_variable"):
        error = InferencePipeline(adapter).run("P056", "P190")["error"]
    assert error["type"] == "GRAPH_QUERY_ERROR" and not error["partial"]
