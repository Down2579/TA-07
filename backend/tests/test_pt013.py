"""Replayable, in-memory graph cases from AUDIT_PT013_ITO."""
from itertools import product

import pytest

from pipeline.inference_pipeline import InferencePipeline
from tests.test_iteration4_graph_pipeline import FakeRetriever, make_retrieval, person

GENDER = {"M": "MALE", "F": "FEMALE"}
SAME = "Manurung"


def cases():
    rows = [(branch, complete, genders, SAME)
            for branch in ("sib", "MM", "FF", "MF", "FM")
            for complete in ((False,) if branch == "sib" else (False, True))
            for genders in ("MF", "FM")]
    rows.extend((branch, True, "MF", clan)
                for branch in ("sib", "MM", "FF") for clan in ("Nababan", ""))
    rows.extend([("sib", True, "MM", SAME), ("sib", True, "FF", SAME),
                 ("MF", True, "FF", SAME)])
    return [(*row, age, reverse) for row in rows
            for age, reverse in product(("older", "younger", "unknown"), (False, True))]


def family(branch, complete, genders, clan, age, reverse):
    people = {"E": person("E", GENDER[genders[0]]), "T": person("T", GENDER[genders[1]], clan),
              "G": person("G", "MALE"), "H": person("H", "FEMALE")}
    if branch == "sib":
        routes = [("EGT", "UD"), ("EHT", "UD")]
    else:
        for key, sex in zip("PB", branch):
            people[key] = person(key, GENDER[sex])
        for key, sex in zip("XY", branch):
            people[key] = person(key, GENDER["F" if sex == "M" else "M"])
        routes = [("EPGBT", "UUDD")]
        if complete:
            routes.extend([("EXPGBT", "USUDD"), ("EPGBYT", "UUDSD")])
    facts = []
    for index, (ids, sequence) in enumerate(routes):
        if reverse:
            ids = ids[::-1]
            sequence = sequence[::-1].translate(str.maketrans("UD", "DU"))
        retrieval = make_retrieval([people[i] for i in ids],
                                   [dict(U="UP", D="DOWN", S="SPOUSE")[s] for s in sequence])
        fact, = retrieval["facts"]
        path = fact["path"]
        fact["path_id"] = path["path_id"] = f"P{index}"
        fact["fact_id"] = f"F{index}"
        for edge in path["edges"]:
            if age != "unknown" and edge["type"] == "PARENT_OF" and edge["end_id"] in "EPTB":
                first = edge["end_id"] in "EP"
                edge["properties"]["birthOrder"] = 2 if first == (age == "older") else 1
        facts.append(fact)
    retrieval["facts"] = facts
    return retrieval


def run(data):
    return InferencePipeline(FakeRetriever(data)).run(data["ego"]["id"], data["target"]["id"])


def outcome(result):
    return (result["status"], result["result"]["selected_term_id"],
            sorted({hit["rule_id"] for hit in result["result"]["evidence_items"]}))



def expected(case):
    branch, complete, genders, _, age, reverse = case
    if reverse:
        branch = branch if branch == "sib" else branch[::-1]
        genders = genders[::-1]
    if branch in ("sib", "MM", "FF") and genders in ("MF", "FM"):
        rule = "PT013-R01" if genders == "MF" else "PT013-R02"
    elif branch == "FM":
        rule = {"MM": "PT014-R01", "FM": "PT013-R02",
                "MF": "PT015-R01", "FF": "PT026-R02"}[genders]
    elif branch == "MF":
        if genders == "MF":
            rule = "PT013-R03"
        elif genders == "FF":
            return "NO_MATCH", None, []
        elif not complete:
            return "INCOMPLETE", None, []
        else:
            rule = "PT014-R02" if genders == "MM" else "PT015-R02"
    else:
        if age == "unknown":
            return "INCOMPLETE", None, []
        older = (age == "older") != reverse
        if genders == "MM":
            rule = "PT020-R01" if older else "PT021-R01"
        else:
            rule = "PT018-R01" if older else "PT019-R01"
    return "MATCH_FOUND", rule.split("-")[0], [rule]


def assert_probe(case, data):
    result = run(data)
    assert outcome(result) == expected(case)
    facts = {f["fact_id"]: f for f in data["facts"]}
    term = result["result"]["selected_term_id"]
    assert {c["term_id"] for c in result["result"]["candidates"]} == ({term} if term else set())
    hits = result["result"]["evidence_items"]
    for hit in hits:
        path = facts[hit["fact_id"]]["path"]
        assert hit["term_id"] == term
        assert hit["path_id"] == path["path_id"]
        if term == "PT013":
            ids = path["node_ids"]
            proof = hit["ito_path"]
            assert (proof["ego_id"], proof["target_id"]) == (ids[0], ids[-1])
            assert proof["directions"] == path["relationship_sequence"]
            assert proof["ego_parent_id"] == ids[1]
            assert proof["common_ancestor_id"] == ids[len(ids) // 2]
            assert proof.get("parent_sibling_id") == (ids[3] if len(ids) == 5 else None)
        elif term in ("PT014", "PT015", "PT026"):
            ids = path["node_ids"]
            assert ids[1:4] == (["B", "G", "P"] if case[-1] else ["P", "G", "B"])
        else:
            assert path["node_ids"][1] in ("G", "H")
    if term == "PT013":
        assert {hit["fact_id"] for hit in hits} == {
            key for key, f in facts.items() if "SPOUSE" not in f["path"]["relationship_sequence"]
        }
    assert set(result["result"]["evidence"]["path_ids"]) == {hit["path_id"] for hit in hits}


@pytest.mark.parametrize("case", cases(), ids=lambda case: "-".join(map(str, case)))
def test_audit_probe(case):
    assert_probe(case, family(*case))


@pytest.mark.parametrize("reverse", [False, True])
def test_only_one_shared_parent_and_both_clans_missing(reverse):
    case = ("sib", False, "MF", "", "unknown", reverse)
    data = family(*case)
    data["facts"] = data["facts"][:1]
    data["ego"]["marga"] = data["target"]["marga"] = ""
    assert_probe(case, data)


@pytest.mark.parametrize("genders,rule", [
    ("MMMF", "PT022-R02"), ("MMFM", "PT023-R01"), ("MMFF", "PT030-R01"),
    ("MMMM", "PT038-R02"), ("FMMM", "PT039-R01"), ("FMMF", "PT040-R01"),
])
def test_children_of_egos_sibling(genders, rule):
    nodes = [person(i, GENDER[g]) for i, g in zip("EGST", genders)]
    data = make_retrieval(nodes, ["UP", "DOWN", "DOWN"])
    result = run(data)
    assert outcome(result) == ("MATCH_FOUND", rule.split("-")[0], [rule])
    hit, = result["result"]["evidence_items"]
    fact, = result["stages"]["family_retrieval"]["facts"]
    assert (hit["fact_id"], hit["path_id"]) == (fact["fact_id"], fact["path_id"])
    assert fact["path"]["node_ids"] == ["E", "G", "S", "T"]


@pytest.mark.parametrize("defect", ["missing", "cross", "edge", "actor", "path_id", "gender", "spouse"])
def test_direct_engine_requires_consistent_blood_path(defect):
    from tuturin_rule_engine import PartuturanRuleEngine

    data = family("MF" if defect == "cross" else "FF", False, "MF", SAME, "unknown", False)
    fact, = data["facts"]
    fact.update(relationship_type="ITO_KINSHIP", ego_gender="MALE", target_gender="FEMALE",
                generation_distance=0, same_clan=True)
    path = fact["path"]
    if defect == "missing":
        del fact["path"]
    elif defect == "edge":
        path["edges"][1]["end_id"] = "OTHER"
    elif defect == "actor":
        fact["target_id"] = "OTHER"
    elif defect == "path_id":
        fact["path_id"] = "OTHER"
    elif defect == "gender":
        path["nodes"][0]["gender"] = "FEMALE"
    elif defect == "spouse":
        path["edges"][0]["type"] = "MARRIED_TO"
    engine = PartuturanRuleEngine()
    decision, = engine.infer([fact])["results"]
    assert decision["status"] == "INCOMPLETE"
    assert decision["selected_term_id"] is None and decision["candidates"] == []
    evaluation = engine.inference_engine.evaluator.evaluate_rule(fact, engine.get_rule("PT013-R01"))
    assert (evaluation["fact_id"], evaluation["rule_id"]) == ("F0", "PT013-R01")
    assert evaluation["missing_fields"] == ["ito_path"]
    assert "ito_path" not in evaluation and "path_id" not in evaluation


def test_reciprocal_rule_keeps_history_and_requires_blood_path():
    from tuturin_rule_engine import PartuturanRuleEngine

    engine = PartuturanRuleEngine(include_pending=True, include_unresolved=True)
    rule = engine.get_rule("PT013-R03")
    assert rule["validation_status"] == "CONFIRMED" and rule["enabled"]
    assert rule["previous_policy"]["enabled"] is False
    fact, = family("MF", False, "MF", SAME, "unknown", False)["facts"]
    fact.update(relationship_type="PATERNAL_AUNT_DAUGHTER", lineage="PATERNAL",
                ego_gender="MALE", target_gender="FEMALE", generation_distance=0, same_clan=True)
    evaluation = engine.inference_engine.evaluator.evaluate_rule(fact, rule)
    assert (evaluation["status"], evaluation["rule_id"], evaluation["fact_id"]) == (
        "MATCH", "PT013-R03", "F0")
    decision, = engine.infer([fact])["results"]
    assert decision["status"] == "MATCH_FOUND"
    assert decision["selected_term_id"] == "PT013"
    assert evaluation["ito_path"]["node_ids"] == ["E", "P", "G", "B", "T"]
    del fact["path"]
    rejected, = engine.infer([fact])["results"]
    assert rejected["status"] == "INCOMPLETE" and rejected["candidates"] == []



@pytest.mark.parametrize("reverse", [False, True])
def test_only_documented_parent_forwarded_to_mapper(reverse):
    case = ("FF", False, "MF", "Nababan", "unknown", reverse)
    data = family(*case)
    result = run(data)
    assert outcome(result) == expected(case)
    analyzed, = result["stages"]["relationship_analysis"]["facts"]
    parent_edge, = analyzed["target_parent_evidence"]
    assert analyzed["parent_sibling_spouse_id"] is None
    assert analyzed["parent_sibling_spouse_evidence"] is None
    assert analyzed["mapper_evidence_status"] == "BLOOD_PARENT_VERIFIED"
    hit, = result["result"]["evidence_items"]
    assert parent_edge["source_fact_ids"] == [hit["fact_id"]] == ["F0"]
    assert parent_edge["path_id"] == hit["path_id"] == "P0"
    assert parent_edge["subject_id"] == hit["ito_path"]["parent_sibling_id"] == ("P" if reverse else "B")
    assert parent_edge["object_id"] == hit["ito_path"]["target_id"] == ("E" if reverse else "T")

