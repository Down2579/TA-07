"""Allowlisted projection of the trusted ConversationPipeline output."""
import math


def fields(names, **children):
    return {**dict.fromkeys(names.split()), **children}


def select(value, spec):
    if value is None:
        return None
    if isinstance(value, list):
        return [select(item, spec) for item in value]
    if isinstance(value, dict):
        if spec is None:
            raise ValueError("Unexpected object in scalar transport field")
        return {k: select(v, spec[k]) for k, v in value.items() if k in spec}
    if spec is not None and not (spec is CONDITIONS and isinstance(value, str)):
        raise ValueError("Expected a structured transport field")
    if type(value) not in (bool, str, int, float):
        raise ValueError("Unsupported transport value")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Non-finite transport value")
    return value


META = fields("pipeline pipeline_version started_at completed_at total_stages completed_stages")
PERSON = fields("id name gender marga generasi choice person_id")
ROLE = fields("status success person_id candidate_count user_confirmed", person=PERSON, candidates=PERSON)
EXTRACTION = fields("intent ego_name target_name ego_reference target_reference question_type "
                    "needs_clarification clarification_reason context_used")
CITATION = fields("knowledge_id source_type judul sumber url status_verifikasi")
DOC = fields("id term_id judul isi kategori sumber url cakupan status_verifikasi kata_kunci")
ERROR = fields("type stage partial partial_fact_count max_results retrieved_count segment_count_lower_bound")
EDGE = fields("from_id to_id start_id end_id type source_type direction path_id source_fact_id fact_id spouse_id")
CONDITIONS = fields("relationship_type relationship_code ego_gender target_gender parent_gender relative_age "
                    "lineage generation_distance same_clan marital_relation age_relation family_side "
                    "reference_id reference_order relative_order")
PROOF = fields("ego_id target_id source_fact_id fact_id path_id node_ids directions edge_types source_types "
               "relationship_code relationship_codes lineage ego_gender target_gender parent_id parent_gender "
               "parent_sibling_gender common_father_id shared_parent_id sibling_id cousin_id cousin_gender "
               "reference_id reference_order relative_id relative_order relative_age ito_person_id adult_group "
               "adult_term_id adult_rule_id generation_distance marital_relation spouse_id ego_parent_id "
               "common_ancestor_id parent_sibling_id branch husband_id wife_id sister_id wife_birth_order sister_birth_order",
               witnesses=fields("", marriage=EDGE, aunt_parent=EDGE, husband_parent=EDGE),
               edges=EDGE, marriage=EDGE, marriages=EDGE, parent_edge=EDGE,
               adult_support_paths=fields("source_fact_id path_id prefix_path_id node_ids", edges=EDGE))
HIT = fields("term_id rule_id fact_id source_fact_id path_id ego_id target_id priority status matched provisional "
             "relationship_type relationship_type_code validation_status term_validation_status "
             "missing_fields mismatched_fields reason node_ids directions steps rule_sources term_sources sibling_child_path_issue",
             roles=CONDITIONS, conditions=CONDITIONS, matched_conditions=CONDITIONS)
SUMMARY = fields("fact_ids rule_ids path_ids fact_count rule_count path_count evidence_count raw_evidence_count "
                 "candidate_count conflict_count relationship_types relationship_type_codes",
                 matched_conditions=CONDITIONS)
TERM = fields("term_id term_name aliases description validation_status sources")
CANDIDATE = {**TERM, **SUMMARY, **HIT, "evidence": HIT, "evidence_items": HIT, "evidence_summary": SUMMARY}
DECISION = fields("selected_term selected_term_id selected_term_name candidate_count alternative_term_ids "
                  "verification_status evidence_count", candidates=CANDIDATE, selected_term_detail=CANDIDATE,
                  selected_term_master_data=TERM, alternative_terms=CANDIDATE, evidence=SUMMARY,
                  evidence_summary=SUMMARY, evidence_items=HIT, incomplete=HIT, unresolved=HIT, ineligible=HIT,
                  conflicts=fields("type term_ids cousin_ids message"),
                  provisional=fields("status basis verified same_clan scope selected_term selected_term_id "
                                     "selected_term_name required_clarification", candidates=CANDIDATE))
RETRIEVAL = fields("retrieval_status analysis_status mapping_status birth_order_status inference_status "
                   "source ego_id target_id")
ENGINE = fields("name version master_engine master_engine_version")
ENGINE_INFO = fields("pipeline pipeline_version rule_engine_version", rule_engine=ENGINE)
PAIR = fields("success status ego_id target_id retrieval_status", result=DECISION, error=ERROR,
              metadata=META, provenance=RETRIEVAL, engine=ENGINE_INFO,
              stages=fields("", family_retrieval=fields("success status evidence_complete",
                           summary=fields("truncated max_results retrieved_count segment_count_lower_bound"))),
              summary=fields("input_fact_count valid_fact_count invalid_fact_count pair_count unpaired_fact_count"))
CATEGORIES = ("verified", "term_mismatch", "incomplete", "ambiguous", "failed", "unresolved")
ROW = fields("target_id inferred_term_id inference_status verification_status reason rule_ids fact_ids path_ids",
             evidence=HIT)
REVERSE = fields("ego_id requested_term_id discovery_status overall_status reason discovery_complete "
                 "verification_complete candidate_count verified_count",
                 **{category + "_candidates": ROW for category in CATEGORIES})
CONTEXT = fields("ego_id ego_name target_id target_name term_id term_name inference_status fact_ids path_ids",
                 witnesses=HIT)
RESULT = fields("success status question message answer overall_status previous_question previous_status "
                "previous_result contextual", metadata=META, error=ERROR, inference=PAIR,
                evidence=SUMMARY, evidence_items=HIT, previous_references=HIT, reverse_lookup=REVERSE,
                extraction=EXTRACTION, parser=fields("status version", extraction=EXTRACTION),
                entities=fields("ego_id target_id", ego=ROLE, target=ROLE),
                clarification=fields("required reason role ambiguous_roles candidate_count cancel_supported cancelled",
                                     options=PERSON, missing=fields("ego target")),
                response=fields("success source model fallback_used version context_sufficient generator_version "
                                "used_knowledge_ids", sources=CITATION),
                knowledge=fields("count used_knowledge_ids", sources=CITATION, results=DOC),
                explanation=fields("answer source validation model", context=CONTEXT),
                system_provenance=fields("question_parser entity_resolver entity_disambiguator inference_pipeline "
                                         "response_generator knowledge_source rule_engine_authoritative "
                                         "knowledge_base rule_engine_used", rule_engine=ENGINE_INFO))


def bind(hit, ego, target):
    for k, expected in (("ego_id", ego), ("target_id", target)):
        if expected is not None:
            if hit.get(k, expected) != expected:
                raise ValueError("Witness belongs to another pair")
            hit[k] = expected


def project_result(raw):
    # Proof names come from the evaluator's domain-specific evidence payloads.
    result = select(raw, RESULT)
    entities = result.get("entities") or {}
    pair = result.get("inference") or {}
    provenance = pair.get("provenance") or {}
    explained = (result.get("explanation") or {}).get("context") or {}

    def endpoint(role):
        values = {v for v in (entities.get(role + "_id"), (entities.get(role) or {}).get("person_id"),
                               pair.get(role + "_id"), provenance.get(role + "_id"),
                               explained.get(role + "_id")) if v is not None}
        if len(values) > 1:
            raise ValueError("Inconsistent pair identity")
        return next(iter(values), None)
    ego, target = endpoint("ego"), endpoint("target")
    facts = ((raw.get("inference") or {}).get("stages") or {}).get("family_retrieval") or {}
    source_pairs = {f["fact_id"]: (f.get("ego_id"), f.get("target_id"), f.get("path_id"))
                    for f in facts.get("facts", []) if f.get("fact_id")}

    def enrich(src, dst, spec, left, right):
        if isinstance(dst, list):
            for old, new in zip(src, dst):
                enrich(old, new, spec, left, right)
        elif isinstance(dst, dict):
            if spec is ROW:
                right = dst.get("target_id")
            elif spec is REVERSE:
                left = dst.get("ego_id")
            elif spec is CONTEXT:
                bind(dst, left, right)
                left, right = dst.get("ego_id"), dst.get("target_id")
            if spec is HIT:
                bind(dst, left, right)
                fid = dst.get("source_fact_id") or dst.get("fact_id")
                if fid in source_pairs:
                    src_ego, src_target, path = source_pairs[fid]
                    bind(dst, src_ego, src_target)
                    if dst.get("path_id", path) != path:
                        raise ValueError("Witness path disagrees with its source fact")
                    dst.setdefault("source_fact_id", fid)
                for key in PUBLIC_PROOFS:
                    if key in src:
                        proof = select(src[key], PROOF)
                        if proof is not None:
                            bind(proof, dst.get("ego_id"), dst.get("target_id"))
                            nodes = proof.get("node_ids")
                            if nodes:
                                bind(proof, nodes[0], nodes[-1])
                            for k in ("source_fact_id", "path_id"):
                                if k in proof and k in dst and proof[k] != dst[k]:
                                    raise ValueError("Inconsistent witness reference")
                            for subkey, subtarget in (("adult_evidence", "cousin_id"), ("ito_evidence", "ito_person_id")):
                                if subkey in src[key]:
                                    child = src[key][subkey]
                                    proof[subkey] = select(child, HIT)
                                    enrich(child, proof[subkey], HIT, proof.get("ego_id"), proof.get(subtarget))
                        dst[key] = proof
                return
            for key, value in dst.items():
                if key in spec:
                    enrich(src[key], value, spec[key], left, right)

    enrich(raw, result, RESULT, ego, target)
    if explained.get("term_id") is not None:
        for witness in explained.get("witnesses", []):
            if witness.setdefault("term_id", explained["term_id"]) != explained["term_id"]:
                raise ValueError("Explanation witness refers to another term")
    public_failure_text = {
        "Jawaban pengetahuan tidak dapat diverifikasi.",
        "Proses inferensi tidak berhasil diselesaikan.",
        "Verifikasi kandidat gagal.",
        "Pencarian kandidat gagal.",
    }
    if not result["success"] and result["message"] not in public_failure_text:
        # Dependency exceptions can embed connection URIs or raw provider responses.
        result["message"] = "TuturIn belum dapat menyelesaikan permintaan ini."
        result.pop("answer", None)
    result["answer"] = result.get("answer") or result["message"]
    response = result.get("response") or {}
    original_validation = (raw.get("response") or {}).get("validation")
    if original_validation is not None:
        response["validation"] = (select(original_validation, fields("valid reason"))
                                  if isinstance(original_validation, dict) else select(original_validation, None))
    knowledge = result.get("knowledge")
    if knowledge is not None:
        used = set(knowledge.get("used_knowledge_ids", []))
        for obj in (knowledge, response):
            if "sources" in obj:
                obj["sources"] = [s for s in obj["sources"] if s.get("knowledge_id") in used]
        if "results" in knowledge:
            knowledge["results"] = [d for d in knowledge["results"] if d.get("id") in used]
    return result


PUBLIC_PROOFS = set("affinal_path family_path ito_path grandparent_path cousin_child_path "
                    "seniority_path sibling_child_path kinship_path".split())
