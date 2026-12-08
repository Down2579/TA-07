# Audit Master Data dan Rule Engine TuturIn v4.0 — PT027, PT028, PT029

**Keputusan.** PT027-R01 perlu diperbaiki karena usia yang seharusnya bebas justru wajib diketahui. Saudara perempuan istri membutuhkan dua rule baru pada istilah Angkang Boru dan Anggi Boru yang sudah ada. PT028-R01 sudah sesuai pada pipeline graf. PT029-R01 menghasilkan Parumaen untuk ayah, tetapi juga untuk ibu dan ego dengan gender kosong. Ketiga rule dapat menerima fakta langsung tanpa bukti jalur.

## Inventaris Master Data aktif

Inventaris dibaca dari objek `TERMS` dan `RULES` yang dimuat oleh `tuturin_rule_engine.py`. Terdapat tepat satu rule per istilah yang diaudit. Ketiga TERM memiliki `aliases=[]`, `sources=["MANURUNG","SIHOMBING"]` dan `validation_status="CONFIRMED"`. Status ini dilaporkan sebagai metadata. Pembanding budaya audit adalah kontrak pengguna.

| term_id | term_name | description TERM, sesuai data |
|---|---|---|
| PT027 | Tunggane | Saudara laki-laki istri. |
| PT028 | Amang Bao | Suami saudara perempuan suami, digunakan pembicara perempuan. |
| PT029 | Parumaen | Istri dari anak laki-laki. |

| rule_id | term_id | description RULE | relationship_type | ego_gender | target_gender | relative_age | lineage | generation_distance | marital_relation | enabled | unresolved | validation_status | priority | sources |
|---|---|---|---|---|---|---|---|---:|---|---|---|---|---:|---|
| PT027-R01 | PT027 | — | WIFE_BROTHER | — | MALE | [OLDER, YOUNGER] | — | 0 | BY_MARRIAGE | True | False | CONFIRMED | 100 | MANURUNG, SIHOMBING |
| PT028-R01 | PT028 | — | HUSBAND_SISTER_SPOUSE | FEMALE | MALE | — | — | 0 | BY_MARRIAGE | True | False | CONFIRMED | 100 | MANURUNG, SIHOMBING |
| PT029-R01 | PT029 | — | SON_WIFE | — | FEMALE | — | — | 1 | BY_MARRIAGE | True | False | CONFIRMED | 100 | MANURUNG, SIHOMBING |

Tanda — berarti key tidak terdapat pada objek. Nama field aktual untuk relationship_code, age_relation dan status masing-masing adalah `relationship_type`, `relative_age` dan `validation_status`. Deskripsi tersimpan di TERM. Sumber pada tabel adalah sumber dokumentasi.

## Perbandingan kontrak dengan implementasi

| Kontrak budaya | Kondisi Master Data | Kondisi implementasi saat ini | Kesenjangan dan keputusan | Rekomendasi minimum untuk tahap berikut |
|---|---|---|---|---|
| Ego laki-laki → saudara laki-laki istri = Tunggane, tanpa syarat usia | PT027-R01 memeriksa gender target dan mewajibkan salah satu dari dua nilai usia. Gender ego tidak disyaratkan. | Analyzer mengenali laki-laki → istri → orang tua bersama → saudara laki-laki istri. Pipeline menghasilkan INCOMPLETE bahkan dengan dua birthOrder terisi. Evaluasi langsung menerima ego perempuan jika diberi kode dan usia yang cocok. | **Perlu diperbaiki.** Syarat usia menghalangi hasil sah, dan batas gender hanya berlaku di analyzer. | Pertahankan PT027-R01, hilangkan syarat relative_age, cantumkan ego_gender=MALE, dan gunakan bukti jalur yang sama saat fakta dievaluasi langsung. |
| Ego laki-laki → saudara perempuan istri yang lebih tua dari istri = Angkang Boru | PT018 sudah ada. R01 untuk saudara sendiri, R02/R03 untuk anak saudara orang tua, R04 untuk istri sepupu laki-laki. Tidak ada rule untuk saudara perempuan istri. | Jalur perkawinan di awal tidak dikenali untuk kombinasi gender ini. Pembanding istri terhadap saudarinya belum tersedia. | **Memerlukan rule baru pada PT018.** | Tambahkan satu rule khusus untuk jalur ini dan senioritas OLDER, memakai istilah PT018. |
| Ego laki-laki → saudara perempuan istri yang lebih muda dari istri = Anggi Boru | PT019 memiliki empat kelompok rule yang sepadan dengan PT018. Tidak ada rule saudara perempuan istri. | Jalur sama dengan baris sebelumnya. Perbedaan usia yang tercatat pada kedua sisi orang tua belum memengaruhi hasil. | **Memerlukan rule baru pada PT019.** | Gunakan satu kode jalur bersama dengan PT018, dengan kondisi YOUNGER pada rule PT019. |
| Ego perempuan → suami saudara perempuan suaminya = Amang Bao, tanpa syarat usia | PT028-R01 memeriksa ego perempuan, target laki-laki, perkawinan dan jarak generasi 0. | Analyzer memeriksa kedua perkawinan, orang tua bersama, gender suami ego, saudarinya dan target. Jalur lengkap menghasilkan PT028 tanpa data usia. | **Sudah didukung pada pipeline graf.** Evaluasi langsung dapat menerima kode tanpa bukti bagi aktor perantara. | Pertahankan definisi dan ID. Jika evaluasi langsung harus setara dengan pipeline, verifikasi jalur afinitas sebelum menerima kecocokan. |
| Ayah → istri anak laki-laki = Parumaen, tanpa syarat usia menantu | PT029-R01 memeriksa target perempuan, perkawinan dan jarak generasi 1. Gender ego tidak disyaratkan. | Analyzer memeriksa anak laki-laki dan pasangannya perempuan. Pipeline memberikan PT029 untuk ayah, ibu dan ego dengan gender kosong. | **Perlu diperbaiki untuk kontrak yang diberikan.** Penerapan pada ego perempuan berada di luar kasus yang divalidasi pengguna. | Pertahankan PT029-R01 dan tambahkan syarat ego_gender=MALE. Selaraskan pemeriksaan analyzer dan evaluasi langsung. Gender ego kosong harus menghasilkan ketidakpastian. |

## Alur kode, pembanding senioritas, dan risiko konflik

1. `analyzer/relationship_analyzer.py`, `RelationshipAnalyzer._validate_path` dan `_validate_edge`, memeriksa arah, tipe sisi, endpoint, dan konsistensi urutan node. `_classify_existing_affinal_rules` mengenali tiga pola yang berbeda. Untuk PT027 polanya SPOUSE → UP → DOWN, untuk PT028 SPOUSE → UP → DOWN → SPOUSE, dan untuk PT029 DOWN → SPOUSE. UP dan DOWN melintasi PARENT_OF dengan arah berlawanan dan searah. SPOUSE melintasi MARRIED_TO. Satu orang tua biologis bersama pada jalur sudah cukup untuk menghubungkan dua saudara.
2. `analyzer/birth_order_analyzer.py`, `BirthOrderAnalyzer.analyze_analysis`, menghitung usia relatif ego terhadap target untuk fakta SIBLING. Untuk fakta lain nilai sebelumnya dipertahankan. Pada jalur PT027 atau saudara perempuan istri, dibutuhkan dua saudara yang sama-sama berada **setelah ego**. Untuk PT027 informasi itu seharusnya tidak dibutuhkan sama sekali.
3. `engine/relationship_code_mapper.py`, `map_fact` dan `_map_direct_rule_code`, meneruskan tiga kode afinitas yang terdaftar. `engine/inference_engine.py`, `_resolve_relationship_category` dan `_adapt_fact`, mengenalinya sebagai DIRECT_RULE. Tahap ini tidak menambahkan klasifikasi saudara perempuan istri maupun menghitung usianya relatif terhadap istri.
4. `domain/seniority.py:seniority_evidence` memverifikasi UP–DOWN untuk saudara sendiri, UP–UP–DOWN–DOWN untuk sepupu paralel, dan tambahan SPOUSE di **akhir** untuk pasangan sepupu. Bukti ini digunakan oleh PT018–PT021. Tidak satu pun bentuk tersebut membuktikan SPOUSE–UP–DOWN. PT020/PT021 adalah varian Baoa dan tidak diperlukan bagi target perempuan ini.
5. Untuk dukungan baru, buktikan E → istri W → ayah bersama P → saudari T. Bandingkan birthOrder pada P → W dan P → T dari **ayah yang sama**, mengikuti konvensi urutan lahir proyek. Jika urutan T lebih kecil dari W pilih Angkang Boru, jika lebih besar pilih Anggi Boru. Bila ayah pembanding, salah satu nilai, atau gender yang diperlukan belum diketahui, atau kedua urutan sama, pertahankan ketidakpastian. Simpan ID W, T, P, kedua nilai, source_fact_id dan path_id. Usia ego tidak masuk ke perbandingan.
6. `tuturin_rule_engine.py`, `FactValidator.validate`, menormalisasi field serta memeriksa identitas dan konsistensi marga. `RuleEvaluator._relationship_matches` menerima kode utama atau kode di path_relationship_types. `_match_condition` melewati field yang tidak ditetapkan rule. `evaluate_rule` memiliki pemeriksaan bukti domain bagi kelompok senioritas, PT013–PT015 dan PT026, sementara PT027–PT029 melewati pemeriksaan kondisi umum. Akibatnya fakta berlabel benar dapat menghasilkan MATCH_FOUND tanpa path pada evaluasi master langsung.
7. PT013–PT015 menggunakan bukti saudara atau cabang sepupu yang spesifik. Menyamakan saudari istri dengan saudari ego atau sepupu akan menghilangkan identitas aktor dan berpotensi mencampur Ito, Lae, Pariban atau aturan senioritas yang ada. PT026-R01 (Eda) memiliki urutan SPOUSE–UP–DOWN yang sama dengan jalur saudara istri, tetapi ego perempuan dan pasangan pertamanya laki-laki. PT028 menambahkan perkawinan terakhir sehingga targetnya suami saudari tersebut. PT041-R01 juga memakai empat langkah itu untuk WIFE_BROTHER_SPOUSE dengan gender aktor yang berbeda. Pemisahan ini cukup dengan bentuk jalur dan gender aktor. Tidak ditemukan kebutuhan mengubah prioritas resolver atau definisi PT013–PT015, PT020–PT021, PT026, maupun PT041.

## Pemeriksaan perilaku

Pengujian memakai fakta sintetis di memori. Jalur graf melewati InferencePipeline dengan retriever uji. Evaluasi langsung memakai PartuturanRuleEngine.infer. Seluruh kasus langsung berikut memasok kode relasi, gender target, jarak generasi dan marital_relation yang sesuai, tanpa path.

| Pintu masuk | Kasus yang dijalankan | Hasil aktual |
|---|---|---|
| Pipeline | Saudara laki-laki istri, pasangan urutan (istri,target) = (2,1), (1,2), dan kosong | Ketiganya INCOMPLETE, tanpa istilah |
| Pipeline | Saudara perempuan istri, pasangan urutan (2,1), (1,2), dan kosong | Ketiganya INCOMPLETE, tanpa istilah |
| Pipeline | Ego perempuan → suami saudari suami, usia kosong | MATCH_FOUND PT028 |
| Pipeline | Ego perempuan → saudari suami, tanpa langkah perkawinan terakhir | MATCH_FOUND PT026 |
| Pipeline | Istri anak laki-laki, ego laki-laki, perempuan, lalu kosong | Ketiganya MATCH_FOUND PT029 |
| Langsung | PT027, ego laki-laki, usia kosong / OLDER / YOUNGER | INCOMPLETE / MATCH_FOUND / MATCH_FOUND |
| Langsung | PT027, ego perempuan, OLDER | MATCH_FOUND PT027 |
| Langsung | PT028, ego perempuan lalu laki-laki, usia kosong | MATCH_FOUND PT028 / NO_MATCH |
| Langsung | PT029, ego laki-laki lalu perempuan, usia kosong | Keduanya MATCH_FOUND PT029 |

Sebanyak 18 tes repository terpilih lulus, 0 gagal, 5 tidak dipilih di modul yang sama. Perintah: `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider tests/test_iteration4_graph_pipeline.py -k "wife_brother or supported_patterns"`. Tes lama `test_wife_brother_needs_age_under_original_rule` memang mengharapkan INCOMPLETE. Pada tahap implementasi berikutnya, ekspektasi itu perlu diselaraskan dengan kontrak Tunggane dan dilengkapi uji usia kosong, aktor keliru, dan integritas path.

**Batas audit.** Pemeriksaan ini mencakup Master Data aktif, kode aplikasi, 19 skenario sintetis ad hoc dan tes terpilih. Tidak ada pemeriksaan terhadap individu aktual di Neo4j. Satu-satunya berkas yang dibuat adalah laporan ini. Tidak ada perubahan kode, Master Data, status rule atau database.
