"""Identity and provenance checks shared by retrieval and master evaluation."""


DESCENDANT_CODES = {"SON", "DAUGHTER", "GRANDSON", "GRANDDAUGHTER", "GRANDCHILD"}
EXTENDED_FAMILY_CODES = {
    "WIFE_BROTHER_SON", "WIFE_BROTHER_DAUGHTER", "SPOUSE_FATHER", "SPOUSE_MOTHER",
    "MATERNAL_GRANDMOTHER_BROTHER", "WIFE_MOTHER_BROTHER", "DAUGHTER_HUSBAND",
    "BROTHER_DAUGHTER_HUSBAND",
}


PARENT_FAMILY_CODES = {
    "FATHER", "MOTHER", "PATERNAL_AUNT", "PATERNAL_AUNT_SPOUSE",
    "MATERNAL_UNCLE", "MATERNAL_UNCLE_SPOUSE", "MATERNAL_CLAN_MALE", "WIFE_BROTHER_SPOUSE",
    "OLDER_PATERNAL_UNCLE", "YOUNGER_PATERNAL_UNCLE",
    "OLDER_PATERNAL_UNCLE_SPOUSE", "YOUNGER_PATERNAL_UNCLE_SPOUSE",
    "OLDER_MATERNAL_AUNT", "YOUNGER_MATERNAL_AUNT",
    "OLDER_MATERNAL_AUNT_SPOUSE", "YOUNGER_MATERNAL_AUNT_SPOUSE",
}


def grandchild_code(gender):
    return {"MALE": "GRANDSON", "FEMALE": "GRANDDAUGHTER"}.get(gender, "GRANDCHILD")


def bound_family_path(fact):
    path = fact.get("path")
    fact_id = fact.get("fact_id")
    source = fact.get("source_fact_id", fact_id)
    path_id = fact.get("path_id")
    if not isinstance(path, dict) or not all(isinstance(v, str) and v.strip() for v in (fact_id, source, path_id)):
        return False
    origin, separator, candidate = fact_id.partition("::CANDIDATE::")
    if origin != source or (separator and candidate != fact.get("relationship_type")):
        return False
    if path.get("path_id") != path_id or path.get("source_fact_id", source) != source:
        return False
    for key, expected in (("source_provenance", {"source_fact_id": source, "fact_id": fact_id,
                                                "path_id": path_id, "path": path}),
                          ("provenance", {"fact_id": source, "path_id": path_id})):
        if key in fact and (not isinstance(fact[key], dict)
                            or any(fact[key].get(k) != v for k, v in expected.items())):
            return False
    # Callers already validated adjacency and edge counts. Check raw metadata
    # before the analyzer normalizes the declared edge directions.
    if path.get("node_ids") != [n["id"] for n in path["nodes"]]:
        return False
    for edge, step in zip(path["edges"], path["relationship_sequence"]):
        kind = "MARRIED_TO" if step == "SPOUSE" else "PARENT_OF"
        source_type = edge.get("source_type", kind)
        if (edge.get("direction") != step or edge.get("type") != kind
                or not isinstance(source_type, str) or not source_type.strip()
                or (source_type in {"PARENT_OF", "MARRIED_TO"} and source_type != kind)):
            return False
    return True
