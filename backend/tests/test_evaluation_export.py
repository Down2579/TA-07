import csv
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from evaluation.export import ANNOTATION, IDENTITY, export_predictions, pending_annotation, prediction
from tests.test_candidate_verification import match

CASE = dict(case_id="A", ego_id="E", target_id="T")
FOLDER = Path(__file__).resolve().parents[1] / "evaluation"


@pytest.mark.parametrize("mode", ["fixture", "mock", "live", "synthetic"])
def test_mode_and_bound_witnesses(mode):
    pair = match("T")
    out = prediction(pair, **CASE, execution_mode=mode)
    assert out["execution_mode"] == mode and out["predicted_term_id"] == "PT013"
    assert out["selected_rule_id"] == "PT013-R02"
    hits = pair["result"]["evidence_items"]
    assert len(out["witnesses"]) == len(hits) == 2
    for w, hit in zip(out["witnesses"], hits):
        assert (w["ego_id"], w["target_id"]) == ("E", "T")
        assert all(w[k] == hit[k] for k in ("term_id", "rule_id", "source_fact_id", "fact_id", "path_id"))
    assert not set(ANNOTATION).intersection(out)
    with pytest.raises(ValueError):
        prediction(pair, **CASE, execution_mode="auto")


@pytest.mark.parametrize("status", ["NO_MATCH", "INCOMPLETE", "AMBIGUOUS", "FAILED", "PIPELINE_FAILED"])
def test_status_and_absent_fields(status):
    pair = {"status": status}
    if status == "PIPELINE_FAILED":
        pair.update(retrieval_status="RESULT_LIMIT_EXCEEDED", error={"type": "RESULT_LIMIT_EXCEEDED"},
                    stages={"family_retrieval": {"status": "PARTIAL", "evidence_complete": False}})
    out = prediction(pair, **CASE, execution_mode="mock")
    assert out["predicted_status"] == status and out["witnesses"] is None
    assert all(out[k] is None for k in ("predicted_term_id", "selected_rule_id", "graph_snapshot",
                                        "started_at", "completed_at", "pipeline_version", "master_data_version"))
    if status == "PIPELINE_FAILED":
        assert out["retrieval_status"] == out["error_type"] == "RESULT_LIMIT_EXCEEDED"
        assert out["evidence_complete"] is False
    else:
        assert out["retrieval_status"] is out["evidence_complete"] is None


@pytest.mark.parametrize("key", ["selected_term_id", "actual_term_id", "predicted_term_id", "validation_source"])
def test_annotation_rejects_injected_labels(key):
    with pytest.raises(TypeError):
        pending_annotation(**CASE, **{key: "PT013"})
    row = pending_annotation(**CASE)
    assert row["actual_term_id"] is row["actual_status"] is None


@pytest.mark.parametrize("defect", ["output", "proof", "fact", "path"])
def test_foreign_evidence_rejected(defect):
    p = match("T")
    hit = p["result"]["evidence_items"][0]
    if defect == "output":
        p["ego_id"] = "foreign"
    elif defect == "proof":
        hit["ito_path"]["target_id"] = "foreign"
    elif defect == "fact":
        hit["source_fact_id"] = "foreign"
    else:
        hit["path_id"] = "foreign"
    with pytest.raises(ValueError):
        prediction(p, **CASE, execution_mode="fixture")


def test_directed_pair_is_export_unit(tmp_path):
    path = tmp_path / "predictions.jsonl"
    reverse = dict(case_id="B", ego_id="T", target_id="E")
    pipe = Mock()
    pipe.run.side_effect = [match("T"), {"status": "INCOMPLETE", "ego_id": "T", "target_id": "E"}]
    with pytest.raises(ValueError):
        export_predictions(path, [CASE, dict(CASE, case_id="another")], pipe, execution_mode="fixture")
    pipe.run.assert_not_called()
    assert export_predictions(path, [CASE, reverse], pipe, execution_mode="fixture") == 2
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [(r["ego_id"], r["target_id"]) for r in rows] == [("E", "T"), ("T", "E")]
    assert len(rows[0]["witnesses"]) == 2 and pipe.run.call_count == 2


def test_pilot_identity_and_separation():
    with (FOLDER / "pilot_annotations.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert tuple(reader.fieldnames) == IDENTITY + ANNOTATION
        identities = [(r["case_id"], r["ego_id"], r["target_id"]) for r in reader]
    assert len(identities) == len({p[0] for p in identities}) == len({p[1:] for p in identities})
    with (FOLDER / "pilot_predictions.jsonl").open(encoding="utf-8") as f:
        predictions = [json.loads(line) for line in f]
    assert identities == [(r["case_id"], r["ego_id"], r["target_id"]) for r in predictions]
    assert all(not set(ANNOTATION).intersection(r) for r in predictions)
