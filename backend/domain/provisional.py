"""Provisional kinship candidates; never confirm terms without genealogy."""
from __future__ import annotations
from typing import Any

SUPPORTED_CLANS = {"MANURUNG", "SIHOMBING"}


def _text(value: Any) -> str:
    return str(value).strip().upper() if value is not None else ""


def _clan(person: dict) -> str:
    return _text(person.get("marga") or person.get("clan"))


def possibilities_from_clan(ego: dict, target: dict) -> dict:
    """Candidates for UI only; not a call to RuleEngine.infer.

    A matching clan is not proof of siblinghood or kinship position.
    The candidate list is explicitly conditional and has no path IDs.
    """
    ego = ego if isinstance(ego, dict) else {}
    target = target if isinstance(target, dict) else {}
    ec, tc = _clan(ego), _clan(target)
    in_scope = ec in SUPPORTED_CLANS or tc in SUPPORTED_CLANS
    base = {
        "status": "NO_GRAPH_FACTS",
        "candidates": [], "selected_term": None,
        "selected_term_id": None, "selected_term_name": None,
        "basis": "MARGA_ONLY", "verified": False,
        "same_clan": bool(ec and tc and ec == tc),
        "scope": "IN_SCOPE" if in_scope else "OUT_OF_SCOPE_OR_UNKNOWN",
        "required_clarification": [
            "Siapa orang tua dari masing-masing individu?",
            "Apakah ada hubungan saudara, pasangan, atau jalur tarombo yang tercatat?",
        ],
    }
    if not in_scope or not (ec and tc and ec == tc):
        return base

    base["status"] = "UNVERIFIED_KINSHIP"
    return base
