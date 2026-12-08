# Audit integrasi PT013 dengan Neo4j aktual

**24 November 2026 · TuturIn v4.0 · database `partuturan`**

**PT013 berhasil terintegrasi pada seluruh enam pola yang diuji.** Tiga pasangan aktual diuji dalam kedua arah. Kesepuluh fakta pendukung mengikat aturan, jalur biologis dan aktor yang sesuai. Enam pengujian kontrol tambahan juga PASS. Tidak ditemukan FAIL pada sampel. Gender tak diketahui berstatus NOT TESTABLE. Pada pasangan diagnostik terpisah, batas 200 hasil membuat kelengkapan retrieval INCONCLUSIVE. Seluruh 389 acceptance tests lulus.

## Koneksi, data, dan metode

Driver aplikasi berhasil membaca **244 node Person**, **326 PARENT_OF** dan **37 MARRIED_TO** antar-Person melalui `bolt://localhost:7687`. Server mengembalikan nama database `partuturan`. Percobaan di sandbox ditolak Windows (10013 pada IPv4 dan IPv6). Kueri yang sama berhasil dari host. Seluruh sesi audit, termasuk sesi resolver nama dan FamilyRetriever, dibuka dengan `default_access_mode=READ_ACCESS`. Operasi graf hanya menggunakan kueri pembacaan. Tidak ada perubahan konfigurasi.

Pemilihan pasangan memakai salinan baca-saja node dan sisi aktual. Untuk saudara, dicari satu orang tua bersama. Untuk sepupu, kedua orang tua harus memiliki satu orang tua bersama dengan kelima ID berbeda. Gender orang tua menentukan cabang. Kandidat campuran antartopologi disisihkan. Nama unik dan jumlah tetangga endpoint dipakai untuk memilih sampel. Setiap arah memakai pertanyaan tersendiri berbentuk **“Apa hubungan [nama ego] dengan [nama target]?”**. Status percakapan dan inferensi dicatat terpisah. Untuk menilai hasil percakapan, kedua ID hasil resolusi harus sama persis dengan pasangan rencana.

Komponen yang dijalankan adalah QuestionParser dengan Ollama, EntityResolver, ConversationPipeline, InferencePipeline, FamilyRetriever, RelationshipAnalyzer, BirthOrderAnalyzer, RelationshipCodeMapper, InferenceEngine, master RuleEvaluator dan ResponseGenerator. Pemeriksaan ulang `ito_path_evidence` pada fakta analyzer mencocokkan proof dengan evidence aturan, ID fakta dan ID jalur dari retrieval yang sama. Fungsi ini memeriksa orientasi sisi, gender, ID unik, endpoint, serta urutan UP–DOWN atau UP–UP–DOWN–DOWN. Sisi melalui pasangan tidak memenuhi pemeriksaan ini. [Audit awal](AUDIT_PT013_ITO.md) · [Laporan implementasi](IMPLEMENTASI_PT013_ITO.md) · [Validator jalur](../domain/ito.py)

## Individu sampel

| ID | Nama pada graf | Gender | Marga |
|---|---|---|---|
| P059 | Maikel Koul Cennetin | Laki-laki | Lumbantoruan |
| P057 | Yaleva Florentina Guiseppina | Perempuan | Lumbantoruan |
| P060 | Kirana Wiyata Putri | Perempuan | Lumbantoruan |
| P055 | Surya Bakti Misael | Laki-laki | Lumbantoruan |
| P080 | Chyntia | Perempuan | Hutagalung |
| P089 | Corine | Perempuan | Sianturi |
| P006 | Hutagurgur | Laki-laki | Lumbantoruan |
| P403 | Sanggam | Laki-laki | Purba |
| P417 | Nai Sanggam | Perempuan | Nababan |

## Enam pola dan kontrol aktual

Kolom *jalur / pasangan / fakta* menghitung seluruh jalur yang dikembalikan, jalur yang mengandung MARRIED_TO, dan fakta terklasifikasi analyzer. Kolom *bukti Ito* menghitung fakta yang lolos validator. Untuk kontrol negatif, PASS berarti PT013 absen dari pilihan, kandidat dan evidence. Istilah pengganti tidak dinilai.

| Kasus | Ego → target | Percakapan | Inferensi | Term terpilih · rule Ito | Jalur / pasangan / fakta | Bukti Ito | Audit |
|---|---|---|---|---|---:|---:|---|
| Saudara satu orang tua | P059 → P057 | COMPLETED | MATCH_FOUND | PT013 · PT013-R01 | 1 / 0 / 1 | 1 | PASS |
| Saudara satu orang tua | P057 → P059 | COMPLETED | MATCH_FOUND | PT013 · PT013-R02 | 1 / 0 / 1 | 1 | PASS |
| Anak dua saudara laki-laki | P059 → P060 | COMPLETED | MATCH_FOUND | PT013 · PT013-R01 | 8 / 2 / 2 | 2 | PASS |
| Anak dua saudara laki-laki | P060 → P059 | COMPLETED | MATCH_FOUND | PT013 · PT013-R02 | 8 / 2 / 2 | 2 | PASS |
| Anak dua saudara perempuan | P055 → P080 | COMPLETED | MATCH_FOUND | PT013 · PT013-R01 | 182 / 80 / 4 | 2 | PASS |
| Anak dua saudara perempuan | P080 → P055 | COMPLETED | MATCH_FOUND | PT013 · PT013-R02 | 182 / 80 / 4 | 2 | PASS |
| Anak saudara laki-laki ibu | P055 → P089 | COMPLETED | MATCH_FOUND | PT015 · — | 158 / 74 / 4 | 0 | PASS |
| Anak saudara perempuan ayah | P089 → P055 | COMPLETED | MATCH_FOUND | PT014 · — | 158 / 74 / 4 | 0 | PASS |
| Semarga di luar kedalaman | P006 → P057 | NO_GRAPH_FACTS | NO_GRAPH_FACTS | — · — | 0 / 0 / 0 | 0 | PASS |
| Semarga di luar kedalaman | P057 → P006 | NO_GRAPH_FACTS | NO_GRAPH_FACTS | — · — | 0 / 0 / 0 | 0 | PASS |
| Pasangan, silsilah orang tua tidak lengkap | P403 → P417 | COMPLETED | INCOMPLETE | — · — | 1 / 1 / 0 | 0 | PASS |
| Pasangan, silsilah orang tua tidak lengkap | P417 → P403 | COMPLETED | INCOMPLETE | — · — | 1 / 1 / 0 | 0 | PASS |
| Gender tidak diketahui | — | — | — | — | — | — | **NOT TESTABLE** |

Seluruh 244 individu memiliki gender yang dapat dinormalisasi. Pada kontrol P403/P417, P417 tidak memiliki sisi orang tua masuk yang tercatat. Pasangan tersebut dapat menguji hubungan melalui perkawinan dengan silsilah tidak lengkap.

## Evidence jalur aktual

Setiap baris positif memuat seluruh ID perantara dalam urutan traversal. Untuk SIBLING, node tengah adalah orang tua bersama. Untuk PARENT_SIBLING_CHILD, ketiga perantara berturut-turut ialah orang tua ego, leluhur bersama, dan saudara orang tua. ID panjang ditampilkan utuh agar dapat ditelusuri. Untuk kontrol, dicantumkan contoh jalur diagnostik, bukan evidence aturan Ito.

| Ego → target | Node berurutan | Traversal | Fakta analyzer | fact_id | path_id | Hasil validator / rule terikat |
|---|---|---|---|---|---|---|
| P059 → P057 | P059 → P053 → P057 | UP–DOWN | SIBLING | `FACT-474E39423385978BBB9561D684F2841FA0C99BE7609FD5CA730126319CA56137` | `PATH-4AE92B42BF1D954995F7B439DFC0E7C9465A55A41A647A98F5044D39B4F3DB37` | valid · PT013-R01 |
| P057 → P059 | P057 → P053 → P059 | UP–DOWN | SIBLING | `FACT-F0BE984746FC38EEEA5A5D5579BDA8561F1D6B768B8680D641C19DB0AAB90034` | `PATH-EB451014719220474B62790C9F94DA67E4505E4154B643E726A582E009015BA2` | valid · PT013-R02 |
| P059 → P060 | P059 → P053 → P064 → P054 → P060 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-F0467D7EC7C1CCFCE24831F37ED47FCD1D86506AA3EC9C1183272A14C4265F1A` | `PATH-530E15A9CCA90468E90A5C3206F3D4503B404638E880D9D859C1EF76AD30F151` | valid · PT013-R01 |
| P059 → P060 | P059 → P053 → P047 → P054 → P060 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-1E94313ACBAD604C538472567BC3E3BA161E32D6C6F59CCAFECDF835B5AF6755` | `PATH-C5F366FA373663902D061BFEFAF2D5921F238E1CA13F1275BC06BCF36D8B46AB` | valid · PT013-R01 |
| P060 → P059 | P060 → P054 → P047 → P053 → P059 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-168C9F8F6F1DD4940BA5E25A03E3F636304269A9315D1C1AEF85F38E7FAF7DF3` | `PATH-2E26DD49D08E6D55CA7624DD058806148FC840B8E526683765DBB03DE9EFEC7F` | valid · PT013-R02 |
| P060 → P059 | P060 → P054 → P064 → P053 → P059 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-E27C886B3BEECDD8BC3D59656F3F911B4C224C08C800556F0B4A9330DA50A1E7` | `PATH-EA3C5DA3104B12CC2102A1469C9A1A513053CF9B38817D096CEF8E77364EAF21` | valid · PT013-R02 |
| P055 → P080 | P055 → P064 → P062 → P066 → P080 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-C94F7B6EA0A3C059725877BFC94DB7299C4FE18100DD65B1D7C12F29C051DCBF` | `PATH-2FA1B60760EC4D7333A40B3E1866F078885F8E7FBA989CDD48C16326E8B91F95` | valid · PT013-R01 |
| P055 → P080 | P055 → P064 → P061 → P066 → P080 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-813E4CC953A45E0C7F0755D48BC8EE2BEC400AD4BDC27A3EBFB98284259DF7B8` | `PATH-ED88C155F0B74E15AA3C9198FED1B6A0D1B3B44250D667927BAF287078F14D47` | valid · PT013-R01 |
| P080 → P055 | P080 → P066 → P062 → P064 → P055 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-B8CAEB5D86E050186624F5BA9B8C744C21F825C887F71FBCFCFF5F7343E286AB` | `PATH-8802946992339BAF73537383BAF9D0FAF66B36AF218059B27E5153520B4FA9F3` | valid · PT013-R02 |
| P080 → P055 | P080 → P066 → P061 → P064 → P055 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-CF3173C42083EFEF8B2939A32EBF79CB12FD0C3E13495C23EF759103F8ABD84F` | `PATH-C73F69EA9A86F7F7CB6AD8D8C806C40707E89DF9ECFDED9449BBF951B6F78BA5` | valid · PT013-R02 |
| P055 → P089 | P055 → P064 → P061 → P068 → P089 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-44135E07A525018438BF22D99758A84D84940BE7B2B10CC825C984D4E80E1E97` | `PATH-04D45683D0BB220C7D4069863105E6753A00A4EB60AB5036DBA8A5C6E49A2554` | tidak memenuhi PT013 |
| P055 → P089 | P055 → P064 → P062 → P068 → P089 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-42C48498101498389516DC71740BA94D9D6EE156431AEDD3AD5875652FD2E386` | `PATH-4646925D27B6BABEB79E656E2D67AEC38B150E1BFBC151495CD819E02C078F44` | tidak memenuhi PT013 |
| P089 → P055 | P089 → P068 → P061 → P064 → P055 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-46CEEF7261BFAAAF6DE5DBE5F794E6374D8033A26ACED43FBE38E3B7C12C8857` | `PATH-34064AC3B8F68ABB272D58B4A888A67C249CDD176D2D35B0FAD48F56785E6892` | tidak memenuhi PT013 |
| P089 → P055 | P089 → P068 → P062 → P064 → P055 | UP–UP–DOWN–DOWN | PARENT_SIBLING_CHILD | `FACT-7366924E4581D9756D81CEABC193503A2B082A694A0AFFD2EDF549C6AF96E327` | `PATH-B0F90E40D8979FAA7E37AF2F0FAD734F3D3C35F6D36A8B6FA67DF7366832252D` | tidak memenuhi PT013 |
| P006 → P057 | — | — | tidak ada fakta | — | — | NO_PATH_FOUND |
| P057 → P006 | — | — | tidak ada fakta | — | — | NO_PATH_FOUND |
| P403 → P417 | P403 → P417 | SPOUSE | unclassified | `FACT-B0220AB5971A102F4DF4ABBA0C81D90586C3C44B6A00FC3E4656F7AD1D2A73B7` | `PATH-B9992F00653D407CA309CA07FDD2161696D65288BAE7D955822996CF496F8DC3` | tidak ada fakta analyzer yang sesuai |
| P417 → P403 | P417 → P403 | SPOUSE | unclassified | `FACT-D8259192CC95F1D0D2FD6057AD7A9FD53028664C6B0E7FD5D7A4898ED1A4A414` | `PATH-8564AE2823B06861FACDDBC274E004FB95FE656CBEF7938209061CB7362B724F` | tidak ada fakta analyzer yang sesuai |

## Interpretasi kontrol dan batas traversal

- Untuk P055 → P089, rule yang muncul adalah PT015-R01. Pada arah P089 → P055 muncul PT014-R02. Keduanya dicatat sebagai keluaran teknis. Tidak ada kandidat atau evidence PT013 pada kedua arah.
- Untuk P006 ↔ P057, kedua endpoint bermarga Lumbantoruan. Pencarian lintasan terpendek pada salinan seluruh sisi antar-Person (dua tipe, dua arah) membutuhkan **18 sisi**. Retriever dibatasi 8. Kedua pertanyaan menghasilkan NO_GRAPH_FACTS tanpa kandidat. Status PASS hanya menyatakan bahwa kesamaan marga tidak mengaktifkan Ito. Hubungan di luar jangkauan retriever tidak diputuskan.
- Untuk P403 ↔ P417, satu-satunya jalur yang dikembalikan adalah MARRIED_TO. Analyzer tidak menghasilkan fakta biologis terklasifikasi. Kedua arah berakhir INCOMPLETE dan PT013 tidak muncul. Pengujian ini terpisah dari kontrol gender tak diketahui.
- FamilyRetriever mencari jalur sederhana sepanjang 1–8 sisi, mengurutkan menurut panjangnya, lalu meminta 201 baris untuk mendeteksi batas 200. Kedua belas pengujian utama memiliki `truncated=False`. Flag tersebut hanya mengukur batas jumlah hasil **dalam kedalaman pencarian**. Enumerasi independen pada salinan graf menemukan 78 jalur sederhana sepanjang 9 sisi untuk P055/P080 dan 62 untuk P055/P089. Semua berada di luar kedalaman aplikasi. Bukti langsung yang diperlukan PT013 sepanjang 2 atau 4 sisi ditemukan pada setiap sampel positif.
- Kontrol batas pada **P045 → P061** dan **P061 → P045** masing-masing menghasilkan `RESULT_LIMIT_EXCEEDED`, `truncated=True`, dan 200 fakta yang dikembalikan oleh FamilyRetriever. Enumerasi independen menemukan 256 jalur sederhana sepanjang 1–8 sisi untuk pasangan tersebut. **PASS untuk deteksi batas, INCONCLUSIVE untuk kelengkapan evidence**. Ini pengujian retriever tersendiri. Audit tidak mengambil keputusan PT013 dari hasil parsial atau mengubah batas.

## Perbandingan dan kesiapan

| Jenis pemeriksaan | Hasil | Cakupan |
|---|---|---|
| Matriks sintetis implementasi | 96/96 kasus sah menghasilkan PT013, 0/66 kontrol menghasilkan PT013 | 162 probe, mencakup variasi usia, marga, bukti hilang dan panggilan langsung |
| Pertanyaan aktual positif | 6/6 PASS, tiga pasangan dalam dua arah | Saudara dengan satu orang tua tercatat, anak dua saudara laki-laki, anak dua saudara perempuan dengan marga endpoint berbeda |
| Pertanyaan aktual kontrol | 6/6 PASS | Dua arah untuk cabang silang, semarga di luar jangkauan, dan pasangan tanpa jalur darah pendukung |
| Gender tak diketahui | NOT TESTABLE | Tidak ada node Person dengan gender tak diketahui pada data yang dibaca |
| Suite pasca-audit | **389 passed, 0 failed, 0 skipped, 0 error** (2,68 detik) | Sama dengan baseline 389. Matriks 162 termasuk dalam 389 |

Perintah acceptance dari akar proyek adalah `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. Hanya laporan ini yang dibuat. Sidik SHA-256 berkas Python proyek dan tes di luar venv sama pada dua pemeriksaan (`a20a6f0f054214cb806ae17a66115c387b8a3faff8a8302fcd3368dcc0509919`). Hash TERMS `4dbd4ee9722fdd2935fb3645b39c48ef1d1cc503254a5d4751100d9373e29c9c` dan RULES `f9a8f9c26cf4e3298068b02d416c72c33f2031192dcfcb920075bec5aa110b37` sama dengan laporan implementasi. Status validasi tercakup dalam hash tersebut. Snapshot awal dan akhir atas properti Person dan seluruh sisi antar-Person beserta propertinya juga identik (`13598788abbe0e526ee937f21f39627ff6536d71d8fd51d63244a592ad84e35b`).

**Layak dilanjutkan ke validasi pemilik domain** untuk enam pola yang diuji. Kesiapan ini didasarkan pada hasil pertanyaan aktual dan keterlacakan evidence. Ketepatan historis sisi tarombo tetap perlu diperiksa pemilik data. Pasangan yang melampaui batas retrieval dan kasus gender tak diketahui tetap memiliki status terpisah sebagaimana di atas.

