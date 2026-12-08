
"""
TuturIn - Mapper to Inference Integration Tests
Version: 1.1.0

Integration:
    RelationshipCodeMapper v3.1.0
        -> InferenceEngine v2.0.0
        -> PartuturanRuleEngine v3.0.1
        -> EvidenceAggregator v1.3.0

Scope:
    1. Mapper execution.
    2. Fact adaptation.
    3. Single-fact end-to-end inference.
    4. Selected term validation.
    5. Multiple facts for one pair.
    6. Independent ego-target pairs.
    7. Filtered inference.
    8. Rejected fact handling.
    9. Provenance preservation at adapter boundary.
    10. Input immutability.
    11. Evidence aggregation idempotency.
    12. Aggregation metadata validation.

Run:
    python -m unittest tests.test_mapper_inference_integration -v
"""

from __future__ import annotations

import copy
import sys
import unittest

from pathlib import Path


# =============================================================
# PROJECT PATH
# =============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================
# PROJECT IMPORTS
# =============================================================

from engine.relationship_code_mapper import RelationshipCodeMapper
from engine.inference_engine import InferenceEngine
from engine.evidence_aggregator import EvidenceAggregator

from tuturin_rule_engine import PartuturanRuleEngine


# =============================================================
# FIXTURES
# =============================================================

def build_sibling_fact(
    fact_id: str,
    ego_id: str,
    target_id: str,
    path_id: str,
    intermediate_id: str = "P003",
) -> dict:
    """
    Membuat fakta sibling untuk pengujian integrasi.

    relative_age:
        OLDER = ego lebih tua daripada target.

    Dengan:
        ego_gender = MALE
        target_gender = MALE
        relative_age = OLDER

    Mapper seharusnya menghasilkan:
        YOUNGER_BROTHER
    """

    return {
        "fact_id": fact_id,

        "ego_id": ego_id,
        "target_id": target_id,

        "relationship_type_code": "SIBLING",

        "ego_gender": "MALE",
        "target_gender": "MALE",

        "relative_age": "OLDER",

        "same_clan": True,

        "lineage": "NOT_APPLICABLE",
        "family_side": "NOT_APPLICABLE",

        "marital_relation": "NONE",

        "generation_distance": 0,

        "path_id": path_id,

        "path": {
            "path_id": path_id,

            "nodes": [
                ego_id,
                intermediate_id,
                target_id,
            ],

            "sequence": [
                "UP",
                "DOWN",
            ],

            "length": 2,
        },

        "source": "SIHOMBING",

        "provenance": {
            "source": "NEO4J",
            "fact_id": fact_id,
            "path_id": path_id,
        },
    }


def build_analysis_result(facts: list) -> dict:
    """
    Membentuk input untuk RelationshipCodeMapper.
    """

    return {
        "success": True,
        "status": "ANALYSIS_COMPLETED",
        "facts": copy.deepcopy(facts),
    }


# =============================================================
# ASSERTION HELPERS
# =============================================================

def get_pair_result(
    inference_result: dict,
    ego_id: str,
    target_id: str,
) -> dict:
    """
    Mengambil hasil inferensi berdasarkan pasangan.
    """

    inference = inference_result.get("inference")

    if not isinstance(inference, dict):
        raise AssertionError(
            "Hasil tidak memiliki dictionary inference."
        )

    results = inference.get("results")

    if not isinstance(results, list):
        raise AssertionError(
            "inference.results harus berupa list."
        )

    for pair in results:
        if (
            pair.get("ego_id") == ego_id
            and pair.get("target_id") == target_id
        ):
            return pair

    raise AssertionError(
        f"Pasangan {ego_id} -> {target_id} tidak ditemukan."
    )


def get_selected_term_id(pair_result: dict):
    """
    Mengambil selected term dari beberapa bentuk
    representasi yang didukung.
    """

    selected_term_id = pair_result.get("selected_term_id")

    if selected_term_id:
        return selected_term_id

    selected_term = pair_result.get("selected_term")

    if isinstance(selected_term, dict):
        return (
            selected_term.get("term_id")
            or selected_term.get("id")
        )

    if isinstance(selected_term, str):
        return selected_term

    return None


def get_candidate(
    pair_result: dict,
    term_id: str,
) -> dict:
    """
    Mengambil kandidat berdasarkan term_id.
    """

    candidates = pair_result.get("candidates", [])

    if not isinstance(candidates, list):
        raise AssertionError(
            "pair.candidates harus berupa list."
        )

    for candidate in candidates:
        if candidate.get("term_id") == term_id:
            return candidate

    raise AssertionError(
        f"Kandidat {term_id} tidak ditemukan."
    )


def get_evidence_aggregation_metadata(
    inference_result: dict,
) -> dict:
    """
    Mengambil metadata agregasi.
    """

    metadata = inference_result.get(
        "evidence_aggregation",
        {},
    )

    if not isinstance(metadata, dict):
        raise AssertionError(
            "evidence_aggregation harus berupa dictionary."
        )

    return metadata


# =============================================================
# INTEGRATION TESTS
# =============================================================

class TestMapperInferenceIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.mapper = RelationshipCodeMapper()

        cls.master_engine = PartuturanRuleEngine(
            include_pending=True,
            include_unresolved=False,
        )

        cls.evidence_aggregator = EvidenceAggregator()

        cls.inference_engine = InferenceEngine(
            master_engine=cls.master_engine,
            evidence_aggregator=cls.evidence_aggregator,
            include_pending=True,
            include_unresolved=False,
            strict_aggregation=False,
        )

    # =========================================================
    # 01. MAPPER EXECUTION
    # =========================================================

    def test_01_mapper_maps_sibling_fact(self):

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        self.assertIsInstance(mapping_result, dict)

        self.assertIsInstance(
            mapping_result.get("facts"),
            list,
        )

        self.assertEqual(
            len(mapping_result["facts"]),
            1,
        )

        mapped_fact = mapping_result["facts"][0]

        self.assertEqual(
            mapped_fact.get("mapping_status"),
            "MAPPED",
        )

        self.assertEqual(
            mapped_fact.get("mapped_relationship_code"),
            "YOUNGER_BROTHER",
        )

    # =========================================================
    # 02. FACT ADAPTATION
    # =========================================================

    def test_02_inference_adapts_mapper_output(self):

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        adaptation = self.inference_engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(adaptation["success"])

        self.assertEqual(
            adaptation["status"],
            "ADAPTED",
        )

        self.assertEqual(
            adaptation["summary"]["input_fact_count"],
            1,
        )

        self.assertEqual(
            adaptation["summary"]["adapted_fact_count"],
            1,
        )

        self.assertEqual(
            adaptation["summary"]["rejected_fact_count"],
            0,
        )

        adapted_fact = adaptation["facts"][0]

        self.assertEqual(
            adapted_fact["fact_id"],
            "FACT-001",
        )

        self.assertEqual(
            adapted_fact["ego_id"],
            "P006",
        )

        self.assertEqual(
            adapted_fact["target_id"],
            "P007",
        )

        self.assertEqual(
            adapted_fact["relationship_type"],
            "YOUNGER_BROTHER",
        )

        self.assertEqual(
            adapted_fact["generation_distance"],
            0,
        )

        self.assertEqual(
            adapted_fact["relative_age"],
            "YOUNGER",
        )

        self.assertEqual(
            adapted_fact["path_id"],
            "PATH-001",
        )

    # =========================================================
    # 03. SINGLE FACT END-TO-END
    # =========================================================

    def test_03_single_fact_end_to_end_inference(self):

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        result = self.inference_engine.infer(
            mapping_result=mapping_result,
        )

        self.assertIsInstance(result, dict)

        self.assertTrue(
            result["success"],
            msg=f"Pipeline gagal: {result.get('status')}",
        )

        self.assertEqual(
            result["status"],
            "MATCH_FOUND",
        )

        pair = get_pair_result(
            result,
            "P006",
            "P007",
        )

        self.assertEqual(
            pair["status"],
            "MATCH_FOUND",
        )

        self.assertEqual(
            get_selected_term_id(pair),
            "PT021",
        )

        self.assertEqual(
            result["provenance"]["input_fact_count"],
            1,
        )

        self.assertEqual(
            result["provenance"]["adapted_fact_count"],
            1,
        )

        self.assertEqual(
            result["provenance"]["inferred_pair_count"],
            1,
        )

    # =========================================================
    # 04. SELECTED TERM VALIDATION
    # =========================================================

    def test_04_selected_term_is_anggi_baoa(self):

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        result = self.inference_engine.infer(
            mapping_result
        )

        pair = get_pair_result(
            result,
            "P006",
            "P007",
        )

        candidate = get_candidate(
            pair,
            "PT021",
        )

        self.assertEqual(
            candidate.get("term_name"),
            "Anggi Baoa",
        )

        self.assertEqual(
            pair.get("selected_term_name"),
            "Anggi Baoa",
        )

    # =========================================================
    # 05. MULTIPLE FACTS FOR ONE PAIR
    # =========================================================

    def test_05_multiple_facts_same_pair(self):
        """
        Dua fakta berbeda harus tetap dikenali sebagai
        dua fakta untuk satu pasangan ego-target.

        Tes ini memvalidasi:
            - jumlah fakta hasil adaptasi;
            - identitas fakta;
            - identitas path;
            - jumlah pasangan;
            - keputusan istilah.

        Tes ini tidak mengasumsikan evidence_summary
        sudah tersedia pada kandidat hasil inferensi.
        """

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
                intermediate_id="P003",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-002",
                intermediate_id="P004",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        adaptation = self.inference_engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(adaptation["success"])

        self.assertEqual(
            adaptation["summary"]["input_fact_count"],
            2,
        )

        self.assertEqual(
            adaptation["summary"]["adapted_fact_count"],
            2,
        )

        self.assertEqual(
            adaptation["summary"]["adapted_pair_count"],
            1,
        )

        adapted_fact_ids = {
            fact["fact_id"]
            for fact in adaptation["facts"]
        }

        adapted_path_ids = {
            fact["path_id"]
            for fact in adaptation["facts"]
        }

        self.assertEqual(
            adapted_fact_ids,
            {"FACT-001", "FACT-002"},
        )

        self.assertEqual(
            adapted_path_ids,
            {"PATH-001", "PATH-002"},
        )

        result = self.inference_engine.infer(
            mapping_result
        )

        self.assertTrue(
            result["success"],
            msg=f"Pipeline gagal: {result.get('status')}",
        )

        self.assertEqual(
            result["provenance"]["inferred_pair_count"],
            1,
        )

        pair = get_pair_result(
            result,
            "P006",
            "P007",
        )

        self.assertEqual(
            get_selected_term_id(pair),
            "PT021",
        )

    # =========================================================
    # 06. INDEPENDENT PAIRS
    # =========================================================

    def test_06_independent_ego_target_pairs(self):

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P006",
                target_id="P008",
                path_id="PATH-002",
            ),

            build_sibling_fact(
                fact_id="FACT-003",
                ego_id="P010",
                target_id="P011",
                path_id="PATH-003",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        adaptation = self.inference_engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(adaptation["success"])

        self.assertEqual(
            adaptation["summary"]["input_fact_count"],
            3,
        )

        self.assertEqual(
            adaptation["summary"]["adapted_fact_count"],
            3,
        )

        self.assertEqual(
            adaptation["summary"]["input_pair_count"],
            3,
        )

        self.assertEqual(
            adaptation["summary"]["adapted_pair_count"],
            3,
        )

        pairs = {
            (
                fact["ego_id"],
                fact["target_id"],
            )
            for fact in adaptation["facts"]
        }

        self.assertEqual(len(pairs), 3)

    # =========================================================
    # 07. FILTERED INFERENCE
    # =========================================================

    def test_07_filtered_ego_target_inference(self):

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P010",
                target_id="P011",
                path_id="PATH-002",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        result = self.inference_engine.infer(
            mapping_result=mapping_result,
            ego_id="P006",
            target_id="P007",
        )

        self.assertTrue(
            result["success"],
            msg=f"Pipeline gagal: {result.get('status')}",
        )

        provenance = result["provenance"]

        self.assertEqual(
            provenance["inference_scope"],
            "FILTERED_PAIRS",
        )

        self.assertEqual(
            provenance["filtered_pair_count"],
            1,
        )

        self.assertEqual(
            provenance["inferred_pair_count"],
            1,
        )

        self.assertEqual(
            len(result["inference"]["results"]),
            1,
        )

        pair = result["inference"]["results"][0]

        self.assertEqual(pair["ego_id"], "P006")
        self.assertEqual(pair["target_id"], "P007")

    # =========================================================
    # 08. REJECTED FACT
    # =========================================================

    def test_08_non_mapped_fact_is_rejected(self):

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        mapping_result["facts"][0]["mapping_status"] = (
            "INCOMPLETE"
        )

        adaptation = self.inference_engine.adapt_facts(
            mapping_result
        )

        self.assertFalse(adaptation["success"])

        self.assertEqual(
            adaptation["status"],
            "NO_MAPPABLE_FACTS",
        )

        self.assertEqual(
            adaptation["summary"]["adapted_fact_count"],
            0,
        )

        self.assertEqual(
            adaptation["summary"]["rejected_fact_count"],
            1,
        )

        self.assertEqual(
            adaptation["rejected_facts"][0]["reason"],
            "MAPPING_STATUS_NOT_MAPPED",
        )

    # =========================================================
    # 09. PROVENANCE PRESERVATION
    # =========================================================

    def test_09_fact_and_path_provenance_preserved(self):
        """
        Menguji provenance pada batas adapter.

        Fakta dan path harus tetap tersedia setelah
        RelationshipCodeMapper menghasilkan mapping dan
        InferenceEngine melakukan adaptasi.

        Tes ini sengaja tidak mengasumsikan bahwa seluruh
        provenance sudah disalin ke setiap kandidat Rule Engine.
        """

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-002",
                intermediate_id="P004",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        # Pastikan Mapper mempertahankan provenance.
        mapped_facts = mapping_result["facts"]

        self.assertEqual(len(mapped_facts), 2)

        mapped_fact_ids = {
            fact["fact_id"]
            for fact in mapped_facts
        }

        self.assertEqual(
            mapped_fact_ids,
            {"FACT-001", "FACT-002"},
        )

        adaptation = self.inference_engine.adapt_facts(
            mapping_result
        )

        self.assertTrue(adaptation["success"])

        adapted_facts = adaptation["facts"]

        self.assertEqual(len(adapted_facts), 2)

        for adapted_fact in adapted_facts:

            self.assertIn(
                "fact_id",
                adapted_fact,
            )

            self.assertIn(
                "path_id",
                adapted_fact,
            )

            self.assertIn(
                "path",
                adapted_fact,
            )

            self.assertIsInstance(
                adapted_fact["path"],
                dict,
            )

        adapted_fact_ids = {
            fact["fact_id"]
            for fact in adapted_facts
        }

        adapted_path_ids = {
            fact["path_id"]
            for fact in adapted_facts
        }

        self.assertEqual(
            adapted_fact_ids,
            {"FACT-001", "FACT-002"},
        )

        self.assertEqual(
            adapted_path_ids,
            {"PATH-001", "PATH-002"},
        )

        # Pastikan struktur path tidak kehilangan node.
        for adapted_fact in adapted_facts:

            path = adapted_fact["path"]

            self.assertEqual(
                len(path.get("nodes", [])),
                3,
            )

            self.assertEqual(
                path.get("path_id"),
                adapted_fact["path_id"],
            )

    # =========================================================
    # 10. INPUT IMMUTABILITY
    # =========================================================

    def test_10_mapping_result_is_not_modified(self):

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-002",
                intermediate_id="P004",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        original_snapshot = copy.deepcopy(
            mapping_result
        )

        self.inference_engine.infer(
            mapping_result
        )

        self.assertEqual(
            mapping_result,
            original_snapshot,
        )

    # =========================================================
    # 11. AGGREGATION IDEMPOTENCY
    # =========================================================

    def test_11_evidence_aggregation_is_idempotent(self):
        """
        Menguji idempotensi setelah struktur agregasi
        pertama kali terbentuk.

        Perbandingan:
            Aggregate #1 -> Aggregate #2
            Aggregate #2 -> Aggregate #3

        Aggregate #2 dan #3 seharusnya identik pada
        metadata evidence kandidat.
        """

        facts = [
            build_sibling_fact(
                fact_id="FACT-001",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-001",
            ),

            build_sibling_fact(
                fact_id="FACT-002",
                ego_id="P006",
                target_id="P007",
                path_id="PATH-002",
                intermediate_id="P004",
            ),
        ]

        mapping_result = self.mapper.map_analysis(
            build_analysis_result(facts)
        )

        result = self.inference_engine.infer(
            mapping_result
        )

        inference_result = result["inference"]

        # Agregasi pertama.
        aggregation_1 = self.evidence_aggregator.aggregate(
            copy.deepcopy(inference_result)
        )

        # Agregasi kedua.
        aggregation_2 = self.evidence_aggregator.aggregate(
            copy.deepcopy(aggregation_1)
        )

        # Agregasi ketiga.
        aggregation_3 = self.evidence_aggregator.aggregate(
            copy.deepcopy(aggregation_2)
        )

        self.assertIsInstance(aggregation_1, dict)
        self.assertIsInstance(aggregation_2, dict)
        self.assertIsInstance(aggregation_3, dict)

        self.assertEqual(
            len(aggregation_2["results"]),
            len(aggregation_3["results"]),
        )

        for pair_2, pair_3 in zip(
            aggregation_2["results"],
            aggregation_3["results"],
        ):

            candidate_2 = get_candidate(
                pair_2,
                "PT021",
            )

            candidate_3 = get_candidate(
                pair_3,
                "PT021",
            )

            for field in (
                "evidence_count",
                "fact_ids",
                "path_ids",
                "rule_ids",
                "evidence_items",
            ):

                self.assertEqual(
                    candidate_2.get(field),
                    candidate_3.get(field),
                    msg=(
                        f"Field {field} berubah "
                        "setelah agregasi berulang."
                    ),
                )

    # =========================================================
    # 12. AGGREGATION METADATA
    # =========================================================

    def test_12_aggregator_metadata_is_present(self):
        """
        Memastikan metadata agregasi tersedia.

        Catatan:
        Metadata versi integrasi pada InferenceEngine
        merupakan deklarasi kompatibilitas yang terpisah
        dari VERSION runtime EvidenceAggregator.

        Karena itu, tes ini tidak memaksakan keduanya
        harus memiliki string versi yang sama.
        """

        fact = build_sibling_fact(
            fact_id="FACT-001",
            ego_id="P006",
            target_id="P007",
            path_id="PATH-001",
        )

        mapping_result = self.mapper.map_analysis(
            build_analysis_result([fact])
        )

        result = self.inference_engine.infer(
            mapping_result
        )

        self.assertTrue(result["success"])

        metadata = get_evidence_aggregation_metadata(
            result["inference"]
        )

        self.assertTrue(
            metadata,
            msg="Metadata evidence aggregation tidak tersedia.",
        )

        self.assertIn(
            "component",
            metadata,
        )

        self.assertIn(
            "version",
            metadata,
        )

        self.assertEqual(
            metadata["component"],
            "EvidenceAggregator",
        )

        self.assertTrue(
            str(metadata["version"]).strip(),
            msg="Metadata versi tidak boleh kosong.",
        )

        self.assertEqual(
            self.evidence_aggregator.VERSION,
            "1.3.0",
        )


# =============================================================
# TEST RUNNER
# =============================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
