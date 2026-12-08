import json
from unittest.mock import Mock

import pytest

from nlp.evidence_explanation import evidence_context, explain
from tests.test_candidate_verification import match
from tests.test_kg_rag_routing import application, reply
from tests.test_reverse_presentation import setup_lookup


def context(pair, target="T"):
    graph = pair["stages"]["family_retrieval"]
    decision = pair["result"]
    return evidence_context({"id": "E", "name": "Rini"}, {"id": target, "name": "Anton"},
                            decision["selected_term_id"], decision["selected_term_name"],
                            decision["evidence_items"], graph["facts"])


def supported(**kwargs):
    groups = json.loads(kwargs["messages"][-1]["content"])["pilihan"]
    return reply({"sentences": [options[-1] for options in groups]})


def test_multiple_biological_paths_keep_separate_identities():
    ctx = context(match("T"))
    client = Mock()
    client.chat.side_effect = supported
    out = explain(client, ctx)
    assert out["source"] == "QWEN" and len(set(ctx["path_ids"])) == len(set(ctx["fact_ids"])) == 2
    assert all(w["directions"] == ["UP", "DOWN"] for w in ctx["witnesses"])
    assert all(w["rule_id"] == "PT013-R02" for w in ctx["witnesses"])
    assert "G adalah orang tua dari Rini" in out["answer"] and "Anton adalah anak dari H" in out["answer"]


@pytest.mark.parametrize("defect", ["term", "fact", "path", "ego", "direction", "missing_source"])
def test_mismatched_binding_never_reaches_model(defect):
    pair = match("T")
    for hit in pair["result"]["evidence_items"]:
        if defect in ("term", "fact", "path"):
            hit[defect + "_id"] = "other"
        elif defect == "ego":
            hit["ito_path"]["ego_id"] = "other"
        elif defect == "direction":
            hit["ito_path"]["directions"] = ["DOWN", "UP"]
    if defect == "missing_source":
        pair["stages"]["family_retrieval"]["facts"] = []
    client = Mock()
    out = explain(client, context(pair))
    assert out["validation"] == "NO_BOUND_PATH" and out["context"]["witnesses"] == []
    client.chat.assert_not_called()


@pytest.mark.parametrize("unsupported", ["Rini menyapa Anton sebagai Pariban.",
    "Anton adalah orang tua dari G.", "Anton merupakan kakak tertua Rini."])
def test_valid_json_with_unsupported_claim_rejected(unsupported):
    client = Mock()
    def forged(**kwargs):
        lines = json.loads(supported(**kwargs)["content"])["sentences"]
        lines[-1] = unsupported
        return reply({"sentences": lines})
    client.chat.side_effect = forged
    out = explain(client, context(match("T")))
    assert client.chat.call_count == 2 and out["validation"] == "UNSUPPORTED_CLAIMS"
    assert out["source"] == "DETERMINISTIC" and unsupported not in out["answer"]


def test_direct_and_followup_explain_same_affinal_path():
    app, resolver, _ = application()
    client = app.response_generator.ollama_client
    client.chat.side_effect = supported
    session = {}
    first = app.run("Jelaskan hubungan Ama Very dengan Ama Qelyn.", session)
    follow = app.run("Mengapa dia disebut Tunggane?", session)
    assert first["explanation"] == follow["explanation"]
    ctx = follow["explanation"]["context"]
    witness, = ctx["witnesses"]
    assert ctx["term_id"] == "PT027" and witness["directions"] == ["SPOUSE", "UP", "DOWN"]
    assert "P205 adalah pasangan dari Ama Very" in follow["answer"]
    resolver.resolve_many.assert_called_once()


def test_numbered_reverse_uses_only_selected_person_and_recovers_from_model_failure():
    app, resolver = setup_lookup()
    resolver.names_by_id.return_value = {"Z": "Dian", "B": "Dian"}
    verification = app.candidate_verifier.verify.return_value
    verification["requested_term_id"] = "PT013"
    for row in verification["verified_candidates"]:
        row.update(inferred_term_id="PT013", evidence=match(row["target_id"])["result"]["evidence_items"])
    client = app.response_generator.ollama_client
    client.chat.side_effect = ConnectionError()
    session = {}
    app.run("Siapa saja Ito dari Rini?", session)
    assert app.run("Jelaskan hasil untuk Dian", session)["status"] == "NEEDS_CLARIFICATION"
    result = app.run("Jelaskan hasil nomor 3", session)
    detail = result["explanation"]
    assert detail["context"]["target_id"] == "B"
    assert detail["context"]["path_ids"] and all(w["node_ids"][-1] == "B" for w in detail["context"]["witnesses"])
    assert detail["validation"] == "GENERATION_ERROR" and detail["source"] == "DETERMINISTIC"
    client.chat.side_effect = supported
    follow = app.run("Mengapa orang tersebut termasuk Ito?", session)
    assert follow["explanation"]["context"] == detail["context"] and follow["explanation"]["source"] == "QWEN"
    app.candidate_verifier.verify.assert_called_once()
