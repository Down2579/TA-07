
"""
TuturIn - Evidence Aggregator
Version: 1.3.0

Responsibilities:
- Normalize inference candidates by term_id.
- Aggregate unique evidence records.
- Preserve fact_id, path_id, rule_id, path, and provenance.
- Calculate evidence, fact, path, and rule counts separately.
- Preserve source candidate metadata.
- Normalize conflict metadata without changing inference decisions.
- Preserve Master Data inference statuses and decisions.
- Support idempotent repeated aggregation.

Integration contract:
- Compatible with InferenceEngine v2.0.0.
- Compatible with Master Data Rule Engine v3.0.1.
- Does not evaluate rules.
- Does not select or modify a kinship term.
- Does not resolve ambiguous results.
- Does not modify authoritative inference statuses.
- Does not replace original conflict decisions.
"""

from __future__ import annotations

import copy
import logging

from typing import Any, Dict, List, Optional, Set, Tuple


logger = logging.getLogger(__name__)


class EvidenceAggregationError(Exception):
    """Raised when evidence aggregation cannot be completed."""


class EvidenceAggregator:

    VERSION = "1.3.0"
    COMPONENT_NAME = "EvidenceAggregator"

    # Fields representing authoritative inference decisions.
    AUTHORITATIVE_PAIR_FIELDS = (
        "status",
        "selected_term",
        "selected_term_id",
        "selected_term_name",
        "selected_term_detail",
        "selected_term_master_data",
        "incomplete",
        "unresolved",
        "ineligible",
        "conflicts",
    )

    # Fields representing evidence provenance.
    PROVENANCE_FIELDS = (
        "fact_id",
        "path_id",
        "rule_id",
        "path",
        "ego_id",
        "target_id",
        "relationship_type",
        "relationship_type_code",
        "source",
        "source_provenance",
    )

    # ========================================================
    # 1. INITIALIZATION
    # ========================================================

    def __init__(self, strict: bool = True):

        if not isinstance(strict, bool):
            raise TypeError(
                "strict harus berupa boolean."
            )

        self.strict = strict

        logger.info(
            "%s v%s berhasil diinisialisasi.",
            self.COMPONENT_NAME,
            self.VERSION,
        )

    # ========================================================
    # 2. VALIDATION
    # ========================================================

    @staticmethod
    def _validate_result(result: Any) -> None:

        if not isinstance(result, dict):
            raise TypeError(
                "Hasil inference harus berupa dictionary."
            )

    @staticmethod
    def _validate_results_list(results: Any) -> None:

        if not isinstance(results, list):
            raise EvidenceAggregationError(
                "Field results harus berupa list."
            )

    @staticmethod
    def _validate_candidate(candidate: Any) -> None:

        if not isinstance(candidate, dict):
            raise EvidenceAggregationError(
                "Setiap candidate harus berupa dictionary."
            )

        term_id = candidate.get("term_id")

        if not isinstance(term_id, str) or not term_id.strip():
            raise EvidenceAggregationError(
                "Candidate tidak memiliki term_id yang valid."
            )

    @staticmethod
    def _validate_pair_result(pair_result: Any) -> None:

        if not isinstance(pair_result, dict):
            raise EvidenceAggregationError(
                "Setiap item results harus berupa dictionary."
            )

        ego_id = pair_result.get("ego_id")
        target_id = pair_result.get("target_id")

        if not isinstance(ego_id, str) or not ego_id.strip():
            raise EvidenceAggregationError(
                "Pair result memiliki ego_id tidak valid."
            )

        if not isinstance(target_id, str) or not target_id.strip():
            raise EvidenceAggregationError(
                "Pair result memiliki target_id tidak valid."
            )

        if ego_id.strip() == target_id.strip():
            raise EvidenceAggregationError(
                "ego_id dan target_id tidak boleh identik."
            )

        candidates = pair_result.get("candidates", [])

        if not isinstance(candidates, list):
            raise EvidenceAggregationError(
                "Field candidates harus berupa list."
            )

    # ========================================================
    # 3. VALUE NORMALIZATION
    # ========================================================

    @staticmethod
    def _first_available(
        primary: Dict[str, Any],
        secondary: Dict[str, Any],
        field: str,
    ) -> Any:
        """
        Mengambil nilai dari sumber utama atau cadangan.

        None dan string kosong dianggap tidak tersedia.
        Nilai 0 dan False tetap dipertahankan.
        """

        value = primary.get(field)

        if value is not None and value != "":
            return value

        value = secondary.get(field)

        if value is not None and value != "":
            return value

        return None

    @staticmethod
    def _normalize_list(value: Any) -> list:

        if value is None:
            return []

        if isinstance(value, list):
            return copy.deepcopy(value)

        if isinstance(value, (tuple, set)):
            return list(value)

        return [copy.deepcopy(value)]

    @classmethod
    def _unique(cls, values: list) -> list:
        """
        Menghilangkan duplikasi tanpa mengubah urutan.

        Mendukung nilai nested melalui _freeze().
        """

        result = []
        seen = set()

        for value in values:

            if value is None:
                continue

            if isinstance(value, str) and not value.strip():
                continue

            identity = cls._freeze(value)

            if identity not in seen:
                seen.add(identity)
                result.append(copy.deepcopy(value))

        return result

    @classmethod
    def _freeze(cls, value: Any) -> Any:
        """
        Menghasilkan representasi immutable untuk
        identitas data nested.
        """

        if isinstance(value, dict):

            frozen_items = [
                (
                    str(key),
                    cls._freeze(item),
                )
                for key, item in value.items()
            ]

            return (
                "DICT",
                tuple(
                    sorted(
                        frozen_items,
                        key=lambda item: item[0],
                    )
                ),
            )

        if isinstance(value, (list, tuple)):

            return (
                "SEQUENCE",
                tuple(
                    cls._freeze(item)
                    for item in value
                ),
            )

        if isinstance(value, set):

            frozen_values = [
                cls._freeze(item)
                for item in value
            ]

            return (
                "SET",
                tuple(
                    sorted(
                        frozen_values,
                        key=repr,
                    )
                ),
            )

        try:
            hash(value)

            return (
                type(value).__name__,
                value,
            )

        except TypeError:

            return (
                type(value).__name__,
                repr(value),
            )

    # ========================================================
    # 4. EVIDENCE ENTRY
    # ========================================================

    @classmethod
    def _build_evidence_entry(
        cls,
        candidate: dict,
        evidence: Optional[dict] = None,
    ) -> dict:
        """
        Membentuk evidence record.

        Mempertahankan seluruh atribut tambahan dari sumber.
        Mendukung relationship_type maupun
        relationship_type_code untuk kompatibilitas kontrak.
        """

        if not isinstance(evidence, dict):
            evidence = {}

        entry = copy.deepcopy(evidence)

        # The representative path on a grouped candidate may belong to a
        # different hit. Only inherit path fields for an unambiguous fact.
        inherit_path = not evidence or (
            bool(evidence.get("fact_id"))
            and evidence["fact_id"] == candidate.get("fact_id")
            and len(candidate.get("fact_ids") or []) <= 1
            and len(candidate.get("path_ids") or []) <= 1
        )
        for field in cls.PROVENANCE_FIELDS:

            if not inherit_path and field in ("path_id", "path", "source_provenance"):
                continue
            value = cls._first_available(
                evidence,
                candidate,
                field,
            )

            if value is not None:
                entry[field] = copy.deepcopy(value)

        # Mendukung kedua bentuk relationship.
        relationship_type = cls._first_available(
            evidence,
            candidate,
            "relationship_type",
        )

        relationship_code = cls._first_available(
            evidence,
            candidate,
            "relationship_type_code",
        )

        entry["relationship_type"] = copy.deepcopy(
            relationship_type
        )

        entry["relationship_type_code"] = copy.deepcopy(
            relationship_code
        )

        matched_conditions = evidence.get(
            "matched_conditions"
        )

        if matched_conditions is None:
            matched_conditions = candidate.get(
                "matched_conditions",
                [],
            )

        if not isinstance(matched_conditions, list):
            matched_conditions = []

        entry["matched_conditions"] = copy.deepcopy(
            matched_conditions
        )

        return entry

    # ========================================================
    # 5. EVIDENCE IDENTITY
    # ========================================================

    @classmethod
    def _evidence_identity(
        cls,
        evidence: dict,
    ) -> tuple:
        """
        Identitas evidence berdasarkan provenance.

        Prioritas:
        fact_id
        path_id
        rule_id
        relationship type
        ego-target
        source provenance

        Path digunakan sebagai pembeda jika path_id
        tidak tersedia.

        Jika identitas tidak tersedia, seluruh isi
        record digunakan sebagai fallback.
        """

        fact_id = evidence.get("fact_id")
        path_id = evidence.get("path_id")
        rule_id = evidence.get("rule_id")

        relationship_type = evidence.get(
            "relationship_type"
        )

        relationship_code = evidence.get(
            "relationship_type_code"
        )

        ego_id = evidence.get("ego_id")
        target_id = evidence.get("target_id")

        source = evidence.get("source")
        source_provenance = evidence.get(
            "source_provenance"
        )

        path_identity = (
            evidence.get("path")
            if not path_id
            else None
        )

        identity = (
            fact_id,
            path_id,
            rule_id,
            relationship_type,
            relationship_code,
            ego_id,
            target_id,
            path_identity,
            source,
            source_provenance,
        )

        if any(value is not None for value in identity):

            return (
                "IDENTIFIED",
                cls._freeze(identity),
            )

        return (
            "CONTENT",
            cls._freeze(evidence),
        )

    @classmethod
    def _deduplicate_evidence(
        cls,
        entries: list,
    ) -> list:

        result = []
        seen = set()

        for entry in entries:

            if not isinstance(entry, dict):
                continue

            identity = cls._evidence_identity(entry)

            if identity not in seen:

                seen.add(identity)

                result.append(
                    copy.deepcopy(entry)
                )

        return result

    # ========================================================
    # 6. EVIDENCE EXTRACTION
    # ========================================================

    @classmethod
    def _has_evidence_identity(
        cls,
        entry: dict,
    ) -> bool:
        """
        Memastikan fallback record memiliki provenance.

        Record kosong tidak dihitung sebagai evidence.
        """

        identity_fields = (
            "fact_id",
            "path_id",
            "rule_id",
            "path",
            "relationship_type",
            "relationship_type_code",
            "source",
            "source_provenance",
        )

        return any(
            entry.get(field) is not None
            for field in identity_fields
        )

    @classmethod
    def _extract_evidence_entries(
        cls,
        candidate: dict,
    ) -> list:
        """
        Mengambil evidence kandidat.

        Prioritas:
        1. evidence_items hasil agregasi sebelumnya.
        2. evidence dari Master Data.
        3. Fallback dari metadata kandidat.

        evidence_items menjadi sumber utama agar
        agregasi berulang tidak menggandakan evidence.
        """

        entries = []

        existing_items = candidate.get(
            "evidence_items"
        )

        if isinstance(existing_items, list) and existing_items:

            for item in existing_items:

                if not isinstance(item, dict):
                    continue

                entries.append(
                    cls._build_evidence_entry(
                        candidate,
                        item,
                    )
                )

        else:

            original_evidence = candidate.get(
                "evidence"
            )

            if isinstance(original_evidence, dict):

                entries.append(
                    cls._build_evidence_entry(
                        candidate,
                        original_evidence,
                    )
                )

            elif isinstance(original_evidence, list):

                for item in original_evidence:

                    if not isinstance(item, dict):
                        continue

                    entries.append(
                        cls._build_evidence_entry(
                            candidate,
                            item,
                        )
                    )

            if not entries:

                fallback = cls._build_evidence_entry(
                    candidate
                )

                if cls._has_evidence_identity(fallback):
                    entries.append(fallback)

        return cls._deduplicate_evidence(entries)

    # ========================================================
    # 7. EVIDENCE SUMMARY
    # ========================================================

    @classmethod
    def _build_evidence_summary(
        cls,
        evidence_items: list,
        additional_metadata: Optional[dict] = None,
    ) -> dict:
        """
        Menghasilkan statistik provenance.

        evidence_count:
            Jumlah evidence record unik.

        fact_count:
            Jumlah fact ID unik.

        path_count:
            Jumlah path ID unik.

        rule_count:
            Jumlah rule ID unik.

        Metadata ID tambahan tetap dihitung tanpa
        membuat evidence record sintetis.
        """

        additional_metadata = (
            additional_metadata
            if isinstance(additional_metadata, dict)
            else {}
        )

        fact_ids = [
            item.get("fact_id")
            for item in evidence_items
        ]

        path_ids = [
            item.get("path_id")
            for item in evidence_items
        ]

        rule_ids = [
            item.get("rule_id")
            for item in evidence_items
        ]

        fact_ids.extend(
            cls._normalize_list(
                additional_metadata.get("fact_ids")
            )
        )

        path_ids.extend(
            cls._normalize_list(
                additional_metadata.get("path_ids")
            )
        )

        rule_ids.extend(
            cls._normalize_list(
                additional_metadata.get("rule_ids")
            )
        )

        relationship_types = [
            item.get("relationship_type")
            for item in evidence_items
        ]

        relationship_codes = [
            item.get("relationship_type_code")
            for item in evidence_items
        ]

        matched_conditions = []

        for item in evidence_items:

            conditions = item.get(
                "matched_conditions",
                [],
            )

            if isinstance(conditions, list):
                matched_conditions.extend(conditions)

        fact_ids = cls._unique(fact_ids)
        path_ids = cls._unique(path_ids)
        rule_ids = cls._unique(rule_ids)

        relationship_types = cls._unique(
            relationship_types
        )

        relationship_codes = cls._unique(
            relationship_codes
        )

        matched_conditions = cls._unique(
            matched_conditions
        )

        return {
            "evidence_count": len(evidence_items),

            "fact_count": len(fact_ids),
            "path_count": len(path_ids),
            "rule_count": len(rule_ids),

            "fact_ids": fact_ids,
            "path_ids": path_ids,
            "rule_ids": rule_ids,

            "relationship_types": relationship_types,
            "relationship_type_codes": relationship_codes,

            "matched_conditions": matched_conditions,
        }

    # ========================================================
    # 8. CANDIDATE METADATA
    # ========================================================

    @classmethod
    def _merge_candidate_metadata(
        cls,
        base: dict,
        evidence_summary: dict,
    ) -> dict:
        """
        Mempertahankan metadata sumber kandidat.

        Metadata ID dari sumber tidak dihapus.
        Metadata evidence ditambahkan secara unik.
        """

        merged = copy.deepcopy(base)

        for field in (
            "rule_ids",
            "fact_ids",
            "path_ids",
        ):

            original_values = cls._normalize_list(
                merged.get(field)
            )

            evidence_values = cls._normalize_list(
                evidence_summary.get(field)
            )

            merged[field] = cls._unique(
                original_values + evidence_values
            )

        return merged

    # ========================================================
    # 9. CANDIDATE NORMALIZATION
    # ========================================================

    def _normalize_candidates(
        self,
        candidates: list,
    ) -> dict:
        """
        Menggabungkan kandidat berdasarkan term_id.

        Tidak menciptakan term baru.
        Tidak menghapus term_id yang berbeda.
        Kandidat dengan term_id sama digabungkan
        sebagai satu representasi evidence.
        """

        if not isinstance(candidates, list):
            raise EvidenceAggregationError(
                "Candidates harus berupa list."
            )

        grouped = {}

        for candidate in candidates:

            self._validate_candidate(candidate)

            term_id = candidate["term_id"].strip()

            if term_id not in grouped:

                base = copy.deepcopy(candidate)
                base["term_id"] = term_id

                grouped[term_id] = {
                    "base": base,
                    "evidence": [],
                    "source_count": 0,
                }

            group = grouped[term_id]

            group["source_count"] += 1

            group["evidence"].extend(
                self._extract_evidence_entries(
                    candidate
                )
            )

            # Metadata kandidat dari sumber duplikat
            # tidak boleh hilang.
            for field in (
                "rule_ids",
                "fact_ids",
                "path_ids",
            ):

                existing = self._normalize_list(
                    group["base"].get(field)
                )

                incoming = self._normalize_list(
                    candidate.get(field)
                )

                group["base"][field] = self._unique(
                    existing + incoming
                )

        normalized_candidates = []
        duplicate_candidate_count = 0

        for term_id, group in grouped.items():

            base = copy.deepcopy(group["base"])

            evidence_items = self._deduplicate_evidence(
                group["evidence"]
            )

            evidence_summary = self._build_evidence_summary(
                evidence_items,
                additional_metadata=base,
            )

            base = self._merge_candidate_metadata(
                base,
                evidence_summary,
            )

            base["term_id"] = term_id

            base["evidence_count"] = (
                evidence_summary["evidence_count"]
            )

            base["fact_count"] = (
                evidence_summary["fact_count"]
            )

            base["path_count"] = (
                evidence_summary["path_count"]
            )

            base["rule_count"] = (
                evidence_summary["rule_count"]
            )

            base["evidence_items"] = copy.deepcopy(
                evidence_items
            )

            base["evidence_summary"] = copy.deepcopy(
                evidence_summary
            )

            base["matched_conditions"] = copy.deepcopy(
                evidence_summary["matched_conditions"]
            )

            # Compatibility fields.
            if base.get("rule_ids") and "rule_id" not in base:
                base["rule_id"] = base["rule_ids"][0]

            if base.get("fact_ids") and "fact_id" not in base:
                base["fact_id"] = base["fact_ids"][0]

            if base.get("path_ids") and "path_id" not in base:
                base["path_id"] = base["path_ids"][0]

            normalized_candidates.append(base)

            duplicate_candidate_count += max(
                0,
                group["source_count"] - 1,
            )

        return {
            "candidates": normalized_candidates,

            "source_candidate_count": len(candidates),

            "normalized_candidate_count": len(
                normalized_candidates
            ),

            "duplicate_candidate_count": (
                duplicate_candidate_count
            ),
        }

    # ========================================================
    # 10. CONFLICT NORMALIZATION
    # ========================================================

    @staticmethod
    def _build_conflicts(candidates: list) -> list:
        """
        Membentuk metadata ringkasan kandidat.

        Ini bukan keputusan konflik dan bukan pengganti
        konflik otoritatif dari Master Data.
        """

        conflicts = []

        for candidate in candidates:

            conflicts.append({
                "term_id": candidate.get("term_id"),

                "term_name": candidate.get("term_name"),

                "evidence_count": candidate.get(
                    "evidence_count",
                    0,
                ),

                "fact_count": candidate.get(
                    "fact_count",
                    0,
                ),

                "path_count": candidate.get(
                    "path_count",
                    0,
                ),

                "rule_count": candidate.get(
                    "rule_count",
                    0,
                ),

                "fact_ids": copy.deepcopy(
                    candidate.get("fact_ids", [])
                ),

                "path_ids": copy.deepcopy(
                    candidate.get("path_ids", [])
                ),

                "rule_ids": copy.deepcopy(
                    candidate.get("rule_ids", [])
                ),

                "validation_status": candidate.get(
                    "validation_status"
                ),
            })

        return conflicts

    # ========================================================
    # 11. PAIR EVIDENCE
    # ========================================================

    def _aggregate_pair_evidence(
        self,
        pair_result: dict,
        candidates: list,
    ) -> dict:
        """
        Menggabungkan evidence seluruh kandidat dalam
        satu pasangan ego-target.

        Deduplikasi hanya berlaku dalam pasangan tersebut.
        """

        all_evidence_items = []

        for candidate in candidates:

            all_evidence_items.extend(
                candidate.get("evidence_items", [])
            )

        all_evidence_items = self._deduplicate_evidence(
            all_evidence_items
        )

        existing_evidence = pair_result.get(
            "evidence",
            {},
        )

        if not isinstance(existing_evidence, dict):
            existing_evidence = {}

        summary = self._build_evidence_summary(
            all_evidence_items,
            additional_metadata=existing_evidence,
        )

        pair_evidence = copy.deepcopy(
            existing_evidence
        )

        # Pertahankan metadata ID lama dan gabungkan
        # dengan ID yang ditemukan dari evidence.
        for field in (
            "fact_ids",
            "path_ids",
            "rule_ids",
        ):

            pair_evidence[field] = copy.deepcopy(
                summary[field]
            )

        pair_evidence.update({
            "evidence_count": summary["evidence_count"],

            "fact_count": summary["fact_count"],

            "path_count": summary["path_count"],

            "rule_count": summary["rule_count"],

            "candidate_count": len(candidates),

            "conflict_count": len(
                pair_result.get("conflicts", [])
            ),
        })

        return {
            "evidence": pair_evidence,
            "evidence_summary": summary,
        }

    # ========================================================
    # 12. PAIR AGGREGATION
    # ========================================================

    def _aggregate_pair(
        self,
        pair_result: dict,
    ) -> dict:
        """
        Mengagregasi kandidat dalam satu pasangan ego-target.

        Seluruh keputusan otoritatif dipertahankan.
        """

        self._validate_pair_result(pair_result)

        normalized_pair = copy.deepcopy(pair_result)

        # Simpan snapshot keputusan sebelum agregasi.
        authoritative_snapshot = {}

        for field in self.AUTHORITATIVE_PAIR_FIELDS:

            if field in pair_result:

                authoritative_snapshot[field] = (
                    copy.deepcopy(pair_result[field])
                )

        previous_aggregation = normalized_pair.get(
            "aggregation",
            {},
        )

        if not isinstance(previous_aggregation, dict):
            previous_aggregation = {}

        previously_aggregated = (
            previous_aggregation.get("component")
            == self.COMPONENT_NAME
            and previous_aggregation.get("normalization_version")
            == self.VERSION
        )

        candidates = normalized_pair.get(
            "candidates",
            [],
        )

        aggregation = self._normalize_candidates(
            candidates
        )

        normalized_candidates = aggregation["candidates"]

        normalized_pair["candidates"] = (
            normalized_candidates
        )

        # Idempotensi: pertahankan jumlah kandidat sumber
        # dari agregasi sebelumnya.
        if previously_aggregated:

            for field in (
                "source_candidate_count",
                "normalized_candidate_count",
                "duplicate_candidate_count",
            ):

                previous_value = previous_aggregation.get(field)

                if (
                    isinstance(previous_value, int)
                    and not isinstance(previous_value, bool)
                    and previous_value >= 0
                ):

                    aggregation[field] = previous_value

        # Konflik otoritatif tidak diubah.
        existing_conflicts = authoritative_snapshot.get(
            "conflicts",
            [],
        )

        if not isinstance(existing_conflicts, list):
            existing_conflicts = []

        if authoritative_snapshot.get("status") == "AMBIGUOUS":

            normalized_pair["normalized_conflicts"] = (
                self._build_conflicts(
                    normalized_candidates
                )
                if len(normalized_candidates) > 1
                else copy.deepcopy(existing_conflicts)
            )

        else:

            normalized_pair["normalized_conflicts"] = (
                copy.deepcopy(existing_conflicts)
            )

        pair_evidence = self._aggregate_pair_evidence(
            normalized_pair,
            normalized_candidates,
        )

        normalized_pair["evidence"] = (
            pair_evidence["evidence"]
        )

        normalized_pair["evidence_summary"] = (
            pair_evidence["evidence_summary"]
        )

        evidence_summary = pair_evidence[
            "evidence_summary"
        ]

        normalized_pair["aggregation"] = {
            "component": self.COMPONENT_NAME,

            "normalization_version": self.VERSION,

            "source_candidate_count": (
                aggregation["source_candidate_count"]
            ),

            "normalized_candidate_count": (
                aggregation["normalized_candidate_count"]
            ),

            "duplicate_candidate_count": (
                aggregation["duplicate_candidate_count"]
            ),

            "evidence_count": (
                evidence_summary["evidence_count"]
            ),

            "fact_count": (
                evidence_summary["fact_count"]
            ),

            "path_count": (
                evidence_summary["path_count"]
            ),

            "rule_count": (
                evidence_summary["rule_count"]
            ),
        }

        # Pemulihan keputusan otoritatif.
        for field, value in authoritative_snapshot.items():

            normalized_pair[field] = copy.deepcopy(value)

        return normalized_pair

    # ========================================================
    # 13. MAIN AGGREGATION
    # ========================================================

    def aggregate(
        self,
        result: dict,
    ) -> dict:
        """
        Entry point utama.

        Mendukung:
        1. Hasil langsung Master Data Rule Engine.
        2. Hasil wrapper InferenceEngine.

        Input asli tidak dimodifikasi.
        """

        self._validate_result(result)

        output = copy.deepcopy(result)

        # Identifikasi lokasi hasil inference.
        if isinstance(output.get("inference"), dict):

            inference_result = output["inference"]
            wrapped_result = True

        else:

            inference_result = output
            wrapped_result = False

        if "results" not in inference_result:

            raise EvidenceAggregationError(
                "Hasil inference tidak memiliki field results."
            )

        results = inference_result["results"]

        self._validate_results_list(results)

        normalized_results = []

        source_candidate_count = 0
        normalized_candidate_count = 0
        duplicate_candidate_count = 0
        conflict_pair_count = 0

        total_evidence_count = 0
        total_fact_count = 0
        total_path_count = 0
        total_rule_count = 0

        # Setiap pasangan diproses secara independen.
        for pair_result in results:

            normalized_pair = self._aggregate_pair(
                pair_result
            )

            normalized_results.append(
                normalized_pair
            )

            aggregation = normalized_pair["aggregation"]

            source_candidate_count += (
                aggregation["source_candidate_count"]
            )

            normalized_candidate_count += (
                aggregation["normalized_candidate_count"]
            )

            duplicate_candidate_count += (
                aggregation["duplicate_candidate_count"]
            )

            if normalized_pair.get("status") == "AMBIGUOUS":
                conflict_pair_count += 1

            pair_summary = normalized_pair[
                "evidence_summary"
            ]

            total_evidence_count += (
                pair_summary["evidence_count"]
            )

            total_fact_count += (
                pair_summary["fact_count"]
            )

            total_path_count += (
                pair_summary["path_count"]
            )

            total_rule_count += (
                pair_summary["rule_count"]
            )

        inference_result["results"] = normalized_results

        aggregation_summary = {
            "component": self.COMPONENT_NAME,

            "version": self.VERSION,

            "status": "COMPLETED",

            "pair_count": len(normalized_results),

            "source_candidate_count": (
                source_candidate_count
            ),

            "normalized_candidate_count": (
                normalized_candidate_count
            ),

            "duplicate_candidate_count": (
                duplicate_candidate_count
            ),

            "conflict_pair_count": conflict_pair_count,

            "evidence_count": total_evidence_count,

            "fact_count": total_fact_count,

            "path_count": total_path_count,

            "rule_count": total_rule_count,

            "count_scope": "SUM_OF_PAIR_COUNTS",
        }

        inference_result["evidence_aggregation"] = (
            copy.deepcopy(aggregation_summary)
        )

        if wrapped_result:

            output["evidence_aggregation"] = (
                copy.deepcopy(aggregation_summary)
            )

        logger.info(
            "Evidence aggregation completed | "
            "pairs=%s | candidates=%s -> %s | "
            "duplicates=%s | evidence=%s | "
            "facts=%s | paths=%s | rules=%s | "
            "conflicts=%s",
            len(normalized_results),
            source_candidate_count,
            normalized_candidate_count,
            duplicate_candidate_count,
            total_evidence_count,
            total_fact_count,
            total_path_count,
            total_rule_count,
            conflict_pair_count,
        )

        return output

    # ========================================================
    # 14. BATCH AGGREGATION
    # ========================================================

    def aggregate_many(
        self,
        results: list,
    ) -> list:
        """
        Mengagregasi beberapa hasil inference secara terpisah.
        """

        if not isinstance(results, list):

            raise TypeError(
                "Input aggregate_many harus berupa list."
            )

        aggregated = []

        for index, result in enumerate(results):

            try:

                aggregated.append(
                    self.aggregate(result)
                )

            except Exception as exc:

                if self.strict:

                    raise EvidenceAggregationError(
                        f"Gagal mengagregasi hasil ke-{index + 1}: "
                        f"{exc}"
                    ) from exc

                logger.exception(
                    "Agregasi hasil ke-%s gagal.",
                    index + 1,
                )

                aggregated.append({
                    "success": False,
                    "status": "AGGREGATION_FAILED",
                    "error": str(exc),
                    "result_index": index,
                })

        return aggregated
