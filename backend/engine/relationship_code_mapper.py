
"""
TUTURIN RELATIONSHIP CODE MAPPER
Version: 4.0.0

Pipeline:
Knowledge Graph
    -> RelationshipAnalyzer
    -> RelationshipCodeMapper
    -> Integration Inference Engine
    -> PartuturanRuleEngine

Responsibilities:
- Translate structural relationship facts into Rule Engine codes.
- Preserve original facts, paths, and provenance.
- Never infer missing family relationships.
- Never assign partuturan terms.
- Support one-to-many candidate mapping for ANCESTOR
  and DESCENDANT.
- Distinguish mapped, incomplete, unresolved, unsupported,
  and unregistered facts.
- Preserve compatibility with map_fact() and map_analysis().

Multi-candidate contract:
- mapped_relationship_code = None for multi-candidate results.
- candidate_relationship_codes contains registered candidates.
- unregistered_candidate_codes records candidates unavailable
  in the Rule Engine registry.
- Integration Inference Engine must expand candidates into
  independent evaluation facts.

Age semantics:
relative_age:
    Ego's age relative to target.

relative_age_to_parent:
    Target's age relative to ego's parent.

Marriage evidence contract:
parent_sibling_spouse_evidence = {
    "fact_id": "...",
    "relationship_type": "SPOUSE_OF",
    "subject_id": "PARENT_SIBLING_ID",
    "object_id": "SPOUSE_ID"
}

target_parent_evidence = [
    {
        "fact_id": "...",
        "relationship_type": "PARENT_OF",
        "subject_id": "PARENT_SIBLING_ID",
        "object_id": "TARGET_ID"
    },
    {
        "fact_id": "...",
        "relationship_type": "PARENT_OF",
        "subject_id": "SPOUSE_ID",
        "object_id": "TARGET_ID"
    }
]

The mapper validates evidence structure and consistency.
Evidence authenticity must be guaranteed by the Knowledge Graph
retrieval layer, not by user-provided IDs.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Optional
import re
import sys


VERSION = "4.0.0"


# ============================================================
# 1. PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from domain.affinal import ito_husband_witness
from domain.grandparent import grandparent_codes, grandparent_evidence
from domain.ito import ito_path_evidence
from domain.family_path import grandchild_code
from domain.seniority import seniority_evidence


# ============================================================
# 2. CONFIGURATION
# ============================================================

MAPPER_NAME = "TuturIn Relationship Code Mapper"
MAPPER_VERSION = "4.0.0"

MAPPING_STATUSES = {
    "MAPPED",
    "INCOMPLETE",
    "UNRESOLVED",
    "UNSUPPORTED_RELATIONSHIP",
    "UNREGISTERED_CODE",
}

STRUCTURAL_CODES = {
    "PARENT",
    "SIBLING",
    "SIBLING_CHILD",
    "PARENT_SIBLING",
    "PARENT_SIBLING_CHILD",
    "PARENT_SIBLING_CHILD_SPOUSE",
    "ANCESTOR",
    "DESCENDANT",
    "SELF",
    "UNKNOWN",
    "NOT_APPLICABLE",
}

SPOUSE_RELATION_CODES = {
    "SPOUSE_OF",
    "MARRIED_TO",
}

PARENT_RELATION_CODES = {
    "PARENT_OF",
}

MULTI_CANDIDATE_STRUCTURAL_CODES = {
    "ANCESTOR",
    "DESCENDANT",
}


# ============================================================
# 3. NORMALIZATION
# ============================================================

def _normalize_text(value: Any) -> str:
    if value is None:
        return ""

    value = str(value).strip().lower()
    value = re.sub(r"[_\-]+", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value


def _normalize_code(value: Any) -> str:
    if value is None:
        return ""

    value = _normalize_text(value)

    return re.sub(r"[\s\-]+", "_", value).upper()


def _normalize_gender(value: Any) -> Optional[str]:
    value = _normalize_text(value)

    aliases = {
        "male": "MALE",
        "man": "MALE",
        "laki laki": "MALE",
        "pria": "MALE",

        "female": "FEMALE",
        "woman": "FEMALE",
        "perempuan": "FEMALE",
        "wanita": "FEMALE",
    }

    return aliases.get(value)


def _normalize_lineage(value: Any) -> Optional[str]:
    value = _normalize_text(value)

    aliases = {
        "paternal": "PATERNAL",
        "ayah": "PATERNAL",
        "ayahanda": "PATERNAL",
        "garis ayah": "PATERNAL",
        "father": "PATERNAL",
        "father side": "PATERNAL",

        "maternal": "MATERNAL",
        "ibu": "MATERNAL",
        "garis ibu": "MATERNAL",
        "mother": "MATERNAL",
        "mother side": "MATERNAL",
    }

    return aliases.get(value)


def _normalize_age(value: Any) -> Optional[str]:
    value = _normalize_text(value)

    aliases = {
        "older": "OLDER",
        "lebih tua": "OLDER",
        "tua": "OLDER",
        "kakak": "OLDER",

        "younger": "YOUNGER",
        "lebih muda": "YOUNGER",
        "muda": "YOUNGER",
        "adik": "YOUNGER",

        "any": "ANY",
    }

    return aliases.get(value)


def _normalize_marital(value: Any) -> Optional[str]:
    value = _normalize_text(value)

    aliases = {
        "none": "NONE",
        "tidak": "NONE",
        "tidak ada": "NONE",
        "tidak ada perkawinan": "NONE",
        "tanpa perkawinan": "NONE",
        "blood": "NONE",
        "biological": "NONE",
        "by blood": "NONE",

        "by marriage": "BY_MARRIAGE",
        "perkawinan": "BY_MARRIAGE",
        "melalui perkawinan": "BY_MARRIAGE",
        "married": "BY_MARRIAGE",
        "marriage": "BY_MARRIAGE",
    }

    return aliases.get(value)


def _first_value(*values: Any) -> Any:
    for value in values:
        if value is not None and value != "":
            return value

    return None


def _nested_value(value: Any, *keys: str) -> Any:
    if not isinstance(value, dict):
        return None

    for key in keys:
        if value.get(key) is not None:
            return value[key]

    return None


def _valid_id(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _normalize_generation_distance(value: Any) -> Optional[int]:
    """
    Normalize generation distance without accepting booleans,
    fractional numbers, or arbitrary text.
    """

    if isinstance(value, bool):
        return None

    if isinstance(value, int):
        return value

    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        return None

    if isinstance(value, str):
        value = value.strip()

        if re.fullmatch(r"-?\d+", value):
            return int(value)

    return None


# ============================================================
# 4. RULE ENGINE REGISTRY
# ============================================================

def _load_master_codes() -> set[str]:
    """
    Load relationship_type directly from Rule Engine.

    No fallback registry is used.
    """

    try:
        from tuturin_rule_engine import RULES

    except ImportError as exc:
        raise RuntimeError(
            "Tidak dapat mengimpor RULES dari "
            "tuturin_rule_engine.py. "
            f"Project root: {PROJECT_ROOT}"
        ) from exc

    if not isinstance(RULES, (list, tuple)):
        raise RuntimeError(
            "Format RULES tidak valid. "
            "RULES harus berupa list atau tuple."
        )

    codes = set()

    for index, rule in enumerate(RULES):

        if not isinstance(rule, dict):
            raise RuntimeError(
                f"RULES[{index}] bukan dictionary."
            )

        relationship_type = rule.get("relationship_type")

        if relationship_type:
            normalized = _normalize_code(relationship_type)

            if normalized:
                codes.add(normalized)

    if not codes:
        raise RuntimeError(
            "Registry Rule Engine kosong. "
            "Tidak ditemukan relationship_type."
        )

    return codes


# ============================================================
# 5. EXCEPTION
# ============================================================

class RelationshipCodeMappingError(ValueError):
    """Kesalahan validasi atau pemetaan relationship."""


# ============================================================
# 6. RELATIONSHIP CODE MAPPER
# ============================================================

class RelationshipCodeMapper:

    VERSION = "3.4.0"

    def __init__(
        self,
        registered_codes: Optional[set] = None,
    ):

        source_codes = (
            MASTER_CODES
            if registered_codes is None
            else registered_codes
        )

        self.registered_codes = {
            _normalize_code(code)
            for code in source_codes
            if code
        }

        self.structural_codes = set(STRUCTURAL_CODES)

        if not self.registered_codes:
            raise RelationshipCodeMappingError(
                "Registered Rule Engine codes tidak boleh kosong."
            )

    # ========================================================
    # 6.1 FACT VALIDATION
    # ========================================================

    @staticmethod
    def _validate_fact(fact: dict) -> None:

        if not isinstance(fact, dict):
            raise RelationshipCodeMappingError(
                "Fact harus berupa dictionary."
            )

        ego_id = fact.get("ego_id")
        target_id = fact.get("target_id")

        if not _valid_id(ego_id):
            raise RelationshipCodeMappingError(
                "ego_id harus berupa string yang tidak kosong."
            )

        if not _valid_id(target_id):
            raise RelationshipCodeMappingError(
                "target_id harus berupa string yang tidak kosong."
            )

        if ego_id.strip() == target_id.strip():
            raise RelationshipCodeMappingError(
                "Ego dan target tidak boleh individu yang sama."
            )

    # ========================================================
    # 6.2 FACT EXTRACTION
    # ========================================================

    @staticmethod
    def _extract_gender(
        fact: dict,
        role: str,
    ) -> Optional[str]:

        if role == "target":

            nested = fact.get("relative")

            value = _first_value(
                fact.get("target_gender"),
                fact.get("relative_gender"),
                fact.get("gender"),
                _nested_value(
                    nested,
                    "gender",
                    "jenis_kelamin",
                ),
            )

            return _normalize_gender(value)

        if role == "parent_sibling":

            nested = fact.get("parent_sibling")

            value = _first_value(
                fact.get("parent_sibling_gender"),
                _nested_value(
                    nested,
                    "gender",
                    "jenis_kelamin",
                ),
            )

            return _normalize_gender(value)

        if role == "sibling":

            nested = fact.get("sibling")

            value = _first_value(
                fact.get("sibling_gender"),
                _nested_value(
                    nested,
                    "gender",
                    "jenis_kelamin",
                ),
            )

            return _normalize_gender(value)

        if role == "ego":

            value = _first_value(
                fact.get("ego_gender"),
                fact.get("source_gender"),
            )

            return _normalize_gender(value)

        if role == "parent":

            nested = fact.get("parent")

            value = _first_value(
                fact.get("parent_gender"),
                _nested_value(
                    nested,
                    "gender",
                    "jenis_kelamin",
                ),
            )

            return _normalize_gender(value)

        return None

    @staticmethod
    def _extract_lineage(fact: dict) -> Optional[str]:

        value = _first_value(
            fact.get("lineage"),
            fact.get("family_side"),
            fact.get("family_line"),
        )

        return _normalize_lineage(value)

    @staticmethod
    def _extract_age(fact: dict) -> Optional[str]:
        """
        Ego's age relative to target.
        """

        value = _first_value(
            fact.get("relative_age"),
            fact.get("age_relation"),
        )

        return _normalize_age(value)

    @staticmethod
    def _extract_age_to_parent(fact: dict) -> Optional[str]:
        """
        Target's age relative to ego's parent.

        Must not fall back to relative_age.
        """

        value = _first_value(
            fact.get("relative_age_to_parent"),
            fact.get("parent_relative_age"),
            fact.get("parent_sibling_age_relation"),
        )

        return _normalize_age(value)

    @staticmethod
    def _extract_marital(fact: dict) -> Optional[str]:

        value = _first_value(
            fact.get("marital_relation"),
            fact.get("marriage_relation"),
        )

        return _normalize_marital(value)

    @staticmethod
    def _extract_relationship_code(fact: dict) -> str:

        value = _first_value(
            fact.get("relationship_type_code"),
            fact.get("relationship_type"),
        )

        return _normalize_code(value)

    @staticmethod
    def _extract_generation_distance(
        fact: dict,
    ) -> Optional[int]:

        return _normalize_generation_distance(
            fact.get("generation_distance")
        )

    # ========================================================
    # 6.3 RESULT BUILDER
    # ========================================================

    @staticmethod
    def _build_result(
        fact: dict,
        mapped_code: Optional[str],
        status: str,
        basis: str,
        reason: Optional[str] = None,
        missing_fields: Optional[list] = None,
        candidate_codes: Optional[list] = None,
        unregistered_candidate_codes: Optional[list] = None,
    ) -> dict:

        if status not in MAPPING_STATUSES:
            raise RelationshipCodeMappingError(
                f"Invalid mapping status: {status}"
            )

        result = deepcopy(fact)

        original_mapping_basis = deepcopy(
            fact.get("mapping_basis")
        )

        candidates = list(candidate_codes or [])
        unregistered = list(
            unregistered_candidate_codes or []
        )

        result.update({
            "relationship_type_code":
                RelationshipCodeMapper._extract_relationship_code(
                    fact
                ),

            "mapped_relationship_code": mapped_code,
            "candidate_relationship_codes": candidates,
            "unregistered_candidate_codes": unregistered,

            "mapping_cardinality": (
                "MULTI"
                if len(candidates) > 1
                else "SINGLE"
                if len(candidates) == 1
                else "NONE"
            ),

            "mapping_status": status,
            "mapping_basis": basis,
            "source_mapping_basis": original_mapping_basis,
            "reason": reason,
            "missing_fields": list(missing_fields or []),
            "mapper_version": MAPPER_VERSION,
        })

        return result

    def _mapped(
        self,
        fact: dict,
        code: str,
        basis: str,
    ) -> dict:

        code = _normalize_code(code)

        if code not in self.registered_codes:

            return self._build_result(
                fact,
                None,
                "UNREGISTERED_CODE",
                basis,
                f"Kode {code} tidak terdaftar dalam Rule Engine.",
                unregistered_candidate_codes=[code],
            )

        return self._build_result(
            fact,
            code,
            "MAPPED",
            basis,
            "Relationship berhasil dipetakan.",
            candidate_codes=[code],
        )

    def _mapped_candidates(
        self,
        fact: dict,
        candidate_codes: list,
        basis: str,
    ) -> dict:
        """
        Build a multi-candidate result.

        No candidate is selected as the final relationship code.
        The Integration Inference Engine must expand each candidate
        into an independent Rule Engine evaluation fact.
        """

        normalized_candidates = []

        for code in candidate_codes:
            normalized = _normalize_code(code)

            if normalized and normalized not in normalized_candidates:
                normalized_candidates.append(normalized)

        registered = [
            code
            for code in normalized_candidates
            if code in self.registered_codes
        ]

        unregistered = [
            code
            for code in normalized_candidates
            if code not in self.registered_codes
        ]

        if not registered:

            return self._build_result(
                fact,
                None,
                "UNREGISTERED_CODE",
                basis,
                "Tidak ada kandidat relationship yang terdaftar "
                "dalam Rule Engine.",
                candidate_codes=[],
                unregistered_candidate_codes=unregistered,
            )

        return self._build_result(
            fact,
            None,
            "MAPPED",
            basis,
            (
                "Kandidat relationship berhasil dibentuk. "
                "Seluruh kandidat terdaftar harus dievaluasi "
                "secara independen oleh Integration Inference Engine."
            ),
            candidate_codes=registered,
            unregistered_candidate_codes=unregistered,
        )

    def _incomplete(
        self,
        fact: dict,
        basis: str,
        missing_fields: list,
        reason: str,
    ) -> dict:

        return self._build_result(
            fact,
            None,
            "INCOMPLETE",
            basis,
            reason,
            missing_fields,
        )

    def _unsupported(
        self,
        fact: dict,
        reason: str,
        basis: str = "NO_VALID_MAPPING",
    ) -> dict:

        return self._build_result(
            fact,
            None,
            "UNSUPPORTED_RELATIONSHIP",
            basis,
            reason,
        )

    def _unresolved(
        self,
        fact: dict,
        reason: str,
        basis: str = "UNRESOLVED_STRUCTURE",
    ) -> dict:

        return self._build_result(
            fact,
            None,
            "UNRESOLVED",
            basis,
            reason,
        )

    # ========================================================
    # 6.4 ANCESTOR AND DESCENDANT MAPPING
    # ========================================================

    def _map_ancestor_descendant(self, fact: dict) -> dict:
        """
        One-to-many mapping for grandparent and grandchild relations.

        ANCESTOR:
            MALE + PATERNAL -> GRANDFATHER
                                  PATERNAL_GRANDPARENT

            MALE + MATERNAL -> GRANDFATHER
                                  MATERNAL_GRANDPARENT

            FEMALE + PATERNAL -> GRANDMOTHER
                                    PATERNAL_GRANDPARENT

            FEMALE + MATERNAL -> GRANDMOTHER
                                    MATERNAL_GRANDPARENT

        DESCENDANT:
            MALE -> GRANDSON; FEMALE -> GRANDDAUGHTER; unknown -> GRANDCHILD

        Generation distance must be exactly 2.
        No cultural term is assigned here.
        """

        structural_code = self._extract_relationship_code(fact)

        target_gender = self._extract_gender(
            fact,
            "target",
        )

        generation_distance = self._extract_generation_distance(
            fact
        )

        if structural_code == "DESCENDANT" and generation_distance == 2:
            return self._mapped(fact, grandchild_code(target_gender), "DESCENDANT_GENDER")

        missing = []

        if target_gender is None:
            missing.append("target_gender")


        if generation_distance is None:
            missing.append("generation_distance")

        if missing:
            return self._incomplete(
                fact,
                f"{structural_code}_MULTI_CANDIDATE_REQUIREMENTS",
                missing,
                "Informasi gender target, garis keluarga, atau "
                "jarak generasi belum lengkap atau tidak valid.",
            )

        if target_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender target tidak dikenali.",
                f"{structural_code}_TARGET_GENDER",
            )

        # Anak kandung adalah keturunan satu generasi. Tidak wajib
        # memiliki lineage PATERNAL/MATERNAL dari perspektif ego.
        if structural_code == "DESCENDANT" and generation_distance == 1:
            code = "SON" if target_gender == "MALE" else "DAUGHTER"
            return self._mapped(fact, code, "DIRECT_CHILD_GENDER")

        if generation_distance != 2:
            return self._unsupported(
                fact,
                (
                    f"{structural_code} hanya didukung untuk "
                    "generation_distance = 2 berdasarkan "
                    "Master Data Rule Engine yang tersedia."
                ),
                f"{structural_code}_GENERATION_DISTANCE",
            )

        if structural_code == "ANCESTOR":

            proof = grandparent_evidence(fact)
            if not proof:
                return self._incomplete(fact, "GRANDPARENT_PATH", ["grandparent_path"],
                                        "Jalur dua relasi orang tua belum terverifikasi.")
            return self._mapped_candidates(
                dict(fact, lineage=proof["lineage"], family_side=proof["lineage"]),
                grandparent_codes(proof), "ANCESTOR_GENDER_AND_LINEAGE",
            )

        return self._unsupported(
            fact,
            "Structural relationship bukan ANCESTOR atau DESCENDANT.",
            "INVALID_MULTI_CANDIDATE_STRUCTURE",
        )

    # ========================================================
    # 7. PARENT MAPPING
    # ========================================================

    def _map_parent(self, fact: dict) -> dict:
        """
        Memetakan hubungan struktural PARENT menjadi FATHER/MOTHER.
        """

        target_gender = self._extract_gender(
            fact,
            "target",
        )

        lineage = self._extract_lineage(fact)

        marital = self._extract_marital(fact)

        missing = []

        if target_gender is None:
            missing.append("target_gender")

        if lineage is None:
            missing.append("lineage/family_side")

        if marital is None:
            missing.append("marital_relation")

        if missing:
            return self._incomplete(
                fact,
                "DIRECT_PARENT_GENDER_LINEAGE_AND_MARITAL",
                missing,
                "Informasi gender, garis keluarga, atau status "
                "hubungan orang tua belum lengkap.",
            )

        if target_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender orang tua tidak dikenali.",
                "DIRECT_PARENT_GENDER",
            )

        if lineage not in {"PATERNAL", "MATERNAL"}:
            return self._unsupported(
                fact,
                "Garis keluarga orang tua tidak dikenali.",
                "DIRECT_PARENT_LINEAGE",
            )

        if marital != "NONE":
            return self._unsupported(
                fact,
                "Hubungan PARENT langsung harus memiliki "
                "marital_relation NONE.",
                "DIRECT_PARENT_MARITAL_RELATION",
            )

        if (
            target_gender == "MALE"
            and lineage == "PATERNAL"
        ):
            return self._mapped(
                fact,
                "FATHER",
                "DIRECT_PARENT_MALE_PATERNAL",
            )

        if (
            target_gender == "FEMALE"
            and lineage == "MATERNAL"
        ):
            return self._mapped(
                fact,
                "MOTHER",
                "DIRECT_PARENT_FEMALE_MATERNAL",
            )

        return self._unsupported(
            fact,
            "Kombinasi gender dan garis keluarga tidak sesuai "
            "dengan aturan hubungan orang tua.",
            "DIRECT_PARENT_GENDER_LINEAGE_MISMATCH",
        )

    # ========================================================
    # 8. SIBLING MAPPING
    # ========================================================

    def _map_ito(self, fact: dict) -> dict:
        if not ito_path_evidence(fact):
            return self._incomplete(fact, "ITO_KINSHIP", ["ito_path"],
                                    "Belum ada jalur biologis pendukung PT013.")
        return self._mapped(fact, "ITO_KINSHIP", "VERIFIED_ITO_PATH")

    def _map_sibling(self, fact: dict) -> dict:

        ego_gender = self._extract_gender(fact, "ego")
        target_gender = self._extract_gender(fact, "target")
        relative_age = self._extract_age(fact)

        missing = []

        if ego_gender is None:
            missing.append("ego_gender")

        if target_gender is None:
            missing.append("target_gender")

        if ego_gender == target_gender and relative_age is None:
            missing.append("relative_age")

        if missing:
            return self._incomplete(
                fact,
                "SIBLING_GENDER_AND_BIRTH_ORDER",
                missing,
                "Informasi gender atau urutan usia sibling "
                "belum lengkap.",
            )

        if ego_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender ego tidak dikenali.",
                "SIBLING_GENDER",
            )

        if target_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender target tidak dikenali.",
                "SIBLING_GENDER",
            )

        if ego_gender != target_gender:
            return self._map_ito(fact)

        if relative_age == "OLDER":
            target_age = "YOUNGER"

        elif relative_age == "YOUNGER":
            target_age = "OLDER"

        else:
            return self._incomplete(
                fact,
                "SIBLING_BIRTH_ORDER",
                ["relative_age"],
                "Urutan usia sibling tidak dapat ditentukan.",
            )

        if target_gender == "MALE":

            code = (
                "OLDER_BROTHER"
                if target_age == "OLDER"
                else "YOUNGER_BROTHER"
            )

        else:

            code = (
                "OLDER_SISTER"
                if target_age == "OLDER"
                else "YOUNGER_SISTER"
            )

        return self._mapped(
            fact,
            code,
            "SIBLING_GENDER_AND_BIRTH_ORDER",
        )

    # ========================================================
    # 9. SIBLING CHILD MAPPING
    # ========================================================

    def _map_sibling_child(self, fact: dict) -> dict:

        sibling_gender = self._extract_gender(
            fact,
            "sibling",
        )

        target_gender = self._extract_gender(
            fact,
            "target",
        )

        sibling_id = fact.get("sibling_id")

        sibling = fact.get("sibling")

        if not _valid_id(sibling_id) and isinstance(sibling, dict):
            sibling_id = sibling.get("id")

        missing = []

        if not _valid_id(sibling_id):
            missing.append("sibling_id")

        if sibling_gender is None:
            missing.append("sibling_gender")

        if target_gender is None:
            missing.append("target_gender")

        if missing:
            return self._incomplete(
                fact,
                "SIBLING_CHILD_GENDER_AND_ID",
                missing,
                "Identitas atau gender saudara dan anaknya "
                "belum lengkap.",
            )

        sibling_id = sibling_id.strip()

        if sibling_id in {
            fact["ego_id"].strip(),
            fact["target_id"].strip(),
        }:
            return self._unresolved(
                fact,
                "Identitas sibling tidak boleh sama dengan ego "
                "atau target.",
                "SIBLING_CHILD_ID_VALIDATION",
            )

        if sibling_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender sibling tidak dikenali.",
                "SIBLING_CHILD_SIBLING_GENDER",
            )

        if target_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender target tidak dikenali.",
                "SIBLING_CHILD_TARGET_GENDER",
            )

        mapping = {
            ("MALE", "MALE"): "BROTHER_SON",
            ("MALE", "FEMALE"): "BROTHER_DAUGHTER",
            ("FEMALE", "MALE"): "SISTER_SON",
            ("FEMALE", "FEMALE"): "SISTER_DAUGHTER",
        }

        code = mapping.get(
            (sibling_gender, target_gender)
        )

        if code is None:
            return self._unsupported(
                fact,
                "Kombinasi gender sibling dan target "
                "tidak didukung.",
                "SIBLING_CHILD_GENDER_MAPPING",
            )

        return self._mapped(
            fact,
            code,
            "SIBLING_GENDER_AND_TARGET_GENDER",
        )

    # ========================================================
    # 10. PARENT SIBLING MAPPING
    # ========================================================

    def _map_parent_sibling(self, fact: dict) -> dict:

        lineage = self._extract_lineage(fact)

        gender = self._extract_gender(
            fact,
            "parent_sibling",
        )

        age_to_parent = self._extract_age_to_parent(fact)
        marital = self._extract_marital(fact)

        missing = []

        if lineage is None:
            missing.append("lineage/family_side")

        if gender is None:
            missing.append("parent_sibling_gender")

        if missing:
            return self._incomplete(
                fact,
                "PARENT_SIBLING_LINEAGE_AND_GENDER",
                missing,
                "Garis keluarga atau gender saudara orang tua "
                "belum tersedia.",
            )

        if lineage not in {"PATERNAL", "MATERNAL"}:
            return self._unsupported(
                fact,
                "Garis keluarga tidak dikenali.",
                "PARENT_SIBLING_LINEAGE",
            )

        if gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender saudara orang tua tidak dikenali.",
                "PARENT_SIBLING_GENDER",
            )

        if marital is None:
            marital = "NONE"

        if lineage == "PATERNAL":

            if gender == "FEMALE":

                if marital == "BY_MARRIAGE":
                    return self._mapped(
                        fact,
                        "PATERNAL_AUNT_SPOUSE",
                        "PATERNAL_AUNT_SPOUSE_EXPLICIT",
                    )

                return self._mapped(
                    fact,
                    "PATERNAL_AUNT",
                    "PATERNAL_LINE_FEMALE_SIBLING",
                )

            if gender == "MALE":

                if marital == "BY_MARRIAGE":

                    if age_to_parent == "OLDER":
                        code = "OLDER_PATERNAL_UNCLE_SPOUSE"

                    elif age_to_parent == "YOUNGER":
                        code = "YOUNGER_PATERNAL_UNCLE_SPOUSE"

                    else:
                        return self._incomplete(
                            fact,
                            "PATERNAL_UNCLE_SPOUSE",
                            ["relative_age_to_parent"],
                            "Usia saudara laki-laki ayah relatif "
                            "terhadap ayah belum tersedia.",
                        )

                    return self._mapped(
                        fact,
                        code,
                        "PATERNAL_UNCLE_SPOUSE_AGE",
                    )

                if age_to_parent == "OLDER":
                    return self._mapped(
                        fact,
                        "OLDER_PATERNAL_UNCLE",
                        "PATERNAL_LINE_OLDER_MALE_SIBLING",
                    )

                if age_to_parent == "YOUNGER":
                    return self._mapped(
                        fact,
                        "YOUNGER_PATERNAL_UNCLE",
                        "PATERNAL_LINE_YOUNGER_MALE_SIBLING",
                    )

                return self._incomplete(
                    fact,
                    "PATERNAL_UNCLE",
                    ["relative_age_to_parent"],
                    "Usia saudara laki-laki ayah relatif terhadap "
                    "ayah belum tersedia.",
                )

        if lineage == "MATERNAL":

            if gender == "MALE":

                if marital == "BY_MARRIAGE":
                    return self._mapped(
                        fact,
                        "MATERNAL_UNCLE_SPOUSE",
                        "MATERNAL_UNCLE_SPOUSE_EXPLICIT",
                    )

                return self._mapped(
                    fact,
                    "MATERNAL_UNCLE",
                    "MATERNAL_LINE_MALE_SIBLING",
                )

            if gender == "FEMALE":

                if marital == "BY_MARRIAGE":

                    if age_to_parent == "OLDER":
                        code = "OLDER_MATERNAL_AUNT_SPOUSE"

                    elif age_to_parent == "YOUNGER":
                        code = "YOUNGER_MATERNAL_AUNT_SPOUSE"

                    else:
                        return self._incomplete(
                            fact,
                            "MATERNAL_AUNT_SPOUSE",
                            ["relative_age_to_parent"],
                            "Usia saudara perempuan ibu relatif "
                            "terhadap ibu belum tersedia.",
                        )

                    return self._mapped(
                        fact,
                        code,
                        "MATERNAL_AUNT_SPOUSE_AGE",
                    )

                if age_to_parent == "OLDER":
                    return self._mapped(
                        fact,
                        "OLDER_MATERNAL_AUNT",
                        "MATERNAL_LINE_OLDER_FEMALE_SIBLING",
                    )

                if age_to_parent == "YOUNGER":
                    return self._mapped(
                        fact,
                        "YOUNGER_MATERNAL_AUNT",
                        "MATERNAL_LINE_YOUNGER_FEMALE_SIBLING",
                    )

                return self._incomplete(
                    fact,
                    "MATERNAL_AUNT",
                    ["relative_age_to_parent"],
                    "Usia saudara perempuan ibu relatif terhadap "
                    "ibu belum tersedia.",
                )

        return self._unsupported(
            fact,
            "Kombinasi lineage dan gender tidak didukung.",
            "PARENT_SIBLING_MAPPING",
        )

    # ========================================================
    # 11. PATERNAL AUNT SPOUSE CHILD EVIDENCE VALIDATION
    # ========================================================

    @staticmethod
    def _validate_paternal_aunt_spouse_child_evidence(
        fact: dict,
    ) -> tuple[bool, list[str], Optional[str]]:

        parent_sibling_id = fact.get("parent_sibling_id")
        spouse_id = fact.get("parent_sibling_spouse_id")
        target_id = fact.get("target_id")

        spouse_evidence = fact.get(
            "parent_sibling_spouse_evidence"
        )

        parent_evidence = fact.get(
            "target_parent_evidence"
        )

        missing = []

        if not _valid_id(parent_sibling_id):
            missing.append("parent_sibling_id")

        if not _valid_id(spouse_id):
            missing.append("parent_sibling_spouse_id")

        if not _valid_id(target_id):
            missing.append("target_id")

        if not isinstance(spouse_evidence, dict):
            missing.append("parent_sibling_spouse_evidence")

        if not isinstance(parent_evidence, (list, tuple)):
            missing.append("target_parent_evidence")

        if missing:
            return (
                False,
                sorted(set(missing)),
                "Bukti hubungan pernikahan atau hubungan orang "
                "tua-anak belum lengkap.",
            )

        parent_sibling_id = parent_sibling_id.strip()
        spouse_id = spouse_id.strip()
        target_id = target_id.strip()

        if parent_sibling_id == spouse_id:
            return (
                False,
                [],
                "Identitas saudara perempuan ayah tidak boleh "
                "sama dengan identitas pasangannya.",
            )

        spouse_fact_id = spouse_evidence.get("fact_id")

        spouse_relation = _normalize_code(
            spouse_evidence.get("relationship_type")
        )

        spouse_subject_id = spouse_evidence.get("subject_id")
        spouse_object_id = spouse_evidence.get("object_id")

        if not _valid_id(spouse_fact_id):
            return (
                False,
                [],
                "Bukti pernikahan tidak memiliki fact_id yang valid.",
            )

        if spouse_relation not in SPOUSE_RELATION_CODES:
            return (
                False,
                [],
                "Jenis hubungan pasangan tidak valid. "
                "Diperlukan SPOUSE_OF atau MARRIED_TO.",
            )

        if not _valid_id(spouse_subject_id) or not _valid_id(
            spouse_object_id
        ):
            return (
                False,
                [],
                "Bukti pernikahan tidak memiliki identitas "
                "subject_id dan object_id yang valid.",
            )

        spouse_endpoints = {
            spouse_subject_id.strip(),
            spouse_object_id.strip(),
        }

        expected_spouse_endpoints = {
            parent_sibling_id,
            spouse_id,
        }

        if spouse_endpoints != expected_spouse_endpoints:
            return (
                False,
                [],
                "Bukti pernikahan tidak menghubungkan "
                "parent_sibling dengan pasangan yang dinyatakan.",
            )

        valid_parent_fact_ids = set()
        verified_parent_ids = set()

        for parent_fact in parent_evidence:

            if not isinstance(parent_fact, dict):
                continue

            fact_id = parent_fact.get("fact_id")

            relationship_type = _normalize_code(
                parent_fact.get("relationship_type")
            )

            subject_id = parent_fact.get("subject_id")
            object_id = parent_fact.get("object_id")

            if not _valid_id(fact_id):
                continue

            if relationship_type not in PARENT_RELATION_CODES:
                continue

            if not _valid_id(subject_id) or not _valid_id(object_id):
                continue

            subject_id = subject_id.strip()
            object_id = object_id.strip()

            if object_id != target_id:
                continue

            if subject_id not in {
                parent_sibling_id,
                spouse_id,
            }:
                continue

            verified_parent_ids.add(subject_id)
            valid_parent_fact_ids.add(fact_id.strip())

        required_parent_ids = {
            parent_sibling_id,
            spouse_id,
        }

        if not required_parent_ids.issubset(verified_parent_ids):

            missing_parent_ids = (
                required_parent_ids - verified_parent_ids
            )

            return (
                False,
                [],
                "Knowledge Graph belum membuktikan bahwa kedua "
                "individu merupakan orang tua target. "
                f"Relasi yang belum terbukti: "
                f"{sorted(missing_parent_ids)}",
            )

        if spouse_fact_id.strip() in valid_parent_fact_ids:
            return (
                False,
                [],
                "Fact ID hubungan pernikahan tidak boleh digunakan "
                "kembali sebagai bukti hubungan orang tua-anak.",
            )

        return True, [], None

    @staticmethod
    def _validate_blood_parent_sibling_child_evidence(
        fact: dict,
    ) -> tuple[bool, list[str], Optional[str]]:

        parent_sibling_id = fact.get("parent_sibling_id")
        target_id = fact.get("target_id")

        marital = RelationshipCodeMapper._extract_marital(fact)

        parent_evidence = fact.get("target_parent_evidence")

        missing = []

        if not _valid_id(parent_sibling_id):
            missing.append("parent_sibling_id")

        if not _valid_id(target_id):
            missing.append("target_id")

        if not isinstance(parent_evidence, (list, tuple)):
            missing.append("target_parent_evidence")

        if missing:
            return (
                False,
                sorted(set(missing)),
                "Identitas parent_sibling, target, atau bukti "
                "hubungan orang tua-anak belum lengkap.",
            )

        parent_sibling_id = parent_sibling_id.strip()
        target_id = target_id.strip()

        if parent_sibling_id == target_id:
            return (
                False,
                [],
                "Parent_sibling tidak boleh sama dengan target.",
            )

        if marital == "BY_MARRIAGE":
            return (
                False,
                [],
                "Hubungan parent_sibling melalui perkawinan "
                "tidak dapat dianggap sebagai hubungan biologis.",
            )

        if marital not in {None, "NONE"}:
            return (
                False,
                [],
                "Status hubungan parent_sibling tidak dikenali.",
            )

        verified = False

        for evidence in parent_evidence:

            if not isinstance(evidence, dict):
                continue

            fact_id = evidence.get("fact_id")

            relationship_type = _normalize_code(
                evidence.get("relationship_type")
            )

            subject_id = evidence.get("subject_id")
            object_id = evidence.get("object_id")

            if not _valid_id(fact_id):
                continue

            if relationship_type != "PARENT_OF":
                continue

            if not _valid_id(subject_id):
                continue

            if not _valid_id(object_id):
                continue

            subject_id = subject_id.strip()
            object_id = object_id.strip()

            if (
                subject_id == parent_sibling_id
                and object_id == target_id
            ):
                verified = True

        if not verified:
            return (
                False,
                [],
                "Knowledge Graph belum membuktikan hubungan "
                "biologis PARENT_OF antara parent_sibling "
                "dan target.",
            )

        return True, [], None

    # ========================================================
    # 12. PARENT SIBLING CHILD MAPPING
    # ========================================================

    def _map_parent_sibling_child(self, fact: dict) -> dict:

        lineage = self._extract_lineage(fact)

        ego_gender = self._extract_gender(
            fact,
            "ego",
        )

        parent_sibling_gender = self._extract_gender(
            fact,
            "parent_sibling",
        )

        target_gender = self._extract_gender(
            fact,
            "target",
        )

        age_to_parent = self._extract_age_to_parent(fact)

        missing = []

        if lineage is None:
            missing.append("lineage/family_side")

        if ego_gender is None:
            missing.append("ego_gender")

        if parent_sibling_gender is None:
            missing.append("parent_sibling_gender")

        if target_gender is None:
            missing.append("target_gender")

        if missing:
            return self._incomplete(
                fact,
                "PARENT_SIBLING_CHILD_FACT",
                missing,
                "Informasi garis keluarga atau gender belum lengkap.",
            )

        if lineage not in {"PATERNAL", "MATERNAL"}:
            return self._unsupported(
                fact,
                "Garis keluarga tidak dikenali.",
                "PARENT_SIBLING_CHILD_LINEAGE",
            )

        if ego_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender ego tidak dikenali.",
                "PARENT_SIBLING_CHILD_EGO_GENDER",
            )

        if parent_sibling_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender parent_sibling tidak dikenali.",
                "PARENT_SIBLING_CHILD_GENDER",
            )

        if target_gender not in {"MALE", "FEMALE"}:
            return self._unsupported(
                fact,
                "Gender target tidak dikenali.",
                "PARENT_SIBLING_CHILD_TARGET_GENDER",
            )

        is_paternal_aunt_son = (
            lineage == "PATERNAL"
            and parent_sibling_gender == "FEMALE"
            and target_gender == "MALE"
        )

        if is_paternal_aunt_son:

            evidence_valid, missing, reason = (
                self._validate_paternal_aunt_spouse_child_evidence(
                    fact
                )
            )

            if missing:
                return self._incomplete(
                    fact,
                    "PATERNAL_AUNT_SPOUSE_SON_EVIDENCE",
                    missing,
                    reason or "Bukti hubungan pasangan belum lengkap.",
                )

            if not evidence_valid:
                return self._unresolved(
                    fact,
                    reason or "Bukti hubungan pasangan tidak valid.",
                    "PATERNAL_AUNT_SPOUSE_SON_EVIDENCE",
                )

        else:

            evidence_valid, missing, reason = (
                self._validate_blood_parent_sibling_child_evidence(
                    fact
                )
            )

            if missing:
                return self._incomplete(
                    fact,
                    "PARENT_SIBLING_CHILD_BLOOD_EVIDENCE",
                    missing,
                    reason or "Bukti hubungan biologis belum lengkap.",
                )

            if not evidence_valid:
                return self._unresolved(
                    fact,
                    reason or "Bukti hubungan biologis tidak valid.",
                    "PARENT_SIBLING_CHILD_BLOOD_EVIDENCE",
                )

        if is_paternal_aunt_son:
            return self._mapped(fact, "PATERNAL_AUNT_SPOUSE_SON",
                                "PATERNAL_AUNT_SPOUSE_SON_EVIDENCE")

        parallel_branch = (lineage, parent_sibling_gender) in {
            ("PATERNAL", "MALE"), ("MATERNAL", "FEMALE"),
        }
        tulang_son_ito = (lineage == "MATERNAL" and parent_sibling_gender == "MALE"
                          and ego_gender == "FEMALE" and target_gender == "MALE")
        if tulang_son_ito or (parallel_branch and ego_gender != target_gender):
            return self._map_ito(fact)

        if (
            lineage == "MATERNAL"
            and parent_sibling_gender == "MALE"
        ):

            code = (
                "MATERNAL_CLAN_MALE_SON"
                if target_gender == "MALE"
                else "MATERNAL_CLAN_MALE_DAUGHTER"
            )

            return self._mapped(
                fact,
                code,
                "MATERNAL_UNCLE_CHILD",
            )

        if (
            lineage == "PATERNAL"
            and parent_sibling_gender == "FEMALE"
        ):
            return self._mapped(
                fact,
                "PATERNAL_AUNT_DAUGHTER",
                "PATERNAL_AUNT_DAUGHTER",
            )

        if (
            lineage == "PATERNAL"
            and parent_sibling_gender == "MALE"
        ):

            if age_to_parent not in {"OLDER", "YOUNGER"}:
                return self._incomplete(
                    fact,
                    "PATERNAL_UNCLE_CHILD_AGE",
                    ["relative_age_to_parent"],
                    "Usia paman pihak ayah relatif terhadap "
                    "orang tua ego belum tersedia.",
                )

            if target_gender == "MALE":

                code = (
                    "OLDER_PATERNAL_UNCLE_SON"
                    if age_to_parent == "OLDER"
                    else "YOUNGER_PATERNAL_UNCLE_SON"
                )

            else:

                code = (
                    "OLDER_PATERNAL_UNCLE_DAUGHTER"
                    if age_to_parent == "OLDER"
                    else "YOUNGER_PATERNAL_UNCLE_DAUGHTER"
                )

            return self._mapped(
                fact,
                code,
                "PATERNAL_UNCLE_CHILD_AGE_AND_GENDER",
            )

        if (
            lineage == "MATERNAL"
            and parent_sibling_gender == "FEMALE"
        ):

            if age_to_parent not in {"OLDER", "YOUNGER"}:
                return self._incomplete(
                    fact,
                    "MATERNAL_AUNT_CHILD_AGE",
                    ["relative_age_to_parent"],
                    "Usia bibi pihak ibu relatif terhadap "
                    "orang tua ego belum tersedia.",
                )

            if target_gender == "MALE":

                code = (
                    "OLDER_MATERNAL_AUNT_SON"
                    if age_to_parent == "OLDER"
                    else "YOUNGER_MATERNAL_AUNT_SON"
                )

            else:

                code = (
                    "OLDER_MATERNAL_AUNT_DAUGHTER"
                    if age_to_parent == "OLDER"
                    else "YOUNGER_MATERNAL_AUNT_DAUGHTER"
                )

            return self._mapped(
                fact,
                code,
                "MATERNAL_AUNT_CHILD_AGE_AND_GENDER",
            )

        return self._unsupported(
            fact,
            "Kombinasi lineage dan gender parent_sibling "
            "tidak didukung.",
            "PARENT_SIBLING_CHILD",
        )

    # ========================================================
    # 13. DIRECT RULE ENGINE CODE
    # ========================================================

    def _map_direct_rule_code(self, fact: dict) -> dict:

        code = self._extract_relationship_code(fact)

        if not code:
            return self._unsupported(
                fact,
                "relationship_type_code tidak tersedia.",
                "DIRECT_RULE_ENGINE_CODE",
            )

        if code == "UNKNOWN":
            return self._unresolved(
                fact,
                "RelationshipAnalyzer belum dapat menentukan "
                "pola hubungan.",
                "UNKNOWN_STRUCTURAL_RELATIONSHIP",
            )

        if code == "NOT_APPLICABLE":
            return self._unsupported(
                fact,
                "Pola hubungan tidak berlaku untuk pemetaan partuturan.",
                "NOT_APPLICABLE_RELATIONSHIP",
            )

        if code == "SELF":
            return self._unsupported(
                fact,
                "SELF bukan hubungan kekerabatan antarindividu.",
                "SELF_RELATIONSHIP",
            )

        if code in self.structural_codes:
            return self._unsupported(
                fact,
                f"{code} merupakan pola struktural yang "
                "memerlukan pemetaan khusus.",
                "STRUCTURAL_CODE_REQUIRES_MAPPING",
            )

        if code not in self.registered_codes:
            return self._build_result(
                fact,
                None,
                "UNREGISTERED_CODE",
                "DIRECT_RULE_ENGINE_CODE",
                f"Kode {code} tidak terdaftar dalam Rule Engine.",
                unregistered_candidate_codes=[code],
            )

        return self._mapped(
            fact,
            code,
            "EXPLICIT_RULE_RELATIONSHIP_CODE",
        )

    # ========================================================
    # 14. PUBLIC API: MAP FACT
    # ========================================================

    def map_fact(self, fact: dict) -> dict:

        self._validate_fact(fact)

        source_fact = deepcopy(fact)

        structural_code = self._extract_relationship_code(
            source_fact
        )

        if structural_code == "SELF":
            return self._unsupported(
                source_fact,
                "SELF bukan hubungan kekerabatan antarindividu.",
                "SELF_RELATIONSHIP",
            )

        if structural_code == "UNKNOWN":
            return self._unresolved(
                source_fact,
                "Pola hubungan belum dapat ditentukan.",
                "UNKNOWN_STRUCTURAL_RELATIONSHIP",
            )

        if structural_code == "NOT_APPLICABLE":
            return self._unsupported(
                source_fact,
                "Pola hubungan tidak berlaku untuk pemetaan.",
                "NOT_APPLICABLE_RELATIONSHIP",
            )

        if structural_code == "PARENT":
            return self._map_parent(source_fact)

        if structural_code == "SIBLING":
            return self._map_sibling(source_fact)

        if structural_code == "SIBLING_CHILD":
            return self._map_sibling_child(source_fact)

        if structural_code == "PARENT_SIBLING":
            return self._map_parent_sibling(source_fact)

        if structural_code == "ITO_HUSBAND" and not ito_husband_witness(source_fact):
            return self._incomplete(source_fact, structural_code, ["ito_marriage_path"],
                                    "Jalur Ito dan perkawinan harus menunjuk perempuan yang sama.")

        if structural_code == "PARENT_SIBLING_CHILD_SPOUSE":
            proof = seniority_evidence(source_fact)
            if proof and proof["relative_age"] == self._extract_age_to_parent(source_fact):
                return self._mapped(source_fact, proof["relationship_codes"][0], "PARALLEL_COUSIN_SPOUSE")
            return self._incomplete(source_fact, "PARALLEL_COUSIN_SPOUSE", ["seniority_path"],
                                    "Jalur pasangan sepupu dan urutan lahir harus terverifikasi.")

        if structural_code == "PARENT_SIBLING_CHILD":
            return self._map_parent_sibling_child(source_fact)

        if structural_code in MULTI_CANDIDATE_STRUCTURAL_CODES:
            return self._map_ancestor_descendant(source_fact)

        return self._map_direct_rule_code(source_fact)

    # ========================================================
    # 15. PUBLIC API: MAP ANALYSIS
    # ========================================================

    def map_analysis(self, analysis_result: dict) -> dict:

        if not isinstance(analysis_result, dict):
            raise RelationshipCodeMappingError(
                "analysis_result harus berupa dictionary."
            )

        result = deepcopy(analysis_result)

        facts = result.get("facts", [])

        if not isinstance(facts, list):
            raise RelationshipCodeMappingError(
                "analysis_result['facts'] harus berupa list."
            )

        mapped_facts = []

        counts = {
            status: 0
            for status in MAPPING_STATUSES
        }

        multi_candidate_count = 0
        candidate_count = 0
        unregistered_candidate_count = 0

        for fact in facts:

            mapping = self.map_fact(fact)

            enriched_fact = deepcopy(fact)

            enriched_fact.update({
                "mapped_relationship_code":
                    mapping["mapped_relationship_code"],

                "candidate_relationship_codes":
                    deepcopy(
                        mapping["candidate_relationship_codes"]
                    ),

                "unregistered_candidate_codes":
                    deepcopy(
                        mapping["unregistered_candidate_codes"]
                    ),

                "mapping_cardinality":
                    mapping["mapping_cardinality"],

                "mapping_status":
                    mapping["mapping_status"],

                "mapping_basis":
                    mapping["mapping_basis"],

                "source_mapping_basis":
                    deepcopy(mapping["source_mapping_basis"]),

                "mapping_reason":
                    mapping["reason"],

                "mapping_missing_fields":
                    deepcopy(mapping["missing_fields"]),

                "mapping":
                    mapping,
            })

            mapped_facts.append(enriched_fact)

            status = mapping["mapping_status"]
            counts[status] += 1

            if mapping["mapping_cardinality"] == "MULTI":
                multi_candidate_count += 1

            candidate_count += len(
                mapping["candidate_relationship_codes"]
            )

            unregistered_candidate_count += len(
                mapping["unregistered_candidate_codes"]
            )

        result["facts"] = mapped_facts

        mapped_count = counts["MAPPED"]
        total_count = len(facts)

        result["mapping_summary"] = {
            "mapper": MAPPER_NAME,
            "mapper_version": MAPPER_VERSION,

            "input_fact_count": total_count,
            "mapped_fact_count": mapped_count,

            "incomplete_fact_count":
                counts["INCOMPLETE"],

            "unresolved_fact_count":
                counts["UNRESOLVED"],

            "unsupported_fact_count":
                counts["UNSUPPORTED_RELATIONSHIP"],

            "unregistered_code_count":
                counts["UNREGISTERED_CODE"],

            "multi_candidate_fact_count":
                multi_candidate_count,

            "candidate_relationship_count":
                candidate_count,

            "unregistered_candidate_count":
                unregistered_candidate_count,

            "rejected_fact_count":
                total_count - mapped_count,

            "status_counts": counts,

            "mapping_success": (
                total_count > 0
                and mapped_count == total_count
            ),
        }

        if total_count == 0:
            result["mapping_status"] = "NO_FACTS"

        elif mapped_count == total_count:
            result["mapping_status"] = "MAPPED"

        elif mapped_count > 0:
            result["mapping_status"] = "PARTIALLY_MAPPED"

        else:
            result["mapping_status"] = "NO_FACT_MAPPED"

        return result

    # ========================================================
    # 16. REGISTRY ACCESS
    # ========================================================

    def get_registered_codes(self) -> list:
        return sorted(self.registered_codes)

    def is_registered(self, relationship_type: str) -> bool:
        return (
            _normalize_code(relationship_type)
            in self.registered_codes
        )

    def get_structural_codes(self) -> list:
        return sorted(self.structural_codes)


# ============================================================
# 17. MASTER REGISTRY INITIALIZATION
# ============================================================

MASTER_CODES = _load_master_codes()


# ============================================================
# 18. DEFAULT INSTANCE
# ============================================================

relationship_code_mapper = RelationshipCodeMapper()


# ============================================================
# 19. EXECUTION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    mapper = RelationshipCodeMapper()

    print("=" * 65)
    print(MAPPER_NAME)
    print(f"VERSION: {MAPPER_VERSION}")
    print("=" * 65)

    print("Project root:", PROJECT_ROOT)

    print(
        "Registered Rule Engine codes:",
        len(mapper.get_registered_codes()),
    )

    print(
        "Structural codes:",
        len(mapper.get_structural_codes()),
    )

    print("\nRegistered codes:")

    for code in mapper.get_registered_codes():
        print("-", code)

    print("\nMulti-candidate structural codes:")

    for code in sorted(MULTI_CANDIDATE_STRUCTURAL_CODES):
        print("-", code)
