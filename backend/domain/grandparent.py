"""Structural contract for two-generation ancestors."""
from analyzer.relationship_analyzer import RelationshipAnalysisError, RelationshipAnalyzer

RULE_CODES = {
    "PT001-R01": "GRANDFATHER",
    "PT002-R01": "GRANDMOTHER",
    "PT034-R01": "PATERNAL_GRANDPARENT",
    "PT035-R01": "MATERNAL_GRANDPARENT",
}


def grandparent_evidence(fact):
    path = fact.get("path")
    fact_id = fact.get("fact_id")
    source_id = fact.get("source_fact_id", fact_id)
    path_id = fact.get("path_id")
    if not all(isinstance(v, str) and v.strip() for v in (fact_id, source_id, path_id)):
        return None
    if not isinstance(path, dict) or path.get("path_id") != path_id:
        return None
    if "source_fact_id" in path and path["source_fact_id"] != source_id:
        return None
    provenance = fact.get("source_provenance", {})
    if not isinstance(provenance, dict) or any(
        key in provenance and provenance[key] != value
        for key, value in (("fact_id", fact_id), ("source_fact_id", source_id),
                           ("path_id", path_id), ("path", path))
    ):
        return None
    if "::CANDIDATE::" in fact_id and fact_id.split("::CANDIDATE::", 1)[0] != source_id:
        return None
    try:
        _, nodes, edges, directions = RelationshipAnalyzer()._validate_path(fact)
    except RelationshipAnalysisError:
        return None
    if directions != ("UP", "UP") or any(edge.get("direction") != "UP" for edge in path["edges"]):
        return None
    gender = RelationshipAnalyzer._extract_node_gender
    parent_gender, target_gender = gender(nodes[1]), gender(nodes[2])
    if target_gender not in ("MALE", "FEMALE") or fact.get("target_gender") != target_gender:
        return None
    return {
        "source_fact_id": source_id, "path_id": path_id, "ego_id": nodes[0]["id"],
        "parent_id": nodes[1]["id"], "target_id": nodes[2]["id"],
        "parent_gender": parent_gender, "target_gender": target_gender,
        "lineage": {"MALE": "PATERNAL", "FEMALE": "MATERNAL"}.get(parent_gender),
        "edges": [{k: e[k] for k in ("type", "start_id", "end_id", "direction")} for e in edges],
    }


def grandparent_codes(proof):
    codes = ["GRANDFATHER" if proof["target_gender"] == "MALE" else "GRANDMOTHER"]
    if proof["lineage"]:
        codes.append(proof["lineage"] + "_GRANDPARENT")
    return codes

