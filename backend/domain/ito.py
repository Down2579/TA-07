"""Structural evidence for the Ito, Lae, Pariban and Eda rule families."""
from analyzer.relationship_analyzer import RelationshipAnalyzer, RelationshipAnalysisError


def _verified_path(fact):
    path = fact.get("path")
    path_id = fact.get("path_id")
    if not isinstance(path_id, str) or not path_id.strip() or not isinstance(path, dict):
        return None
    if path.get("path_id") != path_id:
        return None
    try:
        _, nodes, edges, directions = RelationshipAnalyzer()._validate_path(fact)
    except RelationshipAnalysisError:
        return None
    if path.get("node_ids") != [n["id"] for n in nodes]:
        return None
    if any(raw.get("direction") != direction for raw, direction in zip(path["edges"], directions)):
        return None
    return nodes, edges, directions


def _marriage_evidence(fact, nodes, husband):
    aunt, target = nodes[3]["id"], nodes[-1]["id"]
    if not isinstance(husband, str) or husband in {n["id"] for n in nodes[:4] + nodes[-1:]}:
        return None
    if len(nodes) == 6 and nodes[4]["id"] != husband:
        return None
    support = fact.get("supporting_family_paths", [])
    if not isinstance(support, list):
        return None
    witnesses = {}
    fact_ids = set()
    path_ids = set()
    known_genders = {}
    for source in [fact, *support]:
        if not isinstance(source, dict) or not isinstance(source.get("fact_id"), str) or not source["fact_id"].strip():
            return None
        if (source.get("ego_id"), source.get("target_id")) != (fact["ego_id"], target):
            return None
        if source["fact_id"] in fact_ids or not isinstance(source.get("path_id"), str) or source["path_id"] in path_ids:
            return None
        verified = _verified_path(source)
        if not verified:
            return None
        actors, edges, _ = verified
        genders = {n["id"]: RelationshipAnalyzer._extract_node_gender(n) for n in actors}
        fact_ids.add(source["fact_id"])
        path_ids.add(source["path_id"])
        for actor, value in genders.items():
            if value is not None and known_genders.setdefault(actor, value) != value:
                return None
        if husband in genders and genders[husband] != "MALE":
            return None
        for edge in edges:
            a, b = edge["start_id"], edge["end_id"]
            if edge["type"] == "MARRIED_TO" and {a, b} == {aunt, husband}:
                role = "marriage"
            elif edge["type"] == "PARENT_OF" and b == target and a in (aunt, husband):
                role = "aunt_parent" if a == aunt else "husband_parent"
            else:
                continue
            witnesses.setdefault(role, {"fact_id": source["fact_id"], "path_id": source["path_id"],
                                        "type": edge["type"], "start_id": a, "end_id": b,
                                        "source_type": edge.get("source_type", edge["type"])})
    return witnesses if len(witnesses) == 3 else None


def kinship_path_evidence(fact: dict, code: str) -> dict | None:
    verified = _verified_path(fact)
    if not verified:
        return None
    nodes, _, directions = verified
    gender = RelationshipAnalyzer._extract_node_gender
    ego, target = gender(nodes[0]), gender(nodes[-1])
    if ego not in ("MALE", "FEMALE") or target not in ("MALE", "FEMALE"):
        return None
    if (ego, target) != (fact.get("ego_gender"), fact.get("target_gender")):
        return None
    proof = {"relationship_code": code, "ego_id": nodes[0]["id"], "target_id": nodes[-1]["id"],
             "ego_gender": ego, "target_gender": target, "path_id": fact["path_id"],
             "directions": list(directions), "node_ids": [n["id"] for n in nodes]}
    if code == "HUSBAND_SISTER":
        if directions == ("SPOUSE", "UP", "DOWN") and (ego, gender(nodes[1]), target) == ("FEMALE", "MALE", "FEMALE"):
            return proof
        return None
    proof["ego_parent_id"] = nodes[1]["id"]
    if directions == ("UP", "DOWN"):
        proof["common_ancestor_id"] = nodes[1]["id"]
        return proof if code == "ITO_KINSHIP" and ego != target else None
    blood = directions == ("UP", "UP", "DOWN", "DOWN")
    via_spouse = directions == ("UP", "UP", "DOWN", "SPOUSE", "DOWN")
    if not blood and not (via_spouse and code == "PATERNAL_AUNT_SPOUSE_SON"):
        return None
    parent, sibling = gender(nodes[1]), gender(nodes[3])
    maternal_uncle = (parent, sibling) == ("FEMALE", "MALE")
    paternal_aunt = (parent, sibling) == ("MALE", "FEMALE")
    proof.update(common_ancestor_id=nodes[2]["id"], parent_sibling_id=nodes[3]["id"],
                 parent_gender=parent, parent_sibling_gender=sibling)
    if code == "ITO_KINSHIP":
        parallel = parent in ("MALE", "FEMALE") and parent == sibling and ego != target
        if parallel or (maternal_uncle and (ego, target) == ("FEMALE", "MALE")):
            return dict(proof, branch="PARALLEL_COUSIN" if parallel else "MATERNAL_UNCLE_SON")
    elif code == "PATERNAL_AUNT_DAUGHTER":
        if paternal_aunt and (ego, target) == ("MALE", "FEMALE"):
            return proof
    elif code in ("MATERNAL_CLAN_MALE_SON", "MATERNAL_CLAN_MALE_DAUGHTER"):
        required = "MALE" if code == "MATERNAL_CLAN_MALE_SON" else "FEMALE"
        if maternal_uncle and target == required:
            return proof
    elif code == "PATERNAL_AUNT_SPOUSE_SON" and paternal_aunt and target == "MALE":
        husband = fact.get("parent_sibling_spouse_id")
        witnesses = _marriage_evidence(fact, nodes, husband)
        if witnesses:
            return dict(proof, husband_id=husband, witnesses=witnesses)
    return None


def ito_path_evidence(fact: dict) -> dict | None:
    proof = kinship_path_evidence(fact, "ITO_KINSHIP")
    if proof is None and fact.get("ego_gender") == "MALE" and fact.get("target_gender") == "FEMALE":
        return kinship_path_evidence(fact, "PATERNAL_AUNT_DAUGHTER")
    return proof

