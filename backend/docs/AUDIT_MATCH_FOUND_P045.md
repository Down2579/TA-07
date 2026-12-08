# Audit validasi 41 MATCH_FOUND · TuturIn v4.0

**23 November 2026 · Neo4j partuturan · Ego P045 — Ompu Andri, laki-laki, marga Lumbantoruan, generasi 16.**

**41 dari 41 keputusan dapat ditelusuri ke jalur aktual dan memenuhi kondisi aturan yang menghasilkan keputusan.** Terdapat 53 item evidence, 47 jalur pendukung berbeda, 17 rule_id, dan 14 istilah terpilih. Enam pasangan juga menghasilkan Pahompu sebagai alternatif umum. Tidak ada aturan nonaktif, unresolved, atau berstatus selain CONFIRMED dalam evidence ini. Status CONFIRMED adalah nilai tersimpan dalam master; kesesuaian sapaan dalam praktik adat masih memerlukan pemilik domain.

## 1. Metode, baseline dan batas kesimpulan

Seluruh komponen keluarga P045 ditelusuri melalui PARENT_OF dan MARRIED_TO. Untuk 241 target lain, audit menjalankan InferencePipeline dan FamilyRetriever dengan konfigurasi standar di sesi Neo4j READ_ACCESS. Alur dimulai dari ID. Hasil per target dibandingkan dengan kolom arah maju pada [audit satu ego sebelum perubahan](AUDIT_RULE_ENGINE_EGO.md). [Investigasi sumber](INVESTIGASI_SOURCE_ELIGIBILITY.md) menyediakan baseline penolakan per fakta dan aturan.

| Status sebelum | Status sekarang | Pasangan |
|---|---|---|
| INCOMPLETE | INCOMPLETE | 46 |
| NO_GRAPH_FACTS | NO_GRAPH_FACTS | 143 |
| PIPELINE_FAILED | PIPELINE_FAILED | 10 |
| RULES_NOT_ELIGIBLE | AMBIGUOUS | 1 |
| RULES_NOT_ELIGIBLE | MATCH_FOUND | 41 |

Penghapusan filter dokumentasi membuat kondisi kekerabatan dapat dievaluasi. Ke-41 pasangan terpilih sebelumnya berstatus RULES_NOT_ELIGIBLE. Satu pasangan tambahan, P036, tetap memiliki dua kandidat sehingga hasilnya AMBIGUOUS. Semua pemeriksaan di bawah menggunakan marga orang pada graf ketika sebuah aturan mensyaratkannya.

Untuk setiap hit, audit mencocokkan term_id dan nama dengan TERMS, rule_id dengan RULES, kondisi master dengan fakta adaptasi, serta status aktivasi dan validasi. Seluruh aturan aktif diperiksa ulang pada setiap fakta adaptasi dari pasangan yang dianalisis untuk mencari hit yang hilang atau tambahan. Item per kandidat dibandingkan dengan evidence_items dan himpunan path_ids pada hasil akhir.

Pemeriksaan struktur dilakukan terpisah dari keluaran analyzer: setiap sisi pada path sumber dicocokkan dengan pembacaan graf lain menurut ID awal, ID akhir, tipe asli, dan properti. Kode hubungan diperiksa terhadap arah jalur, gender endpoint dan perantara yang relevan. Jarak generasi dihitung sebagai nilai absolut selisih jumlah sisi UP dan DOWN; SPOUSE tidak mengubah generasi. Lineage untuk aturan yang mensyaratkannya diperiksa dari pihak orang tua yang dilalui. Kondisi perkawinan diperiksa terhadap sisi SPOUSE. Untuk usia relatif, birthOrder dibandingkan pada relasi dari orang tua bersama dengan memperhatikan siapa yang menjadi pembanding.

Cakupan uji aturan lain adalah seluruh fakta yang dihasilkan mapper. Jalur graf yang tidak dikenali sebagai kode dan pilihan prioritas yang tidak terwakili dalam fakta tetap merupakan batas audit. Gagal retrieval pada sepuluh pasangan berada di luar 41 hasil ini.

## 2. Inventaris individual

Semua baris di bawah berstatus MATCH_FOUND. U = UP menuju orang tua; D = DOWN menuju anak; S = SPOUSE. Kolom aturan menampilkan seluruh hit, termasuk aturan alternatif. Nomor E merujuk baris pada bagian 4 yang memuat fact_id dan path_id lengkap. Bagian 3 memuat kondisi untuk masing-masing rule_id.

| Ego · nama · marga | Target · nama · marga · gender | Kode hubungan | Pola | rule_id | Istilah terpilih (term_id) | Evidence | Alasan |
|---|---|---|---|---|---|---|---|
| P045 · Ompu Andri · Lumbantoruan | P038 · Ompu Tumpal · Lumbantoruan · Laki-laki | OLDER_PATERNAL_UNCLE | UUD | PT005-R01 | Bapa Tua (PT005) | E01 | Saudara laki-laki ayah lebih tua daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P039 · Ompu Marusul · Lumbantoruan · Laki-laki | OLDER_PATERNAL_UNCLE | UUD | PT005-R01 | Bapa Tua (PT005) | E02 | Saudara laki-laki ayah lebih tua daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P040 · Ompu Sumihar · Lumbantoruan · Laki-laki | OLDER_PATERNAL_UNCLE | UUD | PT005-R01 | Bapa Tua (PT005) | E03 | Saudara laki-laki ayah lebih tua daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P041 · Ompu Tumbur · Lumbantoruan · Laki-laki | OLDER_PATERNAL_UNCLE | UUD | PT005-R01 | Bapa Tua (PT005) | E04 | Saudara laki-laki ayah lebih tua daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P042 · Ompu Demak · Lumbantoruan · Laki-laki | FATHER | U | PT011-R01 | Amang (PT011) | E05 | Sisi langsung dari ayah menuju ego. |
| P045 · Ompu Andri · Lumbantoruan | P043 · Ompu Niuntung · Lumbantoruan · Laki-laki | YOUNGER_PATERNAL_UNCLE | UUD | PT006-R01 | Bapa Uda (PT006) | E06 | Saudara laki-laki ayah lebih muda daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P044 · Ompu Orita · Lumbantoruan · Laki-laki | YOUNGER_PATERNAL_UNCLE | UUD | PT006-R01 | Bapa Uda (PT006) | E07 | Saudara laki-laki ayah lebih muda daripada ayah. |
| P045 · Ompu Andri · Lumbantoruan | P046 · A. Ramot · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E08 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P047 · A. Jaya · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E09 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P048 · A. Elia · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E10 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P049 · A. Super · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E11 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P050 · A. Derisma · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E12 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P051 · Ama Yosea · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E13 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P052 · Ama Belva · Lumbantoruan · Laki-laki | YOUNGER_BROTHER | UD | PT021-R01 | Anggi Baoa (PT021) | E14 | Saudara laki-laki lebih muda; urutan dibandingkan pada sisi dari ayah yang sama. |
| P045 · Ompu Andri · Lumbantoruan | P053 · A. Yaleva · Lumbantoruan · Laki-laki | BROTHER_SON | UDD | PT038-R02 | Anak (PT038) | E15, E16 | Anak laki-laki saudara laki-laki ego. |
| P045 · Ompu Andri · Lumbantoruan | P054 · Ama Kirana · Lumbantoruan · Laki-laki | BROTHER_SON | UDD | PT038-R02 | Anak (PT038) | E17, E18 | Anak laki-laki saudara laki-laki ego. |
| P045 · Ompu Andri · Lumbantoruan | P055 · Surya Bakti Misael · Lumbantoruan · Laki-laki | BROTHER_SON | UDD | PT038-R02 | Anak (PT038) | E19, E20 | Anak laki-laki saudara laki-laki ego. |
| P045 · Ompu Andri · Lumbantoruan | P056 · Greis Juniwaty · Lumbantoruan · Perempuan | BROTHER_DAUGHTER | UDD | PT022-R02 | Boru (PT022) | E21, E22 | Anak perempuan saudara laki-laki ego. |
| P045 · Ompu Andri · Lumbantoruan | P168 · Ama Andri · Lumbantoruan · Laki-laki | SON | D | PT038-R01 | Anak (PT038) | E23 | Anak laki-laki langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P169 · Ama Advent · Lumbantoruan · Laki-laki | SON | D | PT038-R01 | Anak (PT038) | E24 | Anak laki-laki langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P170 · Nai Perry · Lumbantoruan · Perempuan | DAUGHTER | D | PT022-R01 | Boru (PT022) | E25 | Anak perempuan langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P171 · Nai Benny · Lumbantoruan · Perempuan | DAUGHTER | D | PT022-R01 | Boru (PT022) | E26 | Anak perempuan langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P172 · Ama Indra · Lumbantoruan · Laki-laki | SON | D | PT038-R01 | Anak (PT038) | E27 | Anak laki-laki langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P173 · Nai Prancis · Lumbantoruan · Perempuan | DAUGHTER | D | PT022-R01 | Boru (PT022) | E28 | Anak perempuan langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P174 · Berliana · Lumbantoruan · Perempuan | DAUGHTER | D | PT022-R01 | Boru (PT022) | E29 | Anak perempuan langsung ego. |
| P045 · Ompu Andri · Lumbantoruan | P175 · Nai Andri · Simanjuntak · Perempuan | SON_WIFE | DS | PT029-R01 | Parumaen (PT029) | E30 | Target perempuan merupakan pasangan anak laki-laki ego. |
| P045 · Ompu Andri · Lumbantoruan | P176 · Andri · Lumbantoruan · Laki-laki | GRANDCHILD, GRANDSON | DD | PT031-R01, PT032-R01 | Pahompu Baoa (PT032) | E31, E32 | Cucu laki-laki melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P177 · Lukas · Lumbantoruan · Laki-laki | GRANDCHILD, GRANDSON | DD | PT031-R01, PT032-R01 | Pahompu Baoa (PT032) | E33, E34 | Cucu laki-laki melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P178 · Yosef · Lumbantoruan · Laki-laki | GRANDCHILD, GRANDSON | DD | PT031-R01, PT032-R01 | Pahompu Baoa (PT032) | E35, E36 | Cucu laki-laki melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P179 · Ama Perry · Nababan · Laki-laki | DAUGHTER_HUSBAND | DS | PT044-R01 | Hela (PT044) | E37 | Target laki-laki merupakan pasangan anak perempuan ego. |
| P045 · Ompu Andri · Lumbantoruan | P180 · Perry · Nababan · Laki-laki | GRANDCHILD, GRANDSON | DD | PT031-R01, PT032-R01 | Pahompu Baoa (PT032) | E38, E39 | Cucu laki-laki melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P181 · Bintang · Nababan · Laki-laki | GRANDCHILD, GRANDSON | DD | PT031-R01, PT032-R01 | Pahompu Baoa (PT032) | E40, E41 | Cucu laki-laki melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P182 · Desi · Nababan · Perempuan | GRANDCHILD, GRANDDAUGHTER | DD | PT031-R01, PT033-R01 | Pahompu Boru (PT033) | E42, E43 | Cucu perempuan melalui dua sisi orang tua–anak. |
| P045 · Ompu Andri · Lumbantoruan | P183 · Ompu Demak · Nababan · Perempuan | MOTHER | U | PT012-R01 | Inang (PT012) | E44 | Sisi langsung dari ibu menuju ego. |
| P045 · Ompu Andri · Lumbantoruan | P185 · Op. Joel · Lumbantoruan · Perempuan | SAME_CLAN_OPPOSITE_GENDER | UD | PT013-R01 | Ito (PT013) | E45, E46 | Saudara berlainan gender; marga ego dan target sama. |
| P045 · Ompu Andri · Lumbantoruan | P186 · Op. Robinhot · Lumbantoruan · Perempuan | SAME_CLAN_OPPOSITE_GENDER | UD | PT013-R01 | Ito (PT013) | E47, E48 | Saudara berlainan gender; marga ego dan target sama. |
| P045 · Ompu Andri · Lumbantoruan | P187 · Nai Pahala · Lumbantoruan · Perempuan | SAME_CLAN_OPPOSITE_GENDER | UD | PT013-R01 | Ito (PT013) | E49 | Saudara berlainan gender; marga ego dan target sama. |
| P045 · Ompu Andri · Lumbantoruan | P188 · Nai Dosman · Lumbantoruan · Perempuan | SAME_CLAN_OPPOSITE_GENDER | UD | PT013-R01 | Ito (PT013) | E50 | Saudara berlainan gender; marga ego dan target sama. |
| P045 · Ompu Andri · Lumbantoruan | P189 · Nai Ayu · Lumbantoruan · Perempuan | SAME_CLAN_OPPOSITE_GENDER | UD | PT013-R01 | Ito (PT013) | E51 | Saudara berlainan gender; marga ego dan target sama. |
| P045 · Ompu Andri · Lumbantoruan | P191 · Pahala · Aritonang · Laki-laki | SISTER_SON | UDD | PT023-R01 | Bere (PT023) | E52 | Anak laki-laki saudara perempuan ego laki-laki. |
| P045 · Ompu Andri · Lumbantoruan | P192 · Ester · Aritonang · Perempuan | SISTER_DAUGHTER | UDD | PT030-R01 | Ibebere (PT030) | E53 | Anak perempuan saudara perempuan ego laki-laki. |

## 3. Kondisi master dan status validasi

Tabel mencantumkan semua syarat selain kode hubungan dari 17 aturan yang benar-benar muncul pada 41 hasil. Kolom nilai pada register evidence menunjukkan nilai aktual untuk syarat-syarat tersebut. Field yang tidak menjadi kondisi tidak dijadikan alasan untuk meloloskan aturan.

| rule_id | term_id · istilah | relationship_type | Kondisi wajib | validation_status | enabled / unresolved |
|---|---|---|---|---|---|
| PT005-R01 | PT005 · Bapa Tua | OLDER_PATERNAL_UNCLE | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 | CONFIRMED | True / False |
| PT006-R01 | PT006 · Bapa Uda | YOUNGER_PATERNAL_UNCLE | target_gender=MALE, lineage=PATERNAL, relative_age=YOUNGER, marital_relation=NONE, generation_distance=1 | CONFIRMED | True / False |
| PT011-R01 | PT011 · Amang | FATHER | target_gender=MALE, lineage=PATERNAL, marital_relation=NONE, generation_distance=1 | CONFIRMED | True / False |
| PT012-R01 | PT012 · Inang | MOTHER | target_gender=FEMALE, lineage=MATERNAL, marital_relation=NONE, generation_distance=1 | CONFIRMED | True / False |
| PT013-R01 | PT013 · Ito | SAME_CLAN_OPPOSITE_GENDER | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | CONFIRMED | True / False |
| PT021-R01 | PT021 · Anggi Baoa | YOUNGER_BROTHER | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | CONFIRMED | True / False |
| PT022-R01 | PT022 · Boru | DAUGHTER | target_gender=FEMALE, generation_distance=1 | CONFIRMED | True / False |
| PT022-R02 | PT022 · Boru | BROTHER_DAUGHTER | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 | CONFIRMED | True / False |
| PT023-R01 | PT023 · Bere | SISTER_SON | ego_gender=MALE, target_gender=MALE, generation_distance=1 | CONFIRMED | True / False |
| PT029-R01 | PT029 · Parumaen | SON_WIFE | target_gender=FEMALE, marital_relation=BY_MARRIAGE, generation_distance=1 | CONFIRMED | True / False |
| PT030-R01 | PT030 · Ibebere | SISTER_DAUGHTER | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 | CONFIRMED | True / False |
| PT031-R01 | PT031 · Pahompu | GRANDCHILD | target_gender=MALE/FEMALE, generation_distance=2 | CONFIRMED | True / False |
| PT032-R01 | PT032 · Pahompu Baoa | GRANDSON | target_gender=MALE, generation_distance=2 | CONFIRMED | True / False |
| PT033-R01 | PT033 · Pahompu Boru | GRANDDAUGHTER | target_gender=FEMALE, generation_distance=2 | CONFIRMED | True / False |
| PT038-R01 | PT038 · Anak | SON | target_gender=MALE, generation_distance=1 | CONFIRMED | True / False |
| PT038-R02 | PT038 · Anak | BROTHER_SON | ego_gender=MALE, target_gender=MALE, generation_distance=1 | CONFIRMED | True / False |
| PT044-R01 | PT044 · Hela | DAUGHTER_HUSBAND | target_gender=MALE, marital_relation=BY_MARRIAGE, generation_distance=1 | CONFIRMED | True / False |

## 4. Register evidence per pasangan dan per hit

Urutan node dibaca dari P045 ke target. fact_id adalah fakta yang benar-benar dievaluasi. Untuk fakta turunan, source_fact_id mengarah ke fakta retrieval pada path yang sama. “Identik” berarti source_fact_id sama persis dengan fact_id pada baris itu. Dua fakta turunan dengan rule_id berbeda tidak otomatis merupakan dua jalur independen.

| Ref | Target | Rule | Istilah (ID) | Jalur node | Kondisi teramati | birthOrder dari orang tua bersama | fact_id | source_fact_id | path_id |
|---|---|---|---|---|---|---|---|---|---|
| E01 | P038 | PT005-R01 | PT005 | P045 → P042 → P036 → P038 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P038=1 | FACT-A338F171ADE086421D1DC38933D42620289D5107A055ED81FACEF3E4076EAB1B | Identik | PATH-819C3E412466B1C830EEA69F764B8C31C07281652F75C8D8CA99DDA3B01A7F4E |
| E02 | P039 | PT005-R01 | PT005 | P045 → P042 → P036 → P039 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P039=2 | FACT-8DE0E618961A99C22D6FA0DC18EF94997E0247E1DBACD488B5F62C2EF8CE9FF1 | Identik | PATH-CEF1F06E11C2D880CD48BDDAE85279A54747A7BDD89B1111AB5D50E766F24685 |
| E03 | P040 | PT005-R01 | PT005 | P045 → P042 → P036 → P040 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P040=3 | FACT-19DA2796B5A1F83D76B8C6BB069526D66FA31A453B142CADF101C8696EFF7E34 | Identik | PATH-04722AC1771A1BFA8948AF18324767948F828AD06B4F2E673D81DE0F84372253 |
| E04 | P041 | PT005-R01 | PT005 | P045 → P042 → P036 → P041 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=OLDER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P041=4 | FACT-96400F7EB48A9EF8EF6A78332FAD2ABDA380BB16358AD93B42BE1DE0BBFC252E | Identik | PATH-C17457C12C64AC458CB7D742C99C0A0CF0574015E5F9D6D9C8776D442B74C646 |
| E05 | P042 | PT011-R01 | PT011 | P045 → P042 (U) | target_gender=MALE, lineage=PATERNAL, marital_relation=NONE, generation_distance=1 | — | FACT-F6D90CC46BEDB89C0D30358041BB98E6C41BEE8E175E6693DBF37A1C8FD69AE0 | Identik | PATH-1CA885CFF619072BD4B13E7D173B25FEF44070E884513BBA348237A181872833 |
| E06 | P043 | PT006-R01 | PT006 | P045 → P042 → P036 → P043 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=YOUNGER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P043=6 | FACT-C9E7C901F3E2B79026573394B1DC34139A9E7A4E29F3A14DDB10F2CED5A4A6A4 | Identik | PATH-081EA577D0A26C11006A29222B2F2F4659CC7E59867036B45210BB78B69E2FDE |
| E07 | P044 | PT006-R01 | PT006 | P045 → P042 → P036 → P044 (UUD) | target_gender=MALE, lineage=PATERNAL, relative_age=YOUNGER, marital_relation=NONE, generation_distance=1 | P036: P042=5, P044=7 | FACT-B16996921C8850C671A6FF28E68F01D6B118EA2A2254F4CF51B25CB967F3B882 | Identik | PATH-B894581232DA06488FD3C53FA197424E7E23F3B5D8BFFE50BEC869F347623499 |
| E08 | P046 | PT021-R01 | PT021 | P045 → P042 → P046 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P046=4 | FACT-C3CD200CE70379AF1C15949A4E98F94E04DC16B7B060C913B29EC52FFD1A49FA | Identik | PATH-326FFC6DA9753B8E3CDF1E7A72211035A20A87EC762AB8F65E407459B6181519 |
| E09 | P047 | PT021-R01 | PT021 | P045 → P042 → P047 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P047=5 | FACT-120A470A7E85F25DEE0B5B6FE6820A8E124E352A88344B0EF987BAC17FE2FB53 | Identik | PATH-8EEC21FB52FDCC9CD367C5819EA1C659B44D25F444D84E8FB67BB62585A25446 |
| E10 | P048 | PT021-R01 | PT021 | P045 → P042 → P048 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P048=6 | FACT-F464C0A4F80A9CFAC7234F8DB2E69432611F5EECBB0064232BC2D92024F6DD53 | Identik | PATH-7F64C48E6F4521CC337557D6E23BE66D9EB3E5D0FC74480D1BFD1CF7BDEC95FF |
| E11 | P049 | PT021-R01 | PT021 | P045 → P042 → P049 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P049=7 | FACT-C0BD0C39B8E9390269A239E037DBFD244CE6E8660A6BBBF85829FC46891A3281 | Identik | PATH-3C47A50558A91DD8D6DE714D5AB78B278CD409FAD31338EA422CF0A47B6B776B |
| E12 | P050 | PT021-R01 | PT021 | P045 → P042 → P050 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P050=9 | FACT-F61BFD315B496BF6A88D8D9FCE6D1F7247B9830259ED55676F6AD3B668E5D180 | Identik | PATH-EE8123A3F15240EB788146F3AB46C02F6B98E1CEDF7A606EFC1C46A66B8AB994 |
| E13 | P051 | PT021-R01 | PT021 | P045 → P042 → P051 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P051=11 | FACT-B75EA9160E9DE9442774440E711EB1EB9599A42535010F83036BAE35D629BD2E | Identik | PATH-ABDF4534C8751ECC66874A988ADA4F203660679F07A3288E8EE412B1CB5CCA84 |
| E14 | P052 | PT021-R01 | PT021 | P045 → P042 → P052 (UD) | target_gender=MALE, relative_age=YOUNGER, generation_distance=0 | P042: P045=3, P052=12 | FACT-371330C7A6BA71AE6A407A4F927500E484F883D33F71BEFF5DF622C591A536ED | Identik | PATH-D7C4122F96D0C1014BA6B9C3B95F06CAB9E5BE0F32D35CAEB1BD6FA94E8F4337 |
| E15 | P053 | PT038-R02 | PT038 | P045 → P183 → P047 → P053 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | Identik | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A |
| E16 | P053 | PT038-R02 | PT038 | P045 → P042 → P047 → P053 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-810C11CC6F1C461BD213D76D7C8CD5176264B9B29E5F2E192A7B98FC90FB7039 | Identik | PATH-128C98EB00F60148265E0AFF4CEF74464CA25BE5342AD71605DDDABD1594A849 |
| E17 | P054 | PT038-R02 | PT038 | P045 → P183 → P047 → P054 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-C5C4F5FC150B62EAB4853E2C430B4E7774B25EF566F25969A34CA92AFAB277E8 | Identik | PATH-50BFCFBDA42C71F9F57849FB3AD533789B9E607026127F6178FB6289EC236872 |
| E18 | P054 | PT038-R02 | PT038 | P045 → P042 → P047 → P054 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-E6638E22D03DEE5293631E19612D725D7DB791A8060B1AF47096AC23209AEA77 | Identik | PATH-59572BD69F6DF75B4453C1209F5EBC2063C874F98156E24B9EB624E7B0B973D4 |
| E19 | P055 | PT038-R02 | PT038 | P045 → P183 → P047 → P055 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-08D131586B3F04E4FC07DEB9DB2535EDCD0834D018DA0F3A90ABAA618DCBAC4C | Identik | PATH-B84A4AC1049BDE606F0617C107B2F5ADE4872CD32E5091888E1755BBD1E75694 |
| E20 | P055 | PT038-R02 | PT038 | P045 → P042 → P047 → P055 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-BAFDAF15052DD59D1D53B4A9040D89024D1DAA6FC4CD1EFF1C21D0323C4F3E01 | Identik | PATH-C2AFD7ACE78F71DC3548762E969292EC0CFBD12C8B964947B6F8376E2B77F3BE |
| E21 | P056 | PT022-R02 | PT022 | P045 → P183 → P047 → P056 (UDD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 | — | FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | Identik | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 |
| E22 | P056 | PT022-R02 | PT022 | P045 → P042 → P047 → P056 (UDD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 | — | FACT-6F95C37503E583F4DB4C9C78FB5A337A2A9E4BA8F4B0C9DDD8630E1955BA6331 | Identik | PATH-BDE2A673279F036E00D3E555D6C039D6980B03FF77C88F706C6C24D48D7E7252 |
| E23 | P168 | PT038-R01 | PT038 | P045 → P168 (D) | target_gender=MALE, generation_distance=1 | — | FACT-CA52F2002EAF05D024E49F1221737E0C961A716D6D03CFFE34ECC9B307A5627F | Identik | PATH-10065D830CB8F47F4832871E7B3936A5CC4E5C7D5EAE05D3E74F1302936FE3FE |
| E24 | P169 | PT038-R01 | PT038 | P045 → P169 (D) | target_gender=MALE, generation_distance=1 | — | FACT-0908DCDCCD7F124C33A9458673A3F05A0E9828B205D116BB8E5F3799A268FED3 | Identik | PATH-279863DFFA7C95D4FE1954FE2D92637E618C52FADE2C9C57C3E7EFB05A6DE688 |
| E25 | P170 | PT022-R01 | PT022 | P045 → P170 (D) | target_gender=FEMALE, generation_distance=1 | — | FACT-1668913A6F7BCB0B5C47E112FA83639EE0853C55479F642E83251A75EBF4F242 | Identik | PATH-B16591EE637A7A203D9F7B4E6B9D345D797F24A717919A0A32E65D78BA21ECE1 |
| E26 | P171 | PT022-R01 | PT022 | P045 → P171 (D) | target_gender=FEMALE, generation_distance=1 | — | FACT-D77182A4809537ED069054CAFA93F88D0CBA156CCDEA097C06CEB06EC28E5B08 | Identik | PATH-C2A3E1F6066A6C5B728BAD5AA3B73B6D9EDFF561E04966001F0D41C61195A993 |
| E27 | P172 | PT038-R01 | PT038 | P045 → P172 (D) | target_gender=MALE, generation_distance=1 | — | FACT-B27A52AC8F74C77C34D5BE63606123A7362B601BF24F7F7308F322B99F5FCF7D | Identik | PATH-53C5E20D71081942B52558F590CC9970831BA8EA53E9B851B1609F45F571F8D2 |
| E28 | P173 | PT022-R01 | PT022 | P045 → P173 (D) | target_gender=FEMALE, generation_distance=1 | — | FACT-32D335F989054EC47034868FF8823BB7C9FD22CA829FA98FCF66DFB25948A0B1 | Identik | PATH-6CE23EA57DEB00548303A844E6CF3F05FF40E97146D7172F76A18EA1BFFDB439 |
| E29 | P174 | PT022-R01 | PT022 | P045 → P174 (D) | target_gender=FEMALE, generation_distance=1 | — | FACT-7F859AB249F395B649D2D22B8EB6D11481563548376AD33E66EC01B41DFCFF55 | Identik | PATH-091492ABE2A2503E0A7D7A2118D7E5A0D49C56B8BEB4265B3CEFDDB692400142 |
| E30 | P175 | PT029-R01 | PT029 | P045 → P168 → P175 (DS) | target_gender=FEMALE, marital_relation=BY_MARRIAGE, generation_distance=1 | — | FACT-0C9268B9C8B5BDA02144839594C35FC7D617309EF677980F9C86A8753379320C | Identik | PATH-D3042B42D9D2A478BC038C894A3352C602F9E2CA3C971A2F9B8B593A045018FD |
| E31 | P176 | PT031-R01 | PT031 | P045 → P168 → P176 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDCHILD | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0 | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 |
| E32 | P176 | PT032-R01 | PT032 | P045 → P168 → P176 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDSON | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0 | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 |
| E33 | P177 | PT031-R01 | PT031 | P045 → P168 → P177 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDCHILD | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6 | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 |
| E34 | P177 | PT032-R01 | PT032 | P045 → P168 → P177 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDSON | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6 | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 |
| E35 | P178 | PT031-R01 | PT031 | P045 → P168 → P178 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDCHILD | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949 | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 |
| E36 | P178 | PT032-R01 | PT032 | P045 → P168 → P178 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDSON | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949 | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 |
| E37 | P179 | PT044-R01 | PT044 | P045 → P170 → P179 (DS) | target_gender=MALE, marital_relation=BY_MARRIAGE, generation_distance=1 | — | FACT-C0DC0CEBFE0E55966757B4D6D13F4AD530A2A7E20DF213DF93D4678C2D9855AB | Identik | PATH-E68102E8DDE67F10F84BD2DB539EB8FA0380BAB5409CCC4EEBCEB2838A4A41A4 |
| E38 | P180 | PT031-R01 | PT031 | P045 → P170 → P180 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDCHILD | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56 | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC |
| E39 | P180 | PT032-R01 | PT032 | P045 → P170 → P180 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDSON | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56 | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC |
| E40 | P181 | PT031-R01 | PT031 | P045 → P170 → P181 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDCHILD | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7 | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 |
| E41 | P181 | PT032-R01 | PT032 | P045 → P170 → P181 (DD) | target_gender=MALE, generation_distance=2 | — | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDSON | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7 | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 |
| E42 | P182 | PT031-R01 | PT031 | P045 → P170 → P182 (DD) | target_gender=FEMALE, generation_distance=2 | — | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDCHILD | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473 | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE |
| E43 | P182 | PT033-R01 | PT033 | P045 → P170 → P182 (DD) | target_gender=FEMALE, generation_distance=2 | — | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDDAUGHTER | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473 | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE |
| E44 | P183 | PT012-R01 | PT012 | P045 → P183 (U) | target_gender=FEMALE, lineage=MATERNAL, marital_relation=NONE, generation_distance=1 | — | FACT-28709D5B0D75A6F3F3E97ADD4E9964530EAC80DC60F18A976DAD73C24F75DBA1 | Identik | PATH-2CD4791EAFB2B67F7D71C2A2A37B9056BC6D76411553D7EE85DF55AB48497BC2 |
| E45 | P185 | PT013-R01 | PT013 | P045 → P042 → P185 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | Identik | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D |
| E46 | P185 | PT013-R01 | PT013 | P045 → P183 → P185 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-05A8549C11B6000040C63EE027B3DBAB640C7AE610AE60B3F74B2F2B7B5C0E1A | Identik | PATH-DFB41E3AE8E6C4B40899EF1C7119AAD1C1A09D885E0778E9F8FDA4B661F2D40E |
| E47 | P186 | PT013-R01 | PT013 | P045 → P183 → P186 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-83577F66E05901D7BDE7EAD7F2D248A94B3DFAA0274EB7F80C7CC6DD0498DE5C | Identik | PATH-17967DCE19552EB3ABEC9202536130BB8BFF0F066B7F35706CC6179B96A1F3ED |
| E48 | P186 | PT013-R01 | PT013 | P045 → P042 → P186 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-5B7E27DEE2BF97B9C24E034B61D874AF0D37102DA1CEB0541B69F4F93C9BDAFC | Identik | PATH-FF38BD6E58DE789B33E535859026A976B8654AA3D2130931375912497EA6448F |
| E49 | P187 | PT013-R01 | PT013 | P045 → P042 → P187 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-D0417BD8038DBA19D24A70AE92267E30ACA95275EAA51DC464E7EC9EB087BEDB | Identik | PATH-3429DC9CD4E7E096382DCC2495B9BD1BE30D38E9CE66DDC4DE0775D73E5C782C |
| E50 | P188 | PT013-R01 | PT013 | P045 → P042 → P188 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-D6E433978B5F90F4DF16D8D84F316836CE8D048870C934060F6373318D2ECF23 | Identik | PATH-9E3BF02F15418DF39B5529BCE822A0C5EEBD78B37D0B5BAD8B93B265CBA8C988 |
| E51 | P189 | PT013-R01 | PT013 | P045 → P042 → P189 (UD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=0, same_clan=True | — | FACT-DDFFDE9C165C99D504D814424DBBDD59E45D701CDA3A9B72F403EC9881FD907E | Identik | PATH-F6224FD2AFD6C298405557FFCEE6E1B31A419808791903FE83465C0C4323E896 |
| E52 | P191 | PT023-R01 | PT023 | P045 → P042 → P187 → P191 (UDD) | ego_gender=MALE, target_gender=MALE, generation_distance=1 | — | FACT-18B171711FC9F6E30C539B50567C698550A365B9140AC3898D817DF2CAF23A32 | Identik | PATH-6147852BB0022D49E7641580D79EFB2108080C6449B8E901D364C3B4AD998662 |
| E53 | P192 | PT030-R01 | PT030 | P045 → P042 → P187 → P192 (UDD) | ego_gender=MALE, target_gender=FEMALE, generation_distance=1 | — | FACT-8DDDACE9620DC8E3C8EE556197497E31724B05A124BDD2D9ED8E27064F0FCEFA | Identik | PATH-48BA35F3BD64E6390B6AFFDB5D683DD16F316059BCC680F93645A7F543FAC383 |

## 5. Pengelompokan dan pemeriksaan konflik

Kelompok di bawah saling beririsan. Kelengkapan teknis, persaingan kandidat, dan kebutuhan validasi adat menjawab pertanyaan yang berbeda.

| Pertanyaan | Hasil |
|---|---|
| Evidence teknis lengkap | 41/41 pasangan. Seluruh 53 hit terhubung ke fakta adaptasi, fakta retrieval, dan sisi graf. |
| Satu pasangan, beberapa rule_id dengan istilah berbeda | 6 pasangan: P176, P177, P178, P180, P181, P182. Satu jalur per pasangan memberi dua kode cucu. |
| Beberapa jalur menghasilkan istilah sama | 6 pasangan: P053, P054, P055, P056, P185, P186. Dua jalur melewati orang tua bersama yang berbeda. |
| Dua jalur berbeda menghasilkan istilah berbeda | 0/41. Perbedaan istilah pada enam pasangan cucu berasal dari jalur yang sama. |
| Aturan nonaktif / unresolved / status selain CONFIRMED | 0 dari 53 hit. Tidak ditemukan pasangan dengan istilah terpilih tanpa hit pendukung. |
| Prioritas sapaan untuk validasi pakar | Enam pasangan cucu dan lima pasangan Ito (P185, P186, P187, P188, P189) dibahas di bawah. P036 merupakan pembanding di luar 41 hasil. |

| Target | Bukti dan rule_id | Interpretasi |
|---|---|---|
| P053 | E15 PT038-R02 → Anak; E16 PT038-R02 → Anak | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |
| P054 | E17 PT038-R02 → Anak; E18 PT038-R02 → Anak | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |
| P055 | E19 PT038-R02 → Anak; E20 PT038-R02 → Anak | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |
| P056 | E21 PT022-R02 → Boru; E22 PT022-R02 → Boru | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |
| P176 | E31 PT031-R01 → Pahompu; E32 PT032-R01 → Pahompu Baoa | PT031 umum dan PT032 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P177 | E33 PT031-R01 → Pahompu; E34 PT032-R01 → Pahompu Baoa | PT031 umum dan PT032 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P178 | E35 PT031-R01 → Pahompu; E36 PT032-R01 → Pahompu Baoa | PT031 umum dan PT032 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P180 | E38 PT031-R01 → Pahompu; E39 PT032-R01 → Pahompu Baoa | PT031 umum dan PT032 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P181 | E40 PT031-R01 → Pahompu; E41 PT032-R01 → Pahompu Baoa | PT031 umum dan PT032 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P182 | E42 PT031-R01 → Pahompu; E43 PT033-R01 → Pahompu Boru | PT031 umum dan PT033 spesifik pada path_id yang sama. Resolver memilih istilah spesifik. |
| P185 | E45 PT013-R01 → Ito; E46 PT013-R01 → Ito | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |
| P186 | E47 PT013-R01 → Ito; E48 PT013-R01 → Ito | Dua path_id berbeda menunjuk aturan dan istilah yang sama; keduanya tetap terlihat. |

**Kebijakan sapaan saudara.** Untuk P185 dan P186, birthOrder dari P042 adalah 1 dan 2; ego adalah 3. P187, P188, dan P189 masing-masing 8, 10, dan 13. Kelimanya perempuan dan semarga dengan P045. Mapper _map_sibling memilih SAME_CLAN_OPPOSITE_GENDER ketika gender berbeda, sehingga PT013-R01 (Ito) muncul. Kode OLDER_SISTER/YOUNGER_SISTER yang dapat memicu PT018-R01/PT019-R01 tidak terbentuk dari fakta tersebut. Pada tujuh adik laki-laki, mapper memilih YOUNGER_BROTHER (PT021-R01); kode generik YOUNGER_SIBLING (PT017-R01) tidak ikut dihasilkan. Ini menjelaskan mengapa ada satu kandidat pada hasil tersebut walau data usia tersedia. Pemilik domain perlu menentukan apakah sapaan usia sebaiknya juga tampil sebagai alternatif.

**Kelengkapan evidence vs kelengkapan atribut.** Delapan target tidak mempunyai angka generasi pada node: P175, P179, P180, P181, P182, P183, P191, P192. Jarak generasi pada kasus ini ditopang oleh sisi graf. Pada 33 target lainnya, selisih absolut properti generasi dari ego juga sesuai. Perbandingan usia pada enam paman memakai urutan lahir relatif terhadap P042 (ayah ego), sedangkan pada tujuh saudara laki-laki memakai P045 sebagai pembanding. Nilai tiap sisi tercantum di register.

**Pembanding di luar inventaris.** P036 adalah satu-satunya AMBIGUOUS. Pada jalur U–U yang sama, PT001-R01 menghasilkan Oppung Doli dan PT034-R01 menghasilkan Opung Suhut. Tidak ada term_id terpilih. Kasus ini tidak dihitung sebagai salah satu dari enam pasangan cucu atau 41 MATCH_FOUND.

| Ref | Target | Rule | Istilah (ID) | Jalur node | Kondisi teramati | birthOrder dari orang tua bersama | fact_id | source_fact_id | path_id |
|---|---|---|---|---|---|---|---|---|---|
| E54 | P036 | PT001-R01 | PT001 | P045 → P042 → P036 (UU) | target_gender=MALE, lineage=PATERNAL, generation_distance=2 | — | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::GRANDFATHER | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448 | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA |
| E55 | P036 | PT034-R01 | PT034 | P045 → P042 → P036 (UU) | target_gender=MALE, lineage=PATERNAL, generation_distance=2 | — | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::PATERNAL_GRANDPARENT | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448 | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA |

## 6. Temuan bug dan batas validasi

**Pattern Engine:** tidak ditemukan kode hubungan yang bertentangan dengan sisi pendukung pada 41 keputusan. Prioritas gender/usia untuk saudara adalah perilaku mapper yang perlu ditinjau pemilik domain. Graf yang tersedia tidak dapat menunjukkan bahwa semua bentuk sapaan alternatif telah terimplementasi.

**Rule Engine:** evaluasi ulang semua aturan aktif pada fakta adaptasi menghasilkan pasangan (fact_id, rule_id) yang sama dengan evidence aktual. Resolver menerapkan keluarga spesifisitas PT031/PT032/PT033 pada enam pasangan cucu dan mempertahankan kedua kandidat di setiap hasil. Tidak ditemukan keputusan final tanpa aturan yang memenuhi kondisi.

**Evidence Aggregator:** tidak ditemukan hit tambahan, hit hilang, path_id asing, ataupun pencampuran dua jalur independen pada sampel ini. Jumlah jalur, fakta, dan aturan memiliki arti berbeda. Misalnya, satu jalur cucu mendukung dua aturan, sementara satu aturan anak saudara dapat didukung dua jalur.

## 7. Verifikasi akhir dan rekomendasi

Seluruh **211 acceptance tests lulus** dengan perintah `python -B -m pytest -q -p no:cacheprovider`. Suite luring ini dijalankan terpisah dari audit graf aktual. Sidik SHA-256 data Person beserta sisi keluarga yang dibaca identik sebelum dan sesudah putaran audit: `bb1b10b44ce766b1669d6a375a5ee95d69c5c6c5a3569fd763ab98ce4de25216`. Sidik TERMS dan RULES: `f250397a9a8a93c80f58be19d17df4ff1f87245ae9c01d72152ca07e4eaa3e4f`. Operasi terhadap Neo4j menggunakan sesi READ_ACCESS. Satu-satunya keluaran proyek adalah laporan ini.

**Tindak lanjut teknis.** Tidak ditemukan bug yang memerlukan perubahan pada tiga komponen untuk 41 hasil ini. Pertahankan pasangan cucu dan pasangan dua jalur sebagai kasus regresi tersendiri untuk memeriksa pilihan utama, alternatif, dan keterlacakan evidence secara terpisah. Investigasi sepuluh kegagalan retrieval dalam pekerjaan terpisah bila cakupan pasangan diperluas.

**Keputusan pemilik domain.** Prioritaskan konfirmasi tentang Ito versus sapaan usia untuk lima saudara perempuan semarga; apakah istilah umum cucu tetap ditampilkan bersama istilah spesifik; dan bagaimana memilih sapaan kakek berdasarkan gender serta pihak keluarga pada P036. Bila pemilik tarombo memiliki informasi kekerabatan tambahan, verifikasikan pula bahwa sisi yang tercatat sesuai dengan riwayat keluarga. Cakupan sumber dokumentasi tidak dipakai sebagai filter individu.
