"""Replay the thirteen validated relationships through both public entry points."""
from copy import deepcopy

import pytest

from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine


CASES = {
    "PT022-R01": ("MF", "D"), "PT038-R01": ("MM", "D"),
    "PT031-R01": ("MF?", "DD"), "PT032-R01": ("MFM", "DD"), "PT033-R01": ("MFF", "DD"),
    "PT024-R01": ("MFM", "SU"), "PT025-R01": ("MFF", "SU"),
    "PT039-R02": ("MFFMM", "SUDD"), "PT040-R02": ("MFFMF", "SUDD"),
    "PT042-R01": ("MFFFM", "UUUD"), "PT043-R01": ("MFFFM", "SUUD"),
    "PT044-R01": ("MFM", "DS"), "PT044-R02": ("MFMFM", "UDDS"),
}
GENDER = {"M": "MALE", "F": "FEMALE", "?": None}


def route(rule):
    genders, steps = CASES[rule]
    nodes = [person(str(i), GENDER[g]) for i, g in enumerate(genders)]
    return make_retrieval(nodes, [dict(S="SPOUSE", U="UP", D="DOWN")[s] for s in steps])


def direct_fact(rule_id, data):
    rule = PartuturanRuleEngine().get_rule(rule_id)
    return dict(data, ego_gender=data["path"]["nodes"][0]["gender"],
                target_gender=data["path"]["nodes"][-1]["gender"],
                **{k: rule[k] for k in ("relationship_type", "marital_relation", "lineage",
                                         "generation_distance") if k in rule})


def decision(rule_id, data, entry):
    if entry == "pipeline":
        result = run(data)
        return result["status"], result["result"]["evidence_items"]
    facts = [direct_fact(rule_id, f) for f in data["facts"]]
    pair, = PartuturanRuleEngine().infer(facts)["results"]
    return pair["status"], [h for c in pair["candidates"] for h in c["evidence"]]


@pytest.mark.parametrize("rule", CASES)
@pytest.mark.parametrize("entry", ["direct", "pipeline"])
def test_integrated_match(rule, entry):
    data = route(rule)
    status, hits = decision(rule, data, entry)
    assert status == "MATCH_FOUND"
    hit, = hits
    assert hit["rule_id"] == rule
    raw, = data["facts"]
    proof = hit["family_path"]
    assert proof["source_fact_id"] == raw["fact_id"]
    assert proof["path_id"] == raw["path_id"]
    assert proof["node_ids"] == raw["path"]["node_ids"]
    assert proof["directions"] == raw["path"]["relationship_sequence"]
    assert proof["edge_types"] == proof["source_types"] == [e["type"] for e in raw["path"]["edges"]]


@pytest.mark.parametrize("rule", CASES)
@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("defect", ["source", "path_id", "actor", "direction", "edge_type", "missing_edge"])
def test_broken_witness(rule, entry, defect):
    data = route(rule)
    fact, = data["facts"]
    path = fact["path"]
    if defect == "source":
        fact["source_fact_id"] = "OTHER"
    elif defect == "path_id":
        del fact["path_id"]
    elif defect == "actor":
        path["node_ids"][1] = path["node_ids"][0]
    elif defect == "direction":
        path["edges"][0]["direction"] = "INVALID"
    elif defect == "edge_type":
        edge = path["edges"][0]
        edge["type"] = "MARRIED_TO" if edge["type"] == "PARENT_OF" else "PARENT_OF"
    else:
        path["edges"].pop()
    assert decision(rule, data, entry) == ("INCOMPLETE", [])


@pytest.mark.parametrize("rule", CASES)
def test_direct_label_and_gender(rule):
    fact = direct_fact(rule, route(rule)["facts"][0])
    engine = PartuturanRuleEngine()
    evaluate = engine.inference_engine.evaluator.evaluate_rule
    definition = engine.get_rule(rule)
    assert evaluate(dict(fact, path=None), definition)["status"] == "INCOMPLETE"
    for role in ("ego_gender", "target_gender"):
        other = "MALE" if fact[role] == "FEMALE" else "FEMALE"
        changed = deepcopy(fact)
        changed[role] = other
        changed["path"]["nodes"][0 if role == "ego_gender" else -1]["gender"] = other
        allowed = role == "ego_gender" and role not in definition
        assert evaluate(changed, definition)["matched"] == allowed


@pytest.mark.parametrize("rule", ["PT039-R02", "PT040-R02", "PT042-R01", "PT043-R01", "PT044-R02"])
@pytest.mark.parametrize("entry", ["direct", "pipeline"])
def test_independent_shared_parents(rule, entry):
    data = route(rule)
    original, = data["facts"]
    second = deepcopy(original)
    path = second["path"]
    idx = path["relationship_sequence"].index("DOWN")
    shared = path["node_ids"][idx]
    path["nodes"][idx] = person("OTHER-PARENT", "MALE")
    path["node_ids"][idx] = "OTHER-PARENT"
    for edge in path["edges"]:
        for key in ("start_id","end_id","from_id","to_id"):
            if edge[key] == shared:
                edge[key] = "OTHER-PARENT"
    second["fact_id"] = "F2"
    second["path_id"] = path["path_id"] = "P2"
    data["facts"].append(second)
    if rule in ("PT039-R02", "PT040-R02"):
        wife = deepcopy(original)
        wife["fact_id"] = "F3"
        wife["path_id"] = wife["path"]["path_id"] = "P3"
        wife["path"]["nodes"][1]["id"] = wife["path"]["node_ids"][1] = "OTHER-WIFE"
        for edge in wife["path"]["edges"][:2]:
            for key in ("start_id","end_id","from_id","to_id"):
                if edge[key] == "1":
                    edge[key] = "OTHER-WIFE"
        data["facts"].append(wife)
    status, hits = decision(rule, data, entry)
    assert status == "MATCH_FOUND"
    assert {h["rule_id"] for h in hits} == {rule}
    assert {h["family_path"]["path_id"] for h in hits} == {f["path_id"] for f in data["facts"]}


@pytest.mark.parametrize("rule", ["PT032-R01", "PT033-R01"])
@pytest.mark.parametrize("entry", ["direct", "pipeline"])
def test_unknown_and_known_grandchild_paths_select_only_specific(rule, entry):
    data = route(rule)
    missing = route("PT031-R01")["facts"][0]
    missing.update(path_id="P2", fact_id="F2")
    missing["path"]["path_id"] = "P2"
    data["facts"].append(missing)
    if entry == "pipeline":
        status, hits = decision(rule, data, entry)
    else:
        facts = [direct_fact("PT031-R01", f) for f in data["facts"]]
        p, = PartuturanRuleEngine().infer(facts)["results"]
        status, hits = p["status"], [h for c in p["candidates"] for h in c["evidence"]]
    assert status == "MATCH_FOUND"
    assert [(h["rule_id"], h["path_id"]) for h in hits] == [(rule, data["facts"][0]["path_id"])]


@pytest.mark.parametrize("rule,other", [
    ("PT042-R01", "PT043-R01"), ("PT043-R01", "PT042-R01"),
    ("PT044-R01", "PT044-R02"), ("PT044-R02", "PT044-R01"),
    ("PT039-R02", "PT039-R01"), ("PT040-R02", "PT040-R01"),
])
def test_same_term_cannot_substitute_another_path(rule, other):
    engine = PartuturanRuleEngine()
    fact = direct_fact(other, route(rule)["facts"][0])
    assert not engine.inference_engine.evaluator.evaluate_rule(fact, engine.get_rule(other))["matched"]
