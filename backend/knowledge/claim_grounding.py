"""Bind rendered RAG sentences to complete, verified source passages."""
import re

from nlp.relationship_query_normalizer import (
    DEFINITION,
    definition_topics,
    single_definition_topic,
)
from knowledge.batak_knowledge import meminta_unsur_dalihan, meminta_unsur_dan_peran_dalihan
from knowledge.batak_knowledge import (
    meminta_peran_keseluruhan_dalihan,
)

LEADS = ("", "Menurut dokumen, ", "Berdasarkan sumber, ", "Dalam sumber ini, ")
MARKER = "{{bukti}}"


def clean(value):
    return " ".join(value.split()) if isinstance(value, str) else ""


def pieces(content):
    return re.split(r"(?<=[.!?])\s+", clean(content))


def conflict(doc, documents):
    """Abstain on competing accounts. A different document title alone proves no agreement."""
    topic = clean(doc["judul"]).casefold().removeprefix("pengertian ")
    for other in documents:
        if other is doc or clean(other.get("isi")) == clean(doc["isi"]):
            continue
        same_term = doc.get("term_id") and doc["term_id"] == other.get("term_id")
        other_topic = clean(other.get("judul")).casefold().removeprefix("pengertian ")
        content = clean(other.get("isi")).casefold()
        if other_topic.startswith(topic + " "):
            content = content.replace(other_topic, "")
        defines_topic = re.search(r"(?<!\w)" + re.escape(topic) +
                                  r"\s+(?:adalah|merupakan|memiliki|berlaku|hanya|berarti)\b", content)
        if doc["id"] == other.get("id") or same_term or topic == other_topic or defines_topic:
            return True
    return False


def passage_options(question, doc):
    """Whole documents keep qualifiers attached. Split only the corpus's explicit two-part definition."""
    sentences = pieces(doc["isi"])
    full = {"lengkap": sentences}
    if doc["id"] != "knowledge:PT034" or doc["judul"].casefold() != "pengertian tunggane":
        return full
    q = clean(question).casefold()
    definition = DEFINITION.fullmatch(q)

    generic_tunggane_definition = any(
        re.fullmatch(pattern, q)
        for pattern in (
            r"apa (?:itu|makna|arti|pengertian) tunggane"
            r"(?: dalam (?:partuturan|hubungan(?: kekerabatan)?|adat)"
            r"(?: batak toba)?| batak toba)?[?!.]*",

            r"apa yang dimaksud dengan tunggane"
            r"(?: dalam (?:partuturan|hubungan(?: kekerabatan)?|adat)"
            r"(?: batak toba)?| batak toba)?[?!.]*",

            r"jelaskan (?:makna|arti|pengertian) tunggane"
            r"(?: dalam (?:partuturan|hubungan(?: kekerabatan)?|adat)"
            r"(?: batak toba)?| batak toba)?[?!.]*",
        )
    )

    if (
        (definition and definition[1].strip() == "tunggane")
        or generic_tunggane_definition
        or re.fullmatch(
            r"(?:jelaskan|sebutkan|apa saja) "
            r"(?:kedua |dua )?(?:makna|penggunaan|arti) tunggane[?!.]*",
            q,
        )
    ):
        return full
    if len(sentences) != 4 or not all(line.startswith(prefix) for line, prefix in zip(
            sentences, ("Tunggane memiliki dua penggunaan bagi ego laki-laki.", "Pertama, ",
                        "Kedua, ", "Pada penggunaan kedua, "))):
        return {}
    # Restrict specific answers to questions expressible in the documented roles.
    # An unrecognized premise (ceremony, obligation, other actors, etc.) needs more evidence.
    vocabulary = set(re.findall(r"\w+", doc["isi"].casefold())) | set(
        "apa apakah arti itu makna pertama kedua penggunaan pengertian tunggane bagi untuk "
        "sebutan sapaan siapa bagaimana dengan dari istri seorang abang adik oleh "
        "dalam partuturan disebut menyebut memanggil dipanggil sebagai kandung biologis "
        "harus selalu hanya semua juga bisa berlaku perempuan saudari ke dan atau pola "
        "ini struktur hubungan laki istrinya pada dimaksud yang dimaksudkan bagaimana jelaskan kepada menggunakan memanggilnya seorang suaminya".split())
    if set(re.findall(r"\w+", q)) - vocabulary:
        return {}
    first = bool(re.search(r"\b(pertama|istri|istrinya|abang|adik)\b", q))
    second = bool(re.search(r"\b(kedua|ito|suami|kandung|biologis)\b", q))
    if first == second or "semua" in q.split():
        return {}
    if first:
        return {"pertama": sentences[:2]}
    return {"kedua": [sentences[0], *sentences[2:]]}



def eligible_documents(question, documents):
    """Return verified documents that are relevant and have usable passages."""

    verified = [
        doc for doc in documents
        if doc.get("status_verifikasi") == "terverifikasi"
    ]

    definition = DEFINITION.fullmatch(clean(question))

    topic = single_definition_topic(question)

    if topic is None and definition:
        topic = definition[1].strip().casefold()

    exact = [
        doc for doc in verified
        if topic == clean(doc["judul"]).casefold().removeprefix("pengertian ")
    ]

    if not exact and re.search(r"\btunggane\b(?!\s+lae)", question, re.I):
        exact = [
            doc for doc in verified
            if doc["judul"].casefold() == "pengertian tunggane"
        ]

        if not exact:
            return []

    candidates = exact or verified

    return [
        doc
        for doc in candidates
        if not conflict(doc, candidates)
        and passage_options(question, doc)
    ]


def natural_sentence(quote, doc):
    """
    Mengubah struktur kalimat sumber menjadi bahasa Indonesia
    yang lebih alami tanpa mengubah pelaku atau makna hubungan.
    """

    quote = clean(quote)
    title = clean(doc.get("judul", ""))

    topic = re.sub(
        r"^pengertian\s+",
        "",
        title,
        flags=re.IGNORECASE,
    ).strip()

    if not quote or not topic:
        return quote

    topic_pattern = re.escape(topic)

    # -------------------------------------------------
    # 1. Pola sebutan yang digunakan oleh seseorang
    # -------------------------------------------------

    pattern = (
        rf"^{topic_pattern} merupakan sebutan yang digunakan "
        rf"oleh seorang (laki-laki|perempuan) "
        rf"untuk menyebut (.+)$"
    )

    match = re.match(pattern, quote, flags=re.IGNORECASE)

    if match:
        actor, relative = match.groups()

        return (
            f"Seorang {actor.lower()} menggunakan "
            f"sapaan {topic} untuk menyebut {relative}"
        )

    # -------------------------------------------------
    # 2. Pola istilah yang digunakan oleh seseorang
    # -------------------------------------------------

    pattern = (
        rf"^{topic_pattern} merupakan istilah yang digunakan "
        rf"oleh (.+?) untuk menyebut (.+)$"
    )

    match = re.match(pattern, quote, flags=re.IGNORECASE)

    if match:
        actor, relative = match.groups()

        return (
            f"Istilah {topic} digunakan oleh "
            f"{actor} untuk menyebut {relative}"
        )

        # -------------------------------------------------
    # 3. Pola sebutan untuk seseorang atau hubungan
    # -------------------------------------------------

    pattern = (
        rf"^{topic_pattern} merupakan sebutan untuk (.+)$"
    )

    match = re.match(pattern, quote, flags=re.IGNORECASE)

    if match:
        relative = match.group(1)

        return f"{topic} adalah sebutan untuk {relative}"

    # -------------------------------------------------
    # 4. Pola istilah untuk menjelaskan sesuatu
    # -------------------------------------------------

    pattern = (
        rf"^{topic_pattern} merupakan istilah untuk (.+)$"
    )

    match = re.match(pattern, quote, flags=re.IGNORECASE)

    if match:
        explanation = match.group(1)

        return f"Istilah {topic} digunakan untuk {explanation}"

    # -------------------------------------------------
    # 5. Penyederhanaan kalimat definisi
    # -------------------------------------------------

    prefix = topic + " merupakan "

    if quote.casefold().startswith(prefix.casefold()):
        return topic + " adalah " + quote[len(prefix):]

    # Jika tidak ada pola yang aman untuk diubah,
    # pertahankan kalimat sumber apa adanya.
    return quote


def verify_answer(answer, question, docs, ids):
    """Return server-derived support for every displayed factual sentence, or None."""

    # Istilah kewajiban dan tanggung jawab yang sama
    # dengan klasifikasi pada generator PT018.
    pt018_duty_terms = (
        "kewajiban",
        "tanggung jawab",
        "bertanggung jawab",
        "keharusan",
        "diharuskan",
        "diwajibkan",
        "wajib",
    )

    # Pastikan pertanyaan benar-benar menyebut salah satu
    # unsur Dalihan Na Tolu.
    has_dalihan_role = bool(
        re.search(
            r"\bhula[\s-]*hula\b"
            r"|\bdongan\s+(?:tubu|sabutuha)\b"
            r"|\bboru\b",
            question,
            re.IGNORECASE,
        )
    )

    # Pertanyaan tentang tanggung jawab/kewajiban unsur
    # harus diprioritaskan ke validasi khusus PT018.
    is_pt018_duty_query = (
        has_dalihan_role
        and any(
            term in question.casefold()
            for term in pt018_duty_terms
        )
    )

    if (
        meminta_peran_keseluruhan_dalihan(question)
        or is_pt018_duty_query
    ):

        judul_pt018 = (
            "kedudukan dan fungsi tiga unsur dalihan na tolu"
        )

        if len(ids) != 1:
            return None

        selected = [
            doc for doc in docs
            if (
                doc.get("id") == ids[0]
                and clean(doc.get("judul")).casefold() == judul_pt018
                and doc.get("status_verifikasi") == "terverifikasi"
            )
        ]

        if len(selected) != 1:
            return None

        doc = selected[0]
        source = clean(doc.get("isi", ""))
        source_sentences = pieces(source)
        answer_sentences = pieces(answer)

        if not answer_sentences:
            return None

        role_patterns = {
            "hula-hula": r"\bhula[\s-]*hula\b",
            "dongan-tubu": r"\bdongan\s+(?:tubu|sabutuha)\b",
            "boru": r"\bboru\b",
        }

        matched_roles = [
            role
            for role, pattern in role_patterns.items()
            if re.search(pattern, question, re.I)
        ]

        role_phrases = {
            "hula-hula": (
                "Hula-hula merupakan pihak pemberi perempuan "
                "dalam hubungan perkawinan"
            ),
            "dongan-tubu": (
                "Dongan Tubu merupakan kerabat semarga"
            ),
            "boru": (
                "Boru merupakan pihak penerima perempuan"
            ),
        }

        limitation = (
            "Penjelasan mengenai tugas, tanggung jawab, dan "
            "bentuk keterlibatan masing-masing unsur harus "
            "mengikuti hasil validasi tokoh adat Batak Toba."
        )

        claims = []

        # Samakan klasifikasi pertanyaan kewajiban dengan generator PT018.
        is_duty_question = any(
            term in question.casefold()
            for term in pt018_duty_terms
        )
        # Pertanyaan kewajiban tidak boleh menghasilkan
        # klaim definisi peran yang tidak diminta.
        if is_duty_question and matched_roles:

            # Generator hanya menghasilkan kalimat pembatasan.
            if (
                len(answer_sentences) != 1
                or clean(answer_sentences[0]).casefold()
                != clean(limitation).casefold()
            ):
                return None

            # Kalimat pembatasan wajib tersedia secara utuh
            # dalam sumber PT018.
            limitation_source_sentence = next(
                (
                    sentence
                    for sentence in source_sentences
                    if sentence.casefold() == limitation.casefold()
                ),
                None,
            )

            if limitation_source_sentence is None:
                return None

            claims = [
                {
                    "text": limitation,
                    "quote": limitation_source_sentence,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                }
            ]

        # Pertanyaan yang hanya menyebut satu unsur.
        elif len(matched_roles) == 1:

            expected_role = role_phrases[matched_roles[0]]

            # Jawaban harus berisi dua bagian yang didukung PT018:
            # penjelasan unsur dan batasan validasi tokoh adat.
            expected_answer = (
                expected_role + ". " + limitation
            )

            if clean(answer).casefold() != expected_answer.casefold():
                return None

            # Cari kalimat sumber yang memuat penjelasan unsur.
            role_source_sentence = next(
                (
                    sentence
                    for sentence in source_sentences
                    if expected_role.casefold() in sentence.casefold()
                ),
                None,
            )

            # Batasan harus tersedia secara utuh dalam sumber.
            limitation_source_sentence = next(
                (
                    sentence
                    for sentence in source_sentences
                    if sentence.casefold() == limitation.casefold()
                ),
                None,
            )

            if (
                role_source_sentence is None
                or limitation_source_sentence is None
            ):
                return None

            claims = [
                {
                    "text": expected_role + ".",
                    "quote": role_source_sentence,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                },
                {
                    "text": limitation,
                    "quote": limitation_source_sentence,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                },
            ]

        # Pertanyaan mengenai keseluruhan unsur.
        
        # Pertanyaan yang menyebut beberapa unsur Dalihan Na Tolu.
        elif len(matched_roles) > 1:

            # Susunan jawaban harus sama dengan klausa yang
            # dihasilkan generator, diikuti batasan validasi adat.
            expected_sentences = [
                role_phrases[role] + "."
                for role in matched_roles
            ] + [limitation]

            if (
                len(answer_sentences) != len(expected_sentences)
                or [
                    clean(sentence).casefold()
                    for sentence in answer_sentences
                ]
                != [
                    clean(sentence).casefold()
                    for sentence in expected_sentences
                ]
            ):
                return None

            # Setiap klausa peran harus ditemukan dalam kalimat
            # sumber PT018, bukan harus menjadi kalimat utuh.
            for role in matched_roles:
                expected_role = role_phrases[role]

                role_source_sentence = next(
                    (
                        sentence
                        for sentence in source_sentences
                        if expected_role.casefold() in sentence.casefold()
                    ),
                    None,
                )

                if role_source_sentence is None:
                    return None

                claims.append(
                    {
                        "text": expected_role + ".",
                        "quote": role_source_sentence,
                        "knowledge_id": doc["id"],
                        "status": "SUPPORTED",
                    }
                )

            # Batasan validasi tokoh adat tetap harus ditemukan
            # secara utuh di dalam sumber PT018.
            limitation_source_sentence = next(
                (
                    sentence
                    for sentence in source_sentences
                    if sentence.casefold() == limitation.casefold()
                ),
                None,
            )

            if limitation_source_sentence is None:
                return None

            claims.append(
                {
                    "text": limitation,
                    "quote": limitation_source_sentence,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                }
            )

        # Pertanyaan umum mengenai keseluruhan unsur.
        # Pertahankan validasi lama untuk kasus ini.
        else:

            if any(
                sentence not in source_sentences
                for sentence in answer_sentences
            ):
                return None

            claims = [
                {
                    "text": sentence,
                    "quote": sentence,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                }
                for sentence in answer_sentences
            ]

        return {
            "valid": True,
            "reason": "SUPPORTED_PT018_ROLE_DOCUMENT",
            "claims": claims,
        }

    if meminta_unsur_dalihan(question):
        required_titles = [
            "pengertian hula-hula",
            "pengertian dongan tubu",
            "pengertian boru",
        ]

        if len(ids) != 3 or len(set(ids)) != 3:
            return None

        verified = [
            doc for doc in docs
            if doc.get("status_verifikasi") == "terverifikasi"
        ]

        selected = []

        for title, knowledge_id in zip(required_titles, ids):
            matches = [
                doc for doc in verified
                if doc.get("id") == knowledge_id
                and clean(doc.get("judul")).casefold() == title
            ]

            if len(matches) != 1:
                return None

            selected.append(matches[0])

        remaining = pieces(answer)
        claims = []

        for doc in selected:
            quotes = passage_options(
                f"Apa itu {doc['judul'].removeprefix('Pengertian ')}?",
                doc,
            ).get("lengkap", [])

            if not quotes or len(remaining) < len(quotes):
                return None

            actual = remaining[:len(quotes)]
            remaining = remaining[len(quotes):]

            for text, quote in zip(actual, quotes):
                if text not in (
                    quote,
                    natural_sentence(quote, doc),
                    quote.replace(" merupakan ", " adalah ", 1)
                    if quote.startswith(
                        doc["judul"].removeprefix("Pengertian ") + " merupakan "
                    )
                    else quote,
                ):
                    return None

                claims.append({
                    "text": text,
                    "quote": quote,
                    "knowledge_id": doc["id"],
                    "status": "SUPPORTED",
                })

        if remaining:
            return None

        return {
            "valid": True,
            "reason": "SUPPORTED_THREE_DALIHAN_DOCUMENTS",
            "claims": claims,
        }

    topics = definition_topics(question)
    if topics:
        # -------------------------------------------------
        # SHARED DOCUMENT: DUA ISTILAH, SATU SUMBER
        # -------------------------------------------------

        if len(ids) == 1 and len(topics) == 2:

            key = ids[0]

            matches = [
                doc for doc in eligible_documents(
                    f"Apa itu {topics[0]}?",
                    docs,
                )
                if (
                    doc.get("id") == key
                    and clean(doc.get("judul")).casefold()
                    == "pengertian ripe"
                    and doc.get("status_verifikasi")
                    == "terverifikasi"
                )
            ]

            if len(matches) != 1:
                return None

            doc = matches[0]
            content = clean(doc.get("isi")).casefold()

            # Kedua istilah harus benar-benar terdapat
            # dalam isi dokumen yang sama.
            if not all(
                re.search(
                    r"\b" + re.escape(topic) + r"\b",
                    content,
                    re.IGNORECASE,
                )
                for topic in topics
            ):
                return None

            # Pastikan dokumen yang sama juga relevan
            # terhadap istilah kedua.
            second_topic_docs = eligible_documents(
                f"Apa itu {topics[1]}?",
                docs,
            )

            if not any(
                item.get("id") == key
                for item in second_topic_docs
            ):
                return None

            options = passage_options(
                f"Apa itu {topics[0]}?",
                doc,
            )

            source_lines = options.get("lengkap", [])

            expected = []
            original = []

            for line in source_lines:

                rendered = natural_sentence(line, doc)

                expected.extend(pieces(rendered))
                original.extend(pieces(line))

            actual = pieces(answer)

            normalize_sentence = lambda value: (
                re.sub(
                    r"[.!?]+$",
                    "",
                    clean(value),
                ).casefold()
            )

            if (
                not actual
                or len(actual) != len(expected)
                or len(original) != len(actual)
            ):
                return None

            if [
                normalize_sentence(item)
                for item in actual
            ] != [
                normalize_sentence(item)
                for item in expected
            ]:
                return None

            # Jawaban wajib mencakup kedua istilah.
            answer_lower = clean(answer).casefold()

            if not all(
                re.search(
                    r"\b" + re.escape(topic) + r"\b",
                    answer_lower,
                    re.IGNORECASE,
                )
                for topic in topics
            ):
                return None

            claims = []

            for text, quote in zip(actual, original):
                claims.append({
                    "text": text,
                    "quote": quote,
                    "knowledge_id": key,
                    "status": "SUPPORTED",
                })

            return {
                "valid": True,
                "reason": "SUPPORTED_SHARED_DOCUMENT_DEFINITIONS",
                "claims": claims,
            }

        # -------------------------------------------------
        # VALIDASI LAMA: DUA DOKUMEN BERBEDA
        # -------------------------------------------------
        if len(ids) != 2 or len(set(ids)) != 2:
            return None
        claims = []
        remaining = pieces(answer)
        for topic, key in zip(topics, ids):
            query = f"Apa itu {topic}?"
            matches = [d for d in eligible_documents(query, docs) if d["id"] == key
                       and clean(d["judul"]).casefold() == "pengertian " + topic]
            if len(matches) != 1:
                return None
            doc = matches[0]
            count = len(pieces(doc["isi"]))
            text = " ".join(remaining[:count])
            remaining = remaining[count:]
            support = verify_answer(text, query, docs, [key])
            if not support:
                return None
            claims.extend(support["claims"])
        if not remaining:
            return {"valid": True, "reason": "SUPPORTED_PASSAGES", "claims": claims}
        return None
    if len(ids) != 1:
        return None
    doc = next((d for d in eligible_documents(question, docs) if d.get("id") == ids[0]), None)
    if not doc:
        return None
    for name, lines in passage_options(question, doc).items():
        for lead in LEADS:
            body = clean(answer).removeprefix(lead)
            actual = pieces(body)
            if len(actual) != len(lines):
                continue
            claims = []
            for text, quote in zip(actual, lines):
                if text not in (quote, natural_sentence(quote, doc),
                                quote.replace(" merupakan ", " adalah ", 1)
                                if quote.startswith(doc["judul"].removeprefix("Pengertian ") + " merupakan ")
                                else quote):
                    break
                claims.append({"text": text, "quote": quote, "knowledge_id": doc["id"],
                               "status": "SUPPORTED"})
            else:
                return {"valid": True, "reason": "SUPPORTED_PASSAGE", "passage": name,
                        "claims": claims}
    return None

def verify_natural_answer(answer, question, docs, ids, passage=None):
    """
    Conservative grounding for natural-language RAG answers.

    This validator is intentionally separate from verify_answer()
    so existing deterministic and special-case validation remains intact.
    """

    if not isinstance(answer, str) or not clean(answer):
        return None

    if not isinstance(ids, list) or len(ids) != 1:
        return None

    if len(set(ids)) != 1:
        return None

    knowledge_id = ids[0]

    verified = [
        doc for doc in docs
        if (
            doc.get("id") == knowledge_id
            and doc.get("status_verifikasi") == "terverifikasi"
        )
    ]

    if len(verified) != 1:
        return None

    doc = verified[0]

    # Special documents must continue using their existing validators.
    title = clean(doc.get("judul")).casefold()

    if (
        title == "kedudukan dan fungsi tiga unsur dalihan na tolu"
        or title == "pengertian tunggane"
        or title.startswith("pengertian hula-hula")
        or title.startswith("pengertian dongan tubu")
        or title == "pengertian boru"
    ):
        return None

    eligible = [
        item for item in eligible_documents(question, docs)
        if item.get("id") == knowledge_id
    ]

    if len(eligible) != 1:
        return None

    options = passage_options(question, doc)

    if not isinstance(options, dict) or not options:
        return None

    if passage is not None:
        if passage not in options:
            return None
        source_lines = options[passage]
        selected_passage = passage
    else:
        selected_passage = None
        source_lines = []

        for name, lines in options.items():
            if isinstance(lines, list) and lines:
                source_lines.extend(lines)

    if not source_lines:
        return None

    answer_sentences = pieces(clean(answer))

    if not answer_sentences or len(answer_sentences) > 5:
        return None

    def strip_presentation_lead(value):
        return re.sub(
            r"^\s*(?:menurut\s+dokumen|berdasarkan\s+sumber|"
            r"dalam\s+sumber\s+ini)\s*,?\s*",
            "",
            clean(value),
            flags=re.IGNORECASE,
        ).strip()

    stopwords = {
        "yang", "dan", "atau", "dengan", "dalam", "untuk",
        "dari", "pada", "kepada", "oleh", "sebagai", "adalah",
        "merupakan", "ialah", "yaitu", "yakni", "ini", "itu",
        "tersebut", "dapat", "akan", "juga", "serta", "karena",
        "maka", "agar", "sehingga", "secara", "disebut",
        "dikenal", "dalamnya", "sebuah", "suatu", "orang",
        "seseorang", "pihak", "mereka", "ia", "dia",
    }

    def tokens(value):
        words = re.findall(r"[a-zA-ZÀ-ÿ0-9]+", clean(value).casefold())

        normalized = []
        for word in words:
            if word in {"adalah", "ialah", "yaitu", "yakni"}:
                word = "merupakan"

            if word not in stopwords:
                normalized.append(word)

        return normalized

    def polarity(value):
        words = set(re.findall(r"[a-zA-ZÀ-ÿ]+", clean(value).casefold()))
        return words.intersection({
            "tidak", "bukan", "tanpa", "belum", "jangan",
        })

    source_data = []

    for line in source_lines:
        if not isinstance(line, str) or not clean(line):
            continue

        accepted_forms = {
            re.sub(r"\s+", " ", clean(line)).casefold(),
            re.sub(
                r"\s+",
                " ",
                clean(natural_sentence(line, doc)),
            ).casefold(),
        }

        source_data.append({
            "text": clean(line),
            "accepted_forms": accepted_forms,
            "tokens": set(tokens(line)),
            "polarity": polarity(line),
            "numbers": set(re.findall(r"\d+", line)),
        })

    if not source_data:
        return None

    claims = []

    for sentence in answer_sentences:
        fact_sentence = strip_presentation_lead(sentence)

        if not fact_sentence:
            return None

        normalized_fact = re.sub(
            r"\s+",
            " ",
            fact_sentence,
        ).casefold()

        exact_match = next(
            (
                source
                for source in source_data
                if normalized_fact in source["accepted_forms"]
            ),
            None,
        )

        if exact_match is not None:
            claims.append({
                "text": sentence,
                "quote": exact_match["text"],
                "knowledge_id": knowledge_id,
                "status": "SUPPORTED",
            })
            continue

        answer_tokens = set(tokens(fact_sentence))

        if len(answer_tokens) < 2:
            return None

        answer_polarity = polarity(fact_sentence)
        answer_numbers = set(re.findall(r"\d+", fact_sentence))

       
        best_match = None
        best_score = -1.0

        for source in source_data:
            source_tokens = source["tokens"]

            if not source_tokens:
                continue

            overlap = answer_tokens.intersection(source_tokens)

            answer_coverage = len(overlap) / len(answer_tokens)
            source_coverage = len(overlap) / len(source_tokens)

            # Negation and explicit numerical facts must not change.
            if answer_polarity != source["polarity"]:
                continue

            if answer_numbers != source["numbers"]:
                continue

            # Conservative lexical support thresholds.
            if answer_coverage < 0.80:
                continue

            if source_coverage < 0.35:
                continue

            score = answer_coverage + source_coverage

            if score > best_score:
                best_score = score
                best_match = source

        # -------------------------------------------------
        # FALLBACK: GABUNGAN KALIMAT UNTUK DEFINISI
        # -------------------------------------------------

        if best_match is None:
            topic = (
                clean(doc.get("judul"))
                .casefold()
                .removeprefix("pengertian ")
                .strip()
            )

            definition_pattern = (
                r"\b(?:"
                r"apa\s+(?:itu|arti|makna|pengertian)|"
                r"apa\s+yang\s+dimaksud\s+dengan|"
                r"jelaskan\s+(?:pengertian|arti|makna)"
                r")\s+"
                + re.escape(topic)
                + r"\b"
            )

            is_definition_question = bool(
                re.search(
                    definition_pattern,
                    clean(question),
                    flags=re.IGNORECASE,
                )
            )

            if not is_definition_question or len(source_data) < 2:
                return None

            # Jangan menggabungkan sumber dengan polaritas
            # atau angka yang berbeda.
            source_polarities = {
                frozenset(source["polarity"])
                for source in source_data
            }

            source_numbers = {
                frozenset(source["numbers"])
                for source in source_data
            }

            if len(source_polarities) != 1:
                return None

            if len(source_numbers) != 1:
                return None

            combined_polarity = set(next(iter(source_polarities)))
            combined_numbers = set(next(iter(source_numbers)))

            if answer_polarity != combined_polarity:
                return None

            if answer_numbers != combined_numbers:
                return None

            combined_tokens = set().union(
                *(source["tokens"] for source in source_data)
            )

            if not combined_tokens:
                return None

            overlap = answer_tokens.intersection(combined_tokens)

            answer_coverage = len(overlap) / len(answer_tokens)
            source_coverage = len(overlap) / len(combined_tokens)

            if answer_coverage < 0.80:
                return None

            if source_coverage < 0.35:
                return None

            combined_quote = " ".join(
                source["text"] for source in source_data
            )

            claims.append({
                "text": sentence,
                "quote": combined_quote,
                "knowledge_id": knowledge_id,
                "status": "SUPPORTED",
            })

            continue

        claims.append({
            "text": sentence,
            "quote": best_match["text"],
            "knowledge_id": knowledge_id,
            "status": "SUPPORTED",
        })

    return {
        "valid": True,
        "reason": "SUPPORTED_CONSERVATIVE_NATURAL_PARAPHRASE",
        "passage": selected_passage,
        "claims": claims,
        "mode": "NATURAL_PARAPHRASE",
    }
