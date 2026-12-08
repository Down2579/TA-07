
import copy
import unittest

from engine.evidence_aggregator import EvidenceAggregator


class TestEvidenceAggregator(unittest.TestCase):

    def setUp(self):
        self.aggregator = EvidenceAggregator()

    def build_result(self):

        return {
            "status": "MATCH_FOUND",

            "selected_term": "PT005",

            "results": [
                {
                    "ego_id": "P001",
                    "target_id": "P010",

                    "status": "MATCH_FOUND",

                    "selected_term": "PT005",
                    "selected_term_id": "PT005",
                    "selected_term_name": "Ito",

                    "conflicts": [],

                    "candidates": [
                        {
                            "term_id": "PT005",
                            "term_name": "Ito",

                            "rule_ids": ["R001"],

                            "evidence": {
                                "fact_id": "F001",
                                "path_id": "PATH001",
                                "rule_id": "R001",
                                "relationship_type": "SIBLING",
                                "ego_id": "P001",
                                "target_id": "P010",
                                "source": "MANURUNG",
                            },
                        },
                        {
                            "term_id": "PT005",
                            "term_name": "Ito",

                            "rule_ids": ["R002"],

                            "evidence": {
                                "fact_id": "F002",
                                "path_id": "PATH002",
                                "rule_id": "R002",
                                "relationship_type": "SIBLING",
                                "ego_id": "P001",
                                "target_id": "P010",
                                "source": "MANURUNG",
                            },
                        },
                    ],
                }
            ],
        }

    # ----------------------------------------------------
    # TEST 1: Candidate normalization
    # ----------------------------------------------------

    def test_candidate_normalization(self):

        result = self.aggregator.aggregate(
            self.build_result()
        )

        pair = result["results"][0]

        self.assertEqual(
            len(pair["candidates"]),
            1,
        )

        self.assertEqual(
            pair["candidates"][0]["term_id"],
            "PT005",
        )

        self.assertEqual(
            pair["candidates"][0]["evidence_count"],
            2,
        )

    # ----------------------------------------------------
    # TEST 2: Authoritative decision preservation
    # ----------------------------------------------------

    def test_authoritative_decision_preservation(self):

        source = self.build_result()

        result = self.aggregator.aggregate(source)

        pair = result["results"][0]

        self.assertEqual(
            pair["status"],
            "MATCH_FOUND",
        )

        self.assertEqual(
            pair["selected_term"],
            "PT005",
        )

        self.assertEqual(
            pair["selected_term_id"],
            "PT005",
        )

        self.assertEqual(
            result["status"],
            source["status"],
        )

        self.assertEqual(
            result["selected_term"],
            source["selected_term"],
        )

    # ----------------------------------------------------
    # TEST 3: Provenance preservation
    # ----------------------------------------------------

    def test_provenance_preservation(self):

        result = self.aggregator.aggregate(
            self.build_result()
        )

        candidate = result["results"][0]["candidates"][0]

        evidence_items = candidate["evidence_items"]

        self.assertEqual(
            len(evidence_items),
            2,
        )

        self.assertEqual(
            candidate["fact_ids"],
            ["F001", "F002"],
        )

        self.assertEqual(
            candidate["path_ids"],
            ["PATH001", "PATH002"],
        )

        self.assertEqual(
            candidate["rule_ids"],
            ["R001", "R002"],
        )

    # ----------------------------------------------------
    # TEST 4: Idempotency
    # ----------------------------------------------------

    def test_idempotency(self):

        first = self.aggregator.aggregate(
            self.build_result()
        )

        second = self.aggregator.aggregate(first)

        first_pair = first["results"][0]
        second_pair = second["results"][0]

        self.assertEqual(
            first_pair["candidates"],
            second_pair["candidates"],
        )

        self.assertEqual(
            first_pair["evidence_summary"],
            second_pair["evidence_summary"],
        )

        self.assertEqual(
            first_pair["aggregation"],
            second_pair["aggregation"],
        )

    # ----------------------------------------------------
    # TEST 5: Input immutability
    # ----------------------------------------------------

    def test_input_immutability(self):

        source = self.build_result()

        original = copy.deepcopy(source)

        self.aggregator.aggregate(source)

        self.assertEqual(
            source,
            original,
        )

    # ----------------------------------------------------
    # TEST 6: Evidence statistics
    # ----------------------------------------------------

    def test_evidence_statistics(self):

        result = self.aggregator.aggregate(
            self.build_result()
        )

        pair = result["results"][0]

        summary = pair["evidence_summary"]

        self.assertEqual(
            summary["evidence_count"],
            2,
        )

        self.assertEqual(
            summary["fact_count"],
            2,
        )

        self.assertEqual(
            summary["path_count"],
            2,
        )

        self.assertEqual(
            summary["rule_count"],
            2,
        )

    # ----------------------------------------------------
    # TEST 7: Relationship type compatibility
    # ----------------------------------------------------

    def test_relationship_type_compatibility(self):

        result = self.aggregator.aggregate(
            self.build_result()
        )

        evidence = (
            result["results"][0]["candidates"][0]
            ["evidence_items"][0]
        )

        self.assertEqual(
            evidence["relationship_type"],
            "SIBLING",
        )

    # ----------------------------------------------------
    # TEST 8: Conflict preservation
    # ----------------------------------------------------

    def test_conflict_preservation(self):

        source = self.build_result()

        original_conflicts = [
            {
                "type": "MASTER_DATA_CONFLICT",
                "rule_ids": ["R001", "R002"],
            }
        ]

        source["results"][0]["status"] = "AMBIGUOUS"

        source["results"][0]["conflicts"] = (
            copy.deepcopy(original_conflicts)
        )

        result = self.aggregator.aggregate(source)

        pair = result["results"][0]

        self.assertEqual(
            pair["conflicts"],
            original_conflicts,
        )

        self.assertIn(
            "normalized_conflicts",
            pair,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
