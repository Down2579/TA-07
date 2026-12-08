
"""
TuturIn - Family Relationship Analyzer
Version: 1.4.0

Tanggung jawab:
1. Menganalisis hasil FamilyRetriever.
2. Memvalidasi struktur node dan edge PARENT_OF / MARRIED_TO.
3. Mendukung arah UP, DOWN, dan SPOUSE.
4. Mengklasifikasikan hubungan struktural berdasarkan graph.
5. Mengagregasi bukti dari seluruh path.
6. Mengidentifikasi hubungan melalui perkawinan.
7. Menghasilkan bukti lintas path untuk RelationshipCodeMapper.
8. Menyediakan birth-order evidence untuk hubungan saudara orang tua.
9. Mempertahankan fakta, path, dan provenance.
10. Mendukung klasifikasi hubungan orang tua langsung (PARENT).
11. Tidak menentukan istilah partuturan.

Catatan:
- relationship_type_code merupakan klasifikasi struktural.
- EDGE fact_id merupakan identitas bukti internal Analyzer,
  bukan ID relasi asli Neo4j.
- Komponen ini tidak mengubah Master Data atau Rule Engine.
"""

from __future__ import annotations

import copy
import hashlib
import json
import logging

from typing import Any, Dict, List, Optional, Tuple


logger = logging.getLogger(__name__)


from domain.family_path import EXTENDED_FAMILY_CODES, bound_family_path


class RelationshipAnalysisError(Exception):
    """Kesalahan pada proses relationship analysis."""


class RelationshipAnalyzer:

    COMPONENT_NAME = "TuturIn Family Relationship Analyzer"
    VERSION = "1.4.0"

    VALID_FAMILY_SIDES = {
        "PATERNAL",
        "MATERNAL",
    }

    VALID_EDGE_TYPES = {
        "PARENT_OF",
        "MARRIED_TO",
    }

    VALID_DIRECTIONS = {
        "UP",
        "DOWN",
        "SPOUSE",
    }

    STRUCTURAL_TYPES = {
        "PARENT",
        "SIBLING",
        "ANCESTOR",
        "DESCENDANT",
        "SIBLING_CHILD",
        "PARENT_SIBLING",
        "PARENT_SIBLING_CHILD",
        "PARENT_SIBLING_CHILD_SPOUSE",
    }

    ROLE_MAP = {
        ("PATERNAL", "PARENT_SIBLING"): "FATHER_BROTHER",
        ("MATERNAL", "PARENT_SIBLING"): "MOTHER_SISTER",
        ("PATERNAL", "PARENT_SIBLING_CHILD"): "FATHER_BROTHER_CHILD",
        ("MATERNAL", "PARENT_SIBLING_CHILD"): "MOTHER_SISTER_CHILD",
    }

    # =========================================================
    # NORMALIZATION
    # =========================================================

    @staticmethod
    def _is_non_empty_string(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    @staticmethod
    def _normalize_gender(value: Any) -> Optional[str]:

        if not isinstance(value, str):
            return None

        value = (
            value.strip()
            .upper()
            .replace("_", " ")
            .replace("-", " ")
        )

        value = " ".join(value.split())

        if value in {
            "MALE",
            "M",
            "LAKI LAKI",
            "LAKILAKI",
            "PRIA",
        }:
            return "MALE"

        if value in {
            "FEMALE",
            "F",
            "PEREMPUAN",
            "WANITA",
        }:
            return "FEMALE"

        return None

    @staticmethod
    def _normalize_clan(value: Any) -> Optional[str]:

        if value is None:
            return None

        value = str(value).strip()

        return value.casefold() if value else None

    @staticmethod
    def _normalize_birth_order(value: Any) -> Optional[int]:

        if value is None or isinstance(value, bool):
            return None

        try:
            number = float(value)
        except (TypeError, ValueError):
            return None

        if not number.is_integer() or number < 1:
            return None

        return int(number)

    @staticmethod
    def _normalize_direction(value: Any) -> Optional[str]:

        if not isinstance(value, str):
            return None

        value = value.strip().upper()

        if value in RelationshipAnalyzer.VALID_DIRECTIONS:
            return value

        return None

    @staticmethod
    def _normalize_edge_type(value: Any) -> Optional[str]:

        if not isinstance(value, str):
            return None

        value = value.strip().upper()

        if value in RelationshipAnalyzer.VALID_EDGE_TYPES:
            return value

        return None

    # =========================================================
    # NODE HELPERS
    # =========================================================

    @staticmethod
    def _build_node_index(
        nodes: List[Dict[str, Any]],
    ) -> Dict[str, Dict[str, Any]]:

        result = {}

        for node in nodes:

            if not isinstance(node, dict):
                continue

            node_id = node.get("id")

            if isinstance(node_id, str) and node_id.strip():
                result[node_id] = copy.deepcopy(node)

        return result

    @staticmethod
    def _extract_node_gender(
        node: Optional[Dict[str, Any]],
    ) -> Optional[str]:

        if not isinstance(node, dict):
            return None

        gender = node.get("normalized_gender")

        if gender is None:
            gender = node.get("gender")

        if gender is None:

            properties = node.get("properties", {})

            if isinstance(properties, dict):
                gender = properties.get(
                    "normalized_gender",
                    properties.get("gender"),
                )

        return RelationshipAnalyzer._normalize_gender(gender)

    # =========================================================
    # EDGE VALIDATION
    # =========================================================

    def _validate_edge(
        self,
        edge: Dict[str, Any],
        expected_from: str,
        expected_to: str,
        direction: str,
        index: int,
    ) -> Dict[str, Any]:

        if not isinstance(edge, dict):
            raise RelationshipAnalysisError(
                f"Edge indeks {index} bukan dictionary."
            )

        edge_type = self._normalize_edge_type(
            edge.get("type")
        )

        if edge_type is None:
            raise RelationshipAnalysisError(
                f"Tipe edge tidak didukung pada indeks {index}."
            )

        normalized_direction = self._normalize_direction(
            direction
        )

        if normalized_direction is None:
            raise RelationshipAnalysisError(
                f"Arah edge tidak valid pada indeks {index}."
            )

        if edge.get("from_id") != expected_from:
            raise RelationshipAnalysisError(
                f"from_id edge {index} tidak sesuai dengan node path."
            )

        if edge.get("to_id") != expected_to:
            raise RelationshipAnalysisError(
                f"to_id edge {index} tidak sesuai dengan node path."
            )

        start_id = edge.get("start_id")
        end_id = edge.get("end_id")

        if not self._is_non_empty_string(start_id):
            raise RelationshipAnalysisError(
                f"start_id edge {index} tidak valid."
            )

        if not self._is_non_empty_string(end_id):
            raise RelationshipAnalysisError(
                f"end_id edge {index} tidak valid."
            )

        if edge_type == "PARENT_OF":

            if normalized_direction == "UP":
                expected_start = expected_to
                expected_end = expected_from

            elif normalized_direction == "DOWN":
                expected_start = expected_from
                expected_end = expected_to

            else:
                raise RelationshipAnalysisError(
                    "PARENT_OF tidak boleh memiliki arah SPOUSE."
                )

            if (
                start_id != expected_start
                or end_id != expected_end
            ):
                raise RelationshipAnalysisError(
                    f"Orientasi PARENT_OF edge {index} tidak valid."
                )

        elif edge_type == "MARRIED_TO":

            if normalized_direction != "SPOUSE":
                raise RelationshipAnalysisError(
                    "MARRIED_TO harus memiliki arah SPOUSE."
                )

            endpoints = {start_id, end_id}

            if endpoints != {expected_from, expected_to}:
                raise RelationshipAnalysisError(
                    f"Endpoint MARRIED_TO edge {index} tidak valid."
                )

        properties = edge.get("properties", {})

        if not isinstance(properties, dict):
            raise RelationshipAnalysisError(
                f"Properties edge {index} tidak valid."
            )

        normalized_edge = copy.deepcopy(edge)

        normalized_edge["type"] = edge_type
        normalized_edge["direction"] = normalized_direction
        normalized_edge["properties"] = copy.deepcopy(properties)

        return normalized_edge

    # =========================================================
    # PATH VALIDATION
    # =========================================================

    def _validate_path(
        self,
        source_fact: Dict[str, Any],
    ) -> Tuple[
        Dict[str, Any],
        List[Dict[str, Any]],
        List[Dict[str, Any]],
        Tuple[str, ...],
    ]:

        path = source_fact.get("path")

        if not isinstance(path, dict):
            raise RelationshipAnalysisError(
                "Data path tidak ditemukan atau tidak valid."
            )

        nodes = path.get("nodes")
        edges = path.get("edges")
        sequence = path.get("relationship_sequence")

        if not isinstance(nodes, list) or len(nodes) < 2:
            raise RelationshipAnalysisError(
                "Path harus memiliki minimal dua node."
            )

        if not isinstance(edges, list):
            raise RelationshipAnalysisError(
                "Path edges harus berupa list."
            )

        if len(edges) != len(nodes) - 1:
            raise RelationshipAnalysisError(
                "Jumlah edge tidak sesuai dengan jumlah node."
            )

        if not isinstance(sequence, list):
            raise RelationshipAnalysisError(
                "relationship_sequence tidak valid."
            )

        if len(sequence) != len(edges):
            raise RelationshipAnalysisError(
                "Jumlah relationship_sequence tidak sesuai dengan edge."
            )

        node_ids = []

        for index, node in enumerate(nodes):

            if not isinstance(node, dict):
                raise RelationshipAnalysisError(
                    f"Node indeks {index} bukan dictionary."
                )

            node_id = node.get("id")

            if not self._is_non_empty_string(node_id):
                raise RelationshipAnalysisError(
                    f"ID node indeks {index} tidak valid."
                )

            node_ids.append(node_id)

        if len(set(node_ids)) != len(node_ids):
            raise RelationshipAnalysisError(
                "Path mengandung node berulang atau siklus."
            )

        declared_node_ids = path.get("node_ids")

        if declared_node_ids is not None:

            if declared_node_ids != node_ids:
                raise RelationshipAnalysisError(
                    "node_ids tidak konsisten dengan nodes."
                )

        if sequence == ["UP", "UP"]:
            if not path.get("path_id") or source_fact.get("path_id") != path["path_id"]:
                raise RelationshipAnalysisError("Identitas jalur leluhur tidak konsisten.")
            if any(not isinstance(edge, dict) or edge.get("direction") != "UP" for edge in edges):
                raise RelationshipAnalysisError("Arah sisi leluhur tidak konsisten.")

        normalized_sequence = []
        normalized_edges = []

        for index, direction in enumerate(sequence):

            normalized_direction = self._normalize_direction(
                direction
            )

            if normalized_direction is None:
                raise RelationshipAnalysisError(
                    f"Arah edge indeks {index} tidak dikenal."
                )

            normalized_edge = self._validate_edge(
                edge=edges[index],
                expected_from=node_ids[index],
                expected_to=node_ids[index + 1],
                direction=normalized_direction,
                index=index,
            )

            normalized_sequence.append(normalized_direction)
            normalized_edges.append(normalized_edge)

        if path.get("path_length") is not None:

            if path.get("path_length") != len(normalized_edges):
                raise RelationshipAnalysisError(
                    "path_length tidak sesuai dengan jumlah edge."
                )

        ego_id = source_fact.get("ego_id")
        target_id = source_fact.get("target_id")

        if ego_id != node_ids[0]:
            raise RelationshipAnalysisError(
                "ego_id tidak sesuai dengan node awal path."
            )

        if target_id != node_ids[-1]:
            raise RelationshipAnalysisError(
                "target_id tidak sesuai dengan node akhir path."
            )

        if ego_id == target_id:
            raise RelationshipAnalysisError(
                "Ego dan target tidak boleh individu yang sama."
            )

        normalized_path = copy.deepcopy(path)

        normalized_path["nodes"] = copy.deepcopy(nodes)
        normalized_path["edges"] = normalized_edges
        normalized_path["node_ids"] = node_ids
        normalized_path["relationship_sequence"] = normalized_sequence
        normalized_path["path_length"] = len(normalized_edges)

        return (
            normalized_path,
            nodes,
            normalized_edges,
            tuple(normalized_sequence),
        )

    # =========================================================
    # EDGE EVIDENCE IDENTITY
    # =========================================================

    @staticmethod
    def _serialize_properties(
        properties: Dict[str, Any],
    ) -> str:

        return json.dumps(
            properties or {},
            sort_keys=True,
            ensure_ascii=False,
            default=str,
        )

    def _build_edge_evidence_id(
        self,
        edge: Dict[str, Any],
    ) -> str:

        payload = {
            "relationship_type": edge["type"],
            "start_id": edge["start_id"],
            "end_id": edge["end_id"],
            "properties": edge.get("properties", {}),
        }

        serialized = self._serialize_properties(payload)

        digest = hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest().upper()

        return f"EDGE-{digest}"

    # =========================================================
    # GLOBAL EVIDENCE AGGREGATION
    # =========================================================

    def _build_evidence_index(
        self,
        validated_facts: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        parent_edges = {}
        spouse_edges = {}
        node_index = {}
        edge_evidence_index = {}
        paths_by_id = {}

        for item in validated_facts:

            source_fact = item["source_fact"]
            path = item["path"]

            source_fact_id = source_fact.get("fact_id")
            path_id = path.get("path_id")

            paths_by_id[path_id] = {
                "fact_id": source_fact_id, "path_id": path_id, "path": path,
                "ego_id": path["node_ids"][0], "target_id": path["node_ids"][-1],
            }

            for node in path["nodes"]:

                node_id = node.get("id")

                if not node_id:
                    continue

                existing = node_index.get(node_id)

                if existing is None:
                    node_index[node_id] = copy.deepcopy(node)

                else:
                    for key, value in node.items():

                        if existing.get(key) is None and value is not None:
                            existing[key] = copy.deepcopy(value)

            for edge in path["edges"]:

                start_id = edge["start_id"]
                end_id = edge["end_id"]

                evidence_id = self._build_edge_evidence_id(edge)

                existing_evidence = edge_evidence_index.get(
                    evidence_id
                )

                if existing_evidence is None:

                    evidence = {
                        "fact_id": evidence_id,
                        "evidence_id": evidence_id,
                        "fact_id_type": "ANALYZER_EDGE_EVIDENCE_ID",
                        "source_fact_ids": [],
                        "path_ids": [],
                        "relationship_type": edge["type"],
                        "subject_id": start_id,
                        "object_id": end_id,
                        "start_id": start_id,
                        "end_id": end_id,
                        "properties": copy.deepcopy(
                            edge.get("properties", {})
                        ),
                    }

                    edge_evidence_index[evidence_id] = evidence

                else:
                    evidence = existing_evidence

                if (
                    source_fact_id
                    and source_fact_id not in evidence["source_fact_ids"]
                ):
                    evidence["source_fact_ids"].append(source_fact_id)

                if (
                    path_id
                    and path_id not in evidence["path_ids"]
                ):
                    evidence["path_ids"].append(path_id)

                if edge["type"] == "PARENT_OF":

                    key = (start_id, end_id)

                    parent_edges.setdefault(key, set()).add(
                        evidence_id
                    )

                elif edge["type"] == "MARRIED_TO":

                    key = tuple(sorted((start_id, end_id)))

                    spouse_edges.setdefault(key, set()).add(
                        evidence_id
                    )

        normalized_parent_edges = {}

        for key, evidence_ids in parent_edges.items():

            normalized_parent_edges[key] = [
                copy.deepcopy(edge_evidence_index[evidence_id])
                for evidence_id in sorted(evidence_ids)
            ]

        normalized_spouse_edges = {}

        for key, evidence_ids in spouse_edges.items():

            normalized_spouse_edges[key] = [
                copy.deepcopy(edge_evidence_index[evidence_id])
                for evidence_id in sorted(evidence_ids)
            ]

        return {
            "parent_edges": normalized_parent_edges,
            "spouse_edges": normalized_spouse_edges,
            "node_index": node_index,
            "edge_evidence_index": edge_evidence_index,
            "paths_by_id": paths_by_id,
        }

    # =========================================================
    # EVIDENCE HELPERS
    # =========================================================

    @staticmethod
    def _get_parent_evidence(
        evidence_index: Dict[str, Any],
        parent_id: str,
        child_id: str,
    ) -> List[Dict[str, Any]]:

        return copy.deepcopy(
            evidence_index["parent_edges"].get(
                (parent_id, child_id),
                [],
            )
        )

    @staticmethod
    def _get_spouse_evidence(
        evidence_index: Dict[str, Any],
        person_a: str,
        person_b: str,
    ) -> List[Dict[str, Any]]:

        key = tuple(sorted((person_a, person_b)))

        return copy.deepcopy(
            evidence_index["spouse_edges"].get(key, [])
        )

    def _find_spouses(
        self,
        evidence_index: Dict[str, Any],
        person_id: str,
    ) -> List[Tuple[str, Dict[str, Any]]]:

        result = []

        for key, evidence_list in evidence_index["spouse_edges"].items():

            if person_id not in key:
                continue

            spouse_id = (
                key[0]
                if key[1] == person_id
                else key[1]
            )

            for evidence in evidence_list:

                result.append((
                    spouse_id,
                    copy.deepcopy(evidence),
                ))

        return result

    def _resolve_family_side(
        self,
        parent: Dict[str, Any],
        source_fact: Dict[str, Any],
    ) -> str:

        gender = self._extract_node_gender(parent)

        if gender == "MALE":
            return "PATERNAL"

        if gender == "FEMALE":
            return "MATERNAL"

        legacy_side = source_fact.get("family_side")

        if legacy_side in self.VALID_FAMILY_SIDES:
            return legacy_side

        return "NOT_APPLICABLE"

    # =========================================================
    # STRUCTURAL PATH CLASSIFICATION
    # =========================================================

    def _classify_parent(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
        source_fact: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Direct parent:

            Ego <- Parent

        Pola traversal:
            UP

        Hanya edge PARENT_OF langsung yang dapat
        menghasilkan klasifikasi PARENT.
        """

        if len(nodes) != 2 or len(edges) != 1:
            return None

        ego = nodes[0]
        target = nodes[1]
        edge = edges[0]

        if not (
            edge["type"] == "PARENT_OF"
            and edge["direction"] == "UP"
        ):
            return None

        if edge["start_id"] != target["id"]:
            return None

        if edge["end_id"] != ego["id"]:
            return None

        family_side = self._resolve_family_side(
            target,
            source_fact,
        )

        return {
            "relationship_type_code": "PARENT",
            "parent": target,
            "parent_sibling": None,
            "relative": target,
            "family_side": family_side,
            "marital_relation": "NONE",
            "generation_distance": 1,
            "classification_source": "DIRECT_PARENT_OF_EDGE",
        }

    def _classify_sibling(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
    ) -> Optional[Dict[str, Any]]:
        """
        Sibling:
            Ego <- Parent -> Target
        """

        if len(nodes) != 3 or len(edges) != 2:
            return None

        parent = nodes[1]
        ego = nodes[0]
        target = nodes[2]

        if not (
            edges[0]["type"] == "PARENT_OF"
            and edges[0]["direction"] == "UP"
            and edges[1]["type"] == "PARENT_OF"
            and edges[1]["direction"] == "DOWN"
        ):
            return None

        parent_id = parent["id"]

        if edges[0]["start_id"] != parent_id:
            return None

        if edges[0]["end_id"] != ego["id"]:
            return None

        if edges[1]["start_id"] != parent_id:
            return None

        if edges[1]["end_id"] != target["id"]:
            return None

        return {
            "relationship_type_code": "SIBLING",
            "parent": parent,
            "parent_sibling": target,
            "relative": target,
            "family_side": "NOT_APPLICABLE",
            "marital_relation": "NONE",
            "classification_source": "GRAPH_STRUCTURE",
        }

    @staticmethod
    def _different_parents_on_path(nodes, directions):
        # On this path the two parent edges originate at different people.
        # This does not exclude a shared biological parent on another path.
        return (tuple(directions) == ("UP", "SPOUSE", "DOWN", "DOWN")
                and nodes[1]["id"] != nodes[-3]["id"])

    @staticmethod
    def _sibling_child_binding(fact, nodes):
        path = fact["path"]
        fact_id = fact.get("fact_id")
        source = fact.get("source_fact_id", fact_id)
        path_id = fact.get("path_id")
        if not all(isinstance(v, str) and v.strip() for v in (fact_id, source, path_id)):
            return False
        if fact_id != source and fact_id.split("::CANDIDATE::", 1) != [source, fact.get("relationship_type")]:
            return False
        ids = [node["id"] for node in nodes]
        if (path.get("path_id") != path_id or path.get("node_ids") != ids
                or path.get("source_fact_id", source) != source
                or fact.get("sibling_id", ids[2]) != ids[2]
                or fact.get("shared_parent_id", ids[1]) != ids[1]):
            return False
        if "sibling_gender" in fact and fact["sibling_gender"] != RelationshipAnalyzer._extract_node_gender(nodes[2]):
            return False
        for key, expected in (("sibling", ids[2]), ("parent", ids[1])):
            if key in fact and (not isinstance(fact[key], dict) or fact[key].get("id") != expected):
                return False
        for key, required in (("source_provenance", {"fact_id": fact_id, "source_fact_id": source,
                                                     "path_id": path_id, "path": path}),
                              ("provenance", {"fact_id": source, "path_id": path_id})):
            if key in fact:
                provenance = fact[key]
                if not isinstance(provenance, dict) or any(provenance.get(k) != v for k, v in required.items()):
                    return False
        return [edge.get("direction") for edge in path["edges"]] == ["UP", "DOWN", "DOWN"]

    def _classify_sibling_child(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
    ) -> Optional[Dict[str, Any]]:
        """
        Sibling's child:

            Ego <- Parent -> Sibling -> Child

        Pola traversal:
            UP, DOWN, DOWN

        Mengklasifikasikan anak dari saudara kandung ego.
        Tidak menentukan istilah partuturan.
        """

        if len(nodes) != 4 or len(edges) != 3:
            return None

        if not (
            edges[0]["type"] == "PARENT_OF"
            and edges[0]["direction"] == "UP"
            and edges[1]["type"] == "PARENT_OF"
            and edges[1]["direction"] == "DOWN"
            and edges[2]["type"] == "PARENT_OF"
            and edges[2]["direction"] == "DOWN"
        ):
            return None

        ego = nodes[0]
        parent = nodes[1]
        sibling = nodes[2]
        target = nodes[3]

        # Validasi orang tua -> ego
        if (
            edges[0]["start_id"] != parent["id"]
            or edges[0]["end_id"] != ego["id"]
        ):
            return None

        # Validasi orang tua -> saudara ego
        if (
            edges[1]["start_id"] != parent["id"]
            or edges[1]["end_id"] != sibling["id"]
        ):
            return None

        # Validasi saudara ego -> anak
        if (
            edges[2]["start_id"] != sibling["id"]
            or edges[2]["end_id"] != target["id"]
        ):
            return None

        return {
            "relationship_type_code": "SIBLING_CHILD",
            "parent": parent,
            "sibling": sibling,
            "relative": target,
            "family_side": "NOT_APPLICABLE",
            "marital_relation": "NONE",
            "generation_distance": 1,
            "classification_source": "GRAPH_STRUCTURE",
        }

    def _classify_parent_sibling(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
        source_fact: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:

        if len(nodes) < 4:
            return None

        if not (
            edges[0]["type"] == "PARENT_OF"
            and edges[0]["direction"] == "UP"
            and edges[1]["type"] == "PARENT_OF"
            and edges[1]["direction"] == "UP"
            and edges[2]["type"] == "PARENT_OF"
            and edges[2]["direction"] == "DOWN"
        ):
            return None

        parent = nodes[1]
        grandparent = nodes[2]
        blood_relative = nodes[3]

        if edges[0]["end_id"] != nodes[0]["id"]:
            return None

        if edges[0]["start_id"] != parent["id"]:
            return None

        if edges[1]["end_id"] != parent["id"]:
            return None

        if edges[1]["start_id"] != grandparent["id"]:
            return None

        if edges[2]["start_id"] != grandparent["id"]:
            return None

        if edges[2]["end_id"] != blood_relative["id"]:
            return None

        family_side = self._resolve_family_side(
            parent,
            source_fact,
        )

        # -----------------------------------------------------
        # BLOOD RELATIVE: saudara kandung orang tua
        # -----------------------------------------------------

        if len(nodes) == 4:

            return {
                "relationship_type_code": "PARENT_SIBLING",
                "parent": parent,
                "parent_sibling": blood_relative,
                "relative": blood_relative,
                "family_side": family_side,
                "marital_relation": "NONE",
                "generation_distance": 1,
                "classification_source": "GRAPH_STRUCTURE",
            }

        # -----------------------------------------------------
        # RELATIVE BY MARRIAGE: pasangan saudara orang tua
        # -----------------------------------------------------

        if (
            len(nodes) == 5
            and edges[3]["type"] == "MARRIED_TO"
            and edges[3]["direction"] == "SPOUSE"
        ):

            target = nodes[4]

            if not (
                edges[3]["start_id"] in {
                    blood_relative["id"],
                    target["id"],
                }
                and edges[3]["end_id"] in {
                    blood_relative["id"],
                    target["id"],
                }
            ):
                return None

            return {
                "relationship_type_code": "PARENT_SIBLING",
                "parent": parent,
                "parent_sibling": blood_relative,
                "relative": target,
                "family_side": family_side,
                "marital_relation": "BY_MARRIAGE",
                "spouse_id": target["id"],
                "generation_distance": 1,
                "classification_source": "GRAPH_STRUCTURE_MARRIAGE",
            }

        return None
    
    def _classify_parent_sibling_child(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
        source_fact: Dict[str, Any],
        evidence_index: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:

        if len(nodes) < 5:
            return None

        if not (
            edges[0]["type"] == "PARENT_OF"
            and edges[0]["direction"] == "UP"
            and edges[1]["type"] == "PARENT_OF"
            and edges[1]["direction"] == "UP"
            and edges[2]["type"] == "PARENT_OF"
            and edges[2]["direction"] == "DOWN"
        ):
            return None

        parent = nodes[1]
        grandparent = nodes[2]
        blood_relative = nodes[3]
        target = nodes[-1]

        if edges[0]["start_id"] != parent["id"]:
            return None

        if edges[0]["end_id"] != nodes[0]["id"]:
            return None

        if edges[1]["start_id"] != grandparent["id"]:
            return None

        if edges[1]["end_id"] != parent["id"]:
            return None

        if edges[2]["start_id"] != grandparent["id"]:
            return None

        if edges[2]["end_id"] != blood_relative["id"]:
            return None

        family_side = self._resolve_family_side(
            parent,
            source_fact,
        )

        if len(nodes) == 5:

            if not (
                edges[3]["type"] == "PARENT_OF"
                and edges[3]["direction"] == "DOWN"
            ):
                return None

            if edges[3]["start_id"] != blood_relative["id"]:
                return None

            if edges[3]["end_id"] != target["id"]:
                return None

            return {
                "relationship_type_code": "PARENT_SIBLING_CHILD",
                "parent": parent,
                "parent_sibling": blood_relative,
                "relative": target,
                "family_side": family_side,
                "marital_relation": "NONE",
                "classification_source": "GRAPH_STRUCTURE",
            }

        if len(nodes) == 6 and all(edge["direction"] == "DOWN" for edge in edges[3:]):
            return {"relationship_type_code": "COUSIN_CHILD", "parent": parent,
                    "parent_sibling": blood_relative, "relative": target, "family_side": family_side,
                    "generation_distance": 1, "marital_relation": "NONE",
                    "classification_source": "GRAPH_STRUCTURE"}

        if len(nodes) == 6 and edges[3]["direction"] == "DOWN" and edges[4]["direction"] == "SPOUSE":
            if self._ito_husband_roles(nodes):
                return None  # Let the affinal classifier handle this perspective.
            return {
                "relationship_type_code": "PARENT_SIBLING_CHILD_SPOUSE",
                "parent": parent, "parent_sibling": blood_relative, "relative": target,
                "family_side": family_side, "marital_relation": "BY_MARRIAGE",
                "classification_source": "GRAPH_STRUCTURE",
            }

        if len(nodes) == 6:

            if not (
                edges[3]["type"] == "MARRIED_TO"
                and edges[3]["direction"] == "SPOUSE"
                and edges[4]["type"] == "PARENT_OF"
                and edges[4]["direction"] == "DOWN"
            ):
                return None

            spouse = nodes[4]

            if edges[3]["start_id"] not in {
                blood_relative["id"],
                spouse["id"],
            }:
                return None

            if edges[3]["end_id"] not in {
                blood_relative["id"],
                spouse["id"],
            }:
                return None

            if edges[3]["start_id"] == edges[3]["end_id"]:
                return None

            if edges[4]["start_id"] != spouse["id"]:
                return None

            if edges[4]["end_id"] != target["id"]:
                return None

            blood_parent_evidence = self._get_parent_evidence(
                evidence_index,
                blood_relative["id"],
                target["id"],
            )

            spouse_parent_evidence = self._get_parent_evidence(
                evidence_index,
                spouse["id"],
                target["id"],
            )

            marriage_evidence = self._get_spouse_evidence(
                evidence_index,
                blood_relative["id"],
                spouse["id"],
            )

            if not (
                blood_parent_evidence
                and spouse_parent_evidence
                and marriage_evidence
            ):
                return None

            return {
                "relationship_type_code": "PARENT_SIBLING_CHILD",
                "parent": parent,
                "parent_sibling": blood_relative,
                "relative": target,
                "family_side": family_side,
                "marital_relation": "BY_MARRIAGE",
                "spouse_id": spouse["id"],
                "classification_source": "GRAPH_STRUCTURE_CROSS_PATH",
            }

        return None

    # =========================================================
    # LINEAL RELATIONSHIP CLASSIFICATION
    # =========================================================

    def _ito_husband_roles(self, nodes):
        return [self._extract_node_gender(nodes[i]) for i in (0, -2, -1)] == ["MALE", "FEMALE", "MALE"]

    def _classify_existing_affinal_rules(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
        sequence: Tuple[str, ...],
    ) -> Optional[Dict[str, Any]]:
        """Recognize graph paths for existing PT0xx affinal rules only.

        Every parent/sibling/spouse step is backed by a graph edge already
        verified in _validate_path.  We do not infer marriage from names,
        marga, or gender, and we do not invent cultural terms here.
        """
        if not nodes or len(nodes) != len(edges) + 1:
            return None

        pattern = tuple(sequence)
        genders = [self._extract_node_gender(n) for n in nodes]
        ego_gender, target_gender = genders[0], genders[-1]
        code = None
        family_side = "NOT_APPLICABLE"
        distance = 0
        marital = "BY_MARRIAGE"

        # ego -> spouse -> spouse's father or mother
        if pattern == ("SPOUSE", "UP"):
            if target_gender == "MALE":
                code = "SPOUSE_FATHER"
            elif target_gender == "FEMALE":
                code = "SPOUSE_MOTHER"
            distance = 1

        elif pattern in {("UP", "DOWN", "SPOUSE"), ("UP", "UP", "DOWN", "DOWN", "SPOUSE")}:
            if self._ito_husband_roles(nodes):
                code = "ITO_HUSBAND"

        # ego -> son/daughter -> child's spouse
        elif pattern == ("DOWN", "SPOUSE"):
            if ego_gender == "MALE" and genders[1] == "MALE" and target_gender == "FEMALE":
                code = "SON_WIFE"
            elif genders[1] == "FEMALE" and target_gender == "MALE":
                code = "DAUGHTER_HUSBAND"
            distance = 1

        # ego -> spouse -> parent -> spouse's sibling
        elif pattern == ("SPOUSE", "UP", "DOWN"):
            if ego_gender == "MALE" and genders[1] == "FEMALE" and target_gender == "MALE":
                code = "WIFE_BROTHER"
            elif ego_gender == "MALE" and genders[1] == "FEMALE" and target_gender == "FEMALE":
                code = "WIFE_SISTER"
            elif ego_gender == "FEMALE" and genders[1] == "MALE" and target_gender == "FEMALE":
                code = "HUSBAND_SISTER"
            distance = 0

        # ego -> spouse -> parent -> sibling -> sibling's spouse
        elif pattern == ("SPOUSE", "UP", "DOWN", "SPOUSE"):
            if (ego_gender == "MALE" and genders[1] == "FEMALE"
                    and genders[3] == "MALE" and target_gender == "FEMALE"):
                code = "WIFE_BROTHER_SPOUSE"
            elif (ego_gender == "FEMALE" and genders[1] == "MALE"
                  and genders[3] == "FEMALE" and target_gender == "MALE"):
                code = "HUSBAND_SISTER_SPOUSE"
            distance = 0

        # ego -> wife -> wife's parent -> wife's brother -> his child
        elif pattern == ("SPOUSE", "UP", "DOWN", "DOWN"):
            if ego_gender == "MALE" and genders[1] == "FEMALE" and genders[3] == "MALE":
                if target_gender == "MALE":
                    code = "WIFE_BROTHER_SON"
                elif target_gender == "FEMALE":
                    code = "WIFE_BROTHER_DAUGHTER"
            distance = 1

        # ego -> father/mother -> brother -> brother's daughter -> husband
        elif pattern == ("UP", "DOWN", "DOWN", "SPOUSE"):
            if genders[2] == "MALE" and genders[3] == "FEMALE" and target_gender == "MALE":
                code = "BROTHER_DAUGHTER_HUSBAND"
            distance = 1

        # ego -> wife -> wife's mother -> grandmother -> mother's brother
        elif pattern == ("SPOUSE", "UP", "UP", "DOWN"):
            if (ego_gender == "MALE" and genders[1] == "FEMALE"
                    and genders[2] == "FEMALE" and target_gender == "MALE"):
                code = "WIFE_MOTHER_BROTHER"
                family_side = "MATERNAL"
            distance = 1

        # ego -> mother -> maternal grandmother -> great-grandparent
        #    -> maternal grandmother's brother
        elif pattern == ("UP", "UP", "UP", "DOWN"):
            if ego_gender == "MALE" and genders[1] == "FEMALE" and genders[2] == "FEMALE" and target_gender == "MALE":
                code = "MATERNAL_GRANDMOTHER_BROTHER"
                family_side = "MATERNAL"
                marital = "NONE"
            distance = 2

        if code is None:
            return None

        return {
            "relationship_type_code": code,
            "parent": None,
            "parent_sibling": None,
            "sibling": None,
            "relative": nodes[-1],
            "family_side": family_side,
            "marital_relation": marital,
            "generation_distance": distance,
            "classification_source": f"VERIFIED_PATH:{code}",
        }

    def _classify_lineal_relationship(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
        sequence: Tuple[str, ...],
        source_fact: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Mengklasifikasikan hubungan leluhur dan keturunan.

        ANCESTOR:
            Ego <- Parent <- Grandparent <- Ancestor

            Traversal:
                UP
                UP, UP
                UP, UP, UP
                dan seterusnya.

        DESCENDANT:
            Ego -> Child -> Grandchild -> Descendant

            Traversal:
                DOWN
                DOWN, DOWN
                DOWN, DOWN, DOWN
                dan seterusnya.

        Ketentuan:
        - Hanya menerima edge PARENT_OF.
        - Tidak menerima SPOUSE.
        - Tidak menentukan istilah partuturan.
        - Generation distance dihitung dari jumlah edge.
        """

        if not isinstance(sequence, tuple):
            return None

        if len(sequence) < 1:
            return None

        if len(nodes) != len(edges) + 1:
            return None

        if len(sequence) != len(edges):
            return None

        # -----------------------------------------------------
        # VALIDASI PURE LINEAL PATH
        # -----------------------------------------------------

        if not all(
            edge.get("type") == "PARENT_OF"
            for edge in edges
        ):
            return None

        target = nodes[-1]
        ego = nodes[0]

        generation_distance = len(edges)

        # -----------------------------------------------------
        # ANCESTOR: TARGET ADALAH LELUHUR EGO
        # -----------------------------------------------------

        if all(direction == "UP" for direction in sequence):

            for index, edge in enumerate(edges):

                current_node = nodes[index]
                next_node = nodes[index + 1]

                if (
                    edge.get("start_id") != next_node.get("id")
                    or edge.get("end_id") != current_node.get("id")
                ):
                    return None

            # Relasi UP satu generasi tetap ditangani
            # oleh classifier PARENT yang sudah tersedia.
            if generation_distance == 1:
                return None

            family_side = self._resolve_family_side(nodes[1], source_fact)
            if generation_distance == 2 and self._extract_node_gender(nodes[1]) not in {"MALE", "FEMALE"}:
                family_side = "UNKNOWN"

            return {
                "relationship_type_code": "ANCESTOR",
                "parent": None,
                "ancestor": target,
                "descendant": None,
                "relative": target,
                "family_side": family_side,
                "marital_relation": "NONE",
                "generation_distance": generation_distance,
                "classification_source": "PURE_LINEAL_ANCESTOR_PATH",
            }

        # -----------------------------------------------------
        # DESCENDANT: TARGET ADALAH KETURUNAN EGO
        # -----------------------------------------------------

        if all(direction == "DOWN" for direction in sequence):

            for index, edge in enumerate(edges):

                current_node = nodes[index]
                next_node = nodes[index + 1]

                if (
                    edge.get("start_id") != current_node.get("id")
                    or edge.get("end_id") != next_node.get("id")
                ):
                    return None

            return {
                "relationship_type_code": "DESCENDANT",
                "parent": None,
                "ancestor": None,
                "descendant": target,
                "relative": target,
                "family_side": "NOT_APPLICABLE",
                "marital_relation": "NONE",
                "generation_distance": generation_distance,
                "classification_source": "PURE_LINEAL_DESCENDANT_PATH",
            }

        return None

    # =========================================================
    # LEGACY ROLE VALIDATION
    # =========================================================

    def _validate_legacy_role(
        self,
        source_fact: Dict[str, Any],
        classification: Dict[str, Any],
    ) -> None:

        relative_role = source_fact.get("relative_role")

        if relative_role == "GRAPH_PATH":
            return

        if relative_role not in {
            "PARENT_SIBLING",
            "PARENT_SIBLING_CHILD",
        }:
            raise RelationshipAnalysisError(
                f"relative_role tidak didukung: {relative_role}"
            )

        if classification["relationship_type_code"] != relative_role:
            raise RelationshipAnalysisError(
                "relative_role legacy tidak konsisten dengan struktur graph."
            )

        legacy_side = source_fact.get("family_side")
        actual_side = classification.get("family_side")

        if legacy_side not in self.VALID_FAMILY_SIDES:
            raise RelationshipAnalysisError(
                "family_side legacy tidak valid."
            )

        if (
            actual_side in self.VALID_FAMILY_SIDES
            and legacy_side != actual_side
        ):
            raise RelationshipAnalysisError(
                "family_side legacy bertentangan dengan gender orang tua."
            )

    # =========================================================
    # CROSS-PATH MAPPER EVIDENCE
    # =========================================================

    @staticmethod
    def _mapper_evidence_item(
        evidence: Dict[str, Any],
    ) -> Dict[str, Any]:

        return {
            "fact_id": evidence["fact_id"],
            "relationship_type": evidence["relationship_type"],
            "subject_id": evidence["subject_id"],
            "object_id": evidence["object_id"],
            "path_id": (
                evidence["path_ids"][0]
                if evidence.get("path_ids")
                else None
            ),
            "evidence_id": evidence["evidence_id"],
            "fact_id_type": evidence.get("fact_id_type"),
            "source_fact_ids": list(
                evidence.get("source_fact_ids", [])
            ),
        }

    def _build_mapper_evidence(
        self,
        classification: Dict[str, Any],
        source_fact: Dict[str, Any],
        evidence_index: Dict[str, Any],
    ) -> Dict[str, Any]:

        result = {
            "parent_sibling_id": None,
            "parent_sibling_spouse_id": None,
            "parent_sibling_spouse_evidence": None,
            "target_parent_evidence": [],
            "mapper_evidence_status": "NOT_APPLICABLE",
            "mapper_evidence_reason": None,
        }

        if (
            classification.get("relationship_type_code")
            != "PARENT_SIBLING_CHILD"
        ):
            return result

        parent_sibling = classification["parent_sibling"]
        target = classification["relative"]

        parent_sibling_id = parent_sibling["id"]
        target_id = target["id"]

        result["parent_sibling_id"] = parent_sibling_id

        blood_parent_evidence = self._get_parent_evidence(
            evidence_index,
            parent_sibling_id,
            target_id,
        )

        if not blood_parent_evidence:

            result["mapper_evidence_status"] = "INCOMPLETE"
            result["mapper_evidence_reason"] = (
                "Tidak ditemukan bukti PARENT_OF dari "
                "parent_sibling menuju target."
            )

            return result

        result["target_parent_evidence"] = [
            self._mapper_evidence_item(item) for item in blood_parent_evidence
        ]

        explicit_spouse_id = classification.get("spouse_id")

        if explicit_spouse_id:

            candidate_spouse_ids = [explicit_spouse_id]

        else:

            candidate_spouse_ids = sorted({
                spouse_id
                for spouse_id, _ in self._find_spouses(
                    evidence_index,
                    parent_sibling_id,
                )
            })

        valid_candidates = []

        for spouse_id in candidate_spouse_ids:

            if spouse_id == parent_sibling_id:
                continue

            marriage_evidence = self._get_spouse_evidence(
                evidence_index,
                parent_sibling_id,
                spouse_id,
            )

            spouse_parent_evidence = self._get_parent_evidence(
                evidence_index,
                spouse_id,
                target_id,
            )

            if not (
                marriage_evidence
                and spouse_parent_evidence
            ):
                continue

            valid_candidates.append({
                "spouse_id": spouse_id,
                "marriage_evidence": marriage_evidence,
                "blood_parent_evidence": blood_parent_evidence,
                "spouse_parent_evidence": spouse_parent_evidence,
            })

        if not valid_candidates:
            result["mapper_evidence_status"] = "BLOOD_PARENT_VERIFIED"
            result["mapper_evidence_reason"] = (
                "Relasi PARENT_OF dari saudara orang tua ke target terverifikasi. "
                "Bukti pasangan dan orang tua kedua belum lengkap."
            )

            return result

        if len(valid_candidates) > 1:

            result["mapper_evidence_status"] = "AMBIGUOUS"
            result["mapper_evidence_reason"] = (
                "Ditemukan lebih dari satu pasangan yang memenuhi "
                "bukti pernikahan dan hubungan orang tua target."
            )

            result["candidate_spouse_ids"] = [
                candidate["spouse_id"]
                for candidate in valid_candidates
            ]

            return result

        selected = valid_candidates[0]

        spouse_id = selected["spouse_id"]

        marriage_evidence = selected["marriage_evidence"]

        blood_parent_evidence = selected["blood_parent_evidence"]

        spouse_parent_evidence = selected["spouse_parent_evidence"]

        target_parent_evidence = (
            blood_parent_evidence
            + spouse_parent_evidence
        )

        unique_parent_evidence = {}

        for evidence in target_parent_evidence:

            evidence_id = evidence.get("evidence_id")

            if not evidence_id:
                continue

            unique_parent_evidence[evidence_id] = evidence

        if len(unique_parent_evidence) < 2:

            result["mapper_evidence_status"] = "INCOMPLETE"
            result["mapper_evidence_reason"] = (
                "Tidak ditemukan dua bukti PARENT_OF "
                "yang berbeda untuk kedua orang tua target."
            )

            return result

        selected_marriage = marriage_evidence[0]

        marriage_evidence_id = selected_marriage.get(
            "evidence_id"
        )

        if marriage_evidence_id in unique_parent_evidence:

            result["mapper_evidence_status"] = "INVALID_EVIDENCE"
            result["mapper_evidence_reason"] = (
                "Identitas bukti pernikahan digunakan ulang "
                "sebagai bukti hubungan orang tua-anak."
            )

            return result

        if (self._extract_node_gender(parent_sibling) == "FEMALE"
                and classification.get("family_side") == "PATERNAL"
                and self._extract_node_gender(target) == "MALE"):
            # Retain one original path per witness (marriage and both parent edges).
            witnesses = (selected_marriage, blood_parent_evidence[0], spouse_parent_evidence[0])
            support_ids = {item["path_ids"][0] for item in witnesses}
            support_ids.discard(source_fact.get("path_id"))
            result["supporting_family_paths"] = [
                evidence_index["paths_by_id"][pid] for pid in sorted(support_ids)
            ]

        result.update({
            "parent_sibling_id": parent_sibling_id,
            "parent_sibling_spouse_id": spouse_id,
            "parent_sibling_spouse_evidence": (
                self._mapper_evidence_item(
                    selected_marriage
                )
            ),
            "target_parent_evidence": [
                self._mapper_evidence_item(evidence)
                for evidence in sorted(
                    unique_parent_evidence.values(),
                    key=lambda item: item["evidence_id"],
                )
            ],
            "mapper_evidence_status": "COMPLETED",
            "mapper_evidence_reason": (
                "Bukti pernikahan dan kedua hubungan orang tua "
                "target berhasil diverifikasi dari seluruh path."
            ),
        })

        return result

    # =========================================================
    # BIRTH ORDER ANALYSIS
    # =========================================================

    def _analyze_parent_sibling_age(
        self,
        parent: Dict[str, Any],
        parent_sibling: Dict[str, Any],
        evidence_index: Dict[str, Any],
    ) -> Dict[str, Any]:

        parent_id = parent.get("id")
        relative_id = parent_sibling.get("id")

        result = {
            "analysis_status": "INCOMPLETE",
            "relative_age_to_parent": "UNKNOWN",
            "parent_birth_order": None,
            "relative_birth_order": None,
            "common_parent_id": None,
            "common_parent_ids": [],
            "reason": None,
        }

        if not parent_id or not relative_id:
            result["reason"] = "Identitas individu tidak lengkap."
            return result

        parent_edges = evidence_index["parent_edges"]

        parent_parent_ids = {
            start_id
            for start_id, end_id in parent_edges
            if end_id == parent_id
        }

        relative_parent_ids = {
            start_id
            for start_id, end_id in parent_edges
            if end_id == relative_id
        }

        common_parent_ids = (
            parent_parent_ids & relative_parent_ids
        )

        if not common_parent_ids:
            result["reason"] = (
                "Tidak ditemukan orang tua bersama untuk "
                "membandingkan birthOrder."
            )
            return result

        node_index = evidence_index["node_index"]

        # Hanya ayah biologis bersama yang digunakan.
        common_father_ids = []

        for common_parent_id in sorted(common_parent_ids):

            common_parent = node_index.get(common_parent_id)

            if (
                self._extract_node_gender(common_parent)
                == "MALE"
            ):
                common_father_ids.append(common_parent_id)

        if not common_father_ids:
            result["reason"] = (
                "Tidak ditemukan ayah bersama yang dapat "
                "diverifikasi dari Knowledge Graph."
            )
            return result

        result["common_parent_ids"] = common_father_ids

        # Jangan memilih ayah secara sembarangan.
        if len(common_father_ids) > 1:
            result["analysis_status"] = "AMBIGUOUS"
            result["reason"] = (
                "Ditemukan lebih dari satu kandidat ayah bersama. "
                "Analisis birthOrder tidak dapat menentukan "
                "satu ayah sebagai dasar perbandingan."
            )
            return result

        common_father_id = common_father_ids[0]

        parent_evidence = self._get_parent_evidence(
            evidence_index,
            common_father_id,
            parent_id,
        )

        relative_evidence = self._get_parent_evidence(
            evidence_index,
            common_father_id,
            relative_id,
        )

        if not parent_evidence or not relative_evidence:
            result["reason"] = (
                "Bukti hubungan PARENT_OF dari ayah bersama "
                "belum lengkap."
            )
            return result

        def extract_orders(
            evidence_list: List[Dict[str, Any]],
        ) -> Tuple[set, bool]:

            orders = set()
            invalid_values = False

            for item in evidence_list:

                properties = item.get("properties", {})

                if not isinstance(properties, dict):
                    invalid_values = True
                    continue

                raw_value = properties.get("birthOrder")

                if raw_value is None:
                    continue

                normalized = self._normalize_birth_order(raw_value)

                if normalized is None:
                    invalid_values = True
                    continue

                orders.add(normalized)

            return orders, invalid_values

        parent_orders, parent_invalid = extract_orders(
            parent_evidence
        )

        relative_orders, relative_invalid = extract_orders(
            relative_evidence
        )

        if len(parent_orders) > 1 or len(relative_orders) > 1:
            result["analysis_status"] = "DATA_CONFLICT"
            result["reason"] = (
                "Ditemukan beberapa nilai birthOrder berbeda "
                "untuk individu yang sama."
            )
            return result

        if (
            parent_invalid
            or relative_invalid
            or len(parent_orders) != 1
            or len(relative_orders) != 1
        ):
            result["reason"] = (
                "Data birthOrder salah satu atau kedua individu "
                "belum tersedia secara valid."
            )
            return result

        parent_order = next(iter(parent_orders))
        relative_order = next(iter(relative_orders))

        if parent_order == relative_order:
            result["analysis_status"] = "DATA_CONFLICT"
            result["reason"] = (
                "birthOrder ayah bersama menunjukkan urutan "
                "kelahiran yang sama untuk kedua individu."
            )
            return result

        result.update({
            "analysis_status": "COMPLETED",
            "relative_age_to_parent": (
                "OLDER"
                if relative_order < parent_order
                else "YOUNGER"
            ),
            "parent_birth_order": parent_order,
            "relative_birth_order": relative_order,
            "common_parent_id": common_father_id,
            "reason": (
                "Urutan kelahiran berhasil dibandingkan "
                "berdasarkan ayah biologis bersama."
            ),
        })

        return result

    # =========================================================
    # FACT CLASSIFICATION
    # =========================================================

    def _classify_fact(
        self,
        source_fact: Dict[str, Any],
        validated_path: Dict[str, Any],
        evidence_index: Dict[str, Any],
    ) -> Dict[str, Any]:

        path = validated_path["path"]
        nodes = validated_path["nodes"]
        edges = validated_path["edges"]
        sequence = validated_path["sequence"]

        classification = (
            self._classify_parent(
                nodes,
                edges,
                source_fact,
            )
            or self._classify_lineal_relationship(
                nodes,
                edges,
                sequence,
                source_fact,
            )
            or self._classify_sibling(nodes, edges)
            or self._classify_sibling_child(
                nodes,
                edges,
            )
            or self._classify_parent_sibling(
                nodes,
                edges,
                source_fact,
            )
            or self._classify_parent_sibling_child(
                nodes,
                edges,
                source_fact,
                evidence_index,
            )
            or self._classify_existing_affinal_rules(
                nodes,
                edges,
                sequence,
            )
        )
        if classification is None:
            if self._different_parents_on_path(nodes, sequence):
                raise RelationshipAnalysisError("Orang tua ego dan orang tua calon saudara pada jalur ini berbeda.")

            raise RelationshipAnalysisError(
                "Struktur graph valid, tetapi belum termasuk "
                "kategori hubungan struktural yang didukung "
                "RelationshipAnalyzer v1.3.0."
            )

        classified_code = classification["relationship_type_code"]
        if (classified_code in EXTENDED_FAMILY_CODES or classified_code in {"PARENT", "PARENT_SIBLING", "WIFE_BROTHER_SPOUSE", "ITO_HUSBAND", "COUSIN_CHILD"} or
                (classified_code == "DESCENDANT" and len(edges) <= 2)) and not bound_family_path(source_fact):
            raise RelationshipAnalysisError("Identitas atau provenance jalur keluarga tidak konsisten.")
        if classification["relationship_type_code"] == "SIBLING_CHILD" and not self._sibling_child_binding(source_fact, nodes):
            raise RelationshipAnalysisError("Identitas, arah atau provenance jalur anak saudara tidak konsisten.")

        if classification["relationship_type_code"] in {"WIFE_SISTER", "WIFE_BROTHER", "HUSBAND_SISTER_SPOUSE", "SON_WIFE"}:
            # Reject contradictions before the normalized path replaces the raw edge directions.
            raw = source_fact["path"]
            if (source_fact.get("path_id") != raw.get("path_id")
                    or raw.get("node_ids") != [node["id"] for node in nodes]
                    or any(edge.get("direction") != step for edge, step in zip(raw["edges"], sequence))):
                raise RelationshipAnalysisError("Identitas atau arah jalur perkawinan tidak konsisten.")

        self._validate_legacy_role(
            source_fact,
            classification,
        )

        structural_type = classification[
            "relationship_type_code"
        ]

        ego = nodes[0]
        target = nodes[-1]

        parent = classification.get("parent")

        parent_sibling = classification.get("parent_sibling")

        sibling = classification.get("sibling")

        family_side = classification["family_side"]

        ego_clan = ego.get("marga")
        target_clan = target.get("marga")

        normalized_ego_clan = self._normalize_clan(
            ego_clan
        )

        normalized_target_clan = self._normalize_clan(
            target_clan
        )

        if (
            normalized_ego_clan is None
            or normalized_target_clan is None
        ):
            same_clan = None

        else:
            same_clan = (
                normalized_ego_clan == normalized_target_clan
            )

        birth_order = {
            "analysis_status": "NOT_APPLICABLE",
            "relative_age_to_parent": "UNKNOWN",
            "parent_birth_order": None,
            "relative_birth_order": None,
            "common_parent_id": None,
            "reason": (
                "Tidak memerlukan analisis urutan kelahiran "
                "saudara orang tua."
            ),
        }

        if structural_type in {
            "PARENT_SIBLING",
            "PARENT_SIBLING_CHILD",
            "PARENT_SIBLING_CHILD_SPOUSE",
        }:
            birth_order = self._analyze_parent_sibling_age(
                parent,
                parent_sibling,
                evidence_index,
            )

        mapper_evidence = self._build_mapper_evidence(
            classification,
            source_fact,
            evidence_index,
        )

        # -----------------------------------------------------
        # OUTPUT FACT
        # -----------------------------------------------------

        result = {
            "fact_id": source_fact.get("fact_id"),

            "ego_id": ego["id"],
            "target_id": target["id"],

            "relationship_type_code": structural_type,

            "family_side": family_side,

            "lineage": family_side,

            "generation_distance": classification.get(
                "generation_distance",
                0,
            ),

            "relative_role": source_fact.get(
                "relative_role"
            ),

            "ego_gender": self._extract_node_gender(ego),

            "target_gender": self._extract_node_gender(target),

            "parent_gender": self._extract_node_gender(parent),

            "parent_sibling_gender": (
                self._extract_node_gender(parent_sibling)
                if parent_sibling is not None
                else None
            ),

            "ego_clan": ego_clan,
            "target_clan": target_clan,
            "same_clan": same_clan,

            "parent": copy.deepcopy(parent),

            "ancestor": (
                copy.deepcopy(classification["ancestor"])
                if classification.get("ancestor") is not None
                else None
            ),

            "descendant": (
                copy.deepcopy(classification["descendant"])
                if classification.get("descendant") is not None
                else None
            ),

            "parent_sibling": (
                copy.deepcopy(parent_sibling)
                if parent_sibling is not None
                else None
            ),

            "parent_sibling_id": (
                parent_sibling["id"]
                if parent_sibling is not None
                else None
            ),

            "sibling": (
                copy.deepcopy(sibling)
                if sibling is not None
                else None
            ),

            "sibling_id": (
                sibling["id"]
                if sibling is not None
                else None
            ),

            "sibling_gender": (
                self._extract_node_gender(sibling)
                if sibling is not None
                else None
            ),

            "relative": copy.deepcopy(target),

            "marital_relation": classification.get(
                "marital_relation",
                "NONE",
            ),

            "relative_age": (
                birth_order["relative_age_to_parent"]
                if structural_type in {
                    "PARENT_SIBLING",
                    "PARENT_SIBLING_CHILD",
                    "PARENT_SIBLING_CHILD_SPOUSE",
                }
                else "UNKNOWN"
            ),

            "relative_age_to_parent": birth_order[
                "relative_age_to_parent"
            ],

            "birth_order_analysis": birth_order,

            "parent_sibling_spouse_id": mapper_evidence[
                "parent_sibling_spouse_id"
            ],

            "parent_sibling_spouse_evidence": mapper_evidence[
                "parent_sibling_spouse_evidence"
            ],

            "target_parent_evidence": mapper_evidence[
                "target_parent_evidence"
            ],

            "supporting_family_paths": mapper_evidence.get("supporting_family_paths", []),

            "mapper_evidence_status": mapper_evidence[
                "mapper_evidence_status"
            ],

            "mapper_evidence_reason": mapper_evidence[
                "mapper_evidence_reason"
            ],

            "path_id": path.get("path_id"),

            "path": copy.deepcopy(path),

            "analysis_status": "ANALYZED",

            "metadata": {
                "classification": (
                    "COMMON_PARENT"
                    if structural_type == "SIBLING"
                    else structural_type
                ),

                "common_parent_id": (
                    parent.get("id")
                    if structural_type in {
                        "SIBLING",
                        "PARENT",
                    }
                    else birth_order.get("common_parent_id")
                ),

                "classification_source": classification[
                    "classification_source"
                ],

                "relationship_sequence": list(sequence),

                "evidence_scope": "MULTI_PATH",

                "evidence_identity": (
                    "ANALYZER_EDGE_EVIDENCE_ID"
                ),
            },

            "provenance": {
                "source": source_fact.get(
                    "retrieval_source",
                    "FamilyRetriever",
                ),

                "component": self.COMPONENT_NAME,

                "component_version": self.VERSION,

                "path_id": path.get("path_id"),

                "fact_id": source_fact.get("fact_id"),
            },
        }

        if structural_type == "COUSIN_CHILD":
            result["cousin_marriages"] = source_fact.get("cousin_marriages", [])
            # A paternal aunt's son may require a second path through her husband.
            result["cousin_parent_paths"] = [
                witness for witness in evidence_index["cousin_parent_paths"]
                if witness["path"]["node_ids"][:4] == path["node_ids"][:4]
                and witness["path"]["node_ids"][-2:] == path["node_ids"][-2:]
            ]
        return result

    # =========================================================
    # UNRESOLVED RESULT
    # =========================================================

    @staticmethod
    def _build_unresolved(
        source_fact: Dict[str, Any],
        index: int,
        status: str,
        reason: str,
    ) -> Dict[str, Any]:

        return {
            "index": index,
            "fact_id": source_fact.get("fact_id"),
            "status": status,
            "reason": reason,
            "source_fact": copy.deepcopy(source_fact),
        }

    # =========================================================
    # PUBLIC API
    # =========================================================

    def analyze(
        self,
        retrieval_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not isinstance(retrieval_result, dict):

            raise TypeError(
                "retrieval_result harus berupa dictionary."
            )

        if retrieval_result.get("success") is not True:

            return {
                "success": False,
                "status": "RETRIEVAL_FAILED",

                "message": (
                    "Analisis tidak dijalankan karena FamilyRetriever gagal."
                ),

                "facts": [],
                "unresolved_facts": [],

                "summary": {
                    "input_count": 0,
                    "validated_count": 0,
                    "analyzed_count": 0,
                    "unresolved_count": 0,
                    "relationship_counts": {},
                },

                "provenance": {
                    "component": self.COMPONENT_NAME,
                    "component_version": self.VERSION,
                },
            }

        source_facts = retrieval_result.get(
            "facts",
            [],
        )

        if not isinstance(source_facts, list):

            raise RelationshipAnalysisError(
                "retrieval_result.facts harus berupa list."
            )

        # -----------------------------------------------------
        # STAGE 1: VALIDASI SELURUH PATH
        # -----------------------------------------------------

        validated_facts = []
        unresolved_facts = []

        seen_fact_ids = set()

        for index, source_fact in enumerate(source_facts):

            if not isinstance(source_fact, dict):

                unresolved_facts.append(
                    self._build_unresolved(
                        {},
                        index,
                        "INVALID_FACT",
                        "Fact bukan dictionary.",
                    )
                )

                continue

            fact_id = source_fact.get("fact_id")

            if (
                self._is_non_empty_string(fact_id)
                and fact_id in seen_fact_ids
            ):

                unresolved_facts.append(
                    self._build_unresolved(
                        source_fact,
                        index,
                        "DUPLICATE_FACT",
                        "fact_id ditemukan lebih dari satu kali.",
                    )
                )

                continue

            if self._is_non_empty_string(fact_id):
                seen_fact_ids.add(fact_id)

            try:

                path, nodes, edges, sequence = (
                    self._validate_path(source_fact)
                )

                validated_facts.append({
                    "source_fact": source_fact,
                    "path": path,
                    "nodes": nodes,
                    "edges": edges,
                    "sequence": sequence,
                    "index": index,
                })

            except RelationshipAnalysisError as exc:

                unresolved_facts.append(
                    self._build_unresolved(
                        source_fact,
                        index,
                        "INVALID_PATH",
                        str(exc),
                    )
                )

        # -----------------------------------------------------
        # STAGE 2: AGREGASI BUKTI LINTAS PATH
        # -----------------------------------------------------

        evidence_index = self._build_evidence_index(
            validated_facts
        )

        # -----------------------------------------------------
        # STAGE 3: KLASIFIKASI STRUKTURAL
        # -----------------------------------------------------

        evidence_index["cousin_parent_paths"] = [
            item["source_fact"] for item in validated_facts
            if item["sequence"] == ("UP", "UP", "DOWN", "SPOUSE", "DOWN", "DOWN")
        ]
        analyzed_facts = []

        for item in validated_facts:

            source_fact = item["source_fact"]

            try:

                analyzed = self._classify_fact(
                    source_fact=source_fact,
                    validated_path=item,
                    evidence_index=evidence_index,
                )

                analyzed_facts.append(analyzed)

            except RelationshipAnalysisError as exc:

                unresolved_facts.append(
                    self._build_unresolved(
                        source_fact,
                        item["index"],
                        "UNRESOLVED",
                        str(exc),
                    )
                )

        # -----------------------------------------------------
        # STAGE 4: SUMMARY
        # -----------------------------------------------------

        relationship_counts = {}

        for fact in analyzed_facts:

            relationship_type = fact[
                "relationship_type_code"
            ]

            relationship_counts[relationship_type] = (
                relationship_counts.get(
                    relationship_type,
                    0,
                ) + 1
            )

        if analyzed_facts and unresolved_facts:
            status = "PARTIALLY_ANALYZED"

        elif analyzed_facts:
            status = "ANALYSIS_COMPLETED"

        elif unresolved_facts:
            status = "ANALYSIS_INCOMPLETE"

        else:
            status = "NO_RELATIONSHIPS_FOUND"

        direct_relation = None

        if relationship_counts and len(relationship_counts) == 1:

            direct_relation = next(
                iter(relationship_counts)
            )

        # -----------------------------------------------------
        # STAGE 5: EVIDENCE SUMMARY
        # -----------------------------------------------------

        mapper_evidence_counts = {}

        for fact in analyzed_facts:

            evidence_status = fact.get(
                "mapper_evidence_status",
                "NOT_APPLICABLE",
            )

            mapper_evidence_counts[evidence_status] = (
                mapper_evidence_counts.get(
                    evidence_status,
                    0,
                ) + 1
            )

        # -----------------------------------------------------
        # STAGE 6: PROVENANCE
        # -----------------------------------------------------

        result = {
            "success": True,

            "status": status,

            "ego": copy.deepcopy(
                retrieval_result.get("ego")
            ),

            "facts": analyzed_facts,

            "unresolved_facts": unresolved_facts,

            "direct_relation": direct_relation,

            "summary": {
                "input_count": len(source_facts),

                "validated_count": len(validated_facts),

                "analyzed_count": len(analyzed_facts),

                "unresolved_count": len(unresolved_facts),

                "relationship_counts": relationship_counts,

                "mapper_evidence_counts": mapper_evidence_counts,
            },

            "evidence_summary": {
                "parent_relationship_count": len(
                    evidence_index["parent_edges"]
                ),

                "marriage_relationship_count": len(
                    evidence_index["spouse_edges"]
                ),

                "unique_edge_evidence_count": len(
                    evidence_index["edge_evidence_index"]
                ),

                "unique_node_count": len(
                    evidence_index["node_index"]
                ),

                "aggregation_scope": "ALL_VALIDATED_PATHS",

                "evidence_identity": (
                    "ANALYZER_EDGE_EVIDENCE_ID"
                ),
            },

            "provenance": {
                "source": "FamilyRetriever",

                "component": self.COMPONENT_NAME,

                "component_version": self.VERSION,

                "upstream": copy.deepcopy(
                    retrieval_result.get(
                        "provenance",
                        {},
                    )
                ),
            },
        }

        logger.info(
            "Relationship analysis selesai: "
            "input=%s | validated=%s | analyzed=%s | "
            "unresolved=%s | mapper_evidence=%s | status=%s",

            len(source_facts),

            len(validated_facts),

            len(analyzed_facts),

            len(unresolved_facts),

            mapper_evidence_counts,

            status,
        )

        logger.debug(
            "Relationship analysis audit: analyzed=%s unresolved=%s",
            len(analyzed_facts), len(unresolved_facts),
        )
        return result
