# Stabilitas kontrak evidence master dan pipeline TuturIn v4.0

25 November 2026. Cakupan P0 mengikuti 16 rule pada temuan High dalam [audit KG dan Rule Engine](AUDIT_MENYELURUH_KG_RULE_ENGINE.md). Kolom sebelum perbaikan berasal dari reproduksi dalam audit tersebut. Kolom sesudah berasal dari pengujian saat ini.

## A. Penyebab dan perbaikan

Evaluator master sebelumnya dapat menyimpulkan hubungan dari kode dan kondisi skalar yang dikirim pemanggil. Retriever dan mapper pada alur produksi biasanya mendahului evaluator, sementara entri langsung dapat melewatinya. Selain itu, membandingkan ID antarkolom saja membiarkan pasangan ID arbitrer yang saling konsisten lolos.

Untuk kelompok terdampak, evaluator sekarang memeriksa struktur jalur, pasangan, arah dan endpoint setiap sisi, tipe sumber dan normalisasi, serta menghitung ulang identitas path dan fakta memakai fungsi retriever. Kode hasil klasifikasi harus mendukung rule yang dievaluasi. Pemeriksaan berlangsung sebelum resolver memilih istilah. Hash mengikat isi identitas jalur sesuai algoritme retriever. Verifikasi offline ini tidak membuktikan siapa yang memasok data. Pengujian Neo4j di bawah memeriksa sumber aktual secara terpisah.

## B. File dan fungsi

| File | Titik perubahan |
|---|---|
| `graph/family_retriever.py` | `path_identity` dan `fact_identity` membagikan perhitungan ID yang dipakai saat membentuk path dan fakta. |
| `domain/family_path.py` | `PARENT_FAMILY_CODES` menentukan kelompok terdampak untuk pemeriksaan jalur. |
| `domain/affinal.py` | `family_path_evidence`, `_parent_witness`, `_parent_code`, dan `parent_order_indexes` menggunakan validator jalur, classifier, mapper serta pembanding usia yang sudah ada. |
| `analyzer/relationship_analyzer.py` | Pemeriksaan jalur sumber sebelum normalisasi menjaga agar kesalahan metadata mentah tidak tersembunyi. |
| `tuturin_rule_engine.py` | `RuleEvaluator.evaluate_rule/evaluate_fact` dan `InferenceEngine.infer` menggunakan saksi per pasangan. Bukti jalur tidak sah mendapat prioritas INCOMPLETE untuk kelompok ini. Fixture internal `run_engine_tests` memakai jalur ayah dengan ID yang dapat dihitung ulang. |
| `pipeline/inference_pipeline.py` | `InferencePipeline.run` menyimpan respons retriever sebelum memeriksa keberhasilannya. Pemanggil tetap mendapat PIPELINE_FAILED beserta status asli, misalnya RESULT_LIMIT_EXCEEDED, di `stages.family_retrieval.status`. Fakta parsial tidak dievaluasi. |
| `tests/test_parent_evidence_contract.py` | 57 kasus regresi baru, termasuk 16 label tanpa jalur, 15 kasus positif lintas kedua pintu masuk, pertukaran endpoint, jalur/ID tidak sah dan perbedaan status. |
| `tests/test_iteration4_contract.py`, `tests/test_evidence_and_cli.py`, `tests/test_iteration4_graph_pipeline.py` | Enam fungsi tes lama diperbarui beserta pembentuk fixture graf bersama. Assertion atas rule dan sumber jalur tetap diperiksa. |

## C. Verifikasi per rule

Tes sintetis memeriksa kesamaan istilah, rule dan bukti jalur pada master langsung dan pipeline untuk 15 rule yang dapat dipetakan. Kolom terakhir menunjukkan uji pipeline Neo4j baca-saja untuk pasangan aktual atau hasil kontrol negatif.

| Rule | Tanpa jalur, sebelum | Tanpa jalur, sesudah | Pengujian dengan jalur |
|---|---|---|---|
| PT003-R01 | MATCH_FOUND | INCOMPLETE | P053 → P185, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT004-R01 | MATCH_FOUND | INCOMPLETE | P156 → P303, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT005-R01 | MATCH_FOUND | INCOMPLETE | P006 → P002, MATCH_FOUND, 1 evidence dengan ID rule ini |
| PT005-R02 | MATCH_FOUND | INCOMPLETE | P512 → P527, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT006-R01 | MATCH_FOUND | INCOMPLETE | P006 → P004, MATCH_FOUND, 1 evidence dengan ID rule ini |
| PT006-R02 | MATCH_FOUND | INCOMPLETE | P156 → P513, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT007-R01 | MATCH_FOUND | INCOMPLETE | P096 → P088, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT007-R02 | MATCH_FOUND | INCOMPLETE | P080 → P064, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT008-R01 | MATCH_FOUND | INCOMPLETE | P071 → P088, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT008-R02 | MATCH_FOUND | INCOMPLETE | P053 → P066, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT009-R01 | MATCH_FOUND | INCOMPLETE | P053 → P063, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT009-R02 | MATCH_FOUND | INCOMPLETE | Belum ada pemetaan graf yang sah. Jalur PT009-R01 juga menghasilkan INCOMPLETE. |
| PT010-R01 | MATCH_FOUND | INCOMPLETE | P053 → P070, MATCH_FOUND, 2 evidence dengan ID rule ini |
| PT011-R01 | MATCH_FOUND | INCOMPLETE | P002 → P001, MATCH_FOUND, 1 evidence dengan ID rule ini |
| PT012-R01 | MATCH_FOUND | INCOMPLETE | P045 → P183, MATCH_FOUND, 1 evidence dengan ID rule ini |
| PT041-R01 | MATCH_FOUND | INCOMPLETE | P510 → P520, MATCH_FOUND, 2 evidence dengan ID rule ini |

## D. Aliran evidence dan reproduksi aktual

| Ego → target | Jalur diambil / dianalisis | Status akhir dan titik keputusan |
|---|---:|---|
| Greis → Ester (P056 → P192) | 196 / 2 | NO_MATCH. Satu PATERNAL_AUNT_DAUGHTER dipetakan. PT013-R03 aktif mensyaratkan ego laki-laki, sedangkan ego pada fakta perempuan. Jalur lain melalui perkawinan ditolak mapper untuk hubungan biologis. Nol evidence final sesuai hasil evaluasi. |
| Greis → Maria (P056 → P087) | 94 / 0 | INCOMPLETE. Analyzer menandai seluruh struktur sebagai belum didukung. |
| Greis → Rezki (P056 → P076) | 118 / 0 | INCOMPLETE dengan alasan analyzer yang sama untuk seluruh jalur. |
| Greis → Nai Neo (P056 → P077) | 110 / 2 | INCOMPLETE. Pada dua fakta yang dianalisis, mapper melaporkan bahwa jalur pasangan sepupu dan urutan lahir harus terverifikasi. |
| Ama Qelyn → Ama Very (P509 → P151) | 64 / 0 | INCOMPLETE. Seluruh jalur berada di luar kategori struktural analyzer. |
| Ama Very → Ama Qelyn (P151 → P509) | 64 / 2 | MATCH_FOUND. Dua jalur WIFE_BROTHER menyumbangkan evidence. Pasangan terbalik menggunakan perspektif ego yang berbeda. |

Penelusuran Greis P056 ke semua target mereproduksi RESULT_LIMIT_EXCEEDED pada batas 200. Pada kegagalan retrieval, pipeline berhenti sebelum analisis. Pada retrieval sukses, evidence final berasal dari kandidat yang lolos evaluator. EvidenceAggregator mengelompokkan hasil master sesudah evaluasi. Tidak ditemukan item match yang hilang di aggregator pada reproduksi di atas.

## E. Hasil tes dan regresi

Suite penerimaan sesuai pytest.ini dijalankan sekali pada akhir implementasi. **935 passed, 0 failed, 0 skipped**. Baseline 878 ditambah 57 kasus baru. Tidak ada regresi terdeteksi oleh suite untuk PT001–PT044. Verifikasi aktual mencakup 15 rule dalam tabel, serta skenario manual pada bagian D. Keduanya memiliki ruang lingkup berbeda.

## F. Entitas, metadata dan masalah tersisa

- Neo4j menemukan Frans Adriano P155 dan Greis Juniwaty P056. Template “Apa hubungan Frans Adriano dengan Greis Juniwaty?” mengekstrak kedua nama dan arah dengan benar. Kalimat asli serta respons parser pada sesi yang gagal belum tersedia.
- Ompu Demak memiliki tiga ID aktual, P042, P183 dan P184. Dalam kode, EntityDisambiguator._confirm mengembalikan ID kandidat terpilih dan ConversationPipeline melanjutkan dengan person_id per peran. Sesi chat asli tidak diputar ulang.
- Pada P056 → P183 pipeline mengembalikan Opung Suhut sebagai hasil utama dan Oppung Boru (PT002) dalam alternative_terms. ResponseGenerator membaca nama dari daftar tersebut.
- PT009-R02 masih membutuhkan dasar pemetaan tersendiri. PT036-R01 dan PT037-R01 tetap disabled dan unresolved. Kebijakan senioritas PT005–PT008 serta cakupan pola analyzer tetap seperti semula.

## G. Kesimpulan

Master langsung dan pipeline menerapkan syarat bukti yang sama pada 16 rule yang diaudit. Lima belas rule memiliki saksi positif dan rule_id terverifikasi. PT009-R02 menolak label tanpa saksi maupun jalur PT009-R01. Master Data aktif tetap berisi 44 TERMS dan 77 RULES. Tidak ada perubahan definisi, status validasi, prioritas, konfigurasi, atau operasi tulis Neo4j.
