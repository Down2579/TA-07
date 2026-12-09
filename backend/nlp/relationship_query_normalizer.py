"""Deterministic direction detection for a small set of explicit Indonesian templates.

No cultural decision is made here. Ambiguous wording falls back to the existing
question parser and must be clarified by the user if roles remain uncertain.
"""
from __future__ import annotations
import re
from typing import Optional

from tuturin_rule_engine import TERMS

TERM_NAMES = {name.casefold() for term in TERMS for name in [term["term_name"], *term["aliases"]]}
CONCEPTS = TERM_NAMES | {
    "partuturan",
    "tarombo",
    "marga",
    "dalihan na tolu",
    "hula-hula",
    "dongan tubu",
}
BATAK_DOMAIN_MARKERS = {
    "batak",
    "batak toba",
    "partuturan",
    "tarombo",
    "martarombo",
    "dalihan na tolu",
    "ulos",
    "gondang",
    "umpasa",
    "mangulosi",
}
DEFINITION = re.compile(
    r"^\s*(?:"
    r"apa\s+(?:itu|makna|arti|pengertian|perbedaan|beda)"
    r"|apa\s+yang\s+dimaksud\s+dengan"
    r"|jelaskan\s+perbedaan"
    r")\s+"
    r"(.+?)"
    r"(?:\s+dalam\s+partuturan(?:\s+batak\s+toba)?)?"
    r"[?!.]*$",
    re.I,
)
ASSERTION = re.compile(r"^\s*apakah\s+(.+?)\s+adalah\s+(.+?)\s+dari\s+(.+?)[?!.]*$", re.I)

NAME = r"[^?!,.;:]+?"

# Captures carry roles, not IDs. Canonicalization and person resolution happen separately.
REVERSE_PATTERNS = tuple(re.compile(pattern, re.I) for pattern in (
    r"siapa(?: saja| sajakah|kah)? (?P<term>.+?) (?:dari|bagi) (?P<ego>.+)",
    r"(?P<ego>.+?) (?:punya|memiliki) berapa (?:orang )?(?P<term>.+)",
    r"siapa(?: saja)? yang (?:disebut|dipanggil) (?P<term>.+?) oleh (?P<ego>.+)",
    r"(?:tampilkan|sebutkan) (?:orang-orang|individu|semua orang) yang (?:merupakan|menjadi) (?P<term>.+?) (?:dari|bagi) (?P<ego>.+)",
    r"siapa(?: saja)? (?P<term>.+?) (?P<ego>saya|aku|dia)",
))


def reverse_slots(question):
    text = question.strip().rstrip("?.!").strip()
    for pattern in REVERSE_PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            return match.groupdict()
    missing_ego = re.fullmatch(r"siapa(?: saja)? (.+)", text, re.I)
    if missing_ego and reverse_terms(missing_ego[1]):
        return {"term": missing_ego[1], "ego": ""}
    return None


def reverse_terms(label):
    key = label.casefold().strip()
    return [t for t in TERMS if key in {v.casefold() for v in
            (t["term_id"], t["term_name"], *t["aliases"])}]

PATTERNS = (
    # X memanggil Y apa? => ego X, target Y
    (re.compile(rf"^\s*({NAME})\s+memanggil\s+({NAME})\s+(?:apa|dengan\s+sebutan\s+apa)\s*[?.!]*$", re.I), (1, 2)),
    # X itu apanya Y? => ego Y, target X
    (re.compile(rf"^\s*({NAME})\s+itu\s+apa(?:nya|\s+nya)\s+({NAME})\s*[?.!]*$", re.I), (2, 1)),
    # X bagi Y disebut apa? => ego Y, target X
    (re.compile(rf"^\s*({NAME})\s+bagi\s+({NAME})\s+(?:disebut\s+apa|apa)\s*[?.!]*$", re.I), (2, 1)),
    # Apa hubungan X dengan Y? => ego X, target Y (documented convention)
    (re.compile(rf"^\s*(?:apa|bagaimana)\s+hubungan\s+({NAME})\s+dengan\s+({NAME})\s*[?.!]*$", re.I), (1, 2)),
)

INVALID_NAMES = {"saya", "aku", "dia", "beliau", "kamu", "kami", "kita", "mereka"}


def explicit_pair(question: str) -> Optional[tuple[str, str]]:
    if not isinstance(question, str):
        return None
    assertion = ASSERTION.fullmatch(question)
    if assertion and assertion[2].casefold() in TERM_NAMES:
        ego, target = assertion[3].strip(), assertion[1].strip()
        if ego.casefold() != target.casefold() and not {ego.casefold(), target.casefold()} & INVALID_NAMES:
            return ego, target
    for pattern, (ego_index, target_index) in PATTERNS:
        match = pattern.fullmatch(question.strip())
        if not match:
            continue
        names = [re.sub(r"\s+", " ", x.strip(" .?!")) for x in match.groups()]
        if any(not name or name.casefold() in INVALID_NAMES for name in names):
            return None
        if names[0].casefold() == names[1].casefold():
            return None
        return names[ego_index-1], names[target_index-1]
    return None


def definition_topics(question):
    if not isinstance(question, str):
        return []

    definition = DEFINITION.fullmatch(question.strip())

    if not definition:
        return []

    topics = [
        topic.strip().casefold()
        for topic in re.split(
            r"\s+(?:dan|atau)\s+",
            definition[1],
            maxsplit=1,
            flags=re.IGNORECASE,
        )
    ]

    if (
        len(topics) == 2
        and len(set(topics)) == 2
        and all(_is_known_batak_topic(topic) for topic in topics)
    ):
        return topics

    return []

EXPLICIT_SINGLE_DEFINITION = re.compile(
    r"^\s*(?:"
    r"(?:jelaskan|uraikan|terangkan)\s+(?:makna|arti|pengertian)"
    r"|apa\s+yang\s+dimaksud\s+dengan(?:\s+istilah)?"
    r")\s+"
    r"(.+?)"
    r"(?:\s+dalam\s+(?:adat|partuturan|"
    r"hubungan(?:\s+kekerabatan)?)"
    r"(?:\s+batak\s+toba)?|\s+batak\s+toba)?"
    r"[?!.]*$",
    re.I,
)


def single_definition_topic(question):
    """
    Mengenali permintaan definisi satu istilah.

    Mendukung bentuk:
    - Jelaskan arti X.
    - Uraikan pengertian X.
    - Terangkan makna X.
    - Apa yang dimaksud dengan X?
    - Apa yang dimaksud dengan istilah X dalam hubungan
      kekerabatan Batak Toba?

    Topik tetap harus dikenali oleh kosakata Batak atau
    dokumen pengetahuan yang tersedia.
    """
    if not isinstance(question, str):
        return None

    match = EXPLICIT_SINGLE_DEFINITION.fullmatch(question.strip())

    if not match:
        return None

    topic = match.group(1).casefold().strip()

    return topic if _is_known_batak_topic(topic) else None

def _is_known_batak_topic(topic):
    """
    Memeriksa apakah topik dikenal oleh kosakata normalizer
    atau dikenali berdasarkan data JSON pengetahuan Batak.
    """
    if not isinstance(topic, str) or not topic.strip():
        return False

    topic = topic.casefold().strip()

    if topic in CONCEPTS:
        return True

    # Lazy import untuk menghindari circular import saat
    # modul normalizer pertama kali dimuat.
    from knowledge.batak_knowledge import kenali_istilah_batak

    return bool(kenali_istilah_batak(topic))


def extract_knowledge_topics(question: str):
    """
    Mengambil istilah pengetahuan yang benar-benar disebut dalam
    pertanyaan berdasarkan judul korpus dan alias yang sudah ada.

    Fungsi ini hanya membantu jalur RAG mengenali konsep; fungsi ini
    tidak menentukan atau mengubah hubungan antarindividu.
    """
    if not isinstance(question, str) or not question.strip():
        return []

    from knowledge.batak_knowledge import (
        ALIAS_PENGETAHUAN,
        muat_pengetahuan_batak,
    )

    def normalize(value):
        value = str(value or "").casefold().replace("-", " ").replace("_", " ")
        value = re.sub(r"[^\w\s]", " ", value)
        return re.sub(r"\s+", " ", value).strip()

    text = normalize(question)
    candidates = {}

    # Istilah dari nama rule dan judul dokumen PT001-PT054.
    for term in CONCEPTS:
        normalized = normalize(term)
        if len(normalized) > 1:
            candidates.setdefault(normalized, normalized)

    for document in muat_pengetahuan_batak():
        title = normalize(document.get("judul", ""))
        if title.startswith("pengertian "):
            title = title[len("pengertian "):].strip()
        # Suffix cakupan pada judul bukan bagian dari nama istilah.
        title = re.sub(r"\s+batak toba$", "", title).strip()
        for term in re.split(r"\s+(?:atau|/|dan)\s+", title):
            term = normalize(term)
            if term and len(term) > 1:
                candidates.setdefault(term, term)

    # PT054 memuat istilah Dongan Saripe di dalam isi, sedangkan
    # judul entri menggunakan nama Ripe.
    candidates.setdefault("dongan saripe", "dongan saripe")

    # Alias frasa memetakan ungkapan alami ke nama entri.
    for alias, titles in ALIAS_PENGETAHUAN.items():
        alias_normal = normalize(alias)
        if len(alias_normal.split()) < 2:
            continue
        for title in titles:
            title_normal = normalize(title)
            if title_normal.startswith("pengertian "):
                title_normal = title_normal[len("pengertian "):].strip()
            title_normal = re.sub(r"\s+batak toba$", "", title_normal).strip()
            # Jika judul berisi dua nama alternatif, gunakan nama yang
            # pertama sebagai bentuk pencarian yang stabil.
            title_normal = re.split(r"\s+atau\s+", title_normal)[0].strip()
            candidates.setdefault(alias_normal, title_normal)

    # Cocokkan frasa terpanjang terlebih dahulu agar "Anggi Boru"
    # tidak dihitung sekaligus sebagai "Boru".
    matches = []
    for candidate in sorted(candidates, key=lambda value: (-len(value), value)):
        pattern = r"(?<!\w)" + re.escape(candidate) + r"(?!\w)"
        for match in re.finditer(pattern, text):
            if any(match.start() < end and match.end() > start for start, end, _ in matches):
                continue
            matches.append((match.start(), match.end(), candidates[candidate]))

    matches.sort(key=lambda item: item[0])
    topics = []
    seen = set()
    for _, _, topic in matches:
        key = normalize(topic)
        if key and key not in seen:
            seen.add(key)
            topics.append(topic)
    return topics


def _is_personal_relationship_pair(question: str, topics) -> bool:
    """Jangan mengambil alih pertanyaan hubungan antarindividu ke RAG."""
    pair = explicit_pair(question)
    if not pair:
        return False

    normalized_topics = {re.sub(r"\s+", " ", str(t).casefold().replace("-", " ")).strip() for t in topics}
    generic_roles = {
        "ayah", "ibu", "bapak", "mama", "papa", "orang tua",
        "saudara", "saudara laki laki", "saudara perempuan",
        "anak", "suami", "istri", "keluarga", "kakek", "nenek",
    }
    normalized_pair = [re.sub(r"\s+", " ", str(v).casefold().replace("-", " ")).strip() for v in pair]
    has_topic = any(value in normalized_topics for value in normalized_pair)
    if not has_topic:
        return False

    # Contoh "Bou dengan ayah" adalah pertanyaan konsep.
    # Nama orang seperti "Ama Very" tetap diserahkan ke jalur KG.
    return any(value not in normalized_topics and value not in generic_roles for value in normalized_pair)

def routing_hint(question):
    """Return deterministic routing hints for explicit question patterns."""

    if not isinstance(question, str):
        return None

    question_text = question.strip()

    if not question_text:
        return (
            "UNCLEAR",
            "Sebutkan topik atau istilah yang ingin dijelaskan.",
        )

    # 1. Pertanyaan yang tidak memiliki objek atau konteks jelas.
    if re.fullmatch(
        r"(?:jelaskan|uraikan|terangkan|bahas|"
        r"apa maksud(?:nya)?|bagaimana dengan)\s+"
        r"(?:itu|ini|hal tersebut|yang tadi)[?!.]*",
        question_text,
        re.I,
    ):
        return (
            "UNCLEAR",
            "Sebutkan topik atau istilah yang ingin dijelaskan.",
        )

    # 2. Pertanyaan hubungan tanpa identitas individu yang jelas.
    if re.fullmatch(
        r"(?:apa|bagaimana)\s+hubungan\s+"
        r"(?:saya|aku)\s+dengan\s+(?:dia|beliau)[?!.]*",
        question_text,
        re.I,
    ):
        return (
            "UNCLEAR",
            "Sebutkan nama kedua individu agar arah hubungannya jelas.",
        )

    definition = DEFINITION.fullmatch(question_text)
    explicit_definition_topic = single_definition_topic(
                question_text
            )
    paired = explicit_pair(question_text)

    # 3A. Pengenalan pertanyaan RAG berbasis konsep korpus.
    # Mendukung variasi seperti "Nantulang itu siapa?",
    # "Siapa itu Lae?", dan pertanyaan perbandingan dua istilah.
    detected_topics = extract_knowledge_topics(question_text)
    compare_question = bool(re.search(
        r"\b(?:perbedaan|beda|bandingkan|dibandingkan)\b",
        question_text,
        re.I,
    ))

    if _is_personal_relationship_pair(question_text, detected_topics):
        return "RELATIONSHIP_QUERY", ""

    if (
        len(detected_topics) >= 2
        and compare_question
        and not reverse_slots(question_text)
    ):
        return "GENERAL_KNOWLEDGE", ""

    has_knowledge_question_form = bool(
        re.match(
            r"^\s*(?:apa|siapa|bagaimana|jelaskan|uraikan|terangkan|sebutkan|mengapa|kenapa|kalau|jika)\b",
            question_text,
            re.I,
        )
        or re.search(
            r"\b(?:itu|adalah)\s+(?:siapa|apa)\s*[?!.]*$",
            question_text,
            re.I,
        )
    )

    has_personal_reference = bool(re.search(
        r"\b(?:saya|aku|gue|gua|kami|kita)\b",
        question_text,
        re.I,
    ))
    is_calling_term_question = bool(re.search(
        r"\b(?:memanggil(?:nya)?|menyebut(?:nya)?)\s+apa\b|"
        r"\bapa\s+(?:sebutan|panggilan)\s+untuk\b",
        question_text,
        re.I,
    ))

    if (
        detected_topics
        and has_knowledge_question_form
        and not reverse_slots(question_text)
        and not (has_personal_reference and not is_calling_term_question)
    ):
        return "GENERAL_KNOWLEDGE", ""

    # 3. Pemeriksaan definisi istilah.
    if definition or explicit_definition_topic:
        topic = (
            explicit_definition_topic
            if explicit_definition_topic
            else definition[1].casefold().strip()
        )

        if re.search(
            r"\b(hubungan|memanggil|saya|aku|dia|apakah)\b",
            topic,
        ) and re.search(r"\b(dan|serta)\b|[?;]", topic):
            return (
                "UNCLEAR",
                "Apakah Anda ingin definisi istilah atau hubungan dua individu?",
            )

        has_batak_marker = any(
            re.search(
                rf"(?<!\w){re.escape(marker)}(?!\w)",
                question_text,
                re.I,
            )
            for marker in BATAK_DOMAIN_MARKERS
        )

        if (
            _is_known_batak_topic(topic)
            or definition_topics(question_text)
            or has_batak_marker
        ):
            return "GENERAL_KNOWLEDGE", ""

    # 4. Pertanyaan kewajiban atau peran istilah kekerabatan
    # dalam kegiatan adat.
    has_kinship_term = any(
        re.search(
            rf"\b{re.escape(term)}\b",
            question_text,
            re.I,
        )
        for term in TERM_NAMES
    )

    has_cultural_duty = re.search(
        r"\b(?:kewajiban|wajib|harus|tugas|peran|fungsi|"
        r"kehadiran|hadir)\b",
        question_text,
        re.I,
    )

    has_ceremony_context = re.search(
        r"\b(?:pesta|upacara|ulaon|adat)\b",
        question_text,
        re.I,
    )

    if (
        has_kinship_term
        and has_cultural_duty
        and has_ceremony_context
    ):
        return "GENERAL_KNOWLEDGE", ""

    # 5. Pertanyaan mengenai unsur utama Dalihan Na Tolu.
    dalihan_elements = (
        re.search(
            r"\bdalihan\s+na\s+tolu\b",
            question_text,
            re.I,
        )
        and re.search(
            r"\b(?:unsur|bagian|elemen)\b",
            question_text,
            re.I,
        )
        and re.search(
            r"\b(?:apa|siapa|sebutkan|jelaskan|terdiri)\b",
            question_text,
            re.I,
        )
    )

    if dalihan_elements:
        return "GENERAL_KNOWLEDGE", ""

    # 6. Pertanyaan mengenai peran unsur Dalihan Na Tolu.
    dalihan_role = (
        re.search(
            r"\b(?:peran|tugas|fungsi)\b",
            question_text,
            re.I,
        )
        and re.search(
            r"\b(?:dalihan\s+na\s+tolu|hula-hula|dongan\s+tubu|boru)\b",
            question_text,
            re.I,
        )
        and re.search(
            r"\b(?:unsur|masing-masing|setiap|ketiga)\b",
            question_text,
            re.I,
        )
    )

    if dalihan_role:
        return "GENERAL_KNOWLEDGE", ""

    # 7. Pertanyaan hubungan dua individu yang dinyatakan secara eksplisit.
    if (
        paired
        and not any(n.casefold() in CONCEPTS for n in paired)
        and (
            ASSERTION.fullmatch(question_text)
            or all(n[0].isupper() for n in paired)
        )
    ):
        return "RELATIONSHIP_QUERY", ""

    # 8. Definisi yang secara eksplisit ditanyakan tetapi
    # tidak memiliki penanda cakupan TuturIn.
    if definition:
        return "OTHER", ""

    # 9. Pertanyaan prosedural yang jelas berada di luar cakupan.
    if re.match(
        r"^\s*bagaimana\s+cara\b",
        question_text,
        re.I,
    ):
        has_scope_anchor = any(
            re.search(
                rf"(?<!\w){re.escape(term)}(?!\w)",
                question_text,
                re.I,
            )
            for term in (CONCEPTS | BATAK_DOMAIN_MARKERS)
        )

        if not has_scope_anchor:
            return "OTHER", ""

    return None
