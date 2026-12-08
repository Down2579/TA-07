"""Cultural matrix and source binding for cousin children, at both entry points."""
import pytest

from tests.test_iteration4_graph_pipeline import bind_identity, make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine

# Ego, connecting parent/sibling, cousin, order, adult rule, son/daughter rules.
ROWS = [
    ("F", "FM", "M", None, "PT013-R02", "PT039-R03", "PT040-R03"),
    ("F", "FF", "F", "younger", "PT019-R03", "PT038-R03", "PT022-R03"),
    ("F", "MM", "F", "older", "PT018-R02", "PT038-R03", "PT022-R03"),
    ("F", "MF", "M", None, "PT015-R02", "PT038-R03", "PT022-R03"),
    ("F", "FM", "F", None, "PT026-R02", "PT023-R02", "PT030-R02"),
    ("M", "MF", "F", None, "PT013-R03", "PT023-R02", "PT030-R02"),
    ("M", "FF", "M", "younger", "PT021-R03", "PT038-R03", "PT022-R03"),
    ("M", "MM", "M", "older", "PT020-R02", "PT038-R03", "PT022-R03"),
    ("M", "FM", "F", None, "PT015-R01", "PT038-R03", "PT022-R03"),
    ("M", "FM", "M", None, "PT014-R01", "PT039-R03", "PT040-R03"),
]
GENDER = {"M": "MALE", "F": "FEMALE"}


def graph(row, child):
    ego, branch, cousin, age, adult_rule, _, _ = row
    genders = dict(zip("EPGBCXT", [ego, branch[0], "M", branch[1], cousin,
                                   "F" if cousin == "M" else "M", child]))
    genders["H"] = "M"

    def route(ids, steps):
        return make_retrieval([person(n, GENDER[genders[n]]) for n in ids],
                              [{"U": "UP", "D": "DOWN", "S": "SPOUSE"}[s] for s in steps])
    data = route("EPGBCT", "UUDDD")
    primary, = data["facts"]
    primary["cousin_marriages"] = route("CX", "S")["facts"]
    if age:
        for edge, order in zip(primary["path"]["edges"][1:3], (2, 1) if age == "older" else (1, 2)):
            edge["properties"]["birthOrder"] = order
        bind_identity(primary)
    if adult_rule in ("PT014-R02", "PT015-R02"):
        data["facts"].extend(route("EPGBHCT", "UUDSDD")["facts"])
    return data


def direct_fact(data):
    f, *support = data["facts"]
    return dict(f, relationship_type="COUSIN_CHILD", cousin_parent_paths=support,
                ego_gender=data["ego"]["gender"], target_gender=data["target"]["gender"], generation_distance=1)


def evaluate(data, entry):
    if entry == "pipeline":
        result = run(data)
        return result["status"], result["result"]["selected_term_id"], result["result"]["evidence_items"]
    pair, = PartuturanRuleEngine().infer([direct_fact(data)])["results"]
    return pair["status"], pair["selected_term_id"], [h for c in pair["candidates"] for h in c["evidence"]]


@pytest.mark.parametrize("entry", ["pipeline", "master"])
@pytest.mark.parametrize("child", ["M", "F"])
@pytest.mark.parametrize("row", ROWS)
def test_matrix(entry, child, row):
    data = graph(row, child)
    status, term, hits = evaluate(data, entry)
    expected = row[5 if child == "M" else 6]
    assert (status, term) == ("MATCH_FOUND", expected[:5])
    hit, = hits
    proof = hit["cousin_child_path"]
    assert hit["rule_id"] == expected and proof["adult_evidence"]["rule_id"] == row[4]
    assert proof["adult_evidence"]["term_id"] == row[4][:5]
    groups = ["Ito dan Eda", "Anggi Baoa dan Anggi Boru", "Angkang Baoa dan Angkang Boru",
              "Pariban dan istrinya", "Eda dan Amang Bao", "Ito dan Tunggane",
              "Anggi Baoa dan Anggi Boru", "Angkang Baoa dan Angkang Boru",
              "Pariban dan suaminya", "Lae dan Inang Bao"]
    assert proof["adult_group"] == groups[ROWS.index(row)]
    assert proof["directions"] == ["UP", "UP", "DOWN", "DOWN", "DOWN"]
    assert (proof["ego_id"], proof["cousin_id"], proof["target_id"]) == ("E", "C", "T")
    raw = data["facts"][0]
    assert (proof["path_id"], proof["source_fact_id"]) == (raw["path_id"], raw["fact_id"])
    marriage, = proof["marriages"]
    assert (marriage["from_id"], marriage["spouse_id"], marriage["type"]) == ("C", "X", "MARRIED_TO")
    parent = proof["parent_edge"]
    assert (parent["start_id"], parent["end_id"], parent["type"]) == ("C", "T", "PARENT_OF")
    assert proof["adult_evidence"]["path_id"] != proof["path_id"]


@pytest.mark.parametrize("entry", ["pipeline", "master"])
@pytest.mark.parametrize("issue", ["wrong_parent", "spouse_child", "wrong_marriage", "no_marriage",
                                   "unknown_cousin", "unknown_child", "unknown_id", "bad_order",
                                   "bad_path", "bad_fact", "bad_direction", "bad_endpoint",
                                   "unproved_adult", "unproved_amangboru"])
def test_incomplete(entry, issue):
    data = graph(ROWS[3 if issue == "unproved_amangboru" else 1], "M")
    f = data["facts"][0]
    path = f["path"]
    if issue in ("wrong_parent", "spouse_child"):
        path["edges"][-1]["start_id"] = "X" if issue == "spouse_child" else "OTHER"
    elif issue == "bad_endpoint":
        path["edges"][-1]["to_id"] = "OTHER"
    elif issue == "wrong_marriage":
        f["cousin_marriages"] = make_retrieval([person("Other", "FEMALE"), person("X", "MALE")],
                                               ["SPOUSE"])["facts"]
    elif issue == "no_marriage":
        f["cousin_marriages"] = []
    elif issue == "unknown_cousin":
        path["nodes"][-2]["gender"] = "UNKNOWN"
    elif issue == "unknown_id":
        path["nodes"][-2]["id"] = None
    elif issue == "unknown_child":
        path["nodes"][-1]["gender"] = "UNKNOWN"
    elif issue == "bad_order":
        path["edges"][1]["properties"].clear()
        bind_identity(f)
    elif issue == "bad_fact":
        f["fact_id"] = "wrong"
    elif issue == "bad_path":
        f["path_id"] = path["path_id"] = "wrong"
    elif issue == "bad_direction":
        path["edges"][-1]["direction"] = "UP"
    elif issue == "unproved_adult":
        path["nodes"][1]["gender"] = "UNKNOWN"
    else:
        data["facts"].pop()
    status, term, hits = evaluate(data, entry)
    assert (status, term, hits) == ("INCOMPLETE", None, [])


@pytest.mark.parametrize("entry", ["master", "pipeline"])
def test_both_seniorities_for_same_cousin_are_ambiguous(entry):
    from copy import deepcopy
    data = graph(ROWS[1], "M")
    other = deepcopy(data["facts"][0])
    other["path"]["edges"][1]["properties"]["birthOrder"] = 3
    bind_identity(other)
    if entry == "pipeline":
        data["facts"].append(other)
        o = run(data)
        status, selected = o["status"], o["result"]["selected_term_id"]
    else:
        one = direct_fact(data)
        two = dict(one, **other)
        result, = PartuturanRuleEngine().infer([one, two])["results"]
        status, selected = result["status"], result["selected_term_id"]
    assert (status, selected) == ("AMBIGUOUS", None)


@pytest.mark.parametrize("index", [0, 5])
def test_opposite_ego_mapping_is_rejected(index):
    fact = direct_fact(graph(ROWS[index], "M"))
    engine = PartuturanRuleEngine()
    wrong_rule = "PT023-R02" if index == 0 else "PT039-R03"
    result = engine.inference_engine.evaluator.evaluate_rule(fact, engine.get_rule(wrong_rule))
    assert not result["matched"] and "adult_group" in result["mismatched_fields"]


def test_adult_cousin_and_child_of_sibling_keep_original_rules():
    data = graph(ROWS[0], "M")
    nodes = data["facts"][0]["path"]["nodes"]
    for actors, steps, expected in [(nodes[:-1], ["UP", "UP", "DOWN", "DOWN"], "PT013-R02"),
                                    ([nodes[0], nodes[2], nodes[-2], nodes[-1]],
                                     ["UP", "DOWN", "DOWN"], "PT039-R01")]:
        out = run(make_retrieval(actors, steps))
        assert out["status"] == "MATCH_FOUND"
        assert [hit["rule_id"] for hit in out["result"]["evidence_items"]] == [expected]


@pytest.mark.parametrize("issue", ["spouse_gender", "marriage_id", "second_spouse", "adult_disabled"])
def test_invalid_adult_or_spouse(issue):
    from tuturin_rule_engine import RULES
    data = graph(ROWS[0], "F")
    source = data["facts"][0]["cousin_marriages"][0]
    if issue == "spouse_gender":
        source["path"]["nodes"][-1]["gender"] = "MALE"
    elif issue == "marriage_id":
        source["fact_id"] = "unknown"
    elif issue == "second_spouse":
        data["facts"][0]["cousin_marriages"].extend(
            make_retrieval([person("C", "MALE"), person("X2", "FEMALE")], ["SPOUSE"])["facts"])
    rules = [dict(r, enabled=False) if issue == "adult_disabled" and r["rule_id"] == "PT013-R02" else r
             for r in RULES]
    assert PartuturanRuleEngine(rules=rules).infer([direct_fact(data)])["status"] == "INCOMPLETE"


def test_second_lae_route_requires_same_amangboru_witness():
    row = ("M", "MF", "M", None, "PT014-R02", "PT039-R03", "PT040-R03")
    data = graph(row, "M")
    status, term, hits = evaluate(data, "pipeline")
    assert (status, term) == ("MATCH_FOUND", "PT039")
    proof = hits[0]["cousin_child_path"]
    assert proof["adult_evidence"]["rule_id"] == "PT014-R02"
    supporting, = proof["adult_support_paths"]
    assert supporting["source_fact_id"] == data["facts"][1]["fact_id"]
    assert supporting["path_id"] == data["facts"][1]["path_id"]
    data["facts"][1]["path"]["edges"][3]["end_id"] = "OTHER"
    assert evaluate(data, "master") == ("INCOMPLETE", None, [])
