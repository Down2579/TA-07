
import unittest
from copy import deepcopy

from engine.relationship_code_mapper import (
    RelationshipCodeMapper,
    RelationshipCodeMappingError,
)


class TestRelationshipCodeMapperV2(unittest.TestCase):

    def setUp(self):
        self.mapper = RelationshipCodeMapper()

    def create_fact(
        self,
        relationship,
        family_side="PATERNAL",
        parent_sibling_gender="Perempuan",
        target_gender="Laki-laki",
    ):
        return {
            "fact_id": "FACT-001",
            "ego_id": "P001",
            "target_id": "P002",
            "relationship_type_code": relationship,
            "ego_gender": "Laki-laki",
            "target_gender": target_gender,
            "family_side": family_side,
            "parent_sibling": {
                "id": "P003",
                "gender": parent_sibling_gender,
            },
            "path_id": "PATH-001",
            "path": {
                "nodes": [
                    {"id": "P001"},
                    {"id": "P003"},
                    {"id": "P002"},
                ],
                "edges": [],
            },
            "source_provenance": {
                "source": "NEO4J",
                "path_id": "PATH-001",
            },
        }

    # =====================================================
    # PARENT SIBLING
    # =====================================================

    def test_paternal_uncle(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            "PATERNAL",
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "PATERNAL_UNCLE",
        )

    def test_paternal_aunt(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            "PATERNAL",
            "Perempuan",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "PATERNAL_AUNT",
        )

    def test_maternal_uncle(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            "MATERNAL",
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "MATERNAL_UNCLE",
        )

    def test_maternal_aunt(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            "MATERNAL",
            "Perempuan",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "MATERNAL_AUNT",
        )

    def test_parent_sibling_missing_family_side(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            None,
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "INCOMPLETE",
        )

    def test_parent_sibling_missing_gender(self):
        fact = self.create_fact(
            "PARENT_SIBLING",
            "PATERNAL",
            None,
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "INCOMPLETE",
        )

    # =====================================================
    # PARENT SIBLING CHILD
    # =====================================================

    def test_maternal_uncle_son(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "MATERNAL",
            "Laki-laki",
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "MATERNAL_UNCLE_SON",
        )

    def test_maternal_uncle_daughter(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "MATERNAL",
            "Laki-laki",
            "Perempuan",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "MATERNAL_UNCLE_DAUGHTER",
        )

    def test_paternal_aunt_spouse_son(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "PATERNAL",
            "Perempuan",
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(result["mapping_status"], "MAPPED")
        self.assertEqual(
            result["mapped_relationship_code"],
            "PATERNAL_AUNT_SPOUSE_SON",
        )

    def test_paternal_aunt_daughter_not_registered(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "PATERNAL",
            "Perempuan",
            "Perempuan",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_parent_sibling_child_unknown_gender(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "MATERNAL",
            None,
            "Laki-laki",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "INCOMPLETE",
        )

    # =====================================================
    # PROVENANCE AND IMMUTABILITY
    # =====================================================

    def test_mapper_preserves_original_fact(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "PATERNAL",
            "Perempuan",
            "Laki-laki",
        )

        original = deepcopy(fact)

        self.mapper.map_fact(fact)

        self.assertEqual(fact, original)

    def test_map_analysis_preserves_original(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "MATERNAL",
            "Laki-laki",
            "Laki-laki",
        )

        analysis = {
            "success": True,
            "facts": [fact],
            "metadata": {"source": "TEST"},
        }

        original = deepcopy(analysis)

        self.mapper.map_analysis(analysis)

        self.assertEqual(analysis, original)

    def test_path_provenance_is_preserved(self):
        fact = self.create_fact(
            "PARENT_SIBLING_CHILD",
            "PATERNAL",
            "Perempuan",
            "Laki-laki",
        )

        result = self.mapper.map_analysis({
            "success": True,
            "facts": [fact],
        })

        mapped_fact = result["facts"][0]

        self.assertEqual(
            mapped_fact["path_id"],
            "PATH-001",
        )

        self.assertEqual(
            mapped_fact["source_provenance"]["source"],
            "NEO4J",
        )

    def test_unknown_relationship_remains_unsupported(self):
        fact = self.create_fact(
            "UNKNOWN_RELATIONSHIP",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_invalid_fact_raises_exception(self):
        with self.assertRaises(RelationshipCodeMappingError):
            self.mapper.map_fact([])


if __name__ == "__main__":
    unittest.main(verbosity=2)
