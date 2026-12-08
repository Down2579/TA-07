"""Export one observation per directed pair, independently of human annotation."""
import json
from pathlib import Path

from domain.affinal import _bound_witness


MODES = {"live", "synthetic", "mock", "fixture"}
IDENTITY = ("case_id", "ego_id", "ego_name", "target_id", "target_name", "ego_gender", "target_gender")
ANNOTATION = ("actual_term_id", "accepted_term_ids", "actual_status", "validation_source",
              "validation_status", "annotator_id", "annotation_notes", "annotation_timestamp")


def pending_annotation(*, case_id, ego_id, target_id, ego_name=None, target_name=None,
                       ego_gender=None, target_gender=None):
    """Only identity data is accepted. Gold is entered independently by annotators."""
    row = dict(case_id=case_id, ego_id=ego_id, ego_name=ego_name, target_id=target_id,
               target_name=target_name, ego_gender=ego_gender, target_gender=target_gender)
    row.update(dict.fromkeys(ANNOTATION))
    row["validation_status"] = "PENDING_HUMAN_VALIDATION"
    return row


def _check_pair(record, ego_id, target_id):
    for key, expected in (("ego_id", ego_id), ("target_id", target_id)):
        if record.get(key) is not None and record[key] != expected:
            raise ValueError(f"{key} disagrees with requested pair")


def prediction(output, *, case_id, ego_id, target_id, execution_mode, master_data_version=None,
               graph_snapshot=None):
    if execution_mode not in MODES:
        raise ValueError("An explicit evaluation execution mode is required")
    if not all(isinstance(x, str) and x.strip() for x in (case_id, ego_id, target_id)):
        raise ValueError("Missing case or pair identity")
    decision = output.get("result") or {}
    provenance = output.get("provenance") or {}
    graph = (output.get("stages") or {}).get("family_retrieval") or {}
    for record in (output, provenance, decision):
        _check_pair(record, ego_id, target_id)
    for role, expected in (("ego", ego_id), ("target", target_id)):
        ident = (graph.get(role) or {}).get("id")
        if ident is not None and ident != expected:
            raise ValueError(f"Unexpected retrieval {role}")
    sources = {f["fact_id"]: f for f in graph.get("facts", [])}
    items = decision.get("evidence_items")
    witnesses = [] if items is not None else None
    for hit in items or ():
        _check_pair(hit, ego_id, target_id)
        fid = hit.get("fact_id")
        source_id = hit.get("source_fact_id")
        source = sources.get(source_id or fid)
        pid = hit.get("path_id")
        if source is None and (source_id or fid):
            raise ValueError("Evidence has no verifiable retrieval fact")
        if source is None:
            if pid or any(k.endswith("_path") for k in hit):
                raise ValueError("Path evidence cannot be bound to a source fact")
            witnesses.append({key: hit.get(key) for key in (
                "term_id", "rule_id", "fact_id", "source_fact_id", "path_id", "ego_id", "target_id")})
            continue
        if not _bound_witness(source):
            raise ValueError("Invalid retrieval fact")
        _check_pair(source, ego_id, target_id)
        if pid is not None and pid != source["path_id"]:
            raise ValueError("Evidence path differs from its source")
        if fid is not None and fid not in (source["fact_id"], f"{source['fact_id']}::CANDIDATE::{hit.get('relationship_type')}"):
            raise ValueError("Evidence fact differs from its source")
        for key, proof in hit.items():
            if key.endswith("_path") and isinstance(proof, dict):
                _check_pair(proof, ego_id, target_id)
                for field, expected in (("source_fact_id", source["fact_id"]), ("path_id", source["path_id"]),
                                        ("node_ids", source["path"]["node_ids"])):
                    if field in proof and proof[field] != expected:
                        raise ValueError(f"Inconsistent evidence {field}")
        witnesses.append(dict(term_id=hit.get("term_id"), rule_id=hit.get("rule_id"), fact_id=fid,
                              source_fact_id=source["fact_id"], path_id=pid, ego_id=ego_id, target_id=target_id))
    rules = (decision.get("selected_term_detail") or {}).get("rule_ids") or []
    metadata = output.get("metadata") or {}
    return dict(case_id=case_id, ego_id=ego_id, target_id=target_id,
                predicted_term_id=decision.get("selected_term_id"), predicted_status=output.get("status"),
                selected_rule_id=rules[0] if len(set(rules)) == 1 else None,
                witnesses=witnesses, evidence_complete=graph.get("evidence_complete"),
                retrieval_status=output.get("retrieval_status") or graph.get("status") or provenance.get("retrieval_status"),
                error_type=(output.get("error") or {}).get("type"), started_at=metadata.get("started_at"),
                completed_at=metadata.get("completed_at"), pipeline_version=metadata.get("pipeline_version"),
                master_data_version=master_data_version, graph_snapshot=graph_snapshot, execution_mode=execution_mode)


def export_predictions(path, cases, pipeline, *, execution_mode, master_data_version=None, graph_snapshot=None):
    """Create a new JSONL file only after all observations have been validated."""
    cases = list(cases)
    case_ids = {case["case_id"] for case in cases}
    pairs = {(case["ego_id"], case["target_id"]) for case in cases}
    if len(case_ids) != len(cases) or len(pairs) != len(cases):
        raise ValueError("Duplicate case_id or directed pair")
    lines = []
    for case in cases:
        ego, target = case["ego_id"], case["target_id"]
        row = prediction(pipeline.run(ego_id=ego, target_id=target), case_id=case["case_id"],
                         ego_id=ego, target_id=target, execution_mode=execution_mode,
                         master_data_version=master_data_version, graph_snapshot=graph_snapshot)
        lines.append(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.writelines(lines)
    return len(lines)
