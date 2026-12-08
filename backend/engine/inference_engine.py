
"""
TuturIn - Integration Inference Engine
Version: 4.0.0

Compatible with:
    TuturIn Rule Engine v3.0.1
    RelationshipCodeMapper v3.4.0
    EvidenceAggregator v1.3.0

Responsibilities:
1. Validate RelationshipCodeMapper output.
2. Adapt direct, sibling, family, and genealogical facts.
3. Expand ANCESTOR and DESCENDANT into independent Rule Engine facts.
4. Preserve exact Rule Engine relationship codes.
5. Preserve independent ego-target pairs.
6. Preserve fact, path, and rule provenance.
7. Aggregate evidence without changing Rule Engine decisions.
8. Preserve authoritative statuses and selected terms.
9. Provide integration statistics.
"""

from __future__ import annotations

import logging

from collections import Counter, defaultdict
from copy import deepcopy
from typing import Any, Dict, List, Optional, Tuple

from tuturin_rule_engine import (
    PartuturanRuleEngine,
    ENGINE_NAME,
    ENGINE_VERSION,
)

from domain.ito import ito_path_evidence
from engine.evidence_aggregator import EvidenceAggregator
from config import RULE_ENGINE_CONFIG


VERSION = "4.0.0"
logger = logging.getLogger(__name__)


class InferenceEngine:

    VERSION = "4.0.0"
    ENGINE_NAME = "TuturIn Integration Inference Engine"
    ENGINE_VERSION = "4.0.0"

    # =====================================================
    # MAPPER -> RULE ENGINE RELATIONSHIP REGISTRY
    # =====================================================

    RELATIONSHIP_CODE_MAP = {
        "FATHER": "FATHER",
        "MOTHER": "MOTHER",
        "SON": "SON",
        "DAUGHTER": "DAUGHTER",

        # Aturan yang sudah tersedia di Master Rule Engine.
        "SPOUSE_FATHER": "SPOUSE_FATHER",
        "SPOUSE_MOTHER": "SPOUSE_MOTHER",
        "HUSBAND_SISTER": "HUSBAND_SISTER",
        "HUSBAND_SISTER_SPOUSE": "HUSBAND_SISTER_SPOUSE",
        "WIFE_BROTHER": "WIFE_BROTHER",
        "COUSIN_CHILD": "COUSIN_CHILD",
        "ITO_HUSBAND": "ITO_HUSBAND",
        "WIFE_SISTER": "WIFE_SISTER",
        "WIFE_BROTHER_SON": "WIFE_BROTHER_SON",
        "WIFE_BROTHER_DAUGHTER": "WIFE_BROTHER_DAUGHTER",
        "WIFE_BROTHER_SPOUSE": "WIFE_BROTHER_SPOUSE",
        "SON_WIFE": "SON_WIFE",
        "DAUGHTER_HUSBAND": "DAUGHTER_HUSBAND",
        "BROTHER_DAUGHTER_HUSBAND": "BROTHER_DAUGHTER_HUSBAND",
        "MATERNAL_CLAN_MALE": "MATERNAL_CLAN_MALE",
        "MATERNAL_GRANDMOTHER_BROTHER": "MATERNAL_GRANDMOTHER_BROTHER",
        "WIFE_MOTHER_BROTHER": "WIFE_MOTHER_BROTHER",

        "ITO_KINSHIP": "ITO_KINSHIP",
        "OPPOSITE_GENDER_SIBLING": "SAME_CLAN_OPPOSITE_GENDER",
        "SAME_CLAN_OPPOSITE_GENDER": "SAME_CLAN_OPPOSITE_GENDER",

        "PARALLEL_COUSIN_WIFE": "PARALLEL_COUSIN_WIFE",
        "PARALLEL_COUSIN_HUSBAND": "PARALLEL_COUSIN_HUSBAND",
        "OLDER_SIBLING": "OLDER_SIBLING",
        "YOUNGER_SIBLING": "YOUNGER_SIBLING",
        "OLDER_SISTER": "OLDER_SISTER",
        "YOUNGER_SISTER": "YOUNGER_SISTER",
        "OLDER_BROTHER": "OLDER_BROTHER",
        "YOUNGER_BROTHER": "YOUNGER_BROTHER",

        "PATERNAL_AUNT": "PATERNAL_AUNT",
        "PATERNAL_AUNT_SPOUSE": "PATERNAL_AUNT_SPOUSE",
        "OLDER_PATERNAL_UNCLE": "OLDER_PATERNAL_UNCLE",
        "YOUNGER_PATERNAL_UNCLE": "YOUNGER_PATERNAL_UNCLE",
        "OLDER_PATERNAL_UNCLE_SPOUSE": "OLDER_PATERNAL_UNCLE_SPOUSE",
        "YOUNGER_PATERNAL_UNCLE_SPOUSE": "YOUNGER_PATERNAL_UNCLE_SPOUSE",

        "MATERNAL_UNCLE": "MATERNAL_UNCLE",
        "MATERNAL_UNCLE_SPOUSE": "MATERNAL_UNCLE_SPOUSE",
        "OLDER_MATERNAL_AUNT": "OLDER_MATERNAL_AUNT",
        "YOUNGER_MATERNAL_AUNT": "YOUNGER_MATERNAL_AUNT",
        "OLDER_MATERNAL_AUNT_SPOUSE": "OLDER_MATERNAL_AUNT_SPOUSE",
        "YOUNGER_MATERNAL_AUNT_SPOUSE": "YOUNGER_MATERNAL_AUNT_SPOUSE",

        "MATERNAL_CLAN_MALE_SON": "MATERNAL_CLAN_MALE_SON",
        "MATERNAL_CLAN_MALE_DAUGHTER": "MATERNAL_CLAN_MALE_DAUGHTER",
        "PATERNAL_AUNT_SPOUSE_SON": "PATERNAL_AUNT_SPOUSE_SON",
        "PATERNAL_AUNT_DAUGHTER": "PATERNAL_AUNT_DAUGHTER",

        "OLDER_PATERNAL_UNCLE_CHILD": "OLDER_PATERNAL_UNCLE_CHILD",
        "OLDER_PATERNAL_UNCLE_DAUGHTER": "OLDER_PATERNAL_UNCLE_DAUGHTER",
        "OLDER_PATERNAL_UNCLE_SON": "OLDER_PATERNAL_UNCLE_SON",
        "YOUNGER_PATERNAL_UNCLE_CHILD": "YOUNGER_PATERNAL_UNCLE_CHILD",
        "YOUNGER_PATERNAL_UNCLE_DAUGHTER": "YOUNGER_PATERNAL_UNCLE_DAUGHTER",
        "YOUNGER_PATERNAL_UNCLE_SON": "YOUNGER_PATERNAL_UNCLE_SON",

        "OLDER_MATERNAL_AUNT_CHILD": "OLDER_MATERNAL_AUNT_CHILD",
        "OLDER_MATERNAL_AUNT_DAUGHTER": "OLDER_MATERNAL_AUNT_DAUGHTER",
        "OLDER_MATERNAL_AUNT_SON": "OLDER_MATERNAL_AUNT_SON",
        "YOUNGER_MATERNAL_AUNT_CHILD": "YOUNGER_MATERNAL_AUNT_CHILD",
        "YOUNGER_MATERNAL_AUNT_DAUGHTER": "YOUNGER_MATERNAL_AUNT_DAUGHTER",
        "YOUNGER_MATERNAL_AUNT_SON": "YOUNGER_MATERNAL_AUNT_SON",

        "BROTHER_DAUGHTER": "BROTHER_DAUGHTER",
        "BROTHER_SON": "BROTHER_SON",
        "SISTER_DAUGHTER": "SISTER_DAUGHTER",
        "SISTER_SON": "SISTER_SON",

        "GRANDFATHER": "GRANDFATHER",
        "GRANDMOTHER": "GRANDMOTHER",
        "PATERNAL_GRANDPARENT": "PATERNAL_GRANDPARENT",
        "MATERNAL_GRANDPARENT": "MATERNAL_GRANDPARENT",

        "GRANDCHILD": "GRANDCHILD",
        "GRANDSON": "GRANDSON",
        "GRANDDAUGHTER": "GRANDDAUGHTER",
    }

    SUPPORTED_MAPPER_CODES = set(RELATIONSHIP_CODE_MAP)

    PARENT_CODES = {"FATHER", "MOTHER"}
    CHILD_CODES = {"SON", "DAUGHTER"}

    SIBLING_CODES = {
        "OPPOSITE_GENDER_SIBLING",
        "SAME_CLAN_OPPOSITE_GENDER",
        "OLDER_SIBLING",
        "YOUNGER_SIBLING",
        "OLDER_SISTER",
        "YOUNGER_SISTER",
        "OLDER_BROTHER",
        "YOUNGER_BROTHER",
    }

    PARENT_SIBLING_CODES = {
        "PATERNAL_AUNT",
        "PATERNAL_AUNT_SPOUSE",
        "OLDER_PATERNAL_UNCLE",
        "YOUNGER_PATERNAL_UNCLE",
        "OLDER_PATERNAL_UNCLE_SPOUSE",
        "YOUNGER_PATERNAL_UNCLE_SPOUSE",
        "MATERNAL_UNCLE",
        "MATERNAL_UNCLE_SPOUSE",
        "OLDER_MATERNAL_AUNT",
        "YOUNGER_MATERNAL_AUNT",
        "OLDER_MATERNAL_AUNT_SPOUSE",
        "YOUNGER_MATERNAL_AUNT_SPOUSE",
    }

    PARENT_SIBLING_CHILD_CODES = {
        "PARALLEL_COUSIN_HUSBAND",
        "PARALLEL_COUSIN_WIFE",
        "MATERNAL_CLAN_MALE_SON",
        "MATERNAL_CLAN_MALE_DAUGHTER",
        "PATERNAL_AUNT_SPOUSE_SON",
        "PATERNAL_AUNT_DAUGHTER",
        "OLDER_PATERNAL_UNCLE_CHILD",
        "OLDER_PATERNAL_UNCLE_DAUGHTER",
        "OLDER_PATERNAL_UNCLE_SON",
        "YOUNGER_PATERNAL_UNCLE_CHILD",
        "YOUNGER_PATERNAL_UNCLE_DAUGHTER",
        "YOUNGER_PATERNAL_UNCLE_SON",
        "OLDER_MATERNAL_AUNT_CHILD",
        "OLDER_MATERNAL_AUNT_DAUGHTER",
        "OLDER_MATERNAL_AUNT_SON",
        "YOUNGER_MATERNAL_AUNT_CHILD",
        "YOUNGER_MATERNAL_AUNT_DAUGHTER",
        "YOUNGER_MATERNAL_AUNT_SON",
    }

    SIBLING_CHILD_CODES = {
        "BROTHER_DAUGHTER",
        "BROTHER_SON",
        "SISTER_DAUGHTER",
        "SISTER_SON",
    }

    ANCESTOR_CODES = {
        "GRANDFATHER",
        "GRANDMOTHER",
        "PATERNAL_GRANDPARENT",
        "MATERNAL_GRANDPARENT",
    }

    DESCENDANT_CODES = {
        "GRANDCHILD",
        "GRANDSON",
        "GRANDDAUGHTER",
    }

    OLDER_CODES = {
        "OLDER_SIBLING",
        "OLDER_SISTER",
        "OLDER_BROTHER",
    }

    YOUNGER_CODES = {
        "YOUNGER_SIBLING",
        "YOUNGER_SISTER",
        "YOUNGER_BROTHER",
    }

    EXECUTED_STATUSES = {
        "MATCH_FOUND",
        "PROVISIONAL_MATCH",
        "AMBIGUOUS",
        "INCOMPLETE",
        "NO_MATCH",
        "RULES_NOT_ELIGIBLE",
        "INVALID_INPUT",
    }

    AUTHORITATIVE_FIELDS = {
        "engine",
        "version",
        "engine_version",
        "status",
        "configuration",
        "summary",
        "input_fact_count",
        "valid_fact_count",
        "invalid_fact_count",
        "pair_count",
        "status_counts",
        "results",
        "invalid_facts",
        "unpaired_facts",
        "validation_warnings",
    }

    PAIR_AUTHORITATIVE_FIELDS = {
        "ego_id",
        "target_id",
        "status",
        "selected_term",
        "selected_term_id",
        "selected_term_name",
        "selected_term_detail",
        "selected_term_master_data",
        "candidate_count",
        "alternative_terms",
        "alternative_term_ids",
        "fact_count",
        "incomplete",
        "unresolved",
        "ineligible",
        "conflicts",
        "facts",
    }

    CANDIDATE_AUTHORITATIVE_FIELDS = {
        "term_id",
        "term_name",
        "aliases",
        "description",
        "validation_status",
        "status",
    }

    PROVENANCE_FIELDS = (
        "fact_ids",
        "path_ids",
        "rule_ids",
    )

    # =====================================================
    # INITIALIZATION
    # =====================================================

    def __init__(
        self,
        master_engine: Optional[PartuturanRuleEngine] = None,
        evidence_aggregator: Optional[EvidenceAggregator] = None,
        include_pending: Optional[bool] = None,
        include_unresolved: bool = False,
        strict_aggregation: bool = False,
    ):

        self.include_pending = (
            RULE_ENGINE_CONFIG.include_pending_rules
            if include_pending is None else bool(include_pending)
        )
        self.include_unresolved = bool(include_unresolved)
        self.strict_aggregation = bool(strict_aggregation)

        self.master_engine = (
            master_engine
            if master_engine is not None
            else PartuturanRuleEngine(
                include_pending=self.include_pending,
                include_unresolved=self.include_unresolved,
            )
        )

        self.evidence_aggregator = (
            evidence_aggregator
            if evidence_aggregator is not None
            else EvidenceAggregator()
        )

        self._validate_dependencies()

        self.master_engine_name = (
            getattr(self.master_engine, "ENGINE_NAME", None)
            or getattr(self.master_engine, "engine_name", None)
            or ENGINE_NAME
        )

        self.master_engine_version = (
            getattr(self.master_engine, "ENGINE_VERSION", None)
            or getattr(self.master_engine, "engine_version", None)
            or ENGINE_VERSION
        )

        repository_validator = getattr(
            self.master_engine,
            "validate_repository",
            None,
        )

        if callable(repository_validator):
            if repository_validator() is not True:
                raise RuntimeError(
                    "Rule Engine v3 repository tidak valid."
                )

        self._validate_relationship_registry()

        logger.info(
            "%s v%s initialized with %s v%s.",
            self.ENGINE_NAME,
            self.ENGINE_VERSION,
            self.master_engine_name,
            self.master_engine_version,
        )

    def _validate_dependencies(self):

        if not callable(getattr(self.master_engine, "infer", None)):
            raise TypeError(
                "PartuturanRuleEngine harus memiliki infer()."
            )

        if not callable(
            getattr(self.evidence_aggregator, "aggregate", None)
        ):
            raise TypeError(
                "EvidenceAggregator harus memiliki aggregate()."
            )

    def _validate_relationship_registry(self):

        if not self.RELATIONSHIP_CODE_MAP:
            raise RuntimeError("Relationship registry kosong.")

        from tuturin_rule_engine import RULES
        active_rule_codes = {
            rule["relationship_type"] for rule in RULES
            if rule.get("enabled", True) and not rule.get("unresolved", False)
        }
        missing = active_rule_codes - set(self.RELATIONSHIP_CODE_MAP.values())
        if missing:
            raise RuntimeError(
                "Kode Rule Engine belum terdaftar di InferenceEngine: "
                + ", ".join(sorted(missing))
            )

        for mapper_code, rule_code in self.RELATIONSHIP_CODE_MAP.items():
            if not isinstance(mapper_code, str) or not mapper_code:
                raise RuntimeError(
                    "Mapper relationship code tidak valid."
                )

            if not isinstance(rule_code, str) or not rule_code:
                raise RuntimeError(
                    f"Rule relationship code tidak valid: {mapper_code}"
                )

    # =====================================================
    # IDENTIFIER UTILITIES
    # =====================================================

    @staticmethod
    def _normalize_identifier(value: Any) -> Optional[str]:

        if not isinstance(value, str):
            return None

        value = value.strip()
        return value or None

    @classmethod
    def _normalize_identifier_list(cls, value: Any) -> List[str]:

        if value is None:
            return []

        if isinstance(value, str):
            values = [value]
        elif isinstance(value, (list, tuple, set)):
            values = list(value)
        else:
            return []

        result = []
        seen = set()

        for item in values:
            normalized = cls._normalize_identifier(item)

            if normalized is None or normalized in seen:
                continue

            seen.add(normalized)
            result.append(normalized)

        return result

    @classmethod
    def _merge_identifier_lists(cls, first: Any, second: Any) -> List[str]:

        return cls._normalize_identifier_list(
            cls._normalize_identifier_list(first)
            + cls._normalize_identifier_list(second)
        )

    @staticmethod
    def _pair_key(
        ego_id: Any,
        target_id: Any,
    ) -> Optional[Tuple[str, str]]:

        if not isinstance(ego_id, str):
            return None

        if not isinstance(target_id, str):
            return None

        ego_id = ego_id.strip()
        target_id = target_id.strip()

        if not ego_id or not target_id:
            return None

        return ego_id, target_id

    @classmethod
    def _count_pairs(cls, facts: List[Dict[str, Any]]) -> int:

        pairs = set()

        for fact in facts:
            if not isinstance(fact, dict):
                continue

            pair = cls._pair_key(
                fact.get("ego_id"),
                fact.get("target_id"),
            )

            if pair is not None:
                pairs.add(pair)

        return len(pairs)

    @classmethod
    def _count_filtered_pairs(
        cls,
        facts: List[Dict[str, Any]],
        ego_id: Optional[str],
        target_id: Optional[str],
    ) -> int:

        pairs = set()

        for fact in facts:
            if not isinstance(fact, dict):
                continue

            pair = cls._pair_key(
                fact.get("ego_id"),
                fact.get("target_id"),
            )

            if pair is None:
                continue

            if ego_id is not None and pair[0] != ego_id:
                continue

            if target_id is not None and pair[1] != target_id:
                continue

            pairs.add(pair)

        return len(pairs)

    # =====================================================
    # INPUT VALIDATION
    # =====================================================

    @classmethod
    def _validate_mapping_result(
        cls,
        mapping_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not isinstance(mapping_result, dict):
            raise TypeError(
                "mapping_result harus berupa dictionary."
            )

        if mapping_result.get("success") is False:
            raise ValueError(
                mapping_result.get(
                    "message",
                    "RelationshipCodeMapper gagal.",
                )
            )

        facts = mapping_result.get("facts")

        if not isinstance(facts, list):
            raise ValueError(
                "mapping_result harus memiliki facts berupa list."
            )

        seen_fact_ids = set()

        for index, fact in enumerate(facts):
            if not isinstance(fact, dict):
                raise ValueError(
                    f"Fakta indeks {index} bukan dictionary."
                )

            fact_id = cls._normalize_identifier(
                fact.get("fact_id")
            )

            if fact_id is None:
                raise ValueError(
                    f"Fakta indeks {index} tidak memiliki fact_id valid."
                )

            if fact_id in seen_fact_ids:
                raise ValueError(
                    f"Duplikasi fact_id: {fact_id}"
                )

            seen_fact_ids.add(fact_id)

        return mapping_result

    @staticmethod
    def _validate_optional_filter(
        value: Optional[str],
        field_name: str,
    ) -> Optional[str]:

        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError(
                f"{field_name} harus string atau None."
            )

        value = value.strip()

        if not value:
            raise ValueError(
                f"{field_name} tidak boleh kosong."
            )

        return value

    # =====================================================
    # FACT VALUE EXTRACTION
    # =====================================================

    @staticmethod
    def _get_fact_value(
        fact: Dict[str, Any],
        field: str,
        default: Any = None,
    ) -> Any:

        if field in fact and fact[field] is not None:
            return fact[field]

        mapping = fact.get("mapping")

        if isinstance(mapping, dict):
            if field in mapping and mapping[field] is not None:
                return mapping[field]

        mapping_basis = fact.get("mapping_basis")

        if isinstance(mapping_basis, dict):
            if (
                field in mapping_basis
                and mapping_basis[field] is not None
            ):
                return mapping_basis[field]

        return default

    @classmethod
    def _get_lineage(cls, fact: Dict[str, Any]) -> Any:

        value = cls._get_fact_value(fact, "lineage")

        if value is None:
            value = cls._get_fact_value(fact, "family_side")

        return value

    @classmethod
    def _get_candidate_codes(
        cls,
        fact: Dict[str, Any],
    ) -> List[str]:

        value = cls._get_fact_value(
            fact,
            "candidate_relationship_codes",
        )

        if value is None:
            value = cls._get_fact_value(
                fact,
                "candidate_codes",
            )

        candidates = cls._normalize_identifier_list(value)

        return [
            code.strip().upper()
            for code in candidates
            if isinstance(code, str) and code.strip()
        ]

    # =====================================================
    # RELATIONSHIP CODE ADAPTATION
    # =====================================================

    @staticmethod
    def _resolve_relative_age(mapper_code: str) -> Optional[str]:

        if mapper_code in InferenceEngine.OLDER_CODES:
            return "OLDER"

        if mapper_code in InferenceEngine.YOUNGER_CODES:
            return "YOUNGER"

        return None

    @classmethod
    def _resolve_rule_relationship(
        cls,
        mapper_code: str,
    ) -> Optional[str]:

        return cls.RELATIONSHIP_CODE_MAP.get(mapper_code)

    @classmethod
    def _resolve_relationship_category(
        cls,
        mapper_code: str,
    ) -> str:

        if mapper_code in cls.PARENT_CODES:
            return "PARENT"
        if mapper_code in cls.CHILD_CODES:
            return "CHILD"

        if mapper_code in cls.SIBLING_CODES:
            return "SIBLING"

        if mapper_code in cls.PARENT_SIBLING_CODES:
            return "PARENT_SIBLING"

        if mapper_code in cls.PARENT_SIBLING_CHILD_CODES:
            return "PARENT_SIBLING_CHILD"

        if mapper_code in cls.SIBLING_CHILD_CODES:
            return "SIBLING_CHILD"

        if mapper_code in cls.ANCESTOR_CODES:
            return "ANCESTOR"

        if mapper_code in cls.DESCENDANT_CODES:
            return "DESCENDANT"

        # Direct codes already registered in master RULES are valid
        # but do not fit the structural generation category families.
        # Their generation distance comes from the graph path and
        # remains checked against the matching rule conditions.
        if mapper_code in cls.SUPPORTED_MAPPER_CODES:
            return "DIRECT_RULE"

        return "UNCLASSIFIED"

    # =====================================================
    # PROVENANCE EXTRACTION
    # =====================================================

    @classmethod
    def _extract_fact_path(
        cls,
        fact: Dict[str, Any],
    ) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:

        path = fact.get("path")

        if not isinstance(path, dict):
            path = None
        else:
            path = deepcopy(path)

        path_id = cls._normalize_identifier(
            fact.get("path_id")
        )

        if path_id is None and path is not None:
            path_id = cls._normalize_identifier(
                path.get("path_id")
            )

        if path is not None and path_id is not None:
            path.setdefault("path_id", path_id)

        return path_id, path

    @classmethod
    def _build_source_provenance(
        cls,
        fact: Dict[str, Any],
        fact_id: str,
        path_id: Optional[str],
        path: Optional[Dict[str, Any]],
        mapper_code: str,
        rule_relationship: str,
    ) -> Dict[str, Any]:

        mapping = fact.get("mapping")

        if not isinstance(mapping, dict):
            mapping = {}

        mapping_basis = (
            fact.get("mapping_basis")
            or mapping.get("mapping_basis")
        )

        source_mapper_code = (
            fact.get("source_mapper_relationship_code")
            or mapper_code
        )

        return {
            "fact_id": fact_id,
            "source_fact_id": (
                fact.get("source_fact_id")
                or fact_id
            ),
            "path_id": path_id,
            "path": deepcopy(path),
            "mapper_relationship_code": source_mapper_code,
            "candidate_relationship_code": mapper_code,
            "rule_relationship_type": rule_relationship,
            "relationship_category": (
                cls._resolve_relationship_category(mapper_code)
            ),
            "mapping_basis": deepcopy(mapping),
            "source_relationship_type": (
                fact.get("source_relationship_type")
                or fact.get("relationship_type")
                or fact.get("relationship_type_code")
            ),
            "source": fact.get(
                "source",
                fact.get("punguan"),
            ),
        }

    # =====================================================
    # PARENT FACT VALIDATION
    # =====================================================

    @staticmethod
    def _validate_parent_attributes(
        mapper_code: str,
        target_gender: Any,
        lineage: Any,
        marital_relation: Any,
    ) -> Optional[str]:

        expected_gender = {
            "FATHER": "MALE",
            "MOTHER": "FEMALE",
        }.get(mapper_code)

        expected_lineage = {
            "FATHER": "PATERNAL",
            "MOTHER": "MATERNAL",
        }.get(mapper_code)

        if expected_gender is None or expected_lineage is None:
            return "INVALID_PARENT_RELATIONSHIP_CODE"

        if not isinstance(target_gender, str):
            return "PARENT_REQUIRES_TARGET_GENDER"

        if target_gender.strip().upper() != expected_gender:
            return "PARENT_GENDER_MISMATCH"

        if not isinstance(lineage, str):
            return "PARENT_REQUIRES_LINEAGE"

        if lineage.strip().upper() != expected_lineage:
            return "PARENT_LINEAGE_MISMATCH"

        if not isinstance(marital_relation, str):
            return "PARENT_REQUIRES_MARITAL_RELATION"

        if marital_relation.strip().upper() != "NONE":
            return "PARENT_MARITAL_RELATION_MUST_BE_NONE"

        return None

    # =====================================================
    # GENEALOGICAL FACT VALIDATION
    # =====================================================

    @staticmethod
    def _validate_generational_candidate(
        mapper_code: str,
        target_gender: Any,
        lineage: Any,
        generation_distance: Any,
    ) -> Optional[str]:

        if isinstance(generation_distance, bool):
            return "INVALID_GENEALOGICAL_GENERATION_DISTANCE"

        try:
            distance = int(generation_distance)
        except (TypeError, ValueError):
            return "GENEALOGICAL_FACT_REQUIRES_GENERATION_DISTANCE"

        if distance != 2:
            return "INVALID_GENEALOGICAL_GENERATION_DISTANCE"

        normalized_gender = (
            target_gender.strip().upper()
            if isinstance(target_gender, str)
            else None
        )

        normalized_lineage = (
            lineage.strip().upper()
            if isinstance(lineage, str)
            else None
        )

        gender_requirements = {
            "GRANDFATHER": "MALE",
            "GRANDMOTHER": "FEMALE",
            "GRANDSON": "MALE",
            "GRANDDAUGHTER": "FEMALE",
        }

        if mapper_code in gender_requirements:
            if normalized_gender is None:
                return "GENEALOGICAL_FACT_REQUIRES_TARGET_GENDER"

            if normalized_gender != gender_requirements[mapper_code]:
                return "GENEALOGICAL_TARGET_GENDER_MISMATCH"

        lineage_requirements = {
            "PATERNAL_GRANDPARENT": "PATERNAL",
            "MATERNAL_GRANDPARENT": "MATERNAL",
        }

        if mapper_code in lineage_requirements:
            if normalized_lineage is None:
                return "GRANDPARENT_REQUIRES_LINEAGE"

            if normalized_lineage != lineage_requirements[mapper_code]:
                return "GRANDPARENT_LINEAGE_MISMATCH"

        # Keturunan tidak mensyaratkan label garis ayah/ibu.
        # Kedua kategori tersebut hanya digunakan untuk sisi leluhur.
        return None

    # =====================================================
    # SINGLE FACT ADAPTATION
    # =====================================================

    def _adapt_fact(
        self,
        fact: Dict[str, Any],
    ) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:

        mapping_status = self._get_fact_value(
            fact,
            "mapping_status",
        )

        if mapping_status != "MAPPED":
            return None, "MAPPING_STATUS_NOT_MAPPED"

        mapper_code = self._get_fact_value(
            fact,
            "mapped_relationship_code",
        )

        if not isinstance(mapper_code, str):
            return None, "MISSING_MAPPED_RELATIONSHIP_CODE"

        mapper_code = mapper_code.strip().upper()

        if mapper_code not in self.SUPPORTED_MAPPER_CODES:
            return None, "UNSUPPORTED_RELATIONSHIP_CODE"

        rule_relationship = self._resolve_rule_relationship(
            mapper_code
        )

        if rule_relationship is None:
            return None, "RULE_RELATIONSHIP_NOT_REGISTERED"

        pair = self._pair_key(
            fact.get("ego_id"),
            fact.get("target_id"),
        )

        if pair is None:
            return None, "INVALID_EGO_TARGET_ID"

        ego_id, target_id = pair

        if ego_id == target_id:
            return None, "EGO_AND_TARGET_ARE_IDENTICAL"

        relationship_category = (
            self._resolve_relationship_category(mapper_code)
        )

        if mapper_code == "ITO_KINSHIP":
            proof = ito_path_evidence(fact)
            if proof is None:
                return None, "ITO_REQUIRES_VERIFIED_PATH"
            relationship_category = "PARENT_SIBLING_CHILD" if "parent_sibling_id" in proof else "SIBLING"

        if relationship_category == "UNCLASSIFIED":
            return None, "UNCLASSIFIED_RELATIONSHIP"

        ego_gender = self._get_fact_value(fact, "ego_gender")
        target_gender = self._get_fact_value(fact, "target_gender")
        same_clan = self._get_fact_value(fact, "same_clan")

        opposite_gender_codes = {
            "OPPOSITE_GENDER_SIBLING",
            "SAME_CLAN_OPPOSITE_GENDER",
        }

        if mapper_code in opposite_gender_codes:

            if not ego_gender or not target_gender:
                return None, (
                    "OPPOSITE_GENDER_SIBLING_REQUIRES_GENDER"
                )

            normalized_ego_gender = str(ego_gender).strip().upper()
            normalized_target_gender = str(target_gender).strip().upper()

            if normalized_ego_gender not in {"MALE", "FEMALE"}:
                return None, "INVALID_EGO_GENDER"

            if normalized_target_gender not in {"MALE", "FEMALE"}:
                return None, "INVALID_TARGET_GENDER"

            if normalized_ego_gender == normalized_target_gender:
                return None, (
                    "OPPOSITE_GENDER_SIBLING_GENDER_CONFLICT"
                )

        lineage = self._get_lineage(fact)

        marital_relation = self._get_fact_value(
            fact,
            "marital_relation",
        )

        if relationship_category == "PARENT":

            error = self._validate_parent_attributes(
                mapper_code=mapper_code,
                target_gender=target_gender,
                lineage=lineage,
                marital_relation=marital_relation,
            )

            if error is not None:
                return None, error

        if relationship_category == "SIBLING":
            relative_age = self._resolve_relative_age(mapper_code)
        else:
            relative_age = self._get_fact_value(
                fact,
                "relative_age",
            )

        relative_age_to_parent = self._get_fact_value(
            fact,
            "relative_age_to_parent",
        )

        generation_distance = self._get_fact_value(
            fact,
            "generation_distance",
        )

        logger.info(
            "[GENERATION DISTANCE] fact_id=%s | mapper_code=%s "
            "| category=%s | value=%r",
            fact.get("fact_id"),
            mapper_code,
            relationship_category,
            generation_distance,
        )

        if relationship_category in {"ANCESTOR", "DESCENDANT"}:

            error = self._validate_generational_candidate(
                mapper_code=mapper_code,
                target_gender=target_gender,
                lineage=lineage,
                generation_distance=generation_distance,
            )

            if error is not None:
                return None, error

            generation_distance = 2

        elif relationship_category in {
            "PARENT",
            "PARENT_SIBLING",
        }:

            if generation_distance is not None:

                if isinstance(generation_distance, bool):
                    return None, "INVALID_GENERATION_DISTANCE"

                try:
                    generation_distance = int(generation_distance)
                except (TypeError, ValueError):
                    return None, "INVALID_GENERATION_DISTANCE"

                if generation_distance != 1:
                    return None, "INVALID_PARENT_GENERATION_DISTANCE"

            generation_distance = 1

        elif relationship_category in {"CHILD", "SIBLING_CHILD"}:
            if generation_distance is not None:
                if isinstance(generation_distance, bool):
                    return None, "INVALID_GENERATION_DISTANCE"
                try:
                    generation_distance = int(generation_distance)
                except (TypeError, ValueError):
                    return None, "INVALID_GENERATION_DISTANCE"
                if generation_distance != 1:
                    return None, "INVALID_CHILD_GENERATION_DISTANCE"
            generation_distance = 1

        elif relationship_category in {
            "SIBLING",
            "PARENT_SIBLING_CHILD",
        }:

            if generation_distance is not None:

                if isinstance(generation_distance, bool):
                    return None, "INVALID_GENERATION_DISTANCE"

                try:
                    generation_distance = int(generation_distance)
                except (TypeError, ValueError):
                    return None, "INVALID_GENERATION_DISTANCE"

                if generation_distance != 0:
                    return None, "INVALID_SAME_GENERATION_DISTANCE"

            generation_distance = 0

        else:

            if generation_distance is None:
                generation_distance = 0

            if isinstance(generation_distance, bool):
                return None, "INVALID_GENERATION_DISTANCE"

            try:
                generation_distance = int(generation_distance)
            except (TypeError, ValueError):
                return None, "INVALID_GENERATION_DISTANCE"

            if generation_distance < 0:
                return None, "INVALID_GENERATION_DISTANCE"

        fact_id = self._normalize_identifier(
            fact.get("fact_id")
        )

        if fact_id is None:
            return None, "INVALID_FACT_ID"

        path_id, path = self._extract_fact_path(fact)

        source = fact.get(
            "source",
            fact.get("punguan"),
        )

        source_fact_id = (
            fact.get("source_fact_id")
            or fact_id
        )

        source_mapper_code = (
            fact.get("source_mapper_relationship_code")
            or mapper_code
        )

        adapted_fact = {
            "fact_id": fact_id,
            "ego_id": ego_id,
            "target_id": target_id,
            "relationship_type": rule_relationship,
            "generation_distance": generation_distance,
            "source_fact_id": source_fact_id,
        }

        optional_fields = {
            "ego_gender": ego_gender,
            "target_gender": target_gender,
            "same_clan": same_clan,
            "ego_clan": self._get_fact_value(fact, "ego_clan"),
            "target_clan": self._get_fact_value(fact, "target_clan"),
            "lineage": lineage,
            "marital_relation": marital_relation,
            "relative_age": relative_age,
            "relative_age_to_parent": relative_age_to_parent,
        }

        for field, value in optional_fields.items():
            if value is not None:
                adapted_fact[field] = deepcopy(value)

        if mapper_code == "COUSIN_CHILD":
            for field in ("cousin_marriages", "cousin_parent_paths"):
                adapted_fact[field] = deepcopy(fact.get(field, []))

        if mapper_code == "PATERNAL_AUNT_SPOUSE_SON":
            for field in ("parent_sibling_spouse_id", "supporting_family_paths"):
                adapted_fact[field] = deepcopy(fact.get(field))

        if source is not None:
            adapted_fact["source"] = deepcopy(source)

        if path_id is not None:
            adapted_fact["path_id"] = path_id

        if path is not None:
            adapted_fact["path"] = deepcopy(path)

        adapted_fact["mapping_status"] = mapping_status
        adapted_fact["mapper_relationship_code"] = source_mapper_code
        adapted_fact["candidate_relationship_code"] = mapper_code
        adapted_fact["relationship_category"] = relationship_category

        adapted_fact["source_provenance"] = (
            self._build_source_provenance(
                fact=fact,
                fact_id=fact_id,
                path_id=path_id,
                path=path,
                mapper_code=mapper_code,
                rule_relationship=rule_relationship,
            )
        )

        return adapted_fact, None

    # =====================================================
    # STRUCTURAL CODE RESOLUTION
    # =====================================================

    @classmethod
    def _resolve_structural_code(
        cls,
        fact: Dict[str, Any],
    ) -> Optional[str]:
        """
        Membaca kode struktural dari format Mapper v3.4.0.

        Prioritas:
        1. relationship_type_code
        2. relationship_type
        3. mapped_relationship_code

        Ini memperbaiki ketidaksesuaian format Mapper v3.4.0
        dengan adapter Integration Inference Engine.
        """

        fields = (
            "relationship_type_code",
            "relationship_type",
            "mapped_relationship_code",
        )

        for field in fields:
            value = cls._get_fact_value(fact, field)

            if isinstance(value, str):
                value = value.strip().upper()

                if value in {"ANCESTOR", "DESCENDANT"}:
                    return value

        return None

    # =====================================================
    # MULTI-CANDIDATE FACT EXPANSION
    # =====================================================

    @classmethod
    def _build_candidate_fact(
        cls,
        source_fact: Dict[str, Any],
        candidate_code: str,
        index: int,
    ) -> Dict[str, Any]:

        source_fact_id = cls._normalize_identifier(
            source_fact.get("fact_id")
        )

        if source_fact_id is None:
            raise ValueError(
                "Source fact tidak memiliki fact_id valid."
            )

        candidate_fact = deepcopy(source_fact)

        candidate_fact["source_fact_id"] = source_fact_id

        candidate_fact["source_relationship_type"] = (
            source_fact.get("relationship_type")
            or source_fact.get("relationship_type_code")
        )

        candidate_fact["source_mapper_relationship_code"] = (
            cls._resolve_structural_code(source_fact)
        )

        candidate_fact["mapped_relationship_code"] = candidate_code
        candidate_fact["mapping_status"] = "MAPPED"

        candidate_fact["fact_id"] = (
            f"{source_fact_id}::CANDIDATE::{candidate_code}"
        )

        candidate_fact["candidate_index"] = index

        return candidate_fact

    def _expand_and_adapt_fact(
        self,
        fact: Dict[str, Any],
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:

        structural_code = self._resolve_structural_code(fact)

        # Fakta non-struktural tetap menggunakan alur lama.
        if (structural_code not in {"ANCESTOR", "DESCENDANT"} or
            (structural_code == "DESCENDANT" and
             self._get_fact_value(fact, "mapped_relationship_code") in self.CHILD_CODES)):

            adapted, reason = self._adapt_fact(fact)

            if adapted is not None:
                return [adapted], []

            return [], [{
                "fact_id": fact.get("fact_id"),
                "candidate_relationship_code": None,
                "reason": reason or "FACT_ADAPTATION_FAILED",
            }]

        if self._get_fact_value(fact, "mapping_status") != "MAPPED":
            return [], [{
                "fact_id": fact.get("fact_id"),
                "candidate_relationship_code": None,
                "reason": "MAPPING_STATUS_NOT_MAPPED",
            }]

        candidates = self._get_candidate_codes(fact)

        if not candidates:
            return [], [{
                "fact_id": fact.get("fact_id"),
                "candidate_relationship_code": None,
                "reason": "MISSING_CANDIDATE_RELATIONSHIP_CODES",
            }]

        expected_candidates = (
            self.ANCESTOR_CODES
            if structural_code == "ANCESTOR"
            else self.DESCENDANT_CODES
        )

        adapted_facts = []
        rejected_candidates = []
        seen_candidates = set()

        for index, candidate_code in enumerate(candidates):

            if candidate_code in seen_candidates:
                continue

            seen_candidates.add(candidate_code)

            if candidate_code not in expected_candidates:
                rejected_candidates.append({
                    "fact_id": fact.get("fact_id"),
                    "candidate_relationship_code": candidate_code,
                    "reason": "CANDIDATE_NOT_VALID_FOR_STRUCTURAL_TYPE",
                })
                continue

            if candidate_code not in self.SUPPORTED_MAPPER_CODES:
                rejected_candidates.append({
                    "fact_id": fact.get("fact_id"),
                    "candidate_relationship_code": candidate_code,
                    "reason": "UNSUPPORTED_CANDIDATE_CODE",
                })
                continue

            candidate_fact = self._build_candidate_fact(
                source_fact=fact,
                candidate_code=candidate_code,
                index=index,
            )

            adapted, reason = self._adapt_fact(candidate_fact)

            if adapted is not None:
                adapted_facts.append(adapted)
            else:
                rejected_candidates.append({
                    "fact_id": fact.get("fact_id"),
                    "candidate_relationship_code": candidate_code,
                    "reason": reason or "CANDIDATE_ADAPTATION_FAILED",
                })

        return adapted_facts, rejected_candidates

    # =====================================================
    # MULTI-FACT ADAPTATION
    # =====================================================

    def adapt_facts(
        self,
        mapping_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        mapping_result = self._validate_mapping_result(
            mapping_result
        )

        source_facts = mapping_result["facts"]

        adapted_facts = []
        rejected_facts = []

        for index, fact in enumerate(source_facts):

            adapted, rejected = self._expand_and_adapt_fact(fact)

            adapted_facts.extend(adapted)

            if rejected:
                rejected_facts.append({
                    "index": index,
                    "fact_id": fact.get("fact_id"),
                    "ego_id": fact.get("ego_id"),
                    "target_id": fact.get("target_id"),
                    "rejected_candidates": rejected,
                    "source_fact": deepcopy(fact),
                })

        adapted_ids = [
            fact.get("fact_id")
            for fact in adapted_facts
        ]

        if len(adapted_ids) != len(set(adapted_ids)):
            raise ValueError(
                "Duplikasi fact_id ditemukan setelah ekspansi kandidat."
            )

        category_counts = Counter(
            fact["relationship_category"]
            for fact in adapted_facts
        )

        candidate_expansion_count = sum(
            1
            for fact in adapted_facts
            if fact.get("source_fact_id") != fact.get("fact_id")
        )

        status = (
            "ADAPTED"
            if adapted_facts
            else "NO_MAPPABLE_FACTS"
        )

        return {
            "success": bool(adapted_facts),
            "status": status,
            "facts": adapted_facts,
            "rejected_facts": rejected_facts,

            "summary": {
                "input_fact_count": len(source_facts),
                "adapted_fact_count": len(adapted_facts),
                "rejected_fact_count": len(rejected_facts),
                "candidate_expansion_count": candidate_expansion_count,
                "input_pair_count": self._count_pairs(source_facts),
                "adapted_pair_count": self._count_pairs(adapted_facts),
                "relationship_category_counts": dict(category_counts),
            },

            "provenance": {
                "source": "RelationshipCodeMapper",
                "adapter": self.ENGINE_NAME,
                "adapter_version": self.ENGINE_VERSION,
                "target_engine": self.master_engine_name,
                "target_engine_version": self.master_engine_version,
            },
        }

    # =====================================================
    # EVIDENCE UTILITIES
    # =====================================================

    @classmethod
    def _get_evidence_records(
        cls,
        candidate: Dict[str, Any],
    ) -> List[Dict[str, Any]]:

        evidence = candidate.get("evidence")

        if isinstance(evidence, list):
            return [
                item for item in evidence
                if isinstance(item, dict)
            ]

        if isinstance(evidence, dict):

            nested = (
                evidence.get("evidence_items")
                or evidence.get("items")
            )

            records = []

            if isinstance(nested, list):
                records.extend(
                    item for item in nested
                    if isinstance(item, dict)
                )

            records.append(evidence)
            return records

        evidence_items = candidate.get("evidence_items")

        if isinstance(evidence_items, list):
            return [
                item for item in evidence_items
                if isinstance(item, dict)
            ]

        return []

    @classmethod
    def _project_candidate_provenance(
        cls,
        candidate: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not isinstance(candidate, dict):
            return candidate

        fact_ids = [candidate.get("fact_id")]
        path_ids = [candidate.get("path_id")]
        rule_ids = [candidate.get("rule_id")]

        candidate_path = candidate.get("path")

        if isinstance(candidate_path, dict):
            path_ids.append(candidate_path.get("path_id"))

        for evidence in cls._get_evidence_records(candidate):

            fact_ids.append(evidence.get("fact_id"))
            fact_ids.extend(
                cls._normalize_identifier_list(
                    evidence.get("fact_ids")
                )
            )

            path_ids.append(evidence.get("path_id"))
            path_ids.extend(
                cls._normalize_identifier_list(
                    evidence.get("path_ids")
                )
            )

            rule_ids.append(evidence.get("rule_id"))
            rule_ids.extend(
                cls._normalize_identifier_list(
                    evidence.get("rule_ids")
                )
            )

            evidence_path = evidence.get("path")

            if isinstance(evidence_path, dict):
                path_ids.append(evidence_path.get("path_id"))

            source_provenance = evidence.get("source_provenance")

            if isinstance(source_provenance, dict):
                fact_ids.append(
                    source_provenance.get("fact_id")
                )
                fact_ids.append(
                    source_provenance.get("source_fact_id")
                )
                path_ids.append(
                    source_provenance.get("path_id")
                )

        candidate["fact_ids"] = cls._merge_identifier_lists(
            candidate.get("fact_ids"),
            fact_ids,
        )

        candidate["path_ids"] = cls._merge_identifier_lists(
            candidate.get("path_ids"),
            path_ids,
        )

        candidate["rule_ids"] = cls._merge_identifier_lists(
            candidate.get("rule_ids"),
            rule_ids,
        )

        if not candidate.get("fact_id") and candidate["fact_ids"]:
            candidate["fact_id"] = candidate["fact_ids"][0]

        if not candidate.get("path_id") and candidate["path_ids"]:
            candidate["path_id"] = candidate["path_ids"][0]

        if not candidate.get("rule_id") and candidate["rule_ids"]:
            candidate["rule_id"] = candidate["rule_ids"][0]

        return candidate

    # =====================================================
    # EVIDENCE PRESERVATION
    # =====================================================

    @staticmethod
    def _has_evidence(value: Any) -> bool:

        if isinstance(value, (list, dict)):
            return bool(value)

        return value is not None

    @classmethod
    def _preserve_original_evidence(
        cls,
        original: Dict[str, Any],
        aggregated: Dict[str, Any],
    ) -> Dict[str, Any]:

        restored = deepcopy(aggregated)

        original_evidence = original.get("evidence")
        aggregated_evidence = restored.get("evidence")

        if not cls._has_evidence(aggregated_evidence):
            if cls._has_evidence(original_evidence):
                restored["evidence"] = deepcopy(original_evidence)

        original_items = original.get("evidence_items")
        aggregated_items = restored.get("evidence_items")

        if not cls._has_evidence(aggregated_items):
            if cls._has_evidence(original_items):
                restored["evidence_items"] = deepcopy(original_items)

        return restored

    # =====================================================
    # CANDIDATE AUTHORITY PROTECTION
    # =====================================================

    @classmethod
    def _restore_candidate_authority(
        cls,
        original_candidates: Any,
        aggregated_candidates: Any,
    ) -> Any:

        if not isinstance(original_candidates, list):
            return aggregated_candidates

        if not isinstance(aggregated_candidates, list):
            return deepcopy(original_candidates)

        original_by_term = defaultdict(list)

        for candidate in original_candidates:

            if not isinstance(candidate, dict):
                continue

            term_id = candidate.get("term_id")

            if isinstance(term_id, str) and term_id.strip():
                original_by_term[term_id.strip()].append(candidate)

        restored_candidates = []

        for aggregated in aggregated_candidates:

            if not isinstance(aggregated, dict):
                restored_candidates.append(deepcopy(aggregated))
                continue

            restored = deepcopy(aggregated)
            term_id = restored.get("term_id")

            if not isinstance(term_id, str):
                restored_candidates.append(restored)
                continue

            matches = original_by_term.get(term_id.strip(), [])

            if matches:

                original = matches.pop(0)

                for field in cls.CANDIDATE_AUTHORITATIVE_FIELDS:

                    if field in original:
                        restored[field] = deepcopy(original[field])
                    else:
                        restored.pop(field, None)

                for field in cls.PROVENANCE_FIELDS:
                    restored[field] = cls._merge_identifier_lists(
                        original.get(field),
                        restored.get(field),
                    )

                for field in ("fact_id", "path_id", "rule_id"):

                    if not restored.get(field) and original.get(field):
                        restored[field] = deepcopy(original[field])

                restored = cls._preserve_original_evidence(
                    original,
                    restored,
                )

            restored = cls._project_candidate_provenance(restored)
            restored_candidates.append(restored)

        return restored_candidates

    # =====================================================
    # RESULT AUTHORITY PROTECTION
    # =====================================================

    @classmethod
    def _restore_authoritative_result(
        cls,
        original: Dict[str, Any],
        aggregated: Dict[str, Any],
    ) -> Dict[str, Any]:

        protected = deepcopy(aggregated)

        for field in cls.AUTHORITATIVE_FIELDS:
            if field in original:
                protected[field] = deepcopy(original[field])

        original_rows = original.get("results")
        aggregated_rows = aggregated.get("results")

        if not isinstance(original_rows, list):
            return protected

        if not isinstance(aggregated_rows, list):
            protected["results"] = deepcopy(original_rows)
            return protected

        original_pairs = []
        aggregated_pairs = []

        for row in original_rows:

            if not isinstance(row, dict):
                protected["results"] = deepcopy(original_rows)
                return protected

            pair = cls._pair_key(
                row.get("ego_id"),
                row.get("target_id"),
            )

            if pair is None:
                protected["results"] = deepcopy(original_rows)
                return protected

            original_pairs.append(pair)

        for row in aggregated_rows:

            if not isinstance(row, dict):
                protected["results"] = deepcopy(original_rows)
                return protected

            pair = cls._pair_key(
                row.get("ego_id"),
                row.get("target_id"),
            )

            if pair is None:
                protected["results"] = deepcopy(original_rows)
                return protected

            aggregated_pairs.append(pair)

        if Counter(original_pairs) != Counter(aggregated_pairs):

            logger.warning(
                "EvidenceAggregator mengubah struktur pasangan. "
                "Hasil asli Rule Engine dipertahankan."
            )

            protected["results"] = deepcopy(original_rows)
            return protected

        aggregated_by_pair = defaultdict(list)

        for row in aggregated_rows:

            pair = cls._pair_key(
                row.get("ego_id"),
                row.get("target_id"),
            )

            aggregated_by_pair[pair].append(row)

        protected_rows = []

        for original_row in original_rows:

            pair = cls._pair_key(
                original_row.get("ego_id"),
                original_row.get("target_id"),
            )

            aggregated_row = aggregated_by_pair[pair].pop(0)
            restored = deepcopy(aggregated_row)

            for field in cls.PAIR_AUTHORITATIVE_FIELDS:

                if field in original_row:
                    restored[field] = deepcopy(original_row[field])
                else:
                    restored.pop(field, None)

            restored = cls._preserve_original_evidence(
                original_row,
                restored,
            )

            restored["candidates"] = cls._restore_candidate_authority(
                original_row.get("candidates"),
                restored.get("candidates"),
            )

            restored["ego_id"] = original_row["ego_id"]
            restored["target_id"] = original_row["target_id"]

            protected_rows.append(restored)

        protected["results"] = protected_rows

        return protected

    # =====================================================
    # EVIDENCE AGGREGATION
    # =====================================================

    def _aggregate_inference(
        self,
        inference_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        original = deepcopy(inference_result)

        try:

            aggregation_input = deepcopy(inference_result)

            aggregated = self.evidence_aggregator.aggregate(
                aggregation_input
            )

            if not isinstance(aggregated, dict):
                raise TypeError(
                    "EvidenceAggregator harus mengembalikan dictionary."
                )

            protected = self._restore_authoritative_result(
                original,
                aggregated,
            )

            metadata = protected.get("evidence_aggregation")

            if not isinstance(metadata, dict):
                metadata = {}

            aggregator_version = getattr(
                self.evidence_aggregator,
                "VERSION",
                "UNKNOWN",
            )

            metadata.update({
                "status": "COMPLETED",
                "component": "EvidenceAggregator",
                "aggregator": "EvidenceAggregator",
                "version": str(aggregator_version),
                "decision_protection": "MASTER_DATA_AUTHORITATIVE",
            })

            protected["evidence_aggregation"] = metadata

            return protected

        except Exception as exc:

            logger.exception(
                "Evidence aggregation gagal: %s",
                exc,
            )

            if self.strict_aggregation:
                raise

            original["evidence_aggregation"] = {
                "status": "FAILED",
                "component": "EvidenceAggregator",
                "version": str(
                    getattr(
                        self.evidence_aggregator,
                        "VERSION",
                        "UNKNOWN",
                    )
                ),
                "error": str(exc),
                "fallback": "ORIGINAL_INFERENCE_RESULT_PRESERVED",
                "decision_protection": "MASTER_DATA_AUTHORITATIVE",
            }

            return original

    # =====================================================
    # RESULT UTILITIES
    # =====================================================

    @classmethod
    def _count_result_pairs(
        cls,
        inference_result: Dict[str, Any],
    ) -> int:

        results = inference_result.get("results", [])

        if not isinstance(results, list):
            return 0

        return cls._count_pairs(results)

    @classmethod
    def _resolve_pipeline_success(cls, status: Any) -> bool:

        return (
            isinstance(status, str)
            and status in cls.EXECUTED_STATUSES
            and status != "INVALID_INPUT"
        )

    @staticmethod
    def _build_engine_metadata(
        engine_name: str,
        engine_version: str,
        master_engine_name: str,
        master_engine_version: str,
    ) -> Dict[str, Any]:

        return {
            "name": engine_name,
            "version": engine_version,
            "master_engine": master_engine_name,
            "master_engine_version": master_engine_version,
        }

    # =====================================================
    # MAIN INFERENCE
    # =====================================================

    def infer(
        self,
        mapping_result: Dict[str, Any],
        ego_id: Optional[str] = None,
        target_id: Optional[str] = None,
    ) -> Dict[str, Any]:

        mapping_result = self._validate_mapping_result(
            mapping_result
        )

        ego_id = self._validate_optional_filter(
            ego_id,
            "ego_id",
        )

        target_id = self._validate_optional_filter(
            target_id,
            "target_id",
        )

        adaptation = self.adapt_facts(mapping_result)

        input_fact_count = len(mapping_result["facts"])
        input_pair_count = adaptation["summary"]["input_pair_count"]
        adapted_facts = adaptation["facts"]

        inference_scope = (
            "ALL_PAIRS"
            if ego_id is None and target_id is None
            else "FILTERED_PAIRS"
        )

        engine_metadata = self._build_engine_metadata(
            self.ENGINE_NAME,
            self.ENGINE_VERSION,
            self.master_engine_name,
            self.master_engine_version,
        )

        if not adaptation["success"]:
            # Status domain (data belum didukung) bukan kegagalan eksekusi.
            empty = self.master_engine.infer([])
            empty["status"] = "INCOMPLETE"
            empty["results"] = [{
                "ego_id": ego_id, "target_id": target_id,
                "status": "INCOMPLETE",
                "selected_term": None, "selected_term_id": None,
                "selected_term_name": None, "candidate_count": 0,
                "candidates": [], "alternative_terms": [],
                "alternative_term_ids": [],
                "incomplete": [
                    {"reason": "Tidak ada fakta yang berhasil dipetakan.",
                     "rejected_facts": deepcopy(adaptation.get("rejected_facts", []))}
                ],
                "conflicts": [], "evidence": [], "facts": [],
            }] if ego_id and target_id else []
            empty["pair_count"] = len(empty["results"])
            empty["status_counts"] = {"INCOMPLETE": len(empty["results"])}
            if isinstance(empty.get("summary"), dict):
                empty["summary"]["pair_count"] = len(empty["results"])
                empty["summary"]["status_counts"] = empty["status_counts"]
            return {
                "success": True,
                "status": "INCOMPLETE",
                "engine": engine_metadata,
                "adaptation": adaptation,
                "inference": empty,

                "provenance": {
                    "source": "RelationshipCodeMapper",
                    "pipeline_status": "STOPPED_AT_ADAPTATION",
                    "ego_id": ego_id,
                    "target_id": target_id,
                    "inference_scope": inference_scope,
                    "input_fact_count": input_fact_count,
                    "adapted_fact_count": 0,
                    "input_pair_count": input_pair_count,
                    "adapted_pair_count": 0,
                    "filtered_pair_count": 0,
                    "inferred_pair_count": 0,
                    "independent_pair_count": 0,
                },
            }

        filtered_pair_count = self._count_filtered_pairs(
            adapted_facts,
            ego_id,
            target_id,
        )

        inference_result = self.master_engine.infer(
            facts=adapted_facts,
            ego_id=ego_id,
            target_id=target_id,
        )

        if not isinstance(inference_result, dict):
            raise TypeError(
                "PartuturanRuleEngine.infer() harus "
                "mengembalikan dictionary."
            )

        aggregated_result = self._aggregate_inference(
            inference_result
        )

        inference_status = aggregated_result.get(
            "status",
            "UNKNOWN",
        )

        inferred_pair_count = self._count_result_pairs(
            aggregated_result
        )

        aggregation_metadata = aggregated_result.get(
            "evidence_aggregation",
            {},
        )

        if not isinstance(aggregation_metadata, dict):
            aggregation_metadata = {}

        return {
            "success": self._resolve_pipeline_success(
                inference_status
            ),

            "status": inference_status,

            "engine": engine_metadata,

            "adaptation": adaptation,

            "inference": aggregated_result,

            "provenance": {
                "source": "RelationshipCodeMapper",
                "ego_id": ego_id,
                "target_id": target_id,
                "inference_scope": inference_scope,

                "input_fact_count": input_fact_count,
                "adapted_fact_count": len(adapted_facts),

                "input_pair_count": input_pair_count,

                "adapted_pair_count": adaptation[
                    "summary"
                ]["adapted_pair_count"],

                "filtered_pair_count": filtered_pair_count,
                "inferred_pair_count": inferred_pair_count,
                "independent_pair_count": inferred_pair_count,

                "relationship_category_counts": adaptation[
                    "summary"
                ]["relationship_category_counts"],

                "candidate_expansion_count": adaptation[
                    "summary"
                ]["candidate_expansion_count"],

                "master_engine": self.master_engine_name,
                "master_engine_version": self.master_engine_version,

                "evidence_aggregation_status": (
                    aggregation_metadata.get("status", "UNKNOWN")
                ),

                "evidence_aggregator_version": (
                    aggregation_metadata.get("version", "UNKNOWN")
                ),
            },
        }


# =============================================================
# FACTORY
# =============================================================

def create_inference_engine(
    master_engine: Optional[PartuturanRuleEngine] = None,
    evidence_aggregator: Optional[EvidenceAggregator] = None,
    include_pending: Optional[bool] = None,
    include_unresolved: bool = False,
    strict_aggregation: bool = False,
) -> InferenceEngine:

    return InferenceEngine(
        master_engine=master_engine,
        evidence_aggregator=evidence_aggregator,
        include_pending=include_pending,
        include_unresolved=include_unresolved,
        strict_aggregation=strict_aggregation,
    )
