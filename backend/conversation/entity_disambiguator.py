
"""
TuturIn - Entity Disambiguator
Version: 1.0.0

Responsibilities:
1. Prepare ambiguous entity candidates for clarification.
2. Generate user-friendly candidate descriptions.
3. Validate user selections.
4. Resolve candidates only after explicit confirmation.
5. Preserve candidate identity and provenance.

This module does NOT:
- Query Neo4j.
- Infer kinship relationships.
- Determine partuturan terms.
- Modify Knowledge Graph data.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional


logger = logging.getLogger(__name__)


class EntityDisambiguator:

    COMPONENT_NAME = "TuturIn Entity Disambiguator"
    VERSION = "1.0.0"

    STATUS_AWAITING = "AWAITING_ENTITY_SELECTION"
    STATUS_SELECTED = "ENTITY_RESOLVED"
    STATUS_INVALID = "ENTITY_SELECTION_INVALID"
    STATUS_ERROR = "DISAMBIGUATION_ERROR"

    GENDER_LABELS = {
        "male": "Laki-laki",
        "man": "Laki-laki",
        "laki-laki": "Laki-laki",
        "laki laki": "Laki-laki",
        "pria": "Laki-laki",

        "female": "Perempuan",
        "woman": "Perempuan",
        "perempuan": "Perempuan",
        "wanita": "Perempuan",
    }

    def __init__(self):

        logger.info(
            "%s berhasil diinisialisasi. Version=%s",
            self.COMPONENT_NAME,
            self.VERSION,
        )

    # =========================================================
    # NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_text(value: Any) -> str:

        if not isinstance(value, str):
            return ""

        return " ".join(
            value.strip().casefold().split()
        )

    @classmethod
    def _normalize_gender(cls, gender: Any) -> Optional[str]:

        normalized = cls._normalize_text(gender)

        if not normalized:
            return None

        return cls.GENDER_LABELS.get(normalized)

    @staticmethod
    def _valid_candidate(candidate: Any) -> bool:

        return (
            isinstance(candidate, dict)
            and candidate.get("id") is not None
            and str(candidate.get("id")).strip() != ""
        )

    # =========================================================
    # CANDIDATE PRESENTATION
    # =========================================================

    @classmethod
    def _build_candidate_description(
        cls,
        candidate: Dict[str, Any],
        index: int,
    ) -> Dict[str, Any]:

        gender = cls._normalize_gender(
            candidate.get("gender")
        )

        return {
            "choice": index,
            "name": candidate.get("name") or "Tidak diketahui",
            "gender": gender or "Tidak diketahui",
            "marga": candidate.get("marga") or "Tidak diketahui",
            "generasi": (
                candidate.get("generasi")
                if candidate.get("generasi") is not None
                else "Tidak diketahui"
            ),
        }

    # =========================================================
    # BUILD CLARIFICATION
    # =========================================================

    def create_pending(
        self,
        resolution_result: Dict[str, Any],
        role: str,
        original_question: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Membuat data klarifikasi untuk hasil AMBIGUOUS.

        role:
            ego atau target.

        original_question:
            Pertanyaan awal pengguna agar dapat dilanjutkan
            setelah identitas dikonfirmasi.
        """

        if not isinstance(resolution_result, dict):

            return self._error(
                "Hasil entity resolution tidak valid."
            )

        if resolution_result.get("status") != "AMBIGUOUS":

            return self._error(
                "Disambiguation hanya dapat dilakukan "
                "pada hasil AMBIGUOUS."
            )

        if role not in {"ego", "target"}:

            return self._error(
                "Role harus berupa ego atau target."
            )

        candidates = resolution_result.get("candidates")

        if not isinstance(candidates, list) or len(candidates) < 2:

            return self._error(
                "Kandidat ambigu tidak tersedia."
            )

        invalid_candidates = [
            item for item in candidates
            if not self._valid_candidate(item)
        ]

        if invalid_candidates:

            return self._error(
                "Terdapat kandidat dengan ID yang tidak valid."
            )

        candidate_ids = [
            str(item["id"])
            for item in candidates
        ]

        if len(candidate_ids) != len(set(candidate_ids)):

            return self._error(
                "Ditemukan ID kandidat yang duplikat."
            )

        descriptions = [
            self._build_candidate_description(
                candidate,
                index,
            )
            for index, candidate in enumerate(
                candidates,
                start=1,
            )
        ]

        return {
            "success": True,
            "status": self.STATUS_AWAITING,
            "role": role,
            "input_name": resolution_result.get("input_name"),
            "normalized_name": resolution_result.get(
                "normalized_name"
            ),
            "original_question": original_question,
            "candidates": candidates,
            "candidate_count": len(candidates),
            "options": descriptions,
            "message": self._build_question(
                resolution_result.get("input_name"),
                descriptions,
            ),
            "provenance": {
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
                "source": "ENTITY_RESOLVER",
            },
        }

    # =========================================================
    # QUESTION GENERATOR
    # =========================================================

    @staticmethod
    def _build_question(
        name: Optional[str],
        options: List[Dict[str, Any]],
    ) -> str:

        display_name = name or "individu tersebut"

        lines = [
            f"Ditemukan beberapa individu bernama {display_name}.",
            "Silakan pilih individu yang Anda maksud:",
            "",
        ]

        for option in options:

            lines.append(
                f"{option['choice']}. "
                f"{option['name']} | "
                f"{option['gender']} | "
                f"Marga: {option['marga']} | "
                f"Generasi: {option['generasi']}"
            )

        lines.extend([
            "",
            "Anda dapat menjawab dengan nomor pilihan "
            "atau atribut pembeda, misalnya 'yang laki-laki'.",
        ])

        return "\n".join(lines)

    # =========================================================
    # SELECTION PARSING
    # =========================================================

    @staticmethod
    def _parse_choice(selection: Any) -> Optional[int]:

        if isinstance(selection, int) and not isinstance(
            selection, bool
        ):
            return selection if selection > 0 else None

        if not isinstance(selection, str):
            return None

        normalized = selection.strip().casefold()

        if normalized.isdigit():

            choice = int(normalized)

            return choice if choice > 0 else None

        number_aliases = {
            "pertama": 1,
            "nomor pertama": 1,
            "pilihan pertama": 1,
            "kedua": 2,
            "nomor kedua": 2,
            "pilihan kedua": 2,
            "ketiga": 3,
            "nomor ketiga": 3,
            "pilihan ketiga": 3,
        }

        return number_aliases.get(normalized)

    # =========================================================
    # SELECTION VALIDATION
    # =========================================================

    def select(
        self,
        pending: Dict[str, Any],
        selection: Any,
    ) -> Dict[str, Any]:
        """
        Memilih kandidat berdasarkan:
        - Nomor pilihan.
        - Atribut gender yang menghasilkan satu kandidat.

        Contoh:
            select(pending, "1")
            select(pending, "yang laki-laki")
            select(pending, "perempuan")

        Tidak memilih otomatis jika hasilnya lebih dari satu.
        """

        if not isinstance(pending, dict):

            return self._error(
                "Data klarifikasi tidak valid."
            )

        if pending.get("status") != self.STATUS_AWAITING:

            return self._error(
                "Tidak ada klarifikasi identitas yang aktif."
            )

        candidates = pending.get("candidates")

        if not isinstance(candidates, list) or len(candidates) < 2:

            return self._error(
                "Daftar kandidat tidak valid."
            )

        # -----------------------------------------------------
        # SELECTION BY NUMBER
        # -----------------------------------------------------

        choice = self._parse_choice(selection)

        if choice is not None:

            if choice > len(candidates):

                return self._invalid_selection(
                    pending,
                    "Nomor pilihan tidak tersedia.",
                )

            selected = candidates[choice - 1]

            return self._confirm(
                pending,
                selected,
                selection_method="EXPLICIT_CHOICE",
            )

        # -----------------------------------------------------
        # SELECTION BY GENDER
        # -----------------------------------------------------

        normalized_selection = self._normalize_text(
            selection
        )

        gender_selection = None

        if normalized_selection in {
            "laki-laki",
            "laki laki",
            "pria",
            "male",
            "yang laki-laki",
            "yang laki laki",
            "yang pria",
        }:
            gender_selection = "Laki-laki"

        elif normalized_selection in {
            "perempuan",
            "wanita",
            "female",
            "yang perempuan",
            "yang wanita",
        }:
            gender_selection = "Perempuan"

        if gender_selection:

            matches = [
                candidate
                for candidate in candidates
                if self._normalize_gender(
                    candidate.get("gender")
                ) == gender_selection
            ]

            if len(matches) == 1:

                return self._confirm(
                    pending,
                    matches[0],
                    selection_method="GENDER_ATTRIBUTE",
                )

            if len(matches) > 1:

                return self._invalid_selection(
                    pending,
                    (
                        f"Ditemukan lebih dari satu kandidat "
                        f"berjenis kelamin {gender_selection}. "
                        "Silakan pilih berdasarkan nomor."
                    ),
                )

            return self._invalid_selection(
                pending,
                (
                    f"Tidak ditemukan kandidat dengan "
                    f"jenis kelamin {gender_selection}."
                ),
            )

        return self._invalid_selection(
            pending,
            "Pilihan belum dapat diidentifikasi. "
            "Silakan gunakan nomor atau atribut yang tersedia.",
        )

    # =========================================================
    # CONFIRMATION
    # =========================================================

    def _confirm(
        self,
        pending: Dict[str, Any],
        candidate: Dict[str, Any],
        selection_method: str,
    ) -> Dict[str, Any]:

        if not self._valid_candidate(candidate):

            return self._error(
                "Kandidat terpilih tidak memiliki ID valid."
            )

        person = dict(candidate)

        return {
            "success": True,
            "status": self.STATUS_SELECTED,
            "role": pending.get("role"),
            "person": person,
            "person_id": person["id"],
            "input_name": pending.get("input_name"),
            "original_question": pending.get(
                "original_question"
            ),
            "selection_method": selection_method,
            "message": (
                f"Identitas {person.get('name')} "
                "berhasil dikonfirmasi."
            ),
            "provenance": {
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
                "source": "ENTITY_RESOLVER",
                "selection_method": selection_method,
            },
        }

    # =========================================================
    # INVALID SELECTION
    # =========================================================

    def _invalid_selection(
        self,
        pending: Dict[str, Any],
        message: str,
    ) -> Dict[str, Any]:

        return {
            "success": False,
            "status": self.STATUS_INVALID,
            "role": pending.get("role"),
            "person": None,
            "person_id": None,
            "message": message,
            "options": pending.get("options", []),
            "provenance": {
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
            },
        }

    # =========================================================
    # ERROR
    # =========================================================

    def _error(
        self,
        message: str,
    ) -> Dict[str, Any]:

        logger.error(
            "%s: %s",
            self.COMPONENT_NAME,
            message,
        )

        return {
            "success": False,
            "status": self.STATUS_ERROR,
            "person": None,
            "person_id": None,
            "message": message,
            "provenance": {
                "component": self.COMPONENT_NAME,
                "component_version": self.VERSION,
            },
        }
