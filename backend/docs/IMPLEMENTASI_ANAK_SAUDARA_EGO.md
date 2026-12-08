# Kontrak enam rule anak saudara ego

## Audit awal dan perubahan

Sebelum implementasi, keenam rule menghasilkan MATCH_FOUND pada evaluasi master langsung ketika hanya diberi ID, kode relasi, gender ego/target, dan jarak generasi 1. Tanpa path, fakta yang sama sekarang menghasilkan INCOMPLETE pada keenam rule.

RelationshipAnalyzer._classify_sibling_child sudah memeriksa pola UP → DOWN → DOWN. RelationshipCodeMapper._map_sibling_child menggunakan identitas/gender saudara serta gender target untuk memilih BROTHER_SON, BROTHER_DAUGHTER, SISTER_SON atau SISTER_DAUGHTER. Adapter InferenceEngine meneruskan path dan provenance. Tes graf sebelumnya memeriksa kecocokan positif keenam rule. Kekurangan utamanya ada di RuleEvaluator yang menerima fakta berlabel tanpa memverifikasi jalur tersebut.

| Rule | Istilah | Ego | Saudara | Anak saudara |
|---|---|---|---|---|
| PT038-R02 | Anak | L | L | L |
| PT022-R02 | Boru | L | L | P |
| PT023-R01 | Bere | L | P | L |
| PT030-R01 | Ibebere | L | P | P |
| PT039-R01 | Paraman | P | L | L |
| PT040-R01 | Maen | P | L | P |

## Kontrak evidence

Untuk ego E, orang tua bersama P, saudara S, dan target T, ketiga fakta yang diperlukan adalah P → E, P → S, dan S → T, seluruhnya bertipe PARENT_OF setelah normalisasi adapter. Satu ayah atau satu ibu bersama cukup. Jika dua jalur tersedia, masing-masing menyimpan sumbernya sendiri. Tidak ada pemeriksaan usia, birthOrder atau marga. Tidak ada tipe hubungan baru.

Setiap hit menyimpan sibling_child_path dengan ego_id, target_id, sibling_id, shared_parent_id, source_fact_id, path_id, node_ids, directions, edge_types, dan source_types. Pemeriksaan mengikat aktor, arah dan provenance sebelum menerima kecocokan. Proses memeriksa identitas jalur mentah sebelum arah sisi dinormalisasi, lalu memakai kembali classifier yang sama saat mengevaluasi master.

Jika jalur yang terverifikasi melewati perkawinan antara dua orang tua berbeda, jalur itu tidak mendukung rule. Evaluasi langsung membedakan DIFFERENT_PARENTS_ON_THIS_PATH dari MISSING_OR_INCONSISTENT_WITNESS. Kedua keadaan tidak menghasilkan istilah. Perbedaan orang tua pada satu jalur tidak membuktikan seluruh orang tua biologis berbeda pada semua jalur. Graf keluarga bersifat terbuka. Saat tidak ada fakta graf sama sekali, pipeline umum mempertahankan mekanisme NO_GRAPH_FACTS/UNVERIFIED_KINSHIP. Untuk fakta kandidat keenam rule dengan bukti orang tua yang hilang, statusnya INCOMPLETE.

## Pengujian

| Cakupan | Lulus | Gagal | Skipped |
|---|---:|---:|---:|
| Kontrak anak saudara dan enam tes positif pipeline sebelumnya | 74 | 0 | 0 |
| Regresi modul PT013, sepupu silang, senioritas, afinitas, kontrak iterasi 4, dan pipeline graf | 517 | 0 | 0 |
| Seluruh acceptance suite | **663** | **0** | **0** |

Kelompok tersebut saling tercakup. Pada seleksi pertama, filter pytest tidak memilih 174 tes lain. Suite penuh dijalankan dengan `.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider`. Tes mencakup keenam rule di kedua pintu masuk, ayah saja, ibu saja, dua jalur orang tua, data usia/urutan lahir bervariasi, gender keliru, orang tua berbeda, arah/tipe sisi rusak, identitas tertukar, sisi terakhir dari saudara lain, dan path/provenance tidak lengkap. Uji bawaan PT036/PT037 tetap memeriksa status unresolved dan disabled. Regresi PT041 mencakup jalur pasangan saudara laki-laki istri.

## Neo4j aktual

Driver berhasil mengakses database partuturan melalui sesi READ_ACCESS. Kandidat dipilih dengan MATCH/RETURN, lalu FamilyRetriever dan InferencePipeline dijalankan untuk setiap pasangan berikut. Semuanya menghasilkan MATCH_FOUND disertai rule_id yang diharapkan. Kolom jalur berurutan dari ego ke orang tua bersama, saudara ego, lalu target.

| Rule aktual | Jalur aktual | source_fact_id | path_id |
|---|---|---|---|
| PT022-R02 | P038 → P036 → P042 → P185 | `FACT-3D7EFBEF8F291A64F19EBD1FC7CDD995259EE012238DA68A535B4890BD1B04BA` | `PATH-73CD23E47243C3A5841FAFC0DA93714BE991B1CF80D7D6B31C82CFCCCFA9B65A` |
| PT023-R01 | P045 → P042 → P187 → P191 | `FACT-18B171711FC9F6E30C539B50567C698550A365B9140AC3898D817DF2CAF23A32` | `PATH-6147852BB0022D49E7641580D79EFB2108080C6449B8E901D364C3B4AD998662` |
| PT030-R01 | P045 → P042 → P187 → P192 | `FACT-8DDDACE9620DC8E3C8EE556197497E31724B05A124BDD2D9ED8E27064F0FCEFA` | `PATH-48BA35F3BD64E6390B6AFFDB5D683DD16F316059BCC680F93645A7F543FAC383` |
| PT038-R02 | P002 → P001 → P003 → P006 | `FACT-7FFABB373A2216F7E9C1EDCD1E6CB4EACA5E56D6CEA34EBD5B82BFB362E90428` | `PATH-49547A8634CBA3335967C6F1FB0A5DAB664C2473DA197FA60E93112DE7C8FF35` |
| PT039-R01 | P056 → P064 → P053 → P059 | `FACT-C3A9746BD7F0A1F5630D9D019782C81FF0B098CBF4D18B983923CF5EB48DC8D4` | `PATH-507AB5142633A42119D7AA40F38401F3C86CF27E3921445F6BE6AD4D61C8E617` |
| PT040-R01 | P056 → P064 → P053 → P057 | `FACT-5AE3864EC3014A1C0D552E706F17CCAA867112ADCF174C4383528608D4DAAF65` | `PATH-6D0F14198BD789E871592AB577B0BDCD152FBE4E980CAAC193F40BA9CEF0E239` |

Verifikasi aktual terbatas pada satu pasangan positif per rule. Kasus negatif serta perubahan usia diuji pada graf sintetis di memori. Tidak ada operasi tulis atau migrasi Neo4j.

## Integritas dan berkas

SHA-256 dihitung atas `json.dumps(data, sort_keys=True).encode()` pada objek aktif. Nilai sebelum dan sesudah identik.

| Data | Jumlah sebelum → sesudah | SHA-256 sebelum dan sesudah |
|---|---|---|
| TERMS | 44 → 44 | a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1 |
| RULES | 77 → 77 | 5a2cd3a391da71d368381963f684d36f5a525d40575d2b2bd9525df2451fd8d1 |

| Berkas | Perubahan |
|---|---|
| analyzer/relationship_analyzer.py | Memeriksa konsistensi identitas dan arah mentah, serta membedakan jalur orang tua berbeda. |
| domain/sibling_child.py | Validator evidence bersama untuk enam ID rule. |
| tuturin_rule_engine.py | Menggunakan validator pada enam rule, serta melengkapi path di contoh uji perspektif Anak/Paraman. |
| tests/test_sibling_child_contract.py | Matriks dan kasus negatif untuk pipeline dan master langsung. |
| tests/test_iteration4_contract.py | Melengkapi fakta uji keterjangkauan dan pemetaan dengan jalur pendukung. |
| docs/IMPLEMENTASI_ANAK_SAUDARA_EGO.md | Laporan implementasi dan verifikasi ini. |
