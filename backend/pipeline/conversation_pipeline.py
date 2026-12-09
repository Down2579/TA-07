"""
TuturIn Conversation Pipeline
Version: 1.3.0

Integrates:
1. QuestionParser
2. EntityResolver
3. EntityDisambiguator
4. InferencePipeline
5. ResponseGenerator
6. PartuturanKnowledgeBase
7. KnowledgeResponseGenerator

Architecture:
- Knowledge Graph stores family facts.
- Master Data Rule Engine remains authoritative.
- PartuturanKnowledgeBase provides cultural knowledge.
- Qwen generates grounded natural-language responses.
- One shared OllamaClient is injected into NLP components.

Responsibilities:
- Process natural-language questions.
- Route relationship and general knowledge queries.
- Resolve person identities.
- Handle ambiguous person identities.
- Execute authoritative kinship inference.
- Generate grounded responses.
- Preserve evidence and provenance.
- Handle clarification and processing errors.
"""

from __future__ import annotations

import logging
import re

from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import uuid4

from conversation import turn_context
from conversation.entity_disambiguator import EntityDisambiguator

from graph.entity_resolver import EntityResolver

from knowledge.batak_knowledge import meminta_unsur_dalihan
from knowledge.claim_grounding import verify_answer, verify_natural_answer
from knowledge.partuturan_knowledge_base import (
    PartuturanKnowledgeBase,
    document_id,
)

from nlp.evidence_explanation import (
    compose,
    evidence_context,
    explain as explain_evidence,
    path_options,
)
from nlp.knowledge_response_generator import KnowledgeResponseGenerator
from nlp.relationship_query_normalizer import definition_topics, reverse_terms, extract_knowledge_topics
from nlp.response_generator import ResponseGenerator
from nlp.question_parser import QuestionParser

from pipeline.candidate_verification import PairwiseCandidateVerifier
from pipeline.inference_pipeline import InferencePipeline


logger = logging.getLogger(__name__)


class ConversationPipeline:

    VERSION = "4.0.0"

    PENDING_ENTITY_KEY = "_tuturin_entity_pending"

    CANCEL_COMMANDS = {
        "batal",
        "batalkan",
        "cancel",
        "keluar",
        "hentikan",
    }

    def __init__(
        self,
        question_parser: QuestionParser,
        entity_resolver: EntityResolver,
        inference_pipeline: InferencePipeline,
        response_generator: ResponseGenerator,
        knowledge_base: Optional[PartuturanKnowledgeBase] = None,
        knowledge_response_generator: Optional[
            KnowledgeResponseGenerator
        ] = None,
        entity_disambiguator: Optional[EntityDisambiguator] = None,
        candidate_verifier: Optional[PairwiseCandidateVerifier] = None,
    ):

        dependencies = {
            "question_parser": question_parser,
            "entity_resolver": entity_resolver,
            "inference_pipeline": inference_pipeline,
            "response_generator": response_generator,
        }

        for name, dependency in dependencies.items():
            if dependency is None:
                raise ValueError(
                    f"{name} wajib diberikan."
                )

        if (
            (knowledge_base is None)
            != (knowledge_response_generator is None)
        ):
            raise ValueError(
                "knowledge_base dan knowledge_response_generator "
                "harus diberikan secara bersamaan."
            )

        self.question_parser = question_parser
        self.entity_resolver = entity_resolver
        self.inference_pipeline = inference_pipeline
        self.candidate_verifier = candidate_verifier
        self.response_generator = response_generator

        self.knowledge_base = knowledge_base
        self.knowledge_response_generator = (
            knowledge_response_generator
        )

        self.entity_disambiguator = (
            entity_disambiguator
            if entity_disambiguator is not None
            else EntityDisambiguator()
        )

    # =========================================================
    # UTILITIES
    # =========================================================

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _clean_text(value: Any) -> str:

        if not isinstance(value, str):
            return ""

        return " ".join(value.strip().split())

    @staticmethod
    def _as_dict(value: Any) -> Dict[str, Any]:

        return value if isinstance(value, dict) else {}

    @staticmethod
    def _as_list(value: Any) -> List[Any]:

        return value if isinstance(value, list) else []

    @staticmethod
    def _build_result(
        status: str,
        question: str,
        message: str,
        started_at: str,
        **kwargs,
    ) -> Dict[str, Any]:

        handled_statuses = {
            "REVERSE_LOOKUP",
            "COMPLETED",
            "PREVIOUS_RESULT_EXPLAINED",
            "CONTEXT_RESET",
            "GENERAL_QUERY",
            "KNOWLEDGE_INSUFFICIENT",
            "UNSUPPORTED_INTENT",
            "NEEDS_CLARIFICATION",
            "ENTITY_NOT_FOUND",
            "ENTITY_AMBIGUOUS",
            "NO_GRAPH_FACTS",
            "UNVERIFIED_KINSHIP",
            "ENTITY_DISAMBIGUATION_CANCELLED",
        }

        return {
            "success": status in handled_statuses,
            "status": status,
            "question": question,
            "message": message,
            **kwargs,
            "metadata": {
                "pipeline": "TuturIn Conversation Pipeline",
                "pipeline_version": ConversationPipeline.VERSION,
                "started_at": started_at,
                "completed_at": ConversationPipeline._timestamp(),
            },
        }

    # =========================================================
    # SESSION STATE
    # =========================================================

    def _get_pending_state(
        self,
        user_context: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:

        pending = user_context.get(
            self.PENDING_ENTITY_KEY
        )

        return pending if isinstance(pending, dict) else None

    def _set_pending_state(
        self,
        user_context: Dict[str, Any],
        pending_state: Dict[str, Any],
    ) -> None:

        user_context[self.PENDING_ENTITY_KEY] = pending_state

    def _clear_pending_state(
        self,
        user_context: Dict[str, Any],
    ) -> None:

        user_context.pop(
            self.PENDING_ENTITY_KEY,
            None,
        )

    @staticmethod
    def _is_cancel_command(value: str) -> bool:

        normalized = value.strip().casefold()

        return normalized in ConversationPipeline.CANCEL_COMMANDS

    # =========================================================
    # ENTITY RESOLUTION EXTRACTION
    # =========================================================

    @staticmethod
    def _extract_role_resolution(
        resolution_result: Dict[str, Any],
        role: str,
    ) -> Dict[str, Any]:
        """
        Extract one role's result from EntityResolver.resolve_many().
        """

        containers = [
            resolution_result.get("results"),
            resolution_result.get("resolutions"),
            resolution_result.get("entities"),
            resolution_result,
        ]

        role_result = None

        for container in containers:

            if not isinstance(container, dict):
                continue

            candidate = container.get(role)

            if isinstance(candidate, dict):
                role_result = candidate
                break

        if not isinstance(role_result, dict):
            return {
                "success": False,
                "status": "RESOLUTION_RESULT_MISSING",
                "person_id": None,
                "person": {},
                "candidates": [],
            }

        nested_result = role_result.get("result")

        if isinstance(nested_result, dict):
            role_result = nested_result

        person = role_result.get("person")

        if not isinstance(person, dict):
            person = {}

        person_id = (
            role_result.get("person_id")
            or person.get("id")
            or role_result.get("id")
        )

        status = str(
            role_result.get("status", "UNKNOWN")
        ).upper()

        success = (
            status == "RESOLVED"
            and isinstance(person_id, str)
            and bool(person_id.strip())
        )

        candidates = role_result.get("candidates", [])

        if not isinstance(candidates, list):
            candidates = []

        return {
            "success": success,
            "status": status,
            "person_id": person_id,
            "person": person,
            "message": role_result.get("message"),
            "candidate_count": role_result.get(
                "candidate_count"
            ),
            "candidates": candidates,
            "provenance": role_result.get(
                "provenance", {}
            ),
        }

    # =========================================================
    # CLARIFICATION HANDLING
    # =========================================================

    def _build_clarification_result(
        self,
        question: str,
        extraction: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:

        reason = self._clean_text(
            extraction.get("clarification_reason")
        )

        if not reason:
            reason = (
                "Informasi pertanyaan belum cukup "
                "untuk melakukan inferensi."
            )

        return self._build_result(
            status="NEEDS_CLARIFICATION",
            question=question,
            message=reason,
            started_at=started_at,
            extraction=extraction,
            clarification={
                "required": True,
                "reason": reason,
                "missing": {
                    "ego": not bool(
                        extraction.get("ego_name")
                    ),
                    "target": not bool(
                        extraction.get("target_name")
                    ),
                },
            },
        )

    # =========================================================
    # ENTITY DISAMBIGUATION
    # =========================================================

    def _build_pending_prompt(
        self,
        pending_state: Dict[str, Any],
        user_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Menyiapkan klarifikasi untuk satu role ambigu.

        Kandidat lengkap disimpan di session context.
        Hanya opsi yang diperlukan ditampilkan kepada pengguna.
        """

        ambiguous_roles = pending_state.get(
            "ambiguous_roles", []
        )

        if (
            not isinstance(ambiguous_roles, list)
            or not ambiguous_roles
        ):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=pending_state.get(
                    "original_question", ""
                ),
                message=(
                    "Tidak ada identitas ambigu yang "
                    "dapat diproses."
                ),
                started_at=pending_state.get(
                    "started_at", self._timestamp()
                ),
            )

        role = ambiguous_roles.pop(0)

        role_resolutions = pending_state.get(
            "ambiguous_resolutions", {}
        )

        role_resolution = role_resolutions.get(role)

        if not isinstance(role_resolution, dict):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=pending_state.get(
                    "original_question", ""
                ),
                message=(
                    "Data kandidat identitas ambigu "
                    "tidak valid."
                ),
                started_at=pending_state.get(
                    "started_at", self._timestamp()
                ),
            )

        clarification = self.entity_disambiguator.create_pending(
            resolution_result=role_resolution,
            role=role,
            original_question=pending_state.get(
                "original_question", ""
            ),
        )

        if (
            not isinstance(clarification, dict)
            or clarification.get("success") is not True
        ):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_ERROR",
                question=pending_state.get(
                    "original_question", ""
                ),
                message=(
                    clarification.get(
                        "message",
                        "Klarifikasi identitas gagal disiapkan.",
                    )
                    if isinstance(clarification, dict)
                    else "Klarifikasi identitas gagal disiapkan."
                ),
                started_at=pending_state.get(
                    "started_at", self._timestamp()
                ),
            )

        options = clarification.get("options", [])

        if not isinstance(options, list) or not options:

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_ERROR",
                question=pending_state.get(
                    "original_question", ""
                ),
                message=(
                    "Daftar pilihan identitas tidak tersedia."
                ),
                started_at=pending_state.get(
                    "started_at", self._timestamp()
                ),
            )

        pending_state["active_pending"] = clarification
        pending_state["active_role"] = role

        self._set_pending_state(
            user_context,
            pending_state,
        )

        return self._build_result(
            status="ENTITY_AMBIGUOUS",
            question=pending_state.get(
                "original_question", ""
            ),
            message=clarification.get(
                "message",
                "Identitas individu perlu diperjelas.",
            ),
            started_at=pending_state.get(
                "started_at", self._timestamp()
            ),
            clarification={
                "required": True,
                "reason": "DUPLICATE_PERSON_NAME",
                "role": role,
                "ambiguous_roles": [role, *ambiguous_roles],
                "options": options,
                "candidate_count": clarification.get(
                    "candidate_count"
                ),
                "cancel_supported": True,
            },
        )

    def _begin_entity_disambiguation(
        self,
        question: str,
        extraction: Dict[str, Any],
        parser_metadata: Dict[str, Any],
        started_at: str,
        entity_resolution: Dict[str, Any],
        role_resolutions: Dict[str, Dict[str, Any]],
        user_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Memulai klarifikasi identitas secara berurutan.
        """

        ambiguous_roles = [
            role
            for role in ("ego", "target")
            if role_resolutions[role].get("status") == "AMBIGUOUS"
        ]

        resolved_roles = {}

        for role in ("ego", "target"):

            role_result = role_resolutions[role]

            if role_result.get("success") is True:

                resolved_roles[role] = {
                    "person_id": role_result["person_id"],
                    "person": role_result.get("person", {}),
                    "user_confirmed": role_result.get(
                        "user_confirmed", False
                    ),
                }

        pending_state = {
            "original_question": question,
            "started_at": started_at,
            "extraction": extraction,
            "parser_metadata": parser_metadata,
            "entity_resolution": {
                "statuses": {
                    role: data["status"]
                    for role, data in role_resolutions.items()
                }
            },
            "resolved_roles": resolved_roles,
            "ambiguous_roles": ambiguous_roles,
            "ambiguous_resolutions": {
                role: role_resolutions[role]
                for role in ambiguous_roles
            },
            "active_pending": None,
            "active_role": None,
        }

        self._set_pending_state(
            user_context,
            pending_state,
        )

        return self._build_pending_prompt(
            pending_state=pending_state,
            user_context=user_context,
        )

    def _resume_entity_disambiguation(
        self,
        selection: str,
        user_context: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Melanjutkan klarifikasi identitas.

        Return:
        - Hasil klarifikasi jika masih menunggu pilihan.
        - Hasil inferensi jika seluruh identitas telah dikonfirmasi.
        - None jika tidak ada pending state.
        """

        pending_state = self._get_pending_state(user_context)

        if pending_state is None:
            return None

        original_question = pending_state.get(
            "original_question", ""
        )

        started_at = pending_state.get(
            "started_at", self._timestamp()
        )

        # -----------------------------------------------------
        # CANCEL
        # -----------------------------------------------------

        if self._is_cancel_command(selection):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_CANCELLED",
                question=original_question,
                message=(
                    "Klarifikasi identitas dibatalkan. "
                    "Silakan ajukan pertanyaan baru."
                ),
                started_at=started_at,
                clarification={
                    "required": False,
                    "cancelled": True,
                },
            )

        active_pending = pending_state.get(
            "active_pending"
        )

        active_role = pending_state.get(
            "active_role"
        )

        if (
            not isinstance(active_pending, dict)
            or active_role not in {"ego", "target"}
        ):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_ERROR",
                question=original_question,
                message=(
                    "Status klarifikasi identitas "
                    "tidak valid."
                ),
                started_at=started_at,
            )

        # -----------------------------------------------------
        # VALIDATE USER SELECTION
        # -----------------------------------------------------

        try:

            selection_result = self.entity_disambiguator.select(
                pending=active_pending,
                selection=selection,
            )

        except Exception:

            logger.exception(
                "EntityDisambiguator gagal memproses pilihan."
            )

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_ERROR",
                question=original_question,
                message=(
                    "Terjadi kesalahan saat memproses "
                    "pilihan identitas."
                ),
                started_at=started_at,
            )

        if (
            not isinstance(selection_result, dict)
            or selection_result.get("success") is not True
        ):

            message = (
                selection_result.get(
                    "message",
                    "Pilihan belum dapat diterima. "
                    "Silakan pilih salah satu opsi.",
                )
                if isinstance(selection_result, dict)
                else "Pilihan belum dapat diterima."
            )

            options = (
                selection_result.get("options")
                if isinstance(selection_result, dict)
                else None
            )

            if not isinstance(options, list):
                options = active_pending.get("options", [])

            return self._build_result(
                status="ENTITY_AMBIGUOUS",
                question=original_question,
                message=message,
                started_at=started_at,
                clarification={
                    "required": True,
                    "reason": "INVALID_ENTITY_SELECTION",
                    "role": active_role,
                    "options": options,
                    "cancel_supported": True,
                },
            )

        person_id = selection_result.get("person_id")
        person = selection_result.get("person")

        if (
            not isinstance(person_id, str)
            or not person_id.strip()
            or not isinstance(person, dict)
        ):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_DISAMBIGUATION_ERROR",
                question=original_question,
                message=(
                    "Hasil pemilihan identitas "
                    "tidak memiliki data individu yang valid."
                ),
                started_at=started_at,
            )

        # -----------------------------------------------------
        # SAVE CONFIRMED IDENTITY
        # -----------------------------------------------------

        resolved_roles = pending_state.setdefault(
            "resolved_roles", {}
        )

        resolved_roles[active_role] = {
            "person_id": person_id,
            "person": person,
            "user_confirmed": True,
        }

        pending_state["choice"] = {
            "role": active_role,
            "people": [
                {
                    "id": candidate["id"],
                    "name": candidate["name"],
                }
                for candidate in active_pending["candidates"]
            ],
        }

        pending_state["active_pending"] = None
        pending_state["active_role"] = None

        # -----------------------------------------------------
        # NEXT AMBIGUOUS ROLE
        # -----------------------------------------------------

        remaining_roles = pending_state.get(
            "ambiguous_roles", []
        )

        if remaining_roles:

            return self._build_pending_prompt(
                pending_state=pending_state,
                user_context=user_context,
            )

        # -----------------------------------------------------
        # ALL IDENTITIES CONFIRMED
        # -----------------------------------------------------

        if not all(
            role in resolved_roles
            for role in ("ego", "target")
        ):

            self._clear_pending_state(user_context)

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=original_question,
                message=(
                    "Identitas ego dan target belum "
                    "berhasil dikonfirmasi secara lengkap."
                ),
                started_at=started_at,
            )

        # Build the same entity_data structure as direct resolution.
        entity_data = {
            "success": True,
            "ego_id": resolved_roles["ego"]["person_id"],
            "target_id": resolved_roles["target"]["person_id"],
            "entities": {
                "ego": {
                    "success": True,
                    "status": "RESOLVED",
                    **resolved_roles["ego"],
                },
                "target": {
                    "success": True,
                    "status": "RESOLVED",
                    **resolved_roles["target"],
                },
            },
            "entity_resolution": pending_state.get(
                "entity_resolution", {}
            ),
        }

        extraction = pending_state.get("extraction", {})

        parser_metadata = pending_state.get(
            "parser_metadata", {}
        )

        # Clear state before inference to prevent duplicate execution
        # if the caller retries the same message.
        self._clear_pending_state(user_context)

        user_context["conversation"]["choice"] = pending_state["choice"]

        return self._execute_relationship_pipeline(
            question=original_question,
            extraction=extraction,
            parser_metadata=parser_metadata,
            entity_data=entity_data,
            started_at=started_at,
        )

    # =========================================================
    # ENTITY RESOLUTION
    # =========================================================

    def _resolve_entities(
        self,
        question: str,
        extraction: Dict[str, Any],
        parser_metadata: Dict[str, Any],
        started_at: str,
        user_context: Dict[str, Any],
        bound=None,
    ) -> Dict[str, Any]:

        ego_name = self._clean_text(
            extraction.get("ego_name")
        )

        target_name = self._clean_text(
            extraction.get("target_name")
        )

        if not ego_name or not target_name:

            return self._build_result(
                status="NEEDS_CLARIFICATION",
                question=question,
                message=(
                    "Nama ego dan target harus diketahui "
                    "sebelum proses inferensi."
                ),
                started_at=started_at,
                extraction=extraction,
                clarification={
                    "required": True,
                    "missing": {
                        "ego": not bool(ego_name),
                        "target": not bool(target_name),
                    },
                },
            )

        # -----------------------------------------------------
        # ENTITY RESOLVER
        # -----------------------------------------------------

        try:

            bound = bound or {}

            names = {
                "ego": ego_name,
                "target": target_name,
            }

            unresolved = {
                role: name
                for role, name in names.items()
                if role not in bound
            }

            resolution_result = (
                self.entity_resolver.resolve_many(unresolved)
                if unresolved
                else {}
            )

        except Exception:

            logger.exception(
                "EntityResolver mengalami kesalahan."
            )

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=question,
                message=(
                    "Terjadi kesalahan saat mencari identitas "
                    "individu dalam Knowledge Graph."
                ),
                started_at=started_at,
                extraction=extraction,
                error={
                    "stage": "ENTITY_RESOLUTION",
                },
            )

        if not isinstance(resolution_result, dict):

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=question,
                message=(
                    "EntityResolver menghasilkan format "
                    "respons yang tidak valid."
                ),
                started_at=started_at,
                extraction=extraction,
            )

        ego_resolution = self._extract_role_resolution(
            resolution_result,
            "ego",
        )

        target_resolution = self._extract_role_resolution(
            resolution_result,
            "target",
        )

        role_resolutions = {
            "ego": ego_resolution,
            "target": target_resolution,
        }

        for role, identity in bound.items():

            role_resolutions[role].update(
                success=True,
                status="RESOLVED",
                person_id=identity["id"],
                person={
                    "id": identity["id"],
                    "name": identity["name"],
                },
                user_confirmed=identity.get(
                    "user_confirmed", False
                ),
            )

        # -----------------------------------------------------
        # PRIORITY 1: NOT FOUND
        # -----------------------------------------------------

        missing_roles = [
            role
            for role, result in role_resolutions.items()
            if result.get("status") == "NOT_FOUND"
        ]

        if missing_roles:

            return self._build_result(
                status="ENTITY_NOT_FOUND",
                question=question,
                message=(
                    "Satu atau lebih individu tidak ditemukan "
                    "dalam Knowledge Graph."
                ),
                started_at=started_at,
                extraction=extraction,
                entity_resolution=resolution_result,
                missing_entities=missing_roles,
            )

        # -----------------------------------------------------
        # PRIORITY 2: RESOLUTION ERRORS
        # -----------------------------------------------------

        allowed_statuses = {
            "RESOLVED",
            "AMBIGUOUS",
        }

        invalid_roles = [
            role
            for role, result in role_resolutions.items()
            if result.get("status") not in allowed_statuses
        ]

        if invalid_roles:

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=question,
                message=(
                    "Identitas individu tidak berhasil "
                    "diresolusikan secara lengkap."
                ),
                started_at=started_at,
                extraction=extraction,
                entity_resolution=resolution_result,
                failed_roles=invalid_roles,
                resolution_statuses={
                    role: result.get("status")
                    for role, result in role_resolutions.items()
                },
            )

        # -----------------------------------------------------
        # PRIORITY 3: AMBIGUOUS IDENTITIES
        # -----------------------------------------------------

        ambiguous_roles = [
            role
            for role, result in role_resolutions.items()
            if result.get("status") == "AMBIGUOUS"
        ]

        if ambiguous_roles:

            return self._begin_entity_disambiguation(
                question=question,
                extraction=extraction,
                parser_metadata=parser_metadata,
                started_at=started_at,
                entity_resolution=resolution_result,
                role_resolutions=role_resolutions,
                user_context=user_context,
            )

        # -----------------------------------------------------
        # BOTH IDENTITIES RESOLVED
        # -----------------------------------------------------

        if (
            not ego_resolution.get("success")
            or not target_resolution.get("success")
        ):

            return self._build_result(
                status="ENTITY_RESOLUTION_ERROR",
                question=question,
                message=(
                    "Identitas ego dan target belum "
                    "berhasil diresolusikan."
                ),
                started_at=started_at,
                extraction=extraction,
                entity_resolution=resolution_result,
            )

        return {
            "success": True,
            "ego_id": ego_resolution["person_id"],
            "target_id": target_resolution["person_id"],
            "entity_resolution": resolution_result,
            "entities": role_resolutions,
        }

    # =========================================================
    # INFERENCE
    # =========================================================

    def _run_inference(
        self,
        question: str,
        entity_data: Dict[str, Any],
        extraction: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:

        ego_id = entity_data["ego_id"]
        target_id = entity_data["target_id"]

        if ego_id == target_id:

            return self._build_result(
                status="INVALID_RELATIONSHIP_QUERY",
                question=question,
                message=(
                    "Ego dan target mengacu pada individu "
                    "yang sama. Pilih dua individu yang berbeda."
                ),
                started_at=started_at,
                extraction=extraction,
                entities=entity_data["entities"],
            )

        try:

            inference_result = self.inference_pipeline.run(
                ego_id=ego_id,
                target_id=target_id,
            )

        except Exception:

            logger.exception(
                "InferencePipeline mengalami kesalahan."
            )

            return self._build_result(
                status="INFERENCE_ERROR",
                question=question,
                message=(
                    "Terjadi kesalahan saat menjalankan "
                    "inferensi hubungan kekerabatan."
                ),
                started_at=started_at,
                extraction=extraction,
                entities=entity_data["entities"],
                error={
                    "stage": "INFERENCE",
                },
            )

        if not isinstance(inference_result, dict):

            return self._build_result(
                status="INFERENCE_ERROR",
                question=question,
                message=(
                    "InferencePipeline menghasilkan "
                    "format respons yang tidak valid."
                ),
                started_at=started_at,
                extraction=extraction,
                entities=entity_data["entities"],
            )

        if not inference_result.get("success", False):

            return self._build_result(
                status=(
                    inference_result.get("retrieval_status")
                    or "INFERENCE_ERROR"
                ),
                question=question,
                message=(
                    (inference_result.get("error") or {}).get("message")
                    or "Proses inferensi tidak berhasil diselesaikan."
                ),
                started_at=started_at,
                extraction=extraction,
                entities=entity_data["entities"],
                inference=inference_result,
                error=inference_result.get("error"),
            )

        return {
            "success": True,
            "inference": inference_result,
        }

    # =========================================================
    # RESPONSE GENERATION
    # =========================================================

    def _generate_response(
        self,
        question: str,
        inference_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        try:

            response_result = self.response_generator.generate(
                inference_result=inference_result,
                question=question,
            )

            if not isinstance(response_result, dict):
                raise ValueError(
                    "ResponseGenerator menghasilkan format tidak valid."
                )

            if not response_result.get("success", False):
                return {
                    **response_result,
                    "success": False,
                }

            answer = self._clean_text(
                response_result.get("answer")
            )

            if not answer:
                raise ValueError(
                    "ResponseGenerator menghasilkan jawaban kosong."
                )

            return {
                **response_result,
                "success": True,
                "answer": answer,
            }

        except Exception:

            logger.exception(
                "ResponseGenerator mengalami kesalahan."
            )

            return {
                "success": False,
                "answer": None,
                "source": "ERROR",
                "fallback_used": False,
                "error": {
                    "stage": "RESPONSE_GENERATION",
                },
            }

    # =========================================================
    # RELATIONSHIP EXECUTION
    # =========================================================

    def _execute_relationship_pipeline(
        self,
        question: str,
        extraction: Dict[str, Any],
        parser_metadata: Dict[str, Any],
        entity_data: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:
        """
        Satu jalur eksekusi untuk identitas hasil:
        - resolusi langsung
        - disambiguasi pengguna
        """

        # -----------------------------------------------------
        # STAGE 1: INFERENCE
        # -----------------------------------------------------

        inference_stage = self._run_inference(
            question=question,
            entity_data=entity_data,
            extraction=extraction,
            started_at=started_at,
        )

        if not inference_stage.get("success", False):
            return inference_stage

        inference_result = inference_stage["inference"]

        if inference_result.get("status") in {
            "NO_GRAPH_FACTS",
            "UNVERIFIED_KINSHIP",
        }:
            return self._build_result(
                status=inference_result["status"],
                question=question,
                message=inference_result.get(
                    "message",
                    "Data silsilah belum lengkap.",
                ),
                started_at=started_at,
                answer=inference_result.get(
                    "message",
                    "Data silsilah belum lengkap.",
                ),
                extraction=extraction,
                entities=entity_data["entities"],
                inference=inference_result,
            )

        # -----------------------------------------------------
        # STAGE 2: RESPONSE GENERATION
        # -----------------------------------------------------

        # Explicit explanations are rendered after the resolved pair and its evidence
        # have been bound to the conversation snapshot in run().
        response_result = (
            {"success": True, "answer": ""}
            if self._is_pair_explanation(question)
            else self._generate_response(
                question=question,
                inference_result=inference_result,
            )
        )

        if not response_result.get("success", False):

            return self._build_result(
                status="RESPONSE_GENERATION_ERROR",
                question=question,
                message=(
                    "Inferensi hubungan kekerabatan berhasil "
                    "diproses, tetapi penyusunan jawaban gagal."
                ),
                started_at=started_at,
                extraction=extraction,
                entities=entity_data["entities"],
                inference=inference_result,
                response=response_result,
                error={
                    "stage": "RESPONSE_GENERATION",
                },
            )

        # -----------------------------------------------------
        # STAGE 3: NORMALIZE INFERENCE DATA
        # -----------------------------------------------------

        inference_data = self._as_dict(
            inference_result.get("result")
        )

        provenance = self._as_dict(
            inference_result.get("provenance")
        )

        evidence_metadata = inference_data.get(
            "evidence",
            inference_result.get("evidence", {}),
        )

        if not isinstance(evidence_metadata, dict):
            evidence_metadata = {}

        evidence_items = inference_data.get(
            "evidence_items",
            inference_result.get("evidence_items", []),
        )

        if not isinstance(evidence_items, list):
            evidence_items = []

        # -----------------------------------------------------
        # STAGE 4: FINAL RESPONSE
        # -----------------------------------------------------

        return self._build_result(
            status="COMPLETED",
            question=question,
            message=response_result["answer"],
            started_at=started_at,
            answer=response_result["answer"],
            parser={
                "status": "PARSED",
                "version": parser_metadata.get(
                    "parser_version"
                ),
                "extraction": extraction,
            },
            entities={
                "ego": entity_data["entities"]["ego"],
                "target": entity_data["entities"]["target"],
                "ego_id": entity_data["ego_id"],
                "target_id": entity_data["target_id"],
            },
            inference={
                "status": inference_result.get("status"),
                "result": inference_data,
                "engine": inference_result.get("engine"),
                "summary": inference_result.get("summary"),
                "provenance": provenance,
                "stages": inference_result.get("stages"),
                "metadata": inference_result.get("metadata"),
            },
            response={
                "success": True,
                "source": response_result.get("source"),
                "model": response_result.get("model"),
                "fallback_used": response_result.get(
                    "fallback_used", False
                ),
                "validation": response_result.get("validation"),
                "generator_version": response_result.get("version"),
            },
            evidence=evidence_metadata,
            evidence_items=evidence_items,
            system_provenance={
                "question_parser": "QuestionParser",
                "entity_resolver": "EntityResolver",
                "entity_disambiguator": "EntityDisambiguator",
                "inference_pipeline": "InferencePipeline",
                "rule_engine": inference_result.get("engine", {}),
                "response_generator": "ResponseGenerator",
                "knowledge_source": "NEO4J",
                "rule_engine_authoritative": True,
            },
        )

    # =========================================================
    # KNOWLEDGE RESULT NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_knowledge_results(
        search_result: Any,
    ) -> List[Dict[str, Any]]:
        """
        Normalize PartuturanKnowledgeBase search output.
        """

        if isinstance(search_result, list):
            raw_items = search_result

        elif isinstance(search_result, dict):

            raw_items = None

            for key in (
                "results",
                "knowledge",
                "items",
                "data",
            ):
                candidate = search_result.get(key)

                if isinstance(candidate, list):
                    raw_items = candidate
                    break

            if raw_items is None:
                raw_items = []

        else:
            raw_items = []

        return [
            item
            for item in raw_items
            if isinstance(item, dict)
        ]

    # =========================================================
    # GENERAL KNOWLEDGE RESPONSE
    # =========================================================

    
    def _run_general_knowledge(
        self,
        question: str,
        parser_result: Dict[str, Any],
        extraction: Dict[str, Any],
        started_at: str,
    ) -> Dict[str, Any]:
        """
        Memproses pertanyaan pengetahuan umum Batak Toba
        melalui PartuturanKnowledgeBase dan
        KnowledgeResponseGenerator.

        Ruang lingkup:
        - Retrieval pengetahuan Batak Toba.
        - Prioritas pengetahuan PT018 untuk tanggung jawab
          unsur Dalihan Na Tolu.
        - Pengambilan PT011, PT012, dan PT013 untuk
          pertanyaan daftar unsur Dalihan Na Tolu.
        - Retrieval definisi dan pengetahuan umum.
        - Validasi sitasi dan claim grounding.

        Tidak menjalankan:
        - EntityResolver.
        - EntityDisambiguator.
        - InferencePipeline.
        - Knowledge Graph relationship routing.
        """

        # =====================================================
        # VALIDATE RAG COMPONENTS
        # =====================================================

        if (
            self.knowledge_base is None
            or self.knowledge_response_generator is None
        ):
            return self._build_result(
                status="KNOWLEDGE_COMPONENTS_NOT_CONFIGURED",
                question=question,
                message=(
                    "Layanan pengetahuan Batak Toba belum "
                    "dikonfigurasi pada ConversationPipeline."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
            )

        # =====================================================
        # STAGE 1: KNOWLEDGE RETRIEVAL
        # =====================================================

        try:

            teks_pertanyaan = question.casefold()

            # -------------------------------------------------
            # DETECT DALIHAN NA TOLU DUTY / RESPONSIBILITY
            # -------------------------------------------------

            meminta_kewajiban_dalihan = (
                any(
                    istilah in teks_pertanyaan
                    for istilah in (
                        "kewajiban",
                        "tanggung jawab",
                        "bertanggung jawab",
                        "keharusan",
                        "diharuskan",
                        "diwajibkan",
                        "wajib",
                    )
                )
                and any(
                    unsur in teks_pertanyaan
                    for unsur in (
                        "hula",
                        "dongan",
                        "tubu",
                        "boru",
                    )
                )
            )

            # -------------------------------------------------
            # PRIORITY 1:
            # DALIHAN NA TOLU DUTY / RESPONSIBILITY
            #
            # Pertanyaan asli diteruskan ke knowledge base
            # agar prioritas internal PT018 tetap digunakan.
            # -------------------------------------------------

            if meminta_kewajiban_dalihan:

                search_result = self.knowledge_base.search(
                    question=question
                )

                knowledge_results = (
                    self._normalize_knowledge_results(
                        search_result
                    )
                )

            # -------------------------------------------------
            # PRIORITY 2:
            # LIST OF DALIHAN NA TOLU ELEMENTS
            #
            # PT011: Hula-hula
            # PT012: Dongan Tubu
            # PT013: Boru
            # -------------------------------------------------

            elif meminta_unsur_dalihan(question):

                required_ids = [
                    "PT011",
                    "PT012",
                    "PT013",
                ]

                documents = []

                for knowledge_id in required_ids:

                    document = (
                        self.knowledge_base.get_knowledge_by_id(
                            knowledge_id
                        )
                    )

                    if (
                        isinstance(document, dict)
                        and document.get("status_verifikasi")
                        == "terverifikasi"
                    ):
                        documents.append(document)

                knowledge_results = (
                    self._normalize_knowledge_results(
                        documents
                    )
                )

            # -------------------------------------------------
            # PRIORITY 3:
            # DEFINITION QUESTIONS
            # -------------------------------------------------

            else:

                topics = definition_topics(question)

                # Pertanyaan perbandingan sering tidak memakai pola
                # definisi "Apa itu X dan Y". Ambil setiap istilah yang
                # benar-benar ditemukan dalam korpus, lalu cari dokumennya
                # secara terpisah agar kedua sisi perbandingan tersedia.
                if not topics and re.search(
                    r"\b(?:perbedaan|beda|bandingkan|dibandingkan)\b",
                    question,
                    re.I,
                ):
                    detected_topics = extract_knowledge_topics(question)
                    if len(detected_topics) >= 2:
                        topics = detected_topics

                if topics:

                    documents = {}

                    for topic in topics:

                        found = self.knowledge_base.search(
                            question=f"Apa itu {topic}?"
                        )

                        normalized_results = (
                            self._normalize_knowledge_results(
                                found
                            )
                        )

                        for document in normalized_results:

                            key = (
                                document.get("id"),
                                document.get("isi"),
                            )

                            documents[key] = document

                    knowledge_results = list(
                        documents.values()
                    )

                # -------------------------------------------------
                # PRIORITY 4:
                # OTHER GENERAL BATAK KNOWLEDGE
                # -------------------------------------------------

                else:

                    search_result = self.knowledge_base.search(
                        question=question
                    )

                    knowledge_results = (
                        self._normalize_knowledge_results(
                            search_result
                        )
                    )

        except Exception:

            logger.exception(
                "PartuturanKnowledgeBase mengalami kesalahan."
            )

            return self._build_result(
                status="KNOWLEDGE_RETRIEVAL_ERROR",
                question=question,
                message=(
                    "Terjadi kesalahan saat mengambil "
                    "informasi dari basis pengetahuan Batak Toba."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
                error={
                    "stage": "KNOWLEDGE_RETRIEVAL",
                },
            )

        # -----------------------------------------------------
        # COUNT RETRIEVED KNOWLEDGE
        # -----------------------------------------------------

        knowledge_count = len(knowledge_results)

        # =====================================================
        # STAGE 2: RESPONSE GENERATION
        # =====================================================

        try:

            response_result = (
                self.knowledge_response_generator.generate(
                    question=question,
                    knowledge_results=knowledge_results,
                )
            )

        except Exception:

            logger.exception(
                "KnowledgeResponseGenerator mengalami kesalahan."
            )

            return self._build_result(
                status="KNOWLEDGE_RESPONSE_ERROR",
                question=question,
                message=(
                    "Informasi telah dicari, tetapi sistem "
                    "gagal menyusun jawaban."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
                knowledge={
                    "count": knowledge_count,
                    "results": knowledge_results,
                },
                error={
                    "stage": "KNOWLEDGE_RESPONSE_GENERATION",
                },
            )

        if not isinstance(response_result, dict):

            return self._build_result(
                status="KNOWLEDGE_RESPONSE_ERROR",
                question=question,
                message=(
                    "KnowledgeResponseGenerator menghasilkan "
                    "format respons yang tidak valid."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
                knowledge={
                    "count": knowledge_count,
                    "results": knowledge_results,
                },
            )

        # =====================================================
        # STAGE 3: NORMALIZE GENERATOR RESPONSE
        # =====================================================

        answer = self._clean_text(
            response_result.get("answer")
        )

        context_sufficient = response_result.get(
            "context_sufficient"
        )

        used_knowledge_ids = self._as_list(
            response_result.get("used_knowledge_ids")
        )

        sources = self._as_list(
            response_result.get("sources")
        )

        validation_data = self._as_dict(
            response_result.get("validation")
        )

        # =====================================================
        # STAGE 4: CITATION VALIDATION
        # =====================================================

        available = {
        document_id(item.get("id"))
        for item in knowledge_results
        if (
            isinstance(item, dict)
            and document_id(item.get("id"))
        )
    }

        cited = {
            source.get("knowledge_id")
            for source in sources
            if (
                isinstance(source, dict)
                and isinstance(
                    source.get("knowledge_id"),
                    str,
                )
            )
        }

        valid_citations = (
            len(cited) == len(sources)
            and bool(used_knowledge_ids)
            and all(
                isinstance(key, str)
                and key.startswith("knowledge:")
                and key in available
                and key in cited
                for key in used_knowledge_ids
            )
            and cited == set(used_knowledge_ids)
        )

        # =====================================================
        # STAGE 5: RESPONSE DIAGNOSTICS
        # =====================================================

        logger.warning(
            "RAG_RESPONSE_DIAGNOSTIC | "
            "knowledge_count=%s | "
            "source=%s | "
            "fallback_used=%s | "
            "generator_success=%s | "
            "answer_present=%s | "
            "context_sufficient=%s | "
            "used_ids_count=%s | "
            "sources_count=%s | "
            "available_ids_count=%s | "
            "cited_ids_count=%s | "
            "valid_citations=%s | "
            "validation_valid=%s | "
            "validation_mode=%s | "
            "validation_reason=%s",
            knowledge_count,
            response_result.get("source"),
            response_result.get("fallback_used"),
            response_result.get("success"),
            bool(answer),
            context_sufficient,
            len(used_knowledge_ids),
            len(sources),
            len(available),
            len(cited),
            valid_citations,
            validation_data.get("valid"),
            validation_data.get("mode"),
            validation_data.get("reason"),
        )

        # =====================================================
        # STAGE 6: INITIAL RESPONSE VALIDATION
        # =====================================================

        response_success = (
            response_result.get("success") is True
            and bool(answer)
            and context_sufficient is True
            and valid_citations
            and validation_data.get("valid") is True
        )

        support = None

        # =====================================================
        # STAGE 7: CLAIM GROUNDING
        # =====================================================

        if response_success:

            verified = [
            {
                **document,
                "id": document_id(document.get("id")),
            }
            for document in knowledge_results
            if (
                isinstance(document, dict)
                and document.get("status_verifikasi")
                == "terverifikasi"
                and document_id(document.get("id"))
            )
        ]

            if validation_data.get("mode") == "NATURAL_PARAPHRASE":

                support = verify_natural_answer(
                    answer=answer,
                    question=question,
                    docs=verified,
                    ids=used_knowledge_ids,
                    passage=validation_data.get("passage"),
                )

            else:

                support = verify_answer(
                    answer,
                    question,
                    verified,
                    used_knowledge_ids,
                )

            support_claims = (
                support.get("claims")
                if isinstance(support, dict)
                else None
            )

            validation_claims = validation_data.get(
                "claims"
            )

            claims_match = (
                isinstance(support_claims, list)
                and isinstance(validation_claims, list)
                and len(support_claims)
                == len(validation_claims)
                and all(
                    isinstance(actual, dict)
                    and isinstance(expected, dict)
                    and self._clean_text(
                        actual.get("text")
                    )
                    == self._clean_text(
                        expected.get("text")
                    )
                    and actual.get("knowledge_id")
                    == expected.get("knowledge_id")
                    and actual.get("status")
                    == expected.get("status")
                    for actual, expected in zip(
                        support_claims,
                        validation_claims,
                    )
                )
            )

            logger.warning(
                "RAG_GROUNDING_DIAGNOSTIC | "
                "support_exists=%s | "
                "claims_match=%s | "
                "support_claims_count=%s | "
                "validation_claims_count=%s",
                bool(support),
                claims_match,
                len(support_claims)
                if isinstance(support_claims, list)
                else 0,
                len(validation_claims)
                if isinstance(validation_claims, list)
                else 0,
            )

            response_success = claims_match

        # =====================================================
        # STAGE 8: RESPONSE FINALIZATION
        # =====================================================

        if not response_success:

            used_knowledge_ids = []
            sources = []

        response_metadata = {
            "success": response_success,
            "source": response_result.get("source"),
            "model": response_result.get("model"),
            "version": response_result.get("version"),
            "fallback_used": response_result.get(
                "fallback_used",
                False,
            ),
            "context_sufficient": context_sufficient,
            "used_knowledge_ids": used_knowledge_ids,
            "sources": sources,
        }

        if response_success:

            response_metadata["validation"] = support

        # =====================================================
        # STAGE 9: INSUFFICIENT KNOWLEDGE / RESPONSE ERROR
        # =====================================================

        if not response_success:

            insufficient = (
                context_sufficient is not True
                or knowledge_count == 0
            )

            status = (
                "KNOWLEDGE_INSUFFICIENT"
                if insufficient
                else "KNOWLEDGE_RESPONSE_ERROR"
            )

            message = (
                "Informasi dalam basis pengetahuan belum cukup "
                "untuk menjawab pertanyaan."
                if insufficient
                else "Jawaban pengetahuan tidak dapat diverifikasi."
            )

            return self._build_result(
                status=status,
                question=question,
                message=message,
                started_at=started_at,
                answer=message,
                parser={
                    "status": "GENERAL_QUERY",
                    "version": self._as_dict(
                        parser_result.get("metadata")
                    ).get("parser_version"),
                    "extraction": extraction,
                },
                knowledge={
                    "count": knowledge_count,
                    "results": knowledge_results,
                    "used_knowledge_ids": used_knowledge_ids,
                    "sources": sources,
                },
                response=response_metadata,
                system_provenance={
                    "question_parser": "QuestionParser",
                    "knowledge_base": "PartuturanKnowledgeBase",
                    "response_generator": (
                        "KnowledgeResponseGenerator"
                    ),
                    "knowledge_source": "BATAK_KNOWLEDGE_BASE",
                    "rule_engine_used": False,
                },
            )

        # =====================================================
        # STAGE 10: SUCCESSFUL GENERAL KNOWLEDGE RESPONSE
        # =====================================================

        return self._build_result(
            status="GENERAL_QUERY",
            question=question,
            message=answer,
            started_at=started_at,
            answer=answer,
            parser={
                "status": "GENERAL_QUERY",
                "version": self._as_dict(
                    parser_result.get("metadata")
                ).get("parser_version"),
                "extraction": extraction,
            },
            knowledge={
                "count": knowledge_count,
                "results": knowledge_results,
                "used_knowledge_ids": used_knowledge_ids,
                "sources": sources,
            },
            response=response_metadata,
            system_provenance={
                "question_parser": "QuestionParser",
                "knowledge_base": "PartuturanKnowledgeBase",
                "response_generator": (
                    "KnowledgeResponseGenerator"
                ),
                "knowledge_source": "BATAK_KNOWLEDGE_BASE",
                "rule_engine_used": False,
            },
        )

    # =========================================================
    # MAIN PIPELINE
    # =========================================================

    def run(
        self,
        question: str,
        user_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        if not isinstance(question, str) or not question.strip():

            raise ValueError(
                "Pertanyaan tidak boleh kosong."
            )

        question = question.strip()
        started_at = self._timestamp()

        if user_context is None:
            user_context = {}

        if not isinstance(user_context, dict):
            raise ValueError(
                "user_context harus berupa dictionary."
            )

        if question.casefold() == "reset":

            user_context.clear()

            return self._build_result(
                "CONTEXT_RESET",
                question,
                "Konteks percakapan telah direset.",
                started_at,
            )

        state = user_context.setdefault("conversation", {})

        if "session_id" not in state:
            state["session_id"] = (
                user_context.get("session_id")
                or str(uuid4())
            )

        result = self._turn(
            question,
            user_context,
            started_at,
            state,
        )

        turn_context.remember(
            state,
            question,
            result,
        )

        prior = state.get("inference") or {}

        explicit = self._is_pair_explanation(
            result["question"]
        )

        if (
            result["status"] == "COMPLETED"
            and prior
            and (
                explicit
                or (prior.get("context") or {}).get("witnesses")
                or prior["status"] in {"INCOMPLETE", "AMBIGUOUS"}
            )
        ):

            explanation = self._previous_explanation(
                state,
                concise=not explicit,
            )

            if not explicit and prior["status"] == "MATCH_FOUND":

                alternatives = (
                    result["inference"]["result"].get(
                        "alternative_terms"
                    )
                    or []
                )

                labels = [
                    alternative["term_name"]
                    for alternative in alternatives
                    if (
                        isinstance(alternative, dict)
                        and alternative.get("term_name")
                    )
                ]

                if labels:
                    explanation["answer"] += (
                        " Istilah umum/alternatif: "
                        + ", ".join(labels)
                        + "."
                    )

            result.update(
                answer=explanation["answer"],
                message=explanation["answer"],
                explanation=explanation,
            )

            result["response"].update(
                source=explanation["source"],
                model=explanation.get("model"),
                validation=explanation["validation"],
                fallback_used=(
                    explanation["validation"]
                    in {
                        "UNSUPPORTED_CLAIMS",
                        "GENERATION_ERROR",
                    }
                ),
            )

        return result

    @staticmethod
    def _is_pair_explanation(question):
        return bool(
            re.match(
                r"jelaskan hubungan\s",
                question,
                re.I,
            )
        )

    def _previous_explanation(
        self,
        state,
        *,
        concise=False,
    ):

        prior = state["inference"]
        context = prior.get("context")

        if context:

            detail = explain_evidence(
                self.response_generator.ollama_client,
                context,
                concise=concise,
            )

            if not context["witnesses"]:

                ids = [
                    reference["rule_id"]
                    for reference in prior.get("references", [])
                ]

                if ids:
                    detail["answer"] += (
                        " Referensi aturan tersimpan: "
                        + ", ".join(dict.fromkeys(ids))
                        + "."
                    )

            return detail

        if prior["status"] in {"INCOMPLETE", "AMBIGUOUS"}:

            text = turn_context.explanation(state)

            return compose(
                self.response_generator.ollama_client,
                [
                    [
                        text,
                        text.replace(
                            "belum dapat dipastikan",
                            "belum bisa ditentukan",
                        ),
                    ]
                ],
            )

        return {
            "answer": turn_context.explanation(state),
            "source": "DETERMINISTIC",
            "validation": "STATUS_ONLY",
        }

    def _turn(
        self,
        question,
        user_context,
        started_at,
        state,
    ):

        # ==================================================
        # STAGE 0: RESUME PENDING DISAMBIGUATION
        # ==================================================

        pending_result = self._resume_entity_disambiguation(
            selection=question,
            user_context=user_context,
        )

        if pending_result is not None:
            return pending_result

        reverse = self._reverse_followup(
            question,
            state,
            started_at,
        )

        if reverse is not None:
            return reverse

        state.pop("reverse_lookup", None)

        pronoun_term = re.fullmatch(
            r"(?:mengapa|kenapa) "
            r"(?:dia|orang tersebut) "
            r"(?:disebut|termasuk) (.+?)[?!.]*",
            question,
            re.I,
        )

        action, roles = turn_context.interpret(
            question,
            state,
        )

        if pronoun_term:

            prior = state.get("inference") or {}
            names = reverse_terms(pronoun_term[1])

            same_term = (
                len(names) == 1
                and names[0]["term_id"]
                == (prior.get("context") or {}).get("term_id")
            )

            action = (
                "explain"
                if prior
                and (
                    same_term
                    or prior["status"] != "MATCH_FOUND"
                )
                else "clarify"
            )

        if action == "explain":

            prior = state["inference"]
            detail = self._previous_explanation(state)
            answer = detail["answer"]

            return self._build_result(
                "PREVIOUS_RESULT_EXPLAINED",
                question,
                answer,
                started_at,
                answer=answer,
                explanation=detail,
                previous_question=prior["question"],
                previous_status=prior["status"],
                previous_references=deepcopy(
                    prior.get("references", [])
                ),
            )

        if action == "clarify":

            return self._build_result(
                "NEEDS_CLARIFICATION",
                question,
                "Sebutkan siapa ego dan siapa target yang Anda maksud.",
                started_at,
                contextual=True,
                clarification={
                    "required": True,
                    "reason": "UNRESOLVED_REFERENCE",
                },
            )

        state.pop("choice", None)

        if action == "infer":

            extraction = {
                "intent": "RELATIONSHIP_QUERY",
                "context_used": True,
                "ego_name": roles["ego"]["name"],
                "target_name": roles["target"]["name"],
            }

            return self._relationship_turn(
                question,
                extraction,
                {},
                started_at,
                user_context,
                {
                    role: person
                    for role, person in roles.items()
                    if "id" in person
                },
            )

        # ==================================================
        # STAGE 1: QUESTION PARSING
        # ==================================================

        try:

            parser_result = self.question_parser.parse(
                question=re.sub(
                    r"^jelaskan hubungan\s+",
                    "Apa hubungan ",
                    question,
                    flags=re.I,
                ),
                user_context=user_context,
            )

        except Exception:

            logger.exception(
                "QuestionParser mengalami kesalahan."
            )

            return self._build_result(
                status="PARSER_ERROR",
                question=question,
                message="Pertanyaan gagal diproses.",
                started_at=started_at,
                error={
                    "stage": "QUESTION_PARSING",
                },
            )

        if not isinstance(parser_result, dict):

            return self._build_result(
                status="PARSER_ERROR",
                question=question,
                message=(
                    "QuestionParser menghasilkan format "
                    "respons yang tidak valid."
                ),
                started_at=started_at,
            )

        if not parser_result.get("success", False):

            return self._build_result(
                status=parser_result.get(
                    "status",
                    "PARSER_ERROR",
                ),
                question=question,
                message=parser_result.get(
                    "error",
                    "Pertanyaan gagal diproses oleh QuestionParser.",
                ),
                started_at=started_at,
                parser=parser_result,
            )

        extraction = self._as_dict(
            parser_result.get("extraction")
        )

        parser_metadata = self._as_dict(
            parser_result.get("metadata")
        )

        parser_status = str(
            parser_result.get("status", "UNKNOWN")
        ).upper()

        if parser_status == "REVERSE_LOOKUP":

            return self._reverse_request(
                question,
                state,
                started_at,
                extraction["term"],
                name=extraction["ego_name"],
            )

        # ==================================================
        # ROUTE 1: GENERAL KNOWLEDGE
        # ==================================================

        if parser_status == "GENERAL_QUERY":

            return self._run_general_knowledge(
                question=question,
                parser_result=parser_result,
                extraction=extraction,
                started_at=started_at,
            )

        # ==================================================
        # UNSUPPORTED INTENT
        # ==================================================

        if parser_status == "UNSUPPORTED_INTENT":

            return self._build_result(
                status="UNSUPPORTED_INTENT",
                question=question,
                message=(
                    "Pertanyaan berada di luar ruang lingkup "
                    "sistem TuturIn."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
            )

        # ==================================================
        # CLARIFICATION
        # ==================================================

        # Only an explicit previous ego anchors a singular target pronoun.
        # The parser suggests the reference; the session supplies its stable ID.
        if (
            parser_status in {"PARSED", "NEEDS_CLARIFICATION"}
            and extraction.get("intent") == "RELATIONSHIP_QUERY"
            and re.search(
                r"\b" + turn_context.PRONOUN + r"\b",
                question,
                re.I,
            )
        ):

            people = state.get("people", {})
            name = self._clean_text(
                extraction.get("ego_name")
            )

            if (
                people
                and extraction.get("target_reference") == "PRONOUN"
                and name.casefold()
                == people["ego"]["name"].casefold()
                and re.search(
                    r"(?<!\w)"
                    + re.escape(name)
                    + r"(?!\w)",
                    question,
                    re.I,
                )
                and re.search(
                    r"\bdengan\s+"
                    + turn_context.PRONOUN
                    + r"[?!.]*$",
                    question,
                    re.I,
                )
            ):

                extraction = dict(
                    extraction,
                    ego_name=name,
                    target_name=people["target"]["name"],
                    context_used=True,
                )

                return self._relationship_turn(
                    question,
                    extraction,
                    parser_metadata,
                    started_at,
                    user_context,
                    people,
                )

            return self._build_clarification_result(
                question,
                extraction,
                started_at,
            )

        if parser_status == "NEEDS_CLARIFICATION":

            return self._build_clarification_result(
                question=question,
                extraction=extraction,
                started_at=started_at,
            )

        if parser_status != "PARSED":

            return self._build_result(
                status="PARSER_ERROR",
                question=question,
                message=(
                    "Status QuestionParser tidak dikenali: "
                    f"{parser_status}"
                ),
                started_at=started_at,
                parser=parser_result,
            )

        if extraction.get("intent") != "RELATIONSHIP_QUERY":

            return self._build_result(
                status="UNSUPPORTED_INTENT",
                question=question,
                message=(
                    "Jenis pertanyaan belum didukung "
                    "oleh jalur pemrosesan yang tersedia."
                ),
                started_at=started_at,
                parser=parser_result,
                extraction=extraction,
            )

        # ==================================================
        # STAGE 2: ENTITY RESOLUTION
        # ==================================================

        # Model-proposed names must occur in the question, except an explicitly
        # configured first-person identity. Never trust a model-proposed person ID.
        for role in ("ego", "target"):

            name = self._clean_text(
                extraction.get(role + "_name")
            )

            configured_self = (
                role == "ego"
                and extraction.get("context_used")
                and name == user_context.get("ego_name")
            )

            if (
                name
                and not configured_self
                and not re.search(
                    r"(?<!\w)"
                    + re.escape(name)
                    + r"(?!\w)",
                    question,
                    re.I,
                )
            ):

                return self._build_clarification_result(
                    question,
                    extraction,
                    started_at,
                )

        return self._relationship_turn(
            question,
            extraction,
            parser_metadata,
            started_at,
            user_context,
        )

    def _reverse_followup(
        self,
        question,
        state,
        started_at,
    ):

        text = question.strip().rstrip("?.!").strip()
        pending = state.get("reverse_pending")

        if pending:

            if self._is_cancel_command(text):

                state.pop("reverse_pending")

                return self._build_result(
                    "ENTITY_DISAMBIGUATION_CANCELLED",
                    question,
                    "Pemilihan ego dibatalkan.",
                    started_at,
                )

            selected = self.entity_disambiguator.select(
                pending["selection"],
                text,
            )

            if not selected["success"]:

                return self._build_result(
                    "ENTITY_AMBIGUOUS",
                    question,
                    pending["selection"]["message"],
                    started_at,
                    clarification={
                        "role": "ego",
                        "options": pending["selection"]["options"],
                    },
                )

            state.pop("reverse_pending")

            return self._reverse_request(
                question,
                state,
                started_at,
                pending["term_id"],
                ego={
                    "name": selected["person"]["name"],
                    "id": selected["person_id"],
                },
            )

        previous = state.get("reverse_lookup")

        count = text.casefold() == "berapa jumlahnya"
        explain = text.casefold() == "jelaskan salah satu hasilnya"

        named = (
            re.fullmatch(
                r"jelaskan hasil (?:untuk )?(.+)",
                text,
                re.I,
            )
            if previous
            else None
        )

        pronoun = re.fullmatch(
            r"(?:mengapa|kenapa) "
            r"(?:dia|orang tersebut) "
            r"(?:disebut|termasuk) (.+)",
            text,
            re.I,
        )

        if previous and (
            pronoun
            or re.fullmatch(
                turn_context.EXPLANATION,
                text,
                re.I,
            )
        ):

            terms = reverse_terms(pronoun[1]) if pronoun else []

            if (
                not previous.get("selected_target")
                or (
                    pronoun
                    and not any(
                        term["term_id"] == previous["term_id"]
                        for term in terms
                    )
                )
            ):

                return self._build_result(
                    "NEEDS_CLARIFICATION",
                    question,
                    "Sebutkan nomor hasil dan istilah yang dimaksud.",
                    started_at,
                )

            named = re.fullmatch(
                r"(.+)",
                previous["selected_target"],
            )

        change = re.fullmatch(
            r"(?:kalau|bagaimana dengan) (.+?)(?:-nya)?",
            text,
            re.I,
        )

        ego_change = re.fullmatch(
            r"(?:ganti ego(?: menjadi)?|kalau egonya|kalau dengan) (.+)",
            text,
            re.I,
        )

        if previous and ego_change:

            return self._reverse_request(
                question,
                state,
                started_at,
                previous["term_id"],
                name=ego_change[1],
            )

        if (
            change
            and (previous or reverse_terms(change[1]))
            and not re.search(r"\bdengan\b", change[1], re.I)
        ):

            return self._reverse_request(
                question,
                state,
                started_at,
                change[1],
                ego=previous["ego"] if previous else None,
            )

        if not (count or explain or named):
            return None

        if not previous:

            return self._build_result(
                "NEEDS_CLARIFICATION",
                question,
                "Sebutkan istilah dan nama ego untuk pencarian yang dimaksud.",
                started_at,
            )

        entries = previous.get("entries", [])

        example = (
            entries[0]
            if entries
            else previous.get("example")
        )

        if named:

            key = named[1].casefold()

            matches = [
                item
                for index, item in enumerate(entries, 1)
                if key in {
                    f"nomor {index}",
                    item["target_id"].casefold(),
                    (item.get("name") or "").casefold(),
                }
            ]

            if len(matches) != 1:

                previous.pop("selected_target", None)

                return self._build_result(
                    "NEEDS_CLARIFICATION",
                    question,
                    "Sebutkan nomor dari daftar, misalnya ‘Jelaskan hasil nomor 2’.",
                    started_at,
                )

            example = matches[0]

        answer = previous["summary"]
        detail = None

        if (explain or named) and example:

            label = ResponseGenerator.reverse_label(
                example["target_id"],
                example.get("name"),
            )

            previous["selected_target"] = example["target_id"]
            context = example.get("context")

            if context:

                detail = explain_evidence(
                    self.response_generator.ollama_client,
                    context,
                )

            answer = (
                (
                    detail["answer"]
                    if detail
                    else f"Rincian jalur untuk {label} belum tersedia."
                )
                + f" Aturan: {', '.join(example['rule_ids'])}. "
                + f"Fakta: {', '.join(example['fact_ids'])}. "
                + f"Jalur: {', '.join(example['path_ids'])}. "
                + answer
            )

        return self._build_result(
            "REVERSE_LOOKUP",
            question,
            answer,
            started_at,
            answer=answer,
            previous_result=True,
            explanation=detail,
            overall_status=previous["overall_status"],
            extraction={
                "intent": "REVERSE_LOOKUP",
            },
        )

    def _reverse_request(
        self,
        question,
        state,
        started_at,
        label,
        *,
        name=None,
        ego=None,
    ):

        state.pop("reverse_lookup", None)

        terms = reverse_terms(label)

        if len(terms) != 1:

            return self._build_result(
                "NEEDS_CLARIFICATION",
                question,
                "Sebutkan satu istilah Partuturan atau ID istilah yang dimaksud.",
                started_at,
            )

        term = terms[0]

        if ego is None:

            if (
                not name
                or name.casefold() in {
                    "saya",
                    "aku",
                    "dia",
                    "beliau",
                    "mereka",
                    "orang itu",
                    "orang tersebut",
                }
            ):

                return self._build_result(
                    "NEEDS_CLARIFICATION",
                    question,
                    "Siapa nama ego yang dimaksud?",
                    started_at,
                )

            try:

                resolved = self.entity_resolver.resolve(name)

            except Exception:

                logger.exception(
                    "Resolusi ego reverse lookup gagal."
                )

                return self._build_result(
                    "ENTITY_RESOLUTION_ERROR",
                    question,
                    "Pencarian ego gagal.",
                    started_at,
                )

            if resolved["status"] == "AMBIGUOUS":

                selection = self.entity_disambiguator.create_pending(
                    resolved,
                    "ego",
                    question,
                )

                if selection["success"]:

                    state["reverse_pending"] = {
                        "term_id": term["term_id"],
                        "selection": selection,
                    }

                    return self._build_result(
                        "ENTITY_AMBIGUOUS",
                        question,
                        selection["message"],
                        started_at,
                        clarification={
                            "role": "ego",
                            "options": selection["options"],
                        },
                    )

            if resolved["status"] == "NOT_FOUND":

                return self._build_result(
                    "ENTITY_NOT_FOUND",
                    question,
                    f"Ego {name} tidak ditemukan.",
                    started_at,
                )

            if (
                resolved["status"] != "RESOLVED"
                or not resolved.get("person_id")
            ):

                return self._build_result(
                    "ENTITY_RESOLUTION_ERROR",
                    question,
                    "Identitas ego belum terverifikasi.",
                    started_at,
                    error={
                        "type": resolved["status"],
                    },
                )

            ego = {
                "id": resolved["person_id"],
                "name": (
                    (resolved.get("person") or {}).get("name")
                    or name
                ),
            }

        try:

            if self.candidate_verifier is None:

                self.candidate_verifier = PairwiseCandidateVerifier(
                    self.inference_pipeline.graph_retriever,
                    self.inference_pipeline,
                )

            result = self.candidate_verifier.verify(
                ego["id"],
                term["term_id"],
            )

            if result["overall_status"] == "FAILED":

                return self._build_result(
                    "REVERSE_LOOKUP_FAILED",
                    question,
                    "Pencarian kandidat gagal.",
                    started_at,
                    reverse_lookup=result,
                    error={
                        "type": result["reason"],
                    },
                )

            verified = result["verified_candidates"]

            try:

                display_ids = [
                    row["target_id"]
                    for row in verified
                ]

                for row in verified:

                    for hit in row.get("evidence", []):

                        if hit.get("term_id") == term["term_id"]:

                            for key, proof in hit.items():

                                if (
                                    key.endswith("_path")
                                    and isinstance(proof, dict)
                                ):

                                    display_ids.extend(
                                        proof.get("node_ids") or []
                                    )

                names = (
                    self.entity_resolver.names_by_id(
                        list(dict.fromkeys(display_ids))
                    )
                    if verified
                    else {}
                )

            except Exception:

                logger.exception(
                    "Nama tampilan kandidat tidak dapat diambil."
                )

                names = {}

            if not isinstance(names, dict):
                names = {}

            summary, answer = self.response_generator.reverse_summary(
                result,
                ego,
                term,
                names,
            )

        except Exception as exc:

            logger.exception(
                "Reverse lookup gagal."
            )

            return self._build_result(
                "REVERSE_LOOKUP_FAILED",
                question,
                "Verifikasi kandidat gagal.",
                started_at,
                error={
                    "type": type(exc).__name__,
                },
            )

        entries = []

        for row in verified:

            target = {
                "id": row["target_id"],
                "name": names.get(row["target_id"]),
            }

            context = evidence_context(
                ego,
                target,
                term["term_id"],
                term["term_name"],
                row.get("evidence", []),
            )

            for witness in context["witnesses"]:

                witness["names"] = {
                    key: names[key]
                    for key in witness["node_ids"]
                    if key in names
                }

            entry = dict(
                target_id=target["id"],
                name=target["name"],
                context=context,
            )

            for field in (
                "rule_id",
                "fact_id",
                "path_id",
            ):

                entry[field + "s"] = (
                    sorted({
                        witness[field]
                        for witness in context["witnesses"]
                    })
                    if "evidence" in row
                    else deepcopy(row[field + "s"])
                )

            entries.append(entry)

        groups = []

        for number, (entry, row) in enumerate(
            zip(entries, verified),
            1,
        ):

            context = entry["context"]
            label = entry["name"] or f"orang nomor {number}"

            if context["witnesses"]:

                groups.append(
                    path_options(
                        context,
                        context["witnesses"][0],
                        names,
                    )
                )

            else:

                rules = ", ".join(row["rule_ids"])

                if (
                    rules
                    and row["fact_ids"]
                    and row["path_ids"]
                ):

                    groups.append([
                        f"Untuk {label}, hasil verifikasi merujuk "
                        f"pada {rules}. Rincian jalur belum tersedia."
                    ])

                else:

                    groups.append([
                        f"Rincian jalur untuk {label} belum tersedia."
                    ])

        presentation = {}

        if groups:

            detail = compose(
                self.response_generator.ollama_client,
                groups,
            )

            answer += (
                "\n\nDasar hubungan\n"
                + detail["answer"]
            )

            presentation["response"] = dict(
                detail,
                fallback_used=detail["source"] != "QWEN",
            )

        state["reverse_lookup"] = {
            "ego": ego,
            "term_id": term["term_id"],
            "term_name": term["term_name"],
            "summary": summary,
            "overall_status": result["overall_status"],
            "entries": entries,
        }

        return self._build_result(
            "REVERSE_LOOKUP",
            question,
            answer,
            started_at,
            answer=answer,
            extraction={
                "intent": "REVERSE_LOOKUP",
            },
            reverse_lookup=result,
            overall_status=result["overall_status"],
            **presentation,
        )

    def _relationship_turn(
        self,
        question,
        extraction,
        parser_metadata,
        started_at,
        user_context,
        bound=None,
    ):

        entity_result = self._resolve_entities(
            question=question,
            extraction=extraction,
            parser_metadata=parser_metadata,
            started_at=started_at,
            user_context=user_context,
            bound=bound,
        )

        # If disambiguation is needed or resolution failed,
        # return its result directly.
        if (
            not entity_result.get("success", False)
            or not entity_result.get("ego_id")
            or not entity_result.get("target_id")
        ):

            return entity_result

        # ==================================================
        # STAGE 3: UNIFIED RELATIONSHIP EXECUTION
        # ==================================================

        return self._execute_relationship_pipeline(
            question=question,
            extraction=extraction,
            parser_metadata=parser_metadata,
            entity_data=entity_result,
            started_at=started_at,
        )