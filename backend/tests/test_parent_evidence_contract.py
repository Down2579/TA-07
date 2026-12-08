"""Regression cases from AUDIT_MENYELURUH_KG_RULE_ENGINE."""
import pytest

from tests.test_iteration4_graph_pipeline import bind_identity, make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine

# Parent/sibling roles are explicit; PT009-R02 has no mapped graph pattern.
CASES = {
    "PT003-R01": ("MMMF", "UUD"), "PT004-R01": ("MMMFM", "UUDS"),
    "PT005-R01": ("MMMM", "UUD"), "PT005-R02": ("MFMFM", "UUDS"),
    "PT006-R01": ("MMMM", "UUD"), "PT006-R02": ("MFMFM", "UUDS"),
    "PT007-R01": ("MMMMF", "UUDS"), "PT007-R02": ("MFMF", "UUD"),
    "PT008-R01": ("MMMMF", "UUDS"), "PT008-R02": ("MFMF", "UUD"),
    "PT009-R01": ("MFMM", "UUD"), "PT010-R01": ("MFMMF", "UUDS"),
    "PT011-R01": ("MM", "U"), "PT012-R01": ("MF", "U"),
    "PT041-R01": ("MFMMF", "SUDS"),
}


def route(rule_id):
    genders, sequence = CASES[rule_id]
    nodes = [person(str(i), {"M": "MALE", "F": "FEMALE"}[g]) for i, g in enumerate(genders)]
    data = make_retrieval(nodes, [{"U": "UP", "D": "DOWN", "S": "SPOUSE"}[s] for s in sequence])
    if rule_id[:5] in ("PT005", "PT006", "PT007", "PT008"):
        edges = data["facts"][0]["path"]["edges"]
        older = rule_id[:5] in ("PT005", "PT007")
        for edge, order in zip(edges[1:3], (2, 1) if older else (1, 2)):
            edge["properties"]["birthOrder"] = order
        bind_identity(data["facts"][0])
    return data


def fact_for(rule, data):
    fields = ("relationship_type", "lineage", "marital_relation", "generation_distance", "relative_age", "same_clan")
    return dict(data["facts"][0], ego_gender=data["ego"]["gender"], target_gender=data["target"]["gender"],
                **{k: rule[k] for k in fields if k in rule})


def father_witness(fact):
    path = make_retrieval([person(fact["ego_id"], fact["ego_gender"], fact.get("ego_clan")),
                           person(fact["target_id"], "MALE", fact.get("target_clan"))], ["UP"])["facts"][0]["path"]
    return bind_identity(dict(fact, path=path))


@pytest.mark.parametrize("rid", [*CASES, "PT009-R02"])
def test_audited_labels_require_graph_evidence(rid):
    engine = PartuturanRuleEngine()
    fact = fact_for(engine.get_rule(rid), route("PT009-R01" if rid == "PT009-R02" else rid))
    del fact["path"]
    decision, = engine.infer([fact])["results"]
    assert (decision["status"], decision["selected_term_id"]) == ("INCOMPLETE", None)


@pytest.mark.parametrize("rid", CASES)
def test_master_and_pipeline_bind_same_rule_and_path(rid):
    data = route(rid)
    engine = PartuturanRuleEngine()
    fact = fact_for(engine.get_rule(rid), data)
    decision, = engine.infer([fact])["results"]
    output = run(data)
    assert decision["status"] == output["status"] == "MATCH_FOUND"
    assert decision["selected_term_id"] == output["result"]["selected_term_id"] == rid[:5]
    direct, = decision["candidates"][0]["evidence"]
    hit, = output["result"]["evidence_items"]
    assert direct["rule_id"] == hit["rule_id"] == rid
    proof = hit["family_path"]
    assert proof == direct["family_path"]
    assert proof["path_id"] == fact["path_id"] and proof["source_fact_id"] == fact["fact_id"]
    assert proof["directions"] == fact["path"]["relationship_sequence"]
    assert proof["node_ids"] == fact["path"]["node_ids"]
    assert proof["source_types"] == proof["edge_types"] == [e["type"] for e in fact["path"]["edges"]]


@pytest.mark.parametrize("defect", ["endpoint", "node_ids", "edge", "direction", "source_type", "source",
                                    "path_id", "provenance", "wrong_branch"])
@pytest.mark.parametrize("entry", ["pipeline", "master"])
def test_invalid_witness(defect, entry):
    engine = PartuturanRuleEngine()
    data = route("PT004-R01")
    f, = data["facts"]
    path = f["path"]
    if defect == "endpoint":
        f["target_id"] = "OTHER"
    elif defect == "node_ids":
        path["node_ids"][1] = path["node_ids"][0]
    elif defect == "edge":
        path["edges"][0]["end_id"] = "OTHER"
    elif defect == "direction":
        path["edges"][0]["direction"] = "DOWN"
    elif defect == "source_type":
        path["edges"][0]["source_type"] = "FRIEND_OF"
    elif defect == "source":
        f["source_fact_id"] = "OTHER"
    elif defect == "path_id":
        del f["path_id"]
    elif defect == "provenance":
        f["source_provenance"] = {"path_id": "OTHER"}
    else:
        path["nodes"][3]["gender"] = "MALE"
    if entry == "pipeline":
        output = run(data)
        assert output["status"] == "INCOMPLETE"
    else:
        decision, = engine.infer([fact_for(engine.get_rule("PT004-R01"), data)])["results"]
        assert (decision["status"], decision["selected_term_id"]) == ("INCOMPLETE", None)


def test_clan_label_cannot_reuse_maternal_uncle_path():
    engine = PartuturanRuleEngine()
    rule = engine.get_rule("PT009-R02")
    fact = fact_for(rule, route("PT009-R01"))
    assert engine.infer([fact])["results"][0]["status"] == "INCOMPLETE"


@pytest.mark.parametrize("tamper", ["edge_properties", "source_identity", "path_identity"])
def test_retriever_ids_bind_content(tamper):
    from graph.family_retriever import FamilyRetriever
    engine = PartuturanRuleEngine()
    fact = fact_for(engine.get_rule("PT011-R01"), route("PT011-R01"))
    path = fact["path"]
    path["path_id"] = fact["path_id"] = FamilyRetriever.path_identity(path["node_ids"], path["edges"])
    fact["fact_id"] = FamilyRetriever.fact_identity(fact["ego_id"], fact["target_id"], fact["path_id"])
    assert engine.infer([fact])["status"] == "MATCH_FOUND"
    if tamper == "edge_properties":
        path["edges"][0]["properties"]["birthOrder"] = 9
    elif tamper == "source_identity":
        fact["fact_id"] = "FACT-" + "0" * 64
    else:
        path["path_id"] = fact["path_id"] = "PATH-" + "0" * 64
    assert engine.infer([fact])["status"] == "INCOMPLETE"


def test_valid_nonmatching_fact_and_retrieval_failure():
    engine = PartuturanRuleEngine()
    rule = engine.get_rule("PT011-R01")
    other = fact_for(engine.get_rule("PT012-R01"), route("PT012-R01"))
    assert PartuturanRuleEngine(rules=[rule]).infer([other])["status"] == "NO_MATCH"
    data = route("PT011-R01")
    data.update(success=False, status="RESULT_LIMIT_EXCEEDED", facts=[])
    failed = run(data)
    assert failed["status"] == "PIPELINE_FAILED"
    assert failed["stages"]["family_retrieval"]["status"] == "RESULT_LIMIT_EXCEEDED"
    data.update(success=True, status="NO_PATH_FOUND")
    data["ego"]["marga"] = ""
    assert run(data)["status"] == "NO_GRAPH_FACTS"


@pytest.mark.parametrize("entry", ["master", "pipeline"])
def test_opaque_but_consistent_ids_cannot_establish_origin(entry):
    data = route("PT011-R01")
    fact, = data["facts"]
    fact["fact_id"] = "unknown-fact"
    fact["path"]["path_id"] = fact["path_id"] = "unknown-path"
    engine = PartuturanRuleEngine()
    if entry == "master":
        result = engine.infer([fact_for(engine.get_rule("PT011-R01"), data)])
    else:
        result = run(data)
    assert result["status"] == "INCOMPLETE"


def test_missing_witness_precedes_scalar_mismatch():
    engine = PartuturanRuleEngine()
    fact = fact_for(engine.get_rule("PT011-R01"), route("PT011-R01"))
    del fact["path"]
    fact["generation_distance"] = 4
    assert engine.infer([fact])["status"] == "INCOMPLETE"
