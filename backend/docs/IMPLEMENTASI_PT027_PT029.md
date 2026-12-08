# Implementasi PT027–PT029 dan saudara perempuan istri

Kelima kondisi budaya menghasilkan istilah yang diharapkan pada evaluasi master langsung, pipeline graf sintetis, dan satu pasangan aktual per rule di database partuturan.

## Perubahan berdasarkan audit

| Rule | Sebelum | Perilaku sekarang |
|---|---|---|
| PT027-R01 · Tunggane | Memerlukan usia relatif dan belum mensyaratkan gender ego pada master. | Ego laki-laki → istri → orang tua bersama → saudara laki-laki istri. Usia bebas. |
| PT018-R05 · Angkang Boru | Belum ada rule untuk saudari istri. R01–R04 sudah digunakan. | Ego laki-laki → istri → ayah bersama → saudari istri. Urutan lahir saudari lebih kecil dari urutan istri. |
| PT019-R05 · Anggi Boru | Belum ada rule untuk saudari istri. R01–R04 sudah digunakan. | Jalur sama, urutan lahir saudari lebih besar dari urutan istri. |
| PT028-R01 · Amang Bao | Pipeline mengenali jalur, tetapi master dapat menerima kode tanpa path. | Kedua perkawinan serta hubungan suami dengan saudarinya lewat orang tua bersama harus terbukti. Definisi master tetap sama. |
| PT029-R01 · Parumaen | Ibu dan ego tanpa gender juga dapat memperoleh Parumaen. | Ayah → anak laki-laki → istri anak. Gender ego wajib laki-laki. Gender kosong menghasilkan INCOMPLETE. Usia bebas. |

Pemeriksaan bersama mengikat ID ego dan target pada ujung path, memeriksa identitas unik aktor perantara, gender sesuai peran, arah dan tipe sisi, serta kesesuaian path_id dan provenance. Bukti affinal_path memuat source_fact_id, path_id, node_ids, directions, edge_types dan source_types. Khusus saudari istri, evidence menyimpan wife_id, sister_id, common_father_id, wife_birth_order dan sister_birth_order. Urutan dibandingkan hanya pada dua sisi PARENT_OF dari ayah yang sama. Urutan yang hilang, sama, tidak valid, atau dua saksi terverifikasi yang bertentangan menghasilkan INCOMPLETE.

## File yang diubah

| File | Peran perubahan |
|---|---|
| analyzer/relationship_analyzer.py | Mengenali WIFE_SISTER, membatasi SON_WIFE pada ayah, dan memeriksa konsistensi path mentah untuk empat kode afinitas sebelum normalisasi. |
| domain/affinal.py | Pemeriksaan jalur dan gender bersama dengan classifier yang dipakai pipeline, bukti urutan lahir dan deteksi saksi senioritas yang bertentangan. |
| engine/inference_engine.py | Registrasi kode WIFE_SISTER pada adapter fakta master. |
| tuturin_rule_engine.py | Dua rule baru, dua kondisi master diperbaiki, validasi evidence saat evaluasi serta penandaan konflik senioritas antarfakta sebelum agregasi. |
| tests/test_affinal_contract.py | Pengujian positif dan negatif pada pipeline dan master langsung. |
| tests/test_iteration4_contract.py | Fakta uji keterjangkauan rule diberi path yang membuktikan hubungan. |
| tests/test_iteration4_graph_pipeline.py | Penyesuaian ekspektasi Tunggane dan pemeliharaan kasus percakapan COMPLETED dengan inferensi INCOMPLETE. |
| docs/IMPLEMENTASI_PT027_PT029.md | Laporan pengujian dan integritas Master Data. |

RelationshipCodeMapper sudah meneruskan kode langsung yang terdaftar dalam Master Data. BirthOrderAnalyzer tetap menangani saudara ego. Perbandingan saudari istri ditempatkan di validator bersama sehingga evaluasi langsung memperoleh perhitungan yang sama. Prioritas dan pemilihan kandidat oleh resolver dipertahankan.

## Hasil pengujian sintetis

| Cakupan | Lulus | Gagal | Skipped |
|---|---:|---:|---:|
| Kontrak khusus afinitas | 57 | 0 | 0 |
| Regresi terpilih, termasuk PT013–PT015, PT018–PT021, PT026 dan PT041 | 288 | 0 | 0 |
| Seluruh acceptance suite | **595** | **0** | **0** |

Kelompok di atas saling tercakup. Perintah suite penuh menggunakan `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider`. Seleksi regresi mengecualikan 148 variasi di luar seleksi tersebut. Semuanya tetap dijalankan pada suite penuh.

Kasus positif memeriksa rule_id, fact_id sumber, path_id, urutan aktor dan tipe sisi. Kasus negatif meliputi label tanpa path, gender salah atau kosong, identitas istri/ayah hilang, arah sisi keliru, perkawinan pertama atau terakhir tanpa bukti, dan orang tua yang berbeda. Untuk saudari istri, pengujian mencakup umur aktual yang berlawanan dengan senioritas, urutan sama/hilang/tidak valid, klaim senioritas yang bertentangan, dan dua jalur dengan urutan berbeda. Regresi PT041 mencakup keterjangkauan aturan dengan kedua sumber dokumentasi. Suite penuh juga menguji jalur WIFE_BROTHER_SPOUSE melalui pipeline.

## Verifikasi Neo4j aktual

Sesi driver READ_ACCESS berhasil mengakses database partuturan. Pemilihan kandidat memakai MATCH/RETURN. Pengujian menjalankan FamilyRetriever dan InferencePipeline aktual hingga memperoleh satu MATCH_FOUND per rule. Tidak ada operasi tulis atau migrasi.

| Pasangan | Rule | Jalur aktual | source_fact_id | path_id |
|---|---|---|---|---|
| P047 → P063 | PT027-R01 | P047 → P064 → P061 → P063 | `FACT-77D3EA0E920576A26A8AF0ECEC7326A0CD472C28E1A32F2DF2276D48F58768AF` | `PATH-6FEB508927BFD83296767C27169C1B56765899FAF6C1C4D5401BDD25661C6BB4` |
| P079 → P064 | PT018-R05 | P079 → P066 → P061 → P064 | `FACT-B3F7827F0E418054DCE3E409A13C73F1330E7F9F37C8EF816ABAAA72726C0CF2` | `PATH-907363177D2BA80884E410707F82B5FEC38650E251C34A45BB8FD6A41F721E21` |
| P047 → P066 | PT019-R05 | P047 → P064 → P061 → P066 | `FACT-AC0128E63D42A301CF6973EA06FF7CD3D6ACCC9E38EA5D02A6E7C001EEAEB43B` | `PATH-DFE3BA865B2D96533BC605A94EBED997394905EABBF44BAA362D577BEF50176A` |
| P070 → P084 | PT028-R01 | P070 → P063 → P062 → P067 → P084 | `FACT-E1901C0927FA3CAB082F5FDC734CF77478C45855833EF4A624B1F89E9C131ACA` | `PATH-B69EA9DFD08A45D03F63AE14AECE3D318090133F164CA662A430C3CF82866E15` |
| P036 → P183 | PT029-R01 | P036 → P042 → P183 | `FACT-A17D5D1638F70B1214674781F18428256277FF6495CD259919AA33516148E69E` | `PATH-F7D7365357723409C3927CFC748B794F1884BA19BAB022F34919E88B4F99C50A` |

Untuk PT018-R05, ayah P061 mencatat urutan istri P066 = 4 dan saudari P064 = 2. Untuk PT019-R05, istri P064 = 2 dan saudari P066 = 4 dari ayah yang sama.

Tiga percobaan PT028-R01, P064 → P190, P070 → P047 dan P070 → P079, berhenti pada FAMILY_RETRIEVAL. Pemeriksaan langsung terhadap retriever mengonfirmasi RESULT_LIMIT_EXCEEDED karena jumlah jalur melampaui batas 200. Ketiganya tidak memiliki keputusan inferensi. Verifikasi aktual dilakukan pada sampel, bukan seluruh kombinasi individu di tarombo.

## Integritas Master Data

SHA-256 dihitung pada objek aktif dengan `json.dumps(data, sort_keys=True).encode()`. Urutan daftar asli dipertahankan.

| Data | Sebelum | Sesudah |
|---|---|---|
| TERMS | 44 · a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 | 44 · a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 |
| RULES | 75 · 66345465dec375440ded44cbb5cd568425ab991efe708be40202175512e0b279 | 77 · 5a2cd3a391da71d368381963f684d36f5a525d40575d2b2bd9525df2451fd8d1 |
| 73 definisi lain, termasuk PT028-R01 | ce5ab6a47d1c1dabbc81f57965ebb04dffa5f1100a6612d6eebf3012109908aa | ce5ab6a47d1c1dabbc81f57965ebb04dffa5f1100a6612d6eebf3012109908aa |

Tidak ada ID lama yang diganti, perubahan status validasi aturan lama, atau perubahan definisi di luar lingkup.
