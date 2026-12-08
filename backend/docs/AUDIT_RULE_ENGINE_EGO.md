# Audit Rule Engine TuturIn v4.0 dari satu ego aktual

Database **partuturan** · 23 November 2026 · Ego utama **P045, Ompu Andri**

## 1. Tujuan audit

Memeriksa apakah pencarian dari satu individu menghasilkan target, istilah, dan bukti untuk setiap aturan master. Dari 241 target terhubung, **tidak satu pun menghasilkan istilah final**. Ada 22 aturan yang menerima sedikitnya satu fakta berkode relevan; seluruh evaluasi relevan tersebut berhenti pada kelayakan sumber.

## 2. Metodologi

Seluruh 244 Person dan 363 sisi PARENT_OF/MARRIED_TO dibaca dengan driver aplikasi melalui sesi READ_ACCESS. Penelusuran komponen tanpa batas kedalaman menghasilkan 241 individu lain dalam komponen ego dan dua individu di luar komponen. InferencePipeline.run dipanggil terpisah untuk setiap target, termasuk yang berjarak lebih dari delapan sisi. Parameter aplikasi dipertahankan. Pemeriksaan ini dimulai dari ID, tanpa parser nama atau Qwen.

Jejak evaluasi dicatat pada setiap pemanggilan RuleEvaluator.evaluate_rule dengan meneruskan fakta dan aturan ke implementasi asli. Kode relasi dipakai untuk mengidentifikasi evaluasi yang relevan; keberhasilan mensyaratkan hit dari rule_id yang sama, istilah sesuai TERMS, dan sambungan evidence.fact_id → fakta adaptasi → source_fact_id → fakta retrieval → path_id. Kandidat dan istilah final dibedakan. Tidak ada putusan audit yang menggantikan putusan mesin.

Pemeriksaan struktural terpisah menelusuri sisi aktual untuk menemukan pola yang mungkin gugur sebelum evaluator. Notasi U = UP ke orang tua, D = DOWN ke anak, S = SPOUSE. Sufiks m/f membatasi gender node yang dicapai. Contoh UmUDm berarti naik ke ayah, naik ke orang tuanya, lalu turun ke saudara laki-laki ayah. Jalur harus sederhana. Pemeriksaan menyaring gender target dan membandingkan birthOrder saudara bila ayah bersama diketahui. Usia cabang kerabat yang lebih jauh dinilai dari hasil analyzer/mapper bila tersedia. Templat adalah alat pencarian calon. Untuk kode berbasis marga ibu, calon dari atribut dilaporkan terpisah.

Urutan klasifikasi mempertimbangkan evidence positif, status master, syarat gender ego, evaluasi berkode relevan, dan calon struktural. Kategori D terbatas pada templat serta data graf yang diperiksa. G menandai pertanyaan interpretasi yang berpengaruh pada klasifikasi. Alasan sumber dapat muncul sebelum evaluator memeriksa syarat lain; atribut fakta tercantum tanpa mengklaim seluruh kondisi lolos.

## 3. Pemilihan ego

Kandidat dibandingkan menurut tujuh fitur keluarga, kelengkapan atribut, jumlah individu dalam batas delapan sisi, dan jumlah kerabat pada tujuh fitur. P045 dipilih dari individu dengan enam fitur dan 98 target terjangkau dalam batas aplikasi; jumlah kerabatnya pada fitur tersebut lebih besar daripada P047 dan P187. P053 memiliki perluasan maternal tetapi tidak memiliki pasangan tercatat. P207 adalah satu-satunya individu dengan label marga persis di domain master dan hanya terhubung ke satu target. Memprioritaskan variasi struktur menghasilkan ego di luar label sumber yang diterima saat ini.

| ID | Gender | Marga | Ayah / ibu / pasangan / saudara / anak / perluasan ayah / ibu | Target ≤8 |
|---|---|---|---|---|
| P207 | Laki-laki | Manurung | 0 / 0 / 1 / 0 / 0 / 0 / 0 | 1 |
| P045 | Laki-laki | Lumbantoruan | 1 / 1 / 1 / 12 / 7 / 7 / 0 | 98 |
| P047 | Laki-laki | Lumbantoruan | 1 / 1 / 1 / 12 / 4 / 7 / 0 | 98 |
| P187 | Perempuan | Lumbantoruan | 1 / 1 / 1 / 12 / 2 / 7 / 0 | 98 |
| P138 | Laki-laki | Nababan | 1 / 1 / 1 / 8 / 7 / 3 / 0 | 97 |
| P053 | Laki-laki | Lumbantoruan | 1 / 1 / 0 / 3 / 3 / 14 / 8 | 96 |
| P054 | Laki-laki | Lumbantoruan | 1 / 1 / 0 / 3 / 1 / 14 / 8 | 96 |



## 4. Profil dan kelengkapan data ego

**P045 · Ompu Andri · Laki-laki · marga Lumbantoruan · generasi 16.** Ayah P042, ibu P183, pasangan P167. P045 tercatat pada urutan lahir 3 dari ayah. Sisi ibu tersedia; perluasan melalui orang tua atau saudara ibu tidak ditemukan. Tidak ada normalisasi buatan dari Lumbantoruan ke Sihombing dalam audit.

## 5. Ringkasan seluruh aturan

| Ukuran | Jumlah | Makna |
|---|---|---|
| Istilah / aturan master | 44 / 69 | Semua baris diperiksa |
| Aktif / nonaktif / pending / unresolved | 67 / 2 / 0 / 2 | Dua unresolved juga nonaktif; semua validation_status tersimpan CONFIRMED |
| Rule ID aktif yang benar-benar dipanggil | 67 | Evaluator memeriksa setiap aturan aktif ketika ada fakta valid |
| Rule ID dengan fakta berkode relevan | 22 | Evaluator benar-benar mengembalikan hasil pada kode relevan |
| Eligible untuk MATCH pada fakta relevan | 0 | Seluruh jejak relevan mengembalikan SOURCE_NOT_ELIGIBLE |
| Aturan dengan target final / tanpa target final | 0 / 69 | 67 aktif tanpa target final; dua nonaktif |
| TARGET_NOT_FOUND | 36 | Khusus ketiadaan calon struktural; lebih sempit daripada tanpa target final |
| VALIDATION_REQUIRED | 3 | Klasifikasi utama berdasarkan temuan dari ego ini |



| Kategori | Jumlah aturan |
|---|---|
| A. MATCHED | 0 |
| B. PATTERN_FOUND_BUT_RULE_NOT_MATCHED | 4 |
| C. RULE_NOT_ELIGIBLE | 26 |
| D. TARGET_NOT_FOUND | 36 |
| E. DATA_INCOMPLETE | 0 |
| F. EVIDENCE_INCOMPLETE | 0 |
| G. VALIDATION_REQUIRED | 3 |



Status pasangan maju: INCOMPLETE=46, NO_GRAPH_FACTS=143, PIPELINE_FAILED=10, RULES_NOT_ELIGIBLE=42.

## 6. Hasil setiap rule_id

Kolom Target memuat calon atau target berfakta relevan. Nama istilah adalah referensi master. Huruf status mengacu ke legenda pada bagian 5. Kolom Evidence memberi alasan putusan; jejak penolakan yang memiliki fact_id dan path_id tersedia di bagian 7.

| rule_id | term_id | Ego | Target | Pola | Status | Istilah master | Evidence / syarat master |
|---|---|---|---|---|---|---|---|
| PT001-R01 | PT001 | P045 | P036 | UU · GRANDFATHER | C | Oppung Doli | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; lineage=['PATERNAL', 'MATERNAL']; generation_distance=2 |
| PT002-R01 | PT002 | P045 | — | UU · GRANDMOTHER | D | Oppung Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=['PATERNAL', 'MATERNAL']; generation_distance=2 |
| PT003-R01 | PT003 | P045 | — | UmUDf · PATERNAL_AUNT | D | Bou | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; marital_relation=NONE; generation_distance=1 |
| PT004-R01 | PT004 | P045 | — | UmUDfS · PATERNAL_AUNT_SPOUSE | D | Amangboru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=PATERNAL; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT005-R01 | PT005 | P045 | P038, P039, P040, P041 | UmUDm · OLDER_PATERNAL_UNCLE | C | Bapa Tua | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; lineage=PATERNAL; relative_age=OLDER; marital_relation=NONE; generation_distance=1 |
| PT005-R02 | PT005 | P045 | — | UfUDfS · OLDER_MATERNAL_AUNT_SPOUSE | D | Bapa Tua | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=MATERNAL; relative_age=OLDER; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT006-R01 | PT006 | P045 | P043, P044 | UmUDm · YOUNGER_PATERNAL_UNCLE | C | Bapa Uda | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; lineage=PATERNAL; relative_age=YOUNGER; marital_relation=NONE; generation_distance=1 |
| PT006-R02 | PT006 | P045 | — | UfUDfS · YOUNGER_MATERNAL_AUNT_SPOUSE | D | Bapa Uda | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=MATERNAL; relative_age=YOUNGER; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT007-R01 | PT007 | P045 | — | UmUDmS · OLDER_PATERNAL_UNCLE_SPOUSE | D | Inang Tua | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; relative_age=OLDER; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT007-R02 | PT007 | P045 | — | UfUDf · OLDER_MATERNAL_AUNT | D | Inang Tua | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=MATERNAL; relative_age=OLDER; marital_relation=NONE; generation_distance=1 |
| PT008-R01 | PT008 | P045 | — | UmUDmS · YOUNGER_PATERNAL_UNCLE_SPOUSE | D | Inang Uda | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; relative_age=YOUNGER; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT008-R02 | PT008 | P045 | — | UfUDf · YOUNGER_MATERNAL_AUNT | D | Inang Uda | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=MATERNAL; relative_age=YOUNGER; marital_relation=NONE; generation_distance=1 |
| PT009-R01 | PT009 | P045 | — | UfUDm · MATERNAL_UNCLE | D | Tulang | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=MATERNAL; marital_relation=NONE; generation_distance=1 |
| PT009-R02 | PT009 | P045 | P131, P132 | UfUDm · MATERNAL_CLAN_MALE | G | Tulang | Petunjuk marga ibu dan generasi; definisi sumber atau jalur penghubung perlu konfirmasi. Tidak ada hit. target_gender=MALE; lineage=MATERNAL; same_clan=True; generation_distance=1 |
| PT010-R01 | PT010 | P045 | — | UfUDmS · MATERNAL_UNCLE_SPOUSE | D | Nantulang | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=MATERNAL; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT011-R01 | PT011 | P045 | P042 | U · FATHER | C | Amang | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; lineage=PATERNAL; marital_relation=NONE; generation_distance=1 |
| PT012-R01 | PT012 | P045 | P183 | U · MOTHER | C | Inang | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=FEMALE; lineage=MATERNAL; marital_relation=NONE; generation_distance=1 |
| PT013-R01 | PT013 | P045 | P185, P186, P187, P188, P189 | UD · SAME_CLAN_OPPOSITE_GENDER | C | Ito | Evaluator menolak sumber pada semua fakta berkode relevan. ego_gender=MALE; target_gender=FEMALE; same_clan=True; generation_distance=0 |
| PT013-R02 | PT013 | P045 | P185, P186, P187, P188, P189 | UD · SAME_CLAN_OPPOSITE_GENDER | C | Ito | Gender ego tidak memenuhi syarat master. ego_gender=FEMALE; target_gender=MALE; same_clan=True; generation_distance=0 |
| PT013-R03 | PT013 | P045 | — | UmUDfD · PATERNAL_AUNT_DAUGHTER | D | Ito | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; same_clan=True; generation_distance=0 |
| PT014-R01 | PT014 | P045 | P133, P134 | UfUDmD · MATERNAL_CLAN_MALE_SON | G | Lae | Petunjuk marga ibu dan generasi; definisi sumber atau jalur penghubung perlu konfirmasi. Tidak ada hit. target_gender=MALE; lineage=MATERNAL; generation_distance=0 |
| PT014-R02 | PT014 | P045 | — | UmUDfSD · PATERNAL_AUNT_SPOUSE_SON | D | Lae | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=PATERNAL; generation_distance=0 |
| PT015-R01 | PT015 | P045 | — | UfUDmD · MATERNAL_CLAN_MALE_DAUGHTER | G | Pariban | Petunjuk marga ibu dan generasi; definisi sumber atau jalur penghubung perlu konfirmasi. Tidak ada hit. target_gender=FEMALE; lineage=MATERNAL; generation_distance=0 |
| PT016-R01 | PT016 | P045 | P185, P186 | UD · OLDER_SIBLING | B | Angkang | Pola struktural ada; kode aturan tidak teramati pada fakta yang sampai ke evaluator. target_gender=ANY; relative_age=OLDER; generation_distance=0 |
| PT016-R02 | PT016 | P045 | — | UmUDmD · OLDER_PATERNAL_UNCLE_CHILD | D | Angkang | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=ANY; lineage=PATERNAL; relative_age=OLDER; generation_distance=0 |
| PT016-R03 | PT016 | P045 | — | UfUDfD · OLDER_MATERNAL_AUNT_CHILD | D | Angkang | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=ANY; lineage=MATERNAL; relative_age=OLDER; generation_distance=0 |
| PT017-R01 | PT017 | P045 | P046, P047, P048, P049, P050, P051, P052, P187, P188, P189 | UD · YOUNGER_SIBLING | B | Anggi | Pola struktural ada; kode aturan tidak teramati pada fakta yang sampai ke evaluator. target_gender=ANY; relative_age=YOUNGER; generation_distance=0 |
| PT017-R02 | PT017 | P045 | — | UmUDmD · YOUNGER_PATERNAL_UNCLE_CHILD | D | Anggi | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=ANY; lineage=PATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT017-R03 | PT017 | P045 | — | UfUDfD · YOUNGER_MATERNAL_AUNT_CHILD | D | Anggi | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=ANY; lineage=MATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT018-R01 | PT018 | P045 | P185, P186 | UD · OLDER_SISTER | B | Angkang Boru | Pola struktural ada; kode aturan tidak teramati pada fakta yang sampai ke evaluator. target_gender=FEMALE; relative_age=OLDER; generation_distance=0 |
| PT018-R02 | PT018 | P045 | — | UmUDmD · OLDER_PATERNAL_UNCLE_DAUGHTER | D | Angkang Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; relative_age=OLDER; generation_distance=0 |
| PT018-R03 | PT018 | P045 | — | UfUDfD · OLDER_MATERNAL_AUNT_DAUGHTER | D | Angkang Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=MATERNAL; relative_age=OLDER; generation_distance=0 |
| PT019-R01 | PT019 | P045 | P187, P188, P189 | UD · YOUNGER_SISTER | B | Anggi Boru | Pola struktural ada; kode aturan tidak teramati pada fakta yang sampai ke evaluator. target_gender=FEMALE; relative_age=YOUNGER; generation_distance=0 |
| PT019-R02 | PT019 | P045 | — | UmUDmD · YOUNGER_PATERNAL_UNCLE_DAUGHTER | D | Anggi Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=PATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT019-R03 | PT019 | P045 | — | UfUDfD · YOUNGER_MATERNAL_AUNT_DAUGHTER | D | Anggi Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; lineage=MATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT020-R01 | PT020 | P045 | — | UD · OLDER_BROTHER | D | Angkang Baoa | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; relative_age=OLDER; generation_distance=0 |
| PT020-R02 | PT020 | P045 | — | UmUDmD · OLDER_PATERNAL_UNCLE_SON | D | Angkang Baoa | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=PATERNAL; relative_age=OLDER; generation_distance=0 |
| PT020-R03 | PT020 | P045 | — | UfUDfD · OLDER_MATERNAL_AUNT_SON | D | Angkang Baoa | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=MATERNAL; relative_age=OLDER; generation_distance=0 |
| PT021-R01 | PT021 | P045 | P046, P047, P048, P049, P050, P051, P052 | UD · YOUNGER_BROTHER | C | Anggi Baoa | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; relative_age=YOUNGER; generation_distance=0 |
| PT021-R02 | PT021 | P045 | — | UmUDmD · YOUNGER_PATERNAL_UNCLE_SON | D | Anggi Baoa | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=PATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT021-R03 | PT021 | P045 | — | UfUDfD · YOUNGER_MATERNAL_AUNT_SON | D | Anggi Baoa | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; lineage=MATERNAL; relative_age=YOUNGER; generation_distance=0 |
| PT022-R01 | PT022 | P045 | P170, P171, P173, P174 | D · DAUGHTER | C | Boru | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=FEMALE; generation_distance=1 |
| PT022-R02 | PT022 | P045 | P056 | UDmD · BROTHER_DAUGHTER | C | Boru | Evaluator menolak sumber pada semua fakta berkode relevan. ego_gender=MALE; target_gender=FEMALE; generation_distance=1 |
| PT023-R01 | PT023 | P045 | P191 | UDfD · SISTER_SON | C | Bere | Evaluator menolak sumber pada semua fakta berkode relevan. ego_gender=MALE; target_gender=MALE; generation_distance=1 |
| PT024-R01 | PT024 | P045 | — | SU · SPOUSE_FATHER | D | Simatua Doli | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT025-R01 | PT025 | P045 | — | SU · SPOUSE_MOTHER | D | Simatua Boru | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT026-R01 | PT026 | P045 | — | SmUDf · HUSBAND_SISTER | C | Eda | Gender ego tidak memenuhi syarat master. ego_gender=FEMALE; target_gender=FEMALE; marital_relation=BY_MARRIAGE; generation_distance=0 |
| PT027-R01 | PT027 | P045 | — | SfUDm · WIFE_BROTHER | D | Tunggane | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; relative_age=['OLDER', 'YOUNGER']; marital_relation=BY_MARRIAGE; generation_distance=0 |
| PT028-R01 | PT028 | P045 | — | SmUDfS · HUSBAND_SISTER_SPOUSE | C | Amang Bao | Gender ego tidak memenuhi syarat master. ego_gender=FEMALE; target_gender=MALE; marital_relation=BY_MARRIAGE; generation_distance=0 |
| PT029-R01 | PT029 | P045 | P175 | DmS · SON_WIFE | C | Parumaen | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=FEMALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT030-R01 | PT030 | P045 | P192 | UDfD · SISTER_DAUGHTER | C | Ibebere | Evaluator menolak sumber pada semua fakta berkode relevan. ego_gender=MALE; target_gender=FEMALE; generation_distance=1 |
| PT031-R01 | PT031 | P045 | P176, P177, P178, P180, P181, P182 | DD · GRANDCHILD | C | Pahompu | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=['MALE', 'FEMALE']; generation_distance=2 |
| PT032-R01 | PT032 | P045 | P176, P177, P178, P180, P181 | DD · GRANDSON | C | Pahompu Baoa | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; generation_distance=2 |
| PT033-R01 | PT033 | P045 | P182 | DD · GRANDDAUGHTER | C | Pahompu Boru | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=FEMALE; generation_distance=2 |
| PT034-R01 | PT034 | P045 | P036 | UmU · PATERNAL_GRANDPARENT | C | Opung Suhut | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=['MALE', 'FEMALE']; lineage=PATERNAL; generation_distance=2 |
| PT035-R01 | PT035 | P045 | — | UfU · MATERNAL_GRANDPARENT | D | Opung Bao | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=['MALE', 'FEMALE']; lineage=MATERNAL; generation_distance=2 |
| PT036-R01 | PT036 | P045 | — | UUUDf · GRANDPARENT_SISTER | C | Angkang Mangulak | enabled=False dan unresolved=True. ego_gender=FEMALE; target_gender=FEMALE; generation_distance=3 |
| PT037-R01 | PT037 | P045 | — | UUUDf · GRANDPARENT_SISTER | C | Ito Mangulak | enabled=False dan unresolved=True. ego_gender=MALE; target_gender=FEMALE; generation_distance=3 |
| PT038-R01 | PT038 | P045 | P168, P169, P172 | D · SON | C | Anak | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; generation_distance=1 |
| PT038-R02 | PT038 | P045 | P053, P054, P055 | UDmD · BROTHER_SON | C | Anak | Evaluator menolak sumber pada semua fakta berkode relevan. ego_gender=MALE; target_gender=MALE; generation_distance=1 |
| PT039-R01 | PT039 | P045 | P053, P054, P055 | UDmD · BROTHER_SON | C | Paraman | Gender ego tidak memenuhi syarat master. ego_gender=FEMALE; target_gender=MALE; generation_distance=1 |
| PT039-R02 | PT039 | P045 | — | SfUDmD · WIFE_BROTHER_SON | D | Paraman | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT040-R01 | PT040 | P045 | P056 | UDmD · BROTHER_DAUGHTER | C | Maen | Gender ego tidak memenuhi syarat master. ego_gender=FEMALE; target_gender=FEMALE; generation_distance=1 |
| PT040-R02 | PT040 | P045 | — | SfUDmD · WIFE_BROTHER_DAUGHTER | D | Maen | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT041-R01 | PT041 | P045 | — | SfUDmS · WIFE_BROTHER_SPOUSE | D | Inang Bao | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=FEMALE; marital_relation=BY_MARRIAGE; generation_distance=0 |
| PT042-R01 | PT042 | P045 | — | UfUfUDm · MATERNAL_GRANDMOTHER_BROTHER | D | Tulang Rorobot | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. ego_gender=MALE; target_gender=MALE; lineage=MATERNAL; relative_age=ANY; generation_distance=2 |
| PT043-R01 | PT043 | P045 | — | SfUfUDm · WIFE_MOTHER_BROTHER | D | Tulang Rorobot | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. ego_gender=MALE; target_gender=MALE; lineage=MATERNAL; relative_age=ANY; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT044-R01 | PT044 | P045 | P179 | DfS · DAUGHTER_HUSBAND | C | Hela | Evaluator menolak sumber pada semua fakta berkode relevan. target_gender=MALE; marital_relation=BY_MARRIAGE; generation_distance=1 |
| PT044-R02 | PT044 | P045 | — | UDmDfS · BROTHER_DAUGHTER_HUSBAND | D | Hela | Tidak ditemukan calon pada templat jalur sederhana dan gender target yang diperiksa. target_gender=MALE; marital_relation=BY_MARRIAGE; generation_distance=1 |



## 7. Daftar target dan bukti

Target dengan MATCHED: **0**. Tabel pertama memperlihatkan satu *evaluasi ditolak* per rule_id yang menerima fakta relevan. Fact ID turunan dapat bersufiks CANDIDATE. Jalur dan ID di tabel ini berasal dari fakta masukan ke evaluasi; jumlah evidence kecocokan tetap nol. Kolom parameter berisi nilai yang tersedia pada fakta saat evaluasi, termasuk nilai kosong atau UNKNOWN.

| rule_id | Calon | Gender ego → target | Marga ego → target | fact_id | path_id | Hasil evaluator | Parameter aktual |
|---|---|---|---|---|---|---|---|
| PT001-R01 | P036 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::GRANDFATHER | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | SOURCE_NOT_ELIGIBLE | target_gender=MALE, lineage=PATERNAL, generation_distance=2 |
| PT005-R01 | P038 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-A338F171ADE086421D1DC38933D42620289D5107A055ED81FACEF3E4076EAB1B | PATH-819C3E412466B1C830EEA69F764B8C31C07281652F75C8D8CA99DDA3B01A7F4E | SOURCE_NOT_ELIGIBLE | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 |
| PT006-R01 | P043 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-C9E7C901F3E2B79026573394B1DC34139A9E7A4E29F3A14DDB10F2CED5A4A6A4 | PATH-081EA577D0A26C11006A29222B2F2F4659CC7E59867036B45210BB78B69E2FDE | SOURCE_NOT_ELIGIBLE | target_gender=MALE, lineage=PATERNAL, relative_age=YOUNGER, marital_relation=NONE, generation_distance=1 |
| PT011-R01 | P042 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-F6D90CC46BEDB89C0D30358041BB98E6C41BEE8E175E6693DBF37A1C8FD69AE0 | PATH-1CA885CFF619072BD4B13E7D173B25FEF44070E884513BBA348237A181872833 | SOURCE_NOT_ELIGIBLE | target_gender=MALE, lineage=PATERNAL, marital_relation=NONE, generation_distance=1 |
| PT012-R01 | P183 | Laki-laki → Perempuan | Lumbantoruan → Nababan | FACT-28709D5B0D75A6F3F3E97ADD4E9964530EAC80DC60F18A976DAD73C24F75DBA1 | PATH-2CD4791EAFB2B67F7D71C2A2A37B9056BC6D76411553D7EE85DF55AB48497BC2 | SOURCE_NOT_ELIGIBLE | target_gender=FEMALE, lineage=MATERNAL, marital_relation=NONE, generation_distance=1 |
| PT013-R01 | P185 | Laki-laki → Perempuan | Lumbantoruan → Lumbantoruan | FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True |
| PT013-R02 | P185 | Laki-laki → Perempuan | Lumbantoruan → Lumbantoruan | FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True |
| PT021-R01 | P046 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-C3CD200CE70379AF1C15949A4E98F94E04DC16B7B060C913B29EC52FFD1A49FA | PATH-326FFC6DA9753B8E3CDF1E7A72211035A20A87EC762AB8F65E407459B6181519 | SOURCE_NOT_ELIGIBLE | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 |
| PT022-R01 | P170 | Laki-laki → Perempuan | Lumbantoruan → Lumbantoruan | FACT-1668913A6F7BCB0B5C47E112FA83639EE0853C55479F642E83251A75EBF4F242 | PATH-B16591EE637A7A203D9F7B4E6B9D345D797F24A717919A0A32E65D78BA21ECE1 | SOURCE_NOT_ELIGIBLE | target_gender=FEMALE, generation_distance=1 |
| PT022-R02 | P056 | Laki-laki → Perempuan | Lumbantoruan → Lumbantoruan | FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 |
| PT023-R01 | P191 | Laki-laki → Laki-laki | Lumbantoruan → Aritonang | FACT-18B171711FC9F6E30C539B50567C698550A365B9140AC3898D817DF2CAF23A32 | PATH-6147852BB0022D49E7641580D79EFB2108080C6449B8E901D364C3B4AD998662 | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=MALE, generation_distance=1 |
| PT029-R01 | P175 | Laki-laki → Perempuan | Lumbantoruan → Simanjuntak | FACT-0C9268B9C8B5BDA02144839594C35FC7D617309EF677980F9C86A8753379320C | PATH-D3042B42D9D2A478BC038C894A3352C602F9E2CA3C971A2F9B8B593A045018FD | SOURCE_NOT_ELIGIBLE | target_gender=FEMALE, marital_relation=BY_MARRIAGE, generation_distance=1 |
| PT030-R01 | P192 | Laki-laki → Perempuan | Lumbantoruan → Aritonang | FACT-8DDDACE9620DC8E3C8EE556197497E31724B05A124BDD2D9ED8E27064F0FCEFA | PATH-48BA35F3BD64E6390B6AFFDB5D683DD16F316059BCC680F93645A7F543FAC383 | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 |
| PT031-R01 | P176 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDCHILD | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | SOURCE_NOT_ELIGIBLE | target_gender=MALE, generation_distance=2 |
| PT032-R01 | P176 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDSON | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | SOURCE_NOT_ELIGIBLE | target_gender=MALE, generation_distance=2 |
| PT033-R01 | P182 | Laki-laki → Perempuan | Lumbantoruan → Nababan | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDDAUGHTER | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE | SOURCE_NOT_ELIGIBLE | target_gender=FEMALE, generation_distance=2 |
| PT034-R01 | P036 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::PATERNAL_GRANDPARENT | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | SOURCE_NOT_ELIGIBLE | target_gender=MALE, lineage=PATERNAL, generation_distance=2 |
| PT038-R01 | P168 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-CA52F2002EAF05D024E49F1221737E0C961A716D6D03CFFE34ECC9B307A5627F | PATH-10065D830CB8F47F4832871E7B3936A5CC4E5C7D5EAE05D3E74F1302936FE3FE | SOURCE_NOT_ELIGIBLE | target_gender=MALE, generation_distance=1 |
| PT038-R02 | P053 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=MALE, generation_distance=1 |
| PT039-R01 | P053 | Laki-laki → Laki-laki | Lumbantoruan → Lumbantoruan | FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=MALE, generation_distance=1 |
| PT040-R01 | P056 | Laki-laki → Perempuan | Lumbantoruan → Lumbantoruan | FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 | SOURCE_NOT_ELIGIBLE | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 |
| PT044-R01 | P179 | Laki-laki → Laki-laki | Lumbantoruan → Nababan | FACT-C0DC0CEBFE0E55966757B4D6D13F4AD530A2A7E20DF213DF93D4678C2D9855AB | PATH-E68102E8DDE67F10F84BD2DB539EB8FA0380BAB5409CCC4EEBCEB2838A4A41A4 | SOURCE_NOT_ELIGIBLE | target_gender=MALE, marital_relation=BY_MARRIAGE, generation_distance=1 |



Untuk pola yang ditemukan tanpa kode relevan, tabel berikut mencatat contoh jalur struktural. Pada baris G, ID individu adalah petunjuk dari marga ibu dan generasi. Hubungan adatnya belum terkonfirmasi.

| Aturan | Kategori | Contoh target | Urutan ID / petunjuk | Status pasangan |
|---|---|---|---|---|
| PT009-R02 | G | P131 | P131 | NO_GRAPH_FACTS |
| PT014-R01 | G | P133 | P133 | NO_GRAPH_FACTS |
| PT016-R01 | B | P185 | P045 → P183 → P185 | RULES_NOT_ELIGIBLE |
| PT017-R01 | B | P046 | P045 → P183 → P046 | RULES_NOT_ELIGIBLE |
| PT018-R01 | B | P185 | P045 → P183 → P185 | RULES_NOT_ELIGIBLE |
| PT019-R01 | B | P187 | P045 → P042 → P187 | RULES_NOT_ELIGIBLE |



## 8. Aturan yang tidak menemukan target

Sebanyak 36 aturan masuk kategori D. Ketiadaan ayah/ibu dari pasangan serta perluasan cabang ibu ego membatasi beberapa pola melalui perkawinan dan maternal. Satu contoh khusus adalah OLDER_BROTHER: dari ayah yang sama, saudara yang memiliki urutan lahir 1 dan 2 adalah perempuan; seluruh saudara laki-laki memiliki urutan di atas 3.

PT002-R01, PT003-R01, PT004-R01, PT005-R02, PT006-R02, PT007-R01, PT007-R02, PT008-R01, PT008-R02, PT009-R01, PT010-R01, PT013-R03, PT014-R02, PT016-R02, PT016-R03, PT017-R02, PT017-R03, PT018-R02, PT018-R03, PT019-R02, PT019-R03, PT020-R01, PT020-R02, PT020-R03, PT021-R02, PT021-R03, PT024-R01, PT025-R01, PT027-R01, PT035-R01, PT039-R02, PT040-R02, PT041-R01, PT042-R01, PT043-R01, PT044-R02.

## 9. Evidence yang tidak lengkap

Tidak ada hasil dengan istilah atau hit aturan yang kehilangan rule_id, fact_id, atau path_id (kategori F = 0). Karena tidak ada hit, kelengkapan rantai positif dari ego ini belum dapat dibuktikan. Pada contoh P045 → P061 dan arah balik, pengulangan langsung FamilyRetriever memberi RESULT_LIMIT_EXCEEDED, retrieved_count=201, max_results=200. Pipeline membungkus kegagalan itu sebagai PIPELINE_FAILED di FAMILY_RETRIEVAL. Penyebab spesifik contoh ini tidak digeneralisasikan ke semua kegagalan.

## 10. Reverse check dan pembanding gender

Seluruh 241 pasangan dibalik, termasuk pasangan yang tidak menghasilkan istilah. Status arah balik: INCOMPLETE=45, NO_GRAPH_FACTS=143, PIPELINE_FAILED=10, RULES_NOT_ELIGIBLE=43. Tabel mencakup semua target dalam komponen. Jarak adalah panjang jalur terpendek tak berarah. Angka jalur adalah fakta retrieval yang diteruskan; tanda — berarti tahap retrieval gagal dan jumlah lengkap tidak tersedia.

| Target | Gender | Marga | Jarak | Jalur maju | P045 → target | Target → P045 |
|---|---|---|---|---|---|---|
| P001 | Laki-laki | (kosong) | 16 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P002 | Laki-laki | (kosong) | 17 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P003 | Laki-laki | (kosong) | 15 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P004 | Laki-laki | (kosong) | 17 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P005 | Laki-laki | (kosong) | 17 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P006 | Laki-laki | Lumbantoruan | 16 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P007 | Laki-laki | Lumbantoruan | 14 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P008 | Laki-laki | Lumbantoruan | 13 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P009 | Laki-laki | Lumbantoruan | 12 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P010 | Laki-laki | Lumbantoruan | 13 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P011 | Laki-laki | Lumbantoruan | 11 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P012 | Laki-laki | Lumbantoruan | 12 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P013 | Laki-laki | Lumbantoruan | 12 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P014 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P015 | Laki-laki | Lumbantoruan | 11 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P016 | Laki-laki | Lumbantoruan | 9 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P017 | Laki-laki | Lumbantoruan | 11 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P018 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P019 | Laki-laki | Lumbantoruan | 8 | 1 | INCOMPLETE | INCOMPLETE |
| P020 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P021 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P022 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P023 | Laki-laki | Lumbantoruan | 10 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P024 | Laki-laki | Lumbantoruan | 7 | 2 | INCOMPLETE | INCOMPLETE |
| P025 | Laki-laki | Lumbantoruan | 9 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P026 | Laki-laki | Lumbantoruan | 6 | 6 | INCOMPLETE | INCOMPLETE |
| P027 | Laki-laki | Lumbantoruan | 8 | 1 | INCOMPLETE | INCOMPLETE |
| P028 | Laki-laki | Lumbantoruan | 5 | 6 | INCOMPLETE | INCOMPLETE |
| P029 | Laki-laki | Lumbantoruan | 7 | 2 | INCOMPLETE | INCOMPLETE |
| P030 | Laki-laki | Lumbantoruan | 4 | 6 | INCOMPLETE | INCOMPLETE |
| P031 | Laki-laki | Lumbantoruan | 6 | 6 | INCOMPLETE | INCOMPLETE |
| P032 | Laki-laki | Lumbantoruan | 6 | 6 | INCOMPLETE | INCOMPLETE |
| P033 | Laki-laki | Lumbantoruan | 3 | 6 | INCOMPLETE | INCOMPLETE |
| P034 | Laki-laki | Lumbantoruan | 5 | 6 | INCOMPLETE | INCOMPLETE |
| P035 | Laki-laki | Lumbantoruan | 4 | 6 | INCOMPLETE | INCOMPLETE |
| P036 | Laki-laki | Lumbantoruan | 2 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P037 | Laki-laki | Lumbantoruan | 4 | 6 | INCOMPLETE | INCOMPLETE |
| P038 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P039 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P040 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P041 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P042 | Laki-laki | Lumbantoruan | 1 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P043 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P044 | Laki-laki | Lumbantoruan | 3 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P046 | Laki-laki | Lumbantoruan | 2 | 10 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P047 | Laki-laki | Lumbantoruan | 2 | 10 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P048 | Laki-laki | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P049 | Laki-laki | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P050 | Laki-laki | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P051 | Laki-laki | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P052 | Laki-laki | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P053 | Laki-laki | Lumbantoruan | 3 | 50 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P054 | Laki-laki | Lumbantoruan | 3 | 50 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P055 | Laki-laki | Lumbantoruan | 3 | 50 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P056 | Perempuan | Lumbantoruan | 3 | 50 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P057 | Perempuan | Lumbantoruan | 4 | 50 | INCOMPLETE | INCOMPLETE |
| P058 | Perempuan | Lumbantoruan | 4 | 50 | INCOMPLETE | INCOMPLETE |
| P059 | Laki-laki | Lumbantoruan | 4 | 50 | INCOMPLETE | INCOMPLETE |
| P060 | Perempuan | Lumbantoruan | 4 | 50 | INCOMPLETE | INCOMPLETE |
| P061 | Laki-laki | Sianturi | 4 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P062 | Perempuan | Siburian | 4 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P063 | Laki-laki | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P064 | Perempuan | Sianturi | 3 | 50 | INCOMPLETE | INCOMPLETE |
| P065 | Laki-laki | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P066 | Perempuan | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P067 | Perempuan | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P068 | Laki-laki | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P069 | Laki-laki | Sianturi | 5 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P070 | Perempuan | Simanjuntak | 6 | 180 | INCOMPLETE | INCOMPLETE |
| P071 | Laki-laki | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P072 | Laki-laki | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P073 | Laki-laki | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P074 | Perempuan | Sihite | 7 | 40 | INCOMPLETE | INCOMPLETE |
| P075 | Laki-laki | Sianturi | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P076 | Laki-laki | Sianturi | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P077 | Perempuan | Siallagan | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P078 | Laki-laki | Sianturi | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P079 | Laki-laki | Hutagalung | 6 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P080 | Perempuan | Hutagalung | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P081 | Laki-laki | Hutagalung | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P082 | Laki-laki | Hutagalung | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P083 | Laki-laki | Hutagalung | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P084 | Laki-laki | Gultom | 6 | 124 | INCOMPLETE | INCOMPLETE |
| P085 | Laki-laki | Sitompul | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P086 | Perempuan | Gultom | 6 | 124 | INCOMPLETE | INCOMPLETE |
| P087 | Perempuan | Sitompul | 7 | 36 | INCOMPLETE | INCOMPLETE |
| P088 | Perempuan | Sidabutar | 6 | 180 | INCOMPLETE | INCOMPLETE |
| P089 | Perempuan | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P090 | Perempuan | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P091 | Laki-laki | Sianturi | 6 | 132 | INCOMPLETE | INCOMPLETE |
| P092 | Perempuan | Sitanggang | 6 | — | PIPELINE_FAILED | PIPELINE_FAILED |
| P093 | Laki-laki | Sianturi | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P094 | Laki-laki | Sianturi | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P095 | Laki-laki | Sianturi | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P096 | Perempuan | Sianturi | 6 | 136 | INCOMPLETE | INCOMPLETE |
| P101 | Laki-laki | Nababan | 18 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P102 | Laki-laki | Nababan | 19 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P103 | Laki-laki | Nababan | 20 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P104 | Laki-laki | Nababan | 21 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P105 | Laki-laki | Nababan | 22 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P106 | Laki-laki | Nababan | 22 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P107 | Laki-laki | Nababan | 23 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P108 | Laki-laki | Nababan | 23 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P109 | Laki-laki | Nababan | 23 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P110 | Laki-laki | Nababan | 23 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P111 | Laki-laki | Nababan | 23 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P112 | Laki-laki | Nababan | 24 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P113 | Laki-laki | Nababan | 24 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P114 | Laki-laki | Nababan | 24 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P115 | Laki-laki | Nababan | 24 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P116 | Laki-laki | Nababan | 24 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P117 | Laki-laki | Nababan | 25 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P118 | Laki-laki | Nababan | 25 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P119 | Laki-laki | Nababan | 25 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P120 | Laki-laki | Nababan | 26 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P121 | Laki-laki | Nababan | 26 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P122 | Laki-laki | Nababan | 26 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P123 | Laki-laki | Nababan | 27 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P124 | Laki-laki | Nababan | 27 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P125 | Laki-laki | Nababan | 28 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P126 | Laki-laki | Nababan | 28 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P127 | Laki-laki | Nababan | 29 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P128 | Laki-laki | Nababan | 29 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P129 | Laki-laki | Nababan | 29 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P130 | Laki-laki | Nababan | 30 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P131 | Laki-laki | Nababan | 31 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P132 | Laki-laki | Nababan | 31 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P133 | Laki-laki | Nababan | 32 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P134 | Laki-laki | Nababan | 32 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P135 | Laki-laki | Nababan | 33 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P136 | Laki-laki | Nababan | 33 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P137 | Laki-laki | Nababan | 33 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P138 | Laki-laki | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P139 | Perempuan | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P140 | Perempuan | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P141 | Laki-laki | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P142 | Laki-laki | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P143 | Perempuan | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P144 | Perempuan | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P145 | Perempuan | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P146 | Laki-laki | Nababan | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P147 | Perempuan | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P148 | Laki-laki | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P149 | Perempuan | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P150 | Laki-laki | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P151 | Laki-laki | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P152 | Perempuan | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P153 | Laki-laki | Nababan | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P154 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P155 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P156 | Perempuan | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P157 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P158 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P159 | Perempuan | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P160 | Perempuan | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P161 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P162 | Perempuan | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P163 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P164 | Perempuan | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P165 | Laki-laki | Nababan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P166 | Perempuan | Pasaribu | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P167 | Perempuan | Sinaga | 1 | 8 | INCOMPLETE | INCOMPLETE |
| P168 | Laki-laki | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P169 | Laki-laki | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P170 | Perempuan | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P171 | Perempuan | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P172 | Laki-laki | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P173 | Perempuan | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P174 | Perempuan | Lumbantoruan | 1 | 8 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P175 | Perempuan | Simanjuntak | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P176 | Laki-laki | Lumbantoruan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P177 | Laki-laki | Lumbantoruan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P178 | Laki-laki | Lumbantoruan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P179 | Laki-laki | Nababan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P180 | Laki-laki | Nababan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P181 | Laki-laki | Nababan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P182 | Perempuan | Nababan | 2 | 32 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P183 | Perempuan | Nababan | 1 | 6 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P184 | Perempuan | Siburian | 2 | 54 | INCOMPLETE | INCOMPLETE |
| P185 | Perempuan | Lumbantoruan | 2 | 10 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P186 | Perempuan | Lumbantoruan | 2 | 10 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P187 | Perempuan | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P188 | Perempuan | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P189 | Perempuan | Lumbantoruan | 2 | 54 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P190 | Laki-laki | Aritonang | 3 | 162 | INCOMPLETE | RULES_NOT_ELIGIBLE |
| P191 | Laki-laki | Aritonang | 3 | 134 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P192 | Perempuan | Aritonang | 3 | 134 | RULES_NOT_ELIGIBLE | RULES_NOT_ELIGIBLE |
| P201 | Perempuan | Situmeang | 34 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P202 | Perempuan | Sinaga | 35 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P203 | Perempuan | Pardede | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P204 | Perempuan | Sinaga | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P205 | Perempuan | Silalahi | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P206 | Perempuan | Lumbantoruan | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P301 | Laki-laki | Purba | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P302 | Laki-laki | Napitupulu | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P303 | Laki-laki | Hutabarat | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P401 | Laki-laki | Purba | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P402 | Laki-laki | Purba | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P403 | Laki-laki | Purba | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P404 | Perempuan | Purba | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P405 | Laki-laki | Napitupulu | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P406 | Perempuan | Napitupulu | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P407 | Perempuan | Napitupulu | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P408 | Laki-laki | Napitupulu | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P409 | Laki-laki | Hutabarat | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P410 | Perempuan | Hutabarat | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P411 | Laki-laki | Hutabarat | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P412 | Perempuan | Hutabarat | 36 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P413 | Perempuan | Simanjuntak | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P414 | Laki-laki | Purba | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P415 | Perempuan | (kosong) | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P416 | Laki-laki | Purba | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P417 | Perempuan | Nababan | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P501 | Laki-laki | Silalahi | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P502 | Perempuan | Siallagan | 37 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P503 | Laki-laki | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P504 | Perempuan | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P505 | Perempuan | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P506 | Laki-laki | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P507 | Perempuan | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P508 | Perempuan | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P509 | Laki-laki | Silalahi | 38 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P510 | Laki-laki | Simanjuntak | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P512 | Laki-laki | Simanjuntak | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P513 | Laki-laki | Situmeang | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P514 | Laki-laki | Situmeang | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P515 | Laki-laki | Situmeang | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P516 | Perempuan | Simanjuntak | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P517 | Perempuan | Samosir | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P518 | Perempuan | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P519 | Perempuan | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P520 | Perempuan | Ambarita | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P521 | Laki-laki | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P522 | Perempuan | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P523 | Perempuan | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P524 | Perempuan | Rumahorbo | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P525 | Perempuan | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P526 | Laki-laki | Silalahi | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P527 | Laki-laki | Sijabat | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P528 | Laki-laki | Sijabat | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |
| P529 | Perempuan | Sijabat | 39 | 0 | NO_GRAPH_FACTS | NO_GRAPH_FACTS |



### Pemeriksaan terpisah dari P187

Nai Pahala (P187), perempuan, marga Lumbantoruan, generasi 16. Jumlah pasangan 241. INCOMPLETE=46, NO_GRAPH_FACTS=143, PIPELINE_FAILED=25, RULES_NOT_ELIGIBLE=27. Total rule_id dengan hit 0. Pembanding ini tidak dimasukkan ke hitungan P045.

| Aturan bergantung gender ego | Gender syarat | Jumlah pasangan berkode relevan dari P045 | Dari P187 | Hit dari P187 |
|---|---|---|---|---|
| PT013-R01 | MALE | 5 | 8 | 0 |
| PT013-R02 | FEMALE | 5 | 8 | 0 |
| PT022-R02 | MALE | 1 | 1 | 0 |
| PT023-R01 | MALE | 1 | 0 | 0 |
| PT026-R01 | FEMALE | 0 | 0 | 0 |
| PT028-R01 | FEMALE | 0 | 0 | 0 |
| PT030-R01 | MALE | 1 | 0 | 0 |
| PT038-R02 | MALE | 3 | 3 | 0 |
| PT039-R01 | FEMALE | 3 | 3 | 0 |
| PT040-R01 | FEMALE | 1 | 1 | 0 |
| PT042-R01 | MALE | 0 | 0 | 0 |
| PT043-R01 | MALE | 0 | 0 | 0 |



Jumlah berkode relevan dapat positif meski gender ego berbeda karena evaluator memeriksa kelayakan sumber sebelum syarat gender. Hasil kedua ego juga dipengaruhi perbedaan pasangan dan keturunan masing-masing.

## 11. Potensi ketidaksesuaian aturan atau istilah

Ibu P045 bermarga Nababan. P131 dan P132 adalah laki-laki bermarga sama dengan ibu dan tercatat pada generasi 15. Ini membuka pertanyaan untuk PT009-R02 dan aturan anaknya PT014-R01/PT015-R01. Deskripsi Tulang merujuk marga ibu, sedangkan PT009-R02 meminta same_clan, yang dalam fakta graf membandingkan ego dan target. Belum ada evidence aturan untuk para calon ini. Dua calon anak laki-laki tercatat (P133, P134); tidak ditemukan anak perempuan dari P131/P132. PT015-R01 tetap ditandai G karena identitas seluruh laki-laki yang sah sebagai rujukan belum disepakati. Tiga aturan diklasifikasikan G agar rujukan marga dan jalur yang dapat diterima diperiksa pemilik domain.

PT016-R01 dan PT017-R01 meminta kode generik OLDER_SIBLING/YOUNGER_SIBLING. Pada jalur saudara P045, mapper memilih kode berbasis gender dan urutan lahir atau kode semarga berlainan gender. Misalnya P185 dan P186 adalah saudara perempuan yang lebih tua, tetapi kode relevan yang teramati untuk saudara perempuan semarga adalah SAME_CLAN_OPPOSITE_GENDER. Dengan demikian keberadaan saudara lebih tua tidak membuktikan aturan OLDER_SISTER telah menghasilkan hit. PT042 dan PT043 juga memiliki nama master Tulang Rorobot, dengan kode dan definisi berbeda. Hal ini telah tercatat di VALIDASI_ATURAN.md. Dari P045, pola kedua aturan tidak tersedia sehingga kategori utamanya D. Isu penamaan tersebut terpisah dari tiga temuan G.

## 12. Rekomendasi perbaikan

1. Konfirmasikan label sumber untuk Lumbantoruan serta submarga lain dengan pemilik tarombo. Pertahankan jejak bahwa cakupan sumber menggugurkan fakta sebelum syarat lain diperiksa.
2. Tinjau pasangan dengan banyak jalur, dimulai dari P045–P061. Pertahankan batas dan status ketidaklengkapan saat membandingkan strategi retrieval.
3. Minta penjelasan pakar tentang rujukan same_clan pada PT009-R02, kemudian uji contoh keluarga maternal yang terdokumentasi.
4. Untuk uji positif lanjutan, pilih ego tambahan dengan sumber yang telah divalidasi dan cabang yang kaya; pertahankan hasil per ego sebagai kelompok terpisah.

## 13. Kesimpulan dan verifikasi akhir

Sebanyak 67/67 aturan aktif benar-benar dipanggil; 22/67 menerima fakta berkode relevan dan 0/67 menghasilkan target dengan evidence positif untuk P045. Evaluasi ini mengungkap batas cakupan sumber, cabang keluarga, kedalaman, dan jumlah jalur per pasangan. Hasilnya belum menentukan akurasi budaya atau keterjangkauan universal aturan.

**Pengujian aktual:** 241 pasangan maju, 241 balik, 241 pembanding; seluruh kueri menggunakan sesi READ_ACCESS. Sidik SHA-256 snapshot properti Person dan seluruh sisi keluarga yang diperiksa identik sebelum dan sesudah putaran utama: 3986482963384953707420acd60490eaacc6b19240c2882d006c42d1d84dab6b. Serialisasi TERMS dan RULES juga identik: f250397a9a8a93c80f58be19d17df4ff1f87245ae9c01d72152ca07e4eaa3e4f. Pemeriksaan metadata Neo4j di luar data keluarga tidak termasuk dalam sidik tersebut.

**Pengujian luring:** 207 acceptance tests lulus melalui `python -B -m pytest -q -p no:cacheprovider`. Hasil suite ini terpisah dari temuan aktual satu ego. Kode aplikasi, isi master, dan status validasi dipertahankan.
