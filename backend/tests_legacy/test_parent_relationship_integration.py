
"""
TUTURIN - PARENT RELATIONSHIP INTEGRATION TEST
Version: 1.0.0

Tests:
    RelationshipCodeMapper v3.1.0
    InferenceEngine v2.1.0
    PartuturanRuleEngine v3.0.1
    EvidenceAggregator v1.3.0

Coverage:
    1. Parent Sibling mapping
    2. Parent Sibling Child mapping
    3. Mapper -> InferenceEngine adaptation
    4. InferenceEngine -> Rule Engine execution
    5. Rule Engine registry consistency
    6. Provenance preservation
    7. Multiple facts
    8. Incomplete and unsupported facts
    9. Input immutability

Run:
    python -m unittest tests.test_parent_relationship_integration -v
"""

import unittest
from copy import deepcopy

from engine.relationship_code_mapper import RelationshipCodeMapper
from engine.inference_engine import InferenceEngine
from engine.evidence_aggregator import EvidenceAggregator

from tuturin_rule_engine import (
    PartuturanRuleEngine,
    RULES,
)


class TestParentRelationshipIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.mapper = RelationshipCodeMapper()

        cls.rule_engine = PartuturanRuleEngine()

        cls.aggregator = EvidenceAggregator()

        cls.inference_engine = InferenceEngine(
            master_engine=cls.rule_engine,
            evidence_aggregator=cls.aggregator,
            strict_aggregation=True,
        )

        cls.registered_rule_codes = {
            str(rule.get("relationship_type", "")).strip().upper()
            for rule in RULES
            if isinstance(rule, dict)
            and rule.get("relationship_type")
        }

    # =====================================================
    # FIXTURE
    # =====================================================

    @staticmethod
    def make_fact(
        fact_id,
        structural_code,
        expected_code,
        lineage,
        parent_sibling_gender,
        target_gender=None,
        relative_age_to_parent=None,
        marital_relation=None,
        parent_sibling_id=None,
        parent_sibling_spouse_id=None,
        parent_sibling_spouse_evidence=None,
        target_parent_evidence=None,
    ):

        fact = {
            "fact_id": fact_id,

            "ego_id": "EGO001",
            "target_id": "TARGET001",

            "relationship_type_code": structural_code,

            "lineage": lineage,

            "ego_gender": "MALE",

            "parent_sibling_gender": parent_sibling_gender,

            "relative_age": "YOUNGER",

            "relative_age_to_parent": relative_age_to_parent,

            "generation_distance": 0,

            "path_id": f"PATH_{fact_id}",

            "path": {
                "path_id": f"PATH_{fact_id}",
                "nodes": [
                    "EGO001",
                    "PARENT001",
                    "GRANDPARENT001",
                    "RELATIVE001",
                    "TARGET001",
                ],
                "relationships": [
                    "UP",
                    "UP",
                    "DOWN",
                    "DOWN",
                ],
            },

            "source": "MANURUNG",

            "expected_code": expected_code,
        }

        if target_gender is not None:
            fact["target_gender"] = target_gender

        if marital_relation is not None:
            fact["marital_relation"] = marital_relation

        if parent_sibling_id is not None:
            fact["parent_sibling_id"] = parent_sibling_id

        if parent_sibling_spouse_id is not None:
            fact["parent_sibling_spouse_id"] = (
                parent_sibling_spouse_id
            )

        if parent_sibling_spouse_evidence is not None:
            fact["parent_sibling_spouse_evidence"] = deepcopy(
                parent_sibling_spouse_evidence
            )

        if target_parent_evidence is not None:
            fact["target_parent_evidence"] = deepcopy(
                target_parent_evidence
            )

        return fact
    
    @classmethod
    def parent_sibling_cases(cls):

        return [

            # -------------------------------------------------
            # PATERNAL SIBLING
            # -------------------------------------------------

            (
                "PATERNAL_AUNT",
                cls.make_fact(
                    "PS001",
                    "PARENT_SIBLING",
                    "PATERNAL_AUNT",
                    "PATERNAL",
                    "FEMALE",
                    marital_relation="NONE",
                ),
            ),

            (
                "PATERNAL_AUNT_SPOUSE",
                cls.make_fact(
                    "PS002",
                    "PARENT_SIBLING",
                    "PATERNAL_AUNT_SPOUSE",
                    "PATERNAL",
                    "FEMALE",
                    marital_relation="BY_MARRIAGE",
                ),
            ),

            (
                "OLDER_PATERNAL_UNCLE",
                cls.make_fact(
                    "PS003",
                    "PARENT_SIBLING",
                    "OLDER_PATERNAL_UNCLE",
                    "PATERNAL",
                    "MALE",
                    relative_age_to_parent="OLDER",
                    marital_relation="NONE",
                ),
            ),

            (
                "YOUNGER_PATERNAL_UNCLE",
                cls.make_fact(
                    "PS004",
                    "PARENT_SIBLING",
                    "YOUNGER_PATERNAL_UNCLE",
                    "PATERNAL",
                    "MALE",
                    relative_age_to_parent="YOUNGER",
                    marital_relation="NONE",
                ),
            ),

            (
                "OLDER_PATERNAL_UNCLE_SPOUSE",
                cls.make_fact(
                    "PS005",
                    "PARENT_SIBLING",
                    "OLDER_PATERNAL_UNCLE_SPOUSE",
                    "PATERNAL",
                    "MALE",
                    relative_age_to_parent="OLDER",
                    marital_relation="BY_MARRIAGE",
                ),
            ),

            (
                "YOUNGER_PATERNAL_UNCLE_SPOUSE",
                cls.make_fact(
                    "PS006",
                    "PARENT_SIBLING",
                    "YOUNGER_PATERNAL_UNCLE_SPOUSE",
                    "PATERNAL",
                    "MALE",
                    relative_age_to_parent="YOUNGER",
                    marital_relation="BY_MARRIAGE",
                ),
            ),

            # -------------------------------------------------
            # MATERNAL SIBLING
            # -------------------------------------------------

            (
                "MATERNAL_UNCLE",
                cls.make_fact(
                    "PS007",
                    "PARENT_SIBLING",
                    "MATERNAL_UNCLE",
                    "MATERNAL",
                    "MALE",
                    marital_relation="NONE",
                ),
            ),

            (
                "MATERNAL_UNCLE_SPOUSE",
                cls.make_fact(
                    "PS008",
                    "PARENT_SIBLING",
                    "MATERNAL_UNCLE_SPOUSE",
                    "MATERNAL",
                    "MALE",
                    marital_relation="BY_MARRIAGE",
                ),
            ),

            (
                "OLDER_MATERNAL_AUNT",
                cls.make_fact(
                    "PS009",
                    "PARENT_SIBLING",
                    "OLDER_MATERNAL_AUNT",
                    "MATERNAL",
                    "FEMALE",
                    relative_age_to_parent="OLDER",
                    marital_relation="NONE",
                ),
            ),

            (
                "YOUNGER_MATERNAL_AUNT",
                cls.make_fact(
                    "PS010",
                    "PARENT_SIBLING",
                    "YOUNGER_MATERNAL_AUNT",
                    "MATERNAL",
                    "FEMALE",
                    relative_age_to_parent="YOUNGER",
                    marital_relation="NONE",
                ),
            ),

            (
                "OLDER_MATERNAL_AUNT_SPOUSE",
                cls.make_fact(
                    "PS011",
                    "PARENT_SIBLING",
                    "OLDER_MATERNAL_AUNT_SPOUSE",
                    "MATERNAL",
                    "FEMALE",
                    relative_age_to_parent="OLDER",
                    marital_relation="BY_MARRIAGE",
                ),
            ),

            (
                "YOUNGER_MATERNAL_AUNT_SPOUSE",
                cls.make_fact(
                    "PS012",
                    "PARENT_SIBLING",
                    "YOUNGER_MATERNAL_AUNT_SPOUSE",
                    "MATERNAL",
                    "FEMALE",
                    relative_age_to_parent="YOUNGER",
                    marital_relation="BY_MARRIAGE",
                ),
            ),
        ]

    @classmethod
    def parent_sibling_child_cases(cls):

        return [

            # -------------------------------------------------
            # CHILD OF MATERNAL UNCLE
            # -------------------------------------------------

            (
                "MATERNAL_CLAN_MALE_SON",
                cls.make_fact(
                    "PSC001",
                    "PARENT_SIBLING_CHILD",
                    "MATERNAL_CLAN_MALE_SON",
                    "MATERNAL",
                    "MALE",
                    target_gender="MALE",
                ),
            ),

            (
                "MATERNAL_CLAN_MALE_DAUGHTER",
                cls.make_fact(
                    "PSC002",
                    "PARENT_SIBLING_CHILD",
                    "MATERNAL_CLAN_MALE_DAUGHTER",
                    "MATERNAL",
                    "MALE",
                    target_gender="FEMALE",
                ),
            ),

            # -------------------------------------------------
            # CHILD OF PATERNAL AUNT
            # -------------------------------------------------

            (
                "PATERNAL_AUNT_SPOUSE_SON",
                cls.make_fact(
                    "PSC003",
                    "PARENT_SIBLING_CHILD",
                    "PATERNAL_AUNT_SPOUSE_SON",
                    "PATERNAL",
                    "FEMALE",
                    target_gender="MALE",

                    parent_sibling_id="RELATIVE001",
                    parent_sibling_spouse_id="SPOUSE001",

                    parent_sibling_spouse_evidence={
                        "fact_id": "MARRIAGE_PSC003",
                        "relationship_type": "SPOUSE_OF",
                        "subject_id": "RELATIVE001",
                        "object_id": "SPOUSE001",
                    },

                    target_parent_evidence=[
                        {
                            "fact_id": "PARENT_AUNT_PSC003",
                            "relationship_type": "PARENT_OF",
                            "subject_id": "RELATIVE001",
                            "object_id": "TARGET001",
                        },
                        {
                            "fact_id": "PARENT_SPOUSE_PSC003",
                            "relationship_type": "PARENT_OF",
                            "subject_id": "SPOUSE001",
                            "object_id": "TARGET001",
                        },
                    ],
                ),
            ),

            # -------------------------------------------------
            # CHILD OF PATERNAL UNCLE
            # -------------------------------------------------

            (
                "OLDER_PATERNAL_UNCLE_SON",
                cls.make_fact(
                    "PSC004",
                    "PARENT_SIBLING_CHILD",
                    "OLDER_PATERNAL_UNCLE_SON",
                    "PATERNAL",
                    "MALE",
                    target_gender="MALE",
                    relative_age_to_parent="OLDER",
                ),
            ),

            (
                "OLDER_PATERNAL_UNCLE_DAUGHTER",
                cls.make_fact(
                    "PSC005",
                    "PARENT_SIBLING_CHILD",
                    "OLDER_PATERNAL_UNCLE_DAUGHTER",
                    "PATERNAL",
                    "MALE",
                    target_gender="FEMALE",
                    relative_age_to_parent="OLDER",
                ),
            ),

            (
                "YOUNGER_PATERNAL_UNCLE_SON",
                cls.make_fact(
                    "PSC006",
                    "PARENT_SIBLING_CHILD",
                    "YOUNGER_PATERNAL_UNCLE_SON",
                    "PATERNAL",
                    "MALE",
                    target_gender="MALE",
                    relative_age_to_parent="YOUNGER",
                ),
            ),

            (
                "YOUNGER_PATERNAL_UNCLE_DAUGHTER",
                cls.make_fact(
                    "PSC007",
                    "PARENT_SIBLING_CHILD",
                    "YOUNGER_PATERNAL_UNCLE_DAUGHTER",
                    "PATERNAL",
                    "MALE",
                    target_gender="FEMALE",
                    relative_age_to_parent="YOUNGER",
                ),
            ),

            # -------------------------------------------------
            # CHILD OF MATERNAL AUNT
            # -------------------------------------------------

            (
                "OLDER_MATERNAL_AUNT_SON",
                cls.make_fact(
                    "PSC008",
                    "PARENT_SIBLING_CHILD",
                    "OLDER_MATERNAL_AUNT_SON",
                    "MATERNAL",
                    "FEMALE",
                    target_gender="MALE",
                    relative_age_to_parent="OLDER",
                ),
            ),

            (
                "OLDER_MATERNAL_AUNT_DAUGHTER",
                cls.make_fact(
                    "PSC009",
                    "PARENT_SIBLING_CHILD",
                    "OLDER_MATERNAL_AUNT_DAUGHTER",
                    "MATERNAL",
                    "FEMALE",
                    target_gender="FEMALE",
                    relative_age_to_parent="OLDER",
                ),
            ),

            (
                "YOUNGER_MATERNAL_AUNT_SON",
                cls.make_fact(
                    "PSC010",
                    "PARENT_SIBLING_CHILD",
                    "YOUNGER_MATERNAL_AUNT_SON",
                    "MATERNAL",
                    "FEMALE",
                    target_gender="MALE",
                    relative_age_to_parent="YOUNGER",
                ),
            ),

            (
                "YOUNGER_MATERNAL_AUNT_DAUGHTER",
                cls.make_fact(
                    "PSC011",
                    "PARENT_SIBLING_CHILD",
                    "YOUNGER_MATERNAL_AUNT_DAUGHTER",
                    "MATERNAL",
                    "FEMALE",
                    target_gender="FEMALE",
                    relative_age_to_parent="YOUNGER",
                ),
            ),
        ]

    # =====================================================
    # TEST 01 - PARENT SIBLING MAPPING
    # =====================================================

    def test_01_all_parent_sibling_codes_are_mapped(self):

        cases = self.parent_sibling_cases()

        self.assertEqual(len(cases), 12)

        for expected_code, fact in cases:

            with self.subTest(code=expected_code):

                result = self.mapper.map_fact(fact)

                self.assertEqual(
                    result["mapping_status"],
                    "MAPPED",
                )

                self.assertEqual(
                    result["mapped_relationship_code"],
                    expected_code,
                )

    # =====================================================
    # TEST 02 - PARENT SIBLING CHILD MAPPING
    # =====================================================

    def test_02_all_parent_sibling_child_codes_are_mapped(self):

        cases = self.parent_sibling_child_cases()

        self.assertEqual(len(cases), 11)

        for expected_code, fact in cases:

            with self.subTest(code=expected_code):

                result = self.mapper.map_fact(fact)

                self.assertEqual(
                    result["mapping_status"],
                    "MAPPED",
                )

                self.assertEqual(
                    result["mapped_relationship_code"],
                    expected_code,
                )

    # =====================================================
    # TEST 03 - MAPPER AND INFERENCE REGISTRY CONSISTENCY
    # =====================================================

    def test_03_all_emitted_codes_exist_in_inference_registry(self):

        cases = (
            self.parent_sibling_cases()
            + self.parent_sibling_child_cases()
        )

        for expected_code, fact in cases:

            with self.subTest(code=expected_code):

                mapped = self.mapper.map_fact(fact)

                code = mapped["mapped_relationship_code"]

                self.assertIn(
                    code,
                    self.inference_engine.SUPPORTED_MAPPER_CODES,
                    f"{code} belum didukung InferenceEngine.",
                )

    # =====================================================
    # TEST 04 - RULE ENGINE REGISTRY CONSISTENCY
    # =====================================================

    def test_04_all_emitted_codes_exist_in_rule_engine_registry(self):

        cases = (
            self.parent_sibling_cases()
            + self.parent_sibling_child_cases()
        )

        for expected_code, fact in cases:

            with self.subTest(code=expected_code):

                mapped = self.mapper.map_fact(fact)

                mapper_code = mapped["mapped_relationship_code"]

                rule_code = (
                    self.inference_engine.RELATIONSHIP_CODE_MAP[
                        mapper_code
                    ]
                )

                self.assertIn(
                    rule_code,
                    self.registered_rule_codes,
                    f"{rule_code} tidak terdaftar di RULES.",
                )

    # =====================================================
    # TEST 05 - ADAPT PARENT SIBLING
    # =====================================================

    def test_05_parent_sibling_facts_are_adapted(self):

        for expected_code, fact in self.parent_sibling_cases():

            with self.subTest(code=expected_code):

                mapped = self.mapper.map_fact(fact)

                adaptation = self.inference_engine.adapt_facts({
                    "success": True,
                    "facts": [mapped],
                })

                self.assertTrue(adaptation["success"])

                self.assertEqual(
                    len(adaptation["facts"]),
                    1,
                )

                adapted = adaptation["facts"][0]

                self.assertEqual(
                    adapted["relationship_type"],
                    expected_code,
                )

                self.assertEqual(
                    adapted["relationship_category"],
                    "PARENT_SIBLING",
                )

    # =====================================================
    # TEST 06 - ADAPT PARENT SIBLING CHILD
    # =====================================================

    def test_06_parent_sibling_child_facts_are_adapted(self):

        for expected_code, fact in self.parent_sibling_child_cases():

            with self.subTest(code=expected_code):

                mapped = self.mapper.map_fact(fact)

                adaptation = self.inference_engine.adapt_facts({
                    "success": True,
                    "facts": [mapped],
                })

                self.assertTrue(adaptation["success"])

                self.assertEqual(
                    len(adaptation["facts"]),
                    1,
                )

                adapted = adaptation["facts"][0]

                self.assertEqual(
                    adapted["relationship_type"],
                    expected_code,
                )

                self.assertEqual(
                    adapted["relationship_category"],
                    "PARENT_SIBLING_CHILD",
                )

    # =====================================================
    # TEST 07 - FULL INFERENCE EXECUTION
    # =====================================================

    def test_07_all_parent_relationships_execute_inference(self):

        cases = (
            self.parent_sibling_cases()
            + self.parent_sibling_child_cases()
        )

        for expected_code, fact in cases:

            with self.subTest(code=expected_code):

                mapped = self.mapper.map_fact(fact)

                result = self.inference_engine.infer({
                    "success": True,
                    "facts": [mapped],
                })

                self.assertIsInstance(result, dict)

                self.assertIn("status", result)

                self.assertIsInstance(
                    result.get("adaptation"),
                    dict,
                )

                self.assertIsInstance(
                    result.get("inference"),
                    dict,
                )

                self.assertEqual(
                    result["adaptation"]["facts"][0][
                        "relationship_type"
                    ],
                    expected_code,
                )

                self.assertEqual(
                    result["provenance"][
                        "evidence_aggregation_status"
                    ],
                    "COMPLETED",
                )

    # =====================================================
    # TEST 08 - RELATIVE AGE SEMANTICS
    # =====================================================

    def test_08_relative_age_and_parent_age_are_not_mixed(self):

        fact = self.make_fact(
            "AGE001",
            "PARENT_SIBLING_CHILD",
            "OLDER_PATERNAL_UNCLE_SON",
            "PATERNAL",
            "MALE",
            target_gender="MALE",
            relative_age_to_parent="OLDER",
        )

        mapped = self.mapper.map_fact(fact)

        adaptation = self.inference_engine.adapt_facts({
            "success": True,
            "facts": [mapped],
        })

        adapted = adaptation["facts"][0]

        self.assertEqual(
            adapted["relative_age"],
            "YOUNGER",
        )

        self.assertEqual(
            adapted["relative_age_to_parent"],
            "OLDER",
        )

        self.assertEqual(
            adapted["relationship_type"],
            "OLDER_PATERNAL_UNCLE_SON",
        )

    # =====================================================
    # TEST 09 - PROVENANCE PRESERVATION
    # =====================================================

    def test_09_fact_and_path_provenance_are_preserved(self):

        fact = self.make_fact(
            "PROV001",
            "PARENT_SIBLING",
            "OLDER_PATERNAL_UNCLE",
            "PATERNAL",
            "MALE",
            relative_age_to_parent="OLDER",
        )

        mapped = self.mapper.map_fact(fact)

        adaptation = self.inference_engine.adapt_facts({
            "success": True,
            "facts": [mapped],
        })

        adapted = adaptation["facts"][0]

        self.assertEqual(
            adapted["fact_id"],
            "PROV001",
        )

        self.assertEqual(
            adapted["path_id"],
            "PATH_PROV001",
        )

        self.assertEqual(
            adapted["path"]["path_id"],
            "PATH_PROV001",
        )

        provenance = adapted["source_provenance"]

        self.assertEqual(
            provenance["fact_id"],
            "PROV001",
        )

        self.assertEqual(
            provenance["path_id"],
            "PATH_PROV001",
        )

        self.assertEqual(
            provenance["mapper_relationship_code"],
            "OLDER_PATERNAL_UNCLE",
        )

    # =====================================================
    # TEST 10 - MULTIPLE FACTS
    # =====================================================

    def test_10_multiple_parent_facts_same_pair(self):

        facts = [
            self.make_fact(
                "MULTI001",
                "PARENT_SIBLING",
                "OLDER_PATERNAL_UNCLE",
                "PATERNAL",
                "MALE",
                relative_age_to_parent="OLDER",
            ),

            self.make_fact(
                "MULTI002",
                "PARENT_SIBLING_CHILD",
                "OLDER_PATERNAL_UNCLE_SON",
                "PATERNAL",
                "MALE",
                target_gender="MALE",
                relative_age_to_parent="OLDER",
            ),
        ]

        mapped_facts = [
            self.mapper.map_fact(fact)
            for fact in facts
        ]

        result = self.inference_engine.infer({
            "success": True,
            "facts": mapped_facts,
        })

        adapted_facts = result["adaptation"]["facts"]

        self.assertEqual(
            len(adapted_facts),
            2,
        )

        self.assertEqual(
            {
                fact["fact_id"]
                for fact in adapted_facts
            },
            {
                "MULTI001",
                "MULTI002",
            },
        )

        self.assertEqual(
            result["provenance"]["adapted_pair_count"],
            1,
        )

        self.assertEqual(
            result["provenance"]["adapted_fact_count"],
            2,
        )

    # =====================================================
    # TEST 11 - INCOMPLETE FACT
    # =====================================================

    def test_11_missing_parent_age_is_incomplete(self):

        fact = self.make_fact(
            "INC001",
            "PARENT_SIBLING",
            "OLDER_PATERNAL_UNCLE",
            "PATERNAL",
            "MALE",
            relative_age_to_parent=None,
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "INCOMPLETE",
        )

        self.assertIsNone(
            result["mapped_relationship_code"],
        )

        adaptation = self.inference_engine.adapt_facts({
            "success": True,
            "facts": [result],
        })

        self.assertFalse(adaptation["success"])

        self.assertEqual(
            adaptation["rejected_facts"][0]["reason"],
            "MAPPING_STATUS_NOT_MAPPED",
        )

    # =====================================================
    # TEST 12 - UNSUPPORTED PATERNAL AUNT DAUGHTER
    # =====================================================

    def test_12_paternal_aunt_daughter_is_unsupported(self):

        fact = self.make_fact(
            "UNS001",
            "PARENT_SIBLING_CHILD",
            None,
            "PATERNAL",
            "FEMALE",
            target_gender="FEMALE",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

        self.assertIsNone(
            result["mapped_relationship_code"],
        )

    # =====================================================
    # TEST 13 - INPUT IMMUTABILITY
    # =====================================================

    def test_13_mapping_input_is_not_modified(self):

        fact = self.make_fact(
            "IMM001",
            "PARENT_SIBLING",
            "OLDER_PATERNAL_UNCLE",
            "PATERNAL",
            "MALE",
            relative_age_to_parent="OLDER",
        )

        original = deepcopy(fact)

        self.mapper.map_fact(fact)

        self.assertEqual(fact, original)

    # =====================================================
    # TEST 14 - DUPLICATE FACT ID REJECTION
    # =====================================================

    def test_14_duplicate_fact_ids_are_rejected(self):

        fact1 = self.mapper.map_fact(
            self.make_fact(
                "DUP001",
                "PARENT_SIBLING",
                "OLDER_PATERNAL_UNCLE",
                "PATERNAL",
                "MALE",
                relative_age_to_parent="OLDER",
            )
        )

        fact2 = deepcopy(fact1)

        with self.assertRaises(ValueError):

            self.inference_engine.adapt_facts({
                "success": True,
                "facts": [
                    fact1,
                    fact2,
                ],
            })

    # =====================================================
    # TEST 15 - KNOWN MAPPING GAP
    # =====================================================

    def test_15_paternal_aunt_son_requires_marriage_evidence(self):
        """
        Paternal aunt's son must not be mapped to
        PATERNAL_AUNT_SPOUSE_SON without marriage evidence
        and parent-child evidence.
        """

        fact = self.make_fact(
            "GAP001",
            "PARENT_SIBLING_CHILD",
            "PATERNAL_AUNT_SPOUSE_SON",
            "PATERNAL",
            "FEMALE",
            target_gender="MALE",
        )

        result = self.mapper.map_fact(fact)

        self.assertEqual(
            result["mapping_status"],
            "INCOMPLETE",
        )

        self.assertIsNone(
            result["mapped_relationship_code"],
        )

        self.assertIn(
            "parent_sibling_id",
            result["missing_fields"],
        )

        self.assertIn(
            "parent_sibling_spouse_id",
            result["missing_fields"],
        )

        self.assertIn(
            "parent_sibling_spouse_evidence",
            result["missing_fields"],
        )

        self.assertIn(
            "target_parent_evidence",
            result["missing_fields"],
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
