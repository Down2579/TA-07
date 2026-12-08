
from analyzer.relationship_analyzer import RelationshipAnalyzer


def make_fact(
    ego_id,
    target_id,
    target_name,
    target_gender,
    relationship_sequence,
    nodes,
    edges,
    fact_id="F001",
):
    return {
        "fact_id": fact_id,
        "ego_id": ego_id,
        "target_id": target_id,
        "relative_role": "GRAPH_PATH",
        "family_side": "NOT_APPLICABLE",
        "retrieval_source": "NEO4J",
        "path": {
            "path_id": f"PATH-{fact_id}",
            "node_ids": [node["id"] for node in nodes],
            "nodes": nodes,
            "edges": edges,
            "relationship_sequence": relationship_sequence,
            "path_length": len(edges),
        },
    }


def person(person_id, name, gender, marga="Manurung"):
    return {
        "id": person_id,
        "name": name,
        "gender": gender,
        "normalized_gender": gender,
        "marga": marga,
    }


def parent_edge(parent_id, child_id):
    return {
        "type": "PARENT_OF",
        "direction": "UP",
        "from_id": child_id,
        "to_id": parent_id,
        "start_id": parent_id,
        "end_id": child_id,
        "properties": {},
    }


def spouse_edge(person_a, person_b):
    return {
        "type": "MARRIED_TO",
        "direction": "SPOUSE",
        "from_id": person_a,
        "to_id": person_b,
        "start_id": person_a,
        "end_id": person_b,
        "properties": {},
    }


def retrieval(*facts):
    return {
        "success": True,
        "facts": list(facts),
        "ego": {
            "id": facts[0]["ego_id"],
        },
        "provenance": {},
    }


def test_direct_father():
    analyzer = RelationshipAnalyzer()

    fact = make_fact(
        "P155",
        "P151",
        "Ama Very",
        "MALE",
        ["UP"],
        [
            person("P155", "Frans Adriano", "MALE"),
            person("P151", "Ama Very", "MALE"),
        ],
        [
            parent_edge("P151", "P155"),
        ],
    )

    result = analyzer.analyze(retrieval(fact))

    assert result["success"] is True
    assert result["status"] == "ANALYSIS_COMPLETED"

    analyzed = result["facts"][0]

    assert analyzed["relationship_type_code"] == "PARENT"
    assert analyzed["target_gender"] == "MALE"
    assert analyzed["family_side"] == "PATERNAL"
    assert analyzed["lineage"] == "PATERNAL"
    assert analyzed["generation_distance"] == 1
    assert analyzed["marital_relation"] == "NONE"

    assert analyzed["mapper_evidence_status"] == "NOT_APPLICABLE"


def test_direct_mother():
    analyzer = RelationshipAnalyzer()

    fact = make_fact(
        "P155",
        "P205",
        "Nai Very",
        "FEMALE",
        ["UP"],
        [
            person("P155", "Frans Adriano", "MALE"),
            person("P205", "Nai Very", "FEMALE"),
        ],
        [
            parent_edge("P205", "P155"),
        ],
    )

    result = analyzer.analyze(retrieval(fact))

    analyzed = result["facts"][0]

    assert analyzed["relationship_type_code"] == "PARENT"
    assert analyzed["target_gender"] == "FEMALE"
    assert analyzed["family_side"] == "MATERNAL"
    assert analyzed["lineage"] == "MATERNAL"
    assert analyzed["generation_distance"] == 1


def test_up_spouse_is_not_direct_parent():
    analyzer = RelationshipAnalyzer()

    fact = make_fact(
        "P155",
        "P205",
        "Nai Very",
        "FEMALE",
        ["UP", "SPOUSE"],
        [
            person("P155", "Frans Adriano", "MALE"),
            person("P151", "Ama Very", "MALE"),
            person("P205", "Nai Very", "FEMALE"),
        ],
        [
            parent_edge("P151", "P155"),
            spouse_edge("P151", "P205"),
        ],
    )

    result = analyzer.analyze(retrieval(fact))

    assert result["success"] is True
    assert result["facts"] == []
    assert len(result["unresolved_facts"]) == 1


def test_up_down_up_is_not_direct_parent():
    analyzer = RelationshipAnalyzer()

    fact = make_fact(
        "P155",
        "P205",
        "Nai Very",
        "FEMALE",
        ["UP", "DOWN", "UP"],
        [
            person("P155", "Frans Adriano", "MALE"),
            person("P151", "Ama Very", "MALE"),
            person("P154", "Very Alex", "MALE"),
            person("P205", "Nai Very", "FEMALE"),
        ],
        [
            parent_edge("P151", "P155"),
            {
                "type": "PARENT_OF",
                "direction": "DOWN",
                "from_id": "P151",
                "to_id": "P154",
                "start_id": "P151",
                "end_id": "P154",
                "properties": {},
            },
            parent_edge("P205", "P154"),
        ],
    )

    result = analyzer.analyze(retrieval(fact))

    assert result["facts"] == []
    assert len(result["unresolved_facts"]) == 1


if __name__ == "__main__":
    tests = [
        test_direct_father,
        test_direct_mother,
        test_up_spouse_is_not_direct_parent,
        test_up_down_up_is_not_direct_parent,
    ]

    for test in tests:
        test()
        print(f"PASSED: {test.__name__}")

    print("\nAll parent analyzer tests passed.")
