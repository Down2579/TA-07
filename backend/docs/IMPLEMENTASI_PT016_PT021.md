# Implementasi PT016–PT021 pada TuturIn v4.0

## Kondisi awal dan keputusan implementasi

Master Data memuat 18 aturan dalam lingkup ini. R01 menangani saudara, R02 menangani anak saudara laki-laki ayah, dan R03 menangani anak saudara perempuan ibu. PT016 dan PT017 memuat klasifikasi umum Angkang dan Anggi. PT018 sampai PT021 membedakan gender. Seluruh 18 rule aktif, berprioritas 100, berstatus CONFIRMED dan memiliki unresolved=False. Dasar budaya perubahan ini adalah kontrak pengguna.

RelationshipAnalyzer sudah membedakan jalur biologis dari jalur melalui pasangan saudara orang tua. BirthOrderAnalyzer membandingkan saudara, sedangkan RelationshipAnalyzer membandingkan urutan orang tua ego dengan saudara orang tua pada sisi PARENT_OF dari ayah bersama. Jalur lima langkah yang berakhir pada pasangan **anak** saudara orang tua belum memiliki klasifikasi. Evaluasi master langsung juga dapat meloloskan label seperti OLDER_BROTHER tanpa jalur atau pasangan nilai birthOrder.

## Perilaku hasil

| Target | Dasar senioritas | Lebih tua | Lebih muda |
|---|---|---|---|
| Saudara laki-laki ego laki-laki | Target terhadap ego | Angkang Baoa, PT020-R01 | Anggi Baoa, PT021-R01 |
| Saudara perempuan ego perempuan | Target terhadap ego | Angkang Boru, PT018-R01 | Anggi Boru, PT019-R01 |
| Anak laki-laki paman dari pihak ayah atau bibi dari pihak ibu, ego laki-laki | Saudara orang tua terhadap orang tua ego | Angkang Baoa, PT020-R02/R03 | Anggi Baoa, PT021-R02/R03 |
| Anak perempuan pada dua jalur tersebut, ego perempuan | Perbandingan orang tua yang sama | Angkang Boru, PT018-R02/R03 | Anggi Boru, PT019-R02/R03 |
| Istri sepupu laki-laki pada dua jalur tersebut, ego laki-laki | Perbandingan orang tua yang sama | Angkang Boru, PT018-R04 | Anggi Boru, PT019-R04 |
| Suami sepupu perempuan pada dua jalur tersebut, ego perempuan | Perbandingan orang tua yang sama | Angkang Baoa, PT020-R04 | Anggi Baoa, PT021-R04 |

R02 dan R03 pada tabel masing-masing menunjukkan jalur paternal dan maternal. Analyzer memeriksa arah sisi dan identitas aktor. Untuk sepupu, ayah ego harus bersaudara dengan laki-laki atau ibu ego harus bersaudara dengan perempuan. Untuk pasangan, ujung jalur harus tersambung ke sepupu melalui MARRIED_TO. Mapper memisahkan kode istri dan suami sepupu. RuleEvaluator memverifikasi jalur, gender dan dua nilai birthOrder sebelum menerima kecocokan, termasuk pada PT016/PT017 generik. Evidence mencatat source_fact_id, path_id, node_ids, tipe sisi asli, ayah bersama, identitas yang dibandingkan, dan kedua urutan. Angka lebih kecil menunjukkan lebih tua. Urutan anak sepupu maupun umur pasangannya tidak menentukan hasil.

## File yang diubah

| File | Perubahan |
|---|---|
| analyzer/relationship_analyzer.py | Klasifikasi jalur UP, UP, DOWN, DOWN, SPOUSE dan penerusan analisis urutan saudara orang tua. |
| domain/seniority.py | Pemeriksaan bersama jalur, gender, asal fakta, dan perbandingan urutan untuk keenam istilah. |
| engine/relationship_code_mapper.py | Pemetaan jalur perkawinan yang terverifikasi ke kode istri atau suami sepupu paralel. |
| engine/inference_engine.py | Registrasi kedua kode dalam kelompok sepupu segenerasi. |
| tuturin_rule_engine.py | Empat definisi R04, pemeriksaan evidence pada RuleEvaluator dan bukti graf dalam dua contoh pengujian bawaan. |
| tests/test_iteration4_contract.py | Melengkapi fakta uji keterjangkauan aturan dengan jalur dan urutan yang dapat diverifikasi. |
| tests/test_seniority_contract.py | Matriks keluarga, penelusuran evidence dan pengujian penolakan. |
| docs/IMPLEMENTASI_PT016_PT021.md | Laporan ini. |

## Pengujian sintetis

- 35 uji kontrak lulus. Dua puluh kasus positif mencakup saudara, kedua garis sepupu dan pasangan, kedua gender ego serta kedua arah senioritas. Nilai urutan anak pada cabang sepupu sengaja berlawanan dengan senioritas orang tuanya.
- Tujuh kasus pipeline menghasilkan INCOMPLETE karena urutan hilang, sama, tidak valid, gender target atau sepupu tidak diketahui, atau karena jalur pasangan melewati Tulang/Namboru. Delapan kasus evaluasi langsung menolak bukti tidak lengkap atau saling bertentangan, termasuk perkawinan, sisi biologis, gender, asal fakta dan identitas jalur.
- Regresi tests/test_pt013.py dan tests/test_cross_cousin_contract.py mencakup Ito, Lae, Pariban dan Eda. **217 lulus**.
- Seluruh suite terkonfigurasi dijalankan dengan python -B -m pytest -q -p no:cacheprovider. **533 lulus, 0 gagal**. Total tersebut mencakup 35 uji khusus dan 8 variasi keterjangkauan empat rule baru pada dua sumber.

## Verifikasi Neo4j aktual

Driver mengakses database partuturan melalui sesi READ_ACCESS. Pemilihan sampel menggunakan MATCH dan RETURN, lalu menjalankan FamilyRetriever dan InferencePipeline aktual. Kedalaman penelusuran aplikasi 8. Tidak ada operasi tulis.

| Ego → target | Hasil utama | Jalur dalam urutan traversal | Perbandingan yang mendukung |
|---|---|---|---|
| P002 → P003 | MATCH_FOUND, Anggi Baoa, PT021-R01 | P002 → P001 → P003 | P002 (1) dan P003 (2) dari P001 |
| P006 → P101 | MATCH_FOUND, Anggi Baoa, PT021-R02 | P006 → P003 → P001 → P004 → P101 | P003 (2) dan P004 (3) dari P001 |
| P056 → P085 | MATCH_FOUND, Anggi Baoa, PT021-R04 | P056 → P064 → P061 → P067 → P086 → P085 | P064 (2) dan P067 (5) dari P061. Sisi terakhir MARRIED_TO antara P086 dan P085. |

| Rule | source_fact_id | path_id |
|---|---|---|
| PT021-R01 | FACT-2CA837E4A34832BF43531AE43C8E5BB95CD3883342EA9F143E22682AF1368F39 | PATH-EE51C911ED10DA4AC0F920DDA1C78C3F899BDD5350586CC038DF73C0FD59E483 |
| PT021-R02 | FACT-0F5B091230008D7E88286F69ACF439D440B6A94E92234CCF18906B8A1DF64847 | PATH-B9B6DA267C9F5BA189954DBCF1E38FD7C76CE3302353723F3790045D030995B6 |
| PT021-R04 | FACT-938E2ADE70CAB23FCA8AD06D5F5A1A52D58C463D00B9260072987E22D38B9AAE | PATH-0D778770BD02A6F2BCC51C5CB1AFCA279F8BC584BCAF048304249A1513A78869 |

Untuk P053 → P175, P054 → P175 dan P055 → P175, FamilyRetriever mengembalikan RESULT_LIMIT_EXCEEDED. Jumlah jalur melebihi batas 200. Pipeline melaporkan PIPELINE_FAILED pada FAMILY_RETRIEVAL sebelum evaluasi aturan. Ketiganya belum memiliki keputusan inferensi.

## Integritas Master Data dan batas verifikasi

SHA-256 dihitung atas json.dumps(data, sort_keys=True).encode() dengan urutan daftar asli.

| Data | Sebelum | Sesudah |
|---|---|---|
| TERMS | 44 · a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 | 44 · a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 |
| RULES | 71 · b99f2aa234bdbacda90bfc776efa17efa2f3d67833726b0b67106a90aa810cfd | 75 · 66345465dec375440ded44cbb5cd568425ab991efe708be40202175512e0b279 |
| 53 rule di luar PT016–PT021 | b2348bf376aa1f5175779caee75eabe286894dc894c10917082f5f418ced1303 | b2348bf376aa1f5175779caee75eabe286894dc894c10917082f5f418ced1303 |

Keempat rule R04 mengikuti metadata aktif dan prioritas keluarga aturan yang ada. Seluruh ID dan definisi rule lama dipertahankan. Tidak ada perubahan database, migrasi, atau pengaktifan ulang aturan.

Matriks budaya lengkap diverifikasi dengan graf sintetis. Sampel aktual membuktikan tiga jalur PT021 di atas. Kebijakan proyek untuk birthOrder membutuhkan dua nilai valid pada sisi biologis dari ayah bersama. Jalur yang hanya mendokumentasikan ibu bersama dapat membuktikan kekerabatan tetapi belum membuktikan senioritas menurut mekanisme ini.
