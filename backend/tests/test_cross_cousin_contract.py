"""Regression tests for the directed Tulang, Namboru and Amangboru contract."""
import pytest

from tests.test_iteration4_graph_pipeline import make_retrieval
from tests.test_pt013 import SAME, family, outcome, run
from tuturin_rule_engine import PartuturanRuleEngine, RULES


@pytest.mark.parametrize("age", ["older", "younger", "unknown"])
@pytest.mark.parametrize("branch,genders,rule", [
    ("FM", "MM", "PT014-R01"), ("FM", "FM", "PT013-R02"),
    ("FM", "MF", "PT015-R01"), ("FM", "FF", "PT026-R02"),
    ("MF", "MM", "PT014-R02"), ("MF", "FM", "PT015-R02"),
    ("MF", "MF", "PT013-R03"),
])
def test_directed_cross_cousin(branch, genders, rule, age):
    data = family(branch, True, genders, "Nababan", age, False)
    result = run(data)
    term = rule.split("-")[0]
    assert outcome(result) == ("MATCH_FOUND", term, [rule])
    detail = result["result"]
    assert [c["term_id"] for c in detail["candidates"]] == [term]
    hits = detail["evidence_items"]
    amangboru = rule in ("PT014-R02", "PT015-R02")
    expected_pairs = {("F0", "P0"), ("F2", "P2")} if amangboru else {("F0", "P0")}
    assert {(h["fact_id"], h["path_id"]) for h in hits} == expected_pairs
    for hit in hits:
        proof = hit.get("ito_path") or hit["kinship_path"]
        assert (proof["ego_id"], proof["target_id"]) == ("E", "T")
        assert proof["ego_gender"][0] + proof["target_gender"][0] == genders
        assert (proof["ego_parent_id"], proof["common_ancestor_id"], proof["parent_sibling_id"]) == ("P", "G", "B")
        assert proof["path_id"] == hit["path_id"]
        if amangboru:
            assert proof["husband_id"] == "Y"
            witnesses = proof["witnesses"]
            for role, expected in {
                "marriage": ("F2", "P2", "MARRIED_TO", "B", "Y"),
                "aunt_parent": ("F0", "P0", "PARENT_OF", "B", "T"),
                "husband_parent": ("F2", "P2", "PARENT_OF", "Y", "T"),
            }.items():
                edge = witnesses[role]
                assert tuple(edge[k] for k in ("fact_id", "path_id", "type", "start_id", "end_id")) == expected


@pytest.mark.parametrize("defect", ["aunt_parent", "marriage", "husband_parent",
                                    "unknown_ego", "unknown_target", "unknown_husband", "clan_only"])
def test_inadequate_family_evidence(defect):
    data = family("MF", True, "FM", SAME, "unknown", False)
    if defect == "aunt_parent":
        data["facts"] = data["facts"][2:]
    elif defect in ("marriage", "husband_parent"):
        # Change just one edge of the second witness path. The other required edge survives.
        extra = data["facts"][2]
        path = extra["path"]
        directions = list(path["relationship_sequence"])
        if defect == "marriage":
            directions[3] = "DOWN"
        else:
            directions[4] = "SPOUSE"
        extra["path"] = make_retrieval(path["nodes"], directions)["facts"][0]["path"]
        extra["path"]["path_id"] = extra["path_id"]
    elif defect == "clan_only":
        data.update(status="NO_PATH_FOUND", facts=[])
    else:
        actor = {"unknown_ego": "E", "unknown_target": "T", "unknown_husband": "Y"}[defect]
        for fact in data["facts"]:
            for node in fact["path"]["nodes"]:
                if node["id"] == actor:
                    node["gender"] = "UNKNOWN"
    result = run(data)
    status = "UNVERIFIED_KINSHIP" if defect == "clan_only" else "INCOMPLETE"
    assert outcome(result) == (status, None, [])
    detail = result["result"]
    assert detail["candidates"] == detail["evidence_items"] == []
    assert detail["evidence"]["fact_ids"] == detail["evidence"]["path_ids"] == []


@pytest.mark.parametrize("rule", [r for r in RULES if r["term_id"] in {"PT013", "PT014", "PT015", "PT026"}],
                         ids=lambda r: r["rule_id"])
def test_master_code_and_clan_cannot_substitute_for_path(rule):
    fields = ("ego_gender", "target_gender", "lineage", "marital_relation", "generation_distance", "relationship_type")
    fact = {key: rule[key] for key in fields if key in rule}
    fact.update(ego_id="E", target_id="T", fact_id="F", same_clan=True)
    pair, = PartuturanRuleEngine().infer([fact])["results"]
    assert pair["status"] == "INCOMPLETE"
    assert pair["selected_term_id"] is None and pair["candidates"] == []

