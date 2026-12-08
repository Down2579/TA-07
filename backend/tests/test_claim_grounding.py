
"""Grounding contracts for the text actually displayed by the RAG pipeline."""

from unittest.mock import Mock

import pytest

from knowledge.claim_grounding import (
    eligible_documents,
    verify_answer,
    verify_natural_answer,
)
from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from nlp.knowledge_response_generator import KnowledgeResponseGenerator
from tests.test_kg_rag_routing import DOC, application, reply


# ============================================================
# FIXTURES DAN HELPER
# ============================================================

@pytest.fixture
def tunggane():
    return PartuturanKnowledgeBase().get_knowledge_by_id(DOC)


@pytest.fixture
def pt018():
    return PartuturanKnowledgeBase().get_knowledge_by_id("PT018")


@pytest.fixture
def pt016():
    return PartuturanKnowledgeBase().get_knowledge_by_id("PT016")


def generate(
    question,
    docs,
    answer="{{bukti}}",
    passage="lengkap",
    ids=(DOC,),
    sufficient=True,
):
    client = Mock()

    client.chat.return_value = reply(
        dict(
            answer=answer,
            passage=passage,
            used_knowledge_ids=list(ids),
            context_sufficient=sufficient,
        )
    )

    return KnowledgeResponseGenerator(client).generate(question, docs)


# ============================================================
# TEST: EXACT DEFINITION PT010–PT013
# ============================================================

@pytest.mark.parametrize(
    "target",
    [
        "PT010",
        "PT011",
        "PT012",
        "PT013",
    ],
)
def test_exact_definition_not_rejected_by_related_documents(target):
    docs = PartuturanKnowledgeBase().get_all_knowledge()

    doc = next(
        d for d in docs
        if d["id"] == f"knowledge:{target}"
    )

    topic = doc["judul"].removeprefix("Pengertian ")
    question = f"Apa itu {topic}?"

    eligible = eligible_documents(question, docs)

    assert len(eligible) == 1
    assert eligible[0]["id"] == doc["id"]

    result = verify_answer(
        answer=doc["isi"],
        question=question,
        docs=docs,
        ids=[doc["id"]],
    )

    assert result is not None
    assert result["valid"] is True


# ============================================================
# TEST: TUNGGANE
# ============================================================

@pytest.mark.parametrize(
    "q, passage, count",
    [
        ("Apa itu Tunggane?", "lengkap", 4),
        (
            "Apa arti Tunggane dalam hubungan kekerabatan Batak Toba?",
            "lengkap",
            4,
        ),
        (
            "Apa yang dimaksud dengan Tunggane dalam Partuturan Batak Toba?",
            "lengkap",
            4,
        ),
        (
            "Jelaskan makna Tunggane dalam adat Batak Toba.",
            "lengkap",
            4,
        ),
        (
            "Apa makna Tunggane bagi saudara laki-laki istri?",
            "pertama",
            2,
        ),
        (
            "Apakah suami perempuan yang dipanggil Ito disebut Tunggane?",
            "kedua",
            3,
        ),
        (
            "Apakah saudara laki-laki istri dan suami perempuan "
            "yang dipanggil Ito satu pola Tunggane?",
            "",
            0,
        ),
        (
            "Apakah Tunggane wajib hadir di pesta?",
            "",
            0,
        ),
        (
            "Apakah semua ipar disebut Tunggane?",
            "",
            0,
        ),
    ],
)
def test_tunggane_questions(tunggane, q, passage, count):
    result = generate(
        q,
        [tunggane],
        passage=passage,
    )

    assert result["context_sufficient"] is bool(count)

    if count:
        claims = result["validation"]["claims"]

        assert len(claims) == count
        assert result["source"] == "QWEN"
        assert "ego laki-laki" in result["answer"]

        assert all(
            claim["quote"] in tunggane["isi"]
            and claim["knowledge_id"] == DOC
            for claim in claims
        )

        assert (
            "saudara laki-laki istrinya" in result["answer"]
        ) == (passage != "kedua")

        assert (
            "bukan saudara kandung" in result["answer"]
        ) == (passage != "pertama")

    else:
        assert not result["success"]
        assert not result["sources"]


# ============================================================
# TEST: ADVERSARIAL OUTPUT
# ============================================================

@pytest.mark.parametrize(
    "bad",
    [
        "Tunggane wajib memimpin upacara.",
        "Tunggane berlaku bagi semua gender.",
        "Perempuan yang dipanggil Ito harus saudara kandung ego.",
        (
            "Saudara laki-laki istri harus menjadi suami "
            "perempuan yang dipanggil Ito."
        ),
        "Sapaan lain untuk Tunggane adalah Xala.",
        (
            "Menurut dokumen, {{bukti}} "
            "Jadi semua ipar adalah Tunggane."
        ),
    ],
)
def test_adversarial_output_replaced_only_by_verified_definition(
    tunggane,
    bad,
):
    result = generate(
        "Apa itu Tunggane?",
        [tunggane],
        answer=bad,
    )

    assert result["fallback_used"]
    assert result["answer"] == tunggane["isi"]

    assert result["validation"]["generation_error"].endswith(
        "UNSUPPORTED_CLAIM_OR_CITATION"
    )

    assert all(
        claim["text"] in result["answer"]
        for claim in result["validation"]["claims"]
    )


# ============================================================
# TEST: WRONG DOCUMENT DAN ABSENT DOCUMENT
# ============================================================

def test_retrieved_but_wrong_document_and_absent_document(tunggane):
    other = PartuturanKnowledgeBase().get_knowledge_by_id("PT003")

    for wrong_id in (
        other["id"],
        "knowledge:absent",
    ):
        result = generate(
            "Jelaskan hubungan ini",
            [tunggane, other],
            answer=tunggane["isi"],
            ids=[wrong_id],
        )

        assert not result["success"]
        assert not result["sources"]


# ============================================================
# TEST: FALSE SUFFICIENCY
# ============================================================

def test_false_sufficiency_never_upgraded_by_definition_fallback(
    tunggane,
):
    result = generate(
        "Apa itu Tunggane?",
        [tunggane],
        answer=tunggane["isi"],
        ids=["knowledge:absent"],
        sufficient=False,
    )

    assert not result["success"]
    assert not result["used_knowledge_ids"]


# ============================================================
# TEST: LONG ANSWER WITH SINGLE SUPPORTED FACT
# ============================================================

def test_long_answer_with_single_supported_fact():
    doc = {
        "id": "knowledge:stub",
        "judul": "Contoh",
        "isi": "Ada satu fakta.",
        "status_verifikasi": "terverifikasi",
    }

    result = generate(
        "Jelaskan isi sumber",
        [doc],
        answer=doc["isi"] + " Ada rincian lain." * 20,
        ids=[doc["id"]],
    )

    assert not result["success"]
    assert "rincian lain" not in result["answer"]


# ============================================================
# TEST: CONFLICTING DOCUMENTS
# ============================================================

@pytest.mark.parametrize(
    "same_id",
    [True, False],
)
def test_conflicting_documents_cannot_supply_fallback(
    tunggane,
    same_id,
):
    other = dict(
        tunggane,
        id=DOC if same_id else "knowledge:conflict",
        isi="Tunggane berlaku untuk semua gender.",
    )

    result = generate(
        "Apa itu Tunggane?",
        [tunggane, other],
    )

    assert not result["success"]
    assert not result["sources"]


# ============================================================
# TEST: UNVERIFIED SOURCE
# ============================================================

def test_unverified_source_is_never_used(tunggane):
    unverified_doc = dict(
        tunggane,
        status_verifikasi="perlu_verifikasi",
    )

    result = generate(
        "Apa itu Tunggane?",
        [unverified_doc],
    )

    assert not result["success"]


# ============================================================
# TEST: GROUNDED PARAPHRASE
# ============================================================

def test_sentence_with_grounded_paraphrase():
    doc = {
        "id": "knowledge:stub",
        "judul": "Pengertian Contoh",
        "isi": "Contoh merupakan ilustrasi.",
        "status_verifikasi": "terverifikasi",
    }

    answer = "Menurut dokumen, Contoh adalah ilustrasi."

    result = generate(
        "Apa itu Contoh?",
        [doc],
        answer=answer,
        ids=[doc["id"]],
    )

    assert result["answer"] == answer
    assert not result["fallback_used"]

    assert (
        result["validation"]["claims"][0]["quote"]
        == doc["isi"]
    )


# ============================================================
# TEST: PIPELINE RECHECKS FINAL TEXT
# ============================================================

def test_pipeline_rechecks_final_text_against_real_claims(tunggane):
    app, _, _ = application()

    valid = generate(
        "Apa itu Tunggane?",
        [tunggane],
    )

    valid["answer"] += " Semua ipar disebut Tunggane."

    app.knowledge_response_generator = Mock(
        generate=Mock(return_value=valid)
    )

    out = app.run("Apa itu Tunggane?")

    assert out["status"] == "KNOWLEDGE_RESPONSE_ERROR"
    assert not out["knowledge"]["sources"]
    assert "Semua ipar" not in out["answer"]


# ============================================================
# TEST: TUNGGANE RETRIEVAL LIMIT
# ============================================================

def test_retrieval_of_explicit_tunggane_in_ito_question_respects_limit():
    kb = PartuturanKnowledgeBase()

    question = (
        "Apakah suami perempuan yang dipanggil Ito "
        "disebut Tunggane?"
    )

    doc, = kb.search(question, limit=1)

    assert doc["id"] == DOC

    other, = kb.search(
        "Apa itu Tunggane Lae?",
        limit=1,
    )

    assert other["id"] != DOC


# ============================================================
# TEST: FALLBACK RESPONSES
# ============================================================

def test_fallback_when_no_information_found():
    generator = object.__new__(KnowledgeResponseGenerator)

    result = generator._fallback_response([])

    assert "belum menemukan informasi" in result.lower()


def test_fallback_when_all_sources_are_unverified():
    generator = object.__new__(KnowledgeResponseGenerator)

    docs = [
        {
            "id": "PT001",
            "status_verifikasi": "perlu_verifikasi",
        },
        {
            "id": "PT002",
            "status_verifikasi": "belum_diverifikasi",
        },
    ]

    result = generator._fallback_response(docs)

    assert "belum diverifikasi" in result.lower()
    assert "tidak akan" in result.lower()


def test_fallback_when_verified_and_unverified_sources_are_mixed():
    generator = object.__new__(KnowledgeResponseGenerator)

    docs = [
        {
            "id": "PT001",
            "status_verifikasi": "terverifikasi",
        },
        {
            "id": "PT002",
            "status_verifikasi": "perlu_verifikasi",
        },
    ]

    result = generator._fallback_response(docs)

    assert (
        "sebagian sumber belum diverifikasi"
        in result.lower()
    )

    assert (
        "sudah terverifikasi belum cukup"
        in result.lower()
    )


def test_fallback_when_verified_sources_are_insufficient():
    generator = object.__new__(KnowledgeResponseGenerator)

    docs = [
        {
            "id": "PT001",
            "status_verifikasi": "terverifikasi",
        },
    ]

    result = generator._fallback_response(docs)

    assert "belum cukup" in result.lower()
    assert "belum diverifikasi" not in result.lower()


# ============================================================
# REGRESSION TEST: PT018 - DALIHAN NA TOLU
# ============================================================

@pytest.mark.parametrize(
    "question, expected_answer",
    [
        (
            "Apa tugas Hula-hula dalam pesta adat?",
            (
                "Hula-hula merupakan pihak pemberi perempuan "
                "dalam hubungan perkawinan. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa peran Dongan Tubu dalam ulaon adat?",
            (
                "Dongan Tubu merupakan kerabat semarga. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa fungsi Boru dalam adat Batak?",
            (
                "Boru merupakan pihak penerima perempuan. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa peran masing-masing unsur Dalihan Na Tolu?",
            (
                "Dalihan Na Tolu merupakan sistem kekerabatan "
                "Batak Toba yang terdiri dari tiga unsur, yaitu "
                "Hula-hula, Dongan Tubu atau Dongan Sabutuha, "
                "dan Boru. Hula-hula merupakan pihak pemberi "
                "perempuan dalam hubungan perkawinan, Boru "
                "merupakan pihak penerima perempuan, sedangkan "
                "Dongan Tubu merupakan kerabat semarga. "
                "Ketiga unsur tersebut memiliki kedudukan dan "
                "fungsi yang saling berkaitan dalam pelaksanaan "
                "adat. Penjelasan mengenai tugas, tanggung jawab, "
                "dan bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
    ],
    ids=[
        "hula-hula",
        "dongan-tubu",
        "boru",
        "seluruh-unsur-dalihan-na-tolu",
    ],
)
def test_pt018_dalihan_role_answers_are_deterministic(
    pt018,
    question,
    expected_answer,
):
    client = Mock()
    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question=question,
        knowledge_results=[pt018],
    )

    assert result["success"] is True
    assert result["source"] == "DETERMINISTIC"
    assert result["answer"] == expected_answer

    assert result["used_knowledge_ids"] == [
        "knowledge:PT018"
    ]

    assert result["fallback_used"] is False
    assert result["validation"]["valid"] is True

    assert result["validation"]["reason"] == (
        "VERIFIED_PT018_ROLE_DOCUMENT"
    )

    assert all(
        claim["status"] == "SUPPORTED"
        for claim in result["validation"]["claims"]
    )

    assert all(
        claim["knowledge_id"] == "knowledge:PT018"
        for claim in result["validation"]["claims"]
    )

    # Jawaban deterministik tidak boleh memanggil Qwen.
    client.chat.assert_not_called()


# ============================================================
# TEST: PT018 - MULTIPLE ROLES AND DUTIES
# ============================================================

@pytest.mark.parametrize(
    "question, expected_answer",
    [
        (
            "Apa peran Hula-hula dan Boru?",
            (
                "Hula-hula merupakan pihak pemberi perempuan "
                "dalam hubungan perkawinan. "
                "Boru merupakan pihak penerima perempuan. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Jelaskan fungsi Dongan Tubu dan Hula-hula.",
            (
                "Hula-hula merupakan pihak pemberi perempuan "
                "dalam hubungan perkawinan. "
                "Dongan Tubu merupakan kerabat semarga. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa perbedaan peran Hula-hula, Dongan Tubu, dan Boru?",
            (
                "Hula-hula merupakan pihak pemberi perempuan "
                "dalam hubungan perkawinan. "
                "Dongan Tubu merupakan kerabat semarga. "
                "Boru merupakan pihak penerima perempuan. "
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa tanggung jawab Hula-hula?",
            (
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
        (
            "Apa kewajiban Boru dalam adat Batak Toba?",
            (
                "Penjelasan mengenai tugas, tanggung jawab, dan "
                "bentuk keterlibatan masing-masing unsur harus "
                "mengikuti hasil validasi tokoh adat Batak Toba."
            ),
        ),
    ],
    ids=[
        "dua-unsur-hula-hula-boru",
        "dua-unsur-dongan-hula-hula",
        "tiga-unsur",
        "tanggung-jawab-hula-hula",
        "kewajiban-boru",
    ],
)
def test_pt018_multiple_roles_and_duties_are_deterministic(
    pt018,
    question,
    expected_answer,
):
    client = Mock()
    generator = KnowledgeResponseGenerator(client)

    result = generator.generate(
        question=question,
        knowledge_results=[pt018],
    )

    assert result["success"] is True
    assert result["source"] == "DETERMINISTIC"
    assert result["answer"] == expected_answer

    assert result["used_knowledge_ids"] == [
        "knowledge:PT018"
    ]

    assert result["fallback_used"] is False
    assert result["validation"]["valid"] is True

    claims = result["validation"]["claims"]

    assert all(
        claim["status"] == "SUPPORTED"
        for claim in claims
    )

    assert all(
        claim["knowledge_id"] == "knowledge:PT018"
        for claim in claims
    )

    # Jawaban deterministik tidak boleh memanggil Qwen.
    client.chat.assert_not_called()

    claim_texts = [
        claim["text"]
        for claim in claims
    ]

    assert claim_texts

    limitation = (
        "harus mengikuti hasil validasi tokoh adat Batak Toba"
    )

    # Pemeriksaan pertanyaan tentang tanggung jawab dan kewajiban.
    if (
        "tanggung jawab" in question.lower()
        or "kewajiban" in question.lower()
    ):
        assert len(claim_texts) == 1
        assert limitation in claim_texts[0]

    else:
        assert any(
            limitation in text
            for text in claim_texts
        )

    # Pemeriksaan setiap unsur yang diminta dalam pertanyaan.
    if question == "Apa peran Hula-hula dan Boru?":
        assert any(
            "Hula-hula" in text
            for text in claim_texts
        )

        assert any(
            "Boru" in text
            for text in claim_texts
        )

    elif question == "Jelaskan fungsi Dongan Tubu dan Hula-hula.":
        assert any(
            "Dongan Tubu" in text
            for text in claim_texts
        )

        assert any(
            "Hula-hula" in text
            for text in claim_texts
        )

    elif (
        question
        == "Apa perbedaan peran Hula-hula, Dongan Tubu, dan Boru?"
    ):
        assert any(
            "Hula-hula" in text
            for text in claim_texts
        )

        assert any(
            "Dongan Tubu" in text
            for text in claim_texts
        )

        assert any(
            "Boru" in text
            for text in claim_texts
        )


# ============================================================
# REGRESSION TEST: NATURAL ANSWER - PT016 PARTUTURAN
# ============================================================

def test_natural_answer_accepts_grounded_combination_of_pt016_sentences(
    pt016,
):
    question = "Apa itu Partuturan dalam adat Batak Toba?"

    answer = (
        "Partuturan adalah sistem pengenalan hubungan kekerabatan "
        "dan penggunaan sapaan dalam masyarakat Batak Toba yang "
        "membantu seseorang menentukan panggilan serta memahami "
        "hubungan dengan orang lain berdasarkan garis keturunan, "
        "hubungan keluarga, perkawinan, dan kedudukan dalam adat."
    )

    result = verify_natural_answer(
        answer=answer,
        question=question,
        docs=[pt016],
        ids=[pt016["id"]],
        passage="lengkap",
    )

    assert result is not None
    assert result["valid"] is True
    assert result["mode"] == "NATURAL_PARAPHRASE"

    assert result["reason"] == (
        "SUPPORTED_CONSERVATIVE_NATURAL_PARAPHRASE"
    )

    assert len(result["claims"]) == 1
    assert result["claims"][0]["status"] == "SUPPORTED"

    assert (
        result["claims"][0]["knowledge_id"]
        == pt016["id"]
    )


def test_natural_answer_rejects_unsupported_claim_with_pt016(pt016):
    question = "Apa itu Partuturan dalam adat Batak Toba?"

    answer = (
        "Partuturan adalah sistem pengenalan hubungan kekerabatan "
        "dan penggunaan sapaan dalam masyarakat Batak Toba. "
        "Partuturan wajib dipimpin oleh seorang raja adat."
    )

    result = verify_natural_answer(
        answer=answer,
        question=question,
        docs=[pt016],
        ids=[pt016["id"]],
        passage="lengkap",
    )

    assert result is None
