# Roadmap validasi Master Data Partuturan · TuturIn v4.0

**Rekomendasi pertama: validasi Tulang (PT009-R02), dengan PT009-R01 sebagai pembanding biologis.** Pemilik domain perlu menetapkan siapa yang dibandingkan marganya, bukti apa yang membedakan laki-laki semarga dengan ibu dari saudara laki-laki ibu, dan apakah sapaan itu berlaku pada anaknya. Keputusan ini menentukan cara menguji cabang maternal Lae (PT014-R01) dan Pariban (PT015-R01).

## Kondisi master per 24 November 2026

| Pemeriksaan dari objek Python aktif | Hasil |
|---|---:|
| Istilah / ID istilah unik | 44 / 44 |
| Nama berbeda | 43 |
| Aturan / ID aturan unik | 69 / 69 |
| Referensi term_id tanpa entri TERMS / istilah tanpa aturan | 0 / 0 |
| enabled=True, unresolved=False | 66 |
| enabled=False, unresolved=False | 1 · PT013-R03 |
| enabled=False, unresolved=True | 2 · PT036-R01, PT037-R01 |
| enabled=True, unresolved=True | 0 |
| validation_status | CONFIRMED pada 44 istilah dan 69 aturan. PENDING dan UNRESOLVED sebagai nilai validation_status masing-masing 0. |

PT013-R03 menyimpan alasan penonaktifan cabang saudara perempuan ayah. PT036-R01 dan PT037-R01 mencatat bahwa definisi telah dikonfirmasi dan implementasi menunggu dukungan jalur saudara Oppung. Tiga ID tersebut tetap ada. Matriks lama menghitung 67 aturan aktif sebelum penonaktifan PT013-R03. [Master aktif](../tuturin_rule_engine.py) · [Matriks historis](MATRIKS_CAKUPAN_ATURAN.md)

## Urutan validasi yang disarankan

| Prioritas | Urutan dan keputusan yang diperlukan |
|---|---|
| **1 · segera** | **1.** PT009-R02/R01, kemudian PT014-R01/R02 dan PT015-R01. Sepakati aktor marga, saksi darah dan saksi pasangan pada cabang silang. **2.** PT001-R01, PT002-R01, PT034-R01, PT035-R01. Tentukan tampilan ketika gender dan pihak keluarga sama-sama memberi sapaan. **3.** PT005–PT008 dan PT016–PT021, khususnya cabang sepupu R02/R03. Pastikan usia siapa dibandingkan dengan siapa. **4.** PT027-R01, PT028-R01, PT041-R01, PT042-R01 dan PT043-R01. Periksa syarat usia, posisi pasangan serta dua definisi bernama sama. |
| **2 · berikutnya** | Kerjakan saudara sejenis langsung PT018–PT021 R01 sebagai pembanding kelompok usia, lalu PT003/PT004/PT010, PT022-R02/PT023/PT030/PT038-R02/PT039/PT040, PT024–PT026/PT029/PT044, dan PT031–PT033. Pembeda struktural sudah dapat diidentifikasi. Uji dua arah dan beda peran ego. Dokumentasikan PT036/PT037 dengan pemilik domain sebelum membahas implementasi jalurnya. |
| **3 · kemudian** | PT011-R01/PT012-R01 dan PT022-R01/PT038-R01. Pemeriksaan rutin orang tua dan anak cukup menggunakan satu sisi berarah dan gender target. Gunakan sebagai kontrol ketika menguji keluarga besar. |
| **Tindak lanjut tersendiri** | PT013-R01/R02 telah melewati enam pola sintetis dan aktual. Ajukan hasil ke pemilik domain untuk persetujuan penerapan. PT013-R03 tetap historis. |

Prioritas rinci pada tabel aturan berlaku per rule_id. Misalnya PT038-R01 (anak kandung) dan PT038-R02 (anak saudara laki-laki) dijadwalkan terpisah.

### Protokol validasi pertama

1. Minta contoh positif, pengecualian, arah balik serta istilah yang dipakai pemilik tarombo untuk PT009-R01 dan PT009-R02. Catat ego, ibu, target, dasar identitas marga, generasi, pihak keluarga, dan sumber persetujuan. Untuk PT014-R01/PT015-R01, tambahkan ID ayah target serta bukti bahwa ia memenuhi definisi Tulang yang dimaksud. Perlakukan ejaan atau relasi submarga sebagai pertanyaan domain.
2. Gunakan kontrol yang memisahkan marga ibu dari marga ego: target semarga dengan ibu saja, dengan ego saja, dengan keduanya, serta marga tidak diketahui. Tambahkan saudara biologis ibu dan laki-laki dengan marga yang sama tanpa jalur saudara. Nilai keluaran kedua arah secara mandiri. Riwayat P045 menyebut ibu bermarga Nababan dan calon P131/P132; label calon belum menetapkan hubungan adat.
3. Graf yang ada dapat membuktikan ibu dan saudara laki-lakinya melalui UfUDm, serta orang tua → anak melalui D. Properti marga dapat dibaca untuk aktor yang teridentifikasi. **Pengujian PT009-R01 layak secara struktur; dukungan ujung-ke-ujung PT009-R02 belum terbukti.** FamilyRetriever menelusuri sisi keluarga. Tidak ditemukan cabang mapper yang menyimpulkan MATERNAL_CLAN_MALE dari marga ibu. Ketiadaan jalur dalam kedalaman 8 atau hasil melebihi 200 tidak memutuskan hubungan adat.
4. Telusuri FamilyRetriever → RelationshipAnalyzer (ID dan marga tiap aktor) → RelationshipCodeMapper._map_parent_sibling → InferenceEngine._adapt_fact → FactValidator dan RuleEvaluator → evidence per kandidat. Uji rule_id, fact_id, path_id dan semua perantara; pisahkan hasil teknis, persetujuan domain, dan bukti kurang. Dasar dokumentasi Manurung/Sihombing tercatat terpisah dari asal fakta. [Investigasi atribut marga](INVESTIGASI_SOURCE_ELIGIBILITY.md) · [Audit ego aktual](AUDIT_RULE_ENGINE_EGO.md)

## Konflik potensial dan data yang perlu diminta

| Term dan rule terkait | Temuan dari kode atau hasil terdokumentasi | Keputusan / kontrol |
|---|---|---|
| PT009-R01/R02, PT014-R01/R02, PT015-R01 | Deskripsi Tulang menyebut marga ibu. FactValidator menghitung same_clan dari ego dan target; R02 memerlukannya. R01 biologis dan R02 dapat merujuk seorang laki-laki yang sama lewat dua dasar. PT014-R01 dan PT015-R01 sendiri tidak mensyaratkan same_clan. | Validasi pelaku pembanding dan batas perluasan pada anak. Uji bila ibu belum teridentifikasi. |
| PT014-R02 vs PT013-R03 | Jalur anak saudara perempuan ayah berpotongan secara topologi. R02 untuk anak laki-laki melalui cabang pasangan memerlukan bukti pasangan dan dua sisi orang tua. R03 historis menunjuk anak perempuan. | Uji pasangan bibi yang salah, dua calon pasangan, dan hanya satu orang tua tercatat. Periksa edge pembuktian yang dipilih, termasuk ketika berasal dari jalur lain. |
| PT001-R01/PT002-R01 vs PT034-R01/PT035-R01 | UU dapat memberi kandidat berbasis gender sekaligus paternal/maternal. P045 → P036 menghasilkan PT001-R01 dan PT034-R01 pada path yang sama, keputusan AMBIGUOUS. | Tentukan fungsi masing-masing sapaan, pilihan utama/alternatif dan contoh untuk keempat kombinasi gender dan pihak. |
| PT031-R01 vs PT032-R01/PT033-R01 | DD memberi istilah umum dan spesifik. Pada P045 → P176 misalnya, PT031-R01 merupakan alternatif dan PT032-R01 terpilih. Resolver memiliki kelompok spesifisitas eksplisit. | Pertahankan kedua evidence saat meninjau kebijakan penyajian yang tercatat. |
| PT016–PT021 R01/R02/R03, PT013-R01/R02 | Kode saudara generik, saudara sejenis spesifik, dan sepupu paralel memiliki topologi beririsan. Mapper memilih kode spesifik untuk usia yang dikenali. R02/R03 sepupu memakai usia saudara orang tua terhadap orang tua ego. birthOrder pada dua keluarga inti berlainan tidak dapat langsung dibandingkan. | Minta pasangan dengan urutan orang tua dan urutan anak yang memberi kesan berbeda. Uji target lebih tua, lebih muda, urutan hilang, serta gender sama/berbeda. Untuk PT013 usia tidak membatasi. |
| PT005–PT008 R01/R02 | Setiap istilah memiliki dua jalur berbeda (darah dan perkawinan). Satu pasangan graf bisa terhubung melalui beberapa jalur. Kondisi paternal/maternal dan usia membatasi tiap cabang. | Periksa posisi pasangan, gender saudara orang tua, referensi usia, dan dua jalur independen yang menunjuk target sama. |
| PT022-R02/PT040-R01 serta PT038-R02/PT039-R01 | Kode BROTHER_DAUGHTER atau BROTHER_SON sama; gender ego memilih istilah. PT022-R01/PT038-R01 memakai D sedangkan R02 memakai UDD. | Uji satu anak dari perspektif dua ego berbeda. Uji gender ego hilang. |
| PT024–PT029 R01, PT039/040-R02, PT041-R01, PT044-R01/R02 | Sisi S dapat berada di awal atau akhir. R01/R02 pada PT044 mencapai Hela melalui DS dan UDDS. PT027-R01 meminta OLDER atau YOUNGER meskipun deskripsi hanya menyebut saudara laki-laki istri; uji tanpa usia menghasilkan INCOMPLETE. | Konfirmasi kebutuhan usia PT027 dan bandingkan umur saudara dengan aktor yang disepakati. Verifikasi gender perantara pada DS/SUD/UDDS. |
| PT042-R01/PT043-R01 | Nama sama persis, Tulang Rorobot. Yang pertama melalui nenek maternal (UUUD), yang kedua melalui ibu istri (SUUD). Tes pola graf yang membandingkan nama saja tidak dapat mendeteksi kedua ID tertukar. | Minta contoh kedua jalur dan sebutan masing-masing; cek ID secara eksplisit. relative_age=ANY dapat lolos untuk nilai UNKNOWN yang hadir, sedangkan field hilang menghasilkan kondisi belum lengkap pada evaluator. |
| PT036-R01/PT037-R01 | Kode GRANDPARENT_SISTER sama, gender ego berbeda; keduanya disabled dan unresolved. Master menyimpan jarak 3. Kandidat topologi UUUD memiliki selisih generasi bersih 2. | Konfirmasi cara menghitung jarak, gender ego dan posisi Oppung. Jarak aktual yang diproduksi khusus untuk kedua rule: TIDAK TERSEDIA. |
| PT034-R01/PT035-R01 dan PT003-R01/PT009-R01 | Pada UU, PT034 dan PT035 hanya dapat dipisahkan melalui pihak orang tua pertama. Pada UUD, gender saudara orang tua juga berperan. | Ambil dua keluarga dengan gender target sama tetapi pihak berbeda; uji pihak tak diketahui. |

Tidak ditemukan pasangan aturan aktif dengan **kode relasi dan seluruh kondisi master identik**. Kemiripan jalur, istilah utama versus alternatif, dan lebih dari satu jalur menuju istilah yang sama adalah tiga persoalan terpisah. Persetujuan budaya per rule dengan nama validator, tanggal, dan contoh bertanda tangan: **TIDAK TERSEDIA dalam TERMS/RULES**. Seluruh ID di inventaris masuk daftar peninjauan domain menurut prioritasnya. Catatan persetujuan terdahulu untuk keluarga Pahompu dan perspektif orang tua ada di [catatan validasi](VALIDASI_ATURAN.md). Untuk PT013 gunakan [keputusan implementasi](IMPLEMENTASI_PT013_ITO.md) dan [integrasi terkini](INTEGRATION_AUDIT_PT013_NEO4J.md); syarat Ito semarga pada catatan lama telah digantikan.

## Inventaris 44 istilah

Deskripsi dan alias disalin dari TERMS. Field khusus `equivalent_terms` **TIDAK TERSEDIA** untuk semua ID. Alias tersimpan disajikan apa adanya. Kelompok spesifisitas resolver dan kesamaan nama PT042/PT043 tidak menetapkan ekuivalensi budaya. Setiap term dan setiap rule mencantumkan dua sumber dokumentasi yang sama, **MANURUNG dan SIHOMBING**. Referensi bibliografis tingkat rule dan batas penerapan geografis khusus: TIDAK TERSEDIA pada master. Korpus penjelasan memiliki penomoran tersendiri, misalnya dokumen PT001 “Pengertian Tulang” sementara TERMS PT001 adalah Oppung Doli. Penyandingan dokumen memerlukan pemeriksaan isi. [Korpus penjelasan](../data/pengetahuan_batak.json)

| Term ID | Istilah | Deskripsi master | Alias | Rule terkait |
|---|---|---|---|---|
| PT001 | Oppung Doli | Kakek dari garis ayah maupun ibu. | TIDAK TERSEDIA | PT001-R01 |
| PT002 | Oppung Boru | Nenek dari garis ayah maupun ibu. | TIDAK TERSEDIA | PT002-R01 |
| PT003 | Bou | Saudara perempuan ayah. | Namboru | PT003-R01 |
| PT004 | Amangboru | Suami dari Bou atau Namboru. | TIDAK TERSEDIA | PT004-R01 |
| PT005 | Bapa Tua | Kakak laki-laki ayah atau suami kakak perempuan ibu. | Amang Tua | PT005-R01, PT005-R02 |
| PT006 | Bapa Uda | Adik laki-laki ayah atau suami adik perempuan ibu. | Amang Uda | PT006-R01, PT006-R02 |
| PT007 | Inang Tua | Istri Bapa Tua atau kakak perempuan ibu. | TIDAK TERSEDIA | PT007-R01, PT007-R02 |
| PT008 | Inang Uda | Istri Bapa Uda atau adik perempuan ibu. | TIDAK TERSEDIA | PT008-R01, PT008-R02 |
| PT009 | Tulang | Saudara laki-laki ibu atau laki-laki yang memiliki marga sama dengan ibu. | TIDAK TERSEDIA | PT009-R01, PT009-R02 |
| PT010 | Nantulang | Istri dari Tulang. | TIDAK TERSEDIA | PT010-R01 |
| PT011 | Amang | Ayah kandung. | Bapak, Ayah | PT011-R01 |
| PT012 | Inang | Ibu kandung. | Ibu, Mama | PT012-R01 |
| PT013 | Ito | Saudara berlainan gender, termasuk anak dari dua saudara laki-laki atau dari dua saudara perempuan. | Iboto | PT013-R01, PT013-R02, PT013-R03 |
| PT014 | Lae | Anak laki-laki dari Tulang atau Amangboru. | TIDAK TERSEDIA | PT014-R01, PT014-R02 |
| PT015 | Pariban | Anak perempuan dari Tulang. | TIDAK TERSEDIA | PT015-R01 |
| PT016 | Angkang | Kerabat yang lebih tua. | TIDAK TERSEDIA | PT016-R01, PT016-R02, PT016-R03 |
| PT017 | Anggi | Kerabat yang lebih muda. | TIDAK TERSEDIA | PT017-R01, PT017-R02, PT017-R03 |
| PT018 | Angkang Boru | Kerabat perempuan yang lebih tua. | TIDAK TERSEDIA | PT018-R01, PT018-R02, PT018-R03 |
| PT019 | Anggi Boru | Kerabat perempuan yang lebih muda. | TIDAK TERSEDIA | PT019-R01, PT019-R02, PT019-R03 |
| PT020 | Angkang Baoa | Kerabat laki-laki yang lebih tua. | TIDAK TERSEDIA | PT020-R01, PT020-R02, PT020-R03 |
| PT021 | Anggi Baoa | Kerabat laki-laki yang lebih muda. | TIDAK TERSEDIA | PT021-R01, PT021-R02, PT021-R03 |
| PT022 | Boru | Anak perempuan kandung dari pembicara, atau anak perempuan saudara laki-laki dari perspektif pembicara laki-laki. | TIDAK TERSEDIA | PT022-R01, PT022-R02 |
| PT023 | Bere | Anak laki-laki dari saudara perempuan pembicara laki-laki. | TIDAK TERSEDIA | PT023-R01 |
| PT024 | Simatua Doli | Ayah dari pasangan. | TIDAK TERSEDIA | PT024-R01 |
| PT025 | Simatua Boru | Ibu dari pasangan. | TIDAK TERSEDIA | PT025-R01 |
| PT026 | Eda | Saudara perempuan suami, digunakan pembicara perempuan. | TIDAK TERSEDIA | PT026-R01 |
| PT027 | Tunggane | Saudara laki-laki istri. | TIDAK TERSEDIA | PT027-R01 |
| PT028 | Amang Bao | Suami saudara perempuan suami, digunakan pembicara perempuan. | TIDAK TERSEDIA | PT028-R01 |
| PT029 | Parumaen | Istri dari anak laki-laki. | TIDAK TERSEDIA | PT029-R01 |
| PT030 | Ibebere | Anak perempuan saudara perempuan pembicara laki-laki. | TIDAK TERSEDIA | PT030-R01 |
| PT031 | Pahompu | Cucu laki-laki atau perempuan dari garis ayah maupun ibu. | TIDAK TERSEDIA | PT031-R01 |
| PT032 | Pahompu Baoa | Cucu laki-laki dari garis ayah maupun ibu. | TIDAK TERSEDIA | PT032-R01 |
| PT033 | Pahompu Boru | Cucu perempuan dari garis ayah maupun ibu. | TIDAK TERSEDIA | PT033-R01 |
| PT034 | Opung Suhut | Kakek atau nenek dari pihak ayah. | TIDAK TERSEDIA | PT034-R01 |
| PT035 | Opung Bao | Kakek atau nenek dari pihak ibu. | TIDAK TERSEDIA | PT035-R01 |
| PT036 | Angkang Mangulak | Saudara perempuan Oppung, digunakan pembicara perempuan. | TIDAK TERSEDIA | PT036-R01 |
| PT037 | Ito Mangulak | Saudara perempuan Oppung, digunakan pembicara laki-laki. | TIDAK TERSEDIA | PT037-R01 |
| PT038 | Anak | Anak laki-laki kandung dari pembicara, atau anak laki-laki saudara laki-laki dari perspektif pembicara laki-laki. | TIDAK TERSEDIA | PT038-R01, PT038-R02 |
| PT039 | Paraman | Anak laki-laki dari saudara laki-laki pembicara perempuan atau saudara laki-laki istri pembicara laki-laki. | TIDAK TERSEDIA | PT039-R01, PT039-R02 |
| PT040 | Maen | Anak perempuan dari saudara laki-laki pembicara perempuan atau saudara laki-laki istri pembicara laki-laki. | TIDAK TERSEDIA | PT040-R01, PT040-R02 |
| PT041 | Inang Bao | Istri dari saudara laki-laki istri. | TIDAK TERSEDIA | PT041-R01 |
| PT042 | Tulang Rorobot | Saudara laki-laki nenek pihak ibu. | TIDAK TERSEDIA | PT042-R01 |
| PT043 | Tulang Rorobot | Saudara laki-laki ibu dari istri pembicara laki-laki. | TIDAK TERSEDIA | PT043-R01 |
| PT044 | Hela | Suami anak perempuan pembicara atau anak perempuan saudara laki-laki pembicara. | TIDAK TERSEDIA | PT044-R01, PT044-R02 |

## Inventaris 69 aturan dan kelompok risiko

**Cara membaca.** U menuju orang tua, D menuju anak, S melintasi perkawinan. Sufiks m/f menyatakan gender node yang dicapai. Jalur dibaca dari ego; semua U/D mewakili bukti PARENT_OF, S mewakili MARRIED_TO. Kolom jalur menunjukkan saksi struktural yang perlu diperiksa. Beberapa jalur generik hanya merupakan templat calon. Master mengevaluasi kode dan kondisi; pemeriksaan ulang path secara khusus diterapkan pada PT013. Kolom *nikah* menyimpan kondisi marital_relation aktual. Titik (·) berarti syarat tidak ditetapkan pada rule; ANY adalah nilai eksplisit. Syarat same_clan=True hanya ada pada PT009-R02 dan PT013-R03. Kolom *enabled/unresolved* berturut-turut memuat boolean enabled/unresolved. Setiap rule di bawah berstatus CONFIRMED.

**Kelompok** A hubungan langsung/satu keluarga inti, B lintas generasi, C bergantung pihak atau cabang, D melalui perkawinan, E bergantung gender endpoint/perantara, F kondisi usia eksplisit (termasuk ANY), G jalur alternatif, khusus atau beririsan. Kategori dapat bertumpuk. Pada PT013-R01/R02 tak ada syarat usia; pada aturan lain yang kolom usianya kosong tidak ada pemeriksaan relative_age oleh master.

| Rule ID | Kode relasi | Jalur / bukti | Gender ego → target | Lineage | Jarak | Nikah | Usia | Enabled/unresolved | Kelompok | Prioritas |
|---|---|---|---|---|---:|---|---|---|---|---|
| PT001-R01 | GRANDFATHER | UU | · → MALE | PATERNAL/MATERNAL | 2 | · | · | true/false | B,C,E,G | 1 |
| PT002-R01 | GRANDMOTHER | UU | · → FEMALE | PATERNAL/MATERNAL | 2 | · | · | true/false | B,C,E,G | 1 |
| PT003-R01 | PATERNAL_AUNT | UmUDf | · → FEMALE | PATERNAL | 1 | NONE | · | true/false | B,C,E | 2 |
| PT004-R01 | PATERNAL_AUNT_SPOUSE | UmUDfS | · → MALE | PATERNAL | 1 | BY_MARRIAGE | · | true/false | B,C,D,E | 2 |
| PT005-R01 | OLDER_PATERNAL_UNCLE | UmUDm | · → MALE | PATERNAL | 1 | NONE | OLDER | true/false | B,C,E,F,G | 1 |
| PT005-R02 | OLDER_MATERNAL_AUNT_SPOUSE | UfUDfS | · → MALE | MATERNAL | 1 | BY_MARRIAGE | OLDER | true/false | B,C,D,E,F,G | 1 |
| PT006-R01 | YOUNGER_PATERNAL_UNCLE | UmUDm | · → MALE | PATERNAL | 1 | NONE | YOUNGER | true/false | B,C,E,F,G | 1 |
| PT006-R02 | YOUNGER_MATERNAL_AUNT_SPOUSE | UfUDfS | · → MALE | MATERNAL | 1 | BY_MARRIAGE | YOUNGER | true/false | B,C,D,E,F,G | 1 |
| PT007-R01 | OLDER_PATERNAL_UNCLE_SPOUSE | UmUDmS | · → FEMALE | PATERNAL | 1 | BY_MARRIAGE | OLDER | true/false | B,C,D,E,F,G | 1 |
| PT007-R02 | OLDER_MATERNAL_AUNT | UfUDf | · → FEMALE | MATERNAL | 1 | NONE | OLDER | true/false | B,C,E,F,G | 1 |
| PT008-R01 | YOUNGER_PATERNAL_UNCLE_SPOUSE | UmUDmS | · → FEMALE | PATERNAL | 1 | BY_MARRIAGE | YOUNGER | true/false | B,C,D,E,F,G | 1 |
| PT008-R02 | YOUNGER_MATERNAL_AUNT | UfUDf | · → FEMALE | MATERNAL | 1 | NONE | YOUNGER | true/false | B,C,E,F,G | 1 |
| PT009-R01 | MATERNAL_UNCLE | UfUDm | · → MALE | MATERNAL | 1 | NONE | · | true/false | B,C,E,G | 1 |
| PT009-R02 | MATERNAL_CLAN_MALE | TIDAK TERSEDIA | · → MALE | MATERNAL | 1 | · | · | true/false | B,C,E,G | 1 |
| PT010-R01 | MATERNAL_UNCLE_SPOUSE | UfUDmS | · → FEMALE | MATERNAL | 1 | BY_MARRIAGE | · | true/false | B,C,D,E | 2 |
| PT011-R01 | FATHER | U | · → MALE | PATERNAL | 1 | NONE | · | true/false | A,C,E | 3 |
| PT012-R01 | MOTHER | U | · → FEMALE | MATERNAL | 1 | NONE | · | true/false | A,C,E | 3 |
| PT013-R01 | ITO_KINSHIP | UD / UmUDmD / UfUDfD | MALE → FEMALE | · | 0 | · | · | true/false | A,C,E,G | Tindak lanjut PT013 |
| PT013-R02 | ITO_KINSHIP | UD / UmUDmD / UfUDfD | FEMALE → MALE | · | 0 | · | · | true/false | A,C,E,G | Tindak lanjut PT013 |
| PT013-R03 | PATERNAL_AUNT_DAUGHTER | UmUDfD | · → FEMALE | PATERNAL | 0 | · | · | false/false | C,E,G | Tindak lanjut PT013 |
| PT014-R01 | MATERNAL_CLAN_MALE_SON | UfUDmD | · → MALE | MATERNAL | 0 | · | · | true/false | C,E,G | 1 |
| PT014-R02 | PATERNAL_AUNT_SPOUSE_SON | UmUDfD + bukti S dan D pasangan | · → MALE | PATERNAL | 0 | · | · | true/false | C,D,E,G | 1 |
| PT015-R01 | MATERNAL_CLAN_MALE_DAUGHTER | UfUDmD | · → FEMALE | MATERNAL | 0 | · | · | true/false | C,E | 1 |
| PT016-R01 | OLDER_SIBLING | UD | · → ANY | · | 0 | · | OLDER | true/false | A,F,G | 1 |
| PT016-R02 | OLDER_PATERNAL_UNCLE_CHILD | UmUDmD | · → ANY | PATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT016-R03 | OLDER_MATERNAL_AUNT_CHILD | UfUDfD | · → ANY | MATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT017-R01 | YOUNGER_SIBLING | UD | · → ANY | · | 0 | · | YOUNGER | true/false | A,F,G | 1 |
| PT017-R02 | YOUNGER_PATERNAL_UNCLE_CHILD | UmUDmD | · → ANY | PATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT017-R03 | YOUNGER_MATERNAL_AUNT_CHILD | UfUDfD | · → ANY | MATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT018-R01 | OLDER_SISTER | UD | · → FEMALE | · | 0 | · | OLDER | true/false | A,E,F,G | 2 |
| PT018-R02 | OLDER_PATERNAL_UNCLE_DAUGHTER | UmUDmD | · → FEMALE | PATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT018-R03 | OLDER_MATERNAL_AUNT_DAUGHTER | UfUDfD | · → FEMALE | MATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT019-R01 | YOUNGER_SISTER | UD | · → FEMALE | · | 0 | · | YOUNGER | true/false | A,E,F,G | 2 |
| PT019-R02 | YOUNGER_PATERNAL_UNCLE_DAUGHTER | UmUDmD | · → FEMALE | PATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT019-R03 | YOUNGER_MATERNAL_AUNT_DAUGHTER | UfUDfD | · → FEMALE | MATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT020-R01 | OLDER_BROTHER | UD | · → MALE | · | 0 | · | OLDER | true/false | A,E,F,G | 2 |
| PT020-R02 | OLDER_PATERNAL_UNCLE_SON | UmUDmD | · → MALE | PATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT020-R03 | OLDER_MATERNAL_AUNT_SON | UfUDfD | · → MALE | MATERNAL | 0 | · | OLDER | true/false | C,E,F,G | 1 |
| PT021-R01 | YOUNGER_BROTHER | UD | · → MALE | · | 0 | · | YOUNGER | true/false | A,E,F,G | 2 |
| PT021-R02 | YOUNGER_PATERNAL_UNCLE_SON | UmUDmD | · → MALE | PATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT021-R03 | YOUNGER_MATERNAL_AUNT_SON | UfUDfD | · → MALE | MATERNAL | 0 | · | YOUNGER | true/false | C,E,F,G | 1 |
| PT022-R01 | DAUGHTER | D | · → FEMALE | · | 1 | · | · | true/false | A,E,G | 3 |
| PT022-R02 | BROTHER_DAUGHTER | UDmD | MALE → FEMALE | · | 1 | · | · | true/false | B,E,G | 2 |
| PT023-R01 | SISTER_SON | UDfD | MALE → MALE | · | 1 | · | · | true/false | B,E | 2 |
| PT024-R01 | SPOUSE_FATHER | SU | · → MALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E | 2 |
| PT025-R01 | SPOUSE_MOTHER | SU | · → FEMALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E | 2 |
| PT026-R01 | HUSBAND_SISTER | SmUDf | FEMALE → FEMALE | · | 0 | BY_MARRIAGE | · | true/false | D,E | 2 |
| PT027-R01 | WIFE_BROTHER | SfUDm | · → MALE | · | 0 | BY_MARRIAGE | OLDER/YOUNGER | true/false | D,E,F,G | 1 |
| PT028-R01 | HUSBAND_SISTER_SPOUSE | SmUDfS | FEMALE → MALE | · | 0 | BY_MARRIAGE | · | true/false | D,E | 1 |
| PT029-R01 | SON_WIFE | DmS | · → FEMALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E | 2 |
| PT030-R01 | SISTER_DAUGHTER | UDfD | MALE → FEMALE | · | 1 | · | · | true/false | B,E | 2 |
| PT031-R01 | GRANDCHILD | DD | · → MALE/FEMALE | · | 2 | · | · | true/false | B,E,G | 2 |
| PT032-R01 | GRANDSON | DD | · → MALE | · | 2 | · | · | true/false | B,E,G | 2 |
| PT033-R01 | GRANDDAUGHTER | DD | · → FEMALE | · | 2 | · | · | true/false | B,E,G | 2 |
| PT034-R01 | PATERNAL_GRANDPARENT | UmU | · → MALE/FEMALE | PATERNAL | 2 | · | · | true/false | B,C,E,G | 1 |
| PT035-R01 | MATERNAL_GRANDPARENT | UfU | · → MALE/FEMALE | MATERNAL | 2 | · | · | true/false | B,C,E,G | 1 |
| PT036-R01 | GRANDPARENT_SISTER | UUUDf (usulan uji) | FEMALE → FEMALE | · | 3 | · | · | false/true | B,C,E,G | 2 |
| PT037-R01 | GRANDPARENT_SISTER | UUUDf (usulan uji) | MALE → FEMALE | · | 3 | · | · | false/true | B,C,E,G | 2 |
| PT038-R01 | SON | D | · → MALE | · | 1 | · | · | true/false | A,E,G | 3 |
| PT038-R02 | BROTHER_SON | UDmD | MALE → MALE | · | 1 | · | · | true/false | B,E,G | 2 |
| PT039-R01 | BROTHER_SON | UDmD | FEMALE → MALE | · | 1 | · | · | true/false | B,E,G | 2 |
| PT039-R02 | WIFE_BROTHER_SON | SfUDmD | · → MALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E,G | 2 |
| PT040-R01 | BROTHER_DAUGHTER | UDmD | FEMALE → FEMALE | · | 1 | · | · | true/false | B,E,G | 2 |
| PT040-R02 | WIFE_BROTHER_DAUGHTER | SfUDmD | · → FEMALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E,G | 2 |
| PT041-R01 | WIFE_BROTHER_SPOUSE | SfUDmS | · → FEMALE | · | 0 | BY_MARRIAGE | · | true/false | D,E,G | 1 |
| PT042-R01 | MATERNAL_GRANDMOTHER_BROTHER | UfUfUDm | MALE → MALE | MATERNAL | 2 | · | ANY | true/false | B,C,E,F,G | 1 |
| PT043-R01 | WIFE_MOTHER_BROTHER | SfUfUDm | MALE → MALE | MATERNAL | 1 | BY_MARRIAGE | ANY | true/false | B,C,D,E,F,G | 1 |
| PT044-R01 | DAUGHTER_HUSBAND | DfS | · → MALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E,G | 2 |
| PT044-R02 | BROTHER_DAUGHTER_HUSBAND | UDmDfS | · → MALE | · | 1 | BY_MARRIAGE | · | true/false | B,D,E,G | 2 |

## Bukti pengujian per rule_id

Saat audit, **389 acceptance tests lulus**. Pengamatan sementara dalam proses tes merekam setiap hit dari InferencePipeline.run dengan matched=True dan fact_id serta path_id terisi. 33 rule_id unik muncul. Ini mengukur eksekusi; beberapa assertion lama membandingkan nama istilah sehingga kekuatan kontraknya lebih rendah daripada tes yang memeriksa ID. Tes parametrik master membuktikan ketercapaian semua 66 aturan aktif dengan fakta yang disiapkan untuk rule tersebut. Suite aktif mengikuti pytest.ini; tes legacy berada di luar angka ini. Audit ini tidak menjalankan ulang Neo4j. Bukti aktual diambil dari laporan ber-ID; penolakan historis, uji yang kehabisan jalur dan kemunculan kode tanpa hit dicatat terpisah dari bukti positif. [Tes kontrak](../tests/test_iteration4_contract.py) · [Tes jalur](../tests/test_iteration4_graph_pipeline.py) · [Tes PT013](../tests/test_pt013.py)

| Bukti positif terkuat yang ditemukan | Jumlah | Rule ID |
|---|---:|---|
| Evidence aktual (termasuk kandidat alternatif/ambigu) | 22 | PT001-R01, PT005-R01, PT006-R01, PT011-R01, PT012-R01, PT013-R01, PT013-R02, PT014-R02, PT015-R01, PT021-R01, PT022-R01, PT022-R02, PT023-R01, PT029-R01, PT030-R01, PT031-R01, PT032-R01, PT033-R01, PT034-R01, PT038-R01, PT038-R02, PT044-R01 |
| Hanya bukti sintetis positif; hit pada pipeline graf | 16 | PT014-R01, PT018-R01, PT019-R01, PT020-R01, PT024-R01, PT025-R01, PT026-R01, PT028-R01, PT039-R01, PT039-R02, PT040-R01, PT040-R02, PT041-R01, PT042-R01, PT043-R01, PT044-R02 |
| Hanya bukti sintetis positif; hit graf ujung-ke-ujung belum terdokumentasi | 28 | PT002-R01, PT003-R01, PT004-R01, PT005-R02, PT006-R02, PT007-R01, PT007-R02, PT008-R01, PT008-R02, PT009-R01, PT009-R02, PT010-R01, PT016-R01, PT016-R02, PT016-R03, PT017-R01, PT017-R02, PT017-R03, PT018-R02, PT018-R03, PT019-R02, PT019-R03, PT020-R02, PT020-R03, PT021-R02, PT021-R03, PT027-R01, PT035-R01 |
| Nonaktif; bukti positif aturan saat ini TIDAK TERSEDIA | 3 | PT013-R03, PT036-R01, PT037-R01 |

### Indeks sampel aktual

| Rule ID | Contoh pasangan atau entri evidence | Makna |
|---|---|---|
| PT001-R01 | P045 → P036 (E54) | Hit pada pasangan AMBIGUOUS; tanpa istilah final |
| PT005-R01 | P045 → P041 (E04) | Hit pada audit P045 |
| PT006-R01 | P045 → P044 (E07) | Hit pada audit P045 |
| PT011-R01 | P045 → P042 (E05) | Hit pada audit P045 |
| PT012-R01 | P045 → P183 (E44) | Hit pada audit P045 |
| PT013-R01 | P059 → P057 dkk. | Integrasi terbaru; enam pola pada R01/R02 |
| PT013-R02 | P057 → P059 dkk. | Integrasi terbaru; enam pola pada R01/R02 |
| PT014-R02 | P089 → P055 | Hit aktual pada kontrol cabang silang PT013; kepatutan sapaan masih perlu ditinjau |
| PT015-R01 | P055 → P089 | Hit aktual pada kontrol cabang silang PT013; kepatutan sapaan masih perlu ditinjau |
| PT021-R01 | P045 → P052 (E14) | Hit pada audit P045 |
| PT022-R01 | P045 → P174 (E29) | Hit pada audit P045 |
| PT022-R02 | P045 → P056 (E22) | Hit pada audit P045 |
| PT023-R01 | P045 → P191 (E52) | Hit pada audit P045 |
| PT029-R01 | P045 → P175 (E30) | Hit pada audit P045 |
| PT030-R01 | P045 → P192 (E53) | Hit pada audit P045 |
| PT031-R01 | P045 → P182 (E42) | Alternatif umum pada DD |
| PT032-R01 | P045 → P181 (E41) | Hit pada audit P045 |
| PT033-R01 | P045 → P182 (E43) | Hit pada audit P045 |
| PT034-R01 | P045 → P036 (E55) | Hit pada pasangan AMBIGUOUS; tanpa istilah final |
| PT038-R01 | P045 → P172 (E27) | Hit pada audit P045 |
| PT038-R02 | P045 → P055 (E20) | Hit pada audit P045 |
| PT044-R01 | P045 → P179 (E37) | Hit pada audit P045 |

Indeks E merujuk tabel fact_id dan path_id di [audit MATCH_FOUND P045](AUDIT_MATCH_FOUND_P045.md). PT011-R01 dan PT038-R01 juga mempunyai sampel hubungan orang tua–anak dua arah dalam [verifikasi koneksi dan pipeline](VERIFIKASI_NEO4J_AKTUAL.md). Untuk PT013-R01/R02, PT014-R02 serta PT015-R01 gunakan [audit integrasi terbaru](INTEGRATION_AUDIT_PT013_NEO4J.md). PT014-R01 belum memperoleh kredit aktual hanya dari keberhasilan R02 yang memilih istilah Lae.

### Kesenjangan yang menentukan kelayakan

- Seluruh ID pada baris **fakta sintetis** memerlukan uji jalur positif hingga evidence. Khusus PT009-R02 dan enam rule generik PT016/PT017, periksa terlebih dahulu apakah jalur aktual membentuk kode generik yang diminta master. PT027-R01 memiliki kontrol graf negatif saat usia hilang; bukti positif graf masih diperlukan.
- Untuk ID pada baris **graf sintetis**, cari saksi Neo4j dengan perantara yang dapat diperiksa dan kontrol yang hanya berbeda satu atribut. Prioritaskan PT042-R01/PT043-R01 serta PT014-R01. Bukti aktual pada satu jalur dari istilah beraturan ganda tidak mencakup rule saudara yang lain.
- PT013-R03 memiliki regresi penolakan historis. PT036-R01/PT037-R01 memerlukan kesepakatan jarak dan dukungan klasifikasi sebelum pengujian positif. Tidak ada alasan audit untuk mengaktifkannya.
- Bukti aktual P045 terbatas pada keluarga dan arah yang diuji. PT001-R01/PT034-R01 masih memerlukan keputusan untuk status ambigu. PT031-R01 perlu dibaca bersama PT032-R01/PT033-R01; status alternatif harus dipertahankan ketika menyusun lembar persetujuan.

Keluaran pekerjaan ini hanya laporan roadmap. Master, pengujian, kode produksi, dan tarombo tidak diubah.
