"""Sequential reverse lookup over authoritative pairwise inference results."""
from copy import deepcopy
import logging

from domain.affinal import _bound_witness
from pipeline.inference_pipeline import InferencePipeline
from tuturin_rule_engine import RuleRepository


logger = logging.getLogger(__name__)
CATEGORIES = ("VERIFIED", "TERM_MISMATCH", "INCOMPLETE", "AMBIGUOUS", "FAILED", "UNRESOLVED")


class PairwiseCandidateVerifier:
    def __init__(self, family_retriever, inference_pipeline=None):
        self.retriever = family_retriever
        self.pipeline = inference_pipeline if inference_pipeline is not None else InferencePipeline(family_retriever)
        self.repository = RuleRepository()

    def _supports_selection(self, ego, target, term, hits, graph):
        if not hits or graph.get("success") is not True or graph.get("evidence_complete") is not True:
            return False
        if graph.get("status") != "PATHS_FOUND" or graph.get("summary", {}).get("truncated"):
            return False
        sources = {fact["fact_id"]: fact for fact in graph["facts"]}
        for hit in hits:
            rule = self.repository.get_rule(hit.get("rule_id"))
            source_id = hit.get("source_fact_id") or hit.get("fact_id")
            fact = sources.get(source_id)
            if not rule or rule["term_id"] != term or hit.get("relationship_type") != rule["relationship_type"]:
                return False
            if (hit.get("status") != "MATCH" or hit.get("matched") is not True or hit.get("provisional")
                    or not fact or (fact["ego_id"], fact["target_id"]) != (ego, target)
                    or hit.get("path_id") != fact["path_id"]
                    or hit.get("fact_id") not in (source_id, f"{source_id}::CANDIDATE::{rule['relationship_type']}")
                    or not _bound_witness(fact)):
                return False
            for key, proof in hit.items():
                if key.endswith("_path") and isinstance(proof, dict):
                    for field, expected in (("ego_id", ego), ("target_id", target),
                                            ("path_id", fact["path_id"]), ("node_ids", fact["path"]["node_ids"])):
                        if field in proof and proof[field] != expected:
                            return False
        return True

    def _classify(self, ego, target, requested, pair, row):
        status = row["inference_status"] = pair.get("status")
        if pair.get("success") is False:
            return "FAILED", pair.get("retrieval_status") or (pair.get("error") or {}).get("type") or status
        if pair.get("success") is not True or (pair.get("ego_id"), pair.get("target_id")) != (ego, target):
            return "UNRESOLVED", "INVALID_PAIR_RESULT"
        decision = pair.get("result", {})
        term = row["inferred_term_id"] = decision.get("selected_term_id")
        items = decision.get("evidence_items", [])
        if not isinstance(items, list) or not all(isinstance(x, dict) for x in items):
            return "UNRESOLVED", "INVALID_EVIDENCE_ITEMS"
        row["evidence"] = deepcopy(items)
        for field in ("rule_id", "fact_id", "path_id"):
            row[field + "s"] = sorted({h[field] for h in items if isinstance(h.get(field), str) and h[field]})
        if status == "AMBIGUOUS":
            return "AMBIGUOUS", status
        if status in {"INCOMPLETE", "NO_GRAPH_FACTS", "UNVERIFIED_KINSHIP"}:
            return "INCOMPLETE", status
        if status != "MATCH_FOUND":
            return "UNRESOLVED", status or "UNKNOWN_STATUS"
        selected = [h for h in items if h.get("term_id") == term]
        winners = [c for c in decision["candidates"] if c["term_id"] == term]
        graph = pair["stages"]["family_retrieval"]
        # Check the envelope against the resolver's own decision, including any
        # domain-specific witness. The mapper may enrich a hit with extra fields.
        detail = decision.get("selected_term_detail") or {}
        raw_hits = detail.get("evidence") or []
        if (not self.repository.get_term(term) or len(winners) != 1
                or detail.get("term_id") != term or len(raw_hits) != len(selected)
                or not all(all(hit.get(k) == value for k, value in raw.items())
                           for raw, hit in zip(raw_hits, selected))
                or winners[0].get("status") != "MATCH_FOUND" or winners[0].get("evidence_items") != selected
                or not self._supports_selection(ego, target, term, selected, graph)):
            return "UNRESOLVED", "UNSUPPORTED_SELECTION"
        if term == requested:
            return "VERIFIED", "SELECTED_REQUESTED_TERM"
        return "TERM_MISMATCH", "SELECTED_OTHER_TERM"

    def _verify_one(self, ego, target, requested):
        row = dict(target_id=target, inferred_term_id=None, inference_status=None,
                   rule_ids=[], fact_ids=[], path_ids=[], evidence=[])
        try:
            pair = self.pipeline.run(ego_id=ego, target_id=target)
        except Exception as exc:
            logger.exception("Pairwise inference failed for %s -> %s", ego, target)
            status, reason = "FAILED", type(exc).__name__
        else:
            try:
                status, reason = self._classify(ego, target, requested, pair, row)
            except (AttributeError, TypeError, ValueError, KeyError, IndexError):
                status, reason = "UNRESOLVED", "INVALID_PAIR_RESULT"
        return dict(row, verification_status=status, reason=reason)

    def verify(self, ego_id: str, requested_term_id: str, *, max_candidates=None) -> dict:
        """Verify a canonical term ID; only conclusive outcomes can complete the search."""
        if not isinstance(ego_id, str) or not ego_id.strip():
            raise ValueError("ego_id harus berupa ID nonkosong.")
        ego_id = ego_id.strip()
        if not isinstance(requested_term_id, str) or not self.repository.get_term(requested_term_id):
            raise ValueError("requested_term_id harus merupakan ID istilah kanonis.")
        if max_candidates is not None and (type(max_candidates) is not int or max_candidates < 1):
            raise ValueError("max_candidates harus berupa integer positif.")
        out = {s.lower() + "_candidates": [] for s in CATEGORIES}
        out.update(ego_id=ego_id, requested_term_id=requested_term_id, discovery_status="FAILED",
                   discovery_complete=False, candidate_count=0, verified_count=0,
                   verification_complete=False, overall_status="FAILED", reason="INVALID_DISCOVERY_RESULT")
        try:
            discovery = self.retriever.discover_candidates(ego_id, max_candidates=max_candidates)
        except Exception as exc:
            logger.exception("Candidate discovery failed for %s", ego_id)
            out["reason"] = type(exc).__name__
            return out
        if not isinstance(discovery, dict) or discovery.get("ego_id") != ego_id:
            return out
        status = out["discovery_status"] = discovery.get("status")
        if status == "FAILED":
            out["reason"] = discovery.get("reason") or "DISCOVERY_FAILED"
            return out
        ids = discovery.get("target_ids")
        if (status not in {"EMPTY", "COMPLETED", "PARTIAL"} or not isinstance(ids, list)
                or not all(isinstance(t, str) and t.strip() for t in ids)):
            return out
        targets = sorted(set(ids) - {ego_id})
        consistent = (len(targets) == len(ids) == discovery.get("candidate_count")
                      and (status == "PARTIAL" or bool(targets) == (status == "COMPLETED")))
        complete = status in {"COMPLETED", "EMPTY"} and discovery.get("discovery_complete") is True and consistent
        out.update(discovery_complete=complete, candidate_count=len(targets))
        for target in targets:
            row = self._verify_one(ego_id, target, requested_term_id)
            out[row["verification_status"].lower() + "_candidates"].append(row)
        out["verified_count"] = len(out["verified_candidates"])
        conclusive = out["verified_count"] + len(out["term_mismatch_candidates"])
        if complete and conclusive == len(targets):
            out.update(verification_complete=True, overall_status="COMPLETED",
                       reason="MATCHES_FOUND" if out["verified_count"] else "NO_MATCHES")
        else:
            out.update(overall_status="PARTIAL", reason=discovery.get("reason") or
                       ("INCOMPLETE_DISCOVERY" if not complete else "INCONCLUSIVE_PAIRS"))
        return out
