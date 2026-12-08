# Implementasi validasi budaya terintegrasi TuturIn v4.0

**Hasil.** Ketiga belas rule lulus pengujian kontrak di pipeline dan evaluasi master. Sebelas rule menghasilkan MATCH_FOUND pada sampel Neo4j aktual. Pahompu umum dan Tulang Rorobot pada garis ibu ego belum memiliki kandidat aktual yang memenuhi pola sampel.

## Audit awal

Pembacaan objek aktif menemukan seluruh 13 ID dan kode sudah tersedia. FamilyRetriever menormalisasi sisi menjadi PARENT_OF dan MARRIED_TO; RelationshipAnalyzer memeriksa identitas node, endpoint dan arah traversal. Pemetaan afinitas menggunakan kode langsung. Sebelum perubahan, probe evaluasi master menghasilkan MATCH_FOUND pada **semua 13 rule** hanya dari kode dan field kondisi, tanpa path. Pengujian pipeline dua generasi menghasilkan PT031 dan PT032 sekaligus untuk cucu laki-laki; jika gender kosong, hasilnya INCOMPLETE. Tes terdahulu memang mengharapkan Pahompu umum sebagai alternatif pada gender diketahui. Tidak ada kebutuhan menambah rule atau mengganti resolver.

Matriks berikut menunjukkan **kondisi sebelum perbaikan**. S = SUDAH SESUAI, P = PERLU DIPERBAIKI, B = BELUM TERIMPLEMENTASI. Kolom rule menilai kecocokan definisi yang tersedia; semua ID ada, termasuk yang bertanda P. Kolom analyzer menilai pengenalan pola dan gender aktor. Kekurangan pengikatan provenance mentah dicatat pada kolom bukti/pipeline. Kolom tes menilai kelengkapan kontrak, termasuk penolakan fakta tanpa jalur.

| Rule ID | Rule tersedia | Analyzer | Mapper | Evidence validator | Pipeline | Master evaluation | Test |
|---|---|---|---|---|---|---|---|
| PT039-R02 | P | S | S | B | P | P | P |
| PT040-R02 | P | S | S | B | P | P | P |
| PT024-R01 | S | S | S | B | P | P | P |
| PT025-R01 | S | S | S | B | P | P | P |
| PT022-R01 | S | S | S | B | P | P | P |
| PT038-R01 | S | S | S | B | P | P | P |
| PT031-R01 | P | S | P | B | P | P | P |
| PT032-R01 | S | S | P | B | P | P | P |
| PT033-R01 | S | S | P | B | P | P | P |
| PT042-R01 | P | P | S | B | P | P | P |
| PT043-R01 | P | S | S | B | P | P | P |
| PT044-R01 | S | S | S | B | P | P | P |
| PT044-R02 | S | S | S | B | P | P | P |

Kontrak enam rule anak saudara ego pada laporan sebelumnya tetap berlaku. Status MATCH_FOUND memerlukan saksi yang valid. Fakta kandidat dengan bukti kurang menggunakan INCOMPLETE. Kondisi gender yang berlawanan dapat menggugurkan rule. Jalur tanpa fakta sama sekali tetap memakai mekanisme NO_GRAPH_FACTS/UNVERIFIED_KINSHIP. Beberapa kandidat berbeda tetap tunduk pada mekanisme AMBIGUOUS dan resolusi yang sudah tersedia.

## Perubahan perilaku

| Kelompok | Jalur dari ego | Keputusan |
|---|---|---|
| PT039-R02 / PT040-R02 | Istri → orang tua bersama → saudara laki-laki istri → anaknya | Ego laki-laki. Anak laki-laki menghasilkan Paraman, anak perempuan Maen. Setiap istri dan setiap orang tua bersama memiliki jalur bukti tersendiri. |
| PT024-R01 / PT025-R01 | Pasangan → orang tua pasangan | Simatua Doli/Boru dipilih dari gender target pada jalur perkawinan lalu hubungan orang tua. Berlaku untuk kedua gender ego. |
| PT022-R01 / PT038-R01 | Anak melalui satu PARENT_OF dari ego | Target perempuan menghasilkan Boru, laki-laki menghasilkan Anak. Jalur anak saudara memiliki ID rule lain. |
| PT031-R01 / PT032-R01 / PT033-R01 | Anak → cucu melalui dua PARENT_OF | Gender kosong menghasilkan Pahompu saja. Laki-laki menghasilkan Pahompu Baoa saja, perempuan Pahompu Boru saja. Pada pasangan dengan saksi generik dan spesifik, hanya saksi spesifik dipakai untuk hasil terpilih. |
| PT042-R01 / PT043-R01 | Ibu → ibu dari ibu → orang tua bersama → saudara laki-laki nenek; atau istri → ibu istri → orang tua bersama → saudara laki-laki ibu istri | Memerlukan ego dan target laki-laki. Kedua istilah bernama Tulang Rorobot dengan rule_id, tipe sisi dan path masing-masing. |
| PT044-R01 / PT044-R02 | Anak perempuan → suami; atau orang tua bersama → saudara laki-laki → anak perempuan → suami | Hela untuk kedua gender ego. Target harus berada pada ujung sisi perkawinan yang sesuai dengan masing-masing jalur. |

Satu orang tua bersama cukup tanpa syarat senioritas, birthOrder atau marga. Evidence menyimpan source_fact_id, path_id, node_ids, ego_id, target_id, directions, edge_types, source_types dan kode hubungan. Validasi mengikat kedua ujung serta seluruh node perantara pada sisi berurutan; metadata identitas yang tidak konsisten ditolak sebelum normalisasi atau evaluasi.

## Master Data dan integritas

Lima definisi berubah. PT039-R02 dan PT040-R02 menerima kondisi ego_gender=MALE. PT031-R01 melepaskan syarat target_gender yang sebelumnya menghalangi fallback. PT042-R01 dan PT043-R01 melepaskan relative_age=ANY yang sebelumnya tetap mewajibkan kehadiran field pada evaluasi langsung. Delapan definisi lain dalam lingkup sudah memuat kondisi master yang tepat. Delapan rule tersebut mendapatkan verifikasi evidence tanpa perubahan definisi. Seluruh 77 rule_id dan 44 term_id unik. Prioritas resolver serta kebijakan sources tetap sama.

| Objek aktif | Jumlah sebelum → sesudah | SHA-256 sebelum | SHA-256 sesudah |
|---|---|---|---|
| TERMS | 44 → 44 | a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 | a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 |
| RULES | 77 → 77 | 5a2cd3a391da71d368381963f684d36f5a525d40575d2b2bd9525df2451fd8d1 | 321edffa16c52764ad17c713c87cf8c91981b0adbc25b6ed1e3744989df3338d |
| Rule di luar 13 ID | 64 → 64 | 19e7d84e755c2a657808992a55cfd0cb52e1e436c4bc371a2ab1f73130bfd67f | 19e7d84e755c2a657808992a55cfd0cb52e1e436c4bc371a2ab1f73130bfd67f |

Metode hash: SHA-256 atas `json.dumps(data, sort_keys=True).encode()` dalam urutan daftar asli. Pemeriksaan di luar lingkup mencakup enam rule anak saudara ego. PT036-R01 dan PT037-R01 tetap disabled dan unresolved. Tidak ada kode relasi baru.

## Pengujian

Seluruh perintah memakai interpreter proyek `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider`.

| Cakupan (saling tercakup) | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Kontrak khusus 13 rule, tests/test_integrated_family.py | 215 | 0 | 0 |
| Kontrak khusus, kontrak iterasi, pipeline graf, evidence dan CLI | 443 | 0 | 0 |
| Enam rule anak saudara ego, termasuk enam uji graf yang sudah ada | 74 | 0 | 0 |
| Full acceptance suite | **878** | **0** | **0** |

Kasus sintetis memeriksa gender, pertukaran identitas, sisi hilang/salah tipe/salah arah, ID sumber serta path yang tidak sesuai, dua orang tua bersama, dua jalur istri, ketiga status gender cucu dan jalur dengan istilah sama. Kasus campuran membuktikan bahwa satu path dengan gender kosong tidak menambahkan PT031 bila path terverifikasi lain sudah membuktikan gender target. Uji master dan pipeline memeriksa rule_id dan asal fakta. Seleksi enam rule mengecualikan 174 tes di luar filter; suite penuh menjalankannya.

## Verifikasi Neo4j aktual

Database partuturan diakses melalui driver dalam sesi READ_ACCESS. Pemilihan kandidat menggunakan MATCH/RETURN, kemudian FamilyRetriever dan InferencePipeline dijalankan dengan pasangan yang ditemukan. Hanya hasil dengan MATCH_FOUND, term utama yang diharapkan, rule_id serta family_path yang tepat dicatat. Satu sampel per rule dengan kandidat tersedia. Tidak ada operasi tulis, migrasi, atau perubahan skema.

| Rule | Istilah | Ego → target | Node jalur | source_fact_id | path_id |
|---|---|---|---|---|---|
| PT039-R02 | Paraman | P047 → P071 | P047 → P064 → P061 → P063 → P071 | `FACT-040CC21C68AC2C4F537794056CC54796AA43CB0B8BEA2CDAB8A1D18B7FFBC55F` | `PATH-8C5665C76B765887CC4C3A5F65811F1DFA62557BBA9DB6395EB2EAE1AC41F765` |
| PT040-R02 | Maen | P047 → P089 | P047 → P064 → P062 → P068 → P089 | `FACT-2C78DE9A18D761B77EAB0D75CF90448E5ED27C35ED48441BBFA58964BD44EE2A` | `PATH-129879F0083E5E5F3FADD5F07A809605A229C3C482D10F8F610C2E75AFB2880C` |
| PT024-R01 | Simatua Doli | P047 → P061 | P047 → P064 → P061 | `FACT-CC719E6BBA71BBA22C7CFFA64937FF988F7B8769EFB987D5AA4488D6F5CBDD35` | `PATH-FEE0D2EE9C7BF0388B7892046128932F040C6D5FB20FFB241EED3938CD515C5B` |
| PT025-R01 | Simatua Boru | P047 → P062 | P047 → P064 → P062 | `FACT-385A1D216BDCF011B3BD50182F8010DB3AB9052094AE3BBC27B33047A709330E` | `PATH-281C5A6974A807B26F24451CCA5F2D0E630D334E24BE5EBA6E4BBF0E0F7B7527` |
| PT022-R01 | Boru | P042 → P185 | P042 → P185 | `FACT-40A54C851B46CB83BEE9568D017062644B80DD51283B5CE3B3FCB76110226B18` | `PATH-D79453BB79F9F035B6DBA6A00795D81F96C459AE0108C1A69CA537D75EDA906B` |
| PT038-R01 | Anak | P001 → P002 | P001 → P002 | `FACT-3AE8C75A42A844C32AE6D514A67EF06F191E5A37A5E112555A5C4383C9402807` | `PATH-152E11B87E784E38D1E9A0709306FF1730C2EAECCA094D2EBD602B83B6935B4A` |
| PT032-R01 | Pahompu Baoa | P001 → P006 | P001 → P003 → P006 | `FACT-0F0AD1F53604292DE4FF65074F0F53757D74CBF8EA17FA79DB7A4EEA5AC825B0` | `PATH-AB574296AB3714149382B5D55566C93AD0F90D9F746E0360793412780A689ED7` |
| PT033-R01 | Pahompu Boru | P036 → P185 | P036 → P042 → P185 | `FACT-38B92E8AA1FB00FBDDBB6B3362A0F873EFC0D4A24FECD17796206CAB9E85EBFB` | `PATH-9DD80668816A68701E5E31A28DFE132BE519388F6F3F9C3E7B09E4C811FF7A24` |
| PT043-R01 | Tulang Rorobot | P085 → P063 | P085 → P086 → P067 → P061 → P063 | `FACT-143BD3B83F7F7BD4CEB6FF862A6437C0E1892D5AC31359DAF94DFA676D317445` | `PATH-51662332E3E62D1306EAA53D65335E23A6585AD4D038FB730ECAB0FC540CC614` |
| PT044-R01 | Hela | P042 → P190 | P042 → P187 → P190 | `FACT-BE451C03D42C53BBAD5D7B8EC8FEC0E5452D123CCD0C7A36895BB0C142AA725E` | `PATH-926F4C787B45E7CA2F7DAA7381CC65A9A6868BB8F479AEBA3D6818F989D510B4` |
| PT044-R02 | Hela | P038 → P190 | P038 → P036 → P042 → P187 → P190 | `FACT-0AB94A655CA86A1FA503E9F3E37CFB701ECD70E147148A1CAB2D434F4EBAC35E` | `PATH-58664B5368578DBE1A5A202E8B2C5521678760C6627912454E0EFCB80E7CA724` |

Pencarian PT031-R01 menemukan **0 pasangan** dua generasi dengan gender cucu tidak diketahui. Pencarian PT042-R01 menemukan **0 pasangan** dengan jalur dan gender yang disyaratkan melalui ibu dari ibu ego. Verifikasi aktual kedua rule tersebut masih terbuka. Cakupan sintetis untuk keduanya lulus. Data aktual tidak diubah untuk melengkapi sampel.

## File yang berubah

| File | Alasan |
|---|---|
| analyzer/relationship_analyzer.py | Memeriksa ikatan jalur sumber sebelum normalisasi untuk kelompok yang diaudit dan memeriksa gender ego PT042. |
| domain/family_path.py | Pemeriksaan identitas sumber, metadata arah/tipe sisi dan pemilihan kode cucu; dipakai bersama analyzer, mapper, dan evaluator. |
| domain/affinal.py | Memperluas validator yang ada untuk pola afinitas, keluarga besar dan keturunan. |
| engine/relationship_code_mapper.py | Memetakan cucu ke satu kode sesuai gender atau fallback. |
| tuturin_rule_engine.py | Lima penyesuaian master, pemeriksaan evidence 13 rule dan fallback Pahompu pada pasangan dengan beberapa fakta. |
| tests/test_integrated_family.py | Matriks positif/negatif, jalur independen, pemisahan rule bernama sama dan fallback. |
| tests/test_iteration4_contract.py | Melengkapi saksi graf untuk fakta uji, menyesuaikan ekspektasi Pahompu dan mempertahankan uji pending serta sources. |
| tests/test_evidence_and_cli.py | Mempertahankan uji agregasi hit tanpa jalur memakai rule yang memang masih mengizinkan fakta tersebut. |
| docs/IMPLEMENTASI_VALIDASI_BUDAYA_TERINTEGRASI.md | Matriks dan catatan verifikasi ini. |

## Tahap berikutnya

Saat tarombo secara alami menyediakan pasangan yang memenuhi PT031-R01 atau PT042-R01, ulangi verifikasi baca-saja melalui pipeline pada dua ID itu. Sampel positif aktual saat ini tidak mengukur cakupan seluruh tarombo atau frekuensi pemakaian istilah.
