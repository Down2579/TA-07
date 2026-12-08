"""
TUTURIN RULE ENGINE
Version : 4.0.0

Architecture:
Knowledge Graph -> Facts -> Rule Engine -> Inference Result

Documentation sources:
- Punguan Manurung
- Punguan Sihombing

Principles:
- Knowledge Graph stores factual relationships.
- Rule Engine stores cultural terminology and deterministic rules.
- Rule Engine never invents missing family relationships.
- Ambiguous candidates are preserved, not arbitrarily selected.
- Multiple facts are aggregated without losing provenance.
- V2 public output compatibility is preserved.
"""

from __future__ import annotations

from domain.family_path import DESCENDANT_CODES, EXTENDED_FAMILY_CODES, PARENT_FAMILY_CODES, grandchild_code
from domain.cousin_child import cousin_child_witness
from domain.affinal import ito_husband_witness, AFFINAL_CODES, affinal_evidence, conflicting_sister_facts, family_path_evidence, parent_order_indexes
from domain.sibling_child import RULE_IDS as SIBLING_CHILD_RULES, missing_witness_reason, sibling_child_evidence
from domain.seniority import TERM_IDS as SENIORITY_TERMS, seniority_evidence
from domain.grandparent import RULE_CODES as GRANDPARENT_RULES, grandparent_codes, grandparent_evidence
from domain.ito import kinship_path_evidence
from copy import deepcopy
from collections import defaultdict
from typing import Any, Optional
import json
import re


# ============================================================
# 1. ENGINE CONFIGURATION
# ============================================================

ENGINE_NAME = "TuturIn Rule Engine"
ENGINE_VERSION = "4.0.0"

SUPPORTED_SOURCES = (
    "MANURUNG",
    "SIHOMBING",
)

VALIDATION_STATUS = {
    "CONFIRMED",
    "PENDING",
    "UNRESOLVED",
}

RESULT_STATUS = {
    "MATCH_FOUND",
    "PROVISIONAL_MATCH",
    "AMBIGUOUS",
    "INCOMPLETE",
    "NO_MATCH",
    "RULES_NOT_ELIGIBLE",
    "INVALID_INPUT",
}


# ============================================================
# 2. NORMALIZATION
# ============================================================

ALIASES = {
    "male": "MALE",
    "laki laki": "MALE",
    "laki-laki": "MALE",
    "pria": "MALE",

    "female": "FEMALE",
    "perempuan": "FEMALE",
    "wanita": "FEMALE",

    "paternal": "PATERNAL",
    "ayah": "PATERNAL",
    "ayahanda": "PATERNAL",
    "garis ayah": "PATERNAL",

    "maternal": "MATERNAL",
    "ibu": "MATERNAL",
    "garis ibu": "MATERNAL",

    "older": "OLDER",
    "lebih tua": "OLDER",
    "tua": "OLDER",
    "kakak": "OLDER",

    "younger": "YOUNGER",
    "lebih muda": "YOUNGER",
    "muda": "YOUNGER",
    "adik": "YOUNGER",

    "none": "NONE",
    "tidak ada": "NONE",
    "tanpa perkawinan": "NONE",
    "by marriage": "BY_MARRIAGE",
    "by_marriage": "BY_MARRIAGE",
    "perkawinan": "BY_MARRIAGE",
    "melalui perkawinan": "BY_MARRIAGE",

    "any": "ANY",
    "semua": "ANY",
    "apa saja": "ANY",

    "not applicable": "NOT_APPLICABLE",
    "not_applicable": "NOT_APPLICABLE",
    "tidak berlaku": "NOT_APPLICABLE",

    "true": True,
    "false": False,
    "ya": True,
    "tidak": False,
}


FIELD_ALIASES = {
    "ego_id": ("ego_id", "source_id", "person_id"),
    "target_id": ("target_id", "relative_id", "related_person_id"),
    "ego_gender": ("ego_gender", "source_gender"),
    "target_gender": ("target_gender", "gender"),
    "relationship_type": (
        "relationship_type",
        "relationship_type_code",
        "relation",
        "relation_type",
    ),
    "lineage": ("lineage", "family_line"),
    "relative_age": ("relative_age", "age_relation"),
    "marital_relation": ("marital_relation", "marriage_relation"),
    "generation_distance": ("generation_distance", "generation_gap"),
    "same_clan": ("same_clan", "is_same_clan"),
    "source": ("source", "punguan"),
    "fact_id": ("fact_id", "id"),
}


def normalize_text(value: Any) -> str:
    if value is None:
        return ""

    value = str(value).strip().lower()
    value = re.sub(r"[_\-]+", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value


def normalize_relationship_type(value: Any) -> str:
    if value is None:
        return ""

    value = normalize_text(value)
    return re.sub(r"[\s\-]+", "_", value).upper()


def normalize_source(value: Any) -> Any:
    if value is None:
        return None

    if isinstance(value, (list, tuple, set)):
        values = [normalize_source(item) for item in value]
        return sorted(set(values))

    normalized = normalize_text(value)

    aliases = {
        "manurung": "MANURUNG",
        "punguan manurung": "MANURUNG",
        "sihombing": "SIHOMBING",
        "punguan sihombing": "SIHOMBING",
    }

    return aliases.get(
        normalized,
        str(value).strip().upper().replace(" ", "_"),
    )


def normalize_generation_distance(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError(
            "generation_distance tidak boleh boolean."
        )

    if isinstance(value, int):
        return value

    if isinstance(value, float):
        if not value.is_integer():
            raise ValueError(
                "generation_distance harus bilangan bulat."
            )
        return int(value)

    if isinstance(value, str):
        value = value.strip()

        if not value or not value.lstrip("-").isdigit():
            raise ValueError(
                "generation_distance harus bilangan bulat."
            )

        return int(value)

    raise ValueError(
        "generation_distance harus berupa bilangan bulat."
    )


def normalize_value(
    value: Any,
    field: Optional[str] = None,
) -> Any:

    if isinstance(value, list):
        return [
            normalize_value(item, field)
            for item in value
        ]

    if isinstance(value, tuple):
        return tuple(
            normalize_value(item, field)
            for item in value
        )

    if isinstance(value, set):
        return {
            normalize_value(item, field)
            for item in value
        }

    if isinstance(value, bool):
        return value

    if value is None:
        return None

    if field == "source":
        return normalize_source(value)

    if field == "relationship_type":
        return normalize_relationship_type(value)

    if field == "generation_distance":
        return normalize_generation_distance(value)

    normalized = normalize_text(value)

    if field == "marital_relation":
        if normalized in ("tidak", "tidak ada", "none"):
            return "NONE"

    if field == "same_clan":
        if normalized in ("ya", "true"):
            return True
        if normalized in ("tidak", "false"):
            return False

    return ALIASES.get(
        normalized,
        str(value).strip().upper(),
    )


def _stable_unique(values: list) -> list:
    result = []
    seen = set()

    for value in values:
        marker = repr(value)

        if marker not in seen:
            seen.add(marker)
            result.append(value)

    return result


def normalize_fact(fact: dict) -> dict:
    """
    Menormalisasi fakta dari Knowledge Graph.
    Field asli tetap dipertahankan.
    """

    if not isinstance(fact, dict):
        raise TypeError("Fact harus berupa dictionary.")

    result = deepcopy(fact)

    for canonical, possible_keys in FIELD_ALIASES.items():
        if canonical not in result:
            for key in possible_keys:
                if key in result:
                    result[canonical] = result[key]
                    break

    normalized_fields = (
        "ego_gender",
        "target_gender",
        "lineage",
        "relative_age",
        "marital_relation",
        "source",
        "same_clan",
    )

    for field in normalized_fields:
        if field in result:
            result[field] = normalize_value(
                result[field],
                field,
            )

    if "relationship_type" in result:
        result["relationship_type"] = (
            normalize_relationship_type(
                result["relationship_type"]
            )
        )

    if "generation_distance" in result:
        result["generation_distance"] = (
            normalize_generation_distance(
                result["generation_distance"]
            )
        )

    if "path_relationship_types" in result:
        paths = result["path_relationship_types"]

        if not isinstance(paths, (list, tuple, set)):
            raise ValueError(
                "path_relationship_types harus berupa list, tuple, atau set."
            )

        normalized_paths = [
            normalize_relationship_type(item)
            for item in paths
        ]

        result["path_relationship_types"] = _stable_unique(
            normalized_paths
        )

    return result


# ============================================================
# 3. MASTER DATA TERMS
# ============================================================

def create_term(
    term_id: str,
    term_name: str,
    aliases: Optional[list] = None,
    description: str = "",
) -> dict:

    return {
        "term_id": term_id,
        "term_name": term_name,
        "aliases": list(aliases or []),
        "description": description,
        "sources": list(SUPPORTED_SOURCES),
        "validation_status": "CONFIRMED",
    }


TERMS = [
    create_term("PT001", "Oppung Doli",
                description="Kakek dari garis ayah maupun ibu."),
    create_term("PT002", "Oppung Boru",
                description="Nenek dari garis ayah maupun ibu."),
    create_term("PT003", "Bou", ["Namboru"],
                "Saudara perempuan ayah."),
    create_term("PT004", "Amangboru",
                description="Suami dari Bou atau Namboru."),
    create_term("PT005", "Bapa Tua", ["Amang Tua"],
                "Kakak laki-laki ayah atau suami kakak perempuan ibu."),
    create_term("PT006", "Bapa Uda", ["Amang Uda"],
                "Adik laki-laki ayah atau suami adik perempuan ibu."),
    create_term("PT007", "Inang Tua",
                description="Istri Bapa Tua atau kakak perempuan ibu."),
    create_term("PT008", "Inang Uda",
                description="Istri Bapa Uda atau adik perempuan ibu."),
    create_term("PT009", "Tulang",
                description="Saudara laki-laki ibu atau laki-laki yang memiliki marga sama dengan ibu."),
    create_term("PT010", "Nantulang",
                description="Istri dari Tulang."),
    create_term("PT011", "Amang", ["Bapak", "Ayah"],
                "Ayah kandung."),
    create_term("PT012", "Inang", ["Ibu", "Mama"],
                "Ibu kandung."),
    create_term("PT013", "Ito", ["Iboto"],
                "Saudara berlainan gender dan anak berlainan gender dari dua saudara laki-laki atau dua saudara perempuan. Juga anak laki-laki Tulang bagi ego perempuan dan anak perempuan Namboru bagi ego laki-laki."),
    create_term("PT014", "Lae",
                description="Anak laki-laki Tulang atau Amangboru bagi ego laki-laki."),
    create_term("PT015", "Pariban",
                description="Anak perempuan Tulang bagi ego laki-laki atau anak laki-laki Amangboru bagi ego perempuan, tanpa membedakan usia."),
    create_term("PT016", "Angkang",
                description="Kerabat yang lebih tua."),
    create_term("PT017", "Anggi",
                description="Kerabat yang lebih muda."),
    create_term("PT018", "Angkang Boru",
                description="Kerabat perempuan yang lebih tua."),
    create_term("PT019", "Anggi Boru",
                description="Kerabat perempuan yang lebih muda."),
    create_term("PT020", "Angkang Baoa",
                description="Kerabat laki-laki yang lebih tua."),
    create_term("PT021", "Anggi Baoa",
                description="Kerabat laki-laki yang lebih muda."),
    create_term("PT022", "Boru",
                description="Anak perempuan kandung dari pembicara, atau anak perempuan saudara laki-laki dari perspektif pembicara laki-laki."),
    create_term("PT023", "Bere",
                description="Anak laki-laki dari saudara perempuan pembicara laki-laki."),
    create_term("PT024", "Simatua Doli",
                description="Ayah dari pasangan."),
    create_term("PT025", "Simatua Boru",
                description="Ibu dari pasangan."),
    create_term("PT026", "Eda",
                description="Saudara perempuan suami atau anak perempuan Tulang bagi ego perempuan."),
    create_term("PT027", "Tunggane",
                description="Saudara laki-laki istri, atau suami perempuan yang dipanggil Ito oleh ego laki-laki."),
    create_term("PT028", "Amang Bao",
                description="Suami saudara perempuan suami, digunakan pembicara perempuan."),
    create_term("PT029", "Parumaen",
                description="Istri dari anak laki-laki."),
    create_term("PT030", "Ibebere",
                description="Anak perempuan saudara perempuan pembicara laki-laki."),
    create_term("PT031", "Pahompu",
                description="Cucu laki-laki atau perempuan dari garis ayah maupun ibu."),
    create_term("PT032", "Pahompu Baoa",
                description="Cucu laki-laki dari garis ayah maupun ibu."),
    create_term("PT033", "Pahompu Boru",
                description="Cucu perempuan dari garis ayah maupun ibu."),
    create_term("PT034", "Opung Suhut",
                description="Kakek atau nenek dari pihak ayah."),
    create_term("PT035", "Opung Bao",
                description="Kakek atau nenek dari pihak ibu."),
    create_term("PT036", "Angkang Mangulak",
                description="Saudara perempuan Oppung, digunakan pembicara perempuan."),
    create_term("PT037", "Ito Mangulak",
                description="Saudara perempuan Oppung, digunakan pembicara laki-laki."),
    create_term("PT038", "Anak",
                description="Anak laki-laki kandung dari pembicara, atau anak laki-laki saudara laki-laki dari perspektif pembicara laki-laki."),
    create_term("PT039", "Paraman",
                description="Anak laki-laki dari saudara laki-laki pembicara perempuan atau saudara laki-laki istri pembicara laki-laki."),
    create_term("PT040", "Maen",
                description="Anak perempuan dari saudara laki-laki pembicara perempuan atau saudara laki-laki istri pembicara laki-laki."),
    create_term("PT041", "Inang Bao",
                description="Istri dari saudara laki-laki istri."),
    create_term("PT042", "Tulang Rorobot",
                description="Saudara laki-laki nenek pihak ibu."),
    create_term("PT043", "Tulang Rorobot",
                description="Saudara laki-laki ibu dari istri pembicara laki-laki."),
    create_term("PT044", "Hela",
                description="Suami anak perempuan pembicara atau anak perempuan saudara laki-laki pembicara."),
]


# ============================================================
# 4. RULE FACTORY
# ============================================================

def create_rule(
    rule_id: str,
    term_id: str,
    relationship_type: str,
    **conditions,
) -> dict:

    rule = {
        "rule_id": rule_id,
        "term_id": term_id,
        "relationship_type": normalize_relationship_type(
            relationship_type
        ),
        "enabled": True,
        "unresolved": False,
        "priority": 100,
        "sources": list(SUPPORTED_SOURCES),
        "validation_status": "CONFIRMED",
    }

    rule.update(conditions)

    return rule


def create_path_rule(
    rule_id: str,
    term_id: str,
    relationship_type: str,
    **conditions,
) -> dict:

    return create_rule(
        rule_id,
        term_id,
        relationship_type,
        **conditions,
    )


# ============================================================
# 5. MASTER DATA RULES PT001 - PT044
# ============================================================

# Ego gender, biological cousin gender and verified adult term identify a group.
# Spouse titles describe the group; a graph marriage is required for every row.
COUSIN_CHILD_GROUPS = (
    ("FEMALE", "MALE", "PT013", "Ito dan Eda", "PT039", "PT040"),
    ("FEMALE", "FEMALE", "PT019", "Anggi Baoa dan Anggi Boru", "PT038", "PT022"),
    ("FEMALE", "FEMALE", "PT018", "Angkang Baoa dan Angkang Boru", "PT038", "PT022"),
    ("FEMALE", "MALE", "PT015", "Pariban dan istrinya", "PT038", "PT022"),
    ("FEMALE", "FEMALE", "PT026", "Eda dan Amang Bao", "PT023", "PT030"),
    ("MALE", "FEMALE", "PT013", "Ito dan Tunggane", "PT023", "PT030"),
    ("MALE", "MALE", "PT021", "Anggi Baoa dan Anggi Boru", "PT038", "PT022"),
    ("MALE", "MALE", "PT020", "Angkang Baoa dan Angkang Boru", "PT038", "PT022"),
    ("MALE", "FEMALE", "PT015", "Pariban dan suaminya", "PT038", "PT022"),
    ("MALE", "MALE", "PT014", "Lae dan Inang Bao", "PT039", "PT040"),
)

RULES = [
    create_rule("PT001-R01", "PT001", "GRANDFATHER",
                target_gender="MALE",
                generation_distance=2),

    create_rule("PT002-R01", "PT002", "GRANDMOTHER",
                target_gender="FEMALE",
                generation_distance=2),

    create_rule("PT003-R01", "PT003", "PATERNAL_AUNT",
                target_gender="FEMALE",
                lineage="PATERNAL",
                marital_relation="NONE",
                generation_distance=1),

    create_rule("PT004-R01", "PT004", "PATERNAL_AUNT_SPOUSE",
                target_gender="MALE",
                lineage="PATERNAL",
                marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_path_rule("PT005-R01", "PT005", "OLDER_PATERNAL_UNCLE",
                     target_gender="MALE", lineage="PATERNAL",
                     relative_age="OLDER", marital_relation="NONE",
                     generation_distance=1),

    create_path_rule("PT005-R02", "PT005", "OLDER_MATERNAL_AUNT_SPOUSE",
                     target_gender="MALE", lineage="MATERNAL",
                     relative_age="OLDER", marital_relation="BY_MARRIAGE",
                     generation_distance=1),

    create_path_rule("PT006-R01", "PT006", "YOUNGER_PATERNAL_UNCLE",
                     target_gender="MALE", lineage="PATERNAL",
                     relative_age="YOUNGER", marital_relation="NONE",
                     generation_distance=1),

    create_path_rule("PT006-R02", "PT006", "YOUNGER_MATERNAL_AUNT_SPOUSE",
                     target_gender="MALE", lineage="MATERNAL",
                     relative_age="YOUNGER", marital_relation="BY_MARRIAGE",
                     generation_distance=1),

    create_path_rule("PT007-R01", "PT007", "OLDER_PATERNAL_UNCLE_SPOUSE",
                     target_gender="FEMALE", lineage="PATERNAL",
                     relative_age="OLDER", marital_relation="BY_MARRIAGE",
                     generation_distance=1),

    create_path_rule("PT007-R02", "PT007", "OLDER_MATERNAL_AUNT",
                     target_gender="FEMALE", lineage="MATERNAL",
                     relative_age="OLDER", marital_relation="NONE",
                     generation_distance=1),

    create_path_rule("PT008-R01", "PT008", "YOUNGER_PATERNAL_UNCLE_SPOUSE",
                     target_gender="FEMALE", lineage="PATERNAL",
                     relative_age="YOUNGER", marital_relation="BY_MARRIAGE",
                     generation_distance=1),

    create_path_rule("PT008-R02", "PT008", "YOUNGER_MATERNAL_AUNT",
                     target_gender="FEMALE", lineage="MATERNAL",
                     relative_age="YOUNGER", marital_relation="NONE",
                     generation_distance=1),

    create_path_rule("PT009-R01", "PT009", "MATERNAL_UNCLE",
                     target_gender="MALE", lineage="MATERNAL",
                     marital_relation="NONE", generation_distance=1),

    create_path_rule("PT009-R02", "PT009", "MATERNAL_CLAN_MALE",
                     target_gender="MALE", lineage="MATERNAL",
                     same_clan=True, generation_distance=1),

    create_rule("PT010-R01", "PT010", "MATERNAL_UNCLE_SPOUSE",
                target_gender="FEMALE", lineage="MATERNAL",
                marital_relation="BY_MARRIAGE", generation_distance=1),

    create_rule("PT011-R01", "PT011", "FATHER",
                target_gender="MALE", lineage="PATERNAL",
                marital_relation="NONE", generation_distance=1),

    create_rule("PT012-R01", "PT012", "MOTHER",
                target_gender="FEMALE", lineage="MATERNAL",
                marital_relation="NONE", generation_distance=1),

    create_rule("PT013-R01", "PT013", "ITO_KINSHIP",
                ego_gender="MALE", target_gender="FEMALE",
                generation_distance=0),

    create_rule("PT013-R02", "PT013", "ITO_KINSHIP",
                ego_gender="FEMALE", target_gender="MALE",
                generation_distance=0),

    create_path_rule("PT013-R03", "PT013", "PATERNAL_AUNT_DAUGHTER",
                    ego_gender="MALE", target_gender="FEMALE", lineage="PATERNAL",
                    generation_distance=0,
                    previous_policy={"enabled": False, "same_clan": True,
                                     "disabled_reason": "Cabang saudara perempuan ayah di luar kontrak PT013."}),

    create_path_rule("PT014-R01", "PT014", "MATERNAL_CLAN_MALE_SON",
                     ego_gender="MALE", target_gender="MALE", lineage="MATERNAL",
                     generation_distance=0),

    create_path_rule("PT014-R02", "PT014", "PATERNAL_AUNT_SPOUSE_SON",
                     ego_gender="MALE", target_gender="MALE", lineage="PATERNAL",
                     generation_distance=0),

    create_path_rule("PT015-R01", "PT015", "MATERNAL_CLAN_MALE_DAUGHTER",
                     ego_gender="MALE", target_gender="FEMALE", lineage="MATERNAL",
                     generation_distance=0),

    create_path_rule("PT015-R02", "PT015", "PATERNAL_AUNT_SPOUSE_SON",
                     ego_gender="FEMALE", target_gender="MALE", lineage="PATERNAL",
                     generation_distance=0),

    create_path_rule("PT016-R01", "PT016", "OLDER_SIBLING",
                     target_gender="ANY", relative_age="OLDER",
                     generation_distance=0),

    create_path_rule("PT016-R02", "PT016", "OLDER_PATERNAL_UNCLE_CHILD",
                     target_gender="ANY", lineage="PATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT016-R03", "PT016", "OLDER_MATERNAL_AUNT_CHILD",
                     target_gender="ANY", lineage="MATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT017-R01", "PT017", "YOUNGER_SIBLING",
                     target_gender="ANY", relative_age="YOUNGER",
                     generation_distance=0),

    create_path_rule("PT017-R02", "PT017", "YOUNGER_PATERNAL_UNCLE_CHILD",
                     target_gender="ANY", lineage="PATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT017-R03", "PT017", "YOUNGER_MATERNAL_AUNT_CHILD",
                     target_gender="ANY", lineage="MATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT018-R01", "PT018", "OLDER_SISTER",
                     target_gender="FEMALE", relative_age="OLDER",
                     generation_distance=0),

    create_path_rule("PT018-R02", "PT018", "OLDER_PATERNAL_UNCLE_DAUGHTER",
                     target_gender="FEMALE", lineage="PATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT018-R03", "PT018", "OLDER_MATERNAL_AUNT_DAUGHTER",
                     target_gender="FEMALE", lineage="MATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT018-R04", "PT018", "PARALLEL_COUSIN_WIFE",
                     ego_gender="MALE", target_gender="FEMALE",
                     marital_relation="BY_MARRIAGE", relative_age="OLDER", generation_distance=0),

    create_path_rule("PT018-R05", "PT018", "WIFE_SISTER",
                     ego_gender="MALE", target_gender="FEMALE", relative_age="OLDER",
                     marital_relation="BY_MARRIAGE", generation_distance=0),

    create_path_rule("PT019-R01", "PT019", "YOUNGER_SISTER",
                     target_gender="FEMALE", relative_age="YOUNGER",
                     generation_distance=0),

    create_path_rule("PT019-R02", "PT019", "YOUNGER_PATERNAL_UNCLE_DAUGHTER",
                     target_gender="FEMALE", lineage="PATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT019-R03", "PT019", "YOUNGER_MATERNAL_AUNT_DAUGHTER",
                     target_gender="FEMALE", lineage="MATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT019-R04", "PT019", "PARALLEL_COUSIN_WIFE",
                     ego_gender="MALE", target_gender="FEMALE",
                     marital_relation="BY_MARRIAGE", relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT019-R05", "PT019", "WIFE_SISTER",
                     ego_gender="MALE", target_gender="FEMALE", relative_age="YOUNGER",
                     marital_relation="BY_MARRIAGE", generation_distance=0),

    create_path_rule("PT020-R01", "PT020", "OLDER_BROTHER",
                     target_gender="MALE", relative_age="OLDER",
                     generation_distance=0),

    create_path_rule("PT020-R02", "PT020", "OLDER_PATERNAL_UNCLE_SON",
                     target_gender="MALE", lineage="PATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT020-R03", "PT020", "OLDER_MATERNAL_AUNT_SON",
                     target_gender="MALE", lineage="MATERNAL",
                     relative_age="OLDER", generation_distance=0),

    create_path_rule("PT020-R04", "PT020", "PARALLEL_COUSIN_HUSBAND",
                     ego_gender="FEMALE", target_gender="MALE",
                     marital_relation="BY_MARRIAGE", relative_age="OLDER", generation_distance=0),

    create_path_rule("PT021-R01", "PT021", "YOUNGER_BROTHER",
                     target_gender="MALE", relative_age="YOUNGER",
                     generation_distance=0),

    create_path_rule("PT021-R02", "PT021", "YOUNGER_PATERNAL_UNCLE_SON",
                     target_gender="MALE", lineage="PATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT021-R03", "PT021", "YOUNGER_MATERNAL_AUNT_SON",
                     target_gender="MALE", lineage="MATERNAL",
                     relative_age="YOUNGER", generation_distance=0),

    create_path_rule("PT021-R04", "PT021", "PARALLEL_COUSIN_HUSBAND",
                     ego_gender="FEMALE", target_gender="MALE",
                     marital_relation="BY_MARRIAGE", relative_age="YOUNGER", generation_distance=0),

    create_rule(
        "PT022-R01",
        "PT022",
        "DAUGHTER",
        target_gender="FEMALE",
        generation_distance=1
    ),

    create_rule(
        "PT022-R02",
        "PT022",
        "BROTHER_DAUGHTER",
        ego_gender="MALE",
        target_gender="FEMALE",
        generation_distance=1
    ),

    create_rule("PT023-R01", "PT023", "SISTER_SON",
                ego_gender="MALE", target_gender="MALE",
                generation_distance=1),

    create_rule("PT024-R01", "PT024", "SPOUSE_FATHER",
                target_gender="MALE", marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_rule("PT025-R01", "PT025", "SPOUSE_MOTHER",
                target_gender="FEMALE", marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_rule("PT026-R01", "PT026", "HUSBAND_SISTER",
                ego_gender="FEMALE", target_gender="FEMALE",
                marital_relation="BY_MARRIAGE", generation_distance=0),

    create_path_rule("PT026-R02", "PT026", "MATERNAL_CLAN_MALE_DAUGHTER",
                     ego_gender="FEMALE", target_gender="FEMALE", lineage="MATERNAL",
                     generation_distance=0),

    create_rule("PT027-R01", "PT027", "WIFE_BROTHER",
                ego_gender="MALE", target_gender="MALE",
                marital_relation="BY_MARRIAGE",
                generation_distance=0),

    create_rule("PT027-R02", "PT027", "ITO_HUSBAND",
                ego_gender="MALE", target_gender="MALE",
                marital_relation="BY_MARRIAGE", generation_distance=0),

    create_rule("PT028-R01", "PT028", "HUSBAND_SISTER_SPOUSE",
                ego_gender="FEMALE", target_gender="MALE",
                marital_relation="BY_MARRIAGE", generation_distance=0),

    create_rule("PT029-R01", "PT029", "SON_WIFE",
                ego_gender="MALE", target_gender="FEMALE", marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_rule("PT030-R01", "PT030", "SISTER_DAUGHTER",
                ego_gender="MALE", target_gender="FEMALE",
                generation_distance=1),

    create_rule("PT031-R01", "PT031", "GRANDCHILD",
                generation_distance=2),

    create_rule("PT032-R01", "PT032", "GRANDSON",
                target_gender="MALE",
                generation_distance=2),

    create_rule("PT033-R01", "PT033", "GRANDDAUGHTER",
                target_gender="FEMALE",
                generation_distance=2),

    create_rule("PT034-R01", "PT034", "PATERNAL_GRANDPARENT",
                target_gender=["MALE", "FEMALE"],
                lineage="PATERNAL", generation_distance=2),

    create_rule("PT035-R01", "PT035", "MATERNAL_GRANDPARENT",
                target_gender=["MALE", "FEMALE"],
                lineage="MATERNAL", generation_distance=2),

    create_rule(
        "PT036-R01", "PT036", "GRANDPARENT_SISTER",
        ego_gender="FEMALE", target_gender="FEMALE",
        generation_distance=3,
        enabled=False,
        unresolved=True,
        validation_status="CONFIRMED",
        unresolved_reason=(
            "Definisi telah dikonfirmasi. "
            "Menunggu dukungan jalur saudara Oppung pada Knowledge Graph."
        ),
    ),

    create_rule(
        "PT037-R01", "PT037", "GRANDPARENT_SISTER",
        ego_gender="MALE", target_gender="FEMALE",
        generation_distance=3,
        enabled=False,
        unresolved=True,
        validation_status="CONFIRMED",
        unresolved_reason=(
            "Definisi telah dikonfirmasi. "
            "Menunggu dukungan jalur saudara Oppung pada Knowledge Graph."
        ),
    ),

    create_rule(
        "PT038-R01",
        "PT038",
        "SON",
        target_gender="MALE",
        generation_distance=1
    ),

    create_rule(
        "PT038-R02",
        "PT038",
        "BROTHER_SON",
        ego_gender="MALE",
        target_gender="MALE",
        generation_distance=1
    ),

    create_rule(
        "PT039-R01",
        "PT039",
        "BROTHER_SON",
        ego_gender="FEMALE",
        target_gender="MALE",
        generation_distance=1
    ),

    create_rule(
        "PT039-R02",
        "PT039",
        "WIFE_BROTHER_SON",
        ego_gender="MALE",
        target_gender="MALE",
        marital_relation="BY_MARRIAGE",
        generation_distance=1
    ),

    create_rule(
        "PT040-R01",
        "PT040",
        "BROTHER_DAUGHTER",
        ego_gender="FEMALE",
        target_gender="FEMALE",
        generation_distance=1
    ),

    create_rule(
        "PT040-R02",
        "PT040",
        "WIFE_BROTHER_DAUGHTER",
        ego_gender="MALE",
        target_gender="FEMALE",
        marital_relation="BY_MARRIAGE",
        generation_distance=1
    ),

    create_rule("PT041-R01", "PT041", "WIFE_BROTHER_SPOUSE",
                target_gender="FEMALE",
                marital_relation="BY_MARRIAGE",
                generation_distance=0),

    create_rule("PT042-R01", "PT042", "MATERNAL_GRANDMOTHER_BROTHER",
                ego_gender="MALE", target_gender="MALE",
                lineage="MATERNAL",
                generation_distance=2),

    create_rule("PT043-R01", "PT043", "WIFE_MOTHER_BROTHER",
                ego_gender="MALE", target_gender="MALE",
                lineage="MATERNAL",
                marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_rule("PT044-R01", "PT044", "DAUGHTER_HUSBAND",
                target_gender="MALE",
                marital_relation="BY_MARRIAGE",
                generation_distance=1),

    create_rule("PT044-R02", "PT044", "BROTHER_DAUGHTER_HUSBAND",
                target_gender="MALE",
                marital_relation="BY_MARRIAGE",
                generation_distance=1),
    *[create_rule(rule_id, rule_id.split("-")[0], "COUSIN_CHILD",
                  generation_distance=1, target_gender=gender,
                  adult_groups=[(ego, cousin, term, group)
                                for ego, cousin, term, group, son, daughter in COUSIN_CHILD_GROUPS
                                if (son if gender == "MALE" else daughter) == rule_id.split("-")[0]])
      for rule_id, gender in (("PT039-R03", "MALE"), ("PT040-R03", "FEMALE"),
                              ("PT038-R03", "MALE"), ("PT022-R03", "FEMALE"),
                              ("PT023-R02", "MALE"), ("PT030-R02", "FEMALE"))],
]


# ============================================================
# 6. REPOSITORY
# ============================================================

class RuleRepository:

    def __init__(
        self,
        terms: Optional[list] = None,
        rules: Optional[list] = None,
    ):

        self.terms = deepcopy(TERMS if terms is None else terms)
        self.rules = deepcopy(RULES if rules is None else rules)

        self.term_index = {
            term["term_id"]: term
            for term in self.terms
        }

        self.rule_index = {
            rule["rule_id"]: rule
            for rule in self.rules
        }

        self.rules_by_term = defaultdict(list)
        self.rules_by_code = defaultdict(list)

        for rule in self.rules:
            self.rules_by_term[rule["term_id"]].append(rule)

            code = normalize_relationship_type(
                rule["relationship_type"]
            )
            self.rules_by_code[code].append(rule)

        self.validate_repository()

    def validate_repository(self) -> bool:

        errors = []

        term_ids = [term.get("term_id") for term in self.terms]
        rule_ids = [rule.get("rule_id") for rule in self.rules]

        if len(term_ids) != len(set(term_ids)):
            errors.append("Duplikasi term_id.")

        if len(rule_ids) != len(set(rule_ids)):
            errors.append("Duplikasi rule_id.")

        for term in self.terms:
            term_id = term.get("term_id")

            if not term_id:
                errors.append("Term memiliki term_id kosong.")

            if not term.get("term_name"):
                errors.append(f"Nama term kosong: {term_id}.")

            if term.get("validation_status") not in VALIDATION_STATUS:
                errors.append(f"Status term tidak valid: {term_id}.")

            sources = term.get("sources", [])

            if not isinstance(sources, (list, tuple, set)):
                errors.append(f"sources harus berupa list: {term_id}.")
            elif set(sources) - set(SUPPORTED_SOURCES):
                errors.append(f"Sumber term tidak dikenal: {term_id}.")

        for rule in self.rules:
            rule_id = rule.get("rule_id")

            if rule.get("term_id") not in self.term_index:
                errors.append(f"Term tidak ditemukan untuk {rule_id}.")

            if not rule.get("relationship_type"):
                errors.append(f"relationship_type kosong: {rule_id}.")

            if not isinstance(rule.get("enabled"), bool):
                errors.append(f"enabled harus boolean: {rule_id}.")

            if not isinstance(rule.get("unresolved", False), bool):
                errors.append(f"unresolved harus boolean: {rule_id}.")

            if rule.get("validation_status") not in VALIDATION_STATUS:
                errors.append(f"Status rule tidak valid: {rule_id}.")

            sources = rule.get("sources", [])

            if not isinstance(sources, (list, tuple, set)):
                errors.append(f"sources harus berupa list: {rule_id}.")
            elif set(sources) - set(SUPPORTED_SOURCES):
                errors.append(f"Sumber rule tidak dikenal: {rule_id}.")

            priority = rule.get("priority", 100)

            if isinstance(priority, bool) or not isinstance(priority, (int, float)):
                errors.append(f"priority harus numerik: {rule_id}.")

        if errors:
            raise ValueError(
                "Repository validation gagal:\n"
                + "\n".join(errors)
            )

        return True

    def get_term(self, term_id: str) -> Optional[dict]:
        term = self.term_index.get(term_id)
        return deepcopy(term) if term else None

    def get_rule(self, rule_id: str) -> Optional[dict]:
        rule = self.rule_index.get(rule_id)
        return deepcopy(rule) if rule else None

    def get_rules_by_term(self, term_id: str) -> list:
        return deepcopy(self.rules_by_term.get(term_id, []))

    def get_rules_by_code(self, relationship_type: str) -> list:
        code = normalize_relationship_type(relationship_type)
        return deepcopy(self.rules_by_code.get(code, []))

    def get_all_codes(self) -> list:
        return sorted(self.rules_by_code.keys())

    def get_all_terms(self) -> list:
        return deepcopy(self.terms)

    def get_all_rules(self) -> list:
        return deepcopy(self.rules)

    def get_enabled_rules(self) -> list:
        return [
            deepcopy(rule)
            for rule in self.rules
            if rule.get("enabled", True)
            and not rule.get("unresolved", False)
        ]


# ============================================================
# 7. FACT VALIDATOR
# ============================================================

class FactValidator:

    REQUIRED_FIELDS = ("relationship_type",)

    def validate(self, fact: dict) -> dict:

        if not isinstance(fact, dict):
            return {
                "valid": False,
                "errors": ["Fact harus berupa dictionary."],
                "warnings": [],
                "fact": None,
            }

        try:
            normalized = normalize_fact(fact)
        except (TypeError, ValueError) as exc:
            return {
                "valid": False,
                "errors": [str(exc)],
                "warnings": [],
                "fact": None,
            }

        errors = []
        warnings = []

        for field in self.REQUIRED_FIELDS:
            if not normalized.get(field):
                errors.append(
                    f"Field wajib tidak tersedia: {field}."
                )

        ego_id = normalized.get("ego_id")
        target_id = normalized.get("target_id")

        if (
            ego_id is not None
            and target_id is not None
            and ego_id == target_id
        ):
            errors.append(
                "ego_id dan target_id tidak boleh sama."
            )

        # Verifikasi deterministik terhadap klaim kesamaan marga.
        ego_clan = normalized.get("ego_clan")
        target_clan = normalized.get("target_clan")
        if isinstance(ego_clan, str) and ego_clan.strip() and isinstance(target_clan, str) and target_clan.strip():
            expected_same = normalize_source(ego_clan) == normalize_source(target_clan)
            if normalized.get("same_clan") is None:
                normalized["same_clan"] = expected_same
            elif normalized.get("same_clan") is not expected_same:
                errors.append("same_clan bertentangan dengan marga ego dan target.")

        for field in (
            "ego_gender",
            "target_gender",
            "lineage",
            "relative_age",
            "marital_relation",
        ):
            if normalized.get(field) == "ANY":
                warnings.append(f"{field} bernilai ANY.")

        if ego_id is None:
            warnings.append(
                "ego_id tidak tersedia; fakta tidak dapat dipasangkan."
            )

        if target_id is None:
            warnings.append(
                "target_id tidak tersedia; fakta tidak dapat dipasangkan."
            )

        return {
            "valid": not errors,
            "errors": errors,
            "warnings": warnings,
            "fact": normalized,
        }


# ============================================================
# 8. RULE EVALUATOR
# ============================================================

class RuleEvaluator:

    CONDITION_FIELDS = (
        "ego_gender",
        "target_gender",
        "lineage",
        "relative_age",
        "marital_relation",
        "generation_distance",
        "same_clan",
    )

    def __init__(
        self,
        repository: RuleRepository,
        include_pending: bool = True,
        include_unresolved: bool = False,
    ):

        self.repository = repository
        self.include_pending = include_pending
        self.include_unresolved = include_unresolved

    @staticmethod
    def _as_list(value: Any) -> list:
        if isinstance(value, (list, tuple, set)):
            return list(value)
        return [value]

    @classmethod
    def _match_value(
        cls,
        actual: Any,
        expected: Any,
        field: Optional[str] = None,
    ) -> Optional[bool]:

        if expected is None:
            return True

        if actual is None:
            return None

        expected_values = cls._as_list(expected)
        normalized_expected = [
            normalize_value(item, field)
            for item in expected_values
        ]
        if "ANY" in normalized_expected:
            return True

        # UNKNOWN dari analyzer berarti bukti belum tersedia, bukan
        # fakta yang secara eksplisit bertentangan dengan rule.
        if isinstance(actual, str) and normalize_text(actual) in {
            "unknown", "unresolved", "not available", "not known"
        }:
            return None

        actual_value = normalize_value(actual, field)
        return actual_value in normalized_expected

    @classmethod
    def _match_condition(
        cls,
        fact: dict,
        rule: dict,
        field: str,
    ) -> Optional[bool]:

        expected = rule.get(field)

        if expected is None:
            return True

        return cls._match_value(
            fact.get(field),
            expected,
            field,
        )

    @staticmethod
    def _relationship_matches(
        fact: dict,
        rule: dict,
    ) -> bool:

        expected = normalize_relationship_type(
            rule["relationship_type"]
        )

        actual = normalize_relationship_type(
            fact.get("relationship_type")
        )

        path_relationships = fact.get(
            "path_relationship_types",
            [],
        )

        normalized_paths = {
            normalize_relationship_type(item)
            for item in path_relationships
        }

        return actual == expected or expected in normalized_paths

    def _cousin_child_evidence(self, fact):
        witness = cousin_child_witness(fact)
        if not witness:
            return None
        adult, proof = witness
        groups = {}
        for ego, cousin, term, group, _, _ in COUSIN_CHILD_GROUPS:
            if (ego, cousin) != (proof["ego_gender"], proof["cousin_gender"]):
                continue
            for adult_rule in self.repository.get_rules_by_term(term):
                candidate = dict(adult, relationship_type=adult_rule["relationship_type"])
                hit = self.evaluate_rule(candidate, adult_rule)
                if (hit["matched"] and not hit["provisional"]
                        and any(k in hit for k in ("ito_path", "kinship_path", "seniority_path"))):
                    groups[group] = hit
        if len(groups) != 1:
            return None
        group, hit = next(iter(groups.items()))
        return dict(proof, adult_group=group, adult_evidence=hit)

    def evaluate_rule(
        self,
        fact: dict,
        rule: dict,
        *, _order_index=None,
    ) -> dict:

        term = self.repository.get_term(rule["term_id"]) or {}

        base = {
            "rule_id": rule["rule_id"],
            "term_id": rule["term_id"],
            "relationship_type": rule["relationship_type"],
            "priority": rule.get("priority", 100),
            "validation_status": rule.get("validation_status", "PENDING"),
            "term_validation_status": term.get(
                "validation_status",
                "PENDING",
            ),
            "missing_fields": [],
            "mismatched_fields": [],
            "fact_id": fact.get("fact_id"),
            "source": fact.get("source"),
        }

        # Unresolved rules remain ineligible for inference.
        if rule.get("unresolved", False):
            return {
                **base,
                "status": "RULE_UNRESOLVED",
                "matched": False,
                "reason": rule.get(
                    "unresolved_reason",
                    "Rule belum didukung Knowledge Graph.",
                ),
            }

        if not rule.get("enabled", True):
            return {
                **base,
                "status": "RULE_DISABLED",
                "matched": False,
            }

        if term.get("validation_status") == "UNRESOLVED":
            return {
                **base,
                "status": "TERM_UNRESOLVED",
                "matched": False,
            }

        if rule.get("validation_status") == "UNRESOLVED":
            return {
                **base,
                "status": "RULE_UNRESOLVED",
                "matched": False,
            }

        is_pending = (
            rule.get("validation_status") == "PENDING"
            or term.get("validation_status") == "PENDING"
        )

        if is_pending and not self.include_pending:
            return {
                **base,
                "status": "RULE_PENDING",
                "matched": False,
            }

        if not self._relationship_matches(fact, rule):
            return {
                **base,
                "status": "MISMATCH",
                "matched": False,
                "mismatched_fields": ["relationship_type"],
            }

        missing = []
        mismatched = []

        if rule["rule_id"] in SIBLING_CHILD_RULES:
            proof = sibling_child_evidence(fact, rule)
            if proof is None:
                missing.append("sibling_child_path")
                base["sibling_child_path_issue"] = missing_witness_reason(fact)
            else:
                base["sibling_child_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]

        elif rule["relationship_type"] in PARENT_FAMILY_CODES | DESCENDANT_CODES | EXTENDED_FAMILY_CODES:
            proof = family_path_evidence(fact, rule["relationship_type"], _order_index)
            if proof is None:
                missing.append("family_path")
            else:
                base["family_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]

        elif rule["relationship_type"] == "COUSIN_CHILD":
            proof = self._cousin_child_evidence(fact)
            if proof is None:
                missing.append("cousin_child_path")
            elif (proof["ego_gender"], proof["cousin_gender"], proof["adult_evidence"]["term_id"],
                  proof["adult_group"]) not in rule["adult_groups"]:
                mismatched.append("adult_group")
            else:
                base["cousin_child_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]

        elif rule["relationship_type"] == "ITO_HUSBAND":
            witness = ito_husband_witness(fact) if fact.get("relationship_type") == "ITO_HUSBAND" else None
            if witness:
                prefix, proof = witness
                for ito_rule in self.repository.get_rules_by_code(prefix["relationship_type"]):
                    if ito_rule["term_id"] != "PT013":
                        continue
                    hit = self.evaluate_rule(prefix, ito_rule)
                    if hit["matched"] and not hit["provisional"]:
                        proof["ito_evidence"] = hit
                        base["affinal_path"] = proof
                        base["source_fact_id"] = proof["source_fact_id"]
                        break
            if "affinal_path" not in base:
                missing.append("affinal_path")

        elif rule["relationship_type"] in AFFINAL_CODES:
            proof = affinal_evidence(fact, rule["relationship_type"])
            if proof is None or (rule["relationship_type"] == "WIFE_SISTER" and fact.get("wife_sister_order_conflict")):
                missing.append("affinal_path")
                # An unsupported age claim cannot decide between the two sister rules.
                if rule["relationship_type"] == "WIFE_SISTER":
                    fact = dict(fact, relative_age=None)
            else:
                base["affinal_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]
                if "relative_age" in proof:
                    fact = dict(fact, relative_age=proof["relative_age"])

        elif rule["term_id"] in SENIORITY_TERMS:
            proof = seniority_evidence(fact)
            if not proof:
                missing.append("seniority_path")
            elif (rule["relationship_type"] not in proof["relationship_codes"]
                  or rule["relative_age"] != proof["relative_age"]):
                mismatched.append("seniority_path")
            else:
                base["seniority_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]

        if rule["rule_id"] in GRANDPARENT_RULES:
            proof = grandparent_evidence(fact)
            if not proof:
                missing.append("grandparent_path")
            elif rule["relationship_type"] not in grandparent_codes(proof):
                mismatched.append("grandparent_path")
            else:
                base["grandparent_path"] = proof
                base["source_fact_id"] = proof["source_fact_id"]
                fact = dict(fact, lineage=proof["lineage"])

        for field in self.CONDITION_FIELDS:
            result = self._match_condition(fact, rule, field)

            if result is None:
                missing.append(field)
            elif result is False:
                mismatched.append(field)

        if rule["term_id"] in {"PT013", "PT014", "PT015", "PT026"} and not mismatched:
            field = "ito_path" if rule["term_id"] == "PT013" else "kinship_path"
            proof = kinship_path_evidence(fact, rule["relationship_type"])
            if proof:
                base[field] = proof
            else:
                missing.append(field)

        if "family_path" in missing and rule["relationship_type"] in PARENT_FAMILY_CODES:
            status = "INCOMPLETE"
        elif mismatched:
            status = "MISMATCH"
        elif missing:
            status = "INCOMPLETE"
        else:
            status = "MATCH"

        if status == "MATCH":
            base["rule_sources"] = deepcopy(rule.get("sources", []))
            base["term_sources"] = deepcopy(term.get("sources", []))
            # Bind evidence to the evaluated fact before grouping hits by term.
            for field in ("path_id", "source_fact_id"):
                value = fact.get(field)
                if isinstance(value, str) and value.strip():
                    base[field] = value

        return {
            **base,
            "status": status,
            "matched": status == "MATCH",
            "provisional": is_pending and status == "MATCH",
            "missing_fields": missing,
            "mismatched_fields": mismatched,
        }

    def evaluate_fact(self, fact: dict, *, _order_index=None) -> dict:
        # A raw verified ancestor fact supplies both classifications. Adapted
        # candidate facts already have independent IDs bound to the same source.
        code = fact.get("relationship_type")
        if code == "GRANDCHILD":
            specific = grandchild_code(fact.get("target_gender"))
            if specific != code and family_path_evidence(fact, specific):
                fact = dict(fact, relationship_type=specific)
        if (code in (*GRANDPARENT_RULES.values(), "ANCESTOR")
                and fact.get("source_fact_id", fact.get("fact_id")) == fact.get("fact_id")):
            proof = grandparent_evidence(fact)
            codes = grandparent_codes(proof) if proof else []
            if code == "ANCESTOR" and fact.get("generation_distance") == 2 and not proof:
                # Evaluate missing evidence explicitly, so UNKNOWN is INCOMPLETE.
                codes = list(GRANDPARENT_RULES.values())
            if (code in codes or code == "ANCESTOR" or
                    (proof and not proof["lineage"] and code in ("PATERNAL_GRANDPARENT", "MATERNAL_GRANDPARENT"))):
                additional = list(fact.get("path_relationship_types", [])) + codes
                fact = dict(fact, path_relationship_types=additional)

        rule_results = []

        for rule in self.repository.get_all_rules():

            if rule.get("unresolved") and not self.include_unresolved:
                continue

            result = self.evaluate_rule(fact, rule, _order_index=_order_index)
            rule_results.append(result)

        matches = [
            item for item in rule_results
            if item["status"] == "MATCH"
        ]

        incomplete = [
            item for item in rule_results
            if item["status"] == "INCOMPLETE"
        ]

        unresolved = [
            item for item in rule_results
            if item["status"] in (
                "RULE_UNRESOLVED",
                "TERM_UNRESOLVED",
            )
        ]

        ineligible = [
            item for item in rule_results
            if item["status"] in (
                "RULE_DISABLED",
                "RULE_PENDING",
            )
        ]

        return {
            "fact_id": fact.get("fact_id"),
            "ego_id": fact.get("ego_id"),
            "target_id": fact.get("target_id"),
            "source": fact.get("source"),
            "fact": deepcopy(fact),
            "rule_results": rule_results,
            "matches": matches,
            "incomplete": incomplete,
            "unresolved": unresolved,
            "ineligible": ineligible,
        }


# ============================================================
# 9. FACT AGGREGATOR
# ============================================================

class FactAggregator:

    def aggregate(self, evaluated_facts: list) -> dict:

        grouped = defaultdict(list)
        unpaired = []

        for result in evaluated_facts:

            ego_id = result.get("ego_id")
            target_id = result.get("target_id")

            if ego_id is None or target_id is None:
                unpaired.append(result)
                continue

            grouped[(ego_id, target_id)].append(result)

        pairs = []

        for (ego_id, target_id), facts in grouped.items():

            matches = []
            incomplete = []
            unresolved = []
            ineligible = []

            for fact_result in facts:
                matches.extend(fact_result.get("matches", []))
                incomplete.extend(fact_result.get("incomplete", []))
                unresolved.extend(fact_result.get("unresolved", []))
                ineligible.extend(fact_result.get("ineligible", []))

            # The general grandchild term is a fallback for the pair. Another
            # verified path may identify the same target's gender.
            if any(hit["rule_id"] in ("PT032-R01", "PT033-R01") for hit in matches):
                matches = [hit for hit in matches if hit["rule_id"] != "PT031-R01"]

            pairs.append({
                "ego_id": ego_id,
                "target_id": target_id,
                "fact_count": len(facts),
                "matches": matches,
                "incomplete": incomplete,
                "unresolved": unresolved,
                "ineligible": ineligible,
                "facts": [
                    deepcopy(item.get("fact"))
                    for item in facts
                ],
            })

        return {
            "pair_count": len(pairs),
            "pairs": pairs,
            "unpaired_fact_count": len(unpaired),
            "unpaired_facts": unpaired,
        }


# ============================================================
# 10. CONFLICT RESOLVER
# ============================================================

class ConflictResolver:

    # Istilah umum tetap ditampilkan sebagai alternatif; bukan konflik.
    # Selain keluarga di bawah ini, multi-istilah tidak disederhanakan
    # tanpa validasi tambahan dari ahli adat.
    SPECIFICITY_FAMILIES = (
        {"PT031", "PT032", "PT033"},  # Pahompu
        {"PT016", "PT018", "PT020"},  # Angkang
        {"PT017", "PT019", "PT021"},  # Anggi
    )
    GENERIC_IDS = {"PT031", "PT016", "PT017"}

    @staticmethod
    def _inconsistent_grandparent_hits(hits):
        by_source, by_path = {}, {}
        sides, genders = set(), set()
        for hit in hits:
            proof = hit.get("grandparent_path")
            if not proof or hit["rule_id"] not in GRANDPARENT_RULES:
                continue
            source, path = proof["source_fact_id"], proof["path_id"]
            witness = (proof["ego_id"], proof["parent_id"], proof["target_id"],
                       proof["target_gender"], proof["lineage"])
            if (by_source.setdefault(source, (path, witness)) != (path, witness)
                    or by_path.setdefault(path, (source, witness)) != (source, witness)):
                return True
            genders.add(proof["target_gender"])
            if proof["lineage"]:
                sides.add(proof["lineage"])
        return len(genders) > 1 or len(sides) > 1

    @classmethod
    def _specific_selection(cls, candidates: list):
        ids = {candidate["term_id"] for candidate in candidates}
        if len(ids) < 2:
            return None
        if len(candidates) == 2 and ids & {"PT001", "PT002"} and ids & {"PT034", "PT035"}:
            # Never merge independent witnesses merely because their terms fit.
            witnesses = []
            for candidate in candidates:
                keys = set()
                for hit in candidate["evidence"]:
                    proof = hit.get("grandparent_path")
                    if not proof or hit["rule_id"] != candidate["term_id"] + "-R01":
                        return None
                    keys.add((hit["source_fact_id"], hit["path_id"], proof["ego_id"],
                              proof["parent_id"], proof["target_id"], proof["target_gender"],
                              proof["lineage"]))
                witnesses.append(keys)
            if witnesses[0] and witnesses[0] == witnesses[1]:
                return next(c for c in candidates if c["term_id"] in {"PT034", "PT035"})
            return None
        for family in cls.SPECIFICITY_FAMILIES:
            if ids <= family:
                specific = ids - cls.GENERIC_IDS
                if len(specific) == 1:
                    selected_id = next(iter(specific))
                    return next(c for c in candidates if c["term_id"] == selected_id)
        return None

    def __init__(self, repository):
        self.repository = repository

    @staticmethod
    def _evidence_identity(evidence):
        fact_id = evidence.get("fact_id")

        if fact_id is not None:
            return f"FACT_ID:{fact_id}"

        return json.dumps(
            evidence,
            sort_keys=True,
            default=str,
        )

    def resolve(self, pair_result):

        candidates = defaultdict(list)

        for match in pair_result.get("matches", []):
            candidates[match["term_id"]].append(match)

        candidate_results = []

        for term_id, evidence in candidates.items():

            term = self.repository.get_term(term_id)

            if not term:
                continue

            term_status = term.get(
                "validation_status",
                "PENDING",
            )

            rule_statuses = {
                item.get("validation_status", "PENDING")
                for item in evidence
            }

            provisional = (
                term_status == "PENDING"
                or "PENDING" in rule_statuses
                or any(
                    item.get("provisional", False)
                    for item in evidence
                )
            )

            unique_evidence = {
                self._evidence_identity(item)
                for item in evidence
            }

            candidate_results.append({
                "term_id": term_id,
                "term_name": term["term_name"],
                "aliases": deepcopy(term.get("aliases", [])),
                "description": term.get("description", ""),
                "validation_status": term_status,
                "rule_ids": sorted({
                    item["rule_id"]
                    for item in evidence
                }),
                "evidence_count": len(unique_evidence),
                "raw_evidence_count": len(evidence),
                "status": (
                    "PROVISIONAL_MATCH"
                    if provisional
                    else "MATCH_FOUND"
                ),
                "evidence": deepcopy(evidence),
            })

        candidate_results.sort(
            key=lambda item: item["term_id"]
        )

        incomplete = pair_result.get("incomplete", [])
        unresolved = pair_result.get("unresolved", [])
        ineligible = pair_result.get("ineligible", [])

        conflicts = []

        # selected_term is the public term ID string.
        # Master Data is retained separately for compatibility
        # with callers that need the complete term dictionary.
        selected_term = None
        selected_term_id = None
        selected_term_detail = None
        selected_term_master_data = None

        specificity_winner = self._specific_selection(candidate_results)
        alternative_terms = []

        cousin_groups = defaultdict(set)
        for hit in pair_result.get("matches", []):
            proof = hit.get("cousin_child_path")
            if proof:
                spouses = frozenset(edge["spouse_id"] for edge in proof["marriages"])
                cousin_groups[proof["cousin_id"]].add((proof["adult_group"], spouses))
        if any(len(groups) > 1 for groups in cousin_groups.values()):
            status = "AMBIGUOUS"
            conflicts.append({"type": "INCONSISTENT_COUSIN_CHILD_EVIDENCE",
                              "cousin_ids": sorted(k for k, groups in cousin_groups.items() if len(groups) > 1)})
        elif self._inconsistent_grandparent_hits(pair_result.get("matches", [])):
            status = "AMBIGUOUS"
            conflicts.append({"type": "INCONSISTENT_GRANDPARENT_EVIDENCE",
                              "term_ids": [c["term_id"] for c in candidate_results]})
        elif specificity_winner is not None:
            selected_term_detail = deepcopy(specificity_winner)
            selected_term_id = selected_term_detail["term_id"]
            selected_term = selected_term_id
            selected_term_master_data = self.repository.get_term(selected_term_id)
            status = selected_term_detail["status"]
            alternative_terms = [
                deepcopy(item) for item in candidate_results
                if item["term_id"] != selected_term_id
            ]

        elif len(candidate_results) > 1:

            status = "AMBIGUOUS"

            conflicts.append({
                "type": "MULTIPLE_TERM_CANDIDATES",
                "term_ids": [
                    item["term_id"]
                    for item in candidate_results
                ],
                "message": (
                    "Lebih dari satu istilah memenuhi fakta. "
                    "Seluruh kandidat dipertahankan tanpa "
                    "memilih secara arbitrer."
                ),
            })

        elif len(candidate_results) == 1:

            selected_term_detail = deepcopy(
                candidate_results[0]
            )

            selected_term_id = (
                selected_term_detail["term_id"]
            )

            # Public contract: selected_term is a string ID.
            selected_term = selected_term_id

            # Full Master Data dictionary is available separately.
            selected_term_master_data = (
                self.repository.get_term(selected_term_id)
            )

            status = selected_term_detail["status"]

        elif incomplete:

            status = "INCOMPLETE"

        elif unresolved or ineligible:

            status = "RULES_NOT_ELIGIBLE"

        else:

            status = "NO_MATCH"

        return {
            "ego_id": pair_result.get("ego_id"),
            "target_id": pair_result.get("target_id"),
            "status": status,

            # Public selection fields.
            "selected_term": selected_term,
            "selected_term_id": selected_term_id,
            "selected_term_name": (
                selected_term_detail["term_name"]
                if selected_term_detail
                else None
            ),

            # Detailed metadata fields.
            "selected_term_detail": selected_term_detail,
            "selected_term_master_data": selected_term_master_data,

            "candidates": candidate_results,
            "candidate_count": len(candidate_results),
            "alternative_terms": alternative_terms,
            "alternative_term_ids": [t["term_id"] for t in alternative_terms],
            "fact_count": pair_result.get("fact_count", 0),
            "evidence": deepcopy(
                pair_result.get("matches", [])
            ),
            "incomplete": deepcopy(incomplete),
            "unresolved": deepcopy(unresolved),
            "ineligible": deepcopy(ineligible),
            "conflicts": conflicts,
            "facts": deepcopy(pair_result.get("facts", [])),
        }


# ============================================================
# 11. INFERENCE ENGINE
# ============================================================

class InferenceEngine:

    def __init__(
        self,
        repository: Optional[RuleRepository] = None,
        include_pending: bool = True,
        include_unresolved: bool = False,
    ):

        self.repository = repository or RuleRepository()
        self.validator = FactValidator()

        self.evaluator = RuleEvaluator(
            self.repository,
            include_pending=include_pending,
            include_unresolved=include_unresolved,
        )

        self.aggregator = FactAggregator()
        self.resolver = ConflictResolver(self.repository)

    @staticmethod
    def _status_counts(pair_results: list) -> dict:

        counts = defaultdict(int)

        for result in pair_results:
            counts[result["status"]] += 1

        return dict(counts)

    @staticmethod
    def _determine_overall_status(
        pair_results,
        invalid_facts,
        valid_facts,
    ):

        statuses = {
            item["status"]
            for item in pair_results
        }

        if not valid_facts and invalid_facts:
            return "INVALID_INPUT"

        if "AMBIGUOUS" in statuses:
            return "AMBIGUOUS"

        # Banyak bukti independen tidak boleh otomatis menurunkan
        # validitas hasil yang sudah terkonfirmasi menjadi provisional.
        if "PROVISIONAL_MATCH" in statuses:
            return "PROVISIONAL_MATCH"

        if "MATCH_FOUND" in statuses:
            return "MATCH_FOUND"

        if "INCOMPLETE" in statuses:
            return "INCOMPLETE"

        if "RULES_NOT_ELIGIBLE" in statuses:
            return "RULES_NOT_ELIGIBLE"

        return "NO_MATCH"

    def infer(
        self,
        facts: list,
        ego_id: Optional[str] = None,
        target_id: Optional[str] = None,
    ) -> dict:

        if not isinstance(facts, list):
            raise TypeError("facts harus berupa list.")

        valid_facts = []
        invalid_facts = []
        validation_warnings = []

        for index, fact in enumerate(facts):

            validation = self.validator.validate(fact)

            if not validation["valid"]:
                invalid_facts.append({
                    "index": index,
                    "fact": deepcopy(fact),
                    "errors": validation["errors"],
                    "warnings": validation["warnings"],
                })
                continue

            normalized = validation["fact"]

            if validation["warnings"]:
                validation_warnings.append({
                    "index": index,
                    "fact_id": normalized.get("fact_id"),
                    "warnings": validation["warnings"],
                })

            if (
                ego_id is not None
                and normalized.get("ego_id") != ego_id
            ):
                continue

            if (
                target_id is not None
                and normalized.get("target_id") != target_id
            ):
                continue

            valid_facts.append(normalized)

        for index in conflicting_sister_facts(valid_facts):
            valid_facts[index]["wife_sister_order_conflict"] = True

        order_indexes = parent_order_indexes(valid_facts)
        evaluated = [
            self.evaluator.evaluate_fact(fact, _order_index=order_indexes.get((fact.get("ego_id"), fact.get("target_id"))))
            for fact in valid_facts
        ]

        aggregated = self.aggregator.aggregate(evaluated)

        pair_results = [
            self.resolver.resolve(pair)
            for pair in aggregated["pairs"]
        ]

        status_counts = self._status_counts(pair_results)

        overall_status = self._determine_overall_status(
            pair_results,
            invalid_facts,
            valid_facts,
        )

        summary = {
            "input_fact_count": len(facts),
            "valid_fact_count": len(valid_facts),
            "invalid_fact_count": len(invalid_facts),
            "pair_count": len(pair_results),
            "unpaired_fact_count": aggregated["unpaired_fact_count"],
            "status_counts": status_counts,
        }

        configuration = {
            "include_pending": self.evaluator.include_pending,
            "include_unresolved": self.evaluator.include_unresolved,
            "supported_sources": list(SUPPORTED_SOURCES),
        }

        return {
            "engine": ENGINE_NAME,
            "version": ENGINE_VERSION,
            "engine_version": ENGINE_VERSION,
            "status": overall_status,
            "configuration": configuration,
            "summary": summary,

            # Compatibility fields.
            "input_fact_count": len(facts),
            "valid_fact_count": len(valid_facts),
            "invalid_fact_count": len(invalid_facts),
            "pair_count": len(pair_results),
            "status_counts": status_counts,

            "results": pair_results,
            "invalid_facts": invalid_facts,
            "unpaired_facts": aggregated["unpaired_facts"],
            "validation_warnings": validation_warnings,
        }


# ============================================================
# 12. PUBLIC FACADE
# ============================================================

class PartuturanRuleEngine:

    def __init__(
        self,
        terms: Optional[list] = None,
        rules: Optional[list] = None,
        include_pending: bool = True,
        include_unresolved: bool = False,
    ):

        self.include_pending = include_pending
        self.include_unresolved = include_unresolved

        self.repository = RuleRepository(
            terms=terms,
            rules=rules,
        )

        self.inference_engine = InferenceEngine(
            repository=self.repository,
            include_pending=include_pending,
            include_unresolved=include_unresolved,
        )

    def infer(
        self,
        facts: list,
        ego_id: Optional[str] = None,
        target_id: Optional[str] = None,
    ) -> dict:

        return self.inference_engine.infer(
            facts,
            ego_id=ego_id,
            target_id=target_id,
        )

    def get_term(self, term_id: str) -> Optional[dict]:
        return self.repository.get_term(term_id)

    def get_rule(self, rule_id: str) -> Optional[dict]:
        return self.repository.get_rule(rule_id)

    def get_rules(
        self,
        term_id: Optional[str] = None,
    ) -> list:

        if term_id:
            return self.repository.get_rules_by_term(term_id)

        return self.repository.get_all_rules()

    def get_rules_by_term(self, term_id: str) -> list:
        return self.repository.get_rules_by_term(term_id)

    def get_rules_by_code(self, relationship_type: str) -> list:
        return self.repository.get_rules_by_code(relationship_type)

    def get_all_terms(self) -> list:
        return self.repository.get_all_terms()

    def get_all_rules(self) -> list:
        return self.repository.get_all_rules()

    def get_all_codes(self) -> list:
        return self.repository.get_all_codes()

    def get_enabled_rules(self) -> list:
        return self.repository.get_enabled_rules()

    def validate_repository(self) -> bool:
        return self.repository.validate_repository()


# ============================================================
# 13. RESULT FORMATTER
# ============================================================

class ResultFormatter:

    @staticmethod
    def format_result(result):

        formatted = deepcopy(result)

        for pair in formatted.get("results", []):

            for candidate in pair.get("candidates", []):

                candidate["display_name"] = (
                    candidate["term_name"]
                )

                aliases = candidate.get("aliases", [])

                candidate["display_aliases"] = ", ".join(
                    aliases
                )

            selected_detail = pair.get(
                "selected_term_detail"
            )

            if selected_detail:
                selected_detail["display_name"] = (
                    selected_detail["term_name"]
                )

        return formatted

    @staticmethod
    def to_text(result):

        lines = [
            "TUTURIN INFERENCE RESULT",
            "=" * 60,
            f"Engine       : {result.get('engine')}",
            f"Version      : {result.get('engine_version')}",
            f"Status       : {result.get('status')}",
            f"Input Facts  : {result.get('input_fact_count')}",
            f"Valid Facts  : {result.get('valid_fact_count')}",
            f"Invalid      : {result.get('invalid_fact_count')}",
            f"Pairs        : {result.get('pair_count')}",
            "-" * 60,
        ]

        for index, pair in enumerate(
            result.get("results", []),
            start=1,
        ):

            lines.extend([
                f"PAIR {index}",
                f"Ego    : {pair.get('ego_id')}",
                f"Target : {pair.get('target_id')}",
                f"Status : {pair.get('status')}",
            ])

            selected = pair.get("selected_term")
            selected_name = pair.get("selected_term_name")

            if selected:
                lines.append(
                    f"Selected: {selected} "
                    f"{selected_name or ''}".rstrip()
                )

            for candidate in pair.get("candidates", []):

                lines.append(
                    f"  - {candidate['term_id']} "
                    f"{candidate['term_name']} "
                    f"[{candidate['status']}]"
                )

            if pair.get("incomplete"):
                lines.append(
                    f"  Incomplete rules: "
                    f"{len(pair['incomplete'])}"
                )

            if pair.get("unresolved"):
                lines.append(
                    f"  Unresolved rules: "
                    f"{len(pair['unresolved'])}"
                )

            if pair.get("conflicts"):
                lines.append(
                    f"  Conflicts: "
                    f"{len(pair['conflicts'])}"
                )

            lines.append("-" * 60)

        if result.get("invalid_facts"):
            lines.append(
                f"Invalid facts: "
                f"{len(result['invalid_facts'])}"
            )

        if result.get("unpaired_facts"):
            lines.append(
                f"Unpaired facts: "
                f"{len(result['unpaired_facts'])}"
            )

        return "\n".join(lines)


# ============================================================
# 14. MASTER DATA AUDIT
# ============================================================

def validate_master_data() -> dict:

    repository = RuleRepository()

    terms = repository.get_all_terms()
    rules = repository.get_all_rules()

    term_ids = {
        term["term_id"]
        for term in terms
    }

    rule_term_ids = {
        rule["term_id"]
        for rule in rules
    }

    missing_terms = sorted(rule_term_ids - term_ids)
    terms_without_rules = sorted(term_ids - rule_term_ids)

    duplicate_names = defaultdict(list)

    for term in terms:
        duplicate_names[term["term_name"]].append(term["term_id"])

    repeated_names = {
        name: ids
        for name, ids in duplicate_names.items()
        if len(ids) > 1
    }

    enabled_count = sum(
        1 for rule in rules
        if rule.get("enabled", True)
        and not rule.get("unresolved", False)
    )

    disabled_count = sum(
        1 for rule in rules
        if not rule.get("enabled", True)
    )

    unresolved_count = sum(
        1 for rule in rules
        if rule.get("unresolved", False)
    )

    pending_term_count = sum(
        1 for term in terms
        if term.get("validation_status") == "PENDING"
    )

    pending_rule_count = sum(
        1 for rule in rules
        if rule.get("validation_status") == "PENDING"
    )

    return {
        "engine_version": ENGINE_VERSION,
        "term_count": len(terms),
        "rule_count": len(rules),
        "enabled_rule_count": enabled_count,
        "disabled_rule_count": disabled_count,
        "unresolved_rule_count": unresolved_count,
        "pending_term_count": pending_term_count,
        "pending_rule_count": pending_rule_count,
        "missing_terms": missing_terms,
        "terms_without_rules": terms_without_rules,
        "repeated_term_names": repeated_names,
        "valid": (
            not missing_terms
            and not terms_without_rules
        ),
    }


# ============================================================
# 15. BUILT-IN TESTS
# ============================================================

def run_engine_tests() -> dict:

    tests = []
    engine = PartuturanRuleEngine()

    def add_test(
        name: str,
        passed: bool,
        detail: str = "",
    ):
        tests.append({
            "name": name,
            "passed": bool(passed),
            "detail": detail,
        })

    def candidate_ids(result: dict) -> list:
        return sorted({
            candidate["term_id"]
            for pair in result.get("results", [])
            for candidate in pair.get("candidates", [])
        })

    # TEST 1: Term count
    audit = validate_master_data()

    add_test(
        "Master Data PT001-PT044",
        audit["term_count"] == 44,
        str(audit["term_count"]),
    )

    # TEST 2: Repository
    add_test(
        "Repository Validation",
        audit["valid"],
        str(audit["valid"]),
    )

    # TEST 3: Ito
    ito = engine.infer([{
        "fact_id": "TEST-ITO",
        "ego_id": "P001",
        "target_id": "P002",
        "ego_gender": "MALE",
        "target_gender": "FEMALE",
        "relationship_type": "SAME_CLAN_OPPOSITE_GENDER",
        "same_clan": True,
        "generation_distance": 0,
    }])

    add_test(
        "Kode semarga tanpa jalur tidak menghasilkan Ito",
        "PT013" not in candidate_ids(ito),
        str(candidate_ids(ito)),
    )

    # TEST 4: Oppung Doli
    oppung = engine.infer([{
        "fact_id": "TEST-OPPUNG",
        "ego_id": "P001",
        "target_id": "P003",
        "target_gender": "MALE",
        "relationship_type": "GRANDFATHER",
        "generation_distance": 2,
        "path_id": "PATH-OPPUNG",
        "path": {
            "path_id": "PATH-OPPUNG",
            "nodes": [{"id": "P001"}, {"id": "P002"}, {"id": "P003", "gender": "MALE"}],
            "relationship_sequence": ["UP", "UP"],
            "edges": [{"type": "PARENT_OF", "direction": "UP", "from_id": child, "to_id": parent,
                       "start_id": parent, "end_id": child}
                      for child, parent in (("P001", "P002"), ("P002", "P003"))],
        },
    }])

    add_test(
        "PT001 Oppung Doli",
        "PT001" in candidate_ids(oppung),
        str(candidate_ids(oppung)),
    )

    # TEST 5: Angkang Baoa
    def older_brother_fact(fact_id, ego, target):
        father = "TEST-FATHER"
        path_id = "PATH-" + fact_id
        ids = [ego, father, target]
        return {
            "fact_id": fact_id, "ego_id": ego, "target_id": target,
            "ego_gender": "MALE", "target_gender": "MALE", "relationship_type": "OLDER_BROTHER",
            "relative_age": "OLDER", "generation_distance": 0, "path_id": path_id,
            "path": {
                "path_id": path_id, "node_ids": ids, "nodes": [{"id": i, "gender": "MALE"} for i in ids],
                "relationship_sequence": ["UP", "DOWN"],
                "edges": [
                    {"type": "PARENT_OF", "direction": "UP", "from_id": ego, "to_id": father,
                     "start_id": father, "end_id": ego, "properties": {"birthOrder": 2}},
                    {"type": "PARENT_OF", "direction": "DOWN", "from_id": father, "to_id": target,
                     "start_id": father, "end_id": target, "properties": {"birthOrder": 1}},
                ],
            },
        }

    angkang = engine.infer([older_brother_fact("TEST-ANGKANG", "P001", "P004")])

    add_test(
        "PT020 Angkang Baoa",
        "PT020" in candidate_ids(angkang),
        str(candidate_ids(angkang)),
    )

    # TEST 6: PT036/PT037 remain unresolved
    unresolved = [
        rule for rule in RULES
        if rule.get("unresolved")
    ]

    add_test(
        "PT036 and PT037 Unresolved",
        len(unresolved) == 2
        and all(not rule["enabled"] for rule in unresolved),
        str(len(unresolved)),
    )

    # TEST 7: Boolean normalization
    add_test(
        "Boolean Alias Normalization",
        normalize_value("ya", "same_clan") is True
        and normalize_value("tidak", "same_clan") is False,
        "Boolean values",
    )

    # TEST 8: Marital normalization
    add_test(
        "Marital Relation Normalization",
        normalize_value("tidak", "marital_relation") == "NONE",
        "Context-specific NONE",
    )

    # TEST 9: Multifakta same term
    multifakta = engine.infer([older_brother_fact(i, "P010", "P011") for i in ("MF-01", "MF-02")])

    mf_candidates = candidate_ids(multifakta)
    mf_pair = multifakta["results"][0] if multifakta["results"] else {}

    add_test(
        "Multifakta Same Term",
        "PT020" in mf_candidates
        and mf_pair.get("fact_count") == 2,
        str(mf_pair.get("fact_count")),
    )

    # TEST 10: Perspective-specific Paraman / Anak disambiguation.
    perspective = engine.infer([{
        "fact_id": "PERSPECTIVE-01",
        "path_id": "PATH-PERSPECTIVE",
        "path": {
            "path_id": "PATH-PERSPECTIVE",
            "nodes": [{"id": "P020", "gender": "FEMALE"}, {"id": "PARENT"},
                      {"id": "BROTHER", "gender": "MALE"}, {"id": "P021", "gender": "MALE"}],
            "node_ids": ["P020", "PARENT", "BROTHER", "P021"],
            "relationship_sequence": ["UP", "DOWN", "DOWN"],
            "edges": [
                {"type": "PARENT_OF", "direction": "UP", "from_id": "P020", "to_id": "PARENT",
                 "start_id": "PARENT", "end_id": "P020"},
                {"type": "PARENT_OF", "direction": "DOWN", "from_id": "PARENT", "to_id": "BROTHER",
                 "start_id": "PARENT", "end_id": "BROTHER"},
                {"type": "PARENT_OF", "direction": "DOWN", "from_id": "BROTHER", "to_id": "P021",
                 "start_id": "BROTHER", "end_id": "P021"},
            ],
        },
        "ego_id": "P020",
        "target_id": "P021",
        "ego_gender": "FEMALE",
        "target_gender": "MALE",
        "relationship_type": "BROTHER_SON",
        "generation_distance": 1,
    }])
    perspective_pair = perspective["results"][0] if perspective["results"] else {}
    add_test(
        "PT038 vs PT039 Perspective",
        perspective_pair.get("selected_term_id") == "PT039"
        and "PT038" not in candidate_ids(perspective),
        str(candidate_ids(perspective)),
    )

    # TEST 11: Missing fact fields
    incomplete = engine.infer([{
        "fact_id": "INCOMPLETE-01",
        "ego_id": "P030",
        "target_id": "P031",
        "relationship_type": "OLDER_BROTHER",
    }])

    add_test(
        "Incomplete Fact Detection",
        incomplete["status"] == "INCOMPLETE",
        incomplete["status"],
    )

    # TEST 12: Unpaired facts preserved
    unpaired = engine.infer([{
        "fact_id": "UNPAIRED-01",
        "ego_id": "P040",
        "relationship_type": "OLDER_BROTHER",
        "relative_age": "OLDER",
        "generation_distance": 0,
    }])

    add_test(
        "Unpaired Fact Preservation",
        unpaired["summary"]["unpaired_fact_count"] == 1,
        str(unpaired["summary"]["unpaired_fact_count"]),
    )

    # TEST 13: Source normalization
    source_fact = normalize_fact({
        "ego_id": "P050",
        "target_id": "P051",
        "relationship_type": "FATHER",
        "punguan": "Punguan Manurung",
    })

    add_test(
        "Source Normalization",
        source_fact.get("source") == "MANURUNG",
        str(source_fact.get("source")),
    )

    # TEST 14: Public API compatibility
    add_test(
        "Public API Compatibility",
        all(hasattr(engine, method) for method in (
            "infer",
            "get_term",
            "get_all_terms",
            "get_all_rules",
            "get_rules_by_term",
            "get_rules_by_code",
            "get_enabled_rules",
            "validate_repository",
        )),
        "Public methods available",
    )

    # TEST 15: Pending rule handling
    pending_term = create_term(
        "PT_TEST_PENDING",
        "Test Pending",
    )

    pending_term["validation_status"] = "PENDING"

    pending_rule = create_rule(
        "PT_TEST_PENDING-R01",
        "PT_TEST_PENDING",
        "TEST_RELATION",
        generation_distance=0,
    )

    pending_engine = PartuturanRuleEngine(
        terms=TERMS + [pending_term],
        rules=RULES + [pending_rule],
        include_pending=True,
    )

    pending_result = pending_engine.infer([{
        "fact_id": "PENDING-01",
        "ego_id": "P060",
        "target_id": "P061",
        "relationship_type": "TEST_RELATION",
        "generation_distance": 0,
    }])

    pending_pair = (
        pending_result["results"][0]
        if pending_result["results"]
        else {}
    )

    add_test(
        "Pending Term Provisional",
        pending_pair.get("status") == "PROVISIONAL_MATCH",
        str(pending_pair.get("status")),
    )

    # TEST 16: Pending excluded
    pending_excluded_engine = PartuturanRuleEngine(
        terms=TERMS + [pending_term],
        rules=RULES + [pending_rule],
        include_pending=False,
    )

    pending_excluded = pending_excluded_engine.infer([{
        "fact_id": "PENDING-02",
        "ego_id": "P060",
        "target_id": "P061",
        "relationship_type": "TEST_RELATION",
        "generation_distance": 0,
    }])

    add_test(
        "Pending Term Exclusion",
        pending_excluded["status"] == "RULES_NOT_ELIGIBLE",
        str(pending_excluded["status"]),
    )

    # TEST 17: Fact provenance is independent of rule documentation.
    from graph.family_retriever import FamilyRetriever
    source_fact = {
        "path": {
            "node_ids": ["P070", "P071"],
            "nodes": [{"id": "P070"}, {"id": "P071", "gender": "MALE"}],
            "relationship_sequence": ["UP"],
            "edges": [{"type": "PARENT_OF", "direction": "UP", "start_id": "P071",
                       "end_id": "P070", "from_id": "P070", "to_id": "P071"}],
        },
        "ego_id": "P070",
        "target_id": "P071",
        "relationship_type": "FATHER",
        "target_gender": "MALE",
        "lineage": "PATERNAL",
        "marital_relation": "NONE",
        "generation_distance": 1,
        "source": "OUTSIDE_SCOPE",
    }
    path = source_fact["path"]
    path["path_id"] = source_fact["path_id"] = FamilyRetriever.path_identity(path["node_ids"], path["edges"])
    source_fact["fact_id"] = FamilyRetriever.fact_identity("P070", "P071", path["path_id"])
    source_test = engine.infer([source_fact])

    add_test(
        "Fact source provenance",
        source_test["status"] == "MATCH_FOUND" and any(
            hit["rule_id"] == "PT011-R01" and hit["source"] == "OUTSIDE_SCOPE"
            for candidate in source_test["results"][0]["candidates"]
            for hit in candidate["evidence"]
        ),
        str(source_test["status"]),
    )

    # TEST 18: Selected term compatibility
    oppung_pair = (
        oppung["results"][0]
        if oppung["results"]
        else {}
    )

    selected_master_data = oppung_pair.get(
        "selected_term_master_data"
    )

    selected_compatibility = (
        bool(oppung["results"])
        and oppung_pair.get("selected_term") == "PT001"
        and oppung_pair.get("selected_term_id") == "PT001"
        and oppung_pair.get("selected_term_name") == "Oppung Doli"
        and isinstance(
            oppung_pair.get("selected_term_detail"),
            dict,
        )
        and isinstance(selected_master_data, dict)
        and selected_master_data.get("term_id") == "PT001"
    )

    add_test(
        "Selected Term Compatibility",
        selected_compatibility,
        str(selected_compatibility),
    )

    passed = sum(1 for item in tests if item["passed"])
    failed = len(tests) - passed

    return {
        "engine_version": ENGINE_VERSION,
        "total_tests": len(tests),
        "passed": passed,
        "failed": failed,
        "success": failed == 0,
        "tests": tests,
    }


# ============================================================
# 16. DEFAULT ENGINE INSTANCE
# ============================================================

rule_engine = PartuturanRuleEngine()


# ============================================================
# 17. EXECUTION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("=" * 65)
    print("TUTURIN RULE ENGINE")
    print(f"VERSION: {ENGINE_VERSION}")
    print("=" * 65)

    audit_result = validate_master_data()

    print("\nMASTER DATA AUDIT")
    print("-" * 65)

    for key, value in audit_result.items():
        print(f"{key}: {value}")

    test_result = run_engine_tests()

    print("\nENGINE TEST RESULTS")
    print("-" * 65)

    for test in test_result["tests"]:

        status = "PASS" if test["passed"] else "FAIL"

        print(
            f"[{status}] {test['name']} "
            f"| {test['detail']}"
        )

    print("-" * 65)

    print(
        f"TOTAL: {test_result['passed']}/"
        f"{test_result['total_tests']} PASSED"
    )

    print(f"SUCCESS: {test_result['success']}")
