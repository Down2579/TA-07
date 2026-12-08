
import unittest
from copy import deepcopy

from engine.relationship_code_mapper import (
    RelationshipCodeMapper,
    RelationshipCodeMappingError,
)


class TestRelationshipCodeMapper(unittest.TestCase):

    def setUp(self):
        self.mapper = RelationshipCodeMapper()

    # =========================================================
    # HELPER
    # =========================================================

    @staticmethod
    def create_fact(
        relationship="SIBLING",
        ego_id="P001",
        target_id="P002",
        ego_gender="Laki-laki",
        target_gender="Laki-laki",
        relative_age="OLDER",
        same_clan=True,
        family_side="PATERNAL",
    ):
        return {
            "fact_id": "FACT-001",
            "ego_id": ego_id,
            "target_id": target_id,
            "relationship_type_code": relationship,
            "ego_gender": ego_gender,
            "target_gender": target_gender,
            "relative_age": relative_age,
            "same_clan": same_clan,
            "family_side": family_side,
            "path_id": "PATH-001",
            "path": {
                "nodes": [
                    {"id": ego_id},
                    {"id": target_id},
                ],
                "edges": [],
            },
            "source_provenance": {
                "source": "NEO4J",
                "path_id": "PATH-001",
            },
        }

    @staticmethod
    def create_analysis(facts):
        return {
            "success": True,
            "status": "ANALYZED",
            "facts": facts,
            "unresolved_facts": [],
            "metadata": {
                "source": "TEST",
            },
        }

    # =========================================================
    # 1. INPUT VALIDATION
    # =========================================================

    def test_mapper_can_be_initialized(self):
        self.assertIsNotNone(self.mapper)

    def test_invalid_fact_type(self):
        with self.assertRaises(RelationshipCodeMappingError):
            self.mapper.map_fact([])

    def test_missing_ego_id(self):
        fact = self.create_fact()
        fact["ego_id"] = None

        with self.assertRaises(RelationshipCodeMappingError):
            self.mapper.map_fact(fact)

    def test_missing_target_id(self):
        fact = self.create_fact()
        fact["target_id"] = None

        with self.assertRaises(RelationshipCodeMappingError):
            self.mapper.map_fact(fact)

    def test_same_ego_and_target(self):
        fact = self.create_fact(
            ego_id="P001",
            target_id="P001",
        )

        with self.assertRaises(RelationshipCodeMappingError):
            self.mapper.map_fact(fact)

    # =========================================================
    # 2. SIBLING MAPPING
    # =========================================================

    def test_older_brother_mapping(self):
        fact = self.create_fact(
            ego_gender="Laki-laki",
            target_gender="Laki-laki",
            relative_age="YOUNGER",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            "OLDER_BROTHER",
        )

    def test_younger_brother_mapping(self):
        fact = self.create_fact(
            ego_gender="Laki-laki",
            target_gender="Laki-laki",
            relative_age="OLDER",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            "YOUNGER_BROTHER",
        )

    def test_older_sister_mapping(self):
        fact = self.create_fact(
            ego_gender="Perempuan",
            target_gender="Perempuan",
            relative_age="YOUNGER",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            "OLDER_SISTER",
        )

    def test_younger_sister_mapping(self):
        fact = self.create_fact(
            ego_gender="Perempuan",
            target_gender="Perempuan",
            relative_age="OLDER",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            "YOUNGER_SISTER",
        )

    def test_opposite_gender_sibling_mapping(self):
        fact = self.create_fact(
            ego_gender="Laki-laki",
            target_gender="Perempuan",
            relative_age="OLDER",
            same_clan=True,
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            "OPPOSITE_GENDER_SIBLING",
        )

    def test_opposite_gender_sibling_requires_same_clan(self):
        fact = self.create_fact(
            ego_gender="Laki-laki",
            target_gender="Perempuan",
            relative_age="OLDER",
            same_clan=False,
        )

        result = self.mapper.map_fact(fact)

        self.assertNotEqual(
            result.get("mapped_relationship_code"),
            "OPPOSITE_GENDER_SIBLING",
        )

    def test_unknown_relative_age(self):
        fact = self.create_fact(
            relative_age="UNKNOWN",
        )

        result = self.mapper.map_fact(fact)

        self.assertNotEqual(
            result.get("mapping_status"),
            "MAPPED",
        )

    # =========================================================
    # 3. UNSUPPORTED RELATIONSHIPS
    # =========================================================

    def test_parent_sibling_is_unsupported(self):
        fact = self.create_fact(
            relationship="PARENT_SIBLING",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_parent_sibling_child_is_unsupported(self):
        fact = self.create_fact(
            relationship="PARENT_SIBLING_CHILD",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_paternal_aunt_spouse_son_is_unsupported(self):
        fact = self.create_fact(
            relationship="PATERNAL_AUNT_SPOUSE_SON",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_maternal_uncle_son_is_unsupported(self):
        fact = self.create_fact(
            relationship="MATERNAL_UNCLE_SON",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_unknown_relationship_is_unsupported(self):
        fact = self.create_fact(
            relationship="UNKNOWN_RELATIONSHIP",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNSUPPORTED_RELATIONSHIP",
        )

    # =========================================================
    # 4. REGISTERED CODE VALIDATION
    # =========================================================

    def test_registered_sibling_codes(self):
        expected_codes = {
            "OPPOSITE_GENDER_SIBLING",
            "OLDER_SIBLING",
            "YOUNGER_SIBLING",
            "OLDER_SISTER",
            "YOUNGER_SISTER",
            "OLDER_BROTHER",
            "YOUNGER_BROTHER",
        }

        self.assertEqual(
            self.mapper.registered_codes,
            expected_codes,
        )

    # =========================================================
    # 5. ANALYSIS MAPPING
    # =========================================================

    def test_map_analysis_with_supported_fact(self):
        fact = self.create_fact(
            ego_gender="Laki-laki",
            target_gender="Laki-laki",
            relative_age="YOUNGER",
        )

        result = self.mapper.map_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            len(result["facts"]),
            1,
        )

        self.assertEqual(
            result["facts"][0]["mapping_status"],
            "MAPPED",
        )

        self.assertEqual(
            result["facts"][0]["mapped_relationship_code"],
            "OLDER_BROTHER",
        )

    def test_map_analysis_with_unsupported_fact(self):
        fact = self.create_fact(
            relationship="PARENT_SIBLING",
        )

        result = self.mapper.map_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["mapping_status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_map_analysis_does_not_modify_original(self):
        fact = self.create_fact()
        analysis = self.create_analysis([fact])

        original = deepcopy(analysis)

        self.mapper.map_analysis(analysis)

        self.assertEqual(
            analysis,
            original,
        )

    def test_map_analysis_preserves_path_provenance(self):
        fact = self.create_fact()

        result = self.mapper.map_analysis(
            self.create_analysis([fact])
        )

        mapped_fact = result["facts"][0]

        self.assertEqual(
            mapped_fact["path_id"],
            "PATH-001",
        )

        self.assertEqual(
            mapped_fact["source_provenance"]["source"],
            "NEO4J",
        )

    def test_map_analysis_preserves_metadata(self):
        analysis = self.create_analysis([
            self.create_fact()
        ])

        result = self.mapper.map_analysis(analysis)

        self.assertEqual(
            result["metadata"]["source"],
            "TEST",
        )

    # =========================================================
    # 6. FACT IMMUTABILITY
    # =========================================================

    def test_map_fact_does_not_modify_original(self):
        fact = self.create_fact()
        original = deepcopy(fact)

        self.mapper.map_fact(fact)

        self.assertEqual(fact, original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
