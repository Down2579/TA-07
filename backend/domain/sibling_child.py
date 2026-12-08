"""Evidence for a child of ego's biological sibling."""
from analyzer.relationship_analyzer import RelationshipAnalyzer
from config import GRAPH_CONFIG
from domain.ito import _verified_path


RULE_IDS = {"PT022-R02", "PT023-R01", "PT030-R01", "PT038-R02", "PT039-R01", "PT040-R01"}


def missing_witness_reason(fact):
    verified = _verified_path(fact)
    if verified:
        nodes, _, directions = verified
        if RelationshipAnalyzer._different_parents_on_path(nodes, directions):
            return "DIFFERENT_PARENTS_ON_THIS_PATH"
    return "MISSING_OR_INCONSISTENT_WITNESS"


def sibling_child_evidence(fact, rule):
    verified = _verified_path(fact)
    if not verified:
        return None
    nodes, edges, steps = verified
    analyzer = RelationshipAnalyzer()
    if not analyzer._classify_sibling_child(nodes, edges) or not analyzer._sibling_child_binding(fact, nodes):
        return None
    ego, parent, sibling, target = nodes
    ego_gender, sibling_gender, target_gender = map(analyzer._extract_node_gender, (ego, sibling, target))
    expected_sibling = "MALE" if rule["relationship_type"].startswith("BROTHER_") else "FEMALE"
    if ((ego_gender, sibling_gender, target_gender) != (rule["ego_gender"], expected_sibling, rule["target_gender"])
            or fact.get("ego_gender") != ego_gender or fact.get("target_gender") != target_gender
            or fact.get("sibling_gender", sibling_gender) != sibling_gender):
        return None
    source_types = [edge.get("source_type", edge["type"]) for edge in edges]
    if any(t not in ("PARENT_OF", GRAPH_CONFIG.parent_relationship) for t in source_types):
        return None
    return {
        "ego_id": ego["id"], "target_id": target["id"], "sibling_id": sibling["id"],
        "shared_parent_id": parent["id"], "source_fact_id": fact.get("source_fact_id", fact["fact_id"]),
        "path_id": fact["path_id"], "node_ids": [n["id"] for n in nodes], "directions": list(steps),
        "edge_types": [e["type"] for e in edges], "source_types": source_types,
    }
