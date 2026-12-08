
"""
TuturIn - Evidence-to-Path Provenance Audit
Version: 1.0.0

Purpose:
- Verify evidence -> fact_id -> path_id traceability.
- Audit evidence_summary.path_ids and path_count.
- Audit candidate-level path provenance.
- Use actual Neo4j pipeline output.

Run:
    python -m tests.test_evidence_path_provenance

No production files are modified.
"""

import unittest

from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.inference_pipeline import InferencePipeline


EGO_ID = "P006"
TARGET_ID = "P007"


class EvidencePathProvenanceAudit(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\n" + "=" * 78)
        print("TUTURIN - EVIDENCE TO PATH PROVENANCE AUDIT")
        print("VERSION: 1.0.0")
        print("=" * 78)

        cls.connection = Neo4jConnection()

        if not cls.connection.verify_connection():
            raise RuntimeError("Neo4j connection failed.")

        cls.retriever = FamilyRetriever(
            cls.connection
        )

        cls.pipeline = InferencePipeline(
            graph_retriever=cls.retriever
        )

        cls.output = cls.pipeline.run(
            ego_id=EGO_ID,
            target_id=TARGET_ID,
        )

        cls.final_result = cls.output.get("result", {})

        cls.inference_stage = cls.output.get(
            "stages", {}
        ).get("rule_engine_inference", {})

        cls.inference = cls.inference_stage.get(
            "inference", {}
        )

        cls.pairs = cls.inference.get(
            "results", []
        )

        cls.pair = cls.find_pair()

        if cls.pair is None:
            raise RuntimeError(
                "Inference pair P006 -> P007 tidak ditemukan."
            )

        cls.facts = cls.pair.get("facts", [])
        cls.evidence = cls.final_result.get("evidence", [])
        cls.summary = cls.final_result.get(
            "evidence_summary", {}
        )

        cls.fact_map = {
            fact.get("fact_id"): fact
            for fact in cls.facts
            if fact.get("fact_id")
        }

        cls.evidence_fact_ids = {
            item.get("fact_id")
            for item in cls.evidence
            if item.get("fact_id")
        }

        cls.expected_path_ids = {
            cls.fact_map[fact_id].get("path_id")
            for fact_id in cls.evidence_fact_ids
            if fact_id in cls.fact_map
            and cls.fact_map[fact_id].get("path_id")
        }

        print("PIPELINE STATUS:", cls.output.get("status"))
        print("FACT COUNT:", len(cls.facts))
        print("EVIDENCE COUNT:", len(cls.evidence))
        print("EXPECTED PATH IDS:", sorted(cls.expected_path_ids))
        print("SUMMARY PATH IDS:", cls.summary.get("path_ids"))

    @classmethod
    def tearDownClass(cls):

        if hasattr(cls, "connection"):
            cls.connection.close()

    @classmethod
    def find_pair(cls):

        for pair in cls.pairs:

            if (
                pair.get("ego_id") == EGO_ID
                and pair.get("target_id") == TARGET_ID
            ):
                return pair

        return None

    # =========================================================
    # TEST 1 - EVIDENCE FACT LINK
    # =========================================================

    def test_01_evidence_fact_link(self):

        print("\nTEST 1 - EVIDENCE FACT LINK")

        self.assertGreater(
            len(self.evidence),
            0,
            "Evidence tidak ditemukan.",
        )

        self.assertGreater(
            len(self.fact_map),
            0,
            "Pair facts tidak ditemukan.",
        )

        for evidence in self.evidence:

            fact_id = evidence.get("fact_id")

            self.assertTrue(
                fact_id,
                "Evidence tidak memiliki fact_id.",
            )

            self.assertIn(
                fact_id,
                self.fact_map,
                f"Evidence fact_id tidak ditemukan: {fact_id}",
            )

        print("EVIDENCE FACT IDS:", sorted(self.evidence_fact_ids))
        print("PAIR FACT IDS:", sorted(self.fact_map.keys()))
        print("TEST 1: PASS")

    # =========================================================
    # TEST 2 - FACT PATH LINK
    # =========================================================

    def test_02_fact_path_link(self):

        print("\nTEST 2 - FACT PATH LINK")

        self.assertGreater(
            len(self.expected_path_ids),
            0,
            "Evidence-linked facts tidak memiliki path_id.",
        )

        for fact_id in self.evidence_fact_ids:

            fact = self.fact_map[fact_id]

            self.assertTrue(
                fact.get("path_id"),
                f"Path ID tidak tersedia untuk {fact_id}.",
            )

        print("EXPECTED PATH IDS:", sorted(self.expected_path_ids))
        print("TEST 2: PASS")

    # =========================================================
    # TEST 3 - EVIDENCE SUMMARY PATH IDS
    # =========================================================

    def test_03_summary_path_ids(self):

        print("\nTEST 3 - EVIDENCE SUMMARY PATH IDS")

        summary_path_ids = set(
            self.summary.get("path_ids", [])
        )

        print("EXPECTED:", sorted(self.expected_path_ids))
        print("ACTUAL:", sorted(summary_path_ids))

        self.assertEqual(
            summary_path_ids,
            self.expected_path_ids,
            (
                "Evidence summary tidak mempertahankan "
                "path_id dari fakta yang didukung evidence."
            ),
        )

        print("TEST 3: PASS")

    # =========================================================
    # TEST 4 - EVIDENCE SUMMARY PATH COUNT
    # =========================================================

    def test_04_summary_path_count(self):

        print("\nTEST 4 - EVIDENCE SUMMARY PATH COUNT")

        expected_count = len(self.expected_path_ids)

        actual_count = self.summary.get(
            "path_count",
            0,
        )

        print("EXPECTED PATH COUNT:", expected_count)
        print("ACTUAL PATH COUNT:", actual_count)

        self.assertEqual(
            actual_count,
            expected_count,
            "Evidence summary path_count tidak sesuai.",
        )

        print("TEST 4: PASS")

    # =========================================================
    # TEST 5 - CANDIDATE PATH PROVENANCE
    # =========================================================

    def test_05_candidate_path_provenance(self):

        print("\nTEST 5 - CANDIDATE PATH PROVENANCE")

        candidates = self.final_result.get(
            "candidates",
            [],
        )

        self.assertGreater(
            len(candidates),
            0,
            "Candidate tidak ditemukan.",
        )

        matched_candidates = [
            candidate
            for candidate in candidates
            if candidate.get("term_id")
            == self.final_result.get("selected_term_id")
        ]

        self.assertGreater(
            len(matched_candidates),
            0,
            "Selected candidate tidak ditemukan.",
        )

        candidate = matched_candidates[0]

        candidate_path_ids = set(
            candidate.get("path_ids", [])
        )

        candidate_fact_ids = set(
            candidate.get("fact_ids", [])
        )

        print("CANDIDATE TERM:", candidate.get("term_id"))
        print("CANDIDATE FACT IDS:", sorted(candidate_fact_ids))
        print("CANDIDATE PATH IDS:", sorted(candidate_path_ids))

        self.assertTrue(
            self.evidence_fact_ids.issubset(
                candidate_fact_ids
            ),
            "Candidate tidak mempertahankan fact_id evidence.",
        )

        self.assertEqual(
            candidate_path_ids,
            self.expected_path_ids,
            "Candidate tidak mempertahankan path provenance.",
        )

        print("TEST 5: PASS")

    # =========================================================
    # TEST 6 - PROVENANCE CONSISTENCY
    # =========================================================

    def test_06_provenance_consistency(self):

        print("\nTEST 6 - PROVENANCE CONSISTENCY")

        retrieval = self.output.get(
            "stages", {}
        ).get("family_retrieval", {})

        graph_path_ids = {
            path.get("path_id")
            for path in retrieval.get("paths", [])
            if path.get("path_id")
        }

        self.assertGreater(
            len(graph_path_ids),
            0,
            "Neo4j tidak menghasilkan path ID.",
        )

        self.assertTrue(
            self.expected_path_ids.issubset(
                graph_path_ids
            ),
            "Evidence merujuk path yang tidak ditemukan pada retrieval.",
        )

        print("NEO4J PATH IDS:", sorted(graph_path_ids))
        print("EVIDENCE PATH IDS:", sorted(self.expected_path_ids))
        print("TEST 6: PASS")


if __name__ == "__main__":

    unittest.main(verbosity=2)
