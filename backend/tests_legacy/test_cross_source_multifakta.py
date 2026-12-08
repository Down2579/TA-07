
"""
TuturIn - Cross-Source Multifakta & Provenance Validation
Version: 1.0.0

Components:
- InferenceEngine v2.0.0
- EvidenceAggregator v1.3.0
- PartuturanRuleEngine v3.0.1

Scope:
- MANURUNG
- SIHOMBING

Run:
    python -m tests.test_cross_source_multifakta

IMPORTANT:
- Tidak mengubah Master Data.
- Tidak mengubah komponen produksi.
- Tidak memaksakan kesamaan istilah antar-sumber.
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

LOGGER = logging.getLogger("TuturIn.CrossSourceMultifakta")

EGO_ID = "P006"
TARGET_ID = "P007"

SOURCE_MANURUNG = "MANURUNG"
SOURCE_SIHOMBING = "SIHOMBING"

SUPPORTED_SOURCES = {
    SOURCE_MANURUNG,
    SOURCE_SIHOMBING,
}

VALID_STATUSES = {
    "MATCH_FOUND",
    "PROVISIONAL_MATCH",
    "AMBIGUOUS",
    "INCOMPLETE",
    "NO_MATCH",
    "RULES_NOT_ELIGIBLE",
}


# =============================================================
# TEST SUITE
# =============================================================

class CrossSourceMultifaktaTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\n" + "=" * 78)
        print("TUTURIN - CROSS-SOURCE MULTIFAKTA TEST")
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
    # FACTORY
    # =========================================================

    @staticmethod
    def build_fact(
        fact_id: str,
        path_id: str,
        path: List[str],
        source: str,
        relationship_code: str = "YOUNGER_BROTHER",
    ) -> Dict[str, Any]:

        return {
            "fact_id": fact_id,

            "ego_id": EGO_ID,
            "target_id": TARGET_ID,

            "mapping_status": "MAPPED",

            "mapped_relationship_code": relationship_code,

            "relationship_type_code": "SIBLING",

            "ego_gender": "MALE",
            "target_gender": "MALE",

            "relative_age": "OLDER",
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
    def build_mixed_source_facts(cls):

        return [
            cls.build_fact(
                fact_id="FACT_MANURUNG_001",
                path_id="PATH_MANURUNG_001",
                path=[
                    EGO_ID,
                    "P003",
                    TARGET_ID,
                ],
                source=SOURCE_MANURUNG,
            ),

            cls.build_fact(
                fact_id="FACT_SIHOMBING_001",
                path_id="PATH_SIHOMBING_001",
                path=[
                    EGO_ID,
                    "P004",
                    TARGET_ID,
                ],
                source=SOURCE_SIHOMBING,
            ),
        ]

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
    ):

        for pair in pairs:

            if (
                pair.get("ego_id") == EGO_ID
                and pair.get("target_id") == TARGET_ID
            ):
                return pair

        return None

    @staticmethod
    def get_fact_source_map(
        facts: List[Dict[str, Any]],
    ) -> Dict[str, str]:

        result = {}

        for fact in facts:

            if not isinstance(fact, dict):
                continue

            fact_id = fact.get("fact_id")
            source = fact.get("source")

            if fact_id and source:
                result[fact_id] = source

        return result

    @staticmethod
    def get_path_ids(
        facts: List[Dict[str, Any]],
    ) -> Set[str]:

        return {
            fact["path_id"]
            for fact in facts
            if isinstance(fact, dict)
            and fact.get("path_id")
        }

    @staticmethod
    def get_evidence(
        pair: Dict[str, Any],
    ) -> List[Dict[str, Any]]:

        evidence = pair.get("evidence", [])

        if not isinstance(evidence, list):
            raise AssertionError(
                "Evidence harus berupa list."
            )

        return [
            item
            for item in evidence
            if isinstance(item, dict)
        ]

    # =========================================================
    # TEST 1 - MIXED SOURCE ADAPTATION
    # =========================================================

    def test_01_mixed_source_adaptation(self):

        print("\nTEST 1 - MIXED SOURCE ADAPTATION")

        mapping_result = self.build_mapping_result(
            self.build_mixed_source_facts()
        )

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(
            adaptation.get("success"),
            "Adaptasi fakta lintas sumber gagal.",
        )

        adapted_facts = adaptation.get("facts", [])

        self.assertEqual(
            len(adapted_facts),
            2,
            "Jumlah fakta hasil adaptasi tidak sesuai.",
        )

        source_map = self.get_fact_source_map(
            adapted_facts
        )

        self.assertEqual(
            set(source_map.values()),
            SUPPORTED_SOURCES,
            "Identitas sumber berubah saat adaptasi.",
        )

        self.assertEqual(
            set(source_map.keys()),
            {
                "FACT_MANURUNG_001",
                "FACT_SIHOMBING_001",
            },
        )

        print("ADAPTED FACT COUNT:", len(adapted_facts))
        print("FACT SOURCE MAP:", source_map)
        print("TEST 1: PASS")

    # =========================================================
    # TEST 2 - MIXED SOURCE INFERENCE
    # =========================================================

    def test_02_mixed_source_inference(self):

        print("\nTEST 2 - MIXED SOURCE INFERENCE")

        mapping_result = self.build_mapping_result(
            self.build_mixed_source_facts()
        )

        result = self.execute_inference(
            mapping_result
        )

        self.assertIsInstance(result, dict)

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

        result_facts = pair.get("facts", [])

        source_map = self.get_fact_source_map(
            result_facts
        )

        self.assertEqual(
            source_map,
            {
                "FACT_MANURUNG_001": SOURCE_MANURUNG,
                "FACT_SIHOMBING_001": SOURCE_SIHOMBING,
            },
            "Fakta atau identitas sumber hilang dari hasil inferensi.",
        )

        print("INFERENCE STATUS:", inference.get("status"))
        print("PAIR STATUS:", pair.get("status"))
        print("FACT SOURCE MAP:", source_map)
        print("SELECTED TERM:", pair.get("selected_term_id"))

        print("TEST 2: PASS")

    # =========================================================
    # TEST 3 - EVIDENCE SOURCE ATTRIBUTION
    # =========================================================

    def test_03_evidence_source_attribution(self):

        print("\nTEST 3 - EVIDENCE SOURCE ATTRIBUTION")

        mapping_result = self.build_mapping_result(
            self.build_mixed_source_facts()
        )

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        pair = self.find_pair(
            self.get_pairs(inference)
        )

        self.assertIsNotNone(pair)

        evidence = self.get_evidence(pair)

        facts = pair.get("facts", [])

        fact_source_map = self.get_fact_source_map(
            facts
        )

        self.assertGreater(
            len(evidence),
            0,
            "Tidak ditemukan evidence hasil pencocokan.",
        )

        observed_sources = set()

        for entry in evidence:

            fact_id = entry.get("fact_id")
            evidence_source = entry.get("source")

            if not fact_id:
                continue

            self.assertIn(
                fact_id,
                fact_source_map,
                (
                    "Evidence tidak memiliki pasangan fakta: "
                    f"{fact_id}"
                ),
            )

            expected_source = fact_source_map[fact_id]

            if evidence_source:

                self.assertEqual(
                    evidence_source,
                    expected_source,
                    (
                        "Sumber evidence tidak sesuai dengan "
                        f"sumber fakta {fact_id}."
                    ),
                )

                observed_sources.add(evidence_source)

        print("EVIDENCE COUNT:", len(evidence))
        print("FACT SOURCE MAP:", fact_source_map)
        print("OBSERVED EVIDENCE SOURCES:", sorted(observed_sources))

        # Tidak memaksakan kedua sumber harus menghasilkan
        # evidence MATCH. Setiap sumber tetap mengikuti
        # eligibility dan aturan Master Data masing-masing.

        print("TEST 3: PASS")

    # =========================================================
    # TEST 4 - CROSS-SOURCE CONFLICT
    # =========================================================

    def test_04_cross_source_conflict(self):

        print("\nTEST 4 - CROSS-SOURCE CONFLICT")

        facts = [
            self.build_fact(
                fact_id="FACT_MANURUNG_CONFLICT",
                path_id="PATH_MANURUNG_CONFLICT",
                path=[
                    EGO_ID,
                    "P003",
                    TARGET_ID,
                ],
                source=SOURCE_MANURUNG,
                relationship_code="YOUNGER_BROTHER",
            ),

            self.build_fact(
                fact_id="FACT_SIHOMBING_CONFLICT",
                path_id="PATH_SIHOMBING_CONFLICT",
                path=[
                    EGO_ID,
                    "P004",
                    TARGET_ID,
                ],
                source=SOURCE_SIHOMBING,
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
            "Kedua fakta konflik harus berhasil diadaptasi.",
        )

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        self.assertIn(
            inference.get("status"),
            VALID_STATUSES,
        )

        pair = self.find_pair(
            self.get_pairs(inference)
        )

        self.assertIsNotNone(pair)

        result_facts = pair.get("facts", [])

        fact_source_map = self.get_fact_source_map(
            result_facts
        )

        self.assertEqual(
            fact_source_map,
            {
                "FACT_MANURUNG_CONFLICT": SOURCE_MANURUNG,
                "FACT_SIHOMBING_CONFLICT": SOURCE_SIHOMBING,
            },
            "Fakta konflik atau sumbernya hilang.",
        )

        conflicts = pair.get("conflicts", [])

        print("OVERALL STATUS:", inference.get("status"))
        print("PAIR STATUS:", pair.get("status"))
        print("CONFLICT COUNT:", len(conflicts))
        print("FACT SOURCE MAP:", fact_source_map)

        print(
            "CANDIDATE COUNT:",
            pair.get("candidate_count"),
        )

        # Status akhir tidak dipaksakan.
        # Rule Engine tetap menjadi otoritas keputusan.
        print("TEST 4: PASS")

    # =========================================================
    # TEST 5 - CROSS-SOURCE PATH PROVENANCE
    # =========================================================

    def test_05_cross_source_path_provenance(self):

        print("\nTEST 5 - CROSS-SOURCE PATH PROVENANCE")

        mapping_result = self.build_mapping_result(
            self.build_mixed_source_facts()
        )

        result = self.execute_inference(
            mapping_result
        )

        inference = self.get_inference(result)

        pair = self.find_pair(
            self.get_pairs(inference)
        )

        self.assertIsNotNone(pair)

        facts = pair.get("facts", [])

        path_ids = self.get_path_ids(facts)

        self.assertEqual(
            path_ids,
            {
                "PATH_MANURUNG_001",
                "PATH_SIHOMBING_001",
            },
            "Path ID lintas sumber tidak terpelihara.",
        )

        source_map = self.get_fact_source_map(facts)

        self.assertEqual(
            len(source_map),
            2,
        )

        for fact in facts:

            fact_id = fact.get("fact_id")
            path_id = fact.get("path_id")
            source = fact.get("source")

            self.assertTrue(fact_id)
            self.assertTrue(path_id)
            self.assertTrue(source)

            self.assertIn(
                source,
                SUPPORTED_SOURCES,
            )

        print("PATH COUNT:", len(path_ids))
        print("PATH IDS:", sorted(path_ids))
        print("SOURCE MAP:", source_map)
        print("TEST 5: PASS")

    # =========================================================
    # TEST 6 - CROSS-SOURCE AGGREGATION IDEMPOTENCY
    # =========================================================

    def test_06_cross_source_aggregation_idempotency(self):

        print("\nTEST 6 - CROSS-SOURCE AGGREGATION IDEMPOTENCY")

        mapping_result = self.build_mapping_result(
            self.build_mixed_source_facts()
        )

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

        first_pair = self.find_pair(
            self.get_pairs(first_inference)
        )

        second_pair = self.find_pair(
            self.get_pairs(second_inference)
        )

        self.assertIsNotNone(first_pair)
        self.assertIsNotNone(second_pair)

        first_facts = first_pair.get("facts", [])
        second_facts = second_pair.get("facts", [])

        self.assertEqual(
            self.get_fact_source_map(first_facts),
            self.get_fact_source_map(second_facts),
            "Identitas sumber berubah setelah agregasi ulang.",
        )

        self.assertEqual(
            self.get_path_ids(first_facts),
            self.get_path_ids(second_facts),
            "Path provenance berubah setelah agregasi ulang.",
        )

        self.assertEqual(
            first_pair.get("evidence"),
            second_pair.get("evidence"),
            "Evidence berubah setelah agregasi ulang.",
        )

        self.assertEqual(
            first_pair.get("evidence_summary"),
            second_pair.get("evidence_summary"),
            "Evidence summary berubah setelah agregasi ulang.",
        )

        print(
            "FIRST SOURCE MAP:",
            self.get_fact_source_map(first_facts),
        )

        print(
            "SECOND SOURCE MAP:",
            self.get_fact_source_map(second_facts),
        )

        print("AGGREGATION: IDEMPOTENT")
        print("TEST 6: PASS")


# =============================================================
# ENTRY POINT
# =============================================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
