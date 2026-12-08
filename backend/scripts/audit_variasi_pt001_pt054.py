"""
Audit variasi pertanyaan retrieval PT001-PT054.

Jalankan dari root folder backend:
    .\.venv\Scripts\python.exe .\scripts\audit_variasi_pt001_pt054.py

Hanya membaca data dan menjalankan retrieval. Tidak mengubah kode produksi.
"""
import contextlib
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from knowledge.partuturan_knowledge_base import PartuturanKnowledgeBase

REPORT_DIR = ROOT / "reports"
REPORT_FILE = REPORT_DIR / "audit_variasi_pt001_pt054.csv"
LIMIT = 5


def normalize_id(value):
    value = str(value or "").strip()
    return value if value.startswith("knowledge:") else f"knowledge:{value}"


def get_topic(doc):
    title = str(doc.get("judul", "")).strip()
    prefix = "Pengertian "
    if title.casefold().startswith(prefix.casefold()):
        return title[len(prefix):].strip()
    return title


def make_variants(doc):
    target_id = normalize_id(doc.get("id"))
    topic = get_topic(doc)

    if target_id == "knowledge:PT018":
        return [
            "Apa kedudukan dan fungsi tiga unsur Dalihan Na Tolu?",
            "Jelaskan peran Dalihan Na Tolu dalam kehidupan masyarakat Batak Toba.",
            "Apa fungsi Dalihan Na Tolu dalam hubungan kekerabatan Batak Toba?",
            "Bagaimana penerapan Dalihan Na Tolu dalam adat Batak Toba?",
        ]

    return [
        f"Apa itu {topic} dalam Partuturan Batak Toba?",
        f"Apa arti {topic} dalam hubungan kekerabatan Batak Toba?",
        f"Apa yang dimaksud dengan {topic} dalam Partuturan Batak Toba?",
        f"Jelaskan makna {topic} dalam adat Batak Toba.",
    ]


def retrieve(kb, question):
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        return kb.search(question, limit=LIMIT)


def main():
    kb = PartuturanKnowledgeBase()
    docs = kb.get_all_knowledge()

    expected = {f"knowledge:PT{i:03d}" for i in range(1, 55)}
    actual = {normalize_id(doc.get("id")) for doc in docs}
    missing = sorted(expected - actual)

    rows = []
    for doc in sorted(docs, key=lambda item: normalize_id(item.get("id"))):
        target_id = normalize_id(doc.get("id"))
        if target_id not in expected:
            continue

        for variant_number, question in enumerate(make_variants(doc), start=1):
            results = retrieve(kb, question)
            result_ids = [normalize_id(item.get("id")) for item in results]
            found = target_id in result_ids
            rank = result_ids.index(target_id) + 1 if found else ""

            if not found:
                status = "GAGAL"
            elif rank == 1:
                status = "TOP1"
            else:
                status = "TOP5_BUKAN_TOP1"

            rows.append({
                "id_target": target_id,
                "judul_target": doc.get("judul", ""),
                "variasi": variant_number,
                "pertanyaan": question,
                "target_ditemukan": found,
                "peringkat_target": rank,
                "target_top1": bool(result_ids and result_ids[0] == target_id),
                "jumlah_hasil": len(result_ids),
                "id_hasil": " | ".join(result_ids),
                "status": status,
            })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    fields = [
        "id_target", "judul_target", "variasi", "pertanyaan",
        "target_ditemukan", "peringkat_target", "target_top1",
        "jumlah_hasil", "id_hasil", "status",
    ]

    with REPORT_FILE.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    total = len(rows)
    top1 = sum(row["status"] == "TOP1" for row in rows)
    top5_not_top1 = sum(row["status"] == "TOP5_BUKAN_TOP1" for row in rows)
    failed = sum(row["status"] == "GAGAL" for row in rows)
    found = top1 + top5_not_top1

    print("\n========== AUDIT VARIASI PERTANYAAN PT001-PT054 ==========")
    print(f"Dokumen terbaca          : {len(docs)}")
    print(f"ID PT001-PT054 hilang    : {missing if missing else 'Tidak ada'}")
    print(f"Jumlah pertanyaan diuji  : {total}")
    print(f"Target ditemukan         : {found}/{total}")
    print(f"Target di peringkat 1    : {top1}")
    print(f"Target di peringkat 2-5  : {top5_not_top1}")
    print(f"Target tidak ditemukan   : {failed}")
    print("----------------------------------------------------------")

    problem_rows = [row for row in rows if row["status"] != "TOP1"]
    if not problem_rows:
        print("Semua variasi menemukan target pada peringkat pertama.")
    else:
        print("Variasi yang perlu diperiksa:")
        for row in problem_rows:
            print(
                f"- {row['id_target']} | V{row['variasi']} | "
                f"{row['status']} | rank={row['peringkat_target']} | "
                f"{row['pertanyaan']}"
            )
            print(f"  Hasil: {row['id_hasil']}")

    print("----------------------------------------------------------")
    print(f"Laporan CSV: {REPORT_FILE}")
    print("\nCATATAN:")
    print("- TOP1 berarti dokumen target berada di peringkat pertama.")
    print("- TOP5_BUKAN_TOP1 berarti target ditemukan, tetapi bukan pertama.")
    print("- GAGAL berarti target tidak ditemukan dalam lima hasil.")
    print("- Hasil ini mengukur retrieval, bukan kebenaran jawaban Qwen.")


if __name__ == "__main__":
    main()
