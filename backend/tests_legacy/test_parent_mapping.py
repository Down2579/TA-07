from engine.relationship_code_mapper import RelationshipCodeMapper


def create_mapper():
    return RelationshipCodeMapper(
        registered_codes={
            "FATHER",
            "MOTHER",
        }
    )


def create_fact(
    gender,
    lineage,
    marital="NONE",
):
    return {
        "fact_id": "TEST-PARENT-001",
        "ego_id": "P001",
        "target_id": "P002",
        "relationship_type_code": "PARENT",
        "target_gender": gender,
        "family_side": lineage,
        "marital_relation": marital,
    }


def test_direct_father_mapping():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage="PATERNAL",
        )
    )

    assert result["mapping_status"] == "MAPPED"
    assert result["mapped_relationship_code"] == "FATHER"


def test_direct_mother_mapping():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="FEMALE",
            lineage="MATERNAL",
        )
    )

    assert result["mapping_status"] == "MAPPED"
    assert result["mapped_relationship_code"] == "MOTHER"


def test_parent_gender_lineage_mismatch():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage="MATERNAL",
        )
    )

    assert result["mapping_status"] == "UNSUPPORTED_RELATIONSHIP"
    assert result["mapped_relationship_code"] is None


def test_parent_missing_gender():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender=None,
            lineage="PATERNAL",
        )
    )

    assert result["mapping_status"] == "INCOMPLETE"


def test_parent_missing_lineage():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage=None,
        )
    )

    assert result["mapping_status"] == "INCOMPLETE"


def test_parent_missing_marital_relation():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage="PATERNAL",
            marital=None,
        )
    )

    assert result["mapping_status"] == "INCOMPLETE"


def test_parent_marital_relation_not_none():

    mapper = create_mapper()

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage="PATERNAL",
            marital="BY_MARRIAGE",
        )
    )

    assert result["mapping_status"] == "UNSUPPORTED_RELATIONSHIP"


def test_parent_unregistered_code():

    mapper = RelationshipCodeMapper(
        registered_codes={"MOTHER"}
    )

    result = mapper.map_fact(
        create_fact(
            gender="MALE",
            lineage="PATERNAL",
        )
    )

    assert result["mapping_status"] == "UNREGISTERED_CODE"