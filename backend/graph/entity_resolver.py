
"""
TuturIn - Entity Resolver
Version: 1.0.0

Responsibilities:
1. Resolve person names into Neo4j Person IDs.
2. Perform case-insensitive exact name matching.
3. Detect missing and ambiguous entities.
4. Preserve all matching candidates.
5. Never select an arbitrary person.

This module does NOT:
- Infer kinship relationships.
- Determine partuturan terms.
- Modify Knowledge Graph data.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

try:
    from neo4j.exceptions import Neo4jError
except ImportError:
    # Impor untuk unit-test offline tetap dapat digunakan; koneksi riil
    # memerlukan paket neo4j dari requirements.txt.
    class Neo4jError(Exception):
        pass

from config import GRAPH_CONFIG


logger = logging.getLogger(__name__)


class EntityResolutionError(Exception):
    """Error raised during entity resolution."""


class EntityResolver:

    COMPONENT_NAME = "TuturIn Entity Resolver"
    VERSION = "1.0.0"

    def __init__(self, connection):

        if connection is None:
            raise ValueError(
                "Koneksi Neo4j wajib diberikan."
            )

        self.connection = connection

        self.person_label = GRAPH_CONFIG.person_label
        self.id_property = GRAPH_CONFIG.person_id_property
        self.name_property = GRAPH_CONFIG.person_name_property
        self.gender_property = GRAPH_CONFIG.person_gender_property
        self.clan_property = GRAPH_CONFIG.person_clan_property
        self.generation_property = (
            GRAPH_CONFIG.person_generation_property
        )

        self._validate_configuration()

        logger.info(
            "%s berhasil diinisialisasi. Version=%s",
            self.COMPONENT_NAME,
            self.VERSION,
        )

    # =========================================================
    # CONFIGURATION
    # =========================================================

    def _validate_configuration(self):

        identifiers = {
            "person_label": self.person_label,
            "id_property": self.id_property,
            "name_property": self.name_property,
            "gender_property": self.gender_property,
            "clan_property": self.clan_property,
            "generation_property": self.generation_property,
        }

        for name, value in identifiers.items():

            if (
                not isinstance(value, str)
                or not re.fullmatch(
                    r"[A-Za-z_][A-Za-z0-9_]*",
                    value,
                )
            ):
                raise ValueError(
                    f"Identifier konfigurasi tidak valid: {name}"
                )

    # =========================================================
    # INPUT NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_name(name: Any) -> str:

        if not isinstance(name, str):
            raise ValueError(
                "Nama individu harus berupa string."
            )

        normalized = " ".join(name.strip().split())

        if not normalized:
            raise ValueError(
                "Nama individu tidak boleh kosong."
            )

        return normalized

    # =========================================================
    # PERSON NORMALIZATION
    # =========================================================

    def _normalize_person(
        self,
        node,
    ) -> Dict[str, Any]:

        properties = dict(node)

        return {
            "id": properties.get(self.id_property),
            "name": properties.get(self.name_property),
            "gender": properties.get(self.gender_property),
            "marga": properties.get(self.clan_property),
            "generasi": properties.get(
                self.generation_property
            ),
        }

    # =========================================================
    # QUERY
    # =========================================================

    def names_by_id(self, person_ids: List[str]) -> Dict[str, str]:
        """Read display names for unambiguous Person IDs in one round trip."""
        if not person_ids:
            return {}
        query = f"""
        MATCH (p:{self.person_label})
        WHERE p.{self.id_property} IN $ids
        WITH p.{self.id_property} AS id, count(p) AS matches, collect(p.{self.name_property}) AS names
        WHERE matches = 1
        RETURN id, head(names) AS name
        """
        with self.connection.session() as session:
            return {row["id"]: " ".join(row["name"].split())
                    for row in session.run(query, ids=list(dict.fromkeys(person_ids)))
                    if isinstance(row["name"], str) and row["name"].strip()}

    def _build_query(self) -> str:

        return f"""
        MATCH (person:{self.person_label})

        WHERE
            person.{self.name_property} IS NOT NULL
            AND toLower(trim(toString(
                person.{self.name_property}
            ))) = $normalized_name

        RETURN person

        ORDER BY
            person.{self.id_property} ASC
        """

    # =========================================================
    # RESULT BUILDER
    # =========================================================

    def _build_result(
        self,
        status: str,
        input_name: str,
        normalized_name: str,
        candidates: Optional[List[Dict[str, Any]]] = None,
        message: Optional[str] = None,
    ) -> Dict[str, Any]:

        candidates = candidates or []

        person = (
            candidates[0]
            if status == "RESOLVED"
            else None
        )

        return {
            "success": status in {
                "RESOLVED",
                "NOT_FOUND",
                "AMBIGUOUS",
            },

            "status": status,

            "input_name": input_name,
            "normalized_name": normalized_name,

            "person": person,

            "person_id": (
                person["id"]
                if person
                else None
            ),

            "candidates": candidates,
            "candidate_count": len(candidates),

            "message": message or "",

            "provenance": {
                "source": "NEO4J",
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
                "matching_strategy": "CASE_INSENSITIVE_EXACT",
                "person_label": self.person_label,
                "name_property": self.name_property,
                "id_property": self.id_property,
            },
        }

    # =========================================================
    # PUBLIC API
    # =========================================================

    def resolve(
        self,
        name: str,
    ) -> Dict[str, Any]:
        """
        Resolve satu nama individu.

        Status:
            RESOLVED:
                Tepat satu individu ditemukan.

            NOT_FOUND:
                Tidak ada individu yang cocok.

            AMBIGUOUS:
                Lebih dari satu individu ditemukan.

            INVALID_INPUT:
                Input nama tidak valid.

            GRAPH_QUERY_ERROR:
                Query Neo4j mengalami kesalahan.

            INVALID_GRAPH_DATA:
                Data individu tidak memiliki ID.
        """

        try:

            normalized_name = self._normalize_name(name)

        except ValueError as exc:

            return {
                "success": False,
                "status": "INVALID_INPUT",
                "input_name": name,
                "normalized_name": None,
                "person": None,
                "person_id": None,
                "candidates": [],
                "candidate_count": 0,
                "message": str(exc),
                "provenance": {
                    "component": self.COMPONENT_NAME,
                    "component_version": self.VERSION,
                },
            }

        try:

            query = self._build_query()

            with self.connection.session() as session:

                records = session.run(
                    query,
                    normalized_name=normalized_name.casefold(),
                )

                candidates = [
                    self._normalize_person(record["person"])
                    for record in records
                ]

            # -------------------------------------------------
            # VALIDATE GRAPH DATA
            # -------------------------------------------------

            invalid_candidates = [
                candidate
                for candidate in candidates
                if not candidate.get("id")
            ]

            if invalid_candidates:

                logger.error(
                    "Ditemukan Person tanpa ID. Name=%s",
                    normalized_name,
                )

                return self._build_result(
                    status="INVALID_GRAPH_DATA",
                    input_name=name,
                    normalized_name=normalized_name,
                    candidates=candidates,
                    message=(
                        "Data Person ditemukan tetapi terdapat "
                        "individu tanpa ID."
                    ),
                )

            # -------------------------------------------------
            # NOT FOUND
            # -------------------------------------------------

            if len(candidates) == 0:

                return self._build_result(
                    status="NOT_FOUND",
                    input_name=name,
                    normalized_name=normalized_name,
                    message=(
                        f"Individu dengan nama '{normalized_name}' "
                        "tidak ditemukan."
                    ),
                )

            # -------------------------------------------------
            # AMBIGUOUS
            # -------------------------------------------------

            if len(candidates) > 1:

                logger.warning(
                    "Nama ambigu ditemukan: %s | candidates=%s",
                    normalized_name,
                    len(candidates),
                )

                return self._build_result(
                    status="AMBIGUOUS",
                    input_name=name,
                    normalized_name=normalized_name,
                    candidates=candidates,
                    message=(
                        f"Ditemukan {len(candidates)} individu "
                        f"dengan nama '{normalized_name}'. "
                        "Identitas harus dipilih atau diklarifikasi."
                    ),
                )

            # -------------------------------------------------
            # RESOLVED
            # -------------------------------------------------

            return self._build_result(
                status="RESOLVED",
                input_name=name,
                normalized_name=normalized_name,
                candidates=candidates,
                message="Individu berhasil diidentifikasi.",
            )

        except Neo4jError as exc:

            logger.exception(
                "Neo4j error saat entity resolution."
            )

            return {
                "success": False,
                "status": "GRAPH_QUERY_ERROR",
                "input_name": name,
                "normalized_name": normalized_name,
                "person": None,
                "person_id": None,
                "candidates": [],
                "candidate_count": 0,
                "message": (
                    "Terjadi kesalahan saat mencari individu "
                    "di Knowledge Graph."
                ),
                "error_type": type(exc).__name__,
                "provenance": {
                    "source": "NEO4J",
                    "component": self.COMPONENT_NAME,
                    "component_version": self.VERSION,
                },
            }

        except Exception as exc:

            logger.exception(
                "Unexpected error saat entity resolution."
            )

            return {
                "success": False,
                "status": "RESOLUTION_ERROR",
                "input_name": name,
                "normalized_name": normalized_name,
                "person": None,
                "person_id": None,
                "candidates": [],
                "candidate_count": 0,
                "message": (
                    "Entity resolution gagal dijalankan."
                ),
                "error_type": type(exc).__name__,
                "provenance": {
                    "source": "NEO4J",
                    "component": self.COMPONENT_NAME,
                    "component_version": self.VERSION,
                },
            }

    # =========================================================
    # MULTIPLE ENTITY RESOLUTION
    # =========================================================

    def resolve_many(
        self,
        names: Dict[str, str],
    ) -> Dict[str, Any]:
        """
        Resolve beberapa entitas sekaligus.

        Contoh:
            {
                "ego": "Hutagurgur",
                "target": "Hariara"
            }

        Setiap nama tetap memiliki hasil independen.
        """

        if not isinstance(names, dict) or not names:

            return {
                "success": False,
                "status": "INVALID_INPUT",
                "results": {},
                "message": (
                    "names harus berupa dictionary nonkosong."
                ),
            }

        results = {}

        for key, name in names.items():

            results[key] = self.resolve(name)

        statuses = [
            result["status"]
            for result in results.values()
        ]

        all_resolved = all(
            status == "RESOLVED"
            for status in statuses
        )

        has_ambiguous = (
            "AMBIGUOUS" in statuses
        )

        has_not_found = (
            "NOT_FOUND" in statuses
        )

        has_invalid = any(
            status in {
                "INVALID_INPUT",
                "INVALID_GRAPH_DATA",
                "GRAPH_QUERY_ERROR",
                "RESOLUTION_ERROR",
            }
            for status in statuses
        )

        if all_resolved:

            status = "ALL_RESOLVED"

        elif has_ambiguous:

            status = "AMBIGUOUS"

        elif has_not_found:

            status = "NOT_FOUND"

        elif has_invalid:

            status = "RESOLUTION_ERROR"

        else:

            status = "PARTIALLY_RESOLVED"

        return {
            "success": all_resolved,
            "status": status,
            "results": results,
            "summary": {
                "total": len(results),
                "resolved": sum(
                    1 for item in results.values()
                    if item["status"] == "RESOLVED"
                ),
                "not_found": sum(
                    1 for item in results.values()
                    if item["status"] == "NOT_FOUND"
                ),
                "ambiguous": sum(
                    1 for item in results.values()
                    if item["status"] == "AMBIGUOUS"
                ),
            },
            "provenance": {
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
                "source": "NEO4J",
            },
        }
