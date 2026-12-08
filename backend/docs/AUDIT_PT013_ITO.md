# Audit implementasi Ito (PT013) · TuturIn v4.0

**24 November 2026.** Acuan audit adalah enam pasangan yang telah divalidasi pemilik domain. Batas utamanya adalah identitas hubungan keluarga: saudara kandung, anak saudara laki-laki ayah, atau anak saudara perempuan ibu, dengan ego dan target berlainan gender. Usia relatif tidak menentukan Ito. Anak saudara perempuan ayah dan anak saudara laki-laki ibu dikecualikan dalam kedua arah.

**Kesimpulan:** implementasi belum memenuhi kontrak. Pada saudara kandung semarga, kedua arah berhasil meskipun usia tidak diketahui. Pada sepupu, pipeline dapat melewatkan cabang yang sah jika bukti pasangan tambahan tidak tersedia, dan memilih Ito pada cabang yang dikecualikan jika bukti tambahan tersedia. PT013-R03 juga secara eksplisit menunjuk ke cabang yang dikecualikan. Kesalahan cakupan dapat terjadi meskipun hasil memiliki rule_id dan path_id yang valid secara teknis.

## 1. Implementasi saat ini

| Komponen | Perilaku |
|---|---|
| [FamilyRetriever](../graph/family_retriever.py) · _normalize_edge, _determine_family_side | Menjaga arah PARENT_OF. UP menuju orang tua, DOWN menuju anak; SPOUSE adalah relasi pasangan. Orang tua pertama menentukan pihak ayah atau ibu. |
| [RelationshipAnalyzer](../analyzer/relationship_analyzer.py) · _classify_sibling, _classify_parent_sibling_child, _classify_fact | U–D menghasilkan SIBLING jika satu orang tua tercatat bersama. U–U–D–D menghasilkan PARENT_SIBLING_CHILD. Analyzer menyimpan identitas orang tua, gender saudara orang tua, dan same_clan berdasarkan marga ego dan target. |
| RelationshipAnalyzer._build_mapper_evidence dan _validate_blood_parent_sibling_child_evidence pada mapper | Analyzer menemukan sisi biologis saudara orang tua → target, tetapi daftar target_parent_evidence baru diisi setelah menemukan pasangan dan bukti kedua orang tua target. Mapper mencari sisi biologis di daftar tersebut. Karena itu jalur biologis tunggal bisa terklasifikasi di analyzer lalu gagal di mapper. |
| [BirthOrderAnalyzer](../analyzer/birth_order_analyzer.py) dan [RelationshipCodeMapper](../engine/relationship_code_mapper.py) · _map_sibling | Untuk saudara berlainan gender, _map_sibling memakai SAME_CLAN_OPPOSITE_GENDER bila same_clan=True; usia tidak dipakai. Jika sama gender, usia relatif ego dibalik ke perspektif target: OLDER_SISTER, YOUNGER_SISTER, OLDER_BROTHER atau YOUNGER_BROTHER. Pembandingan birthOrder memakai ayah bersama. |
| RelationshipCodeMapper._map_parent_sibling_child | Sesudah validasi evidence, pemeriksaan ego_gender != target_gender langsung memilih SAME_CLAN_OPPOSITE_GENDER. Identitas cabang ayah/ibu dan gender saudara orang tua tersedia, tetapi tidak membatasi pemilihan kode ini. Cabang khusus maternal/paternal dan usia dijalankan setelahnya. |
| [InferenceEngine](../engine/inference_engine.py) · _adapt_fact; [master](../tuturin_rule_engine.py) · RuleEvaluator | Adaptor memeriksa gender berlawanan pada kode generik dan jarak generasi nol. Master R01 memerlukan L→P; R02 P→L. Keduanya mensyaratkan same_clan=True dan jarak nol. R03 memakai PATERNAL_AUNT_DAUGHTER, target perempuan, PATERNAL, semarga, jarak nol, tanpa syarat gender ego. Validator fakta memeriksa konsistensi klaim marga jika kedua nama tersedia. |
| Masukan kode langsung dan [domain/provisional.py](../domain/provisional.py) | Mapper juga menerima kode aturan langsung. Rule Engine yang menerima fakta terstruktur tidak merekonstruksi hubungan biologis dari kode semarga. Tanpa jalur, modul provisional dapat menampilkan Ito sebagai kemungkinan belum terverifikasi. Deskripsi TERMS untuk PT013 juga lebih luas daripada enam hubungan yang diberikan. Kandidat provisional harus dibedakan dari hasil MATCH_FOUND. |

## 2. Enam kondisi dan pola graf

L = laki-laki, P = perempuan, E = ego, T = target, G = orang tua bersama dari dua orang tua. Panah di bawah menunjukkan arah tersimpan PARENT_OF. Marga sama dipakai di kolom hasil utama untuk mengisolasi keputusan pola; uji marga berbeda/kosong ada di bagian 4.

| No. | E → T | Topologi dan aktor | Diharapkan | Perilaku aktual |
|---|---|---|---|---|
| 1 | L → P | E ← orang tua bersama → T | Ito | R01 pada bukti saudara semarga; usia tidak diperlukan. |
| 2 | P → L | E ← orang tua bersama → T | Ito | R02 pada bukti saudara semarga; usia tidak diperlukan. |
| 3 | L → P | E ← ayah ← G → saudara laki-laki ayah → T | Ito | Jalur darah tunggal INCOMPLETE; evidence tambahan menghasilkan R01. |
| 4 | P → L | E ← ayah ← G → saudara laki-laki ayah → T | Ito | Jalur darah tunggal INCOMPLETE; evidence tambahan menghasilkan R02. |
| 5 | L → P | E ← ibu ← G → saudara perempuan ibu → T | Ito | Jalur darah tunggal INCOMPLETE; evidence tambahan menghasilkan R01. |
| 6 | P → L | E ← ibu ← G → saudara perempuan ibu → T | Ito | Jalur darah tunggal INCOMPLETE; evidence tambahan menghasilkan R02. |

Pada arah balik, dua ayah tetap menjadi dua ayah dan dua ibu tetap menjadi dua ibu; peran ego dan target bertukar. Cabang silang ayah–saudara perempuan berubah menjadi ibu–saudara laki-laki, dan sebaliknya. Keduanya tetap dikecualikan. Mekanisme traversal dua arah sudah tersedia. Menguji ulang B→A diperlukan karena bukti pendukung yang tersedia di sisi target dapat berbeda.

Kriteria lama same_clan adalah syarat tambahan yang tidak tercantum pada enam kondisi baru. Dampaknya nyata, khususnya pada anak dari dua saudara perempuan yang marga endpoint-nya berbeda. Kesamaan marga juga tidak membuktikan cabang keluarga. Istilah “saudara kandung” perlu dibedakan dari kemampuan graf: satu jalur U–D hanya membuktikan satu orang tua bersama. Jika data harus membedakan saudara kandung penuh dari saudara seayah/seibu, diperlukan bukti tambahan atau keluaran ketidaklengkapan. Jangan menafsirkan orang tua kedua yang belum tercatat sebagai bukti bahwa orang tua tersebut berbeda.

## 3. Konflik dengan aturan lain

| Aturan | Titik konflik dan batas |
|---|---|
| PT013-R03 | PATERNAL_AUNT_DAUGHTER adalah anak perempuan saudara perempuan ayah, yang eksplisit dikecualikan. R03 juga dapat memilih Ito untuk perempuan → perempuan. Ini konflik pada isi master sekaligus jalur pemetaan, bukan soal usia. |
| PT018/PT019/PT020/PT021; PT016/PT017 | OLDER_SISTER → PT018-R01, YOUNGER_SISTER → PT019-R01, OLDER_BROTHER → PT020-R01, YOUNGER_BROTHER → PT021-R01. Untuk saudara laki-laki yang lebih muda dari ego laki-laki, PT021 tetap relevan. Ego perempuan → saudara laki-laki lebih muda tetap Ito menurut acuan baru. Kode sepupu sejenis memiliki aturan usia tersendiri, sebagian memakai usia paman/bibi terhadap orang tua ego. Angkang/Anggi generik tidak perlu ditambahkan sebagai alternatif Ito. |
| PT022/PT023/PT030 serta PT038/PT039/PT040 | Anak saudara ego melalui U–D–D berkategori SIBLING_CHILD, berbeda dari anak saudara orang tua ego melalui U–U–D–D. Contoh ego laki-laki: anak perempuan saudara laki-laki → BROTHER_DAUGHTER (PT022-R02); anak laki-laki/perempuan saudara perempuan → SISTER_SON/SISTER_DAUGHTER (PT023-R01/PT030-R01). PT022-R01 juga menerima DAUGHTER pada jalur DOWN. Jangan memperluas Ito ke jalur-jalur ini. |
| PT014/PT015 | MATERNAL_CLAN_MALE_SON / MATERNAL_CLAN_MALE_DAUGHTER berada setelah cabang generik berlainan gender. Pada anak saudara laki-laki ibu, kode Ito dapat menutupi cabang Lae/Pariban atau menghasilkan NO_MATCH ketika marga berbeda. Pengecualian dari Ito tidak otomatis menetapkan istilah lain; evaluasi syarat masing-masing. |
| PT014-R02 | Untuk anak laki-laki saudara perempuan ayah, terdapat validasi khusus bukti pasangan. Setelah validasi, cabang generik atau cabang PATERNAL_AUNT_DAUGHTER masih dapat menang. Perlakukan pemetaan PATERNAL_AUNT_SPOUSE_SON sebagai kasus terpisah dan uji sebelum mengubah urutan cabang. |

## 4. Matriks pengujian dan hasil

Probe luring memakai fixture graf sintetis di memori dengan InferencePipeline, analyzer, mapper, adaptor dan mesin aturan asli. Hanya retriever diganti fixture. Hasil diringkas dari status akhir dan rule_id di evidence_items. Ini bukan pengukuran terhadap individu Neo4j. **Dasar**: untuk saudara, dua jalur lewat kedua orang tua; untuk sepupu, satu jalur biologis U–U–D–D. **Lengkap**: jalur dasar sepupu ditambah jalur melalui pasangan di masing-masing sisi, sehingga evidence biologis dan pasangan tersedia di kedua arah. Maju dan balik memakai node/sisi keluarga yang sama.

Setiap kolom hasil berisi tiga eksekusi: target lebih tua / lebih muda / usia tidak diketahui. Untuk saudara, birthOrder berada pada ayah bersama. Untuk sepupu, fixture memvariasikan urutan dalam keluarga masing-masing dan urutan orang tuanya terhadap G; angka lintas keluarga tidak membuktikan usia dua sepupu. Uji perilakunya ialah Ito tidak bergantung pada tersedianya angka tersebut. R01/R02/R03 berarti MATCH_FOUND dengan evidence PT013 terkait; “INC” = INCOMPLETE, “NO” = NO_MATCH. Kelompok tiga hasil identik ditulis sekali dengan ×3.

| Hubungan maju | Gender maju | Bukti | Harapan dua arah | Aktual maju | Aktual balik |
|---|---|---|---|---|---|
| saudara kandung | L → P | dasar | Ito | R01 ×3 | R02 ×3 |
| saudara kandung | P → L | dasar | Ito | R02 ×3 | R01 ×3 |
| anak saudara laki-laki ayah | L → P | dasar | Ito | INC ×3 | INC ×3 |
| anak saudara laki-laki ayah | L → P | lengkap | Ito | R01 ×3 | R02 ×3 |
| anak saudara laki-laki ayah | P → L | dasar | Ito | INC ×3 | INC ×3 |
| anak saudara laki-laki ayah | P → L | lengkap | Ito | R02 ×3 | R01 ×3 |
| anak saudara perempuan ibu | L → P | dasar | Ito | INC ×3 | INC ×3 |
| anak saudara perempuan ibu | L → P | lengkap | Ito | R01 ×3 | R02 ×3 |
| anak saudara perempuan ibu | P → L | dasar | Ito | INC ×3 | INC ×3 |
| anak saudara perempuan ibu | P → L | lengkap | Ito | R02 ×3 | R01 ×3 |
| anak saudara perempuan ayah | L → P | dasar | di luar Ito | INC ×3 | INC ×3 |
| anak saudara perempuan ayah | L → P | lengkap | di luar Ito | R01 ×3 | R02 ×3 |
| anak saudara perempuan ayah | P → L | dasar | di luar Ito | INC ×3 | INC ×3 |
| anak saudara perempuan ayah | P → L | lengkap | di luar Ito | R02 ×3 | R01 ×3 |
| anak saudara laki-laki ibu | L → P | dasar | di luar Ito | INC ×3 | INC ×3 |
| anak saudara laki-laki ibu | L → P | lengkap | di luar Ito | R01 ×3 | R02 ×3 |
| anak saudara laki-laki ibu | P → L | dasar | di luar Ito | INC ×3 | INC ×3 |
| anak saudara laki-laki ibu | P → L | lengkap | di luar Ito | R02 ×3 | R01 ×3 |

**Kontrol pembeda.** Marga ego selalu Manurung. Untuk sepupu digunakan bukti lengkap. Baris pertama hingga keenam menguji pembatas marga pada hubungan sah. Baris lain memeriksa keluaran gender sejenis dan aturan usia. Kegagalan memperoleh Ito untuk marga kosong tidak boleh ditafsirkan sebagai bukti kekerabatannya salah.

| Hubungan maju | Gender maju | Marga target awal | Aktual maju | Aktual balik¹ |
|---|---|---|---|---|
| saudara | L → P | Nababan | INC ×3 | INC ×3 |
| saudara | L → P | kosong | INC ×3 | INC ×3 |
| ayah–saudara laki-laki | L → P | Nababan | NO ×3 | NO ×3 |
| ayah–saudara laki-laki | L → P | kosong | INC ×3 | INC ×3 |
| ibu–saudara perempuan | L → P | Nababan | NO ×3 | NO ×3 |
| ibu–saudara perempuan | L → P | kosong | INC ×3 | INC ×3 |
| saudara | L → L | Manurung | PT020-R01 / PT021-R01 / INC | PT021-R01 / PT020-R01 / INC |
| saudara | P → P | Manurung | PT018-R01 / PT019-R01 / INC | PT019-R01 / PT018-R01 / INC |
| ayah–saudara perempuan | P → P | Manurung | R03 ×3 | PT015-R01 ×3 |

¹ Saat dibalik, urutan dalam tiga eksekusi tetap mengikuti fixture maju, sehingga target yang awalnya lebih tua menjadi ego yang lebih tua. Pada cabang silang, nama hubungan pun berubah. Hasil negatif dinilai terhadap ada/tidaknya PT013; kode alternatif yang dihasilkan bukan keputusan adat baru.

**Matriks regresi tambahan yang disarankan.** Uji PT022, PT023 dan PT030 dengan U–D–D dan gender perantara yang sesuai; pastikan rule_id yang sama tetap menang dan PT013 tidak muncul. Uji individu berlainan gender tanpa jalur, hubungan perkawinan saja, orang tua kedua belum diketahui, bukti satu arah saja, dan masukan kode langsung tanpa dasar struktural. Untuk dua saudara perempuan yang anaknya berbeda marga, uji jawaban dua arah tanpa menggunakan marga sebagai pengganti bukti hubungan. Untuk setiap kasus periksa rule_id, fact_id, path_id, serta ID perantara; larang PT013 pada seluruh daftar kandidat kasus yang dikecualikan.

## 5. Rekomendasi implementasi berikutnya

1. **Ikat kelayakan Ito ke struktur.** Di _map_sibling dan _map_parent_sibling_child, pertahankan pengecekan gender endpoint dan terima tiga keluarga pola yang disepakati saja: saudara kandung, PATERNAL + saudara orang tua laki-laki, MATERNAL + saudara orang tua perempuan. Dokumentasikan standar bukti untuk saudara kandung penuh. Bila bukti kurang, kembalikan INCOMPLETE; jangan mengisi hubungan dari marga.

2. **Pisahkan evidence darah dari evidence pasangan.** Di _build_mapper_evidence, teruskan bukti PARENT_OF saudara orang tua → target segera setelah diverifikasi. Pertahankan validasi bukti pasangan pada pola yang benar-benar memerlukannya. Simpan ID orang tua ego, leluhur bersama, saudara orang tua, endpoint, dan path_id agar cabang bisa diaudit ketika urutan dibalik.

3. **Selaraskan master dan adaptor melalui perubahan yang ditinjau.** Pertahankan PT013 serta semua rule_id. R01/R02 dapat tetap menjadi identitas arah gender; prasyarat pada fakta harus membedakan pola Ito sah dari sekadar SAME_CLAN_OPPOSITE_GENDER. Tinjau syarat same_clan dan deskripsi istilah agar hubungan yang sah tidak gugur karena marga. PT013-R03 memerlukan keputusan migrasi eksplisit: pertahankan jejak ID historis serta evidence lama, dan tentukan penanganan definisi anak saudara perempuan ayah sebelum rilis. Mengubah mapper saja masih membiarkan pemanggilan langsung pada master memicu R03. Jangan memberi arti historis baru pada ID secara diam-diam.

4. **Pertahankan cabang lain dan uji balik secara independen.** Setelah cabang Ito yang sempit, teruskan pola lain ke aturan masing-masing hanya bila syarat lengkap. Pertahankan orientasi usia target untuk empat kode saudara sejenis. Jangan membalik teks jawaban maju; jalankan inferensi dengan ego/target tertukar dan tandai evidence yang kurang di salah satu arah.

5. **Perbarui kontrak tes dan jawaban provisional bersamaan dengan implementasi.** Tes lama yang mewajibkan kesamaan marga untuk Ito mendokumentasikan kebijakan sebelumnya. Tambahkan tes jalur positif, negatif, gender sejenis, marga berbeda, unknown, dan jalur balik. Tinjau saran provisional berbasis marga agar tidak menyiratkan salah satu dari enam pola telah terbukti. Tidak diperlukan perubahan skema Neo4j untuk menjalankan audit ini.

## 6. Verifikasi akhir

Seluruh **211 acceptance tests lulus** (1,20 detik; python -B -m pytest -q -p no:cacheprovider). Dua tabel hasil di atas mencakup **162 eksekusi diagnostik** tambahan, terpisah dari suite. Kelulusan suite lama dan ketidaksesuaian pada matriks baru dapat terjadi bersamaan karena kontrak yang diuji berbeda. Satu-satunya berkas yang ditambahkan adalah laporan ini. Kode, TERMS, RULES, rule_id, status validasi, dan database tidak diubah.
