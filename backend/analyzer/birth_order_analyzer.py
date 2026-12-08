
"""
Birth Order Analyzer
Version: 1.1.0

Tanggung jawab:
- Menganalisis urutan kelahiran berdasarkan birthOrder pada graph.
- Menentukan usia relatif ego terhadap target untuk hubungan SIBLING.
- Memastikan ego dan target memiliki ayah yang sama sebelum
  membandingkan birthOrder.
- Mempertahankan informasi usia hubungan selain SIBLING.
- Mempertahankan struktur dan provenance RelationshipAnalyzer.
- Tidak melakukan inferensi istilah partuturan.

Kebijakan:
- Saudara seayah dengan ibu berbeda tetap dapat dibandingkan.
- birthOrder dari ayah yang berbeda tidak boleh dibandingkan.
- Jika identitas ayah atau gender ayah tidak dapat dipastikan,
  hasil relative_age adalah UNKNOWN.
"""

from copy import deepcopy
from numbers import Real


class BirthOrderAnalyzer:
    """
    Menganalisis urutan kelahiran antarindividu berdasarkan
    properti birthOrder pada relasi PARENT_OF.
    """

    VERSION = "1.1.0"

    SUPPORTED_RELATIONSHIPS = {
        "SIBLING",
    }

    def analyze_analysis(self, analysis_result):
        """
        Memproses hasil RelationshipAnalyzer.

        relative_age:
            OLDER   = ego lebih tua daripada target
            YOUNGER = ego lebih muda daripada target
            UNKNOWN = urutan tidak dapat ditentukan

        Untuk hubungan selain SIBLING:
            Informasi relative_age dari RelationshipAnalyzer
            dipertahankan dan tidak ditimpa.
        """

        if not isinstance(analysis_result, dict):
            raise TypeError(
                "analysis_result harus berupa dictionary."
            )

        result = deepcopy(analysis_result)

        facts = result.get("facts", [])

        if not isinstance(facts, list):
            raise ValueError(
                "Field facts harus berupa list."
            )

        existing_unresolved = result.get(
            "unresolved_facts",
            []
        )

        if not isinstance(existing_unresolved, list):
            existing_unresolved = []

        unresolved_facts = list(existing_unresolved)

        analyzed_count = 0
        unresolved_count = 0
        skipped_count = 0

        age_counts = {
            "OLDER": 0,
            "YOUNGER": 0,
            "UNKNOWN": 0,
        }

        for fact in facts:

            if not isinstance(fact, dict):
                unresolved_count += 1
                continue

            relationship = fact.get(
                "relationship_type_code"
            )

            # ==============================================
            # RELATIONSHIP YANG TIDAK MEMERLUKAN BIRTH ORDER
            # ==============================================

            if relationship not in self.SUPPORTED_RELATIONSHIPS:

                # Jangan menimpa relative_age.
                # RelationshipAnalyzer memiliki tanggung jawab
                # menentukan usia relatif hubungan lainnya.

                fact["birth_order_analysis"] = {
                    "status": "NOT_APPLICABLE",
                    "reason": (
                        "Analisis birth order hanya diterapkan "
                        "pada hubungan SIBLING. Informasi usia "
                        "dari RelationshipAnalyzer dipertahankan."
                    ),
                    "preserved_relative_age": fact.get(
                        "relative_age"
                    ),
                    "preserved_relative_age_to_parent": fact.get(
                        "relative_age_to_parent"
                    ),
                }

                skipped_count += 1
                continue

            # ==============================================
            # SIBLING BIRTH ORDER ANALYSIS
            # ==============================================

            details = self._extract_birth_order_details(
                fact
            )

            ego_order = details["ego_birth_order"]
            target_order = details["target_birth_order"]

            relative_age = self._determine_relative_age(
                ego_order,
                target_order,
            )

            fact["relative_age"] = relative_age

            fact["birth_order_analysis"] = {
                "status": (
                    "ANALYZED"
                    if relative_age != "UNKNOWN"
                    else "INCOMPLETE"
                ),
                "ego_birth_order": ego_order,
                "target_birth_order": target_order,
                "relative_age": relative_age,
                "common_parent_id": details[
                    "common_parent_id"
                ],
                "reason": details["reason"],
                "interpretation": self._interpret(
                    relative_age
                ),
                "policy": {
                    "same_father_required": True,
                    "different_mothers_allowed": True,
                    "different_fathers_allowed": False,
                },
            }

            age_counts[relative_age] += 1
            analyzed_count += 1

            if relative_age == "UNKNOWN":
                unresolved_count += 1

        # ==============================================
        # OUTPUT
        # ==============================================

        result["facts"] = facts
        result["unresolved_facts"] = unresolved_facts

        result["birth_order_summary"] = {
            "input_count": len(facts),
            "analyzed_count": analyzed_count,
            "skipped_count": skipped_count,
            "unresolved_count": unresolved_count,
            "relative_age_counts": age_counts,
        }

        result["birth_order_analyzer"] = {
            "name": "BirthOrderAnalyzer",
            "version": self.VERSION,
        }

        if unresolved_count == 0:
            result["birth_order_status"] = (
                "ANALYSIS_COMPLETED"
            )
        elif analyzed_count > unresolved_count:
            result["birth_order_status"] = (
                "ANALYSIS_PARTIAL"
            )
        elif analyzed_count > 0:
            result["birth_order_status"] = (
                "ANALYSIS_PARTIAL"
            )
        else:
            result["birth_order_status"] = (
                "ANALYSIS_INCOMPLETE"
            )

        return result

    # ==================================================
    # BIRTH ORDER EXTRACTION
    # ==================================================

    def _extract_birth_order(self, fact):
        """
        Mempertahankan kompatibilitas metode sebelumnya.

        Returns:
            ego_order, target_order, reason
        """

        details = self._extract_birth_order_details(
            fact
        )

        return (
            details["ego_birth_order"],
            details["target_birth_order"],
            details["reason"],
        )

    def _extract_birth_order_details(self, fact):
        """
        Mengambil birthOrder ego dan target.

        Perbandingan hanya diperbolehkan jika:
        1. Ego memiliki relasi PARENT_OF dari ayah.
        2. Target memiliki relasi PARENT_OF dari ayah yang sama.
        3. Gender orang tua tersebut teridentifikasi laki-laki.
        4. birthOrder keduanya valid.

        Ibu boleh berbeda karena birthOrder pada kebijakan
        Knowledge Graph saat ini bersifat global per ayah.
        """

        result = {
            "ego_birth_order": None,
            "target_birth_order": None,
            "common_parent_id": None,
            "reason": None,
        }

        ego_id = fact.get("ego_id")
        target_id = fact.get("target_id")

        if not ego_id or not target_id:
            result["reason"] = (
                "ego_id atau target_id tidak tersedia."
            )
            return result

        path = fact.get("path", {})

        if not isinstance(path, dict):
            result["reason"] = (
                "Struktur path tidak valid."
            )
            return result

        edges = path.get("edges", [])

        if not isinstance(edges, list):
            result["reason"] = (
                "Struktur edges tidak valid."
            )
            return result

        nodes = path.get("nodes", [])

        if not isinstance(nodes, list):
            nodes = []

        node_index = self._build_node_index(nodes)

        ego_parent_edges = {}
        target_parent_edges = {}

        # ----------------------------------------------
        # Kumpulkan relasi PARENT_OF
        # ----------------------------------------------

        for edge in edges:

            if not isinstance(edge, dict):
                continue

            if edge.get("type") != "PARENT_OF":
                continue

            start_id = edge.get("start_id")
            end_id = edge.get("end_id")

            if not start_id or not end_id:
                continue

            properties = edge.get("properties", {})

            if not isinstance(properties, dict):
                properties = {}

            birth_order = self._normalize_order(
                properties.get(
                    "birthOrder",
                    properties.get("birth_order"),
                )
            )

            edge_data = {
                "parent_id": start_id,
                "birth_order": birth_order,
            }

            if end_id == ego_id:
                ego_parent_edges[start_id] = edge_data

            if end_id == target_id:
                target_parent_edges[start_id] = edge_data

        if not ego_parent_edges:
            result["reason"] = (
                "Relasi PARENT_OF untuk ego tidak ditemukan."
            )
            return result

        if not target_parent_edges:
            result["reason"] = (
                "Relasi PARENT_OF untuk target tidak ditemukan."
            )
            return result

        # ----------------------------------------------
        # Cari orang tua yang sama dan berjenis kelamin
        # laki-laki.
        # ----------------------------------------------

        common_parent_ids = (
            set(ego_parent_edges)
            & set(target_parent_edges)
        )

        if not common_parent_ids:
            result["reason"] = (
                "Ego dan target tidak memiliki orang tua "
                "yang sama. BirthOrder tidak boleh dibandingkan."
            )
            return result

        male_parent_ids = []

        unknown_gender_parent_ids = []

        for parent_id in common_parent_ids:

            node = node_index.get(parent_id)

            gender = self._extract_gender(node)

            if gender == "MALE":
                male_parent_ids.append(parent_id)

            elif gender == "UNKNOWN":
                unknown_gender_parent_ids.append(
                    parent_id
                )

        if not male_parent_ids:

            if unknown_gender_parent_ids:
                result["reason"] = (
                    "Orang tua bersama ditemukan, tetapi gender "
                    "tidak tersedia atau tidak dapat dipastikan "
                    "sebagai laki-laki."
                )
            else:
                result["reason"] = (
                    "Orang tua bersama bukan ayah berdasarkan "
                    "informasi gender pada Knowledge Graph."
                )

            return result

        # ----------------------------------------------
        # Hindari pemilihan ayah secara ambigu.
        # ----------------------------------------------

        if len(male_parent_ids) > 1:
            result["reason"] = (
                "Ditemukan lebih dari satu ayah bersama. "
                "Perbandingan birthOrder tidak dapat ditentukan "
                "secara aman."
            )
            return result

        father_id = male_parent_ids[0]

        ego_order = ego_parent_edges[father_id][
            "birth_order"
        ]

        target_order = target_parent_edges[father_id][
            "birth_order"
        ]

        result["common_parent_id"] = father_id
        result["ego_birth_order"] = ego_order
        result["target_birth_order"] = target_order

        if ego_order is None or target_order is None:
            result["reason"] = (
                "Ayah yang sama berhasil diidentifikasi, "
                "tetapi data birthOrder ego atau target "
                "tidak lengkap atau tidak valid."
            )
            return result

        result["reason"] = (
            "BirthOrder berhasil diperoleh dari dua relasi "
            "PARENT_OF dengan ayah yang sama. Perbedaan ibu "
            "tidak memengaruhi perbandingan."
        )

        return result

    # ==================================================
    # NODE VALIDATION
    # ==================================================

    @staticmethod
    def _build_node_index(nodes):
        """
        Membuat indeks node berdasarkan ID.
        """

        index = {}

        for node in nodes:

            if not isinstance(node, dict):
                continue

            node_id = node.get("id")

            if node_id:
                index[node_id] = node

        return index

    @staticmethod
    def _extract_gender(node):
        """
        Menormalisasi gender orang tua.

        Mendukung:
        - MALE
        - M
        - LAKI-LAKI
        - LAKI LAKI
        - PRIA

        Jika gender tidak tersedia, hasil UNKNOWN.
        """

        if not isinstance(node, dict):
            return "UNKNOWN"

        gender = node.get(
            "normalized_gender",
            node.get("gender"),
        )

        if gender is None:

            properties = node.get("properties", {})

            if isinstance(properties, dict):
                gender = properties.get(
                    "normalized_gender",
                    properties.get("gender"),
                )

        if not isinstance(gender, str):
            return "UNKNOWN"

        normalized = (
            gender.strip()
            .upper()
            .replace("_", " ")
            .replace("-", " ")
        )

        normalized = " ".join(normalized.split())

        male_values = {
            "MALE",
            "M",
            "LAKI LAKI",
            "LAKILAKI",
            "PRIA",
        }

        female_values = {
            "FEMALE",
            "F",
            "PEREMPUAN",
            "WANITA",
        }

        if normalized in male_values:
            return "MALE"

        if normalized in female_values:
            return "FEMALE"

        return "UNKNOWN"

    # ==================================================
    # VALUE NORMALIZATION
    # ==================================================

    @staticmethod
    def _normalize_order(value):
        """
        Memastikan birthOrder berupa angka bulat positif.
        """

        if isinstance(value, bool):
            return None

        if isinstance(value, Real):
            number = float(value)

        else:
            try:
                number = float(str(value).strip())

            except (TypeError, ValueError):
                return None

        if not number.is_integer() or number <= 0:
            return None

        return int(number)

    # ==================================================
    # AGE DETERMINATION
    # ==================================================

    @staticmethod
    def _determine_relative_age(
        ego_order,
        target_order,
    ):
        """
        Menentukan usia relatif ego terhadap target.
        """

        if ego_order is None or target_order is None:
            return "UNKNOWN"

        if ego_order < target_order:
            return "OLDER"

        if ego_order > target_order:
            return "YOUNGER"

        return "UNKNOWN"

    @staticmethod
    def _interpret(relative_age):

        interpretations = {
            "OLDER": (
                "Ego lebih tua daripada target."
            ),
            "YOUNGER": (
                "Ego lebih muda daripada target."
            ),
            "UNKNOWN": (
                "Urutan usia belum dapat ditentukan."
            ),
        }

        return interpretations.get(
            relative_age,
            "Interpretasi tidak tersedia.",
        )
