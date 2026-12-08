
"""
Partuturan Knowledge Base
-------------------------
Adapter resmi untuk mengintegrasikan knowledge retrieval
dari proyek partuturan-ai ke dalam sistem TuturIn.

Tanggung jawab:
- Memuat data pengetahuan Partuturan.
- Mengenali pertanyaan terkait Partuturan.
- Mengambil konteks pengetahuan yang relevan.
- Menyediakan hasil retrieval untuk Response Generator.

Tidak bertanggung jawab:
- Melakukan inferensi hubungan keluarga.
- Menentukan istilah kekerabatan berdasarkan Knowledge Graph.
- Mengubah Master Data Rule Engine.
- Menghasilkan jawaban menggunakan LLM.
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple

from knowledge.batak_knowledge import (
    cari_pengetahuan_batak,
    kenali_istilah_batak,
    muat_pengetahuan_batak,
)


# =========================================================
# NORMALISASI ID DOKUMEN
# =========================================================

def document_id(value: Any) -> str:
    """
    Memastikan ID dokumen menggunakan prefix knowledge:.
    """

    if not isinstance(value, str) or not value.strip():
        return ""

    value = value.strip()

    return (
        value
        if value.startswith("knowledge:")
        else "knowledge:" + value
    )


def _document(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    Menyalin dokumen dan menormalkan ID-nya.
    """

    if not isinstance(item, dict):
        raise TypeError("Dokumen pengetahuan harus berupa dictionary.")

    normalized = dict(item)
    normalized["id"] = document_id(item.get("id"))

    if not normalized["id"]:
        raise ValueError("Dokumen pengetahuan tidak memiliki ID valid.")

    return normalized


# =========================================================
# NORMALISASI TEKS UNTUK FALLBACK RETRIEVAL
# =========================================================

def _normalize_text(value: Any) -> str:
    """
    Menormalkan teks agar variasi tanda baca tidak menghambat
    pencarian istilah.

    Contoh:
    - Hula-hula  -> hula hula
    - Dongan Tubu -> dongan tubu
    - Dalihan Na Tolu -> dalihan na tolu
    """

    if not isinstance(value, str):
        return ""

    value = value.casefold()
    value = value.replace("-", " ")
    value = value.replace("_", " ")

    value = re.sub(r"[^\w\s]", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()

_STOPWORDS = {
    # Kata tanya dan kata umum
    "apa", "apakah", "itu", "ini", "yang", "dan", "atau",
    "dengan", "dalam", "pada", "untuk", "dari", "oleh",
    "sebagai", "adalah", "merupakan", "bagaimana",
    "mengapa", "kenapa", "siapa", "disebut", "dimaksud",
    "maksud", "pengertian", "arti", "makna", "jelaskan",
    "menjelaskan", "tolong", "saya", "ingin", "tahu",
    "tentang", "coba", "sebutkan", "terangkan", "uraikan",
    "jelaskanlah", "tersebut", "berikut", "saja",
    "disebutkan", "na",

    # Konteks umum yang bukan topik spesifik
    "masyarakat", "adat", "batak", "toba", "keluarga",
    "kekerabatan", "pesta", "ulaon", "suku", "budaya",

    # Kata yang menunjukkan maksud pertanyaan
    "fungsi", "peran", "tugas", "kewajiban",
    "kedudukan", "hubungan", "keterkaitan",
    "perbedaan", "beda", "unsur", "terdiri",
    "ketiga", "masing", "masing-masing",
    "dapat", "bisa", "harus", "termasuk",
}

def _meaningful_tokens(value: Any) -> Set[str]:
    """
    Mengambil kata bermakna dari teks.

    Kata umum dibuang agar pencarian lebih berfokus pada
    istilah atau topik pengetahuan.
    """

    normalized = _normalize_text(value)

    if not normalized:
        return set()

    return {
        token
        for token in normalized.split()
        if len(token) > 1 and token not in _STOPWORDS
    }


# =========================================================
# STATUS DOKUMEN
# =========================================================

def _is_eligible_document(
    document: Dict[str, Any],
    include_unverified: bool,
) -> bool:
    """
    Secara default hanya dokumen terverifikasi yang boleh
    digunakan dalam retrieval.
    """

    if not isinstance(document, dict):
        return False

    if not document.get("id"):
        return False

    if include_unverified:
        return True

    return (
        document.get("status_verifikasi")
        == "terverifikasi"
    )


# =========================================================
# LEXICAL FALLBACK SCORING
# =========================================================

def _score_document(
    question: str,
    document: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Menghitung kecocokan pertanyaan dengan judul dan isi dokumen.

    Prioritas:
    1. Kecocokan istilah pada judul.
    2. Kecocokan kata pada isi dokumen.
    3. Cakupan kata pertanyaan yang ditemukan.
    """

    question_tokens = _meaningful_tokens(question)

    title = _normalize_text(
        document.get("judul", "")
    )

    content = _normalize_text(
        document.get("isi", "")
    )

    # Kata pada judul "Pengertian" tidak menjadi penentu.
    title = re.sub(r"^pengertian\s+", "", title)

    title_tokens = _meaningful_tokens(title)
    content_tokens = _meaningful_tokens(content)

    if not question_tokens:
        return {
            "title_hits": 0,
            "content_hits": 0,
            "coverage": 0.0,
            "score": 0.0,
        }

    title_matches = question_tokens & title_tokens
    content_matches = question_tokens & content_tokens

    title_hits = len(title_matches)
    content_hits = len(content_matches)

    coverage = (
        len(question_tokens & (title_tokens | content_tokens))
        / len(question_tokens)
    )

    # Judul memiliki bobot lebih tinggi daripada isi.
    score = (
        (title_hits * 5.0)
        + (content_hits * 1.0)
        + coverage
    )

    return {
        "title_hits": title_hits,
        "content_hits": content_hits,
        "coverage": coverage,
        "score": score,
    }


def _is_lexically_relevant(
    question: str,
    document: Dict[str, Any],
    score_data: Dict[str, Any],
) -> bool:
    """
    Menentukan apakah dokumen cukup relevan untuk menjadi
    kandidat fallback.

    Pencarian dibuat konservatif agar kata umum tidak
    menyebabkan terlalu banyak dokumen yang tidak relevan.
    """

    question_tokens = _meaningful_tokens(question)

    if not question_tokens:
        return False

    title_hits = score_data["title_hits"]
    content_hits = score_data["content_hits"]
    coverage = score_data["coverage"]

    # Jika istilah pertanyaan ditemukan pada judul,
    # dokumen dapat menjadi kandidat.
    if title_hits > 0:
        return True

    # Jika tidak ditemukan pada judul, isi dokumen harus
    # memiliki minimal dua kata bermakna yang cocok.
    if len(question_tokens) >= 2:
        return (
            content_hits >= 2
            and coverage >= 0.50
        )

    # Untuk pertanyaan satu istilah, wajib ada kecocokan judul.
    return False


# =========================================================
# KNOWLEDGE BASE
# =========================================================

class PartuturanKnowledgeBase:
    """
    Adapter Knowledge Base Partuturan Batak Toba.
    """

    VERSION = "1.1.0"

    def __init__(
        self,
        default_limit: int = 5,
        include_unverified: bool = False,
    ):

        if (
            not isinstance(default_limit, int)
            or isinstance(default_limit, bool)
            or default_limit < 1
        ):
            raise ValueError(
                "default_limit harus berupa integer minimal 1."
            )

        if not isinstance(include_unverified, bool):
            raise TypeError(
                "include_unverified harus berupa boolean."
            )

        self.default_limit = default_limit
        self.include_unverified = include_unverified

        # Memastikan seluruh data pengetahuan berhasil dimuat.
        self._knowledge_data = [
            _document(item)
            for item in muat_pengetahuan_batak()
        ]

        # Indeks berdasarkan ID untuk akses dokumen yang lebih cepat.
        self._knowledge_by_id = {
            item["id"]: item
            for item in self._knowledge_data
        }

    # =====================================================
    # QUESTION RECOGNITION
    # =====================================================

    def is_partuturan_question(self, question: str) -> bool:
        """
        Mengenali apakah pertanyaan berkaitan dengan
        pengetahuan Partuturan Batak Toba.
        """

        if not isinstance(question, str) or not question.strip():
            return False

        return kenali_istilah_batak(question)

        # =====================================================
    # TOPIC VALIDATION
    # =====================================================

    def _get_corpus_vocabulary(self) -> Set[str]:
        """
        Mengambil kosakata yang benar-benar terdapat
        dalam seluruh dokumen PT001–PT054.

        Tidak menggunakan daftar istilah yang dibuat
        khusus untuk satu kelompok pengetahuan.
        """

        vocabulary = set()

        for document in self._knowledge_data:
            title = document.get("judul", "")
            content = document.get("isi", "")

            vocabulary.update(_meaningful_tokens(title))
            vocabulary.update(_meaningful_tokens(content))

        return vocabulary

    def _has_specific_topic(self, question: str) -> bool:
        """
        Memastikan pertanyaan memiliki setidaknya satu
        istilah yang berhubungan dengan basis pengetahuan.

        Pertanyaan umum tanpa topik tidak diteruskan
        ke retrieval.
        """

        question_tokens = _meaningful_tokens(question)

        if not question_tokens:
            return False

        corpus_vocabulary = self._get_corpus_vocabulary()

        matched_topics = question_tokens & corpus_vocabulary

        return bool(matched_topics)

    # =====================================================
    # LEXICAL FALLBACK
    # =====================================================

    def _lexical_fallback_search(
        self,
        question: str,
        include_unverified: bool,
    ) -> List[Dict[str, Any]]:
        """
        Pencarian alternatif terhadap seluruh dokumen yang
        telah dimuat.

        Fallback ini tidak menggantikan cari_pengetahuan_batak().
        Fallback hanya membantu menemukan dokumen ketika
        pencarian utama belum menemukan hasil yang memadai.
        """

        candidates: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []

        for document in self._knowledge_data:

            if not _is_eligible_document(
                document,
                include_unverified,
            ):
                continue

            score_data = _score_document(
                question=question,
                document=document,
            )

            if not _is_lexically_relevant(
                question=question,
                document=document,
                score_data=score_data,
            ):
                continue

            candidates.append(
                (document, score_data)
            )

        # Prioritas:
        # 1. Kecocokan judul terbanyak.
        # 2. Cakupan istilah pertanyaan.
        # 3. Kecocokan isi terbanyak.
        # 4. Skor total.
        candidates.sort(
            key=lambda item: (
                item[1]["title_hits"],
                item[1]["coverage"],
                item[1]["content_hits"],
                item[1]["score"],
            ),
            reverse=True,
        )

        return [
            dict(document)
            for document, _ in candidates
        ]

    # =====================================================
    # MAIN SEARCH
    # =====================================================

    def search(
        self,
        question: str,
        limit: int = None,
        include_unverified: bool = None,
    ) -> List[Dict[str, Any]]:
        """
        Mengambil pengetahuan yang relevan dengan pertanyaan.

        Urutan:
        1. Retrieval utama cari_pengetahuan_batak().
        2. Filter status verifikasi.
        3. Fallback pencarian leksikal jika diperlukan.
        4. Penggabungan hasil tanpa duplikasi.
        5. Penerapan limit.
        """

        if not isinstance(question, str) or not question.strip():
            return []

        if limit is None:
            limit = self.default_limit

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit < 1
        ):
            raise ValueError(
                "limit harus berupa integer minimal 1."
            )

        if include_unverified is None:
            include_unverified = self.include_unverified

        if not isinstance(include_unverified, bool):
            raise TypeError(
                "include_unverified harus berupa boolean."
            )

                # -------------------------------------------------
        # STAGE 1: TOPIC VALIDATION
        # -------------------------------------------------

        # Pertanyaan harus memiliki topik yang ditemukan
        # dalam keseluruhan basis pengetahuan.
        #
        # Contoh pertanyaan yang tidak memiliki topik:
        # - Apa fungsi dalam adat Batak?
        # - Apa tugas dalam pesta adat?
        # - Bagaimana hubungan dalam keluarga Batak?
        #
        # Pertanyaan seperti ini tidak boleh menghasilkan
        # dokumen secara sembarangan.

        if not self._has_specific_topic(question):
            return []

        # -------------------------------------------------
        # STAGE 2: PRIMARY RETRIEVAL
        # -------------------------------------------------

        primary_results = cari_pengetahuan_batak(
            pertanyaan=question,
            batas=limit,
            mode_uji=include_unverified,
        )

        if not isinstance(primary_results, list):
            primary_results = []

        primary_documents = []

        seen_primary_ids = set()

        for item in primary_results:

            if not isinstance(item, dict):
                continue

            document = _document(item)

            if not _is_eligible_document(
                document,
                include_unverified,
            ):
                continue

            if document["id"] in seen_primary_ids:
                continue

            seen_primary_ids.add(document["id"])

            primary_documents.append(document)

        # -------------------------------------------------
        # STAGE 3: RETRIEVAL SELECTION
        # -------------------------------------------------

        # PRIMARY RETRIEVAL adalah sumber utama.
        #
        # Jika pencarian utama menemukan dokumen,
        # gunakan hasil tersebut tanpa menambahkan
        # dokumen dari fallback.
        #
        # Fallback hanya digunakan ketika pencarian
        # utama tidak menemukan dokumen yang memenuhi
        # ketentuan status verifikasi.

        if primary_documents:

            documents = primary_documents

        else:

            # -------------------------------------------------
            # STAGE 3B: LEXICAL FALLBACK
            # -------------------------------------------------

            fallback_documents = self._lexical_fallback_search(
                question=question,
                include_unverified=include_unverified,
            )

            documents = fallback_documents

        # -------------------------------------------------
        # STAGE 4: EXISTING TUNGGANE PRIORITY
        # -------------------------------------------------

        # Mempertahankan prioritas khusus Tunggane yang sudah ada.
        if re.search(
            r"\btunggane\b(?!\s+lae\b)",
            question,
            re.I,
        ):

            named = [
                document
                for document in self._knowledge_data
                if (
                    _normalize_text(document.get("judul", ""))
                    == "pengertian tunggane"
                    and _is_eligible_document(
                        document,
                        include_unverified,
                    )
                )
            ]

            named_ids = {
                document["id"]
                for document in named
            }

            documents = [
                *named,
                *(
                    document
                    for document in documents
                    if document["id"] not in named_ids
                ),
            ]

        # -------------------------------------------------
        # STAGE 5: FINAL LIMIT
        # -------------------------------------------------

        return documents[:limit]

    # =====================================================
    # KNOWLEDGE ACCESS
    # =====================================================

    def get_knowledge_count(self) -> int:
        """
        Mengembalikan jumlah seluruh entri pengetahuan
        yang berhasil dimuat.
        """

        return len(self._knowledge_data)

    def get_knowledge_by_id(
        self,
        knowledge_id: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Mengambil satu entri berdasarkan ID.
        """

        if not isinstance(knowledge_id, str):
            return None

        knowledge_id = document_id(knowledge_id)

        if not knowledge_id:
            return None

        document = self._knowledge_by_id.get(knowledge_id)

        return dict(document) if document else None

    def get_all_knowledge(self) -> List[Dict[str, Any]]:
        """
        Mengembalikan seluruh data pengetahuan.

        Salinan dictionary diberikan agar pemanggil tidak
        mengubah data internal Knowledge Base secara langsung.
        """

        return [
            dict(document)
            for document in self._knowledge_data
        ]

    # =====================================================
    # STATUS
    # =====================================================

    def get_status(self) -> Dict[str, Any]:
        """
        Informasi status Knowledge Base.
        """

        verified_count = sum(
            1
            for document in self._knowledge_data
            if document.get("status_verifikasi") == "terverifikasi"
        )

        return {
            "component": "PartuturanKnowledgeBase",
            "version": self.VERSION,
            "loaded": True,
            "knowledge_count": self.get_knowledge_count(),
            "verified_count": verified_count,
            "unverified_count": (
                self.get_knowledge_count() - verified_count
            ),
            "default_limit": self.default_limit,
            "include_unverified": self.include_unverified,
            "retrieval": [
                "PRIMARY_BATAK_KNOWLEDGE_SEARCH",
                "LEXICAL_FALLBACK_SEARCH",
            ],
        }
