
import unittest
from copy import deepcopy

from analyzer.birth_order_analyzer import BirthOrderAnalyzer


class TestBirthOrderAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = BirthOrderAnalyzer()

    # ---------------------------------------------------------
    # HELPER
    # ---------------------------------------------------------

    @staticmethod
    def create_sibling_fact(
        ego_order=1,
        target_order=2,
        ego_id="P001",
        target_id="P002",
        parent_id="P100",
        relationship="SIBLING",
    ):
        return {
            "fact_id": "FACT-001",
            "ego_id": ego_id,
            "target_id": target_id,
            "relationship_type_code": relationship,
            "family_side": "PATERNAL",
            "path_id": "PATH-001",
            "path": {
                "nodes": [
                    {"id": parent_id},
                    {"id": ego_id},
                ],
                "edges": [
                    {
                        "type": "PARENT_OF",
                        "start_id": parent_id,
                        "end_id": ego_id,
                        "properties": {
                            "birthOrder": ego_order
                        },
                    },
                    {
                        "type": "PARENT_OF",
                        "start_id": parent_id,
                        "end_id": target_id,
                        "properties": {
                            "birthOrder": target_order
                        },
                    },
                ],
            },
            "source_provenance": {
                "source": "NEO4J",
                "path_id": "PATH-001",
            },
        }

    @staticmethod
    def create_analysis(facts):
        return {
            "success": True,
            "status": "ANALYZED",
            "facts": facts,
            "unresolved_facts": [],
            "metadata": {
                "source": "TEST",
            },
        }

    # ---------------------------------------------------------
    # 1. VALIDASI INPUT
    # ---------------------------------------------------------

    def test_invalid_analysis_result_type(self):
        with self.assertRaises(TypeError):
            self.analyzer.analyze_analysis([])

    def test_facts_must_be_list(self):
        analysis = {
            "facts": {},
            "unresolved_facts": [],
        }

        with self.assertRaises(ValueError):
            self.analyzer.analyze_analysis(analysis)

    # ---------------------------------------------------------
    # 2. SIBLING BIRTH ORDER
    # ---------------------------------------------------------

    def test_ego_is_older_than_target(self):
        fact = self.create_sibling_fact(
            ego_order=1,
            target_order=2,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["relative_age"],
            "OLDER",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["status"],
            "ANALYZED",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["ego_birth_order"],
            1,
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["target_birth_order"],
            2,
        )

    def test_ego_is_younger_than_target(self):
        fact = self.create_sibling_fact(
            ego_order=3,
            target_order=1,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "YOUNGER",
        )

    def test_same_birth_order_returns_unknown(self):
        fact = self.create_sibling_fact(
            ego_order=2,
            target_order=2,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["relative_age"],
            "UNKNOWN",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["status"],
            "INCOMPLETE",
        )

    # ---------------------------------------------------------
    # 3. MISSING OR INVALID BIRTH ORDER
    # ---------------------------------------------------------

    def test_missing_ego_birth_order(self):
        fact = self.create_sibling_fact(
            ego_order=None,
            target_order=2,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["relative_age"],
            "UNKNOWN",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["status"],
            "INCOMPLETE",
        )

    def test_missing_target_birth_order(self):
        fact = self.create_sibling_fact(
            ego_order=1,
            target_order=None,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "UNKNOWN",
        )

    def test_invalid_birth_order_zero(self):
        fact = self.create_sibling_fact(
            ego_order=0,
            target_order=2,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "UNKNOWN",
        )

    def test_invalid_birth_order_boolean(self):
        fact = self.create_sibling_fact(
            ego_order=True,
            target_order=2,
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "UNKNOWN",
        )

    def test_birth_order_string_is_normalized(self):
        fact = self.create_sibling_fact(
            ego_order="1",
            target_order="3",
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["relative_age"],
            "OLDER",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["ego_birth_order"],
            1,
        )

    # ---------------------------------------------------------
    # 4. UNSUPPORTED RELATIONSHIP
    # ---------------------------------------------------------

    def test_parent_sibling_is_currently_unsupported(self):
        fact = self.create_sibling_fact(
            relationship="PARENT_SIBLING",
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["relative_age"],
            "UNKNOWN",
        )

        self.assertEqual(
            analyzed_fact["birth_order_analysis"]["status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

    def test_parent_sibling_child_is_currently_unsupported(self):
        fact = self.create_sibling_fact(
            relationship="PARENT_SIBLING_CHILD",
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["birth_order_analysis"]["status"],
            "UNSUPPORTED_RELATIONSHIP",
        )

    # ---------------------------------------------------------
    # 5. GRAPH STRUCTURE VALIDATION
    # ---------------------------------------------------------

    def test_invalid_edges_structure(self):
        fact = self.create_sibling_fact()
        fact["path"]["edges"] = {}

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "UNKNOWN",
        )

    def test_non_parent_edge_is_ignored(self):
        fact = self.create_sibling_fact()

        fact["path"]["edges"].append({
            "type": "MARRIED_TO",
            "start_id": "P100",
            "end_id": "P001",
            "properties": {
                "birthOrder": 99,
            },
        })

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "OLDER",
        )

    @unittest.expectedFailure
    def test_birth_order_must_come_from_same_parent(self):
        """
        Pengujian ini mendokumentasikan kekurangan versi 1.0.0.

        Saat ini analyzer belum memvalidasi apakah birthOrder
        ego dan target berasal dari orang tua yang sama.

        Setelah validasi diperbaiki, pengujian ini diharapkan
        berubah menjadi PASS.
        """

        fact = self.create_sibling_fact(
            ego_order=1,
            target_order=3,
            parent_id="P100",
        )

        # Ubah orang tua pada edge target.
        fact["path"]["edges"][1]["start_id"] = "P200"

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        self.assertEqual(
            result["facts"][0]["relative_age"],
            "UNKNOWN",
        )

    # ---------------------------------------------------------
    # 6. DATA INTEGRITY AND PROVENANCE
    # ---------------------------------------------------------

    def test_original_input_is_not_modified(self):
        fact = self.create_sibling_fact()
        analysis = self.create_analysis([fact])

        original = deepcopy(analysis)

        self.analyzer.analyze_analysis(analysis)

        self.assertEqual(
            analysis,
            original,
        )

    def test_path_provenance_is_preserved(self):
        fact = self.create_sibling_fact()

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        analyzed_fact = result["facts"][0]

        self.assertEqual(
            analyzed_fact["path_id"],
            "PATH-001",
        )

        self.assertEqual(
            analyzed_fact["source_provenance"]["source"],
            "NEO4J",
        )

        self.assertEqual(
            analyzed_fact["source_provenance"]["path_id"],
            "PATH-001",
        )

    def test_other_analysis_metadata_is_preserved(self):
        analysis = self.create_analysis([
            self.create_sibling_fact()
        ])

        result = self.analyzer.analyze_analysis(analysis)

        self.assertEqual(
            result["metadata"]["source"],
            "TEST",
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["status"],
            "ANALYZED",
        )

    # ---------------------------------------------------------
    # 7. SUMMARY AND STATUS
    # ---------------------------------------------------------

    def test_summary_for_successful_analysis(self):
        facts = [
            self.create_sibling_fact(
                ego_order=1,
                target_order=2,
            ),
            self.create_sibling_fact(
                ego_order=3,
                target_order=1,
            ),
        ]

        result = self.analyzer.analyze_analysis(
            self.create_analysis(facts)
        )

        summary = result["birth_order_summary"]

        self.assertEqual(summary["input_count"], 2)
        self.assertEqual(summary["analyzed_count"], 2)
        self.assertEqual(summary["unresolved_count"], 0)

        self.assertEqual(
            summary["relative_age_counts"]["OLDER"],
            1,
        )

        self.assertEqual(
            summary["relative_age_counts"]["YOUNGER"],
            1,
        )

        self.assertEqual(
            result["birth_order_status"],
            "ANALYSIS_COMPLETED",
        )

    def test_summary_for_unsupported_relationship(self):
        fact = self.create_sibling_fact(
            relationship="PARENT_SIBLING",
        )

        result = self.analyzer.analyze_analysis(
            self.create_analysis([fact])
        )

        summary = result["birth_order_summary"]

        self.assertEqual(summary["input_count"], 1)
        self.assertEqual(summary["analyzed_count"], 0)
        self.assertEqual(summary["unresolved_count"], 1)

        self.assertEqual(
            result["birth_order_status"],
            "ANALYSIS_INCOMPLETE",
        )

    def test_summary_for_partial_analysis(self):
        facts = [
            self.create_sibling_fact(
                ego_order=1,
                target_order=2,
            ),
            self.create_sibling_fact(
                relationship="PARENT_SIBLING",
            ),
        ]

        result = self.analyzer.analyze_analysis(
            self.create_analysis(facts)
        )

        summary = result["birth_order_summary"]

        self.assertEqual(summary["input_count"], 2)
        self.assertEqual(summary["analyzed_count"], 1)
        self.assertEqual(summary["unresolved_count"], 1)

        self.assertEqual(
            result["birth_order_status"],
            "ANALYSIS_PARTIAL",
        )

    def test_empty_facts(self):
        result = self.analyzer.analyze_analysis(
            self.create_analysis([])
        )

        self.assertEqual(
            result["birth_order_summary"]["input_count"],
            0,
        )

        self.assertEqual(
            result["birth_order_status"],
            "ANALYSIS_COMPLETED",
        )

    # ---------------------------------------------------------
    # 8. ANALYZER METADATA
    # ---------------------------------------------------------

    def test_analyzer_metadata(self):
        result = self.analyzer.analyze_analysis(
            self.create_analysis([])
        )

        self.assertEqual(
            result["birth_order_analyzer"]["name"],
            "BirthOrderAnalyzer",
        )

        self.assertEqual(
            result["birth_order_analyzer"]["version"],
            "1.0.0",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
