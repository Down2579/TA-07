"""Session-local reference resolution. Only the inference pipeline produces evidence."""
import re

from nlp.relationship_query_normalizer import CONCEPTS
from nlp.evidence_explanation import evidence_context


ROLES = ("ego", "target")
PRONOUN = r"(?:dia|beliau|orang itu|orang tersebut)"
EXPLANATION = r"(?:(?:kenapa|mengapa) (?:disebut )?(?:begitu|demikian)|apa (?:dasar|bukti yang mendasari) hubungan (?:itu|tersebut))"


def interpret(question, state):
    """Return a contextual action and its role bindings, or defer to QuestionParser."""
    text = question.strip(" ?!.")
    q = text.casefold()
    pair = state.get("people", {})
    if re.fullmatch(EXPLANATION, q):
        return ("explain" if state.get("inference") and pair else "clarify"), {}
    if re.fullmatch(PRONOUN, q):
        return "clarify", {}
    if q in {"mereka", "apa hubungan mereka", "bagaimana hubungan mereka"}:
        return ("infer" if pair else "clarify"), dict(pair)

    both = re.fullmatch(r"kalau (.+?) dengan (.+)", text, re.I)
    target = re.fullmatch(r"(?:kalau|bagaimana) dengan (.+)", text, re.I)
    ego = re.fullmatch(r"(?:ganti ego(?: menjadi)?|kalau egonya) (.+)", text, re.I)
    correction = re.fullmatch(r"(?:maksud saya|koreksi(?: target)?|ganti target(?: menjadi)?)[:,]? (.+)", text, re.I)
    if not any((both, target, ego, correction)):
        return None, {}
    bindings = dict(pair)
    role = "ego" if ego else "target"
    if correction and state.get("choice") and q.startswith("maksud saya"):
        role = state["choice"]["role"]
    changes = dict(zip(ROLES, both.groups())) if both else {role: (ego or target or correction)[1]}
    for role, name in changes.items():
        name = name.strip()
        choice = state.get("choice")
        number = re.fullmatch(r"(?:nomor )?([1-9]\d*)", name, re.I)
        if number and correction and choice and choice["role"] == role:
            index = int(number[1]) - 1
            if index >= len(choice["people"]):
                return "clarify", {}
            bindings[role] = dict(choice["people"][index], user_confirmed=True)
        elif re.fullmatch(PRONOUN, name, re.I):
            if both or role not in bindings:
                return "clarify", {}
        elif name.casefold() in CONCEPTS:
            return "clarify", {}
        elif name.casefold() in {"mereka", "saya", "aku", "kamu"} or not re.fullmatch(r"[^\W\d_][\w '.-]*", name):
            return "clarify", {}
        else:
            bindings[role] = {"name": name}
    return ("infer" if len(bindings) == 2 else "clarify"), bindings


def remember(state, question, result):
    status = result["status"]
    extraction = result.get("extraction") or (result.get("parser") or {}).get("extraction") or {}
    intent = extraction.get("intent")
    if status in {"ENTITY_AMBIGUOUS", "NEEDS_CLARIFICATION"}:
        clarification = result.get("clarification") or {}
        pending = state.setdefault("clarifications", [])
        pending.append({"question": question, "role": clarification.get("role"),
                        "reason": clarification.get("reason")})
        del pending[:-10]
        intent = intent or "CLARIFICATION"
    else:
        state.pop("clarifications", None)
    state["last_turn"] = {"question": question, "intent": intent, "status": status}
    if status == "PREVIOUS_RESULT_EXPLAINED":
        state["last_turn"]["intent"] = "EXPLAIN_PREVIOUS"
        return
    previous = state.pop("people", {})
    state.pop("inference", None)
    entities = result.get("entities") or {}
    people = {}
    for role in ROLES:
        item = entities.get(role) or {}
        name = (item.get("person") or {}).get("name") or extraction.get(role + "_name")
        if item.get("status") == "RESOLVED" and item.get("person_id") and name:
            people[role] = {"id": item["person_id"], "name": name,
                            "user_confirmed": bool(item.get("user_confirmed"))}
    if len(people) != 2:
        state.pop("choice", None)
        if result.get("contextual") and previous:
            state["people"] = previous
        return
    state["people"] = people
    state["last_turn"]["intent"] = "RELATIONSHIP_QUERY"
    inference = result.get("inference") or {}
    decision = inference.get("retrieval_status") or inference.get("status") or status
    snapshot = {"question": result["question"], "status": decision}
    details = inference.get("result") or {}
    graph = (inference.get("stages") or {}).get("family_retrieval") or {}
    if decision == "INCOMPLETE":
        snapshot["graph_fact_count"] = len(graph["facts"]) if graph.get("evidence_complete") and "facts" in graph else None
        snapshot["missing"] = sorted({f for item in details.get("incomplete", [])
                                      for f in item.get("missing_fields", []) if isinstance(f, str)})
    if status == "COMPLETED" and decision == "MATCH_FOUND":
        snapshot["term"] = (inference.get("result") or {}).get("selected_term_name")
        snapshot["context"] = evidence_context(people["ego"], people["target"], details.get("selected_term_id"),
            snapshot["term"], result.get("evidence_items", []), graph.get("facts", []))
        refs = [dict(rule_id=w["rule_id"], fact_id=w["fact_id"], path_id=w["path_id"],
                     node_ids=w["node_ids"], steps=w["directions"])
                for w in snapshot["context"]["witnesses"]]
        # Older snapshots carry identifiers only. Display these as stored references.
        if not details.get("selected_term_id"):
            for hit in result.get("evidence_items", []):
                ref = {k: hit.get(k) for k in ("rule_id", "fact_id", "path_id")}
                if not hit.get("term_id") and all(isinstance(v, str) and v for v in ref.values()):
                    refs.append(dict(ref, node_ids=[], steps=[]))
        snapshot["references"] = refs
    state["inference"] = snapshot


def explanation(state):
    people, prior = state["people"], state["inference"]
    names = people["ego"]["name"] + " terhadap " + people["target"]["name"]
    if prior["status"] == "AMBIGUOUS":
        return f"Ada beberapa kemungkinan untuk {names}. Hubungan belum dapat dipastikan (AMBIGUOUS)."
    if prior["status"] == "INCOMPLETE":
        count = prior.get("graph_fact_count")
        facts = f" Ditemukan {count} jalur graf." if count is not None else ""
        missing = ", ".join(prior.get("missing", []))
        return (f"Hubungan {names} belum dapat dipastikan (INCOMPLETE)." + facts +
                (f" Bukti yang masih kurang: {missing}." if missing else " Bukti belum cukup untuk memilih istilah."))
    if prior["status"] == "NO_MATCH":
        return f"Hubungan {names} belum dapat dijelaskan oleh aturan yang tersedia (NO_MATCH)."
    if prior.get("references") and prior.get("term"):
        proofs = []
        for ref in prior["references"]:
            path = " → ".join(ref["node_ids"]) or ref["path_id"]
            roles = {"UP": "orang tua", "DOWN": "anak", "SPOUSE": "pasangan"}
            steps = " → ".join(roles.get(step, step) for step in ref.get("steps", []))
            if steps:
                path = f"{steps} ({path})"
            proofs.append(f"{ref['rule_id']} melalui {path}")
        return f"{names} disebut {prior['term']}. Dasarnya " + ", ".join(dict.fromkeys(proofs)) + "."
    reason = ("Referensi evidence belum tersedia." if prior["status"] == "MATCH_FOUND"
              else "Hubungan belum dapat dipastikan.")
    return f"Hasil sebelumnya untuk {names} berstatus {prior['status']}. {reason}"
