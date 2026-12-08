
"""
TuturIn - Integration Inference Engine Tests
Target:
    engine/inference_engine.py v2.0.0
    tuturin_rule_engine.py v3.0.1
    engine/evidence_aggregator.py v1.2.x

Run:
    python -m unittest tests.test_inference_integration -v
"""

import unittest
from copy import deepcopy

from engine.inference_engine import (
    InferenceEngine,
    create_inference_engine,
)


class TestInferenceEngine(unittest.TestCase):

    def setUp(self):
        self.engine = create_inference_engine(
            include_pending=True,
            include_unresolved=False,
            strict_aggregation=True,
        )

    # =====================================================
    # TEST DATA
    # =====================================================

    @staticmethod
    def make_fact(
        fact_id="FACT-001",
        ego_id="P001",
        target_id="P002",
        mapper_code="OPPOSITE_GENDER_SIBLING",
        ego_gender="MALE",
        target_gender="FEMALE",
        same_clan=True,
        path_id="PATH-001",
    ):
        return {
            "fact_id": fact_id,
            "ego_id": ego_id,
            "target_id": target_id,

            "relationship_type": "SIBLING",

            "ego_gender": ego_gender,
            "target_gender": target_gender,

            "same_clan": same_clan,

            "source": "MANURUNG",

            "mapping_status": "MAPPED",
            "mapped_relationship_code": mapper_code,

            "mapping_basis": {
                "same_clan": same_clan,
                "basis": "TEST_MAPPING",
            },

            "path_id": path_id,

            "path": {
                "path_id": path_id,
                "nodes": [ego_id, target_id],
                "relationships": ["SIBLING"],
            },
        }

    @classmethod
    def make_mapping_result(cls, facts):
        return {
            "success": True,
            "facts": facts,
        }

    # =====================================================
    # TEST 1 - INITIALIZATION
    # =====================================================

    def test_engine_initialization(self):
        self.assertIsInstance(
            self.engine,
            InferenceEngine,
        )

        self.assertIsNotNone(
            self.engine.master_engine,
        )

        self.assertIsNotNone(
            self.engine.evidence_aggregator,
        )

        self.assertEqual(
            self.engine.ENGINE_VERSION,
            "2.0.0",
        )

    # =====================================================
    # TEST 2 - FACT ADAPTATION
    # =====================================================

    def test_fact_adaptation(self):

        mapping_result = self.make_mapping_result([
            self.make_fact()
        ])

        result = self.engine.adapt_facts(mapping_result)

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "ADAPTED")

        self.assertEqual(
            result["summary"]["input_fact_count"],
            1,
        )

        self.assertEqual(
            result["summary"]["adapted_fact_count"],
            1,
        )

        adapted_fact = result["facts"][0]

        self.assertEqual(
            adapted_fact["relationship_type"],
            "SAME_CLAN_OPPOSITE_GENDER",
        )

        self.assertEqual(
            adapted_fact["generation_distance"],
            0,
        )

        self.assertEqual(
            adapted_fact["ego_id"],
            "P001",
        )

        self.assertEqual(
            adapted_fact["target_id"],
            "P002",
        )

    # =====================================================
    # TEST 3 - PROVENANCE ADAPTATION
    # =====================================================

    def test_fact_path_and_provenance_preservation(self):

        mapping_result = self.make_mapping_result([
            self.make_fact(
                fact_id="FACT-PROV-001",
                path_id="PATH-PROV-001",
            )
        ])

        result = self.engine.adapt_facts(mapping_result)

        adapted_fact = result["facts"][0]

        self.assertEqual(
            adapted_fact["fact_id"],
            "FACT-PROV-001",
        )

        self.assertEqual(
            adapted_fact["path_id"],
            "PATH-PROV-001",
        )

        self.assertEqual(
            adapted_fact["path"]["path_id"],
            "PATH-PROV-001",
        )

        provenance = adapted_fact["source_provenance"]

        self.assertEqual(
            provenance["fact_id"],
            "FACT-PROV-001",
        )

        self.assertEqual(
            provenance["path_id"],
            "PATH-PROV-001",
        )

        self.assertEqual(
            provenance["mapper_relationship_code"],
            "OPPOSITE_GENDER_SIBLING",
        )

        self.assertEqual(
            provenance["rule_relationship_type"],
            "SAME_CLAN_OPPOSITE_GENDER",
        )

    # =====================================================
    # TEST 4 - INVALID MAPPING STATUS
    # =====================================================

    def test_unmapped_fact_is_rejected(self):

        fact = self.make_fact()

        fact["mapping_status"] = "UNMAPPED"

        result = self.engine.adapt_facts(
            self.make_mapping_result([fact])
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["status"],
            "NO_MAPPABLE_FACTS",
        )

        self.assertEqual(
            result["summary"]["rejected_fact_count"],
            1,
        )

        self.assertEqual(
            result["rejected_facts"][0]["reason"],
            "MAPPING_STATUS_NOT_MAPPED",
        )

    # =====================================================
    # TEST 5 - UNSUPPORTED MAPPER CODE
    # =====================================================

    def test_unsupported_relationship_code(self):

        fact = self.make_fact(
            mapper_code="UNKNOWN_RELATIONSHIP",
        )

        result = self.engine.adapt_facts(
            self.make_mapping_result([fact])
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["rejected_facts"][0]["reason"],
            "UNSUPPORTED_RELATIONSHIP_CODE",
        )

    # =====================================================
    # TEST 6 - SAME CLAN VALIDATION
    # =====================================================

    def test_opposite_gender_requires_same_clan(self):

        fact = self.make_fact(same_clan=False)

        result = self.engine.adapt_facts(
            self.make_mapping_result([fact])
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["rejected_facts"][0]["reason"],
            "OPPOSITE_GENDER_SIBLING_REQUIRES_SAME_CLAN",
        )

    # =====================================================
    # TEST 7 - GENDER VALIDATION
    # =====================================================

    def test_opposite_gender_requires_different_gender(self):

        fact = self.make_fact(
            ego_gender="MALE",
            target_gender="MALE",
        )

        result = self.engine.adapt_facts(
            self.make_mapping_result([fact])
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["rejected_facts"][0]["reason"],
            "OPPOSITE_GENDER_SIBLING_GENDER_CONFLICT",
        )

    # =====================================================
    # TEST 8 - INVALID EGO TARGET
    # =====================================================

    def test_identical_ego_and_target_rejected(self):

        fact = self.make_fact(
            ego_id="P001",
            target_id="P001",
        )

        result = self.engine.adapt_facts(
            self.make_mapping_result([fact])
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["rejected_facts"][0]["reason"],
            "EGO_AND_TARGET_ARE_IDENTICAL",
        )

    # =====================================================
    # TEST 9 - DUPLICATE FACT ID
    # =====================================================

    def test_duplicate_fact_id_rejected(self):

        facts = [
            self.make_fact(
                fact_id="DUPLICATE-001",
                ego_id="P001",
                target_id="P002",
                path_id="PATH-001",
            ),
            self.make_fact(
                fact_id="DUPLICATE-001",
                ego_id="P003",
                target_id="P004",
                path_id="PATH-002",
            ),
        ]

        with self.assertRaises(ValueError):
            self.engine.adapt_facts(
                self.make_mapping_result(facts)
            )

    # =====================================================
    # TEST 10 - ACTUAL MASTER RULE ENGINE INTEGRATION
    # =====================================================

    def test_real_rule_engine_integration(self):

        mapping_result = self.make_mapping_result([
            self.make_fact()
        ])

        result = self.engine.infer(mapping_result)

        self.assertTrue(result["success"])

        self.assertEqual(
            result["status"],
            result["inference"]["status"],
        )

        self.assertIsInstance(
            result["inference"]["results"],
            list,
        )

        self.assertEqual(
            len(result["inference"]["results"]),
            1,
        )

        pair = result["inference"]["results"][0]

        self.assertEqual(pair["ego_id"], "P001")
        self.assertEqual(pair["target_id"], "P002")

        candidate_ids = {
            candidate["term_id"]
            for candidate in pair["candidates"]
        }

        self.assertIn("PT013", candidate_ids)

    # =====================================================
    # TEST 11 - INDEPENDENT EGO TARGET PAIRS
    # =====================================================

    def test_independent_ego_target_pairs(self):

        facts = [
            self.make_fact(
                fact_id="FACT-PAIR-001",
                ego_id="P001",
                target_id="P002",
                path_id="PATH-001",
            ),
            self.make_fact(
                fact_id="FACT-PAIR-002",
                ego_id="P003",
                target_id="P004",
                path_id="PATH-002",
            ),
        ]

        result = self.engine.infer(
            self.make_mapping_result(facts)
        )

        self.assertTrue(result["success"])

        inference = result["inference"]

        self.assertEqual(
            len(inference["results"]),
            2,
        )

        pairs = {
            (
                pair["ego_id"],
                pair["target_id"],
            )
            for pair in inference["results"]
        }

        self.assertEqual(
            pairs,
            {
                ("P001", "P002"),
                ("P003", "P004"),
            },
        )

        self.assertEqual(
            result["provenance"]["independent_pair_count"],
            2,
        )

    # =====================================================
    # TEST 12 - EGO TARGET FILTER
    # =====================================================

    def test_ego_target_filter(self):

        facts = [
            self.make_fact(
                fact_id="FACT-FILTER-001",
                ego_id="P001",
                target_id="P002",
                path_id="PATH-001",
            ),
            self.make_fact(
                fact_id="FACT-FILTER-002",
                ego_id="P003",
                target_id="P004",
                path_id="PATH-002",
            ),
        ]

        result = self.engine.infer(
            self.make_mapping_result(facts),
            ego_id="P001",
            target_id="P002",
        )

        inference = result["inference"]

        self.assertEqual(
            len(inference["results"]),
            1,
        )

        pair = inference["results"][0]

        self.assertEqual(pair["ego_id"], "P001")
        self.assertEqual(pair["target_id"], "P002")

        self.assertEqual(
            result["provenance"]["inference_scope"],
            "FILTERED_PAIRS",
        )

    # =====================================================
    # TEST 13 - INPUT IMMUTABILITY
    # =====================================================

    def test_input_data_is_not_modified(self):

        mapping_result = self.make_mapping_result([
            self.make_fact()
        ])

        original = deepcopy(mapping_result)

        self.engine.infer(mapping_result)

        self.assertEqual(
            mapping_result,
            original,
        )

    # =====================================================
    # TEST 14 - REPEATED INFERENCE CONSISTENCY
    # =====================================================

    def test_repeated_inference_consistency(self):

        mapping_result = self.make_mapping_result([
            self.make_fact()
        ])

        first = self.engine.infer(mapping_result)
        second = self.engine.infer(mapping_result)

        first_pair = first["inference"]["results"][0]
        second_pair = second["inference"]["results"][0]

        self.assertEqual(
            first["status"],
            second["status"],
        )

        self.assertEqual(
            first_pair["status"],
            second_pair["status"],
        )

        self.assertEqual(
            first_pair["selected_term"],
            second_pair["selected_term"],
        )

    # =====================================================
    # TEST 15 - AGGREGATION DECISION PROTECTION
    # =====================================================

    def test_aggregation_preserves_master_decision(self):

        mapping_result = self.make_mapping_result([
            self.make_fact()
        ])

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        direct_result = self.engine.master_engine.infer(
            facts=adaptation["facts"],
        )

        integration_result = self.engine.infer(
            mapping_result
        )

        aggregated_result = integration_result["inference"]

        self.assertEqual(
            direct_result["status"],
            aggregated_result["status"],
        )

        self.assertEqual(
            len(direct_result["results"]),
            len(aggregated_result["results"]),
        )

        for direct_pair, aggregated_pair in zip(
            direct_result["results"],
            aggregated_result["results"],
        ):

            self.assertEqual(
                direct_pair["ego_id"],
                aggregated_pair["ego_id"],
            )

            self.assertEqual(
                direct_pair["target_id"],
                aggregated_pair["target_id"],
            )

            self.assertEqual(
                direct_pair["status"],
                aggregated_pair["status"],
            )

            self.assertEqual(
                direct_pair["selected_term"],
                aggregated_pair["selected_term"],
            )

    # =====================================================
    # TEST 16 - AGGREGATION METADATA
    # =====================================================

    def test_aggregation_metadata(self):

        result = self.engine.infer(
            self.make_mapping_result([
                self.make_fact()
            ])
        )

        metadata = result["inference"].get(
            "evidence_aggregation"
        )

        self.assertIsInstance(metadata, dict)

        self.assertEqual(
            metadata.get("status"),
            "COMPLETED",
        )

        self.assertEqual(
            metadata.get("decision_protection"),
            "MASTER_DATA_AUTHORITATIVE",
        )

        self.assertEqual(
            result["provenance"]["evidence_aggregation_status"],
            "COMPLETED",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
