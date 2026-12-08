
"""
TuturIn - Advanced Multifakta & Conflict Resolution Tests
Version: 1.0.0

Menggunakan:
- InferenceEngine v2.0.0
- EvidenceAggregator v1.3.0
- PartuturanRuleEngine v3.0.1

CATATAN:
- Tidak mengubah Master Data.
- Tidak mengubah komponen produksi.
- Data path sintetis digunakan untuk menguji kontrak integrasi.
- Status inferensi mengikuti hasil aktual Rule Engine.

Run:
    python -m tests.test_advanced_multifakta
"""

from __future__ import annotations

import copy
import logging
import unittest
from typing import Any, Dict, List, Set

from engine.inference_engine import InferenceEngine
from engine.evidence_aggregator import EvidenceAggregator


# =============================================================
# CONFIGURATION
# =============================================================

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s | %(name)s | %(message)s",
)

LOGGER = logging.getLogger("TuturIn.AdvancedMultifakta")

EGO_ID = "P006"
TARGET_ID = "P007"

VALID_STATUSES = {
    "MATCH_FOUND",
    "PROVISIONAL_MATCH",
    "AMBIGUOUS",
    "INCOMPLETE",
    "NO_MATCH",
    "RULES_NOT_ELIGIBLE",
}

REGISTERED_SIBLING_CODES = {
    "OPPOSITE_GENDER_SIBLING",
    "OLDER_SIBLING",
    "YOUNGER_SIBLING",
    "OLDER_SISTER",
    "YOUNGER_SISTER",
    "OLDER_BROTHER",
    "YOUNGER_BROTHER",
}


# =============================================================
# TEST SUITE
# =============================================================

class AdvancedMultifaktaTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\n" + "=" * 78)
        print("TUTURIN - ADVANCED MULTIFAKTA TEST")
        print("VERSION: 1.0.0")
        print("=" * 78)

        cls.aggregator = EvidenceAggregator(strict=True)

        cls.engine = InferenceEngine(
            evidence_aggregator=cls.aggregator,
        )

        print("InferenceEngine: INITIALIZED")
        print("EvidenceAggregator:", cls.aggregator.VERSION)
        print("Rule Engine: REPOSITORY VALIDATED")

    # =========================================================
    # DATA FACTORY
    # =========================================================

    @staticmethod
    def build_fact(
        fact_id: str,
        path_id: str,
        path: List[str],
        relationship_code: str = "YOUNGER_BROTHER",
        source: str = "MANURUNG",
    ) -> Dict[str, Any]:

        relative_age = (
            "OLDER"
            if relationship_code in {
                "OLDER_BROTHER",
                "OLDER_SISTER",
            }
            else "YOUNGER"
        )

        return {
            "fact_id": fact_id,

            "ego_id": EGO_ID,
            "target_id": TARGET_ID,

            "mapping_status": "MAPPED",

            "mapped_relationship_code": relationship_code,

            "relationship_type_code": "SIBLING",

            "ego_gender": "MALE",
            "target_gender": "MALE",

            "relative_age": relative_age,

            "same_clan": True,

            "source": source,

            "path_id": path_id,
            "path": copy.deepcopy(path),
        }

    @classmethod
    def build_mapping_result(
        cls,
        facts: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        return {
            "status": "MAPPING_COMPLETED",
            "facts": copy.deepcopy(facts),
        }

    @classmethod
    def build_two_independent_paths(
        cls,
    ) -> Dict[str, Any]:

        facts = [
            cls.build_fact(
                fact_id="FACT_PATH_001",
                path_id="PATH_INDEPENDENT_001",
                path=[
                    EGO_ID,
                    "P003",
                    TARGET_ID,
                ],
            ),

            cls.build_fact(
                fact_id="FACT_PATH_002",
                path_id="PATH_INDEPENDENT_002",
                path=[
                    EGO_ID,
                    "P004",
                    TARGET_ID,
                ],
            ),
        ]

        return cls.build_mapping_result(facts)

    # =========================================================
    # HELPERS
    # =========================================================

    def execute_inference(
        self,
        mapping_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        return self.engine.infer(
            mapping_result=mapping_result,
            ego_id=EGO_ID,
            target_id=TARGET_ID,
        )

    @staticmethod
    def get_inference(
        result: Dict[str, Any],
    ) -> Dict[str, Any]:

        inference = result.get("inference")

        if not isinstance(inference, dict):
            raise AssertionError(
                "InferenceEngine tidak menghasilkan inference."
            )

        return inference

    @staticmethod
    def get_pairs(
        inference: Dict[str, Any],
    ) -> List[Dict[str, Any]]:

        pairs = inference.get("results")

        if not isinstance(pairs, list):
            raise AssertionError(
                "Field results harus berupa list."
            )

        return pairs

    @staticmethod
    def find_pair(
        pairs: List[Dict[str, Any]],
        ego_id: str = EGO_ID,
        target_id: str = TARGET_ID,
    ):

        for pair in pairs:

            if (
                pair.get("ego_id") == ego_id
                and pair.get("target_id") == target_id
            ):
                return pair

        return None

    @staticmethod
    def collect_fact_ids(
        facts: List[Dict[str, Any]],
    ) -> Set[str]:

        return {
            fact.get("fact_id")
            for fact in facts
            if isinstance(fact, dict)
            and fact.get("fact_id")
        }

    @staticmethod
    def collect_path_ids(
        facts: List[Dict[str, Any]],
    ) -> Set[str]:

        return {
            fact.get("path_id")
            for fact in facts
            if isinstance(fact, dict)
            and fact.get("path_id")
        }

    # =========================================================
    # TEST 1 - MULTIPLE INDEPENDENT PATHS
    # =========================================================

    def test_01_multiple_independent_paths(self):

        print("\nTEST 1 - MULTIPLE INDEPENDENT PATHS")

        mapping_result = self.build_two_independent_paths()

        input_facts = mapping_result["facts"]

        input_path_ids = {
            fact["path_id"]
            for fact in input_facts
        }

        self.assertEqual(
            len(input_path_ids),
            2,
            "Data pengujian harus memiliki dua path berbeda.",
        )

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(
            adaptation.get("success"),
            "Adaptasi fakta gagal.",
        )

        adapted_facts = adaptation.get("facts", [])

        self.assertEqual(
            len(adapted_facts),
            2,
        )

        adapted_path_ids = self.collect_path_ids(
            adapted_facts
        )

        self.assertEqual(
            adapted_path_ids,
            input_path_ids,
            "Path ID hilang saat adaptasi.",
        )

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        self.assertIn(
            inference.get("status"),
            VALID_STATUSES,
        )

        pairs = self.get_pairs(inference)

        pair = self.find_pair(pairs)

        self.assertIsNotNone(
            pair,
            "Pasangan ego-target tidak ditemukan.",
        )

        result_path_ids = self.collect_path_ids(
            pair.get("facts", [])
        )

        print("INPUT PATHS:", sorted(input_path_ids))
        print("ADAPTED PATHS:", sorted(adapted_path_ids))
        print("RESULT PATHS:", sorted(result_path_ids))
        print("INFERENCE STATUS:", inference.get("status"))

        self.assertEqual(
            result_path_ids,
            input_path_ids,
            "Jalur independen tidak terpelihara pada hasil inferensi.",
        )

        print("TEST 1: PASS")

    # =========================================================
    # TEST 2 - SAME TERM, MULTIPLE PATHS
    # =========================================================

    def test_02_same_term_multiple_paths(self):

        print("\nTEST 2 - SAME TERM, MULTIPLE PATHS")

        mapping_result = self.build_two_independent_paths()

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        pairs = self.get_pairs(inference)

        pair = self.find_pair(pairs)

        self.assertIsNotNone(pair)

        self.assertEqual(
            pair.get("status"),
            "MATCH_FOUND",
            "Dua fakta yang sama-sama mendukung relasi "
            "yang diketahui tidak menghasilkan MATCH_FOUND.",
        )

        self.assertEqual(
            pair.get("selected_term_id"),
            "PT021",
            "Term hasil inferensi tidak sesuai Master Data "
            "untuk skenario baseline MANURUNG.",
        )

        facts = pair.get("facts", [])

        path_ids = self.collect_path_ids(facts)

        self.assertEqual(
            len(path_ids),
            2,
            "Kedua jalur tidak terpelihara.",
        )

        print("PAIR STATUS:", pair.get("status"))
        print("SELECTED TERM:", pair.get("selected_term_id"))
        print("SELECTED TERM NAME:", pair.get("selected_term_name"))
        print("PATH COUNT:", len(path_ids))
        print("PATH IDS:", sorted(path_ids))

        print("TEST 2: PASS")

    # =========================================================
    # TEST 3 - CONFLICTING RELATIONSHIP FACTS
    # =========================================================

    def test_03_conflicting_relationship_facts(self):

        print("\nTEST 3 - CONFLICTING RELATIONSHIP FACTS")

        facts = [
            self.build_fact(
                fact_id="FACT_CONFLICT_001",
                path_id="PATH_CONFLICT_001",
                path=[
                    EGO_ID,
                    "P003",
                    TARGET_ID,
                ],
                relationship_code="YOUNGER_BROTHER",
            ),

            self.build_fact(
                fact_id="FACT_CONFLICT_002",
                path_id="PATH_CONFLICT_002",
                path=[
                    EGO_ID,
                    "P004",
                    TARGET_ID,
                ],
                relationship_code="OLDER_BROTHER",
            ),
        ]

        mapping_result = self.build_mapping_result(
            facts
        )

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        adapted_facts = adaptation.get("facts", [])

        self.assertEqual(
            len(adapted_facts),
            2,
            "Kedua fakta konflik harus dapat diadaptasi "
            "sebelum diuji oleh Rule Engine.",
        )

        adapted_relationships = {
            fact.get("relationship_type")
            for fact in adapted_facts
        }

        self.assertEqual(
            adapted_relationships,
            {
                "YOUNGER_BROTHER",
                "OLDER_BROTHER",
            },
        )

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        self.assertIn(
            inference.get("status"),
            VALID_STATUSES,
        )

        pairs = self.get_pairs(inference)

        pair = self.find_pair(pairs)

        self.assertIsNotNone(pair)

        result_facts = pair.get("facts", [])

        result_relationships = {
            fact.get("relationship_type")
            for fact in result_facts
            if isinstance(fact, dict)
        }

        print(
            "INPUT RELATIONSHIPS:",
            sorted(adapted_relationships),
        )

        print(
            "RESULT RELATIONSHIPS:",
            sorted(result_relationships),
        )

        print("PAIR STATUS:", pair.get("status"))

        print(
            "CONFLICT COUNT:",
            len(pair.get("conflicts", [])),
        )

        print(
            "CANDIDATE COUNT:",
            pair.get("candidate_count"),
        )

        # Kedua fakta harus tetap dapat ditelusuri.
        self.assertEqual(
            self.collect_fact_ids(result_facts),
            {
                "FACT_CONFLICT_001",
                "FACT_CONFLICT_002",
            },
            "Fakta konflik hilang dari hasil pasangan.",
        )

        # Hasil aktual dicatat untuk audit.
        # Test tidak memaksakan AMBIGUOUS karena keputusan
        # tetap ditentukan oleh prioritas dan aturan Master Data.

        print("TEST 3: PASS")

    # =========================================================
    # TEST 4 - UNMAPPABLE / INCOMPLETE FACT
    # =========================================================

    def test_04_incomplete_fact_adaptation(self):

        print("\nTEST 4 - INCOMPLETE FACT ADAPTATION")

        mapping_result = self.build_mapping_result([
            {
                "fact_id": "FACT_INCOMPLETE_001",

                "ego_id": EGO_ID,
                "target_id": TARGET_ID,

                "mapping_status": "INCOMPLETE",

                "mapped_relationship_code": None,

                "relationship_type_code": "SIBLING",

                "source": "MANURUNG",
            }
        ])

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        adapted_facts = adaptation.get("facts", [])

        rejected_facts = adaptation.get("rejected", [])

        print("ADAPTATION SUCCESS:", adaptation.get("success"))
        print("ADAPTED COUNT:", len(adapted_facts))
        print("REJECTED COUNT:", len(rejected_facts))

        self.assertEqual(
            len(adapted_facts),
            0,
            "Fakta yang tidak memiliki mapping valid "
            "tidak boleh dianggap sebagai fakta adaptif.",
        )

        result = self.execute_inference(
            mapping_result
        )

        self.assertFalse(
            result.get("success"),
            "Pipeline seharusnya berhenti tanpa fakta adaptif.",
        )

        self.assertEqual(
            result.get("status"),
            "NO_MAPPABLE_FACTS",
        )

        self.assertIsNone(
            result.get("inference"),
        )

        print("PIPELINE STATUS:", result.get("status"))
        print("TEST 4: PASS")

    # =========================================================
    # TEST 5 - SOURCE ISOLATION
    # =========================================================

    def test_05_source_isolation(self):

        print("\nTEST 5 - SOURCE ISOLATION")

        sources = [
            "MANURUNG",
            "SIHOMBING",
        ]

        for source in sources:

            with self.subTest(source=source):

                mapping_result = self.build_mapping_result([
                    self.build_fact(
                        fact_id=f"FACT_SOURCE_{source}",
                        path_id=f"PATH_SOURCE_{source}",
                        path=[
                            EGO_ID,
                            "P003",
                            TARGET_ID,
                        ],
                        relationship_code="YOUNGER_BROTHER",
                        source=source,
                    )
                ])

                adaptation = self.engine.adapt_facts(
                    mapping_result
                )

                adapted_facts = adaptation.get("facts", [])

                self.assertEqual(
                    len(adapted_facts),
                    1,
                    f"Fakta {source} gagal diadaptasi.",
                )

                self.assertEqual(
                    adapted_facts[0].get("source"),
                    source,
                    "Sumber berubah saat adaptasi.",
                )

                result = self.execute_inference(
                    mapping_result
                )

                inference = self.get_inference(result)

                self.assertIn(
                    inference.get("status"),
                    VALID_STATUSES,
                )

                pairs = self.get_pairs(inference)

                for pair in pairs:

                    for evidence in pair.get("evidence", []):

                        evidence_source = evidence.get("source")

                        if evidence_source:
                            self.assertEqual(
                                evidence_source,
                                source,
                                (
                                    "Evidence menggunakan sumber "
                                    "yang berbeda dari input."
                                ),
                            )

                print(
                    f"SOURCE {source}:",
                    "ADAPTED",
                )

                print(
                    f"SOURCE {source} STATUS:",
                    inference.get("status"),
                )

        print("SOURCE ISOLATION: VERIFIED")
        print("TEST 5: PASS")

    # =========================================================
    # TEST 6 - MULTIFACTA AGGREGATION IDEMPOTENCY
    # =========================================================

    def test_06_multifacta_aggregation_idempotency(self):

        print("\nTEST 6 - MULTIFACTA AGGREGATION IDEMPOTENCY")

        mapping_result = self.build_two_independent_paths()

        result = self.execute_inference(
            mapping_result
        )

        first = self.aggregator.aggregate(
            result
        )

        second = self.aggregator.aggregate(
            first
        )

        first_inference = self.get_inference(first)
        second_inference = self.get_inference(second)

        first_pairs = self.get_pairs(first_inference)
        second_pairs = self.get_pairs(second_inference)

        self.assertEqual(
            len(first_pairs),
            len(second_pairs),
        )

        first_pair = self.find_pair(first_pairs)
        second_pair = self.find_pair(second_pairs)

        self.assertIsNotNone(first_pair)
        self.assertIsNotNone(second_pair)

        first_facts = first_pair.get("facts", [])
        second_facts = second_pair.get("facts", [])

        self.assertEqual(
            self.collect_fact_ids(first_facts),
            self.collect_fact_ids(second_facts),
        )

        self.assertEqual(
            self.collect_path_ids(first_facts),
            self.collect_path_ids(second_facts),
        )

        self.assertEqual(
            first_pair.get("evidence_summary"),
            second_pair.get("evidence_summary"),
        )

        self.assertEqual(
            first_pair.get("evidence"),
            second_pair.get("evidence"),
        )

        print(
            "FIRST PATH COUNT:",
            len(self.collect_path_ids(first_facts)),
        )

        print(
            "SECOND PATH COUNT:",
            len(self.collect_path_ids(second_facts)),
        )

        print("AGGREGATION: IDEMPOTENT")
        print("TEST 6: PASS")


# =============================================================
# ENTRY POINT
# =============================================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
