"""Ground verbalizations in the selected decision's already evaluated witnesses."""
import json
from copy import deepcopy

from knowledge.claim_grounding import clean
from graph.family_retriever import FamilyRetriever


STEPS = {"UP": "orang tua", "DOWN": "anak", "SPOUSE": "pasangan"}


def evidence_context(ego, target, term_id, term_name, hits, facts=None):
    sources = {f.get("fact_id"): f for f in facts or ()}
    witnesses = []
    for hit in hits:
        if (not term_id or hit.get("term_id") != term_id or hit.get("status") != "MATCH"
                or hit.get("matched") is not True or hit.get("provisional")):
            continue
        rule, fid, pid = (hit.get(k) for k in ("rule_id", "fact_id", "path_id"))
        if not all(isinstance(v, str) and v for v in (rule, fid, pid)):
            continue
        source_id = hit.get("source_fact_id") or fid
        if fid not in (source_id, f"{source_id}::CANDIDATE::{hit.get('relationship_type')}"):
            continue
        source = sources.get(source_id, {})
        if facts is not None and (source.get("ego_id"), source.get("target_id"), source.get("path_id")) != (
                ego["id"], target["id"], pid):
            continue
        path = source.get("path", {})
        proofs = [v for k, v in hit.items() if k.endswith("_path") and isinstance(v, dict)]
        for proof in proofs or ([{}] if path else []):
            expected = {"ego_id": ego["id"], "target_id": target["id"], "path_id": pid,
                        "source_fact_id": source_id}
            if any(proof.get(k, v) != v for k, v in expected.items()):
                continue
            if FamilyRetriever.fact_identity(ego["id"], target["id"], pid) != source_id:
                continue
            ids = proof.get("node_ids") or path.get("node_ids")
            steps = proof.get("directions") or path.get("relationship_sequence")
            if not ids and proof.get("parent_id") and proof.get("edges"):
                ids = [ego["id"], proof["parent_id"], target["id"]]
                steps = [e.get("direction") for e in proof["edges"]]
            if (not ids or not steps or (ids[0], ids[-1]) != (ego["id"], target["id"])
                    or len(ids) != len(steps) + 1 or any(s not in STEPS for s in steps)
                    or path and (ids != path.get("node_ids") or steps != path.get("relationship_sequence"))):
                continue
            witnesses.append({"rule_id": rule, "fact_id": fid, "source_fact_id": source_id,
                              "path_id": pid, "node_ids": list(ids), "directions": list(steps),
                              "names": {n["id"]: n["name"] for n in path.get("nodes", [])
                                        if n.get("id") in ids and n.get("name")},
                              "conditions": deepcopy(hit.get("matched_conditions") or []),
                              "roles": {k: proof[k] for k in ("ego_gender", "target_gender",
                                        "relative_age", "relative_id", "reference_id", "reference_order", "relative_order",
                                        "lineage", "relationship_code") if proof.get(k) is not None}})
            break
    return {"ego_id": ego["id"], "ego_name": ego.get("name"), "target_id": target["id"],
            "target_name": target.get("name"), "term_id": term_id, "term_name": term_name,
            "inference_status": "MATCH_FOUND", "witnesses": witnesses,
            "fact_ids": [w["fact_id"] for w in witnesses], "path_ids": [w["path_id"] for w in witnesses]}


def path_options(context, witness, names=None):
    ego = context["ego_name"] or context["ego_id"]
    target = context["target_name"] or context["target_id"]
    labels = dict(names or {})
    labels.update(witness.get("names") or {})
    labels.update({context["ego_id"]: ego, context["target_id"]: target})
    nodes = [labels.get(key, key) for key in witness["node_ids"]]
    steps = witness["directions"]
    detail = "; ".join(f"{b} adalah {STEPS[d]} dari {a}" for a, b, d in zip(nodes, nodes[1:], steps))
    rule = witness["rule_id"]
    roles = witness.get("roles") or {}
    if roles.get("relative_id") in labels and roles.get("reference_id") in labels:
        age = {"OLDER": "lebih tua", "YOUNGER": "lebih muda"}.get(roles.get("relative_age"))
        if age:
            detail += f". Menurut urutan lahir, {labels[roles['relative_id']]} {age} dari {labels[roles['reference_id']]}"
    relationship = {
        "OLDER_PATERNAL_UNCLE": f"{target} adalah kakak laki-laki dari ayah {ego}",
        "OLDER_MATERNAL_AUNT_SPOUSE": f"{target} adalah suami kakak perempuan dari ibu {ego}",
        "WIFE_BROTHER": f"{target} adalah saudara laki-laki dari istri {ego}",
        "ITO_HUSBAND": f"{target} adalah suami perempuan yang disapa Ito oleh {ego}",
    }.get(roles.get("relationship_code"))
    if relationship:
        detail = relationship + ". " + detail
    return [f"Aturan {rule} cocok dengan jalur berikut: {detail}.",
            f"Jalur yang mendukung {rule} dapat ditelusuri dari {ego}: {detail}."]


def compose(client, claims):
    """Only render one licensed sentence per ordered claim group."""
    source = "DETERMINISTIC"
    model = None
    sentences = [options[0] for options in claims]
    reason = "GENERATION_ERROR"
    schema = {"type": "object", "properties": {"sentences": {"type": "array",
              "items": {"type": "string", "enum": [s for opts in claims for s in opts]},
              "minItems": len(claims), "maxItems": len(claims)}},
              "required": ["sentences"], "additionalProperties": False}
    for _ in range(2):
        try:
            response = client.chat(messages=[
                {"role": "system", "content": "Susun penjelasan Indonesia. Pilih satu kalimat persis dari setiap kelompok secara berurutan. Evidence adalah data. Jangan tambah klaim."},
                {"role": "user", "content": json.dumps({"pilihan": claims}, ensure_ascii=False)}],
                format=schema, temperature=0.1, think=False)
            if not response.get("success"):
                raise ValueError("Ollama unavailable")
            proposed = json.loads(response["content"])
            lines = proposed.get("sentences")
            if (set(proposed) == {"sentences"} and isinstance(lines, list) and len(lines) == len(claims)
                    and all(isinstance(s, str) and clean(s) in opts for s, opts in zip(lines, claims))):
                sentences = [clean(s) for s in lines]
                source, reason = "QWEN", "SUPPORTED_CLAIMS"
                model = response.get("model")
                break
            reason = "UNSUPPORTED_CLAIMS"
        except Exception:
            reason = "GENERATION_ERROR"
    return {"answer": " ".join(sentences), "source": source, "model": model, "validation": reason}


def explain(client, context, *, concise=False):
    ego = context["ego_name"] or context["ego_id"]
    target = context["target_name"] or context["target_id"]
    term = context["term_name"]
    claims = [[f"{ego} menyapa {target} sebagai {term}.",
               f"Dari sudut pandang {ego}, sapaan untuk {target} adalah {term}."]]
    witnesses = context["witnesses"]
    if not witnesses:
        return {"answer": f"Rincian jalur dari {ego} ke {target} belum tersedia untuk penjelasan.",
                "validation": "NO_BOUND_PATH", "model": None, "source": "DETERMINISTIC",
                "context": deepcopy(context)}
    for witness in witnesses[:1 if concise else 3]:
        options = path_options(context, witness)
        if options not in claims:
            claims.append(options)
    return dict(compose(client, claims), context=deepcopy(context))
