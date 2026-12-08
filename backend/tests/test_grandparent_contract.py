"""Two upward parent edges support gender and family-side classifications."""
from copy import deepcopy

import pytest

from pipeline.inference_pipeline import InferencePipeline
from tests.test_iteration4_graph_pipeline import FakeRetriever, make_retrieval, person
from tuturin_rule_engine import PartuturanRuleEngine


def route(side, target, parent="P"):
    nodes = [person("E", "FEMALE"), person(parent, side), person("G", target)]
    data = make_retrieval(nodes, ["UP", "UP"])
    fact, = data["facts"]
    fact["fact_id"] = "F-" + parent
    fact["path_id"] = fact["path"]["path_id"] = "PATH-" + parent
    fact.update(relationship_type="ANCESTOR", target_gender=target, generation_distance=2)
    return data


def infer(data, entry):
    if entry == "master":
        pair, = PartuturanRuleEngine().infer(data["facts"])["results"]
        return pair["status"], pair, pair["evidence"]
    result = InferencePipeline(FakeRetriever(data)).run("E", "G")
    pair = result["result"]
    return result["status"], pair, pair["evidence_items"]


@pytest.mark.parametrize("entry", ["master", "pipeline"])
@pytest.mark.parametrize("side,expected,legacy", [
    ("MALE", "PT034", "MATERNAL"), ("FEMALE", "PT035", "PATERNAL"),
    ("UNKNOWN", None, "MATERNAL"),
])
@pytest.mark.parametrize("gender,general", [("MALE", "PT001"), ("FEMALE", "PT002")])
def test_priority_and_fallback(entry, side, expected, legacy, gender, general):
    data = route(side, gender)
    data["facts"][0].update(family_side=legacy, lineage=legacy)
    status, pair, hits = infer(data, entry)
    assert status == "MATCH_FOUND"
    assert pair["selected_term_id"] == (expected or general)
    assert pair["alternative_term_ids"] == ([general] if expected else [])
    terms = {general, expected} if expected else {general}
    assert {h["rule_id"] for h in hits} == {t + "-R01" for t in terms}
    for hit in hits:
        proof = hit["grandparent_path"]
        assert (hit["source_fact_id"], hit["path_id"]) == ("F-P", "PATH-P")
        assert proof["target_gender"] == gender
        assert (proof["ego_id"], proof["parent_id"], proof["target_id"]) == ("E", "P", "G")
        assert proof["lineage"] == {"MALE": "PATERNAL", "FEMALE": "MATERNAL"}.get(side)
        assert [(e["start_id"], e["end_id"]) for e in proof["edges"]] == [("P", "E"), ("G", "P")]


@pytest.mark.parametrize("entry", ["master", "pipeline"])
def test_unknown_gender(entry):
    status, pair, hits = infer(route("MALE", "UNKNOWN"), entry)
    assert status == "INCOMPLETE" and pair["selected_term_id"] is None and hits == []


@pytest.mark.parametrize("entry", ["master", "pipeline"])
def test_conflicting_lineages(entry):
    data = route("MALE", "MALE", "Dad")
    data["facts"].extend(route("FEMALE", "MALE", "Mom")["facts"])
    status, pair, hits = infer(data, entry)
    assert status == "AMBIGUOUS" and pair["selected_term_id"] is None
    assert {h["rule_id"] for h in hits} == {"PT001-R01", "PT034-R01", "PT035-R01"}


@pytest.mark.parametrize("code,gender,side", [
    ("GRANDFATHER", "MALE", "PATERNAL"), ("GRANDMOTHER", "FEMALE", "MATERNAL"),
    ("PATERNAL_GRANDPARENT", "FEMALE", "PATERNAL"), ("MATERNAL_GRANDPARENT", "MALE", "MATERNAL"),
])
@pytest.mark.parametrize("defect", ["missing", "direction", "foreign_endpoint", "wrong_edge",
                                    "path_id", "source_fact_id", "not_parent", "target_gender"])
def test_direct_master_checks_proof(code, gender, side, defect):
    data = route("MALE" if side == "PATERNAL" else "FEMALE", gender)
    f, = data["facts"]
    f.update(relationship_type=code, lineage=side)
    path = f["path"]
    if defect == "missing":
        del f["path"]
    elif defect == "direction":
        path["edges"][0]["direction"] = "DOWN"
    elif defect == "foreign_endpoint":
        path["nodes"][0]["id"] = "OTHER"
    elif defect == "wrong_edge":
        path["edges"][1]["end_id"] = "OTHER"
    elif defect == "path_id":
        f["path_id"] = "OTHER"
    elif defect == "source_fact_id":
        f["source_provenance"] = {"source_fact_id": "OTHER"}
    elif defect == "not_parent":
        path["edges"][0]["type"] = "MARRIED_TO"
    elif defect == "target_gender":
        path["nodes"][-1]["gender"] = "UNKNOWN"
    status, pair, hits = infer(data, "master")
    assert status != "MATCH_FOUND" and pair["selected_term_id"] is None and hits == []


@pytest.mark.parametrize("defect", ["different_sources", "different_paths", "different_witness", "gender"])
def test_unaligned_evidence_cannot_win(defect):
    data = route("MALE", "MALE")
    general = data["facts"][0]
    specific = deepcopy(general)
    for f, code in [(general, "GRANDFATHER"), (specific, "PATERNAL_GRANDPARENT")]:
        f.update(source_fact_id="F-P", fact_id="F-P::CANDIDATE::" + code, relationship_type=code,
                 lineage="PATERNAL")
    if defect == "different_sources":
        specific.update(source_fact_id="F-X", fact_id="F-X::CANDIDATE::PATERNAL_GRANDPARENT")
    elif defect == "different_paths":
        specific["path"]["path_id"] = specific["path_id"] = "PATH-X"
    elif defect == "different_witness":
        specific["path"] = route("MALE", "MALE", "Other")["facts"][0]["path"]
        specific["path"]["path_id"] = specific["path_id"]
    else:
        specific["target_gender"] = specific["path"]["nodes"][-1]["gender"] = "FEMALE"
    data["facts"].append(specific)
    status, pair, hits = infer(data, "master")
    assert status == "AMBIGUOUS" and pair["selected_term_id"] is None and len(hits) == 2



@pytest.mark.parametrize("legacy,gender,code", [
    ("PATERNAL", "FEMALE", "PATERNAL_GRANDPARENT"),
    ("MATERNAL", "MALE", "MATERNAL_GRANDPARENT"),
])
def test_typed_master_cannot_certify_opposite_side(legacy, gender, code):
    data = route(gender, "MALE")
    data["facts"][0].update(relationship_type=code, lineage=legacy)
    status, pair, hits = infer(data, "master")
    assert status != "MATCH_FOUND" and pair["selected_term_id"] is None and hits == []


def test_pipeline_requires_two_oriented_edges():
    data = route("MALE", "MALE")
    data["facts"][0]["path"]["edges"][1]["start_id"] = "OTHER"
    status, pair, hits = infer(data, "pipeline")
    assert status != "MATCH_FOUND" and pair.get("selected_term_id") is None and not hits


@pytest.mark.parametrize("generic,specific", [("PT031", "PT032"), ("PT016", "PT018"), ("PT017", "PT021")])
def test_existing_specificity_policy(generic, specific):
    from tuturin_rule_engine import ConflictResolver
    candidates = [{"term_id": generic}, {"term_id": specific}]
    assert ConflictResolver._specific_selection(candidates) == candidates[1]
