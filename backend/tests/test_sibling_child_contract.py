import pytest

from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine


CASES = {"PT038-R02": "MMM", "PT022-R02": "MMF", "PT023-R01": "MFM",
         "PT030-R01": "MFF", "PT039-R01": "FMM", "PT040-R01": "FMF"}
SEX = {"M": "MALE", "F": "FEMALE"}


def family(rule, parents="M", with_age=False):
    ego, sibling, target = [SEX[g] for g in CASES[rule]]
    facts = []
    for parent in parents:
        nodes = [person("E", ego), person(parent, SEX[parent]), person("S", sibling), person("T", target)]
        data = make_retrieval(nodes, ["UP", "DOWN", "DOWN"])
        fact, = data["facts"]
        fact["fact_id"] = "FACT-" + parent
        fact["path_id"] = fact["path"]["path_id"] = "PATH-" + parent
        for i, edge in enumerate(fact["path"]["edges"]):
            edge["source_type"] = "PARENT_OF"
            if with_age:
                edge["properties"]["birthOrder"] = 5 - i
                nodes[i]["age"] = 20 + i
        facts.append(fact)
    data["facts"] = facts
    return data


def decide(rule, data, entry):
    if entry == "pipeline":
        result = run(data)
        return result["status"], result["result"]["selected_term_id"], result["result"]["evidence_items"]
    engine = PartuturanRuleEngine()
    r = engine.get_rule(rule)
    facts = [dict(f, **{k: r[k] for k in ("ego_gender", "target_gender", "relationship_type",
                                           "generation_distance")}) for f in data["facts"]]
    result, = engine.infer(facts)["results"]
    return result["status"], result["selected_term_id"], [h for c in result["candidates"] for h in c["evidence"]]


@pytest.mark.parametrize("rule", CASES)
@pytest.mark.parametrize("parents", ["M", "F", "MF"])
@pytest.mark.parametrize("entry", ["pipeline", "direct"])
def test_verified_parent_witnesses(rule, parents, entry):
    for age in (False, True):
        status, term, hits = decide(rule, family(rule, parents, age), entry)
        assert (status, term) == ("MATCH_FOUND", rule.split("-")[0])
        assert {h["rule_id"] for h in hits} == {rule}
        proofs = [h["sibling_child_path"] for h in hits]
        assert {p["shared_parent_id"] for p in proofs} == set(parents)
        for p in proofs:
            parent = p["shared_parent_id"]
            assert p["node_ids"] == [p["ego_id"], parent, p["sibling_id"], p["target_id"]] == ["E", parent, "S", "T"]
            assert (p["source_fact_id"], p["path_id"]) == ("FACT-" + parent, "PATH-" + parent)
            assert p["directions"] == ["UP", "DOWN", "DOWN"]
            assert p["edge_types"] == p["source_types"] == ["PARENT_OF"] * 3


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("defect", ["distinct_parent", "missing_parent", "different_sibling", "direction",
                                   "type", "path_id", "source", "incomplete_source", "swapped_sibling",
                                   "swapped_endpoints", "missing_child_edge"])
def test_no_inference_from_broken_witness(entry, defect):
    data = family("PT038-R02")
    f, = data["facts"]
    p = f["path"]
    if defect in ("distinct_parent", "missing_parent"):
        p["edges"][1]["start_id"] = "OTHER" if defect == "distinct_parent" else None
    elif defect == "different_sibling":
        p["edges"][2]["start_id"] = "OTHER"
    elif defect == "direction":
        p["edges"][0]["direction"] = "DOWN"
    elif defect == "type":
        p["edges"][0]["type"] = "MARRIED_TO"
    elif defect == "path_id":
        f["path_id"] = "OTHER"
    elif defect in ("source", "incomplete_source"):
        f["source_provenance"] = {"path_id": "OTHER"} if defect == "source" else {}
    elif defect == "swapped_sibling":
        f["sibling_id"] = f["ego_id"]
    elif defect == "swapped_endpoints":
        p["nodes"][0], p["nodes"][-1] = p["nodes"][-1], p["nodes"][0]
    else:
        p["edges"].pop()
    assert decide("PT038-R02", data, entry) == ("INCOMPLETE", None, [])


@pytest.mark.parametrize("rule", CASES)
def test_direct_label_without_path(rule):
    data = family(rule)
    del data["facts"][0]["path"]
    assert decide(rule, data, "direct") == ("INCOMPLETE", None, [])


@pytest.mark.parametrize("actor", [0, 2, 3])
def test_gender_claim_must_agree_with_actor(actor):
    data = family("PT038-R02")
    data["facts"][0]["path"]["nodes"][actor]["gender"] = "FEMALE"
    assert decide("PT038-R02", data, "direct") == ("INCOMPLETE", None, [])


def test_distinct_parents_on_verified_path_are_distinguished_from_missing_data():
    nodes = [person(i, SEX[g]) for i, g in zip(("E", "P1", "P2", "S", "T"), "MMFMM")]
    data = make_retrieval(nodes, ["UP", "SPOUSE", "DOWN", "DOWN"])
    assert decide("PT038-R02", data, "pipeline") == ("INCOMPLETE", None, [])
    engine = PartuturanRuleEngine()
    rule = engine.get_rule("PT038-R02")
    fact = dict(data["facts"][0], relationship_type="BROTHER_SON", ego_gender="MALE",
                target_gender="MALE", generation_distance=1)
    evaluate = engine.inference_engine.evaluator.evaluate_rule
    assert evaluate(fact, rule)["sibling_child_path_issue"] == "DIFFERENT_PARENTS_ON_THIS_PATH"
    del fact["path"]
    result = evaluate(fact, rule)
    assert (result["status"], result["sibling_child_path_issue"]) == (
        "INCOMPLETE", "MISSING_OR_INCONSISTENT_WITNESS")
