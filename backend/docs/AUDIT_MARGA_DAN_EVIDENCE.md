# TuturIn v4.0 · Audit marga dan evidence

## Dua pemeriksaan yang berbeda

Kelayakan sumber menentukan apakah suatu aturan boleh dievaluasi untuk fakta tertentu. Kesamaan marga adalah kondisi tersendiri pada aturan tertentu. Lolos pemeriksaan sumber tidak membuktikan dua orang semarga.

| Lapisan | Perilaku yang berjalan |
|---|---|
| Konfigurasi dan graf | `config.py` menentukan nama properti. `EntityResolver` dan `FamilyRetriever` mengambil nilainya. `EntityDisambiguator` memakai marga untuk tampilan klarifikasi, termasuk label “Tidak diketahui”. |
| Analisis | `RelationshipAnalyzer` membandingkan marga setelah trim dan casefold. Jika salah satu kosong, `same_clan=None`. |
| Pemetaan | Untuk saudara berlainan gender, mapper meminta `same_clan=True` untuk memetakan Ito. Klaim yang bertentangan dengan dua nama marga ditandai bermasalah. Nilai tidak diketahui menghentikan pemetaan ini. Klaim boolean eksplisit dari pemanggil langsung dapat lolos ketika nama belum lengkap. |
| Adaptasi dan master | Adapter mempertahankan `source`/punguan, marga, dan klaim kesamaan. `FactValidator` menghitung atau memeriksa klaim bila kedua nama terisi. Klaim yang bertentangan menjadi input tidak valid. `RuleEvaluator` memeriksa kelayakan sumber dan syarat tiap aturan. PT009-R02 serta PT013-R01/R02/R03 mensyaratkan `same_clan=True`. |
| Tanpa jalur | `domain/provisional.py` memberi UNVERIFIED_KINSHIP bila kedua marga sama dan masuk cakupan. Kandidat Ito untuk gender berlainan tetap bersyarat. Marga kosong, berbeda, atau di luar cakupan menghasilkan NO_GRAPH_FACTS. Boolean `same_clan=False` pada keluaran cabang ini juga bisa berarti datanya kosong. |
| Pengetahuan budaya | Pencarian JSON tentang marga menyuplai konteks jawaban pengetahuan umum. Hasilnya tidak menjadi sumber otoritatif untuk menentukan marga orang pada graf. |

## Matriks perilaku saat ada jalur

Asumsi tabel adalah tidak ada sumber punguan eksplisit dan fakta hubungan selain marga memenuhi syarat. “Lolos” berarti aturan boleh dievaluasi. Contoh uji menggunakan aturan ayah yang tidak mensyaratkan kesamaan marga.

| Marga ego | Marga target | Kelayakan sumber | Kesamaan pada jalur graf |
|---|---|---|---|
| Diketahui | Diketahui | Lolos bila minimal satu termasuk sumber yang didukung. Bila keduanya di luar cakupan, sumber ditolak, termasuk bila keduanya sama. | Benar bila sama, salah bila berbeda. |
| Kosong | Diketahui | Lolos bila marga target didukung, selain itu ditolak. | Tidak diketahui. |
| Diketahui | Kosong | Lolos bila marga ego didukung, selain itu ditolak. | Tidak diketahui. |
| Kosong | Kosong | Evaluator meloloskan fakta karena himpunan marga yang diketahui kosong. Aturan seperti FATHER dapat menghasilkan MATCH_FOUND. | Tidak diketahui. |
| Berbeda | Berbeda | Perbedaan tidak otomatis menggugurkan aturan umum. Jika salah satu masuk cakupan, aturan umum tetap dapat cocok. | Syarat kesamaan marga gagal. |

Dengan `source` eksplisit, evaluator memeriksa irisannya dengan daftar sumber aturan dan istilah. Jalur ini mendahului pemeriksaan cakupan lewat marga. Master mengenali alias “Punguan Manurung” dan “Punguan Sihombing”; perbandingan nama pada analyzer dan cabang tanpa jalur memakai normalisasi teks yang lebih sederhana. Tidak ditemukan pemetaan submarga ke induk pada pemeriksaan ini.

## Opsi yang memerlukan validasi pemilik domain

- **INCOMPLETE** bila data marga yang dipersyaratkan belum tersedia. Pemilik domain perlu menentukan aturan mana yang mewajibkan data itu dan apakah satu marga yang diketahui cukup.
- **RULES_NOT_ELIGIBLE** bila sumber sudah diketahui dan berada di luar cakupan yang disepakati. Untuk submarga, gunakan rujukan pemilik tarombo sebelum mengklasifikasikannya.
- **Pertahankan keputusan genealogis dan nyatakan cakupan belum diketahui** bila bukti hubungan cukup untuk aturan yang tidak mensyaratkan marga. Opsi ini memerlukan persetujuan tentang cara menyajikan kepastian hubungan dan kelayakan sumber secara terpisah.

Ketiga opsi adalah bahan keputusan. Perilaku evaluator dan isi TERMS/RULES tetap seperti v4.0.

## Penelusuran bukti

Sebelumnya, fakta hasil adaptasi memuat ID jalur, tetapi evaluasi aturan hanya meneruskan ID fakta saat membentuk evidence. Agregator tidak memiliki ID jalur untuk diringkas. Sekarang setiap kecocokan menyalin ID jalur yang tersedia dari fakta yang dievaluasi. ID fakta asal juga diteruskan bila tersedia, termasuk untuk fakta turunan hasil ekspansi kandidat. Jalur dan tipe sisi asli tetap tersedia pada provenance fakta. Jika evidence tidak memiliki jalur, daftar dapat tetap kosong walaupun retriever menemukan jalur lain.

| Sampel aktual, ego → target | Hasil dan verifikasi |
|---|---|
| P002 → P001 | Amang, PT011-R01. Evidence dan fakta sumber menunjuk `PATH-FBE0622A964E2B4BD4EB4E8A9FF56C8169EBBE2FBCA2754A686E7E4A46462735`. |
| P001 → P002 | Anak, PT038-R01. Evidence dan fakta sumber menunjuk `PATH-152E11B87E784E38D1E9A0709306FF1730C2EAECCA094D2EBD602B83B6935B4A`. |
| P042 → P183 | INCOMPLETE. Enam jalur diambil, nol jalur evidence. |
| P006 → P001 | RULES_NOT_ELIGIBLE. Satu jalur diambil, nol jalur evidence. |

Verifikasi aktual menggunakan sesi READ_ACCESS pada database partuturan. Pada kedua kecocokan, rule_id diperiksa terhadap term_id di master, fact_id terhadap fakta retrieval, dan source_type pada sisi adalah PARENT_OF. Uji tampilan CLI menggunakan hasil terkontrol untuk MATCH_FOUND, INCOMPLETE, AMBIGUOUS, RULES_NOT_ELIGIBLE, dan PROVISIONAL_MATCH.
