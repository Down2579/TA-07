# Pilot evaluasi pasangan berarah · 5B-1 v1

Berikan **hanya `pilot_annotations.csv`** kepada penilai sebelum adjudikasi. Penilai boleh memeriksa silsilah dan berkonsultasi dengan narasumber secara independen. Simpan hasil yang disepakati sebagai versi anotasi baru. Operator evaluasi menyimpan `pilot_predictions.jsonl` dan dokumen ini terpisah. Kunci penggabungan adalah tripel persis `case_id, ego_id, target_id`. Satu putaran evaluasi memuat satu baris per arah.

## Lembar anotator

CSV UTF-8 berheader. Sel kosong menyatakan nilai belum tersedia.

| Field | Pengisian |
|---|---|
| case_id | ID stabil observasi dalam pilot v1. |
| ego_id, ego_name | ID dan nama individu yang menggunakan sapaan. |
| target_id, target_name | ID dan nama orang yang disapa. |
| ego_gender, target_gender | Gender yang tercatat, dinormalisasi sebagai MALE atau FEMALE. Biarkan kosong jika belum diketahui. |
| actual_term_id | Satu ID kanonis istilah utama yang disepakati manusia. Kosongkan jika belum ada pilihan utama. |
| accepted_term_ids | Alternatif yang disepakati, ditulis sebagai array JSON berisi term_id unik. Gunakan [] jika sudah dinilai dan tidak ada alternatif. |
| actual_status | KNOWN untuk hubungan dengan istilah utama yang diketahui, UNASSESSABLE jika bukti penilaian belum cukup, AMBIGUOUS jika beberapa tafsir tetap berlaku, NO_AGREED_TERM jika penilai menyepakati bahwa tidak ada satu sapaan yang disepakati untuk kasus itu. Kosong saat belum ditinjau. |
| validation_source | Referensi konsultasi, catatan wawancara atau sumber budaya yang dipakai untuk penilaian pasangan ini. |
| validation_status | PENDING_HUMAN_VALIDATION saat menunggu, NEEDS_ADJUDICATION untuk perbedaan penilaian, HUMAN_VALIDATED setelah keputusan penilai dikunci. |
| annotator_id | Identitas atau pseudonim penilai/adjudikator. |
| annotation_notes | Alasan, konteks pemakaian, alternatif atau perbedaan pendapat. |
| annotation_timestamp | Waktu penilaian berformat ISO 8601 dengan zona waktu. |

Pembuat baris `pending_annotation` hanya menerima identitas. Satu-satunya jalur pengisian label aktual adalah penilaian manusia. Prediksi dan metadata validasi master disimpan di luar formulir. Penilai yang masih berselisih dapat meninggalkan istilah utama kosong dan memilih NEEDS_ADJUDICATION.

## Prediksi dan witness

JSONL UTF-8. Satu objek merekam satu keluaran penuh yang diproyeksikan oleh `evaluation.export.prediction`. Kolom yang tidak tersedia memakai null.

| Field | Arti dan sumber |
|---|---|
| case_id, ego_id, target_id | Identitas permintaan dari pelaksana. Adapter memeriksa kesesuaian ID yang juga ada di keluaran, provenance, graf, dan witness. |
| predicted_term_id | result.selected_term_id. |
| predicted_status | Status asli keluaran InferencePipeline, termasuk NO_GRAPH_FACTS dan PIPELINE_FAILED. |
| selected_rule_id | Rule tunggal pada selected_term_detail.rule_ids. Jika beberapa rule mendukung pilihan ini atau tidak ada pilihan, nilainya null. Gunakan term_id pada setiap witness untuk memisahkan pilihan utama dan alternatif. |
| witnesses | Satu objek untuk setiap evidence_item, termasuk bukti alternatif. Setiap objek memuat term_id, rule_id, fact_id (dapat berupa fakta kandidat mapper), source_fact_id (ID fakta retrieval sumber), path_id, ego_id, target_id. Adapter memeriksa identitas jalur/fakta dengan pemeriksaan P0 yang sudah tersedia. Konflik identitas menggagalkan ekspor. Array kosong menunjukkan daftar evidence memang kosong, sedangkan null berarti daftar tidak disediakan. |
| evidence_complete | Flag kelengkapan tahap family_retrieval yang dilaporkan pipeline. Ini mengukur retrieval dan tidak menetapkan kesahihan budaya. |
| retrieval_status | Status retrieval khusus di envelope kegagalan, kemudian status tahap graf atau provenance jika tersedia. |
| error_type | error.type asli pipeline jika terjadi kegagalan. |
| started_at, completed_at, pipeline_version | metadata dari run pipeline. |
| master_data_version | Provenance dari pelaksana. Untuk pilot ini gunakan sha256 atas JSON UTF-8 [TERMS,RULES], sort_keys=True, ensure_ascii=False, separators=(',',':'). |
| graph_snapshot | ID snapshot dari pelaksana bila tersedia. Pilot membaca database partuturan aktif; tidak ada snapshot yang dibekukan sehingga nilainya null. |
| execution_mode | Wajib dipilih pelaksana. live untuk Neo4j aktual, synthetic untuk graf buatan, fixture untuk input tetap yang diputar ulang, mock untuk hasil komponen pengganti. Pilih mode menurut sumber hasil yang hendak diukur. |

### Mengulang ekspor

Dari root aplikasi, siapkan objek `pipeline` yang sudah dikonfigurasi sesuai mode. Untuk live, gunakan koneksi Neo4j dengan sesi baca-saja. Pilih nama keluaran baru untuk setiap run.

```python
import csv
from evaluation.export import export_predictions

with open("evaluation/pilot_annotations.csv", encoding="utf-8", newline="") as source:
    export_predictions("evaluation/run_baru.jsonl", csv.DictReader(source), pipeline,
                       execution_mode="live", master_data_version=versi_master,
                       graph_snapshot=id_snapshot)
```

Adapter hanya meneruskan dua ID kepada pipeline. Setiap pasangan dipanggil sekali. Duplikasi ID kasus atau pasangan ditolak. Mode eksekusi tetap ditetapkan eksplisit meski provenance internal menyebut NEO4J.

## Asal sampel untuk operator evaluasi

Kolom berikut mendeskripsikan alasan sampling historis. Sumber identitas menggunakan tabel orang atau target pada audit terkait; nama P036 juga diperiksa langsung di partuturan. Status berasal dari versi yang diperiksa masing-masing laporan.

| Kasus B1 | Cakupan dan status pada saat pemilihan | Sumber |
|---|---|---|
| 001 | Kakek garis ayah, AMBIGUOUS | [Roadmap validasi](../docs/MASTER_DATA_VALIDATION_ROADMAP.md) |
| 005, 008, 014 | Orang tua, pasangan anak, anak saudara; MATCH_FOUND | [Audit P045](../docs/AUDIT_MATCH_FOUND_P045.md) |
| 002, 009, 015, 019 | Saudara dan anak dua saudara laki-laki, kedua arah; MATCH_FOUND | [Integrasi PT013](../docs/INTEGRATION_AUDIT_PT013_NEO4J.md) |
| 006, 012, 016, 020 | Anak dua saudara perempuan dan sepupu silang, kedua arah; MATCH_FOUND | [Integrasi PT013](../docs/INTEGRATION_AUDIT_PT013_NEO4J.md) |
| 004, 017, 013, 018 | Pasangan dengan silsilah orang tua tidak lengkap (INCOMPLETE); kontrol di luar kedalaman (NO_GRAPH_FACTS), masing-masing dua arah | [Integrasi PT013](../docs/INTEGRATION_AUDIT_PT013_NEO4J.md) |
| 003 | NO_MATCH pada P056 → P192 | [Kontrak evidence](../docs/PERBAIKAN_KONTRAK_EVIDENCE_MASTER_PIPELINE.md) |
| 007, 010, 011 | Kegagalan retrieval P056 → P179, NO_MATCH P185 → P191 dan MATCH_FOUND P056 → P191 | [Audit KG dan rule](../docs/AUDIT_MENYELURUH_KG_RULE_ENGINE.md) |

Pemilihan bertujuan mencakup variasi, bukan estimasi prevalensi. Status historis dan prediksi saat ini boleh berbeda. Pilot belum memiliki distribusi kelas aktual, gold negatif, atau bukti keterwakilan seluruh cabang maupun istilah.
