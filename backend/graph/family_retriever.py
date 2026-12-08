
"""
TuturIn - Family Graph Retriever
Version: 2.1.0

Responsibilities:
1. Retrieve family paths from Neo4j.
2. Support parent-child and spouse relationships.
3. Preserve complete node and edge information.
4. Preserve original relationship direction and birthOrder.
5. Support single-target and ego-centered retrieval.
6. Preserve multiple independent paths.
7. Detect retrieval result truncation.
8. Preserve stable path and fact identities.
9. Preserve retrieval provenance.
10. Never infer cultural kinship terms.

Graph structure:
    (:Person)-[:PARENT_OF]->(:Person)
    (:Person)-[:MARRIED_TO]-(:Person)

Traversal direction:
    UP      : child -> parent
    DOWN    : parent -> child
    SPOUSE  : spouse -> spouse
"""

from __future__ import annotations

import hashlib
import json
import logging
import re

from typing import Any, Dict, List, Optional

try:
    from neo4j.exceptions import DriverError, Neo4jError
except ImportError:
    # Impor untuk unit-test offline tetap dapat digunakan; koneksi riil
    # memerlukan paket neo4j dari requirements.txt.
    class DriverError(Exception):
        pass

    class Neo4jError(Exception):
        pass

from config import (
    GRAPH_CONFIG,
    NEO4J_CONFIG,
)


logger = logging.getLogger(__name__)


class FamilyRetrievalError(Exception):
    """Error raised during family graph retrieval."""


class FamilyRetriever:

    COMPONENT_NAME = "TuturIn Family Graph Retriever"
    VERSION = "2.1.0"

    DEFAULT_MAX_RESULTS = 200
    DEFAULT_SPOUSE_RELATIONSHIP = "MARRIED_TO"

    def __init__(
        self,
        connection,
        max_results: int = DEFAULT_MAX_RESULTS,
    ):

        if connection is None:
            raise ValueError(
                "Koneksi Neo4j wajib diberikan."
            )

        if (
            not isinstance(max_results, int)
            or isinstance(max_results, bool)
            or max_results < 1
        ):
            raise ValueError(
                "max_results harus berupa integer positif."
            )

        self.connection = connection
        self.max_results = max_results

        self.person_label = GRAPH_CONFIG.person_label
        self.id_property = GRAPH_CONFIG.person_id_property
        self.name_property = GRAPH_CONFIG.person_name_property
        self.gender_property = GRAPH_CONFIG.person_gender_property
        self.clan_property = GRAPH_CONFIG.person_clan_property

        self.generation_property = (
            GRAPH_CONFIG.person_generation_property
        )

        self.parent_relationship = (
            GRAPH_CONFIG.parent_relationship
        )

        self.spouse_relationship = (
            getattr(
                GRAPH_CONFIG,
                "spouse_relationship",
                None,
            )
            or self.DEFAULT_SPOUSE_RELATIONSHIP
        )

        self.max_depth = GRAPH_CONFIG.max_traversal_depth

        self._validate_configuration()

        logger.info(
            "%s berhasil diinisialisasi. Version=%s",
            self.COMPONENT_NAME,
            self.VERSION,
        )

    # =========================================================
    # CONFIGURATION VALIDATION
    # =========================================================

    def _validate_configuration(self):

        identifiers = {
            "person_label": self.person_label,
            "id_property": self.id_property,
            "name_property": self.name_property,
            "gender_property": self.gender_property,
            "clan_property": self.clan_property,
            "generation_property": self.generation_property,
            "parent_relationship": self.parent_relationship,
            "spouse_relationship": self.spouse_relationship,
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

        if (
            self.parent_relationship
            == self.spouse_relationship
        ):
            raise ValueError(
                "Relasi orang tua dan pasangan tidak boleh sama."
            )

        if (
            not isinstance(self.max_depth, int)
            or isinstance(self.max_depth, bool)
            or not 1 <= self.max_depth <= 20
        ):
            raise ValueError(
                "max_traversal_depth harus berada pada rentang 1-20."
            )

    # =========================================================
    # INPUT VALIDATION
    # =========================================================

    @staticmethod
    def _validate_person_id(
        person_id: str,
        field_name: str,
    ) -> str:

        if (
            not isinstance(person_id, str)
            or not person_id.strip()
        ):
            raise ValueError(
                f"{field_name} harus berupa string nonkosong."
            )

        return person_id.strip()

    # =========================================================
    # NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_gender(
        value: Any,
    ) -> Optional[str]:

        if value is None:
            return None

        value = str(value).strip().lower()

        male_values = {
            "male",
            "laki-laki",
            "laki laki",
            "pria",
        }

        female_values = {
            "female",
            "perempuan",
            "wanita",
        }

        if value in male_values:
            return "MALE"

        if value in female_values:
            return "FEMALE"

        return None

    def _normalize_person(
        self,
        node,
    ) -> Dict[str, Any]:

        properties = dict(node)

        person_id = properties.get(
            self.id_property
        )

        if (
            person_id is None
            or not str(person_id).strip()
        ):
            raise FamilyRetrievalError(
                "Ditemukan node individu tanpa ID."
            )

        gender = properties.get(
            self.gender_property
        )

        return {
            "id": person_id,

            "name": properties.get(
                self.name_property
            ),

            "gender": gender,

            "normalized_gender": self._normalize_gender(
                gender
            ),

            "marga": properties.get(
                self.clan_property
            ),

            "generasi": properties.get(
                self.generation_property
            ),

            "properties": properties,
        }

    # =========================================================
    # PERSON RETRIEVAL
    # =========================================================

    def _get_person(
        self,
        session,
        person_id: str,
    ) -> Optional[Dict[str, Any]]:

        query = f"""
        MATCH (person:{self.person_label})
        WHERE person.{self.id_property} = $person_id
        RETURN person
        LIMIT 1
        """

        record = session.run(
            query,
            person_id=person_id,
        ).single()

        if record is None:
            return None

        return self._normalize_person(
            record["person"]
        )

    # =========================================================
    # PATH QUERY
    # =========================================================

    def _build_path_query(self, *, raw_paths=False) -> str:
        """
        Retrieve paths from ego to target.

        The query retrieves one additional record beyond
        max_results to detect possible result truncation.

        The additional record is not passed to inference.
        """

        traversal = f"""
        MATCH (ego:{self.person_label})
        WHERE ego.{self.id_property} = $ego_id

        MATCH (target:{self.person_label})

        WHERE
            target.{self.id_property} <> $ego_id
            AND (
                $target_id IS NULL
                OR target.{self.id_property} = $target_id
            )

        MATCH path =
            (ego)-[
                :{self.parent_relationship}
                |{self.spouse_relationship}
                *1..{self.max_depth}
            ]-(target)

        WITH
            ego,
            target,
            path,
            nodes(path) AS path_nodes,
            relationships(path) AS path_relationships

        WHERE all(
            node IN path_nodes
            WHERE single(
                other IN path_nodes
                WHERE other = node
            )
        )

        """
        if raw_paths:
            return traversal + "RETURN path LIMIT $query_limit"

        return traversal + f"""
        RETURN
            path_nodes AS path_nodes,

            [
                relationship IN path_relationships |
                {{
                    type: type(relationship),

                    start_id:
                        startNode(relationship).{self.id_property},

                    end_id:
                        endNode(relationship).{self.id_property},

                    properties:
                        properties(relationship)
                }}
            ] AS path_relationships,

            length(path) AS path_length

        LIMIT $query_limit
        """

    def _read_pair(self, session, ego_id, target_id):
        """Read endpoint metadata and bounded paths in one database round trip."""
        query = f"""
        UNWIND [$ego_id, $target_id] AS person_id
        CALL (person_id) {{
            OPTIONAL MATCH (person:{self.person_label} {{{self.id_property}: person_id}})
            RETURN person LIMIT 1
        }}
        RETURN person_id, person, null AS edge_table, null AS routes
        UNION ALL
        CALL () {{ {self._build_path_query(raw_paths=True)} }}
        WITH collect(path) AS paths
        CALL (paths) {{
            UNWIND paths AS p
            UNWIND relationships(p) AS r
            WITH DISTINCT r
            RETURN collect([elementId(r), properties(startNode(r)), properties(endNode(r)),
                            type(r), properties(r)]) AS edge_table
        }}
        RETURN null AS person_id, null AS person, edge_table,
               [p IN paths | [r IN relationships(p) | elementId(r)]] AS routes
        """
        people = {}
        edge_table, routes = [], []
        for row in session.run(query, ego_id=ego_id, target_id=target_id,
                               query_limit=self.max_results + 1):
            if row["person_id"] is None:
                edge_table, routes = row["edge_table"], row["routes"]
            elif row["person"] is not None:
                people[row["person_id"]] = self._normalize_person(row["person"])
        return people.get(ego_id), people.get(target_id), edge_table, routes

    def _expand_routes(self, ego_id, edge_table, routes):
        """Restore ordered paths. Physical relationship keys are local to this query only."""
        edges = {}
        for key, start, end, kind, props in edge_table:
            edge = {"type": kind, "start_id": start.get(self.id_property),
                    "end_id": end.get(self.id_property), "properties": props}
            edges[key] = (start, end, edge)
        for route in routes:
            current = ego_id
            nodes, relationships = [], []
            for key in route:
                start, end, edge = edges[key]
                if current == edge["start_id"]:
                    source, destination = start, end
                elif current == edge["end_id"]:
                    source, destination = end, start
                else:
                    raise FamilyRetrievalError("Urutan edge tidak sesuai dengan jalur graph.")
                if not nodes:
                    nodes.append(source)
                nodes.append(destination)
                relationships.append(edge)
                current = destination.get(self.id_property)
            yield {"path_nodes": nodes, "path_relationships": relationships}

    def _paired_segments(self, session, ego_id, target_id):
        """Fetch complete halves at the unique midpoint of each bounded simple path."""
        rels = f":{self.parent_relationship}|{self.spouse_relationship}"
        half = self.max_depth // 2
        query = f"""
        MATCH (ego:{self.person_label} {{{self.id_property}: $ego_id}}),
              (target:{self.person_label} {{{self.id_property}: $target_id}})
        MATCH left_path=(ego)-[{rels}*0..{half}]-(pivot)
        WHERE all(n IN nodes(left_path) WHERE single(x IN nodes(left_path) WHERE n=x))
        WITH target, pivot, collect(left_path) AS prefixes
        MATCH right_path=(target)-[{rels}*1..{self.max_depth - half}]-(pivot)
        WHERE all(n IN nodes(right_path) WHERE single(x IN nodes(right_path) WHERE n=x))
        WITH prefixes, collect(right_path) AS suffixes
        UNWIND (
            [p IN prefixes WHERE any(q IN suffixes WHERE
                length(q)-length(p) IN [0,1] AND length(q)+length(p) <= $depth
                AND none(n IN nodes(p)[..-1] WHERE n IN nodes(q)))
                | {{side: 'left', segment: p}}] +
            [q IN suffixes WHERE any(p IN prefixes WHERE
                length(q)-length(p) IN [0,1] AND length(q)+length(p) <= $depth
                AND none(n IN nodes(p)[..-1] WHERE n IN nodes(q)))
                | {{side: 'right', segment: q}}]
        ) AS item
        WITH item.side AS side, item.segment AS segment
        RETURN side, nodes(segment) AS path_nodes,
            [n IN nodes(segment) | elementId(n)] AS node_keys,
            [r IN relationships(segment) | {{
                type: type(r), start_id: startNode(r).{self.id_property},
                end_id: endNode(r).{self.id_property}, properties: properties(r)
            }}] AS path_relationships
        LIMIT $query_limit
        """
        return list(session.run(query, ego_id=ego_id, target_id=target_id,
                                depth=self.max_depth, query_limit=self.max_results + 1))

    def _join_segments(self, segments):
        """A path of length n splits after floor(n/2) edges, including n=1."""
        pivots = {}
        for row in segments:
            pivot = row["node_keys"][-1]
            halves = pivots.setdefault(pivot, {"left": [], "right": []})
            halves[row["side"]].append(row)
        for halves in pivots.values():
            for left in halves["left"]:
                prefix = left["node_keys"]
                used = set(prefix[:-1])
                for right in halves["right"]:
                    suffix = right["node_keys"]
                    if len(suffix) - len(prefix) not in (0, 1):
                        continue
                    if len(prefix) + len(suffix) - 2 > self.max_depth or used.intersection(suffix):
                        continue
                    yield {
                        "path_nodes": left["path_nodes"] + right["path_nodes"][-2::-1],
                        "path_relationships": left["path_relationships"] + right["path_relationships"][::-1],
                    }

    # =========================================================
    # EDGE NORMALIZATION
    # =========================================================

    def _normalize_edge(
        self,
        edge: Dict[str, Any],
        current_id: str,
    ) -> Dict[str, Any]:

        if not isinstance(edge, dict):
            raise FamilyRetrievalError(
                "Format relationship tidak valid."
            )

        relationship_type = edge.get("type")

        start_id = edge.get("start_id")
        end_id = edge.get("end_id")

        if (
            relationship_type
            not in {
                self.parent_relationship,
                self.spouse_relationship,
            }
        ):
            raise FamilyRetrievalError(
                "Ditemukan tipe relationship yang tidak didukung."
            )

        if start_id is None or end_id is None:
            raise FamilyRetrievalError(
                "Relationship tidak memiliki start_id atau end_id."
            )

        if start_id == end_id:
            raise FamilyRetrievalError(
                "Self-referencing relationship tidak valid."
            )

        if current_id == start_id:
            next_id = end_id

        elif current_id == end_id:
            next_id = start_id

        else:
            raise FamilyRetrievalError(
                "Arah relationship tidak sesuai dengan jalur graph."
            )

        if relationship_type == self.parent_relationship:
            canonical_type = "PARENT_OF"

            if current_id == start_id:
                direction = "DOWN"
            else:
                direction = "UP"

        else:
            canonical_type = "MARRIED_TO"
            direction = "SPOUSE"

        properties = edge.get(
            "properties",
            {},
        )

        if not isinstance(properties, dict):
            raise FamilyRetrievalError(
                "Properti relationship harus berupa dictionary."
            )

        return {
            "type": canonical_type,
            "source_type": relationship_type,

            "direction": direction,

            "from_id": current_id,
            "to_id": next_id,

            # Original Neo4j relationship direction.
            "start_id": start_id,
            "end_id": end_id,

            # Preserve birthOrder and other properties.
            "properties": dict(properties),
        }

    # =========================================================
    # PATH IDENTITY
    # =========================================================

    @classmethod
    def path_identity(cls, node_ids, edges):
        identity = [{"type": edge.get("source_type", edge["type"]),
                     "start_id": edge["start_id"], "end_id": edge["end_id"],
                     "properties": edge.get("properties", {})} for edge in edges]
        return "PATH-" + cls._stable_hash({"node_ids": node_ids, "edges": identity})

    @classmethod
    def fact_identity(cls, ego_id, target_id, path_id):
        return "FACT-" + cls._stable_hash({"ego_id": ego_id, "target_id": target_id, "path_id": path_id})

    @staticmethod
    def _stable_hash(value: Any) -> str:
        """
        Generate deterministic SHA-256 identity.
        """

        serialized = json.dumps(
            value,
            sort_keys=True,
            ensure_ascii=False,
            default=str,
            separators=(",", ":"),
        )

        return hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest().upper()

    # =========================================================
    # PATH NORMALIZATION
    # =========================================================

    def _normalize_path(
        self,
        path_nodes: List[Any],
        path_relationships: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        if (
            not isinstance(path_nodes, (list, tuple))
            or not isinstance(path_relationships, (list, tuple))
        ):
            raise FamilyRetrievalError(
                "Node dan relationship path harus berupa list."
            )

        normalized_nodes = [
            self._normalize_person(node)
            for node in path_nodes
        ]

        if len(normalized_nodes) < 2:
            raise FamilyRetrievalError(
                "Path harus memiliki minimal dua individu."
            )

        node_ids = [
            node["id"]
            for node in normalized_nodes
        ]

        if len(set(node_ids)) != len(node_ids):
            raise FamilyRetrievalError(
                "Path mengandung individu yang berulang."
            )

        if (
            len(path_relationships)
            != len(node_ids) - 1
        ):
            raise FamilyRetrievalError(
                "Jumlah relationship tidak sesuai dengan jumlah node."
            )

        edges = []
        relationship_sequence = []

        for index, raw_edge in enumerate(
            path_relationships
        ):

            current_id = node_ids[index]

            edge = self._normalize_edge(
                raw_edge,
                current_id,
            )

            if edge["to_id"] != node_ids[index + 1]:
                raise FamilyRetrievalError(
                    "Urutan edge tidak sesuai dengan urutan node."
                )

            edges.append(edge)

            relationship_sequence.append(
                edge["direction"]
            )

        path_id = self.path_identity(node_ids, edges)

        return {
            "path_id": path_id,

            "node_ids": node_ids,

            "nodes": normalized_nodes,

            "relationship_sequence": (
                relationship_sequence
            ),

            "path_length": len(edges),

            "edges": edges,
        }

    # =========================================================
    # FAMILY SIDE METADATA
    # =========================================================

    @staticmethod
    def _determine_family_side(
        path: Dict[str, Any],
    ) -> str:
        """
        Determine the family side from the first
        parent reached by moving upward from ego.

        This is structural metadata only.
        It does not infer cultural kinship terms.
        """

        directions = path["relationship_sequence"]
        nodes = path["nodes"]

        if not directions:
            return "UNKNOWN"

        if directions[0] != "UP":
            return "NOT_APPLICABLE"

        if len(nodes) < 2:
            return "UNKNOWN"

        parent_gender = nodes[1].get(
            "normalized_gender"
        )

        if parent_gender == "MALE":
            return "PATERNAL"

        if parent_gender == "FEMALE":
            return "MATERNAL"

        return "UNKNOWN"

    # =========================================================
    # FACT CREATION
    # =========================================================

    def _attach_cousin_marriages(self, session, facts):
        cousins = {}
        for fact in facts:
            if fact["relationship_sequence"] == ["UP", "UP", "DOWN", "DOWN", "DOWN"]:
                cousin_id = fact["path"]["node_ids"][-2]
                cousins.setdefault(cousin_id, []).append(fact)
                fact["cousin_marriages"] = []
        if not cousins:
            return
        query = f"""
        MATCH (c:{self.person_label})-[r:{self.spouse_relationship}]-(s:{self.person_label})
        WHERE c.{self.id_property} IN $ids
        RETURN c, s, {{type:type(r), start_id:startNode(r).{self.id_property},
                      end_id:endNode(r).{self.id_property}, properties:properties(r)}} AS edge
        ORDER BY c.{self.id_property}, s.{self.id_property}
        """
        for row in session.run(query, ids=list(cousins)):
            path = self._normalize_path([row["c"], row["s"]], [row["edge"]])
            cousin_id = path["node_ids"][0]
            witness = self._create_fact(cousin_id, path)
            for fact in cousins[cousin_id]:
                fact["cousin_marriages"].append(witness)

    def _create_fact(
        self,
        ego_id: str,
        path: Dict[str, Any],
    ) -> Dict[str, Any]:

        relative = path["nodes"][-1]

        fact_id = self.fact_identity(ego_id, relative["id"], path["path_id"])

        return {
            "fact_id": fact_id,

            "ego_id": ego_id,

            "target_id": relative["id"],

            # Structural metadata, not cultural conclusions.
            "family_side": self._determine_family_side(
                path
            ),

            "relative_role": "GRAPH_PATH",

            "path": path,

            "path_id": path["path_id"],

            "relative": relative,

            "relationship_sequence": (
                path["relationship_sequence"]
            ),

            # Raw relationship evidence remains available
            # through path.edges.
            "retrieval_source": "NEO4J",
        }

    # =========================================================
    # SUMMARY
    # =========================================================

    @staticmethod
    def _build_summary(
        facts: List[Dict[str, Any]],
        truncated: bool = False,
        retrieved_count: Optional[int] = None,
        max_results: Optional[int] = None,
    ) -> Dict[str, Any]:

        unique_people = {
            fact["target_id"]
            for fact in facts
        }

        return {
            "total_facts": len(facts),

            "unique_people": len(unique_people),

            "paternal_facts": sum(
                1
                for fact in facts
                if fact["family_side"] == "PATERNAL"
            ),

            "maternal_facts": sum(
                1
                for fact in facts
                if fact["family_side"] == "MATERNAL"
            ),

            "not_applicable_facts": sum(
                1
                for fact in facts
                if fact["family_side"] == "NOT_APPLICABLE"
            ),

            "unknown_family_side": sum(
                1
                for fact in facts
                if fact["family_side"] == "UNKNOWN"
            ),

            "truncated": truncated,

            "retrieved_count": (
                retrieved_count
                if retrieved_count is not None
                else len(facts)
            ),

            "max_results": max_results,
        }

    # =========================================================
    # PROVENANCE
    # =========================================================

    def _provenance(
        self,
        ego_id: Optional[str] = None,
        target_id: Optional[str] = None,
    ) -> Dict[str, Any]:

        return {
            "source": "NEO4J",

            "database": NEO4J_CONFIG.database,

            "component": self.COMPONENT_NAME,

            "component_version": self.VERSION,

            "ego_id": ego_id,

            "target_id": target_id,

            "relationships": [
                self.parent_relationship,
                self.spouse_relationship,
            ],
            "relationship_type_map": {
                self.parent_relationship: "PARENT_OF",
                self.spouse_relationship: "MARRIED_TO",
            },

            "max_depth": self.max_depth,

            "max_results": self.max_results,

            "traversal_mode": (
                "TARGET_SPECIFIC"
                if target_id is not None
                else "EGO_CENTERED"
            ),
        }

    # =========================================================
    # RESULT BUILDER
    # =========================================================

    def _build_result(
        self,
        ego: Dict[str, Any],
        target: Optional[Dict[str, Any]],
        ego_id: str,
        target_id: Optional[str],
        facts: List[Dict[str, Any]],
        status: str,
        message: str,
        success: bool = True,
        truncated: bool = False,
        retrieved_count: Optional[int] = None,
    ) -> Dict[str, Any]:

        return {
            "success": success,

            "status": status,

            "message": message,

            "ego": ego,

            "target": target,

            "target_id": target_id,

            "facts": facts,

            "paths": [
                fact["path"]
                for fact in facts
            ],

            "evidence_complete": success and not truncated,

            "summary": self._build_summary(
                facts=facts,
                truncated=truncated,
                retrieved_count=retrieved_count,
                max_results=self.max_results,
            ),

            "provenance": self._provenance(
                ego_id=ego_id,
                target_id=target_id,
            ),
        }

    # =========================================================
    # FAILURE RESULT
    # =========================================================

    def _failure(
        self,
        status: str,
        message: str,
        ego=None,
        ego_id: Optional[str] = None,
        target_id: Optional[str] = None,
        error_type: Optional[str] = None,
    ) -> Dict[str, Any]:

        result = {
            "success": False,

            "status": status,

            "message": message,

            "ego": ego,

            "target": None,

            "target_id": target_id,

            "facts": [],

            "paths": [],

            "evidence_complete": False,

            "summary": self._build_summary(
                facts=[],
                max_results=self.max_results,
            ),

            "provenance": self._provenance(
                ego_id=ego_id,
                target_id=target_id,
            ),
        }

        if error_type:
            result["error_type"] = error_type

        return result

    # =========================================================
    # PUBLIC API
    # =========================================================

    def discover_candidates(self, ego_id: str, *, max_candidates: Optional[int] = None) -> dict:
        """Discover reachable Person IDs. Completeness applies only to discovery."""
        ego_id = self._validate_person_id(ego_id, "ego_id")
        if max_candidates is not None and (type(max_candidates) is not int or max_candidates < 1):
            raise ValueError("max_candidates harus berupa integer positif.")

        candidates = set()

        def result(status, reason=None):
            return {
                "ego_id": ego_id, "target_ids": sorted(candidates),
                "candidate_count": len(candidates), "max_depth": self.max_depth,
                "max_candidates": max_candidates, "status": status,
                "discovery_complete": status in {"COMPLETED", "EMPTY"}, "reason": reason,
            }

        origin_query = f"""
        MATCH (p:{self.person_label} {{{self.id_property}: $ego_id}})
        RETURN elementId(p) AS key LIMIT 2
        """
        # Expand one hop only. As in retrieve(), only endpoints require the Person label.
        neighbor_query = f"""
        UNWIND $frontier AS key
        MATCH (n) WHERE elementId(n) = key
        MATCH (n)-[:{self.parent_relationship}|{self.spouse_relationship}]-(neighbor)
        RETURN DISTINCT elementId(neighbor) AS key, neighbor:{self.person_label} AS is_person,
               neighbor.{self.id_property} AS person_id
        ORDER BY key
        """
        try:
            with self.connection.session() as session, session.begin_transaction() as tx:
                origins = list(tx.run(origin_query, ego_id=ego_id))
                if len(origins) != 1:
                    return result("FAILED", "AMBIGUOUS_EGO_ID" if origins else "EGO_NOT_FOUND")
                frontier = [origins[0]["key"]]
                seen = set(frontier)
                for _ in range(self.max_depth):
                    next_frontier = []
                    for row in tx.run(neighbor_query, frontier=frontier):
                        key = row["key"]
                        if key in seen:
                            continue
                        seen.add(key)
                        next_frontier.append(key)
                        if not row["is_person"]:
                            continue
                        target = row["person_id"]
                        if not isinstance(target, str) or not target.strip():
                            return result("PARTIAL" if candidates else "FAILED", "INVALID_PERSON_ID")
                        if target == ego_id or target in candidates:
                            return result("PARTIAL" if candidates else "FAILED", "DUPLICATE_PERSON_ID")
                        if max_candidates is not None and len(candidates) == max_candidates:
                            return result("PARTIAL", "MAX_CANDIDATES_EXCEEDED")
                        candidates.add(target)
                    if not next_frontier:
                        break
                    frontier = next_frontier
            return result("COMPLETED" if candidates else "EMPTY")
        except (DriverError, Neo4jError, ConnectionError) as exc:
            logger.warning("Candidate discovery gagal untuk %s: %s", ego_id, type(exc).__name__)
            return result("PARTIAL" if candidates else "FAILED", "GRAPH_QUERY_ERROR")

    def retrieve(
        self,
        ego_id: str,
        target_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve family paths from ego.

        target_id:
            If provided, retrieve paths between ego
            and the requested target.

            If None, retrieve connected individuals
            within the configured traversal depth.

        Important:
            Targeted overflow uses complete midpoint segments within the same record cap.
            Overflow in both representations is marked as incomplete.
            The pipeline must not treat partial paths
            as a complete evidence set.
        """

        ego_id = self._validate_person_id(
            ego_id,
            "ego_id",
        )

        if target_id is not None:

            target_id = self._validate_person_id(
                target_id,
                "target_id",
            )

        # =============================================
        # SAME PERSON
        # =============================================

        if ego_id == target_id:

            return self._failure(
                status="SAME_PERSON",
                message=(
                    "Ego dan target merupakan individu yang sama."
                ),
                ego_id=ego_id,
                target_id=target_id,
            )

        try:

            with self.connection.session() as session:

                # =====================================
                # EGO RETRIEVAL
                # =====================================

                if target_id is None:
                    ego = self._get_person(session, ego_id)
                    target = edge_table = None
                else:
                    ego, target, edge_table, records = self._read_pair(session, ego_id, target_id)

                if ego is None:

                    return self._failure(
                        status="EGO_NOT_FOUND",
                        message=(
                            f"Individu ego {ego_id} tidak ditemukan."
                        ),
                        ego_id=ego_id,
                        target_id=target_id,
                    )

                # =====================================
                # TARGET RETRIEVAL
                # =====================================

                if target_id is not None and target is None:
                    return self._failure(
                        status="TARGET_NOT_FOUND",
                        message=(
                            f"Individu target {target_id} "
                            "tidak ditemukan."
                        ),
                        ego=ego,
                        ego_id=ego_id,
                        target_id=target_id,
                    )

                # =====================================
                # PATH QUERY
                # =====================================

                if target_id is None:
                    records = list(session.run(
                        self._build_path_query(), ego_id=ego_id, target_id=None,
                        query_limit=self.max_results + 1,
                    ))

                truncated = (
                    len(records) > self.max_results
                )

                segment_count = None
                if truncated and target_id is not None:
                    segments = self._paired_segments(session, ego_id, target_id)
                    segment_count = len(segments)
                    if segment_count <= self.max_results:
                        edge_table = None
                        records = self._join_segments(segments)
                        truncated = False

                if truncated:
                    records = records[:self.max_results]

                # =====================================
                # PATH NORMALIZATION
                # =====================================

                facts = []

                seen_path_ids = set()

                # Complete midpoint segments supersede the capped primary representation.
                paths = self._expand_routes(ego_id, edge_table, records) if edge_table is not None else records
                for record in paths:

                    path = self._normalize_path(
                        record["path_nodes"],
                        record["path_relationships"],
                    )

                    if path["path_id"] in seen_path_ids:
                        continue

                    seen_path_ids.add(
                        path["path_id"]
                    )

                    fact = self._create_fact(
                        ego_id=ego_id,
                        path=path,
                    )

                    facts.append(fact)

                # =====================================
                # DETERMINISTIC ORDERING
                # =====================================

                facts.sort(
                    key=lambda fact: (
                        fact["path"]["path_length"],
                        str(fact["target_id"]),
                        fact["path_id"],
                    )
                )

                # =====================================
                # RESULT STATUS
                # =====================================

                if truncated:

                    logger.warning(
                        "Family retrieval mencapai batas hasil: "
                        "%s -> %s | max_results=%s",
                        ego_id,
                        target_id or "ALL",
                        self.max_results,
                    )

                    result = self._build_result(
                        ego=ego,
                        target=target,
                        ego_id=ego_id,
                        target_id=target_id,
                        facts=facts,
                        status="RESULT_LIMIT_EXCEEDED",
                        message=(
                            "Jumlah jalur yang ditemukan melebihi "
                            "max_results. Hasil retrieval tidak "
                            "lengkap dan tidak boleh dianggap sebagai "
                            "kumpulan evidence yang menyeluruh."
                        ),
                        success=False,
                        truncated=True,
                        retrieved_count=len(records) + 1,
                    )

                    result["summary"]["segment_count_lower_bound"] = segment_count
                    return result

                self._attach_cousin_marriages(session, facts)

                status = (
                    "PATHS_FOUND"
                    if facts
                    else "NO_PATH_FOUND"
                )

                message = (
                    "Jalur hubungan berhasil ditemukan."
                    if facts
                    else (
                        "Tidak ditemukan jalur hubungan "
                        "dalam batas penelusuran."
                    )
                )

                logger.info(
                    "Family retrieval selesai: "
                    "%s -> %s | paths=%s | status=%s",
                    ego_id,
                    target_id or "ALL",
                    len(facts),
                    status,
                )

                result = self._build_result(
                    ego=ego,
                    target=target,
                    ego_id=ego_id,
                    target_id=target_id,
                    facts=facts,
                    status=status,
                    message=message,
                    success=True,
                    truncated=False,
                    retrieved_count=len(facts),
                )

                result["summary"]["segment_count"] = segment_count
                return result

        except (DriverError, Neo4jError, ConnectionError) as exc:

            logger.exception(
                "Neo4j error saat family retrieval."
            )

            return self._failure(
                status="GRAPH_QUERY_ERROR",
                message=(
                    "Terjadi kesalahan saat mengambil "
                    "data Knowledge Graph."
                ),
                ego_id=ego_id,
                target_id=target_id,
                error_type=type(exc).__name__,
            )

        except FamilyRetrievalError as exc:

            logger.exception(
                "Validasi family path gagal."
            )

            return self._failure(
                status="INVALID_GRAPH_PATH",
                message=str(exc),
                ego_id=ego_id,
                target_id=target_id,
                error_type=type(exc).__name__,
            )

        except Exception as exc:

            logger.exception(
                "Unexpected error saat family retrieval."
            )

            return self._failure(
                status="RETRIEVAL_ERROR",
                message=(
                    "Family retrieval gagal dijalankan."
                ),
                ego_id=ego_id,
                target_id=target_id,
                error_type=type(exc).__name__,
            )
