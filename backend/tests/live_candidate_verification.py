"""Explicit read-only tarombo acceptance test: pytest -s tests/live_candidate_verification.py."""
from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.candidate_verification import CATEGORIES, PairwiseCandidateVerifier


def test_p056_ito():
    with Neo4jConnection() as connection:
        out = PairwiseCandidateVerifier(FamilyRetriever(connection)).verify("P056", "PT013")
    counts = {s: len(out[s.lower() + "_candidates"]) for s in CATEGORIES}
    print(counts, out["overall_status"], out["reason"])
    print("Verified IDs:", [row["target_id"] for row in out["verified_candidates"]])
    print("Unresolved:", [(row["target_id"], row["reason"]) for row in out["unresolved_candidates"]])
    assert out["discovery_complete"] and sum(counts.values()) == out["candidate_count"] == 96
    rows = {r["target_id"]: r for s in CATEGORIES for r in out[s.lower() + "_candidates"]}
    for target, category, term, rule in [("P168", "VERIFIED", "PT013", "PT013-R02"),
                                         ("P169", "VERIFIED", "PT013", "PT013-R02"),
                                         ("P187", "TERM_MISMATCH", "PT003", "PT003-R01")]:
        row = rows[target]
        assert (row["verification_status"], row["inferred_term_id"]) == (category, term)
        assert rule in row["rule_ids"] and row["fact_ids"] and row["path_ids"]
    assert out["verification_complete"] == (counts["VERIFIED"] + counts["TERM_MISMATCH"] == len(rows))
