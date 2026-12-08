"""Kontrak PT016-PT021 pada jalur graf dan evaluasi rule langsung."""
from itertools import product

import pytest

from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_pt013 import run


def route(branch, gender, age, spouse=False):
    other = "MALE" if gender == "FEMALE" else "FEMALE"
    if branch == "sibling":
        ids, genders, directions = "EGT", [gender, "MALE", gender], ["UP", "DOWN"]
        order_index = 0
    else:
        ids = "EPGBC"
        genders = [gender, branch[0], "MALE", branch[1], gender]
        directions = ["UP", "UP", "DOWN", "DOWN"]
        order_index = 1
        if spouse:
            ids += "T"
            genders.append(other)
            directions.append("SPOUSE")
    data = make_retrieval([person(i, g) for i, g in zip(ids, genders)], directions)
    edges = data["facts"][0]["path"]["edges"]
    orders = (2, 1) if age == "OLDER" else (1, 2)
    for edge, order in zip(edges[order_index:], orders):
        edge["properties"]["birthOrder"] = order
    if branch != "sibling":
        edges[0]["properties"]["birthOrder"], edges[3]["properties"]["birthOrder"] = orders[::-1]
    return data


@pytest.mark.parametrize("gender,age", list(product(("MALE", "FEMALE"), ("OLDER", "YOUNGER"))))
@pytest.mark.parametrize("branch,spouse,suffix", [
    ("sibling", False, "01"),
    (("MALE", "MALE"), False, "02"), (("FEMALE", "FEMALE"), False, "03"),
    (("MALE", "MALE"), True, "04"), (("FEMALE", "FEMALE"), True, "04"),
])
def test_verified_seniority(branch, spouse, suffix, gender, age):
    data = route(branch, gender, age, spouse)
    result = run(data)
    term_id = {("MALE", "OLDER"): "PT020", ("MALE", "YOUNGER"): "PT021",
               ("FEMALE", "OLDER"): "PT018", ("FEMALE", "YOUNGER"): "PT019"}[data["target"]["gender"], age]
    assert result["status"] == "MATCH_FOUND", result
    assert result["result"]["selected_term_id"] == term_id
    hit, = result["result"]["evidence_items"]
    assert hit["rule_id"] == term_id + "-R" + suffix
    proof = hit["seniority_path"]
    assert proof["source_fact_id"] == data["facts"][0]["fact_id"]
    assert proof["path_id"] == hit["path_id"] == data["facts"][0]["path_id"]
    assert proof["common_father_id"] == "G"
    assert (proof["reference_id"], proof["relative_id"]) == (("E", "T") if branch == "sibling" else ("P", "B"))
    assert proof["relative_age"] == age


@pytest.mark.parametrize("issue", ["missing_order", "equal_order", "invalid_order", "target_gender",
                                  "cousin_gender", "maternal_uncle", "paternal_aunt"])
def test_insufficient_spouse_evidence(issue):
    branch = {"maternal_uncle": ("FEMALE", "MALE"), "paternal_aunt": ("MALE", "FEMALE")}.get(issue, ("MALE", "MALE"))
    data = route(branch, "MALE", "OLDER", True)
    path = data["facts"][0]["path"]
    if issue in ("target_gender", "cousin_gender"):
        path["nodes"][-1 if issue == "target_gender" else -2]["gender"] = None
    elif issue in ("missing_order", "equal_order", "invalid_order"):
        path["edges"][2]["properties"]["birthOrder"] = {"missing_order": None, "equal_order": 2, "invalid_order": True}[issue]
    result = run(data)
    assert result["status"] == "INCOMPLETE", result
    assert result["result"]["selected_term_id"] is None


@pytest.mark.parametrize("defect", ["no_path", "marriage", "blood", "target_id", "path_id",
                                   "order_claim", "source", "opposite_cousin"])
def test_direct_evaluation_requires_the_same_witness(defect):
    from tuturin_rule_engine import PartuturanRuleEngine

    data = route(("FEMALE", "FEMALE"), "MALE", "OLDER", True)
    fact, = data["facts"]
    fact.update(relationship_type="PARALLEL_COUSIN_WIFE", ego_gender="MALE", target_gender="FEMALE",
                relative_age="OLDER", generation_distance=0, marital_relation="BY_MARRIAGE")
    path = fact["path"]
    if defect == "no_path":
        del fact["path"]
    elif defect == "marriage":
        path["edges"][-1]["type"] = "PARENT_OF"
    elif defect == "blood":
        path["edges"][3]["start_id"] = "OTHER"
    elif defect == "target_id":
        fact["target_id"] = "OTHER"
    elif defect == "path_id":
        fact["path_id"] = "OTHER"
    elif defect == "order_claim":
        path["edges"][2]["properties"]["birthOrder"] = 3
    elif defect == "source":
        fact["source_provenance"] = {"source_fact_id": "OTHER"}
    else:
        path["nodes"][4]["gender"] = "FEMALE"
    decision, = PartuturanRuleEngine().infer([fact])["results"]
    assert decision["selected_term_id"] is None
    assert decision["candidates"] == []
