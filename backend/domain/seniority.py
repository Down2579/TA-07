"""Bukti senioritas saudara, sepupu paralel, dan pasangan sepupu."""
from analyzer.relationship_analyzer import RelationshipAnalyzer
from domain.ito import _verified_path


TERM_IDS = {"PT016", "PT017", "PT018", "PT019", "PT020", "PT021"}


def seniority_evidence(fact):
    fact_id = fact.get("fact_id")
    source_id = fact.get("source_fact_id", fact_id)
    if not all(isinstance(value, str) and value.strip() for value in (source_id, fact_id)):
        return None
    provenance = fact.get("source_provenance", {})
    if not isinstance(provenance, dict) or any(
        key in provenance and provenance[key] != expected
        for key, expected in (("fact_id", fact_id), ("source_fact_id", source_id),
                              ("path_id", fact.get("path_id")), ("path", fact.get("path")))
    ):
        return None
    verified = _verified_path(fact)
    if not verified:
        return None
    if fact["path"].get("source_fact_id", source_id) != source_id:
        return None
    nodes, edges, directions = verified
    gender = RelationshipAnalyzer._extract_node_gender
    ego, target = gender(nodes[0]), gender(nodes[-1])
    if ego not in ("MALE", "FEMALE") or target not in ("MALE", "FEMALE"):
        return None
    if (ego, target) != (fact.get("ego_gender"), fact.get("target_gender")):
        return None

    sibling = directions == ("UP", "DOWN")
    cousin = directions == ("UP", "UP", "DOWN", "DOWN")
    spouse = directions == ("UP", "UP", "DOWN", "DOWN", "SPOUSE")
    if not (sibling or cousin or spouse):
        return None
    index = 0 if sibling else 1
    father = nodes[index + 1]
    if gender(father) != "MALE":
        return None
    first, second = edges[index:index + 2]
    order = RelationshipAnalyzer._normalize_birth_order
    left, right = [order(e["properties"].get("birthOrder")) for e in (first, second)]
    if left is None or right is None or left == right:
        return None
    age = "OLDER" if right < left else "YOUNGER"
    if not spouse and ego != target:
        return None
    if sibling:
        role = "BROTHER" if target == "MALE" else "SISTER"
        codes = [f"{age}_SIBLING", f"{age}_{role}"]
    else:
        parent = gender(nodes[1])
        if parent not in ("MALE", "FEMALE") or parent != gender(nodes[3]) or ego != gender(nodes[4]):
            return None
        if spouse:
            if ego == target:
                return None
            codes = ["PARALLEL_COUSIN_WIFE" if target == "FEMALE" else "PARALLEL_COUSIN_HUSBAND"]
        else:
            branch = "PATERNAL_UNCLE" if parent == "MALE" else "MATERNAL_AUNT"
            role = "SON" if target == "MALE" else "DAUGHTER"
            codes = [f"{age}_{branch}_CHILD", f"{age}_{branch}_{role}"]
    return {
        "source_fact_id": source_id,
        "path_id": fact["path_id"], "node_ids": [n["id"] for n in nodes],
        "directions": list(directions), "relationship_codes": codes, "relative_age": age,
        "common_father_id": father["id"], "reference_id": first["end_id"],
        "relative_id": second["end_id"], "reference_order": left, "relative_order": right,
        "ego_gender": ego, "target_gender": target,
        "source_types": [e.get("source_type", e["type"]) for e in edges],
    }
