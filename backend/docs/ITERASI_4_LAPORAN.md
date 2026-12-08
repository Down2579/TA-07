# Laporan Iterasi 4 — TuturIn

## 1. Ruang lingkup

Iterasi ini meneruskan kode awal `Ruleeee(1).zip` dengan pendekatan **patch kompatibel dan konservatif**, bukan mengganti master istilah dengan kamus spekulatif. Fokus: kesesuaian antara jalur Neo4j → analyzer → mapper → inference adapter → rule engine → respons, serta konsistensi perspektif pertanyaan.

## 2. Audit awal

Master: **44 istilah**, **69 aturan**, **67 aktif**, **2 unresolved/nonaktif**, dan **64 kode hubungan unik aktif**. Sumber memuat nama `Tulang Rorobot` pada dua ID terpisah (`PT042`/`PT043`), dengan uraian berbeda — **perlu validasi**. Sistem lama masih mengizinkan Ito saat `same_clan` tidak ada/bernilai salah, menganggap istilah umum/spesifik sebagai konflik, memisahkan jarak generasi yang tidak konsisten untuk anak saudara, dan tidak menangani `DESCENDANT` satu generasi.

## 3. Perubahan kode

1. **Validator dan rule engine:** Ito wajib `same_clan=True`; kontradiksi marga ditolak. Nilai `UNKNOWN` diperlakukan sebagai belum diketahui, bukan otomatis berarti salah. Bila bukti memilih Pahompu Baoa/Boru, Pahompu ditempatkan sebagai alternatif, bukan konflik. Beberapa istilah Angkang/Anggi umum/spesifik juga memakai hierarki yang eksplisit.
2. **Mapper/adaptor:** `DESCENDANT` generasi satu dapat menghasilkan `SON` atau `DAUGHTER` dari ego laki-laki maupun perempuan. Jarak generasi `SIBLING_CHILD` diperbaiki menjadi satu. Registry kode mencakup semua kode aktif master; kategori yang belum didukung jalur graf tetap memerlukan pembuktian.
3. **Graph path:** penambahan pengenalan pola untuk mertua, menantu, kerabat pasangan, dan jalur keluarga lain hanya bila pola dan gender mengizinkan; tidak menciptakan istilah master baru. Batas eksplorasi path masih mengikuti konfigurasi.
4. **Pertanyaan:** arah ego/target dideterminasi untuk beberapa kalimat Indonesia yang eksplisit. Pertanyaan ambigu tidak dipaksa ke sebuah arah tanpa klarifikasi.
5. **Fallback aman:** marga cocok tanpa silsilah → `UNVERIFIED_KINSHIP` dengan permintaan bukti tambahan dan kandidat bersyarat. Sistem tidak mempromosikannya menjadi `MATCH_FOUND`.
6. **Keluaran:** istilah kekerabatan dijelaskan deterministik dari hasil rule engine; model bahasa tidak diberi otoritas memilih istilah untuk hasil ini. Provenance dipertahankan.
7. **Engineering:** diagnostic berlebih dinonaktifkan, file rahasia dikeluarkan dari paket, `requirements.txt`/`.env.example`/`pytest.ini` ditambahkan; tes lama disimpan sebagai arsip tanpa dicampur dengan tes penerimaan.

## 4. Bukti pengujian

| Pengujian | Hasil | Keterangan |
|---|---:|---|
| Kontrak rule/mapper/inference dan parafrase | **24 lulus** | Tanpa Neo4j dan Ollama |
| Keterjangkauan 67 aturan × 2 sumber domain | **134 lulus** | Fakta sintetis eksplisit, bukan jalur graf |
| Graph analyzer+pipeline, data sintetis | **19 lulus** | Parent, child, grandchild, affinal, incomplete, provisional |
| Tes internal rule engine | **18/18 lulus** | Konsistensi master dan berbagai istilah |
| Sintaks Python | **lulus** | `python -m compileall -q .` |
| Neo4j dan Ollama nyata | **belum diuji** | Perlu lingkungan pengguna |
| Tes legacy iterasi sebelumnya | **belum diverifikasi kompatibel** | Dipindah ke `tests_legacy/` |

Sebanyak 67 aturan aktif juga terbukti dapat dipicu masing-masing dengan prasyarat data yang sesuai di kedua sumber domain, tetapi belum membuktikan graf dapat menyuplai semua fakta tersebut. Pengujian ini memvalidasi mekanisme pada skenario yang dicakup; **bukan** bukti akurasi budaya 100% atau semua jalur graf terimplementasi. Hasil numerik tidak boleh disamakan dengan tingkat akurasi pada data nyata.

## 5. Residual risk

- **Batas cakupan inferensi graf:** meskipun semua 64 kode master terdaftar, belum seluruh kode memiliki tes jalur nyata. Gabungan garis paternal/maternal, perkawinan bertingkat, dan rekonstruksi birth-order harus diuji pada graf yang relevan.
- **Ketergantungan struktur Neo4j:** label, nama atribut, orientasi `PARENT_OF`, dan `MARRIED_TO` harus sesuai data, sehingga graph pattern yang benar masih mungkin gagal bila skema asli tidak cocok.
- **Pengetahuan domain:** sejumlah istilah (mis. `Tulang Rorobot`, hubungan saudara istri menurut umur, istilah Oppung) membutuhkan kesepakatan pakar sebelum diubah.
- **Ketidakpastian data:** marga sama saja bukan silsilah; jika relasi tidak ditemukan, sistem menahan jawaban pasti.
- **NLP:** normalizer mendukung beberapa bentuk eksplisit yang diuji, bukan setiap parafrase bahasa Batak/Indonesia. Query lain perlu disambiguasi.
- **Kinerja:** kedalaman graf `KG_MAX_TRAVERSAL_DEPTH` dan batas hasil path dapat membuat kasus nyata tidak lengkap.

## 6. Kriteria penerimaan berikutnya (di lingkungan pengguna)

1. Pastikan koneksi Neo4j dan model Ollama sesuai `.env`.
2. Ambil sampel pasangan Manurung/Sihombing dan kerabat terkait dari data tarombo yang terverifikasi; simpan ekspektasi berdasarkan persetujuan pemilik data/pakar.
3. Uji pasangan itu dengan kalimat setara dari arah ego yang sama, kemudian balik ego↔target; bandingkan dengan aturan yang relevan, bukan mengharuskan istilah invers identik.
4. Rekam `path_id`, kode hubungan, aturan terpicu, kandidat utama/alternatif, status dan alasan ketidakpastian.
5. Untuk 64 kode aktif, catat mana yang memiliki contoh graf terverifikasi, contoh luring, atau masih hanya tersedia sebagai aturan. Jangan memberi label “semua tercakup” sebelum pengujian nyata.
6. Tandai keputusan budaya yang belum disetujui di `docs/VALIDASI_ATURAN.md`.
