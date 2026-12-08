"""Both entry points must bind PT013 and marriage to the same retrieved path."""
import pytest

from graph.family_retriever import FamilyRetriever
from tests.test_affinal_contract import evaluate
from tests.test_iteration4_graph_pipeline import make_retrieval, person
from tests.test_pt013 import run
from tuturin_rule_engine import PartuturanRuleEngine, RULES


def family(genders, sequence, ids=None):
    ids = ids or list("ABCDEF")[:len(genders)]
    nodes = [person(i, {"M": "MALE", "F": "FEMALE"}[g]) for i, g in zip(ids, genders)]
    return make_retrieval(nodes, [{"U": "UP", "D": "DOWN", "S": "SPOUSE"}[s] for s in sequence])


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("genders, sequence, ito_rule", [
    ("MMFM", "UDS", "PT013-R01"),
    ("MMMMFM", "UUDDS", "PT013-R01"),  # paternal parallel cousin
    ("MFMFFM", "UUDDS", "PT013-R01"),  # maternal parallel cousin
    ("MMMFFM", "UUDDS", "PT013-R03"),  # father's sister's daughter
])
def test_bound_ito_marriage(entry, genders, sequence, ito_rule):
    data = family(genders, sequence)
    status, hits = evaluate("PT027-R02", data, entry)
    hit, = hits
    assert (status, hit["term_id"], hit["rule_id"]) == ("MATCH_FOUND", "PT027", "PT027-R02")
    proof = hit["affinal_path"]
    raw, = data["facts"]
    ids = raw["path"]["node_ids"]
    assert proof["relationship_code"] == "ITO_HUSBAND"
    assert (proof["node_ids"], proof["source_fact_id"], proof["path_id"]) == (ids, raw["fact_id"], raw["path_id"])
    ito = proof["ito_evidence"]
    prefix_id = FamilyRetriever.path_identity(ids[:-1], raw["path"]["edges"][:-1])
    assert (ito["rule_id"], ito["term_id"], ito["path_id"]) == (ito_rule, "PT013", prefix_id)
    assert ito["fact_id"] == FamilyRetriever.fact_identity(ids[0], ids[-2], prefix_id)
    assert ito["ito_path"]["node_ids"] == ids[:-1]
    assert ito["ito_path"]["target_id"] == proof["ito_person_id"] == ids[-2]
    assert proof["marriage"] == {"type": "MARRIED_TO", "direction": "SPOUSE",
                                "start_id": ids[-2], "end_id": ids[-1]}


@pytest.mark.parametrize("entry", ["direct", "pipeline"])
@pytest.mark.parametrize("issue", ["female_ego", "not_ito", "not_husband", "other_woman",
                                   "no_marriage", "wrong_direction", "wrong_path_id",
                                   "wrong_fact_id", "wrong_endpoint", "marriage_only"])
def test_insufficient_witness(entry, issue):
    data = family("MMFM", "UDS")
    if issue == "female_ego":
        data = family("FMFM", "UDS")
    elif issue == "not_ito":
        data = family("MFMMFM", "UUDDS")  # maternal uncle's daughter
    elif issue == "not_husband":
        data = family("MMFF", "UDS")
    elif issue == "marriage_only":
        data = family("MM", "S")
    f, = data["facts"]
    path = f["path"]
    if issue == "other_woman":
        path["edges"][-1]["start_id"] = "OTHER"
    elif issue == "no_marriage":
        path["edges"].pop()
    elif issue == "wrong_direction":
        path["edges"][-1]["direction"] = "DOWN"
    elif issue == "wrong_path_id":
        path["path_id"] = f["path_id"] = "PATH-" + "A" * 64
    elif issue == "wrong_fact_id":
        f["fact_id"] = "FACT-" + "A" * 64
    elif issue == "wrong_endpoint":
        f["target_id"] = "OTHER"
    status, hits = evaluate("PT027-R02", data, entry)
    assert status in {"INCOMPLETE", "NO_MATCH"} and not hits


def test_dependency_must_be_eligible():
    data = family("MMMFFM", "UUDDS")
    f, = data["facts"]
    f.update(ego_gender="MALE", target_gender="MALE", relationship_type="ITO_HUSBAND",
             marital_relation="BY_MARRIAGE", generation_distance=0)
    rules = [dict(r, enabled=False) if r["rule_id"] == "PT013-R03" else r for r in RULES]
    assert PartuturanRuleEngine(rules=rules).infer([f])["status"] == "INCOMPLETE"


def test_qelyn_very_both_perspectives():
    ids = ["P509", "P501", "P205", "P151"]
    for genders, seq, actors, rule in [("MMFM", "UDS", ids, "PT027-R02"),
                                      ("MFMM", "SUD", ids[::-1], "PT027-R01")]:
        out = run(family(genders, seq, actors))
        assert (out["status"], out["result"]["selected_term_id"]) == ("MATCH_FOUND", "PT027")
        hit, = out["result"]["evidence_items"]
        assert hit["rule_id"] == rule
