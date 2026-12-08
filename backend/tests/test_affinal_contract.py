"""Verify the graph and direct master entry points with the same path."""
import pytest

from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine


CASES = {
    "PT018-R05": ("MFMF", "SUD", "WIFE_SISTER"),
    "PT019-R05": ("MFMF", "SUD", "WIFE_SISTER"),
    "PT027-R02": ("MMFM", "UDS", "ITO_HUSBAND"),
    "PT027-R01": ("MFFM", "SUD", "WIFE_BROTHER"),
    "PT028-R01": ("FMMFM", "SUDS", "HUSBAND_SISTER_SPOUSE"),
    "PT029-R01": ("MMF", "DS", "SON_WIFE"),
}


def route(rule_id):
    genders, sequence, _ = CASES[rule_id]
    nodes = [person(str(i), {"M": "MALE", "F": "FEMALE"}[g]) for i, g in enumerate(genders)]
    data = make_retrieval(nodes, [dict(S="SPOUSE", U="UP", D="DOWN")[s] for s in sequence])
    if rule_id.endswith("R05"):
        edges = data["facts"][0]["path"]["edges"]
        orders = (2, 1) if rule_id == "PT018-R05" else (1, 2)
        for edge, order in zip(edges[1:], orders):
            edge["properties"]["birthOrder"] = order
        nodes[1]["age"], nodes[-1]["age"] = orders
    return data


def evaluate(rule, data, entry):
    if entry == "pipeline":
        result = run(data)
        return result["status"], result["result"]["evidence_items"]
    fact, = data["facts"]
    fact.update(relationship_type=CASES[rule][2], ego_gender=data["ego"]["gender"],
                target_gender=data["target"]["gender"], marital_relation="BY_MARRIAGE",
                generation_distance=int(rule == "PT029-R01"))
    result, = PartuturanRuleEngine().infer([fact])["results"]
    return result["status"], [h for c in result["candidates"] for h in c["evidence"]]


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("rule", CASES)
def test_verified_affinal_rule(entry, rule):
    data = route(rule)
    status, hits = evaluate(rule, data, entry)
    assert status == "MATCH_FOUND"
    hit, = hits
    assert hit["rule_id"] == rule
    proof = hit["affinal_path"]
    raw = data["facts"][0]
    assert proof["source_fact_id"] == raw["fact_id"]
    assert proof["path_id"] == hit["path_id"] == raw["path_id"]
    assert proof["node_ids"] == raw["path"]["node_ids"]
    assert proof["edge_types"] == [e["type"] for e in raw["path"]["edges"]]
    if rule.endswith("R05"):
        assert (proof["wife_id"], proof["common_father_id"], proof["sister_id"]) == ("1", "2", "3")
        assert (proof["wife_birth_order"], proof["sister_birth_order"]) == (
            (2, 1) if rule == "PT018-R05" else (1, 2))


@pytest.mark.parametrize("rule", CASES)
def test_labels_without_path(rule):
    data = route(rule)
    del data["facts"][0]["path"]
    assert evaluate(rule, data, "direct") == ("INCOMPLETE", [])


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("rule,defect", [
    ("PT027-R01", "blood"), ("PT028-R01", "marriage_first"),
    ("PT028-R01", "marriage_last"), ("PT028-R01", "blood"),
    ("PT029-R01", "unknown_ego"), ("PT029-R01", "marriage_last"),
    ("PT018-R05", "equal"), ("PT019-R05", "missing"), ("PT019-R05", "invalid"),
    ("PT018-R05", "wife_id"), ("PT019-R05", "father_id"),
    ("PT019-R05", "mother"), ("PT018-R05", "blood"), ("PT028-R01", "direction"),
])
def test_incomplete_evidence(entry, rule, defect):
    data = route(rule)
    path = data["facts"][0]["path"]
    nodes, edges = path["nodes"], path["edges"]
    if defect == "blood":
        edges[2]["start_id"] = "other-parent"
    elif defect.startswith("marriage"):
        edges[0 if defect.endswith("first") else -1]["type"] = "PARENT_OF"
    elif defect == "direction":
        edges[1]["direction"] = "DOWN"
    elif defect == "unknown_ego":
        nodes[0]["gender"] = None
    elif defect in ("wife_id", "father_id"):
        nodes[1 if defect == "wife_id" else 2]["id"] = None
    elif defect == "mother":
        nodes[2]["gender"] = "FEMALE"
    else:
        edges[2]["properties"]["birthOrder"] = {
            "equal": edges[1]["properties"]["birthOrder"], "missing": None, "invalid": False}[defect]
    assert evaluate(rule, data, entry) == ("INCOMPLETE", [])


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("rule", CASES)
def test_other_ego_gender(entry, rule):
    data = route(rule)
    data["ego"]["gender"] = "MALE" if rule == "PT028-R01" else "FEMALE"
    status, hits = evaluate(rule, data, entry)
    assert status != "MATCH_FOUND" and not hits


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
def test_conflicting_sister_orders(entry):
    older, younger = route("PT018-R05"), route("PT019-R05")
    second, = younger["facts"]
    second.update(fact_id="SECOND", path_id="SECOND-PATH")
    second["path"]["path_id"] = second["path_id"]
    older["facts"].append(second)
    if entry == "pipeline":
        decision = run(older)
        assert decision["result"]["selected_term_id"] is None
    else:
        for fact in older["facts"]:
            fact.update(ego_gender="MALE", target_gender="FEMALE", relationship_type="WIFE_SISTER",
                        marital_relation="BY_MARRIAGE", generation_distance=0)
        decision, = PartuturanRuleEngine().infer(older["facts"])["results"]
        assert decision["selected_term_id"] is None
    assert decision["status"] == "INCOMPLETE"


def test_wrong_son_and_spouse_roles():
    data = route("PT029-R01")
    data["facts"][0]["path"]["nodes"][1]["gender"] = "FEMALE"
    for entry in ("direct", "pipeline"):
        assert evaluate("PT029-R01", data, entry) == ("INCOMPLETE", [])


def test_forged_source_or_seniority_claim():
    for extra in ({"source_provenance": {"source_fact_id": "OTHER"}}, {"relative_age": "YOUNGER"}):
        data = route("PT018-R05")
        data["facts"][0].update(extra)
        assert evaluate("PT018-R05", data, "direct") == ("INCOMPLETE", [])
