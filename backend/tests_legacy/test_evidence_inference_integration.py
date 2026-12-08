
"""
TuturIn - Evidence & Inference Integration Test
Version: 1.0.0

Integration tests:
- InferenceEngine
- EvidenceAggregator
- PartuturanRuleEngine v3.0.1

Run:
    python -m tests.test_evidence_inference_integration
"""

from __future__ import annotations

import copy
import logging
import unittest
from typing import Any, Dict, List

from engine.inference_engine import InferenceEngine
from engine.evidence_aggregator import EvidenceAggregator


# =============================================================
# CONFIGURATION
# =============================================================

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s | %(name)s | %(message)s",
)

LOGGER = logging.getLogger("TuturIn.EvidenceInferenceIntegration")

BASELINE_EGO = "P006"
BASELINE_TARGET = "P007"

SUPPORTED_STATUSES = {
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

class EvidenceInferenceIntegrationTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\n" + "=" * 75)
        print("TUTURIN - EVIDENCE & INFERENCE INTEGRATION TEST")
        print("VERSION: 1.0.0")
        print("=" * 75)

        cls.aggregator = EvidenceAggregator(strict=True)

        # Menggunakan Rule Engine dan konfigurasi produksi.
        cls.engine = InferenceEngine(
            evidence_aggregator=cls.aggregator,
        )

        print("InferenceEngine: INITIALIZED")
        print("EvidenceAggregator:", cls.aggregator.VERSION)
        print("Rule Engine: REPOSITORY VALIDATED")

    # =========================================================
    # TEST DATA
    # =========================================================

    @staticmethod
    def build_mapping_result() -> Dict[str, Any]:
        """
        Membuat input dengan kontrak Mapper yang sudah dipetakan.

        P006 dan P007:
        - Relasi saudara.
        - Keduanya laki-laki.
        - Ego lebih tua daripada target.

        Dua fakta menggunakan satu jalur keluarga yang sama.
        Ini menguji agregasi multifakta, bukan mengklaim terdapat
        dua jalur Neo4j independen.
        """

        common_data = {
            "ego_id": BASELINE_EGO,
            "target_id": BASELINE_TARGET,

            "mapping_status": "MAPPED",

            "mapped_relationship_code": "YOUNGER_BROTHER",

            "relationship_type_code": "SIBLING",

            "ego_gender": "MALE",
            "target_gender": "MALE",

            "relative_age": "OLDER",
            "same_clan": True,

            "source": "MANURUNG",

            "path_id": "PATH_P006_P007",

            "path": [
                "P006",
                "P003",
                "P007",
            ],
        }

        fact_1 = {
            **copy.deepcopy(common_data),
            "fact_id": "FACT_TEST_001",
        }

        fact_2 = {
            **copy.deepcopy(common_data),
            "fact_id": "FACT_TEST_002",
        }

        return {
            "status": "MAPPING_COMPLETED",
            "facts": [
                fact_1,
                fact_2,
            ],
        }

    @staticmethod
    def build_unmapped_result() -> Dict[str, Any]:

        return {
            "status": "MAPPING_COMPLETED",
            "facts": [
                {
                    "fact_id": "FACT_UNMAPPED_001",

                    "ego_id": BASELINE_EGO,
                    "target_id": BASELINE_TARGET,

                    "mapping_status": "UNMAPPED",

                    "mapped_relationship_code": None,

                    "relationship_type_code": "UNSUPPORTED",

                    "source": "MANURUNG",
                }
            ],
        }

    # =========================================================
    # HELPERS
    # =========================================================

    def execute_inference(self) -> Dict[str, Any]:

        mapping_result = self.build_mapping_result()

        return self.engine.infer(
            mapping_result=mapping_result,
            ego_id=BASELINE_EGO,
            target_id=BASELINE_TARGET,
        )

    @staticmethod
    def get_inference_result(
        result: Dict[str, Any],
    ) -> Dict[str, Any]:

        inference = result.get("inference")

        if not isinstance(inference, dict):
            raise AssertionError(
                "InferenceEngine tidak menghasilkan "
                "dictionary pada field inference."
            )

        return inference

    @staticmethod
    def get_pairs(
        inference: Dict[str, Any],
    ) -> List[Dict[str, Any]]:

        pairs = inference.get("results")

        if not isinstance(pairs, list):
            raise AssertionError(
                "Rule Engine result harus memiliki list results."
            )

        return pairs

    @staticmethod
    def get_authoritative_snapshot(
        inference: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Mengambil keputusan otoritatif untuk dibandingkan
        sebelum dan sesudah agregasi.
        """

        snapshot = []

        for pair in inference.get("results", []):

            candidates = pair.get("candidates", [])

            candidate_ids = []

            if isinstance(candidates, list):

                for candidate in candidates:

                    if isinstance(candidate, dict):

                        candidate_ids.append(
                            candidate.get("term_id")
                        )

            snapshot.append({
                "ego_id": pair.get("ego_id"),
                "target_id": pair.get("target_id"),

                "status": pair.get("status"),

                "selected_term": pair.get("selected_term"),

                "selected_term_id": pair.get(
                    "selected_term_id"
                ),

                "selected_term_name": pair.get(
                    "selected_term_name"
                ),

                "candidate_ids": candidate_ids,

                "conflicts": copy.deepcopy(
                    pair.get("conflicts", [])
                ),
            })

        return snapshot

    # =========================================================
    # TEST 1 - ACTUAL INFERENCE
    # =========================================================

    def test_01_actual_rule_engine_inference(self):

        print("\nTEST 1 - ACTUAL RULE ENGINE INFERENCE")

        result = self.execute_inference()

        self.assertIsInstance(result, dict)

        self.assertIn("success", result)

        self.assertIn("status", result)

        self.assertIn("adaptation", result)

        self.assertIn("inference", result)

        self.assertIn("provenance", result)

        inference = self.get_inference_result(result)

        self.assertIn(
            inference.get("status"),
            SUPPORTED_STATUSES,
            (
                "Unexpected Rule Engine status: "
                f"{inference.get('status')}"
            ),
        )

        pairs = self.get_pairs(inference)

        self.assertGreater(
            len(pairs),
            0,
            "Inference tidak menghasilkan pasangan."
        )

        self.assertEqual(
            result["status"],
            inference["status"],
            "Status wrapper berbeda dari keputusan Rule Engine."
        )

        print("PIPELINE STATUS:", result["status"])
        print("INFERENCE STATUS:", inference["status"])
        print("PAIR COUNT:", len(pairs))

        for pair in pairs:

            print(
                "PAIR:",
                pair.get("ego_id"),
                "->",
                pair.get("target_id"),
            )

            print("PAIR STATUS:", pair.get("status"))

            print("SELECTED TERM:", pair.get("selected_term"))

            print(
                "SELECTED TERM ID:",
                pair.get("selected_term_id"),
            )

        print("TEST 1: PASS")

    # =========================================================
    # TEST 2 - MULTIPLE FACTS
    # =========================================================

    def test_02_multiple_fact_adaptation(self):

        print("\nTEST 2 - MULTIPLE FACT ADAPTATION")

        mapping_result = self.build_mapping_result()

        adaptation = self.engine.adapt_facts(
            mapping_result
        )

        self.assertIsInstance(adaptation, dict)

        self.assertTrue(
            adaptation.get("success"),
            "Fakta valid gagal diadaptasi."
        )

        adapted_facts = adaptation.get("facts", [])

        self.assertEqual(
            len(adapted_facts),
            2,
            "Jumlah fakta hasil adaptasi tidak sesuai."
        )

        fact_ids = [
            fact.get("fact_id")
            for fact in adapted_facts
        ]

        self.assertEqual(
            len(set(fact_ids)),
            2,
            "fact_id hasil adaptasi harus unik."
        )

        self.assertEqual(
            set(fact_ids),
            {
                "FACT_TEST_001",
                "FACT_TEST_002",
            },
        )

        for fact in adapted_facts:

            self.assertEqual(
                fact.get("ego_id"),
                BASELINE_EGO,
            )

            self.assertEqual(
                fact.get("target_id"),
                BASELINE_TARGET,
            )

            self.assertEqual(
                fact.get("relationship_type"),
                "YOUNGER_BROTHER",
                "Relationship type hasil adaptasi tidak sesuai."
            )

            self.assertEqual(
                fact.get("path_id"),
                "PATH_P006_P007",
            )

        print("INPUT FACTS:", len(mapping_result["facts"]))
        print("ADAPTED FACTS:", len(adapted_facts))
        print("FACT IDS:", fact_ids)

        print("TEST 2: PASS")

    # =========================================================
    # TEST 3 - DECISION PRESERVATION
    # =========================================================

    def test_03_authoritative_decision_preservation(self):

        print("\nTEST 3 - AUTHORITATIVE DECISION PRESERVATION")

        result = self.execute_inference()

        inference = self.get_inference_result(result)

        before = self.get_authoritative_snapshot(
            inference
        )

        self.assertGreater(
            len(before),
            0,
        )

        # Re-aggregation terhadap wrapper hasil aktual.
        aggregated = self.aggregator.aggregate(
            result
        )

        aggregated_inference = self.get_inference_result(
            aggregated
        )

        after = self.get_authoritative_snapshot(
            aggregated_inference
        )

        self.assertEqual(
            before,
            after,
            (
                "EvidenceAggregator mengubah keputusan "
                "otoritatif Rule Engine."
            ),
        )

        print("ORIGINAL DECISIONS:", len(before))
        print("AGGREGATED DECISIONS:", len(after))

        print("STATUS, TERM, CANDIDATES, CONFLICTS: PRESERVED")

        print("TEST 3: PASS")

    # =========================================================
    # TEST 4 - EVIDENCE PROVENANCE
    # =========================================================


    def test_04_evidence_provenance_preservation(self):

        print("\nTEST 4 - EVIDENCE PROVENANCE PRESERVATION")

        result = self.execute_inference()

        inference = self.get_inference_result(result)
        pairs = self.get_pairs(inference)

        self.assertGreater(len(pairs), 0)

        found_fact_ids = set()
        found_path_ids = set()
        found_rule_ids = set()

        for pair in pairs:

            evidence = pair.get("evidence", [])
            facts = pair.get("facts", [])

            self.assertIsInstance(
                evidence,
                list,
                "Evidence harus berupa list."
            )

            self.assertIsInstance(
                facts,
                list,
                "Facts harus berupa list."
            )

            # Bangun relasi fact_id -> path_id
            # berdasarkan fakta hasil adaptasi.
            fact_path_map = {}

            for fact in facts:

                if not isinstance(fact, dict):
                    continue

                fact_id = fact.get("fact_id")
                path_id = fact.get("path_id")

                if fact_id:
                    found_fact_ids.add(fact_id)

                    if path_id:
                        fact_path_map[fact_id] = path_id
                        found_path_ids.add(path_id)

            # Periksa evidence dan hubungkan dengan fakta.
            for entry in evidence:

                if not isinstance(entry, dict):
                    continue

                fact_id = entry.get("fact_id")
                rule_id = entry.get("rule_id")

                if fact_id:
                    self.assertIn(
                        fact_id,
                        fact_path_map,
                        (
                            "Evidence tidak memiliki pasangan "
                            f"fakta: {fact_id}"
                        ),
                    )

                if rule_id:
                    found_rule_ids.add(rule_id)

        # Validasi keberadaan provenance.
        self.assertTrue(
            found_fact_ids,
            "Tidak ditemukan fact_id."
        )

        self.assertTrue(
            found_path_ids,
            "Tidak ditemukan path_id pada facts."
        )

        self.assertTrue(
            found_rule_ids,
            "Tidak ditemukan rule_id pada evidence."
        )

        # Pastikan kedua fakta terhubung dengan jalur.
        self.assertEqual(
            found_fact_ids,
            {
                "FACT_TEST_001",
                "FACT_TEST_002",
            },
        )

        self.assertEqual(
            found_path_ids,
            {
                "PATH_P006_P007",
            },
        )

        print("FACT IDS:", sorted(found_fact_ids))
        print("PATH IDS:", sorted(found_path_ids))
        print("RULE IDS:", sorted(found_rule_ids))

        print("PROVENANCE RELATIONSHIP: VERIFIED")
        print("TEST 4: PASS")

    # =========================================================
    # TEST 5 - IDEMPOTENCY
    # =========================================================

    def test_05_aggregation_idempotency(self):

        print("\nTEST 5 - AGGREGATION IDEMPOTENCY")

        result = self.execute_inference()

        first = self.aggregator.aggregate(
            result
        )

        second = self.aggregator.aggregate(
            first
        )

        first_inference = self.get_inference_result(
            first
        )

        second_inference = self.get_inference_result(
            second
        )

        self.assertEqual(
            self.get_authoritative_snapshot(first_inference),
            self.get_authoritative_snapshot(second_inference),
            "Keputusan berubah setelah agregasi berulang."
        )

        first_pairs = self.get_pairs(first_inference)
        second_pairs = self.get_pairs(second_inference)

        self.assertEqual(
            len(first_pairs),
            len(second_pairs),
        )

        for first_pair, second_pair in zip(
            first_pairs,
            second_pairs,
        ):

            self.assertEqual(
                first_pair.get("evidence_summary"),
                second_pair.get("evidence_summary"),
                "Evidence summary berubah setelah agregasi ulang."
            )

            self.assertEqual(
                first_pair.get("evidence_items", []),
                second_pair.get("evidence_items", []),
                "Evidence items terduplikasi setelah agregasi ulang."
            )

        self.assertEqual(
            first_inference.get("evidence_aggregation"),
            second_inference.get("evidence_aggregation"),
            "Metadata agregasi berubah setelah agregasi ulang."
        )

        print("FIRST AGGREGATION: COMPLETED")
        print("SECOND AGGREGATION: COMPLETED")
        print("DUPLICATE EVIDENCE: NOT DETECTED")

        print("TEST 5: PASS")

    # =========================================================
    # TEST 6 - INPUT IMMUTABILITY
    # =========================================================

    def test_06_input_immutability(self):

        print("\nTEST 6 - INPUT IMMUTABILITY")

        result = self.execute_inference()

        original = copy.deepcopy(result)

        self.aggregator.aggregate(
            result
        )

        self.assertEqual(
            result,
            original,
            (
                "EvidenceAggregator memodifikasi "
                "input asli."
            ),
        )

        print("ORIGINAL INPUT: UNCHANGED")
        print("TEST 6: PASS")

    # =========================================================
    # TEST 7 - NO MAPPABLE FACTS
    # =========================================================

    def test_07_no_mappable_facts(self):

        print("\nTEST 7 - NO MAPPABLE FACTS")

        result = self.engine.infer(
            mapping_result=self.build_unmapped_result(),
            ego_id=BASELINE_EGO,
            target_id=BASELINE_TARGET,
        )

        self.assertIsInstance(
            result,
            dict,
        )

        self.assertFalse(
            result.get("success"),
            "Pipeline seharusnya berhenti saat tidak ada fakta "
            "yang dapat diadaptasi."
        )

        self.assertEqual(
            result.get("status"),
            "NO_MAPPABLE_FACTS",
        )

        self.assertIsNone(
            result.get("inference"),
            "Rule Engine tidak boleh dijalankan tanpa fakta valid."
        )

        self.assertEqual(
            result.get("provenance", {}).get(
                "pipeline_status"
            ),
            "STOPPED_AT_ADAPTATION",
        )

        print("STATUS:", result.get("status"))
        print("PIPELINE:", result["provenance"]["pipeline_status"])

        print("TEST 7: PASS")

    # =========================================================
    # TEST 8 - WRAPPER STATUS CONSISTENCY
    # =========================================================

    def test_08_wrapper_status_consistency(self):

        print("\nTEST 8 - WRAPPER STATUS CONSISTENCY")

        result = self.execute_inference()

        inference = self.get_inference_result(result)

        self.assertEqual(
            result.get("status"),
            inference.get("status"),
            "Status wrapper tidak sama dengan status Rule Engine."
        )

        provenance = result.get("provenance", {})

        self.assertIsInstance(
            provenance,
            dict,
        )

        self.assertEqual(
            provenance.get("evidence_aggregation_status"),
            "COMPLETED",
            "Metadata agregasi tidak menunjukkan COMPLETED."
        )

        self.assertEqual(
            provenance.get("adapted_fact_count"),
            2,
        )

        self.assertEqual(
            provenance.get("inferred_pair_count"),
            len(inference.get("results", [])),
        )

        print("WRAPPER STATUS:", result.get("status"))
        print("RULE ENGINE STATUS:", inference.get("status"))
        print(
            "AGGREGATION STATUS:",
            provenance.get("evidence_aggregation_status"),
        )

        print("TEST 8: PASS")


# =============================================================
# ENTRY POINT
# =============================================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
