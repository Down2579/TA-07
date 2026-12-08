
"""
TuturIn Inference Pipeline
Version: 4.0.0

Orchestrates:
1. FamilyRetriever
2. RelationshipAnalyzer
3. BirthOrderAnalyzer
4. RelationshipCodeMapper
5. InferenceEngine

The Master Data Rule Engine remains authoritative.

Design principles:
- No kinship rule implementation inside the pipeline.
- Preserve the contracts of all baseline components.
- Validate stage outputs before passing them forward.
- Preserve evidence and provenance.
- Support multiple facts and multiple graph paths.
- Distinguish pipeline execution status from inference status.
- Preserve evidence metadata and evidence items separately.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Dict, Optional


from graph.family_retriever import FamilyRetriever
from analyzer.relationship_analyzer import RelationshipAnalyzer
from analyzer.birth_order_analyzer import BirthOrderAnalyzer
from engine.relationship_code_mapper import RelationshipCodeMapper
from engine.inference_engine import InferenceEngine

VERSION = "4.0.0"


class InferencePipeline:
    """
    Main orchestration layer for TuturIn.

    All cultural term decisions are delegated to the
    authoritative PartuturanRuleEngine through InferenceEngine.

    The pipeline is responsible for:
    - Orchestration
    - Stage validation
    - Error handling
    - Result extraction
    - Evidence preservation
    - Provenance preservation
    """

    VERSION = "4.0.0"

    PIPELINE_NAME = "TuturIn Inference Pipeline"

    TOTAL_STAGES = 5

    STAGE_NAMES = (
        "family_retrieval",
        "relationship_analysis",
        "birth_order_analysis",
        "relationship_mapping",
        "rule_engine_inference",
    )

    def __init__(
        self,
        graph_retriever: FamilyRetriever,
        relationship_analyzer: Optional[
            RelationshipAnalyzer
        ] = None,
        birth_order_analyzer: Optional[
            BirthOrderAnalyzer
        ] = None,
        relationship_mapper: Optional[
            RelationshipCodeMapper
        ] = None,
        inference_engine: Optional[
            InferenceEngine
        ] = None,
    ):
        if graph_retriever is None:
            raise ValueError(
                "graph_retriever wajib diberikan."
            )

        self.graph_retriever = graph_retriever

        self.relationship_analyzer = (
            relationship_analyzer
            if relationship_analyzer is not None
            else RelationshipAnalyzer()
        )

        self.birth_order_analyzer = (
            birth_order_analyzer
            if birth_order_analyzer is not None
            else BirthOrderAnalyzer()
        )

        self.relationship_mapper = (
            relationship_mapper
            if relationship_mapper is not None
            else RelationshipCodeMapper()
        )

        self.inference_engine = (
            inference_engine
            if inference_engine is not None
            else InferenceEngine()
        )

    # ==================================================
    # GENERAL UTILITIES
    # ==================================================

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _is_valid_result(result: Any) -> bool:
        return isinstance(result, dict)

    @staticmethod
    def _normalize_id(value: Any) -> Optional[str]:
        """
        Normalize person ID without accepting invalid values.
        """

        if not isinstance(value, str):
            return None

        value = value.strip()

        return value if value else None

    @staticmethod
    def _safe_dict(value: Any) -> Dict[str, Any]:
        if isinstance(value, dict):
            return value

        return {}

    @staticmethod
    def _safe_list(value: Any) -> list:
        if isinstance(value, list):
            return value

        return []

    @staticmethod
    def _count_valid_dicts(items: Any) -> int:
        if not isinstance(items, list):
            return 0

        return sum(
            1 for item in items
            if isinstance(item, dict)
        )

    # ==================================================
    # EVIDENCE UTILITIES
    # ==================================================

    @staticmethod
    def _empty_evidence_metadata() -> Dict[str, Any]:
        """
        Return an empty evidence metadata structure.

        This structure represents the absence of evidence.
        It does not create or infer evidence.
        """

        return {
            "fact_ids": [],
            "path_ids": [],
            "rule_ids": [],
            "evidence_count": 0,
            "fact_count": 0,
            "path_count": 0,
            "rule_count": 0,
            "candidate_count": 0,
            "conflict_count": 0,
        }

    @staticmethod
    def _extract_evidence_items(
        pair_result: Dict[str, Any],
    ) -> list:
        """
        Extract actual evidence objects from candidates.

        Important:
        - pair_result.evidence is metadata (dict).
        - candidate.evidence_items contains evidence objects (list).

        Evidence objects are preserved without modifying their
        content or applying additional inference rules.
        """

        evidence_items = []

        candidates = pair_result.get("candidates", [])

        if not isinstance(candidates, list):
            return evidence_items

        for candidate in candidates:

            if not isinstance(candidate, dict):
                continue

            candidate_items = candidate.get(
                "evidence_items",
                [],
            )

            if not isinstance(candidate_items, list):
                continue

            for item in candidate_items:

                if isinstance(item, dict):
                    evidence_items.append(
                        deepcopy(item)
                    )

        return evidence_items

    # ==================================================
    # RESULT VALIDATION
    # ==================================================

    @staticmethod
    def _validate_success_result(
        result: Any,
        stage_name: str,
    ) -> Optional[str]:
        """
        Validate the common result contract.

        Returns:
            None when valid.
            Error description when invalid.
        """

        if not isinstance(result, dict):
            return (
                f"{stage_name} harus menghasilkan dictionary."
            )

        if result.get("success") is not True:
            return (
                f"{stage_name} tidak melaporkan "
                "keberhasilan eksekusi."
            )

        return None

    @staticmethod
    def _validate_facts_result(
        result: Dict[str, Any],
        stage_name: str,
    ) -> Optional[str]:
        """
        Validate the common facts structure.

        Empty facts are allowed only when handled by
        the appropriate pipeline stage.
        """

        facts = result.get("facts")

        if not isinstance(facts, list):
            return (
                f"{stage_name} harus menghasilkan "
                "field facts berupa list."
            )

        for index, fact in enumerate(facts):

            if not isinstance(fact, dict):
                return (
                    f"{stage_name}: fakta pada indeks "
                    f"{index} bukan dictionary."
                )

        return None

    @staticmethod
    def _validate_inference_result(
        result: Dict[str, Any],
    ) -> Optional[str]:
        """
        Validate InferenceEngine output contract.

        Expected:
            {
                success: True,
                inference: {
                    results: [...]
                }
            }
        """

        inference_data = result.get("inference")

        if not isinstance(inference_data, dict):
            return (
                "InferenceEngine tidak menghasilkan "
                "struktur inference yang valid."
            )

        results = inference_data.get("results")

        if not isinstance(results, list):
            return (
                "InferenceEngine tidak menghasilkan "
                "field inference.results berupa list."
            )

        for index, item in enumerate(results):

            if not isinstance(item, dict):
                return (
                    "InferenceEngine menghasilkan "
                    f"hasil pasangan tidak valid pada indeks {index}."
                )

        return None

    # ==================================================
    # PAIR RESULT EXTRACTION
    # ==================================================

    @staticmethod
    def _extract_pair_result(
        inference_result: Dict[str, Any],
        ego_id: str,
        target_id: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Extract the result belonging to the requested pair.

        Does not determine or modify cultural terms.
        """

        inference_data = inference_result.get(
            "inference",
            {}
        )

        if not isinstance(inference_data, dict):
            return None

        results = inference_data.get("results", [])

        if not isinstance(results, list):
            return None

        for item in results:

            if not isinstance(item, dict):
                continue

            result_ego = item.get("ego_id")
            result_target = item.get("target_id")

            if (
                result_ego == ego_id
                and result_target == target_id
            ):
                return item

        return None

    # ==================================================
    # ERROR HANDLING
    # ==================================================

    @staticmethod
    def _build_error(
        stage: str,
        message: str,
        stages: Dict[str, Any],
        started_at: Optional[str] = None,
        error_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Build a consistent pipeline failure response.
        """

        completed_stages = sum(
            1
            for value in stages.values()
            if isinstance(value, dict)
            and value.get("success") is True
        )

        return {
            "success": False,
            "status": "PIPELINE_FAILED",

            "error": {
                "stage": stage,
                "type": error_type or "STAGE_ERROR",
                "message": message,
            },

            "stages": stages,

            "metadata": {
                "pipeline_version": InferencePipeline.VERSION,
                "started_at": started_at,
                "completed_at": InferencePipeline._timestamp(),
                "completed_stages": completed_stages,
                "total_stages": InferencePipeline.TOTAL_STAGES,
            },
        }

    def _handle_exception(
        self,
        stage: str,
        exc: Exception,
        stages: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:
        """
        Centralized exception handling.
        """

        return self._build_error(
            stage=stage,
            message=str(exc),
            stages=stages,
            started_at=started_at,
            error_type=type(exc).__name__,
        )

    # ==================================================
    # STAGE VALIDATION
    # ==================================================

    def _validate_stage(
        self,
        result: Any,
        stage_name: str,
        require_facts: bool = True,
    ) -> Optional[str]:

        error = self._validate_success_result(
            result,
            stage_name,
        )

        if error:
            return error

        if require_facts:
            return self._validate_facts_result(
                result,
                stage_name,
            )

        return None

    # ==================================================
    # NO GRAPH FACTS RESPONSE
    # ==================================================

    def _build_no_graph_facts_result(
        self,
        ego_id: str,
        target_id: str,
        retrieval_result: Dict[str, Any],
        stages: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:
        """
        Return a valid execution result when no graph facts
        are available.

        This is not considered an execution failure.
        """

        from domain.provisional import possibilities_from_clan
        provisional = possibilities_from_clan(
            retrieval_result.get("ego"), retrieval_result.get("target")
        )
        empty_evidence = self._empty_evidence_metadata()
        state = provisional["status"]
        candidate_names = [x["term_name"] for x in provisional["candidates"]]
        if state == "UNVERIFIED_KINSHIP":
            explanation = (
                "Marga sama, tetapi jalur silsilah belum ditemukan. "
                + ("Kandidat bersyarat: " + ", ".join(candidate_names) + ". "
                   if candidate_names else "Belum ada istilah spesifik yang dapat disimpulkan. ")
                + "Hubungan belum terverifikasi. Mohon lengkapi orang tua dan jalur tarombo."
            )
        else:
            explanation = "Tidak ditemukan jalur hubungan yang terverifikasi dalam Knowledge Graph."

        return {
            "success": True,
            "status": state,

            "ego_id": ego_id,
            "target_id": target_id,

            "message": explanation,

            "result": {
                "selected_term": None,
                "selected_term_id": None,
                "selected_term_name": None,
                "selected_term_detail": None,
                "selected_term_master_data": None,

                "candidate_count": len(provisional["candidates"]),
                "candidates": provisional["candidates"],
                "provisional": provisional,
                "verification_status": "UNVERIFIED",

                "evidence": empty_evidence,
                "evidence_items": [],
                "evidence_summary": deepcopy(
                    empty_evidence
                ),
                "evidence_count": 0,

                "incomplete": [],
                "unresolved": [],
                "ineligible": [],
                "conflicts": [],
            },

            "stages": stages,

            "provenance": {
                "ego_id": ego_id,
                "target_id": target_id,
                "source": "NEO4J",
                "retrieval_status": retrieval_result.get(
                    "status"
                ),
                "retrieval_provenance": deepcopy(
                    self._safe_dict(
                        retrieval_result.get("provenance")
                    )
                ),
            },

            "metadata": {
                "pipeline_version": self.VERSION,
                "started_at": started_at,
                "completed_at": self._timestamp(),
                "completed_stages": 1,
                "total_stages": self.TOTAL_STAGES,
            },
        }

    # ==================================================
    # FINAL RESULT BUILDER
    # ==================================================

    def _build_final_result(
        self,
        ego_id: str,
        target_id: str,
        pair_result: Dict[str, Any],
        retrieval_result: Dict[str, Any],
        analysis_result: Dict[str, Any],
        birth_order_result: Dict[str, Any],
        mapping_result: Dict[str, Any],
        inference_result: Dict[str, Any],
        stages: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:
        """
        Build the final pipeline output.

        The authoritative inference decision is preserved.

        Evidence contract:
        - evidence: evidence metadata dictionary.
        - evidence_items: actual evidence objects.
        - evidence_summary: authoritative evidence summary.
        - evidence_count: count reported by InferenceEngine.
        """

        inference_data = self._safe_dict(
            inference_result.get("inference")
        )

        # ----------------------------------------------
        # EVIDENCE METADATA
        # ----------------------------------------------

        evidence_metadata = deepcopy(
            self._safe_dict(
                pair_result.get("evidence")
            )
        )

        if not evidence_metadata:
            evidence_metadata = (
                self._empty_evidence_metadata()
            )

        # ----------------------------------------------
        # EVIDENCE SUMMARY
        # ----------------------------------------------

        evidence_summary = deepcopy(
            self._safe_dict(
                pair_result.get("evidence_summary")
            )
        )

        # ----------------------------------------------
        # ACTUAL EVIDENCE OBJECTS
        # ----------------------------------------------

        evidence_items = self._extract_evidence_items(
            pair_result
        )

        # ----------------------------------------------
        # EVIDENCE COUNT
        # ----------------------------------------------

        evidence_count = evidence_metadata.get(
            "evidence_count",
            0,
        )

        if not isinstance(evidence_count, int):
            evidence_count = 0

        # ----------------------------------------------
        # FINAL RESULT DATA
        # ----------------------------------------------

        result_data = {
            "selected_term": pair_result.get(
                "selected_term"
            ),

            "selected_term_id": pair_result.get(
                "selected_term_id"
            ),

            "selected_term_name": pair_result.get(
                "selected_term_name"
            ),

            "selected_term_detail": pair_result.get(
                "selected_term_detail"
            ),

            "selected_term_master_data": pair_result.get(
                "selected_term_master_data"
            ),

            "candidate_count": pair_result.get(
                "candidate_count", 0,
            ),
            "alternative_terms": deepcopy(
                self._safe_list(pair_result.get("alternative_terms"))
            ),
            "alternative_term_ids": deepcopy(
                self._safe_list(pair_result.get("alternative_term_ids"))
            ),

            "candidates": deepcopy(
                self._safe_list(
                    pair_result.get("candidates")
                )
            ),

            # Evidence metadata from InferenceEngine.
            "evidence": evidence_metadata,

            # Actual evidence objects from candidates.
            "evidence_items": evidence_items,

            # Authoritative evidence summary.
            "evidence_summary": evidence_summary,

            # Count reported by the evidence metadata.
            "evidence_count": evidence_count,

            "incomplete": deepcopy(
                self._safe_list(
                    pair_result.get("incomplete")
                )
            ),

            "unresolved": deepcopy(
                self._safe_list(
                    pair_result.get("unresolved")
                )
            ),

            "ineligible": deepcopy(
                self._safe_list(
                    pair_result.get("ineligible")
                )
            ),

            "conflicts": deepcopy(
                self._safe_list(
                    pair_result.get("conflicts")
                )
            ),
        }

        # ----------------------------------------------
        # INFERENCE PROVENANCE
        # ----------------------------------------------

        inference_provenance = deepcopy(
            self._safe_dict(
                inference_result.get("provenance")
            )
        )

        # ----------------------------------------------
        # FINAL PIPELINE RESPONSE
        # ----------------------------------------------

        return {
            "success": True,

            # Pipeline execution succeeded.
            # Inference status remains authoritative.
            "status": pair_result.get(
                "status",
                "UNKNOWN",
            ),

            "ego_id": ego_id,
            "target_id": target_id,

            "result": result_data,

            "engine": {
                "pipeline": self.PIPELINE_NAME,
                "pipeline_version": self.VERSION,

                "rule_engine": deepcopy(
                    inference_result.get("engine")
                ),

                "rule_engine_version": inference_data.get(
                    "engine_version"
                ),
            },

            "summary": deepcopy(
                self._safe_dict(
                    inference_data.get("summary")
                )
            ),

            "stages": stages,

            "provenance": {
                "ego_id": ego_id,
                "target_id": target_id,

                "source": "NEO4J",

                "retrieval_status": retrieval_result.get(
                    "status"
                ),

                "analysis_status": analysis_result.get(
                    "status"
                ),

                "birth_order_status": birth_order_result.get(
                    "birth_order_status",
                    birth_order_result.get("status"),
                ),

                "mapping_status": mapping_result.get(
                    "status"
                ),

                "inference_status": pair_result.get(
                    "status"
                ),

                "retrieval_provenance": deepcopy(
                    self._safe_dict(
                        retrieval_result.get("provenance")
                    )
                ),

                "analysis_provenance": deepcopy(
                    self._safe_dict(
                        analysis_result.get("provenance")
                    )
                ),

                "mapping_provenance": deepcopy(
                    self._safe_dict(
                        mapping_result.get("provenance")
                    )
                ),

                "inference_provenance": inference_provenance,
            },

            "metadata": {
                "pipeline_version": self.VERSION,
                "started_at": started_at,
                "completed_at": self._timestamp(),
                "completed_stages": self.TOTAL_STAGES,
                "total_stages": self.TOTAL_STAGES,
            },
        }

    # ==================================================
    # MAIN PIPELINE
    # ==================================================

    def run(
        self,
        ego_id: str,
        target_id: str,
    ) -> Dict[str, Any]:
        """
        Execute the complete kinship inference pipeline.

        Args:
            ego_id:
                ID of the person asking the question.

            target_id:
                ID of the target person.

        Returns:
            Structured result containing:
            - Final inference
            - Candidates
            - Evidence metadata
            - Actual evidence objects
            - Evidence summary
            - Provenance
            - All processing stages
        """

        # ==============================================
        # INPUT VALIDATION
        # ==============================================

        ego_id = self._normalize_id(ego_id)
        target_id = self._normalize_id(target_id)

        if ego_id is None:
            raise ValueError(
                "ego_id harus berupa string yang valid."
            )

        if target_id is None:
            raise ValueError(
                "target_id harus berupa string yang valid."
            )

        if ego_id == target_id:
            raise ValueError(
                "ego_id dan target_id tidak boleh sama."
            )

        started_at = self._timestamp()

        stages: Dict[str, Any] = {
            "family_retrieval": None,
            "relationship_analysis": None,
            "birth_order_analysis": None,
            "relationship_mapping": None,
            "rule_engine_inference": None,
        }

        # ==============================================
        # STAGE 1: FAMILY RETRIEVAL
        # ==============================================

        try:

            retrieval_result = (
                self.graph_retriever.retrieve(
                    ego_id=ego_id,
                    target_id=target_id,
                )
            )

            if isinstance(retrieval_result, dict):
                stages["family_retrieval"] = retrieval_result

            if isinstance(retrieval_result, dict):
                summary = self._safe_dict(retrieval_result.get("summary"))
                status = retrieval_result.get("status")
                if status == "RESULT_LIMIT_EXCEEDED" or summary.get("truncated"):
                    status = "RESULT_LIMIT_EXCEEDED"
                elif retrieval_result.get("success") is True and retrieval_result.get("evidence_complete") is False:
                    status = "INCOMPLETE_RETRIEVAL"
                if status in ("RESULT_LIMIT_EXCEEDED", "INCOMPLETE_RETRIEVAL") or (
                    retrieval_result.get("success") is False and isinstance(status, str)
                ):
                    failed = self._build_error(
                        "FAMILY_RETRIEVAL",
                        retrieval_result.get("message") or "Evidence keluarga belum lengkap.",
                        stages, started_at, status,
                    )
                    failed["retrieval_status"] = status
                    failed["error"].update(
                        partial=status in ("RESULT_LIMIT_EXCEEDED", "INCOMPLETE_RETRIEVAL"),
                        partial_fact_count=len(self._safe_list(retrieval_result.get("facts"))),
                        max_results=summary.get("max_results"),
                        retrieved_count=summary.get("retrieved_count"),
                        segment_count_lower_bound=summary.get("segment_count_lower_bound"),
                        cause=retrieval_result.get("error_type"),
                    )
                    return failed

            error = self._validate_success_result(
                retrieval_result,
                "FamilyRetriever",
            )

            if error:
                return self._build_error(
                    "FAMILY_RETRIEVAL",
                    error,
                    stages,
                    started_at,
                )

            error = self._validate_facts_result(
                retrieval_result,
                "FamilyRetriever",
            )

            if error:
                return self._build_error(
                    "FAMILY_RETRIEVAL",
                    error,
                    stages,
                    started_at,
                )

            facts = retrieval_result["facts"]

            if not facts:

                return self._build_no_graph_facts_result(
                    ego_id=ego_id,
                    target_id=target_id,
                    retrieval_result=retrieval_result,
                    stages=stages,
                    started_at=started_at,
                )

        except Exception as exc:

            return self._handle_exception(
                "FAMILY_RETRIEVAL",
                exc,
                stages,
                started_at,
            )

        # ==============================================
        # STAGE 2: RELATIONSHIP ANALYSIS
        # ==============================================

        try:

            analysis_result = (
                self.relationship_analyzer.analyze(
                    retrieval_result
                )
            )

            error = self._validate_stage(
                analysis_result,
                "RelationshipAnalyzer",
            )

            if error:
                return self._build_error(
                    "RELATIONSHIP_ANALYSIS",
                    error,
                    stages,
                    started_at,
                )

            stages["relationship_analysis"] = (
                analysis_result
            )

        except Exception as exc:

            return self._handle_exception(
                "RELATIONSHIP_ANALYSIS",
                exc,
                stages,
                started_at,
            )

        # ==============================================
        # STAGE 3: BIRTH ORDER ANALYSIS
        # ==============================================

        try:

            birth_order_result = (
                self.birth_order_analyzer.analyze_analysis(
                    analysis_result
                )
            )

            error = self._validate_stage(
                birth_order_result,
                "BirthOrderAnalyzer",
            )

            if error:
                return self._build_error(
                    "BIRTH_ORDER_ANALYSIS",
                    error,
                    stages,
                    started_at,
                )

            stages["birth_order_analysis"] = (
                birth_order_result
            )

        except Exception as exc:

            return self._handle_exception(
                "BIRTH_ORDER_ANALYSIS",
                exc,
                stages,
                started_at,
            )

        # ==============================================
        # STAGE 4: RELATIONSHIP CODE MAPPING
        # ==============================================

        try:

            mapping_result = (
                self.relationship_mapper.map_analysis(
                    birth_order_result
                )
            )

            error = self._validate_stage(
                mapping_result,
                "RelationshipCodeMapper",
            )

            if error:
                return self._build_error(
                    "RELATIONSHIP_MAPPING",
                    error,
                    stages,
                    started_at,
                )

            stages["relationship_mapping"] = (
                mapping_result
            )

        except Exception as exc:

            return self._handle_exception(
                "RELATIONSHIP_MAPPING",
                exc,
                stages,
                started_at,
            )

        # ==============================================
        # STAGE 5: RULE ENGINE INFERENCE
        # ==============================================

        try:

            inference_result = (
                self.inference_engine.infer(
                    mapping_result=mapping_result,
                    ego_id=ego_id,
                    target_id=target_id,
                )
            )

            error = self._validate_success_result(
                inference_result,
                "InferenceEngine",
            )

            if error:
                return self._build_error(
                    "RULE_ENGINE_INFERENCE",
                    error,
                    stages,
                    started_at,
                )

            error = self._validate_inference_result(
                inference_result
            )

            if error:
                return self._build_error(
                    "RULE_ENGINE_INFERENCE",
                    error,
                    stages,
                    started_at,
                )

            stages["rule_engine_inference"] = (
                inference_result
            )

        except Exception as exc:

            return self._handle_exception(
                "RULE_ENGINE_INFERENCE",
                exc,
                stages,
                started_at,
            )

        # ==============================================
        # FINAL RESULT EXTRACTION
        # ==============================================

        pair_result = self._extract_pair_result(
            inference_result,
            ego_id,
            target_id,
        )

        if pair_result is None:

            return self._build_error(
                "RESULT_EXTRACTION",
                (
                    "Inferensi selesai, tetapi hasil untuk "
                    f"pasangan {ego_id} -> {target_id} "
                    "tidak ditemukan."
                ),
                stages,
                started_at,
            )

        # ==============================================
        # FINAL RESULT
        # ==============================================

        return self._build_final_result(
            ego_id=ego_id,
            target_id=target_id,
            pair_result=pair_result,
            retrieval_result=retrieval_result,
            analysis_result=analysis_result,
            birth_order_result=birth_order_result,
            mapping_result=mapping_result,
            inference_result=inference_result,
            stages=stages,
            started_at=started_at,
        )
