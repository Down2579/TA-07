# Implementasi PT013, PT014, PT015 dan PT026 (Eda)

24 November 2026 · TuturIn v4.0

**Keenam kombinasi utama dan arah balik Ito menghasilkan istilah serta rule ID yang diminta pada pipeline sintetis dan pada tujuh sampel Neo4j aktual.** P089 → P055, kasus yang sebelumnya menghasilkan Lae, kini menghasilkan Pariban melalui PT015-R02. Suite penerimaan berubah dari 389 lulus sebelum implementasi menjadi 432 lulus setelahnya.

## Matriks keputusan

Kolom sebelum mengacu pada audit sebelum implementasi dan ekspektasi regresi lama. Kolom sesudah memuat keputusan MATCH_FOUND. L berarti laki-laki, P berarti perempuan.

| Target menurut ego | Ego → target | Sebelum | Sesudah | Sampel aktual |
|---|---|---|---|---|
| Anak laki-laki Tulang | L → L | Lae, PT014-R01 | Lae, PT014-R01 | P055 → P072 |
| Anak laki-laki Tulang | P → L | Lae, PT014-R01 | Ito, PT013-R02 | P056 → P072 |
| Anak perempuan Tulang | L → P | Pariban, PT015-R01 | Pariban, PT015-R01 | P055 → P089 |
| Anak perempuan Tulang | P → P | Pariban, PT015-R01 | Eda, PT026-R02 | P056 → P089 |
| Anak laki-laki Amangboru | L → L | Lae, PT014-R02 | Lae, PT014-R02 | P055 → P191 |
| Anak laki-laki Amangboru | P → L | Lae, PT014-R02 | Pariban, PT015-R02 | P089 → P055 |
| Anak perempuan Namboru | L → P | RULES_NOT_ELIGIBLE, PT013-R03 nonaktif | Ito, PT013-R03 | P055 → P192 |

## Master dan kontrak evidence

- **PT013.** R01 dan R02 mempertahankan arah gender untuk saudara dan sepupu paralel. R02 juga menerima perempuan → anak laki-laki saudara laki-laki ibu. R03 kembali aktif khusus untuk laki-laki → anak perempuan saudara perempuan ayah. Evidence membuktikan arah keempat sisi PARENT_OF, identitas orang tua, leluhur bersama, saudara orang tua serta gender perantara dan endpoint. Kebijakan lama R03, termasuk alasan nonaktif dan syarat semarga, tersimpan di `previous_policy`.
- **PT014.** R01 dan R02 mensyaratkan ego dan target laki-laki. R01 memakai jalur biologis anak Tulang. Untuk R02, analyzer meneruskan jalur sumber yang membuktikan perkawinan bibi dengan suaminya dan hubungan orang tua dari keduanya ke target.
- **PT015.** R01 memilih Pariban untuk laki-laki → anak perempuan Tulang. R02 baru memilih Pariban untuk perempuan → anak laki-laki Amangboru. R02 memakai kontrak bukti yang sama dengan PT014-R02. Evidence hit menyimpan saksi `marriage`, `aunt_parent`, dan `husband_parent`, lengkap dengan tipe sisi asli, ID aktor, fact_id dan path_id. Usia target tidak menjadi syarat pada kedua aturan.
- **PT026.** R01 tetap khusus saudara perempuan suami dengan jalur SPOUSE–UP–DOWN. R02 baru menggunakan kode MATERNAL_CLAN_MALE_DAUGHTER pada jalur darah ibu–saudara laki-laki ibu–anak perempuan untuk ego perempuan. Kode yang sama menghasilkan PT015-R01 untuk ego laki-laki.
- Deskripsi keempat istilah diselaraskan. Semua ID lama dipertahankan. Dua rule baru dibuat dengan mekanisme master yang ada dan menyimpan CONFIRMED mengikuti kontrak yang diberikan. Implementasi tidak mengubah nilai validation_status rule lama. PT009-R02 dan aturan unresolved di luar cakupan tidak berubah.
- RuleEvaluator memeriksa ulang jalur untuk keempat istilah, termasuk pada pemanggilan master langsung. FactValidator tetap menangani normalisasi dan validitas dasar. Pemilihan terjadi melalui kondisi aturan dan evidence struktural; ConflictResolver dan prioritas aturan tidak memerlukan penyesuaian.

## Pengujian dan sampel aktual

Baseline memakai `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. Setelah implementasi, perintah yang sama memberi **432 passed, 0 failed, 0 skipped, 0 error**. Dua modul terarah, `tests/test_pt013.py` dan `tests/test_cross_cousin_contract.py`, memberi **217 passed**; jumlah ini termasuk dalam 432.

| Pengujian | Pemeriksaan |
|---|---|
| Tujuh kondisi berarah × tiga variasi urutan lahir | Term terpilih, satu-satunya kandidat, rule ID, pasangan fact_id/path_id, gender dan ID perantara. Kedua jalur Pariban tetap cocok ketika nilai urutan lahir berubah atau hilang. |
| Kontrol bukti kurang | Hilangnya sisi bibi → target, suami → target, atau perkawinan mencegah hasil Pariban. Gender ego, target atau suami yang tidak diketahui juga mencegah kecocokan pada skenario tersebut. |
| Marga tanpa jalur | UNVERIFIED_KINSHIP, tanpa kandidat, istilah terpilih, atau evidence. |
| Panggilan master berbasis kode saja | Kesembilan rule dalam keempat term menolak kecocokan final tanpa bukti jalur. |
| Regresi lama | 162 probe audit PT013 dijalankan kembali dengan ekspektasi cabang silang terkini. Skenario terbalik membalik jalur keluarga yang sama. Tes ketercapaian tiap aturan aktif menggunakan saksi struktural bagi term yang mewajibkannya. |

Untuk pengujian aktual, pasangan dipilih dari sisi pada database `partuturan`. Eksekusi memakai FamilyRetriever dan InferencePipeline produksi dari ID individu, dengan sesi Neo4j READ_ACCESS. Setiap pasangan dalam tabel berikut menghasilkan MATCH_FOUND dan hanya satu rule ID berbeda pada evidence. Tabel memuat satu contoh fact_id/path_id per pasangan. Sampel aktual arah balik Ito memakai pasangan keluarga tersendiri; pembalikan pada pasangan yang identik diperiksa dalam regresi sintetis.

| Pasangan | Term | Rule | Fact ID | Path ID |
|---|---|---|---|---|
| P055 → P072 | PT014 | PT014-R01 | `FACT-8E701C9916F372E5D84FD577B1DF2B72906B5BBAD8750BA6B7AA0E392C659D5A` | `PATH-6B91A59EC8F1B0C54F95FE8458C6143CF3B2E3CCAA8FE278E7D515AF9ECB78DB` |
| P056 → P072 | PT013 | PT013-R02 | `FACT-00CAC40DE0A778091F27620C30D22FF6DB2CE80A4EA7188B0D0915045A5CBA7B` | `PATH-0210E626FFB2574A7218BFAFC24AE8C0BD70E408E69837054BD10300D76F4E5C` |
| P055 → P089 | PT015 | PT015-R01 | `FACT-44135E07A525018438BF22D99758A84D84940BE7B2B10CC825C984D4E80E1E97` | `PATH-04D45683D0BB220C7D4069863105E6753A00A4EB60AB5036DBA8A5C6E49A2554` |
| P056 → P089 | PT026 | PT026-R02 | `FACT-D86581902DC9372F7243116C897959577882D3E5A8C7B81226CFB644E59F4739` | `PATH-991DF4D332D70E133FB790AD163FF8E2354AD2C6D67E8A21F2EF179006172790` |
| P055 → P191 | PT014 | PT014-R02 | `FACT-142524EB4EC9BDF0BFD3006C5E3AB93F6D8CBBF84A49132B06B5526EA95D93C8` | `PATH-EFF8AA3FCE6F66D269DE9CCDB1396E9E28319DCDEA9DC754ADBA64A0B6AF22E0` |
| P089 → P055 | PT015 | PT015-R02 | `FACT-46CEEF7261BFAAAF6DE5DBE5F794E6374D8033A26ACED43FBE38E3B7C12C8857` | `PATH-34064AC3B8F68ABB272D58B4A888A67C249CDD176D2D35B0FAD48F56785E6892` |
| P055 → P192 | PT013 | PT013-R03 | `FACT-97787A2E16D446C502513D13A9FCC489E0B8C9CB809DDAF3E893185EA905806D` | `PATH-103301A2F8526EA0BA9F405AACBE77A7D0A459BF9CFF59F8F124FE5B7AFF71AF` |

## Integritas data

SHA-256 master dihitung atas `json.dumps(data, sort_keys=True).encode()` dengan urutan daftar asli.

| Dataset | Sebelum | Sesudah |
|---|---|---|
| TERMS | 44 · `4dbd4ee9722fdd2935fb3645b39c48ef1d1cc503254a5d4751100d9373e29c9c` | 44 · `a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1` |
| RULES | 69 · `f9a8f9c26cf4e3298068b02d416c72c33f2031192dcfcb920075bec5aa110b37` | 71 · `518e1e6cf443078321c98ef7d0fb85b2d4f2a7d993c141048e519ec37303f9c9` |
| 40 term di luar cakupan | `32a216f252014063ae18bedaeff5b97187f2e80a4906603cd96efc2a1eaa0c8e` | identik |
| 62 rule di luar cakupan | `14fd6473df54e32f911285b5757a6aecdf011b6815de521320be05a425b549df` | identik |

Dua pembacaan terurut sebelum dan sesudah perubahan mencakup properti **244 Person** dan **363 relasi antar-Person** beserta ID endpoint, tipe dan properti relasinya. Kedua snapshot menghasilkan SHA-256 `13598788abbe0e526ee937f21f39627ff6536d71d8fd51d63244a592ad84e35b`. Semua kueri ke Neo4j menggunakan akses baca. Tidak ada migrasi.

## Berkas yang berubah

| Berkas | Perubahan |
|---|---|
| [tuturin_rule_engine.py](../tuturin_rule_engine.py) | Deskripsi term, kondisi rule, dua ID baru, riwayat R03, pemeriksaan jalur dan evidence pada evaluator. |
| [domain/ito.py](../domain/ito.py) | Pemeriksaan struktur, endpoint, gender, dan saksi lintas jalur. |
| [analyzer/relationship_analyzer.py](../analyzer/relationship_analyzer.py) | Pengikatan bukti orang tua dan pasangan ke jalur sumber. |
| [engine/relationship_code_mapper.py](../engine/relationship_code_mapper.py) | Pemetaan cabang maternal Ito menurut gender ego dan target. |
| [engine/inference_engine.py](../engine/inference_engine.py) | Penerusan ID suami dan jalur pendukung untuk anak Amangboru. |
| [tests/test_pt013.py](../tests/test_pt013.py) | Ekspektasi cabang silang dan regresi pengaktifan terbatas R03. |
| [tests/test_iteration4_contract.py](../tests/test_iteration4_contract.py) | Saksi jalur dalam tes ketercapaian aturan aktif. |
| [tests/test_cross_cousin_contract.py](../tests/test_cross_cousin_contract.py) | Matriks positif dan negatif, integritas evidence dan masukan langsung. |
| [README.md](../README.md) | Kontrak operasional sapaan. |
| `docs/IMPLEMENTASI_PT013_PT014_PT015.md` | Hasil implementasi dan verifikasi. |

## Batas kesimpulan

Pengujian mengonfirmasi perilaku perangkat lunak pada kontrak yang disampaikan pengguna. Bukti orang tua bersandar pada makna sisi PARENT_OF dalam tarombo. Keakuratan historis tiap sisi tetap menjadi kewenangan pemilik data. Pengujian aktual memakai ID, sehingga tidak menilai pengenalan nama oleh Qwen. Ketepatan budaya tidak disimpulkan dari jumlah tes yang lulus.
