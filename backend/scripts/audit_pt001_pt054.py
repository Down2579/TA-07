r"""
Audit retrieval dan grounding korpus PT001-PT054.

Jalankan dari root folder backend:
    .\.venv\Scripts\python.exe .\scripts\audit_pt001_pt054.py

Skrip hanya membaca data dan kode yang ada.
"""

import contextlib
import csv
import io
import sys
from pathlib import Path

# Pastikan root backend masuk ke Python module search path.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase
from knowledge.claim_grounding import eligible_documents, verify_answer


REPORT_DIR = ROOT / "reports"
REPORT_FILE = REPORT_DIR / "audit_pt001_pt054.csv"

PT018_QUESTION = "Apa kedudukan dan fungsi tiga unsur Dalihan Na Tolu?"
DALIHAN_LIST_QUESTION = "Apa saja unsur Dalihan Na Tolu?"

def normalize_id(value):
    value = str(value or "").strip()
    return value if value.startswith("knowledge:") else f"knowledge:{value}"


def make_question(doc):
    """Buat pertanyaan uji dasar dari judul dokumen."""
    title = str(doc.get("judul", "")).strip()

    if normalize_id(doc.get("id")) == "knowledge:PT018":
        return PT018_QUESTION
    
    if normalize_id(doc.get("id")) == "knowledge:PT050":
        return (
            "Apa yang dimaksud dengan istilah Anak "
            "dalam hubungan kekerabatan Batak Toba?"
        )
    
    prefix = "Pengertian "
    if title.casefold().startswith(prefix.casefold()):
        topic = title[len(prefix):].strip()
    else:
        topic = title

    return f"Apa itu {topic}?"


def run_search(kb, question, limit=5):
    """Jalankan retrieval asli tanpa membanjiri terminal dengan debug print."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        results = kb.search(question, limit=limit)
    return results


def audit_one(kb, all_docs, doc):
    target_id = normalize_id(doc.get("id"))
    question = make_question(doc)

    retrieved = run_search(kb, question, limit=5)
    retrieved_ids = [normalize_id(item.get("id")) for item in retrieved]
    found = target_id in retrieved_ids
    rank = retrieved_ids.index(target_id) + 1 if found else ""

    eligible = eligible_documents(question, retrieved)
    eligible_ids = [normalize_id(item.get("id")) for item in eligible]
    eligible_found = target_id in eligible_ids

    # Jawaban uji adalah isi sumber asli, bukan jawaban buatan LLM.
    # Ini menguji apakah verifier menerima passage sumber untuk pertanyaan itu.
    if found:
        verification = verify_answer(
            answer=doc.get("isi", ""),
            question=question,
            docs=retrieved,
            ids=[target_id],
        )
    else:
        verification = None

    grounding_ok = bool(verification and verification.get("valid") is True)

    if not found:
        status = "GAGAL_RETRIEVAL"
    elif not eligible_found:
        status = "GAGAL_ELIGIBILITY"
    elif not grounding_ok:
        status = "GAGAL_GROUNDING"
    elif rank != 1:
        status = "PERLU_PERIKSA_RANKING"
    else:
        status = "LULUS"

    return {
        "jenis_uji": "DEFINISI_ENTRI",
        "id_target": target_id,
        "judul_target": doc.get("judul", ""),
        "pertanyaan": question,
        "retrieval_found": found,
        "peringkat_target": rank,
        "jumlah_hasil_retrieval": len(retrieved),
        "id_hasil_retrieval": " | ".join(retrieved_ids),
        "eligible_found": eligible_found,
        "id_hasil_eligible": " | ".join(eligible_ids),
        "grounding_valid": grounding_ok,
        "alasan_grounding": (
            verification.get("reason", "") if verification else ""
        ),
        "status_audit": status,
    }


def audit_dalihan_list(kb, all_docs):
    """Uji jalur khusus daftar unsur Dalihan Na Tolu (PT011-PT013)."""
    question = DALIHAN_LIST_QUESTION
    retrieved = run_search(kb, question, limit=5)
    retrieved_ids = [normalize_id(item.get("id")) for item in retrieved]

    expected_ids = [
        "knowledge:PT011",
        "knowledge:PT012",
        "knowledge:PT013",
    ]
    selected = {normalize_id(d.get("id")): d for d in all_docs}
    expected_docs = [selected[key] for key in expected_ids if key in selected]

    answer = " ".join(d.get("isi", "") for d in expected_docs)
    verification = (
        verify_answer(
            answer=answer,
            question=question,
            docs=retrieved,
            ids=expected_ids,
        )
        if len(expected_docs) == 3
        else None
    )

    retrieval_ok = all(key in retrieved_ids for key in expected_ids)
    order_ok = (
        retrieval_ok
        and [key for key in retrieved_ids if key in expected_ids] == expected_ids
    )
    grounding_ok = bool(verification and verification.get("valid") is True)

    if not retrieval_ok:
        status = "GAGAL_RETRIEVAL"
    elif not order_ok:
        status = "PERLU_PERIKSA_URUTAN"
    elif not grounding_ok:
        status = "GAGAL_GROUNDING"
    else:
        status = "LULUS"

    return {
        "jenis_uji": "DAFTAR_DALIHAN",
        "id_target": "PT011 | PT012 | PT013",
        "judul_target": "Hula-hula | Dongan Tubu | Boru",
        "pertanyaan": question,
        "retrieval_found": retrieval_ok,
        "peringkat_target": "",
        "jumlah_hasil_retrieval": len(retrieved),
        "id_hasil_retrieval": " | ".join(retrieved_ids),
        "eligible_found": "",
        "id_hasil_eligible": "",
        "grounding_valid": grounding_ok,
        "alasan_grounding": (
            verification.get("reason", "") if verification else ""
        ),
        "status_audit": status,
    }


def main():
    kb = PartuturanKnowledgeBase()
    all_docs = kb.get_all_knowledge()

    expected = {f"knowledge:PT{i:03d}" for i in range(1, 55)}
    actual = {normalize_id(doc.get("id")) for doc in all_docs}
    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)

    rows = [
        audit_one(kb, all_docs, doc)
        for doc in sorted(
            all_docs,
            key=lambda item: normalize_id(item.get("id")),
        )
        if normalize_id(doc.get("id")) in expected
    ]

    # Tambahan uji integrasi jalur daftar unsur Dalihan Na Tolu.
    rows.append(audit_dalihan_list(kb, all_docs))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "jenis_uji",
        "id_target",
        "judul_target",
        "pertanyaan",
        "retrieval_found",
        "peringkat_target",
        "jumlah_hasil_retrieval",
        "id_hasil_retrieval",
        "eligible_found",
        "id_hasil_eligible",
        "grounding_valid",
        "alasan_grounding",
        "status_audit",
    ]

    with REPORT_FILE.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print("\n========== HASIL AUDIT RETRIEVAL & GROUNDING ==========")
    print(f"Jumlah dokumen terbaca : {len(all_docs)}")
    print(f"Entri PT001-PT054 diuji: {sum(r['jenis_uji'] == 'DEFINISI_ENTRI' for r in rows)}")
    print(f"Uji tambahan Dalihan   : 1")
    print(f"ID hilang              : {missing if missing else 'Tidak ada'}")
    print(f"ID tidak terduga       : {unexpected if unexpected else 'Tidak ada'}")
    print("-------------------------------------------------------")

    statuses = [
        "LULUS",
        "PERLU_PERIKSA_RANKING",
        "GAGAL_RETRIEVAL",
        "GAGAL_ELIGIBILITY",
        "GAGAL_GROUNDING",
        "PERLU_PERIKSA_URUTAN",
    ]
    for status in statuses:
        count = sum(row["status_audit"] == status for row in rows)
        print(f"{status:26s}: {count}")

    print("-------------------------------------------------------")
    print("Kasus yang perlu diperiksa:")
    failures = [row for row in rows if row["status_audit"] != "LULUS"]
    if not failures:
        print("Tidak ada. Semua pengujian dasar lulus.")
    else:
        for row in failures:
            print(
                f"- {row['id_target']} | {row['status_audit']} | "
                f"rank={row['peringkat_target']} | {row['pertanyaan']}"
            )

    print("-------------------------------------------------------")
    print(f"Laporan CSV: {REPORT_FILE}")
    print("\nCATATAN: Grounding di sini memakai isi JSON asli sebagai jawaban uji.")
    print("Ini menguji retrieval dan kompatibilitas verifier, bukan kualitas")
    print("jawaban Qwen atau kebenaran adat dari isi JSON itu sendiri.")


if __name__ == "__main__":
    main()
