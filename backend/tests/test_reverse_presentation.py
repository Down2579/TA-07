from unittest.mock import MagicMock, Mock

import pytest

from graph.entity_resolver import EntityResolver
from tests.test_kg_rag_routing import application


def setup_lookup(complete=False):
    app, resolver, _ = application()
    resolver.resolve.return_value = {"status": "RESOLVED", "person_id": "E", "person": {"name": "Rini"}}
    resolver.names_by_id.return_value = {"B": "Berta", "Z": "Rosa"}
    rows = [dict(target_id=k, inferred_term_id="PT015", verification_status="VERIFIED",
                 rule_ids=["rule" + k], fact_ids=["fact" + k], path_ids=["path" + k])
            for k in ["Z", "A", "B"]]
    result = dict(ego_id="E", requested_term_id="PT015", verified_count=3,
                  verified_candidates=rows, term_mismatch_candidates=[{"target_id": "mismatch"}],
                  discovery_complete=True, verification_complete=complete,
                  candidate_count=4 if complete else 8, overall_status="COMPLETED" if complete else "PARTIAL")
    for category in ("incomplete", "ambiguous", "failed", "unresolved"):
        result[category + "_candidates"] = [] if complete else [{"target_id": "excluded-" + category}]
    app.candidate_verifier = Mock()
    app.candidate_verifier.verify.return_value = result
    return app, resolver


@pytest.mark.parametrize("complete", [True, False])
def test_order_counts_and_scope(complete):
    app, resolver = setup_lookup(complete)
    out = app.run("Siapa saja Pariban dari Rini?", {})
    resolver.names_by_id.assert_called_once_with(["Z", "A", "B"])
    answer = out["answer"]
    assert "1. Rosa\n2. Nama tidak tersedia (A)\n3. Berta" in answer
    assert "excluded-" not in answer and "mismatch" not in answer
    assert f"Kandidat diperiksa: {4 if complete else 8}" in answer
    assert f"Belum dapat dipastikan: {0 if complete else 4}" in answer
    assert "Terverifikasi dengan istilah lain: 1" in answer
    assert "Penemuan kandidat dalam jangkauan pencarian: selesai" in answer
    assert out["overall_status"] == ("COMPLETED" if complete else "PARTIAL")


def test_explain_by_name_keeps_original_row_and_avoids_new_reads():
    app, resolver = setup_lookup()
    ctx = {}
    app.run("Siapa saja Pariban dari Rini?", ctx)
    answer = app.run("Jelaskan hasil untuk Berta.", ctx)["answer"]
    assert all(s in answer for s in ("Rini", "Berta", "ruleB", "factB", "pathB"))
    assert "factZ" not in answer
    assert ctx["conversation"]["reverse_lookup"]["ego"]["id"] == "E"
    app.candidate_verifier.verify.assert_called_once()
    resolver.names_by_id.assert_called_once()


def test_same_display_name_requires_selection():
    app, resolver = setup_lookup()
    resolver.names_by_id.return_value = {"B": "Sari", "Z": "Sari"}
    ctx = {}
    app.run("Siapa saja Pariban dari Rini?", ctx)
    assert app.run("Jelaskan hasil untuk Sari", ctx)["status"] == "NEEDS_CLARIFICATION"
    assert "pathB" in app.run("Jelaskan hasil nomor 3", ctx)["answer"]


def test_failed_name_query_preserves_verified_count():
    app, resolver = setup_lookup()
    resolver.names_by_id.side_effect = ConnectionError()
    out = app.run("Siapa Pariban dari Rini?", {})
    assert out["answer"].count("Nama tidak tersedia") == 3 and out["reverse_lookup"]["verified_count"] == 3


def test_resolver_batch_only_exact_unique_person_ids():
    conn = MagicMock()
    session = conn.session.return_value.__enter__.return_value
    session.run.return_value = [{"id": "C", "name": "  Nama C "}, {"id": "D", "name": " "}]
    resolver = EntityResolver(conn)
    assert resolver.names_by_id([]) == {}
    assert resolver.names_by_id(["D", "C", "C"]) == {"C": "Nama C"}
    session.run.assert_called_once()
    query, = session.run.call_args.args
    assert "IN $ids" in query and "matches = 1" in query
    assert session.run.call_args.kwargs == {"ids": ["D", "C"]}


def test_reverse_writer_cannot_promote_a_candidate_or_replace_evidence():
    from copy import deepcopy
    from tests.test_candidate_verification import match
    from tests.test_kg_rag_routing import reply

    app, resolver = setup_lookup()
    verification = app.candidate_verifier.verify.return_value
    verification["requested_term_id"] = "PT013"
    for row in verification["verified_candidates"]:
        row.update(inferred_term_id="PT013", evidence=match(row["target_id"])["result"]["evidence_items"])
    expected = deepcopy(verification)
    resolver.names_by_id.side_effect = ConnectionError()
    writer = app.response_generator.ollama_client
    writer.chat.return_value = reply({"sentences": ["excluded-incomplete juga terverifikasi."] * 3})

    result = app.run("Siapa saja Ito dari Rini?", {})
    assert writer.chat.called and result["response"]["validation"] == "UNSUPPORTED_CLAIMS"
    assert result["response"]["fallback_used"] and result["response"]["source"] == "DETERMINISTIC"
    assert result["overall_status"] == "PARTIAL" and result["reverse_lookup"] == expected
    assert "excluded-incomplete" not in result["answer"]
    assert result["answer"].count("Nama tidak tersedia") == expected["verified_count"]
    assert "PT013-R02" in result["answer"]
