"""Bind an adult cousin decision and a direct parent edge to one graph fact."""
from analyzer.relationship_analyzer import RelationshipAnalyzer
from domain.affinal import _bound_witness
from domain.seniority import seniority_evidence
from graph.family_retriever import FamilyRetriever


def _adult_prefix(nodes, edges, steps):
    ids = [node["id"] for node in nodes[:-1]]
    path_id = FamilyRetriever.path_identity(ids, edges[:-1])
    gender = RelationshipAnalyzer._extract_node_gender
    return {
        "ego_id": ids[0], "target_id": ids[-1], "path_id": path_id,
        "fact_id": FamilyRetriever.fact_identity(ids[0], ids[-1], path_id),
        "ego_gender": gender(nodes[0]), "target_gender": gender(nodes[-2]),
        "generation_distance": 0,
        "lineage": {"MALE": "PATERNAL", "FEMALE": "MATERNAL"}.get(gender(nodes[1])),
        "path": {"nodes": nodes[:-1], "node_ids": ids, "edges": edges[:-1],
                 "relationship_sequence": list(steps[:-1]), "path_id": path_id},
    }


def _edge_record(edge, fact):
    return {"start_id": edge["start_id"], "end_id": edge["end_id"], "type": edge["type"],
            "from_id": edge["from_id"], "to_id": edge["to_id"], "direction": edge["direction"],
            "source_type": edge.get("source_type", edge["type"]), "path_id": fact["path_id"],
            "source_fact_id": fact.get("source_fact_id", fact["fact_id"])}


def cousin_child_witness(fact):
    verified = _bound_witness(fact)
    if not verified or fact.get("relationship_type") != "COUSIN_CHILD":
        return None
    nodes, edges, steps = verified
    if steps != ("UP", "UP", "DOWN", "DOWN", "DOWN"):
        return None
    gender = RelationshipAnalyzer._extract_node_gender
    ego, cousin, child = [gender(nodes[i]) for i in (0, -2, -1)]
    if (any(g not in ("MALE", "FEMALE") for g in (ego, cousin, child))
            or (ego, child) != (fact.get("ego_gender"), fact.get("target_gender"))):
        return None
    adult = _adult_prefix(nodes, edges, steps)
    age = seniority_evidence(adult)
    if age:
        adult["relative_age"] = age["relative_age"]

    ids = fact["path"]["node_ids"]
    marriages = []
    witnesses = fact.get("cousin_marriages", [])
    if not isinstance(witnesses, list):
        return None
    for source in witnesses:
        route = _bound_witness(source) if isinstance(source, dict) else None
        if not route:
            return None
        actors, links, moves = route
        if (moves != ("SPOUSE",) or actors[0]["id"] != ids[-2] or actors[1]["id"] in ids
                or gender(actors[0]) != cousin or {gender(actors[1]), cousin} != {"MALE", "FEMALE"}):
            return None
        marriages.append(dict(_edge_record(links[0], source), spouse_id=actors[1]["id"]))

    if len({m["spouse_id"] for m in marriages}) != 1:
        return None

    # Reuse the adult Amangboru contract, including the marriage and both
    # parent edges. A second full path must refer to this cousin and child.
    support = fact.get("cousin_parent_paths", [])
    if not isinstance(support, list):
        return None
    parent_witnesses = []
    for source in support:
        route = _bound_witness(source) if isinstance(source, dict) else None
        if not route:
            return None
        actors, links, moves = route
        if (moves != ("UP", "UP", "DOWN", "SPOUSE", "DOWN", "DOWN")
                or [n["id"] for n in actors[:4] + actors[-2:]] != ids
                or [gender(n) for n in actors[:4] + actors[-2:]] != [gender(n) for n in nodes]):
            return None
        husband = actors[4]["id"]
        if adult.get("parent_sibling_spouse_id", husband) != husband:
            return None
        adult["parent_sibling_spouse_id"] = husband
        prefix = _adult_prefix(actors, links, moves)
        adult.setdefault("supporting_family_paths", []).append(prefix)
        parent_witnesses.append({"source_fact_id": source.get("source_fact_id", source["fact_id"]),
                                 "path_id": source["path_id"], "prefix_path_id": prefix["path_id"],
                                 "node_ids": source["path"]["node_ids"],
                                 "edges": [_edge_record(link, source) for link in links]})

    proof = {"ego_id": ids[0], "cousin_id": ids[-2], "target_id": ids[-1],
             "ego_gender": ego, "cousin_gender": cousin, "target_gender": child,
             "source_fact_id": fact.get("source_fact_id", fact["fact_id"]), "path_id": fact["path_id"],
             "node_ids": ids, "directions": list(steps), "marriages": marriages,
             "edges": [_edge_record(e, fact) for e in edges],
             "parent_edge": _edge_record(edges[-1], fact),
             "adult_support_paths": parent_witnesses}
    return adult, proof
