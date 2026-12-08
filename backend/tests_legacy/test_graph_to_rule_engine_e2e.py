
"""
TuturIn - Graph-to-Rule Engine End-to-End Validation
Version: 1.1.0

Based on actual InferencePipeline output contract.

Pipeline:
Neo4j
 -> FamilyRetriever
 -> RelationshipAnalyzer
 -> BirthOrderAnalyzer
 -> RelationshipCodeMapper
 -> InferenceEngine
 -> PartuturanRuleEngine

Run:
    python -m tests.test_graph_to_rule_engine_e2e

No production files or Master Data are modified.
"""

import logging
import unittest

from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.inference_pipeline import InferencePipeline


logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s | %(name)s | %(message)s",
)

EGO_ID = "P006"
TARGET_ID = "P007"

EXPECTED_STAGES = [
    "family_retrieval",
    "relationship_analysis",
    "birth_order_analysis",
    "relationship_mapping",
    "rule_engine_inference",
]


class GraphToRuleEngineE2ETest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\n" + "=" * 78)
        print("TUTURIN - GRAPH TO RULE ENGINE E2E VALIDATION")
        print("VERSION: 1.1.0")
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

        if not isinstance(cls.output, dict):
            raise RuntimeError(
                "Pipeline output must be a dictionary."
            )

        cls.stages = cls.output.get("stages", {})
        cls.final_result = cls.output.get("result", {})

        if not isinstance(cls.stages, dict):
            raise RuntimeError(
                "Pipeline stages must be a dictionary."
            )

        if not isinstance(cls.final_result, dict):
            raise RuntimeError(
                "Pipeline result must be a dictionary."
            )

        cls.inference_stage = cls.stages.get(
            "rule_engine_inference",
            {},
        )

        cls.inference = cls.inference_stage.get(
            "inference",
            {},
        )

        cls.pairs = cls.inference.get(
            "results",
            [],
        )

        cls.pair = cls.find_target_pair()

        print("PIPELINE SUCCESS:", cls.output.get("success"))
        print("PIPELINE STATUS:", cls.output.get("status"))
        print("STAGES:", list(cls.stages.keys()))
        print(
            "SELECTED TERM:",
            cls.final_result.get("selected_term_id"),
        )

    @classmethod
    def tearDownClass(cls):

        if hasattr(cls, "connection"):
            cls.connection.close()

    # =========================================================
    # HELPERS
    # =========================================================

    @classmethod
    def get_stage(cls, name):

        stage = cls.stages.get(name)

        if not isinstance(stage, dict):
            raise AssertionError(
                f"Stage tidak ditemukan: {name}"
            )

        return stage

    @classmethod
    def get_facts(cls, stage_name):

        stage = cls.get_stage(stage_name)

        facts = stage.get("facts", [])

        if not isinstance(facts, list):
            raise AssertionError(
                f"Facts pada {stage_name} bukan list."
            )

        return facts

    @classmethod
    def find_target_pair(cls):

        for pair in cls.pairs:

            if (
                pair.get("ego_id") == EGO_ID
                and pair.get("target_id") == TARGET_ID
            ):
                return pair

        return None

    @staticmethod
    def fact_ids(facts):

        return {
            fact.get("fact_id")
            for fact in facts
            if isinstance(fact, dict)
            and fact.get("fact_id")
        }

    @staticmethod
    def path_ids(facts):

        return {
            fact.get("path_id")
            for fact in facts
            if isinstance(fact, dict)
            and fact.get("path_id")
        }

    # =========================================================
    # TEST 1 - PIPELINE EXECUTION
    # =========================================================

    def test_01_pipeline_execution(self):

        print("\nTEST 1 - PIPELINE EXECUTION")

        self.assertIs(
            self.output.get("success"),
            True,
        )

        self.assertEqual(
            self.output.get("status"),
            "MATCH_FOUND",
        )

        self.assertEqual(
            self.output.get("ego_id"),
            EGO_ID,
        )

        self.assertEqual(
            self.output.get("target_id"),
            TARGET_ID,
        )

        print("SUCCESS:", self.output["success"])
        print("STATUS:", self.output["status"])
        print("TEST 1: PASS")

    # =========================================================
    # TEST 2 - ALL PIPELINE STAGES
    # =========================================================

    def test_02_pipeline_stages(self):

        print("\nTEST 2 - PIPELINE STAGES")

        self.assertEqual(
            list(self.stages.keys()),
            EXPECTED_STAGES,
        )

        for stage_name in EXPECTED_STAGES:

            stage = self.get_stage(stage_name)

            self.assertIs(
                stage.get("success"),
                True,
                f"{stage_name} tidak berhasil.",
            )

            print(
                stage_name,
                "->",
                stage.get("status"),
            )

        metadata = self.output.get("metadata", {})

        self.assertEqual(
            metadata.get("completed_stages"),
            metadata.get("total_stages"),
        )

        print("COMPLETED STAGES:", metadata.get("completed_stages"))
        print("TOTAL STAGES:", metadata.get("total_stages"))
        print("TEST 2: PASS")

    # =========================================================
    # TEST 3 - ACTUAL NEO4J RETRIEVAL
    # =========================================================

    def test_03_actual_neo4j_retrieval(self):

        print("\nTEST 3 - ACTUAL NEO4J RETRIEVAL")

        stage = self.get_stage("family_retrieval")

        self.assertEqual(
            stage.get("status"),
            "PATHS_FOUND",
        )

        self.assertEqual(
            stage.get("ego", {}).get("id"),
            EGO_ID,
        )

        self.assertEqual(
            stage.get("target", {}).get("id"),
            TARGET_ID,
        )

        facts = stage.get("facts", [])

        self.assertGreater(len(facts), 0)

        for fact in facts:

            self.assertEqual(
                fact.get("retrieval_source"),
                "NEO4J",
            )

            self.assertTrue(fact.get("fact_id"))
            self.assertTrue(fact.get("path_id"))
            self.assertTrue(fact.get("path"))

        provenance = stage.get("provenance", {})

        self.assertEqual(
            provenance.get("source", "").upper(),
            "NEO4J",
        )

        print("RETRIEVAL STATUS:", stage.get("status"))
        print("FACT COUNT:", len(facts))
        print("FACT IDS:", sorted(self.fact_ids(facts)))
        print("PATH IDS:", sorted(self.path_ids(facts)))
        print("TEST 3: PASS")

    # =========================================================
    # TEST 4 - RELATIONSHIP ANALYSIS
    # =========================================================

    def test_04_relationship_analysis(self):

        print("\nTEST 4 - RELATIONSHIP ANALYSIS")

        stage = self.get_stage("relationship_analysis")

        self.assertEqual(
            stage.get("status"),
            "ANALYSIS_COMPLETED",
        )

        facts = stage.get("facts", [])

        self.assertGreater(len(facts), 0)

        relationship_codes = {
            fact.get("relationship_type_code")
            for fact in facts
        }

        self.assertIn(
            "SIBLING",
            relationship_codes,
        )

        print("ANALYSIS STATUS:", stage.get("status"))
        print("DIRECT RELATION:", stage.get("direct_relation"))
        print("RELATIONSHIP CODES:", relationship_codes)
        print("FACT COUNT:", len(facts))
        print("TEST 4: PASS")

    # =========================================================
    # TEST 5 - BIRTH ORDER ANALYSIS
    # =========================================================

    def test_05_birth_order_analysis(self):

        print("\nTEST 5 - BIRTH ORDER ANALYSIS")

        stage = self.get_stage("birth_order_analysis")

        self.assertEqual(
            stage.get("status"),
            "ANALYSIS_COMPLETED",
        )

        facts = stage.get("facts", [])

        self.assertGreater(len(facts), 0)

        relative_ages = {
            fact.get("relative_age")
            for fact in facts
        }

        self.assertIn(
            "OLDER",
            relative_ages,
        )

        print("BIRTH ORDER STATUS:", stage.get("birth_order_status"))
        print("RELATIVE AGES:", relative_ages)
        print("SUMMARY:", stage.get("birth_order_summary"))
        print("TEST 5: PASS")

    # =========================================================
    # TEST 6 - RELATIONSHIP CODE MAPPING
    # =========================================================

    def test_06_relationship_code_mapping(self):

        print("\nTEST 6 - RELATIONSHIP CODE MAPPING")

        stage = self.get_stage("relationship_mapping")

        self.assertEqual(
            stage.get("status"),
            "ANALYSIS_COMPLETED",
        )

        facts = stage.get("facts", [])

        mapped = [
            fact
            for fact in facts
            if fact.get("mapping_status") == "MAPPED"
        ]

        self.assertGreater(len(mapped), 0)

        mapped_codes = {
            fact.get("mapped_relationship_code")
            for fact in mapped
        }

        self.assertIn(
            "YOUNGER_BROTHER",
            mapped_codes,
        )

        mapping_results = stage.get(
            "mapping_results",
            [],
        )

        self.assertGreater(
            len(mapping_results),
            0,
        )

        print("MAPPING STATUS:", stage.get("status"))
        print("MAPPED FACT COUNT:", len(mapped))
        print("MAPPED CODES:", mapped_codes)
        print("MAPPING SUMMARY:", stage.get("mapping_summary"))
        print("TEST 6: PASS")

    # =========================================================
    # TEST 7 - RULE ENGINE INFERENCE
    # =========================================================

    def test_07_rule_engine_inference(self):

        print("\nTEST 7 - RULE ENGINE INFERENCE")

        stage = self.get_stage("rule_engine_inference")

        self.assertIs(
            stage.get("success"),
            True,
        )

        self.assertEqual(
            stage.get("status"),
            "MATCH_FOUND",
        )

        self.assertIsNotNone(self.pair)

        self.assertEqual(
            self.pair.get("status"),
            "MATCH_FOUND",
        )

        selected_term = self.final_result.get(
            "selected_term_id"
        )

        self.assertTrue(selected_term)

        self.assertEqual(
            selected_term,
            self.pair.get("selected_term_id"),
        )

        print("INFERENCE STATUS:", stage.get("status"))
        print("PAIR STATUS:", self.pair.get("status"))
        print("SELECTED TERM:", selected_term)
        print("TERM NAME:", self.final_result.get("selected_term_name"))
        print("CANDIDATE COUNT:", self.final_result.get("candidate_count"))
        print("TEST 7: PASS")

    # =========================================================
    # TEST 8 - FACT AND PATH PROVENANCE
    # =========================================================

    def test_08_fact_path_provenance(self):

        print("\nTEST 8 - FACT AND PATH PROVENANCE")

        graph_facts = self.get_facts(
            "family_retrieval"
        )

        analysis_facts = self.get_facts(
            "relationship_analysis"
        )

        birth_facts = self.get_facts(
            "birth_order_analysis"
        )

        mapped_facts = self.get_facts(
            "relationship_mapping"
        )

        inferred_facts = self.pair.get(
            "facts",
            [],
        )

        graph_ids = self.fact_ids(graph_facts)
        analysis_ids = self.fact_ids(analysis_facts)
        birth_ids = self.fact_ids(birth_facts)
        mapped_ids = self.fact_ids(mapped_facts)
        inferred_ids = self.fact_ids(inferred_facts)

        self.assertTrue(analysis_ids.issubset(graph_ids))
        self.assertTrue(birth_ids.issubset(analysis_ids))
        self.assertTrue(mapped_ids.issubset(birth_ids))
        self.assertTrue(inferred_ids.issubset(mapped_ids))

        graph_paths = self.path_ids(graph_facts)
        inferred_paths = self.path_ids(inferred_facts)

        self.assertTrue(
            inferred_paths.issubset(graph_paths)
        )

        print("GRAPH FACTS:", sorted(graph_ids))
        print("ANALYSIS FACTS:", sorted(analysis_ids))
        print("BIRTH ORDER FACTS:", sorted(birth_ids))
        print("MAPPED FACTS:", sorted(mapped_ids))
        print("INFERRED FACTS:", sorted(inferred_ids))

        print("GRAPH PATHS:", sorted(graph_paths))
        print("INFERRED PATHS:", sorted(inferred_paths))

        print("TEST 8: PASS")

    # =========================================================
    # TEST 9 - EVIDENCE TRACEABILITY
    # =========================================================

    def test_09_evidence_traceability(self):

        print("\nTEST 9 - EVIDENCE TRACEABILITY")

        evidence = self.final_result.get(
            "evidence",
            [],
        )

        inferred_facts = self.pair.get(
            "facts",
            [],
        )

        self.assertIsInstance(evidence, list)
        self.assertGreater(len(evidence), 0)

        inferred_ids = self.fact_ids(inferred_facts)

        linked_count = 0

        for item in evidence:

            fact_id = item.get("fact_id")

            if fact_id:

                self.assertIn(
                    fact_id,
                    inferred_ids,
                )

                linked_count += 1

        self.assertGreater(linked_count, 0)

        evidence_summary = self.final_result.get(
            "evidence_summary",
            {},
        )

        print("EVIDENCE COUNT:", len(evidence))
        print("LINKED EVIDENCE:", linked_count)
        print("EVIDENCE SUMMARY:", evidence_summary)
        print("TEST 9: PASS")


if __name__ == "__main__":

    unittest.main(verbosity=2)
