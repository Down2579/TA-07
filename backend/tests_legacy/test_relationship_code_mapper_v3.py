
"""
File: tests/test_relationship_code_mapper_v3.py

TuturIn Relationship Code Mapper v3.1.0
Comprehensive Unit Test Suite

Run:
    python -m unittest tests.test_relationship_code_mapper_v3 -v

Or:
    python tests/test_relationship_code_mapper_v3.py
"""

import copy
import sys
import unittest
from pathlib import Path


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# IMPORT
# ============================================================

try:
    from engine.relationship_code_mapper import (
        RelationshipCodeMapper,
        RelationshipCodeMappingError,
        MAPPER_VERSION,
    )
except ImportError as exc:
    raise ImportError(
        "Gagal mengimpor RelationshipCodeMapper. "
        "Periksa struktur project dan file engine/relationship_code_mapper.py."
    ) from exc


# ============================================================
# TEST CLASS
# ============================================================

class TestRelationshipCodeMapperV3(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.mapper = RelationshipCodeMapper()

    def setUp(self):
        self.mapper = RelationshipCodeMapper()

    # ========================================================
    # HELPER
    # ========================================================

    def make_fact(self, **overrides):
        fact = {
            "fact_id": "FACT-TEST-001",
            "ego_id": "P001",
            "target_id": "P002",
            "relationship_type_code": "SIBLING",
            "ego_gender": "MALE",
            "target_gender": "MALE",
            "relative_age": "OLDER",
            "same_clan": True,
            "lineage": None,
            "provenance": {
                "source": "TEST",
                "path_id": "PATH-TEST-001",
            },
        }

        fact.update(overrides)
        return fact

    def assert_mapping(self, fact, expected_code):
        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "MAPPED",
            msg=f"Fakta seharusnya berhasil dipetakan: {result}",
        )

        self.assertEqual(
            result.get("mapped_relationship_code"),
            expected_code,
            msg=f"Kode hasil pemetaan tidak sesuai: {result}",
        )

        return result

    def assert_not_mapped(self, fact):
        result = self.mapper.map_fact(fact)

        self.assertNotEqual(
            result.get("mapping_status"),
            "MAPPED",
            msg=f"Fakta tidak seharusnya dipetakan: {result}",
        )

        return result

    # ========================================================
    # 1. INITIALIZATION
    # ========================================================

    def test_01_mapper_initialization(self):
        mapper = RelationshipCodeMapper()

        self.assertIsNotNone(mapper)
        self.assertTrue(callable(mapper.map_fact))
        self.assertTrue(callable(mapper.map_analysis))
        self.assertTrue(callable(mapper.get_registered_codes))

    def test_02_mapper_version(self):
        self.assertEqual(MAPPER_VERSION, "3.1.0")

    def test_03_registered_codes_loaded(self):
        registered_codes = self.mapper.get_registered_codes()

        self.assertIsInstance(
            registered_codes,
            (list, tuple, set),
        )

        self.assertGreater(len(registered_codes), 0)

        self.assertIn("OLDER_BROTHER", registered_codes)
        self.assertIn("YOUNGER_BROTHER", registered_codes)
        self.assertIn("PATERNAL_AUNT", registered_codes)

    def test_04_structural_codes_loaded(self):
        structural_codes = self.mapper.get_structural_codes()

        self.assertIsInstance(
            structural_codes,
            (list, tuple, set),
        )

        self.assertIn("SIBLING", structural_codes)
        self.assertIn("PARENT_SIBLING", structural_codes)
        self.assertIn("PARENT_SIBLING_CHILD", structural_codes)

    # ========================================================
    # 2. SIBLING MAPPING
    # ========================================================

    def test_05_sibling_ego_older_brother(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="MALE",
            relative_age="OLDER",
        )

        self.assert_mapping(fact, "YOUNGER_BROTHER")

    def test_06_sibling_ego_younger_brother(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="MALE",
            relative_age="YOUNGER",
        )

        self.assert_mapping(fact, "OLDER_BROTHER")

    def test_07_sibling_older_sister(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="FEMALE",
            relative_age="YOUNGER",
            same_clan=True,
        )

        self.assert_mapping(
            fact,
            "SAME_CLAN_OPPOSITE_GENDER",
        )

    def test_08_sibling_same_clan_opposite_gender(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="FEMALE",
            relative_age="OLDER",
            same_clan=True,
        )

        self.assert_mapping(
            fact,
            "SAME_CLAN_OPPOSITE_GENDER",
        )

    def test_09_sibling_opposite_gender_without_same_clan(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="FEMALE",
            relative_age="OLDER",
            same_clan=False,
        )

        self.assert_not_mapped(fact)

    def test_10_sibling_missing_relative_age(self):
        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="MALE",
            relative_age=None,
        )

        result = self.assert_not_mapped(fact)

        self.assertIn(
            "relative_age",
            result.get("missing_fields", []),
        )

    # ========================================================
    # 3. PARENT SIBLING MAPPING
    # ========================================================

    def test_11_paternal_aunt(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING",
            lineage="PATERNAL",
            parent_sibling_gender="FEMALE",
            marital_relation="NONE",
            relative_age_to_parent=None,
        )

        self.assert_mapping(fact, "PATERNAL_AUNT")

    def test_12_older_paternal_uncle(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING",
            lineage="PATERNAL",
            parent_sibling_gender="MALE",
            relative_age_to_parent="OLDER",
            marital_relation="NONE",
        )

        self.assert_mapping(
            fact,
            "OLDER_PATERNAL_UNCLE",
        )

    def test_13_younger_paternal_uncle(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING",
            lineage="PATERNAL",
            parent_sibling_gender="MALE",
            relative_age_to_parent="YOUNGER",
            marital_relation="NONE",
        )

        self.assert_mapping(
            fact,
            "YOUNGER_PATERNAL_UNCLE",
        )

    def test_14_paternal_uncle_missing_age_evidence(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING",
            lineage="PATERNAL",
            parent_sibling_gender="MALE",
            relative_age_to_parent=None,
            marital_relation="NONE",
        )

        result = self.assert_not_mapped(fact)

        self.assertIn(
            "relative_age_to_parent",
            result.get("missing_fields", []),
        )

    def test_15_maternal_uncle(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING",
            lineage="MATERNAL",
            parent_sibling_gender="MALE",
            marital_relation="NONE",
            relative_age_to_parent=None,
        )

        self.assert_mapping(fact, "MATERNAL_UNCLE")

    # ========================================================
    # 4. PARENT SIBLING CHILD MAPPING
    # ========================================================

    def test_16_maternal_uncle_son(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING_CHILD",
            lineage="MATERNAL",
            parent_sibling_gender="MALE",
            target_gender="MALE",
        )

        self.assert_mapping(
            fact,
            "MATERNAL_CLAN_MALE_SON",
        )

    def test_17_maternal_uncle_daughter(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING_CHILD",
            lineage="MATERNAL",
            parent_sibling_gender="MALE",
            target_gender="FEMALE",
        )

        self.assert_mapping(
            fact,
            "MATERNAL_CLAN_MALE_DAUGHTER",
        )

    def test_18_paternal_aunt_son(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING_CHILD",
            lineage="PATERNAL",
            parent_sibling_gender="FEMALE",
            target_gender="MALE",
        )

        self.assert_mapping(
            fact,
            "PATERNAL_AUNT_SPOUSE_SON",
        )

    def test_19_parent_sibling_child_missing_lineage(self):
        fact = self.make_fact(
            relationship_type_code="PARENT_SIBLING_CHILD",
            lineage=None,
            parent_sibling_gender="MALE",
            target_gender="MALE",
        )

        result = self.assert_not_mapped(fact)

        self.assertIn(
            "lineage/family_side",
            result.get("missing_fields", []),
        )

    # ========================================================
    # 5. DIRECT RULE ENGINE CODE
    # ========================================================

    def test_20_direct_registered_code(self):
        fact = self.make_fact(
            relationship_type_code="PATERNAL_AUNT_SPOUSE_SON",
        )

        self.assert_mapping(
            fact,
            "PATERNAL_AUNT_SPOUSE_SON",
        )

    def test_21_unregistered_direct_code(self):
        fact = self.make_fact(
            relationship_type_code="UNREGISTERED_TEST_CODE",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("mapping_status"),
            "UNREGISTERED_CODE",
        )

    # ========================================================
    # 6. INPUT VALIDATION
    # ========================================================

    def test_22_missing_ego_id(self):
        fact = self.make_fact(ego_id=None)

        with self.assertRaisesRegex(
            RelationshipCodeMappingError,
            "ego_id harus berupa string",
        ):
            self.mapper.map_fact(fact)

    def test_23_missing_target_id(self):
        fact = self.make_fact(target_id=None)

        with self.assertRaisesRegex(
            RelationshipCodeMappingError,
            "target_id harus berupa string",
        ):
            self.mapper.map_fact(fact)

    def test_24_same_ego_and_target(self):
        fact = self.make_fact(
            ego_id="P001",
            target_id="P001",
        )

        with self.assertRaisesRegex(
            RelationshipCodeMappingError,
            "individu yang sama",
        ):
            self.mapper.map_fact(fact)

    def test_25_unknown_structural_relationship(self):
        fact = self.make_fact(
            relationship_type_code="UNKNOWN_RELATIONSHIP",
        )

        self.assert_not_mapped(fact)

    # ========================================================
    # 7. PROVENANCE AND METADATA
    # ========================================================

    def test_26_provenance_preserved(self):
        fact = self.make_fact(
            provenance={
                "source": "NEO4J",
                "path_id": "PATH-ABC-001",
                "confidence": 1.0,
            },
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("provenance"),
            fact["provenance"],
        )

        self.assertEqual(
            result.get("fact_id"),
            fact["fact_id"],
        )

    def test_27_path_metadata_preserved(self):
        fact = self.make_fact(
            path={
                "nodes": ["P001", "P003", "P002"],
                "relationships": ["UP", "DOWN"],
            },
            path_id="PATH-001",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result.get("path"),
            fact["path"],
        )

        self.assertEqual(
            result.get("path_id"),
            fact["path_id"],
        )

    # ========================================================
    # 8. IMMUTABILITY
    # ========================================================

    def test_28_input_not_mutated(self):
        fact = self.make_fact(
            provenance={
                "source": "NEO4J",
                "path_id": "PATH-IMMUTABLE",
            },
        )

        original_fact = copy.deepcopy(fact)

        self.mapper.map_fact(fact)

        self.assertEqual(
            fact,
            original_fact,
            msg="Input fact berubah setelah map_fact().",
        )

    def test_29_nested_input_not_mutated(self):
        fact = self.make_fact(
            provenance={
                "source": "NEO4J",
                "details": {
                    "path": ["P001", "P003", "P002"],
                    "metadata": {
                        "verified": True,
                    },
                },
            },
        )

        original_fact = copy.deepcopy(fact)

        self.mapper.map_fact(fact)

        self.assertEqual(fact, original_fact)

    # ========================================================
    # 9. MAP ANALYSIS
    # ========================================================

    def test_30_map_analysis_basic(self):
        fact_1 = self.make_fact(
            fact_id="FACT-001",
            ego_id="P001",
            target_id="P002",
            relative_age="OLDER",
        )

        fact_2 = self.make_fact(
            fact_id="FACT-002",
            ego_id="P003",
            target_id="P004",
            relative_age="YOUNGER",
        )

        analysis_result = {
            "success": True,
            "facts": [
                fact_1,
                fact_2,
            ],
        }

        result = self.mapper.map_analysis(
            analysis_result
        )

        self.assertIsInstance(result, dict)

        self.assertIn("mapping_summary", result)

        self.assertIsInstance(
            result["mapping_summary"],
            dict,
        )

        self.assertIn("facts", result)

        self.assertIsInstance(
            result["facts"],
            list,
        )

        self.assertEqual(
            len(result["facts"]),
            2,
            msg="Jumlah fakta hasil map_analysis tidak sesuai.",
        )

        for mapped_fact in result["facts"]:
            self.assertIn("mapping_status", mapped_fact)

            self.assertIn(
                "mapped_relationship_code",
                mapped_fact,
            )

    def test_31_map_analysis_preserves_provenance(self):
        fact = self.make_fact(
            provenance={
                "source": "NEO4J",
                "path_id": "PATH-ANALYSIS-001",
            },
        )

        analysis_result = {
            "success": True,
            "facts": [fact],
        }

        result = self.mapper.map_analysis(
            analysis_result
        )

        mapped_facts = result.get("facts", [])

        self.assertEqual(len(mapped_facts), 1)

        self.assertEqual(
            mapped_facts[0].get("provenance"),
            fact["provenance"],
        )

    def test_32_map_analysis_input_not_mutated(self):
        analysis_result = {
            "success": True,
            "facts": [
                self.make_fact(),
                self.make_fact(
                    fact_id="FACT-002",
                    target_id="P003",
                ),
            ],
        }

        original_analysis = copy.deepcopy(
            analysis_result
        )

        self.mapper.map_analysis(
            analysis_result
        )

        self.assertEqual(
            analysis_result,
            original_analysis,
        )

    # ========================================================
    # 10. OUTPUT CONTRACT
    # ========================================================

    def test_33_mapping_result_contains_required_fields(self):
        fact = self.make_fact()

        result = self.mapper.map_fact(fact)

        required_fields = [
            "mapped_relationship_code",
            "mapping_status",
            "mapping_basis",
            "reason",
            "missing_fields",
            "mapper_version",
        ]

        for field in required_fields:
            with self.subTest(field=field):
                self.assertIn(field, result)

    def test_34_mapping_version_in_result(self):
        result = self.mapper.map_fact(
            self.make_fact()
        )

        self.assertEqual(
            result.get("mapper_version"),
            MAPPER_VERSION,
        )


# ============================================================
# TEST RUNNER
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("TUTURIN RELATIONSHIP CODE MAPPER")
    print(f"VERSION: {MAPPER_VERSION}")
    print("=" * 70)

    mapper = RelationshipCodeMapper()

    print(
        "Registered Rule Engine codes:",
        len(mapper.get_registered_codes()),
    )

    print("=" * 70)

    unittest.main(verbosity=2)
