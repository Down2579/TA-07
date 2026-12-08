from copy import deepcopy

import pytest

import chat_tuturin
import main
from engine.evidence_aggregator import EvidenceAggregator
from engine.inference_engine import InferenceEngine
from engine.relationship_code_mapper import RelationshipCodeMapper
from nlp.response_generator import ResponseGenerator
from pipeline.inference_pipeline import InferencePipeline
from tests.test_parent_evidence_contract import father_witness
from tests.test_iteration4_contract import base
from tests.test_iteration4_graph_pipeline import FakeRetriever, bind_identity, make_retrieval, person
from tuturin_rule_engine import PartuturanRuleEngine


def test_pipeline_projects_only_matching_path(monkeypatch):
    from dataclasses import replace
    from domain import affinal
    monkeypatch.setattr(affinal, "GRAPH_CONFIG", replace(affinal.GRAPH_CONFIG, parent_relationship="ORANG_TUA_DARI"))
    ego, father = person("E", "MALE"), person("F", "MALE")
    retrieval = make_retrieval([ego, father], ["UP"])
    supporting = retrieval["facts"][0]
    supporting["path"]["edges"][0]["source_type"] = "ORANG_TUA_DARI"
    bind_identity(supporting)
    other = make_retrieval([ego, father], ["SPOUSE"])["facts"][0]
    other["fact_id"] = "F-OTHER"
    other["path_id"] = other["path"]["path_id"] = "PATH-OTHER"
    retrieval["facts"].append(other)
    output = InferencePipeline(FakeRetriever(retrieval)).run("E", "F")
    result = output["result"]
    assert output["status"] == "MATCH_FOUND"
    assert result["evidence"]["path_ids"] == [supporting["path_id"]]
    assert [(e["rule_id"], e["fact_id"], e["path_id"]) for e in result["evidence_items"]] == [
        ("PT011-R01", supporting["fact_id"], supporting["path_id"])
    ]
    source = output["stages"]["family_retrieval"]["facts"][0]
    assert source["path"]["edges"][0]["source_type"] == "ORANG_TUA_DARI"


def test_pathless_hit_does_not_borrow_another_hits_path():
    mapped = RelationshipCodeMapper().map_fact(father_witness(base(relationship_type_code="PARENT",
                        lineage="PATERNAL", family_side="PATERNAL", marital_relation="NONE")))
    pathless = deepcopy(mapped)
    pathless["fact_id"] = "F-NO-PATH"
    del pathless["path_id"], pathless["path"]
    inference = InferenceEngine().infer({"facts": [mapped, pathless]})["inference"]
    # Re-aggregation also receives the representative path on the candidate.
    for result in (inference, EvidenceAggregator().aggregate(inference)):
        pair = result["results"][0]
        items = pair["candidates"][0]["evidence_items"]
        assert sorted((e["fact_id"], e["rule_id"], e.get("path_id")) for e in items) == [
            (mapped["fact_id"], "PT011-R01", mapped["path_id"]),
        ]
        assert pair["evidence"]["path_ids"] == [mapped["path_id"]]


@pytest.mark.parametrize("ego,target", [
    ("Manurung", "Manurung"), ("Manurung", "Sihombing"),
    ("", "Manurung"), ("Manurung", ""),
    ("", ""), ("", "Nababan"),
    ("Lumbantoruan", ""), ("Lumbantoruan", "Nababan"),
])
def test_father_rule_is_independent_of_endpoint_clans(ego, target):
    fact = base(ego_clan=ego, target_clan=target, same_clan=None, relationship_type="FATHER",
                target_gender="MALE", lineage="PATERNAL", marital_relation="NONE")
    result = PartuturanRuleEngine().infer([father_witness(fact)])
    assert result["status"] == "MATCH_FOUND"
    evidence = result["results"][0]["candidates"][0]["evidence"]
    assert [(hit["rule_id"], hit["source"]) for hit in evidence] == [("PT011-R01", None)]


@pytest.mark.parametrize("cli", [main, chat_tuturin])
@pytest.mark.parametrize("status,explanation", [
    ("MATCH_FOUND", "Amang"), ("INCOMPLETE", "belum dapat dipetakan"),
    ("AMBIGUOUS", "beberapa kemungkinan"), ("RULES_NOT_ELIGIBLE", "belum memenuhi"),
    ("PROVISIONAL_MATCH", "masih memerlukan konfirmasi"),
])
def test_cli_status_and_selected_term(cli, status, explanation, monkeypatch, capsys):
    monkeypatch.setattr(cli, "DEBUG_MODE", False)
    selected = status in {"MATCH_FOUND", "PROVISIONAL_MATCH"}
    decision = {"status": status, "selected_term_id": "PT011" if selected else None,
                "selected_term_name": "Amang" if selected else None}
    inference = {"status": status, "result": decision}
    answer = ResponseGenerator(object()).generate(inference)["answer"]
    cli.display_result({"status": "COMPLETED", "success": True, "answer": answer,
                        "inference": inference})
    output = capsys.readouterr().out
    assert "Status percakapan: COMPLETED" in output
    assert f"Status inferensi: {status}" in output
    assert explanation in output
    assert ("Istilah terpilih: Amang" in output) == (status == "MATCH_FOUND")
    assert ("Istilah sementara: Amang" in output) == (status == "PROVISIONAL_MATCH")
    assert ("Amang" in output) == selected
