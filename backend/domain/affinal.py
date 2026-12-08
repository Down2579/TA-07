"""Verified evidence for lineal and extended-family relationships."""
from collections import defaultdict
from graph.family_retriever import FamilyRetriever
from config import GRAPH_CONFIG
from analyzer.relationship_analyzer import RelationshipAnalyzer
from domain.family_path import DESCENDANT_CODES, EXTENDED_FAMILY_CODES, PARENT_FAMILY_CODES, bound_family_path, grandchild_code
from domain.ito import _verified_path, ito_path_evidence


AFFINAL_CODES = {"WIFE_BROTHER", "WIFE_SISTER", "HUSBAND_SISTER_SPOUSE", "SON_WIFE"}


def _bound_witness(fact):
    verified = _verified_path(fact)
    if not verified or not bound_family_path(fact):
        return None
    source = fact.get("source_fact_id", fact["fact_id"])
    path_id = fact["path_id"]
    path = fact["path"]
    if (FamilyRetriever.path_identity(path["node_ids"], path["edges"]) != path_id or
            FamilyRetriever.fact_identity(fact["ego_id"], fact["target_id"], path_id) != source):
        return None
    provenance = fact.get("source_provenance", {})
    code = fact.get("relationship_type")
    if any(provenance.get(k, code) != code for k in ("rule_relationship_type", "candidate_relationship_code")):
        return None
    for edge in verified[1]:
        configured = GRAPH_CONFIG.parent_relationship if edge["type"] == "PARENT_OF" else GRAPH_CONFIG.spouse_relationship
        if edge.get("source_type", edge["type"]) not in (edge["type"], configured):
            return None
    return verified


def parent_order_indexes(facts):
    # Reuse the analyzer's existing birth-order policy and same-pair witnesses.
    groups = defaultdict(list)
    for f in facts:
        code = f.get("relationship_type")
        if code in PARENT_FAMILY_CODES and code.startswith(("OLDER_", "YOUNGER_")) and _bound_witness(f):
            groups[(f["ego_id"], f["target_id"])].append({"source_fact": f, "path": f["path"]})
    return {pair: RelationshipAnalyzer()._build_evidence_index(items) for pair, items in groups.items()}


def _parent_code(fact, nodes, edges, analyzer, order_index):
    # The mapper loads the master registry; import after master initialization.
    from engine.relationship_code_mapper import RelationshipCodeMapper

    classification = (analyzer._classify_parent(nodes, edges, {}) or
                      analyzer._classify_parent_sibling(nodes, edges, {}))
    if not classification:
        return None
    sibling = classification["parent_sibling"]
    attrs = {
        "ego_id": fact["ego_id"], "target_id": fact["target_id"],
        "relationship_type_code": classification["relationship_type_code"],
        "lineage": classification["family_side"], "marital_relation": classification["marital_relation"],
        "target_gender": analyzer._extract_node_gender(nodes[-1]),
        "parent_sibling_gender": analyzer._extract_node_gender(sibling),
    }
    if fact.get("parent_sibling_id", sibling and sibling["id"]) != (sibling and sibling["id"]):
        return None
    if sibling and fact["relationship_type"].startswith(("OLDER_", "YOUNGER_")):
        if order_index is None:
            order_index = analyzer._build_evidence_index([{"source_fact": fact, "path": fact["path"]}])
        attrs["relative_age_to_parent"] = analyzer._analyze_parent_sibling_age(
            classification["parent"], sibling, order_index)["relative_age_to_parent"]
    return RelationshipCodeMapper().map_fact(attrs).get("mapped_relationship_code")


def family_path_evidence(fact, code, order_index=None):
    verified = _bound_witness(fact) if code in PARENT_FAMILY_CODES else _verified_path(fact)
    if not verified:
        return None
    nodes, edges, steps = verified
    analyzer = RelationshipAnalyzer()
    if code in DESCENDANT_CODES or code in EXTENDED_FAMILY_CODES:
        if not bound_family_path(fact):
            return None
    if code in PARENT_FAMILY_CODES and fact.get("relationship_type") != code:
        return None
    if code in PARENT_FAMILY_CODES and code != "WIFE_BROTHER_SPOUSE":
        if _parent_code(fact, nodes, edges, analyzer, order_index) != code:
            return None
    elif code in DESCENDANT_CODES:
        gender = analyzer._extract_node_gender(nodes[-1])
        if steps == ("DOWN",):
            expected = {"MALE": "SON", "FEMALE": "DAUGHTER"}.get(gender)
        elif steps == ("DOWN", "DOWN"):
            expected = grandchild_code(gender)
        else:
            return None
        if expected != code:
            return None
    else:
        classification = analyzer._classify_existing_affinal_rules(nodes, edges, steps)
        if not classification or classification["relationship_type_code"] != code:
            return None
    target_gender = fact.get("target_gender")
    if code == "GRANDCHILD" and target_gender == "UNKNOWN":
        target_gender = None
    ego_gender = fact.get("ego_gender")
    if code in PARENT_FAMILY_CODES and ego_gender is None:
        ego_gender = analyzer._extract_node_gender(nodes[0])
    if (ego_gender, target_gender) != (
        analyzer._extract_node_gender(nodes[0]), analyzer._extract_node_gender(nodes[-1])
    ):
        return None

    fact_id = fact.get("fact_id")
    source = fact.get("source_fact_id", fact_id)
    if not all(isinstance(v, str) and v.strip() for v in (fact_id, source)):
        return None
    if "::CANDIDATE::" in fact_id and fact_id.split("::CANDIDATE::", 1)[0] != source:
        return None
    path = fact["path"]
    if path.get("source_fact_id", source) != source:
        return None
    provenance = fact.get("source_provenance", {})
    if not isinstance(provenance, dict) or any(
        key in provenance and provenance[key] != value
        for key, value in (("fact_id", fact_id), ("source_fact_id", source),
                           ("path_id", fact["path_id"]), ("path", path))
    ):
        return None
    ids = [n["id"] for n in nodes]
    proof = {
        "relationship_code": code, "source_fact_id": source, "path_id": fact["path_id"],
        "node_ids": ids, "ego_id": ids[0], "target_id": ids[-1], "directions": list(steps),
        "edge_types": [e["type"] for e in edges],
        "source_types": [e.get("source_type", e["type"]) for e in edges],
    }
    if code == "WIFE_SISTER":
        if analyzer._extract_node_gender(nodes[2]) != "MALE":
            return None
        wife, sister = [analyzer._normalize_birth_order(edge["properties"].get("birthOrder"))
                        for edge in edges[1:]]
        if wife is None or sister is None or wife == sister:
            return None
        age = "OLDER" if sister < wife else "YOUNGER"
        if fact.get("relative_age") not in (None, "UNKNOWN", age):
            return None
        proof.update(wife_id=ids[1], common_father_id=ids[2], sister_id=ids[3],
                     wife_birth_order=wife, sister_birth_order=sister, relative_age=age)
    return proof


def ito_husband_witness(fact):
    verified = _bound_witness(fact)
    if not verified:
        return None
    nodes, edges, steps = verified
    gender = RelationshipAnalyzer._extract_node_gender
    if (len(edges) < 3 or steps[-1] != "SPOUSE"
            or (gender(nodes[0]), gender(nodes[-2]), gender(nodes[-1])) != ("MALE", "FEMALE", "MALE")):
        return None

    # The prefix and marriage come from one verified path; the prefix is a
    # projection, not a second retrieved fact.
    ids = [node["id"] for node in nodes[:-1]]
    prefix_edges = edges[:-1]
    path_id = FamilyRetriever.path_identity(ids, prefix_edges)
    prefix = {
        "ego_id": ids[0], "target_id": ids[-1], "ego_gender": "MALE", "target_gender": "FEMALE",
        "generation_distance": 0, "path_id": path_id,
        "fact_id": FamilyRetriever.fact_identity(ids[0], ids[-1], path_id),
        "path": {"path_id": path_id, "nodes": nodes[:-1], "node_ids": ids,
                 "edges": prefix_edges, "relationship_sequence": list(steps[:-1])},
    }
    ito = ito_path_evidence(prefix)
    if not ito:
        return None
    prefix["relationship_type"] = ito["relationship_code"]
    prefix["lineage"] = {"MALE": "PATERNAL", "FEMALE": "MATERNAL"}.get(gender(nodes[1]))
    marriage = edges[-1]
    proof = {
        "relationship_code": "ITO_HUSBAND", "ego_id": ids[0], "ito_person_id": ids[-1],
        "target_id": nodes[-1]["id"], "node_ids": fact["path"]["node_ids"],
        "path_id": fact["path_id"], "source_fact_id": fact.get("source_fact_id", fact["fact_id"]),
        "directions": list(steps), "edge_types": [e["type"] for e in edges],
        "source_types": [e.get("source_type", e["type"]) for e in edges],
        "marriage": {k: marriage[k] for k in ("type", "start_id", "end_id", "direction")},
    }
    return prefix, proof


def affinal_evidence(fact, code):
    return family_path_evidence(fact, code)


def conflicting_sister_facts(facts):
    """A wife and her sister must have one consistent paternal order witness."""
    witnesses = {}
    for index, fact in enumerate(facts):
        if fact.get("relationship_type") != "WIFE_SISTER" and "WIFE_SISTER" not in (
                fact.get("path_relationship_types") or []):
            continue
        proof = affinal_evidence(fact, "WIFE_SISTER")
        if proof:
            pair = (proof["wife_id"], proof["sister_id"])
            order = (proof["common_father_id"], proof["wife_birth_order"], proof["sister_birth_order"])
            witnesses.setdefault(pair, {}).setdefault(order, []).append(index)
    return {i for orders in witnesses.values() if len(orders) > 1
            for indices in orders.values() for i in indices}
