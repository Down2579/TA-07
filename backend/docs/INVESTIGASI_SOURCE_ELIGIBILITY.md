# Investigasi source eligibility TuturIn v4.0

**23 November 2026 · Database partuturan · Ego P045 (Lumbantoruan)**

**Kesimpulan.** Angka 22 pada audit sebelumnya menghitung ID aturan yang berbeda. Pengulangan pipeline untuk 241 target menghasilkan 70 evaluasi dengan kode relasi relevan, dari 55 fakta adaptasi untuk 42 target. Seluruhnya menghasilkan SOURCE_NOT_ELIGIBLE. Nilai marga pada kedua ujung jalur cocok dengan properti node. Sumber punguan eksplisit tidak terisi, sehingga evaluator membandingkan himpunan marga ego dan target terhadap dua label sumber yang didukung. Irisannya selalu kosong. Persetujuan adat tentang pemetaan label marga dan makna sumber masih diperlukan.

## 1. Metode dan cakupan pengukuran

Kueri Neo4j berjalan melalui sesi READ_ACCESS. Dari P045, seluruh 241 target dalam komponen keluarga diproses dengan batas aplikasi. Pengamat dalam memori memanggil evaluate_rule asli dan mencatat hasil kembalian; fungsi _relationship_matches yang sama dipakai sesudahnya untuk mengidentifikasi kode relevan. Tidak ada penggantian fakta ataupun hasil evaluator. Untuk setiap baris relevan, fact_id adaptasi ditautkan melalui source_fact_id ke fakta retrieval; path_id dan kedua marga diperiksa terhadap jalur tersebut dan pembacaan independen properti Person.marga.

Terdapat 3.685 penolakan teknis = 55 fakta × 67 aturan aktif. Sebanyak 70 memiliki kode relevan dan 3.615 lainnya berbeda kode. Semuanya berhenti pada pemeriksaan sumber karena tahap ini mendahului pemeriksaan hubungan. Tidak ada evidence kecocokan dari baris penolakan. ID jalur di laporan adalah jalur masukan. Status pasangan pada putaran standar: INCOMPLETE = 46, NO_GRAPH_FACTS = 143, PIPELINE_FAILED = 10, RULES_NOT_ELIGIBLE = 42.

## 2. Alur data dan titik keputusan

| Lapisan / kode | Perilaku yang dibuktikan |
|---|---|
| config.py · GraphConfig; graph/family_retriever.py · FamilyRetriever._normalize_person, _normalize_path, _create_fact | Konfigurasi memilih properti marga. Retriever mengembalikan marga node, urutan node/sisi, fact_id, path_id, dan retrieval_source=NEO4J. Ini asal teknis rekaman. |
| analyzer/relationship_analyzer.py · RelationshipAnalyzer._classify_fact | ego = nodes[0], target = nodes[-1]. ego_clan dan target_clan berasal dari marga kedua endpoint. same_clan membandingkan keduanya sesudah trim/casefold; nilainya None bila salah satu kosong. Node ibu dapat muncul pada suatu jalur, tetapi tidak diproyeksikan sebagai mother_clan. |
| analyzer/birth_order_analyzer.py · analyze_analysis; engine/relationship_code_mapper.py · map_fact, _map_sibling, _map_parent_sibling, _map_parent_sibling_child | Urutan lahir memperkaya fakta. Mapper membawa fakta dan memilih kode dari pola, lineage, gender, serta bukti keluarga. Untuk saudara berlainan gender, _map_sibling memeriksa klaim kesamaan marga. |
| engine/inference_engine.py · InferenceEngine._adapt_fact, infer | Meneruskan ego_clan, target_clan, same_clan dan provenance. source diambil dari source atau punguan pada fakta. retrieval_source atau provenance.source tidak dipakai sebagai punguan. Fakta hasil ekspansi bisa memiliki fact_id turunan pada jalur yang sama. |
| tuturin_rule_engine.py · normalize_source, FactValidator.validate | Mengenal antara lain alias Punguan Manurung dan Punguan Sihombing. Jika dua marga terisi, validator memeriksa same_clan terhadap kedua endpoint. Tidak ada alias Lumbantoruan → Sihombing di sini. |
| tuturin_rule_engine.py · RuleEvaluator._source_eligible dan evaluate_rule | Setelah pemeriksaan enabled, unresolved dan pending, evaluate_rule mengembalikan SOURCE_NOT_ELIGIBLE jika _source_eligible bernilai False. Pemeriksaan kode hubungan dan kondisi seperti gender, lineage, same_clan dan jarak generasi belum dijalankan pada titik return ini. |
| pipeline/inference_pipeline.py · InferencePipeline.run | Hanya hasil retrieval sukses diteruskan ke analyzer. InferenceEngine mengembalikan hasil master dan ringkasan evidence. Status per aturan berbeda tingkat dari RULES_NOT_ELIGIBLE per pasangan. |

**Dua cabang kelayakan.** Jika fact.source terisi, daftar sumber fakta harus beririsan dengan sources aturan dan sources istilah, masing-masing bila ditentukan. Jika kosong, evaluator menggunakan konstanta global SUPPORTED_SOURCES dan marga endpoint yang diketahui. Himpunan marga yang kosong sama sekali diloloskan; himpunan terisi tanpa irisan ditolak. Pada master saat ini kedua daftar sumber aturan/istilah identik dengan konstanta global, tetapi ini dua mekanisme kode berbeda. Tidak ada field master tunggal bernama source_clan. Dalam tabel berikut “sumber diharapkan” mengacu pada kedua label yang tersedia, tanpa menetapkan salah satu orang sebagai sumber adat.

## 3. Matriks marga aktual

Kueri independen terhadap orang tua perempuan yang memiliki sisi PARENT_OF menuju P045 mengembalikan satu individu, P183, bermarga Nababan. Kolom mother_clan di seluruh tabel adalah hasil observasi graf itu. Field tersebut absen pada semua 70 fakta evaluasi relevan. Angka di bawah menghitung pemanggilan, bukan jumlah orang.

| ego_clan | target_clan | mother_clan (graf) | ego = target | ibu = target | Irisan sumber | Evaluasi relevan |
|---|---|---|---|---|---|---|
| Lumbantoruan | Aritonang | Nababan | False | False | ∅ | 2 |
| Lumbantoruan | Lumbantoruan | Nababan | True | False | ∅ | 59 |
| Lumbantoruan | Nababan | Nababan | False | True | ∅ | 8 |
| Lumbantoruan | Simanjuntak | Nababan | False | False | ∅ | 1 |

Sebanyak 59 panggilan memiliki same_clan=True tetapi tetap ditolak. Pada delapan panggilan, target semarga dengan ibu dan berbeda marga dengan ego; pemeriksaan sumber tetap menolak. Marga ibu Nababan juga berada di luar kedua label yang terdaftar. Perubahan operand perbandingan belum menyelesaikan persoalan cakupan sumber.

## 4. Perbandingan tiga aturan prioritas dengan Master Data

| ID dan istilah | Kode dan persyaratan master | Pembentukan fakta dan pengamatan |
|---|---|---|
| PT009-R02 · Tulang | MATERNAL_CLAN_MALE; target laki-laki, MATERNAL, same_clan=True, jarak 1. | Deskripsi PT009 menyebut saudara laki-laki ibu atau laki-laki semarga dengan ibu. Operator same_clan membandingkan ego dan target. Mapper kerabat ibu yang merupakan saudara laki-laki menghasilkan MATERNAL_UNCLE; ada registry untuk MATERNAL_CLAN_MALE, tetapi penelusuran kode tidak menemukan cabang penghasil kode itu dari kesamaan marga ibu. |
| PT014-R01 · Lae | MATERNAL_CLAN_MALE_SON; target laki-laki, MATERNAL, jarak 0. Tidak ada kondisi same_clan. | PT014 mencakup anak laki-laki Tulang atau Amangboru; R01 adalah cabang maternal. Mapper anak saudara orang tua memerlukan bukti kekerabatan, sisi maternal dan saudara orang tua laki-laki. Kesamaan target dengan ego maupun ibu tidak membuktikan hubungan anak tersebut. |
| PT015-R01 · Pariban | MATERNAL_CLAN_MALE_DAUGHTER; target perempuan, MATERNAL, jarak 0. Tidak ada kondisi same_clan. | PT015 mendeskripsikan anak perempuan Tulang. Dalam _map_parent_sibling_child, setelah bukti dasar diperiksa, kondisi ego_gender != target_gender mengembalikan SAME_CLAN_OPPOSITE_GENDER sebelum cabang anak paman maternal. Untuk ego laki-laki seperti P045 dan target perempuan, urutan cabang ini berpotensi mencegah kode PT015-R01 pada pola tersebut. Efek simetris berlaku bagi PT014-R01 untuk ego perempuan dan target laki-laki. |

Ketiganya dipanggil pada 55 fakta masing-masing dan ditolak oleh gerbang sumber, tetapi **tidak satu pun menerima fakta dengan kode yang sesuai**. Karena itu, ketiga aturan tidak termasuk 22 rule_id berkode relevan. P131/P132 adalah laki-laki Nababan generasi 15; P133/P134 adalah laki-laki Nababan generasi 16 dan tercatat sebagai calon anak pada audit sebelumnya. Keempat pasangan dengan P045 menghasilkan NO_GRAPH_FACTS pada putaran standar. Tidak ada target anak perempuan yang terverifikasi untuk PT015-R01. Isu same_clan pada Tulang menyangkut rujukan atribut dan definisi domain; isu pada kedua aturan anak juga menyangkut bukti pihak perantara dan urutan pemetaan.

## 5. Diagnosis batas jalur P045 → P061

| Panjang jalur sederhana | Jumlah jalur |
|---|---|
| 4 | 2 |
| 5 | 12 |
| 6 | 36 |
| 7 | 98 |
| 8 | 108 |

P061 bermarga Sianturi. Kueri baca-saja menghitung 256 jalur sederhana (maksimum delapan sisi). _build_path_query mengurutkan menurut panjang, lalu retrieve meminta max_results+1. Pada batas 200, 201 baris cukup untuk mendeteksi pemotongan; 200 jalur kembali sebagai data parsial dengan RESULT_LIMIT_EXCEEDED dan success=False. InferencePipeline.run berhenti sebelum analisis. Tidak ada evaluasi SOURCE_NOT_ELIGIBLE untuk pasangan ini. Panjang merupakan satu-satunya kunci pengurutan sebelum LIMIT, sehingga urutan sesama panjang tidak dijamin.

Untuk membandingkan, satu instance retriever diagnostik dalam memori diberi kapasitas 257. Konfigurasi aplikasi di disk tetap sama. Pemeriksaan mencocokkan ID jalur hasil terbatas dan penuh: 56 jalur tidak masuk sampel 200. Seluruh 56 panjangnya delapan. Pada 256 jalur lengkap, RelationshipAnalyzer menghasilkan nol fakta terklasifikasi, adaptasi menghasilkan nol kandidat, dan pipeline aktual memberi INCOMPLETE. **Batas menghilangkan jalur masukan dan menghentikan pasangan, tetapi tidak ditemukan kandidat relevan yang hilang pada pasangan ini dengan pattern engine saat ini.** Pada pasangan lain, kegagalan retrieval dapat menutup akses ke kandidat; hasil P061 tidak membuktikan sebaliknya.

## 6. Hal yang terbukti dan yang perlu keputusan pakar

| Pertanyaan | Kesimpulan |
|---|---|
| Salah membaca marga dari Neo4j? | Tidak ditemukan selisih antara nilai node, endpoint jalur dan fakta evaluator pada 70 evaluasi relevan. |
| Salah memilih operand? | Untuk fungsi kesamaan endpoint, implementasi konsisten. Untuk makna “semarga dengan ibu” pada PT009, field yang dibandingkan mengacu ke dua orang berbeda dari pasangan ibu–target. Penilaian adatnya terbuka. |
| Struktur fakta cukup? | Fakta dapat membawa sumber/punguan eksplisit, tetapi pada sampel source kosong dan mother_clan absen. Bukti node ibu dalam graf tidak otomatis menjadi atribut fakta atau bukti bahwa seorang target adalah Tulang. |
| Salah konfigurasi? | Semua 67 aturan aktif beserta istilahnya mencantumkan dua sumber yang sama. Penolakan berasal dari perilaku fallback yang terimplementasi. Tidak ada bukti salah URI, timeout, atau RULE_INCLUDE_PENDING sebagai penyebab. |
| Kebijakan yang belum dipastikan | Pemilik domain perlu menentukan makna sources (sumber dokumentasi, batas penerapan, atau afiliasi individu), apakah dan kapan submarga dipetakan ke induk, rujukan kesamaan marga per aturan, dan prioritas bila dua pola sapaan berpotongan. |

## 7. Rekomendasi tanpa perubahan aturan

1. Pertahankan pemisahan antara sumber teknis NEO4J, sumber validasi aturan, serta marga ego, target dan ibu. Tambahkan jejak diagnostik yang mencatat cabang sumber, operand, normalisasi dan hasil irisan bila perubahan diagnostik kelak disetujui.
2. Minta pakar memberi contoh positif dan negatif terverifikasi bagi tiga aturan maternal, termasuk marga rujukan, hubungan perantara, serta gender ego. Jangan menambahkan alias submarga atau menjadikan target sebagai acuan tanpa keputusan tersebut.
3. Setelah keputusan domain, uji sebagai kontrak terpisah: pemilihan sumber, identitas ibu, perbandingan yang dimaksud, dan urutan prioritas mapper. Pertimbangkan pelaporan khusus “data sumber belum diketahui” untuk marga kosong.
4. Pertahankan status eksplisit untuk retrieval parsial. Ukur pemotongan per pasangan sebelum mengusulkan perubahan strategi pencarian; menaikkan batas pada P061 tidak menghasilkan kandidat.

## Lampiran A · Seluruh 70 evaluasi berkode relevan

Setiap baris berasal dari satu panggilan evaluator. Kolom perbandingan menyatakan ego=target lalu ibu=target. R0 berarti source absen, himpunan {ego_clan,target_clan} terisi, dan irisannya dengan sumber yang diharapkan kosong; hasil evaluator persis SOURCE_NOT_ELIGIBLE. Alasan ini berlaku sebelum syarat relasi, usia, gender atau same_clan diperiksa.

| rule_id | fact_id dievaluasi | path_id | ego_id | target_id | ego_clan | target_clan | mother_clan (graf) | sumber diharapkan | ego=target / ibu=target | alasan |
|---|---|---|---|---|---|---|---|---|---|---|
| PT001-R01 | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::GRANDFATHER | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | P045 | P036 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT005-R01 | FACT-A338F171ADE086421D1DC38933D42620289D5107A055ED81FACEF3E4076EAB1B | PATH-819C3E412466B1C830EEA69F764B8C31C07281652F75C8D8CA99DDA3B01A7F4E | P045 | P038 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT005-R01 | FACT-8DE0E618961A99C22D6FA0DC18EF94997E0247E1DBACD488B5F62C2EF8CE9FF1 | PATH-CEF1F06E11C2D880CD48BDDAE85279A54747A7BDD89B1111AB5D50E766F24685 | P045 | P039 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT005-R01 | FACT-19DA2796B5A1F83D76B8C6BB069526D66FA31A453B142CADF101C8696EFF7E34 | PATH-04722AC1771A1BFA8948AF18324767948F828AD06B4F2E673D81DE0F84372253 | P045 | P040 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT005-R01 | FACT-96400F7EB48A9EF8EF6A78332FAD2ABDA380BB16358AD93B42BE1DE0BBFC252E | PATH-C17457C12C64AC458CB7D742C99C0A0CF0574015E5F9D6D9C8776D442B74C646 | P045 | P041 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT006-R01 | FACT-C9E7C901F3E2B79026573394B1DC34139A9E7A4E29F3A14DDB10F2CED5A4A6A4 | PATH-081EA577D0A26C11006A29222B2F2F4659CC7E59867036B45210BB78B69E2FDE | P045 | P043 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT006-R01 | FACT-B16996921C8850C671A6FF28E68F01D6B118EA2A2254F4CF51B25CB967F3B882 | PATH-B894581232DA06488FD3C53FA197424E7E23F3B5D8BFFE50BEC869F347623499 | P045 | P044 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT011-R01 | FACT-F6D90CC46BEDB89C0D30358041BB98E6C41BEE8E175E6693DBF37A1C8FD69AE0 | PATH-1CA885CFF619072BD4B13E7D173B25FEF44070E884513BBA348237A181872833 | P045 | P042 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT012-R01 | FACT-28709D5B0D75A6F3F3E97ADD4E9964530EAC80DC60F18A976DAD73C24F75DBA1 | PATH-2CD4791EAFB2B67F7D71C2A2A37B9056BC6D76411553D7EE85DF55AB48497BC2 | P045 | P183 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT013-R01 | FACT-05A8549C11B6000040C63EE027B3DBAB640C7AE610AE60B3F74B2F2B7B5C0E1A | PATH-DFB41E3AE8E6C4B40899EF1C7119AAD1C1A09D885E0778E9F8FDA4B661F2D40E | P045 | P185 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D | P045 | P185 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-5B7E27DEE2BF97B9C24E034B61D874AF0D37102DA1CEB0541B69F4F93C9BDAFC | PATH-FF38BD6E58DE789B33E535859026A976B8654AA3D2130931375912497EA6448F | P045 | P186 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-83577F66E05901D7BDE7EAD7F2D248A94B3DFAA0274EB7F80C7CC6DD0498DE5C | PATH-17967DCE19552EB3ABEC9202536130BB8BFF0F066B7F35706CC6179B96A1F3ED | P045 | P186 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-D0417BD8038DBA19D24A70AE92267E30ACA95275EAA51DC464E7EC9EB087BEDB | PATH-3429DC9CD4E7E096382DCC2495B9BD1BE30D38E9CE66DDC4DE0775D73E5C782C | P045 | P187 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-D6E433978B5F90F4DF16D8D84F316836CE8D048870C934060F6373318D2ECF23 | PATH-9E3BF02F15418DF39B5529BCE822A0C5EEBD78B37D0B5BAD8B93B265CBA8C988 | P045 | P188 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R01 | FACT-DDFFDE9C165C99D504D814424DBBDD59E45D701CDA3A9B72F403EC9881FD907E | PATH-F6224FD2AFD6C298405557FFCEE6E1B31A419808791903FE83465C0C4323E896 | P045 | P189 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-05A8549C11B6000040C63EE027B3DBAB640C7AE610AE60B3F74B2F2B7B5C0E1A | PATH-DFB41E3AE8E6C4B40899EF1C7119AAD1C1A09D885E0778E9F8FDA4B661F2D40E | P045 | P185 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D | P045 | P185 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-5B7E27DEE2BF97B9C24E034B61D874AF0D37102DA1CEB0541B69F4F93C9BDAFC | PATH-FF38BD6E58DE789B33E535859026A976B8654AA3D2130931375912497EA6448F | P045 | P186 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-83577F66E05901D7BDE7EAD7F2D248A94B3DFAA0274EB7F80C7CC6DD0498DE5C | PATH-17967DCE19552EB3ABEC9202536130BB8BFF0F066B7F35706CC6179B96A1F3ED | P045 | P186 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-D0417BD8038DBA19D24A70AE92267E30ACA95275EAA51DC464E7EC9EB087BEDB | PATH-3429DC9CD4E7E096382DCC2495B9BD1BE30D38E9CE66DDC4DE0775D73E5C782C | P045 | P187 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-D6E433978B5F90F4DF16D8D84F316836CE8D048870C934060F6373318D2ECF23 | PATH-9E3BF02F15418DF39B5529BCE822A0C5EEBD78B37D0B5BAD8B93B265CBA8C988 | P045 | P188 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT013-R02 | FACT-DDFFDE9C165C99D504D814424DBBDD59E45D701CDA3A9B72F403EC9881FD907E | PATH-F6224FD2AFD6C298405557FFCEE6E1B31A419808791903FE83465C0C4323E896 | P045 | P189 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-C3CD200CE70379AF1C15949A4E98F94E04DC16B7B060C913B29EC52FFD1A49FA | PATH-326FFC6DA9753B8E3CDF1E7A72211035A20A87EC762AB8F65E407459B6181519 | P045 | P046 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-120A470A7E85F25DEE0B5B6FE6820A8E124E352A88344B0EF987BAC17FE2FB53 | PATH-8EEC21FB52FDCC9CD367C5819EA1C659B44D25F444D84E8FB67BB62585A25446 | P045 | P047 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-F464C0A4F80A9CFAC7234F8DB2E69432611F5EECBB0064232BC2D92024F6DD53 | PATH-7F64C48E6F4521CC337557D6E23BE66D9EB3E5D0FC74480D1BFD1CF7BDEC95FF | P045 | P048 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-C0BD0C39B8E9390269A239E037DBFD244CE6E8660A6BBBF85829FC46891A3281 | PATH-3C47A50558A91DD8D6DE714D5AB78B278CD409FAD31338EA422CF0A47B6B776B | P045 | P049 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-F61BFD315B496BF6A88D8D9FCE6D1F7247B9830259ED55676F6AD3B668E5D180 | PATH-EE8123A3F15240EB788146F3AB46C02F6B98E1CEDF7A606EFC1C46A66B8AB994 | P045 | P050 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-B75EA9160E9DE9442774440E711EB1EB9599A42535010F83036BAE35D629BD2E | PATH-ABDF4534C8751ECC66874A988ADA4F203660679F07A3288E8EE412B1CB5CCA84 | P045 | P051 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT021-R01 | FACT-371330C7A6BA71AE6A407A4F927500E484F883D33F71BEFF5DF622C591A536ED | PATH-D7C4122F96D0C1014BA6B9C3B95F06CAB9E5BE0F32D35CAEB1BD6FA94E8F4337 | P045 | P052 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R01 | FACT-1668913A6F7BCB0B5C47E112FA83639EE0853C55479F642E83251A75EBF4F242 | PATH-B16591EE637A7A203D9F7B4E6B9D345D797F24A717919A0A32E65D78BA21ECE1 | P045 | P170 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R01 | FACT-D77182A4809537ED069054CAFA93F88D0CBA156CCDEA097C06CEB06EC28E5B08 | PATH-C2A3E1F6066A6C5B728BAD5AA3B73B6D9EDFF561E04966001F0D41C61195A993 | P045 | P171 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R01 | FACT-32D335F989054EC47034868FF8823BB7C9FD22CA829FA98FCF66DFB25948A0B1 | PATH-6CE23EA57DEB00548303A844E6CF3F05FF40E97146D7172F76A18EA1BFFDB439 | P045 | P173 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R01 | FACT-7F859AB249F395B649D2D22B8EB6D11481563548376AD33E66EC01B41DFCFF55 | PATH-091492ABE2A2503E0A7D7A2118D7E5A0D49C56B8BEB4265B3CEFDDB692400142 | P045 | P174 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R02 | FACT-6F95C37503E583F4DB4C9C78FB5A337A2A9E4BA8F4B0C9DDD8630E1955BA6331 | PATH-BDE2A673279F036E00D3E555D6C039D6980B03FF77C88F706C6C24D48D7E7252 | P045 | P056 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT022-R02 | FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 | P045 | P056 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT023-R01 | FACT-18B171711FC9F6E30C539B50567C698550A365B9140AC3898D817DF2CAF23A32 | PATH-6147852BB0022D49E7641580D79EFB2108080C6449B8E901D364C3B4AD998662 | P045 | P191 | Lumbantoruan | Aritonang | Nababan | MANURUNG, SIHOMBING | tidak / tidak | R0 |
| PT029-R01 | FACT-0C9268B9C8B5BDA02144839594C35FC7D617309EF677980F9C86A8753379320C | PATH-D3042B42D9D2A478BC038C894A3352C602F9E2CA3C971A2F9B8B593A045018FD | P045 | P175 | Lumbantoruan | Simanjuntak | Nababan | MANURUNG, SIHOMBING | tidak / tidak | R0 |
| PT030-R01 | FACT-8DDDACE9620DC8E3C8EE556197497E31724B05A124BDD2D9ED8E27064F0FCEFA | PATH-48BA35F3BD64E6390B6AFFDB5D683DD16F316059BCC680F93645A7F543FAC383 | P045 | P192 | Lumbantoruan | Aritonang | Nababan | MANURUNG, SIHOMBING | tidak / tidak | R0 |
| PT031-R01 | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDCHILD | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | P045 | P176 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT031-R01 | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDCHILD | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 | P045 | P177 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT031-R01 | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDCHILD | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 | P045 | P178 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT031-R01 | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDCHILD | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC | P045 | P180 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT031-R01 | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDCHILD | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 | P045 | P181 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT031-R01 | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDCHILD | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE | P045 | P182 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT032-R01 | FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDSON | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | P045 | P176 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT032-R01 | FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDSON | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 | P045 | P177 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT032-R01 | FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDSON | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 | P045 | P178 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT032-R01 | FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDSON | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC | P045 | P180 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT032-R01 | FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDSON | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 | P045 | P181 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT033-R01 | FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDDAUGHTER | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE | P045 | P182 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |
| PT034-R01 | FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::PATERNAL_GRANDPARENT | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | P045 | P036 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R01 | FACT-CA52F2002EAF05D024E49F1221737E0C961A716D6D03CFFE34ECC9B307A5627F | PATH-10065D830CB8F47F4832871E7B3936A5CC4E5C7D5EAE05D3E74F1302936FE3FE | P045 | P168 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R01 | FACT-0908DCDCCD7F124C33A9458673A3F05A0E9828B205D116BB8E5F3799A268FED3 | PATH-279863DFFA7C95D4FE1954FE2D92637E618C52FADE2C9C57C3E7EFB05A6DE688 | P045 | P169 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R01 | FACT-B27A52AC8F74C77C34D5BE63606123A7362B601BF24F7F7308F322B99F5FCF7D | PATH-53C5E20D71081942B52558F590CC9970831BA8EA53E9B851B1609F45F571F8D2 | P045 | P172 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-810C11CC6F1C461BD213D76D7C8CD5176264B9B29E5F2E192A7B98FC90FB7039 | PATH-128C98EB00F60148265E0AFF4CEF74464CA25BE5342AD71605DDDABD1594A849 | P045 | P053 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A | P045 | P053 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-C5C4F5FC150B62EAB4853E2C430B4E7774B25EF566F25969A34CA92AFAB277E8 | PATH-50BFCFBDA42C71F9F57849FB3AD533789B9E607026127F6178FB6289EC236872 | P045 | P054 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-E6638E22D03DEE5293631E19612D725D7DB791A8060B1AF47096AC23209AEA77 | PATH-59572BD69F6DF75B4453C1209F5EBC2063C874F98156E24B9EB624E7B0B973D4 | P045 | P054 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-08D131586B3F04E4FC07DEB9DB2535EDCD0834D018DA0F3A90ABAA618DCBAC4C | PATH-B84A4AC1049BDE606F0617C107B2F5ADE4872CD32E5091888E1755BBD1E75694 | P045 | P055 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT038-R02 | FACT-BAFDAF15052DD59D1D53B4A9040D89024D1DAA6FC4CD1EFF1C21D0323C4F3E01 | PATH-C2AFD7ACE78F71DC3548762E969292EC0CFBD12C8B964947B6F8376E2B77F3BE | P045 | P055 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-810C11CC6F1C461BD213D76D7C8CD5176264B9B29E5F2E192A7B98FC90FB7039 | PATH-128C98EB00F60148265E0AFF4CEF74464CA25BE5342AD71605DDDABD1594A849 | P045 | P053 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A | P045 | P053 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-C5C4F5FC150B62EAB4853E2C430B4E7774B25EF566F25969A34CA92AFAB277E8 | PATH-50BFCFBDA42C71F9F57849FB3AD533789B9E607026127F6178FB6289EC236872 | P045 | P054 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-E6638E22D03DEE5293631E19612D725D7DB791A8060B1AF47096AC23209AEA77 | PATH-59572BD69F6DF75B4453C1209F5EBC2063C874F98156E24B9EB624E7B0B973D4 | P045 | P054 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-08D131586B3F04E4FC07DEB9DB2535EDCD0834D018DA0F3A90ABAA618DCBAC4C | PATH-B84A4AC1049BDE606F0617C107B2F5ADE4872CD32E5091888E1755BBD1E75694 | P045 | P055 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT039-R01 | FACT-BAFDAF15052DD59D1D53B4A9040D89024D1DAA6FC4CD1EFF1C21D0323C4F3E01 | PATH-C2AFD7ACE78F71DC3548762E969292EC0CFBD12C8B964947B6F8376E2B77F3BE | P045 | P055 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT040-R01 | FACT-6F95C37503E583F4DB4C9C78FB5A337A2A9E4BA8F4B0C9DDD8630E1955BA6331 | PATH-BDE2A673279F036E00D3E555D6C039D6980B03FF77C88F706C6C24D48D7E7252 | P045 | P056 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT040-R01 | FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 | P045 | P056 | Lumbantoruan | Lumbantoruan | Nababan | MANURUNG, SIHOMBING | ya / tidak | R0 |
| PT044-R01 | FACT-C0DC0CEBFE0E55966757B4D6D13F4AD530A2A7E20DF213DF93D4678C2D9855AB | PATH-E68102E8DDE67F10F84BD2DB539EB8FA0380BAB5409CCC4EEBCEB2838A4A41A4 | P045 | P179 | Lumbantoruan | Nababan | Nababan | MANURUNG, SIHOMBING | tidak / ya | R0 |

## Lampiran B · Rekonsiliasi seluruh penolakan termasuk kode berbeda

Tabel berikut adalah representasi lengkap tanpa mengulang 3.685 baris. **Setiap** fakta di tabel menerima R0 dari **setiap** rule_id dalam daftar berikut, yang diverifikasi dari catatan setiap pemanggilan. Dengan menggabungkan satu baris dan satu rule_id, seluruh kolom dapat dipulihkan. Konstanta setiap baris: ego_id=P045, mother_clan graf=Nababan, sumber diharapkan=MANURUNG/SIHOMBING, source eksplisit kosong, irisan sumber kosong. Tidak ada rule_id pending/nonaktif di dalam daftar. Kolom terakhir menunjukkan subset berkode relevan, yang dirinci pada Lampiran A.

PT001-R01, PT002-R01, PT003-R01, PT004-R01, PT005-R01, PT005-R02, PT006-R01, PT006-R02, PT007-R01, PT007-R02, PT008-R01, PT008-R02, PT009-R01, PT009-R02, PT010-R01, PT011-R01, PT012-R01, PT013-R01, PT013-R02, PT013-R03, PT014-R01, PT014-R02, PT015-R01, PT016-R01, PT016-R02, PT016-R03, PT017-R01, PT017-R02, PT017-R03, PT018-R01, PT018-R02, PT018-R03, PT019-R01, PT019-R02, PT019-R03, PT020-R01, PT020-R02, PT020-R03, PT021-R01, PT021-R02, PT021-R03, PT022-R01, PT022-R02, PT023-R01, PT024-R01, PT025-R01, PT026-R01, PT027-R01, PT028-R01, PT029-R01, PT030-R01, PT031-R01, PT032-R01, PT033-R01, PT034-R01, PT035-R01, PT038-R01, PT038-R02, PT039-R01, PT039-R02, PT040-R01, PT040-R02, PT041-R01, PT042-R01, PT043-R01, PT044-R01, PT044-R02.

| fact_id | path_id | target_id | ego_clan | target_clan | ego=target / ibu=target | Penolakan | rule_id berkode relevan |
|---|---|---|---|---|---|---|---|
| FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::GRANDFATHER | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | P036 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT001-R01 |
| FACT-70F70DACB51D7E68EEAA408CEA6126E6B5F1A1234A2D01172D95BE543FC20448::CANDIDATE::PATERNAL_GRANDPARENT | PATH-6B337E5062DE216FA4811E5D91EF528ED2F790B2363DA35876A6DC17DEDB5CAA | P036 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT034-R01 |
| FACT-A338F171ADE086421D1DC38933D42620289D5107A055ED81FACEF3E4076EAB1B | PATH-819C3E412466B1C830EEA69F764B8C31C07281652F75C8D8CA99DDA3B01A7F4E | P038 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT005-R01 |
| FACT-8DE0E618961A99C22D6FA0DC18EF94997E0247E1DBACD488B5F62C2EF8CE9FF1 | PATH-CEF1F06E11C2D880CD48BDDAE85279A54747A7BDD89B1111AB5D50E766F24685 | P039 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT005-R01 |
| FACT-19DA2796B5A1F83D76B8C6BB069526D66FA31A453B142CADF101C8696EFF7E34 | PATH-04722AC1771A1BFA8948AF18324767948F828AD06B4F2E673D81DE0F84372253 | P040 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT005-R01 |
| FACT-96400F7EB48A9EF8EF6A78332FAD2ABDA380BB16358AD93B42BE1DE0BBFC252E | PATH-C17457C12C64AC458CB7D742C99C0A0CF0574015E5F9D6D9C8776D442B74C646 | P041 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT005-R01 |
| FACT-F6D90CC46BEDB89C0D30358041BB98E6C41BEE8E175E6693DBF37A1C8FD69AE0 | PATH-1CA885CFF619072BD4B13E7D173B25FEF44070E884513BBA348237A181872833 | P042 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT011-R01 |
| FACT-C9E7C901F3E2B79026573394B1DC34139A9E7A4E29F3A14DDB10F2CED5A4A6A4 | PATH-081EA577D0A26C11006A29222B2F2F4659CC7E59867036B45210BB78B69E2FDE | P043 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT006-R01 |
| FACT-B16996921C8850C671A6FF28E68F01D6B118EA2A2254F4CF51B25CB967F3B882 | PATH-B894581232DA06488FD3C53FA197424E7E23F3B5D8BFFE50BEC869F347623499 | P044 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT006-R01 |
| FACT-C3CD200CE70379AF1C15949A4E98F94E04DC16B7B060C913B29EC52FFD1A49FA | PATH-326FFC6DA9753B8E3CDF1E7A72211035A20A87EC762AB8F65E407459B6181519 | P046 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-120A470A7E85F25DEE0B5B6FE6820A8E124E352A88344B0EF987BAC17FE2FB53 | PATH-8EEC21FB52FDCC9CD367C5819EA1C659B44D25F444D84E8FB67BB62585A25446 | P047 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-F464C0A4F80A9CFAC7234F8DB2E69432611F5EECBB0064232BC2D92024F6DD53 | PATH-7F64C48E6F4521CC337557D6E23BE66D9EB3E5D0FC74480D1BFD1CF7BDEC95FF | P048 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-C0BD0C39B8E9390269A239E037DBFD244CE6E8660A6BBBF85829FC46891A3281 | PATH-3C47A50558A91DD8D6DE714D5AB78B278CD409FAD31338EA422CF0A47B6B776B | P049 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-F61BFD315B496BF6A88D8D9FCE6D1F7247B9830259ED55676F6AD3B668E5D180 | PATH-EE8123A3F15240EB788146F3AB46C02F6B98E1CEDF7A606EFC1C46A66B8AB994 | P050 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-B75EA9160E9DE9442774440E711EB1EB9599A42535010F83036BAE35D629BD2E | PATH-ABDF4534C8751ECC66874A988ADA4F203660679F07A3288E8EE412B1CB5CCA84 | P051 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-371330C7A6BA71AE6A407A4F927500E484F883D33F71BEFF5DF622C591A536ED | PATH-D7C4122F96D0C1014BA6B9C3B95F06CAB9E5BE0F32D35CAEB1BD6FA94E8F4337 | P052 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT021-R01 |
| FACT-810C11CC6F1C461BD213D76D7C8CD5176264B9B29E5F2E192A7B98FC90FB7039 | PATH-128C98EB00F60148265E0AFF4CEF74464CA25BE5342AD71605DDDABD1594A849 | P053 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-A447420F00EF8F5BB16C4C115390045D657BDFC92DA2EADA477F3F3A4A49E8E7 | PATH-0E9DACBBB1A85CB43B6894FFB73250977BD9C4747EAD165A9D650A7A90989E5A | P053 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-C5C4F5FC150B62EAB4853E2C430B4E7774B25EF566F25969A34CA92AFAB277E8 | PATH-50BFCFBDA42C71F9F57849FB3AD533789B9E607026127F6178FB6289EC236872 | P054 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-E6638E22D03DEE5293631E19612D725D7DB791A8060B1AF47096AC23209AEA77 | PATH-59572BD69F6DF75B4453C1209F5EBC2063C874F98156E24B9EB624E7B0B973D4 | P054 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-08D131586B3F04E4FC07DEB9DB2535EDCD0834D018DA0F3A90ABAA618DCBAC4C | PATH-B84A4AC1049BDE606F0617C107B2F5ADE4872CD32E5091888E1755BBD1E75694 | P055 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-BAFDAF15052DD59D1D53B4A9040D89024D1DAA6FC4CD1EFF1C21D0323C4F3E01 | PATH-C2AFD7ACE78F71DC3548762E969292EC0CFBD12C8B964947B6F8376E2B77F3BE | P055 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R02, PT039-R01 |
| FACT-6F95C37503E583F4DB4C9C78FB5A337A2A9E4BA8F4B0C9DDD8630E1955BA6331 | PATH-BDE2A673279F036E00D3E555D6C039D6980B03FF77C88F706C6C24D48D7E7252 | P056 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R02, PT040-R01 |
| FACT-9B78D4CFEC45D8C5F0914A01C792BDEE1D1EDEE1ACB261E71BFEFCE59503B3D9 | PATH-811678A345E349590C385E58FD3AC788347517B65564A2250735B3354378D5D6 | P056 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R02, PT040-R01 |
| FACT-CA52F2002EAF05D024E49F1221737E0C961A716D6D03CFFE34ECC9B307A5627F | PATH-10065D830CB8F47F4832871E7B3936A5CC4E5C7D5EAE05D3E74F1302936FE3FE | P168 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R01 |
| FACT-0908DCDCCD7F124C33A9458673A3F05A0E9828B205D116BB8E5F3799A268FED3 | PATH-279863DFFA7C95D4FE1954FE2D92637E618C52FADE2C9C57C3E7EFB05A6DE688 | P169 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R01 |
| FACT-1668913A6F7BCB0B5C47E112FA83639EE0853C55479F642E83251A75EBF4F242 | PATH-B16591EE637A7A203D9F7B4E6B9D345D797F24A717919A0A32E65D78BA21ECE1 | P170 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R01 |
| FACT-D77182A4809537ED069054CAFA93F88D0CBA156CCDEA097C06CEB06EC28E5B08 | PATH-C2A3E1F6066A6C5B728BAD5AA3B73B6D9EDFF561E04966001F0D41C61195A993 | P171 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R01 |
| FACT-B27A52AC8F74C77C34D5BE63606123A7362B601BF24F7F7308F322B99F5FCF7D | PATH-53C5E20D71081942B52558F590CC9970831BA8EA53E9B851B1609F45F571F8D2 | P172 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT038-R01 |
| FACT-32D335F989054EC47034868FF8823BB7C9FD22CA829FA98FCF66DFB25948A0B1 | PATH-6CE23EA57DEB00548303A844E6CF3F05FF40E97146D7172F76A18EA1BFFDB439 | P173 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R01 |
| FACT-7F859AB249F395B649D2D22B8EB6D11481563548376AD33E66EC01B41DFCFF55 | PATH-091492ABE2A2503E0A7D7A2118D7E5A0D49C56B8BEB4265B3CEFDDB692400142 | P174 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT022-R01 |
| FACT-0C9268B9C8B5BDA02144839594C35FC7D617309EF677980F9C86A8753379320C | PATH-D3042B42D9D2A478BC038C894A3352C602F9E2CA3C971A2F9B8B593A045018FD | P175 | Lumbantoruan | Simanjuntak | tidak / tidak | 67 × R0 | PT029-R01 |
| FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDCHILD | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | P176 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT031-R01 |
| FACT-85D76306CB63956039640319DB8ED7A89403758C6F3D8A4280EF411F9F467EA0::CANDIDATE::GRANDSON | PATH-E01BDFDCFB80E5574F19A1F796F68BAFB239077CDFECF143E9DAAD4E73ABB240 | P176 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT032-R01 |
| FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDCHILD | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 | P177 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT031-R01 |
| FACT-3966A30A713B0DB1E6A50DFBE32F1B0052A68615ADBFDBED3CFB3D893C027BE6::CANDIDATE::GRANDSON | PATH-8984B55469CFAFACD5D05B25DC6A1172D14FB94EA2E90AD9DEB6411AC5957D60 | P177 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT032-R01 |
| FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDCHILD | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 | P178 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT031-R01 |
| FACT-BEB8764306800E38F4A25E5EE7270449296BC96AA93E79BE064A9EE0BC394949::CANDIDATE::GRANDSON | PATH-BB3BB6EA2C2F137AC892BA95A1EAD344B13330A856AEAB2BF34EE1B8C667CF82 | P178 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT032-R01 |
| FACT-C0DC0CEBFE0E55966757B4D6D13F4AD530A2A7E20DF213DF93D4678C2D9855AB | PATH-E68102E8DDE67F10F84BD2DB539EB8FA0380BAB5409CCC4EEBCEB2838A4A41A4 | P179 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT044-R01 |
| FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDCHILD | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC | P180 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT031-R01 |
| FACT-FC6B08B9569319804904D5623548491806CCD69B1F803E8E330B0290CB3C0E56::CANDIDATE::GRANDSON | PATH-DA779B73853F3AF90190D409A49E7B3E16C85D6D4A369A11E372E66AA0C93CFC | P180 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT032-R01 |
| FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDCHILD | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 | P181 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT031-R01 |
| FACT-84CDD9E230190CED91AC215D3A65F39A7216DCC38D4247E5F1F207F7D03253A7::CANDIDATE::GRANDSON | PATH-C8B67148E1B81B809746941036C509C50608543942FAE784B1CA42B99C2427B4 | P181 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT032-R01 |
| FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDCHILD | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE | P182 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT031-R01 |
| FACT-B35C6000EDDCF371A4A02D2CE40968F87CB9234A0F140EE6E663721FB4E10473::CANDIDATE::GRANDDAUGHTER | PATH-A14935824F19476A181727FD081AA1616EA28065C1B4A2BFFDC10375803441BE | P182 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT033-R01 |
| FACT-28709D5B0D75A6F3F3E97ADD4E9964530EAC80DC60F18A976DAD73C24F75DBA1 | PATH-2CD4791EAFB2B67F7D71C2A2A37B9056BC6D76411553D7EE85DF55AB48497BC2 | P183 | Lumbantoruan | Nababan | tidak / ya | 67 × R0 | PT012-R01 |
| FACT-05A8549C11B6000040C63EE027B3DBAB640C7AE610AE60B3F74B2F2B7B5C0E1A | PATH-DFB41E3AE8E6C4B40899EF1C7119AAD1C1A09D885E0778E9F8FDA4B661F2D40E | P185 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-99BDE8C474A8323D79E7D1CADD01EE38F79FC8F046243A83D6F6DAC0C4C7ED15 | PATH-4D7B1284448B0EAAC17384CE7846C945D1D4B3230D0D350432857F2CB5F1634D | P185 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-5B7E27DEE2BF97B9C24E034B61D874AF0D37102DA1CEB0541B69F4F93C9BDAFC | PATH-FF38BD6E58DE789B33E535859026A976B8654AA3D2130931375912497EA6448F | P186 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-83577F66E05901D7BDE7EAD7F2D248A94B3DFAA0274EB7F80C7CC6DD0498DE5C | PATH-17967DCE19552EB3ABEC9202536130BB8BFF0F066B7F35706CC6179B96A1F3ED | P186 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-D0417BD8038DBA19D24A70AE92267E30ACA95275EAA51DC464E7EC9EB087BEDB | PATH-3429DC9CD4E7E096382DCC2495B9BD1BE30D38E9CE66DDC4DE0775D73E5C782C | P187 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-D6E433978B5F90F4DF16D8D84F316836CE8D048870C934060F6373318D2ECF23 | PATH-9E3BF02F15418DF39B5529BCE822A0C5EEBD78B37D0B5BAD8B93B265CBA8C988 | P188 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-DDFFDE9C165C99D504D814424DBBDD59E45D701CDA3A9B72F403EC9881FD907E | PATH-F6224FD2AFD6C298405557FFCEE6E1B31A419808791903FE83465C0C4323E896 | P189 | Lumbantoruan | Lumbantoruan | ya / tidak | 67 × R0 | PT013-R01, PT013-R02 |
| FACT-18B171711FC9F6E30C539B50567C698550A365B9140AC3898D817DF2CAF23A32 | PATH-6147852BB0022D49E7641580D79EFB2108080C6449B8E901D364C3B4AD998662 | P191 | Lumbantoruan | Aritonang | tidak / tidak | 67 × R0 | PT023-R01 |
| FACT-8DDDACE9620DC8E3C8EE556197497E31724B05A124BDD2D9ED8E27064F0FCEFA | PATH-48BA35F3BD64E6390B6AFFDB5D683DD16F316059BCC680F93645A7F543FAC383 | P192 | Lumbantoruan | Aritonang | tidak / tidak | 67 × R0 | PT030-R01 |

**Verifikasi.** Seluruh 207 acceptance tests lulus. Pengujian luring ini terpisah dari pengamatan aktual. Semua akses database menggunakan sesi baca-saja dan kueri pembacaan; tidak ada perubahan pada kode aplikasi, data Neo4j, TERMS, RULES atau status validasi.
