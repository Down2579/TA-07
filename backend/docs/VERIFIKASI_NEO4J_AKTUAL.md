# Verifikasi Neo4j aktual TuturIn v4.0

**23 November 2026 · Database `partuturan` · Mode baca-saja**

Pipeline menghasilkan keputusan dari graf aktual pada pasangan yang diuji. Hasil ini memverifikasi alur dari ID individu melalui `FamilyRetriever`, analyzer, mapper, mesin aturan, hingga `ResponseGenerator`. Pengenalan nama oleh Qwen, percakapan interaktif lengkap, dan validasi silsilah oleh pemilik tarombo berada di luar pengujian ini.

## Koneksi dan struktur graf

Driver Python Neo4j 6.4.1 menggunakan URI serta kredensial efektif dari konfigurasi aplikasi. Di host, `127.0.0.1:7687` menerima koneksi, `verify_connectivity()` berhasil, dan `RETURN 1` menghasilkan 1 pada sesi dengan database eksplisit `partuturan`. Alamat IPv6 `::1:7687` menolak koneksi dengan kode 10061. Percobaan awal dari sandbox menghasilkan 10013 karena akses soket dibatasi. Pemeriksaan data memakai sesi `READ_ACCESS` dan kueri baca.

| Pemeriksaan | Hasil |
|---|---|
| Label dan populasi | 244 node, seluruhnya berlabel tunggal `Person`. |
| Properti | `id`, `name`, `gender`, `marga`, dan `generasi` masing-masing hadir pada 244 node. |
| Identitas | 244 ID terisi, 244 nilai berbeda, nol ID kosong setelah trim. Seluruh nama terisi. Angka ini mengukur isi saat pemeriksaan, bukan keberadaan constraint database. |
| Kualitas atribut | Enam marga berupa string kosong. Hanya satu node memiliki nilai marga yang setelah trim dan kapitalisasi persis sama dengan MANURUNG atau SIHOMBING. Sebanyak 104 node memiliki generasi berupa string kosong. Hubungan submarga dengan marga induk memerlukan rujukan domain. |
| Relasi antarindividu | 326 sisi terarah `PARENT_OF` dan 37 sisi tersimpan `MARRIED_TO`. Tidak ditemukan self-loop. Seluruh sisi orang tua memiliki properti `birthOrder`. |
| Kontrak adaptor | Kedua tipe aktual sesuai konfigurasi dan tipe kanonis. Adaptor membaca arah sisi orang tua sebagai `DOWN` dari awal ke akhir dan `UP` saat dibalik. Perkawinan ditelusuri dua arah sebagai `SPOUSE`. Kedalaman maksimum terkonfigurasi 8. |

Pada **139 dari 326** sisi orang tua, generasi kedua ujung dapat dikonversi menjadi integer. Seluruh 139 memiliki generasi anak sama dengan generasi orang tua ditambah satu. Pada 187 sisi lainnya selisih generasi tidak dapat dihitung. Contoh aktual adalah `(P001)-[:PARENT_OF {birthOrder: 1}]->(P002)`, dari generasi 0 ke 1. Ini mendukung arah orang tua menuju anak pada bagian yang dapat diperiksa. Konfirmasi genealogis independen atas semua sisi masih memerlukan pemilik tarombo.

## Hasil inferensi dan evidence

Arah kolom pasangan adalah ego menuju target. ID individu berasal dari graf. Jumlah jalur mengacu pada hasil retriever untuk pasangan tersebut. Satu ID jalur per kasus tercantum di bawah tabel, termasuk untuk pasangan dengan banyak jalur.

| Kasus | Pasangan | Contoh jalur | Jumlah jalur | Status | Istilah / evidence aturan |
|---|---|---|---:|---|---|
| A | P002 → P001 | UP | 1 | MATCH_FOUND | Amang, PT011, PT011-R01 |
| B | P001 → P002 | DOWN | 1 | MATCH_FOUND | Anak, PT038, PT038-R01 |
| C | P006 → P001 | UP, UP | 1 | RULES_NOT_ELIGIBLE | Kandidat kode GRANDFATHER dan PATERNAL_GRANDPARENT terbentuk. Evaluasi mencatat SOURCE_NOT_ELIGIBLE. Tidak ada istilah terpilih. |
| D | P042 → P183 | SPOUSE | 6 | INCOMPLETE | Pipeline melaporkan tidak ada fakta yang berhasil dipetakan. Nol evidence aturan. |
| E | P047 → P061 | SPOUSE, UP | 40 | RULES_NOT_ELIGIBLE | Nol evidence aturan dan tidak ada istilah terpilih. |
| F | P006 → P101 | UP, UP, DOWN, DOWN | 1 | INCOMPLETE | Jalur tersedia, nol evidence aturan dan tidak ada istilah terpilih. |

| Kasus | ID jalur aktual |
|---|---|
| A | `PATH-FBE0622A964E2B4BD4EB4E8A9FF56C8169EBBE2FBCA2754A686E7E4A46462735` |
| B | `PATH-152E11B87E784E38D1E9A0709306FF1730C2EAECCA094D2EBD602B83B6935B4A` |
| C | `PATH-80448259E047432DFBED59D472B65ABB63FA6ACACAD41BD1482A5193AF9EFA03` |
| D | `PATH-96C962F036D1DC80ACFC7E43C9E12CC93C18122FCE7DDE53F94851F9E180D341` |
| E | `PATH-FEE0D2EE9C7BF0388B7892046128932F040C6D5FB20FFB241EED3938CD515C5B` |
| F | `PATH-B9B6DA267C9F5BA189954DBCF1E38FD7C76CE3302353723F3790045D030995B6` |

Kasus A dan B masing-masing memiliki satu evidence. Pemeriksaan membaca `rule_id` langsung dari item evidence, mencocokkan aturan aktif ke `RULES`, dan mencocokkan `term_id` serta nama ke `TERMS`. Untuk A, evidence merujuk ke `FACT-5BFB1FFB81CCBAB6E4E24D11DEB384E4FDAD44C3259186DAC33EC5FF4605908F`. Untuk B, evidence merujuk ke `FACT-3AE8C75A42A844C32AE6D514A67EF06F191E5A37A5E112555A5C4383C9402807`. Kedua ID fakta cocok dengan hasil retrieval yang memuat ID jalur di atas. Pada kedua kasus, daftar `result.evidence.path_ids` kosong.

Pemeriksaan tambahan memberi RULES_NOT_ELIGIBLE untuk jalur UP–UP P007 → P001 dan P008 → P003 serta jalur melalui pasangan P047 → P062 dan P064 → P042. Pencarian terbatas atas saudara dengan kedua marga kosong memberi MATCH_FOUND pada 12 pasangan berarah. Hasil sampel tidak digunakan untuk memperkirakan akurasi populasi.

## Tampilan status

- **MATCH_FOUND** teramati pada data aktual. Jawaban untuk A berbunyi “Hubungan tersebut menggunakan istilah Amang. Ayah kandung.”
- **INCOMPLETE** teramati pada data aktual. Generator menyampaikan bahwa jalur belum dapat dipetakan dan meminta pemeriksaan data atau tipe relasi.
- **AMBIGUOUS** belum teramati pada sampel aktual. Uji tampilan terpisah dengan input status terkontrol menghasilkan pesan bahwa terdapat beberapa kemungkinan dan diperlukan informasi tambahan.
- **PROVISIONAL_MATCH** belum teramati pada data aktual. Seluruh 44 istilah dan 69 aturan master berstatus CONFIRMED. Uji tampilan terkontrol mengonfirmasi bahwa jawaban menyebut temuan sementara dan perlunya konfirmasi.

Status di atas adalah status inferensi. CLI utama mencetak status percakapan, yang dapat bernilai COMPLETED meskipun keputusan inferensinya INCOMPLETE. Pengujian tampilan terkontrol hanya memanggil generator dan tidak dihitung sebagai hasil inferensi graf aktual.

## Masalah dan langkah berikutnya

1. **Kelayakan sumber marga.** P001 dan P002 sama-sama memiliki marga kosong. Kode evaluator mengizinkan evaluasi saat sumber dan kedua marga tidak diketahui, tetapi dapat menolak ketika marga diketahui dan berada di luar dua nama yang didukung. Pada C, marga ego tercatat Lumbantoruan dan marga target kosong. Minta pemilik domain menetapkan kebijakan untuk marga kosong dan pemetaan submarga sebelum menafsirkan hasil sebagai validasi adat.
2. **Keterlacakan jalur.** Tambahkan uji kontrak yang menuntut proyeksi ID jalur dari fakta pendukung ke ringkasan evidence. Bukti pada A dan B saat ini dapat ditelusuri melalui fact_id.
3. **Verifikasi arah lanjutan.** Prioritaskan pengecekan 187 sisi yang generasinya tidak dapat dibandingkan terhadap sumber tarombo. Simpan penilaian kelengkapan terpisah dari keputusan inferensi.
4. **Penyajian status.** Tampilkan status inferensi berdampingan dengan status percakapan. Gunakan pasangan aktual yang disetujui pemilik tarombo untuk verifikasi ambiguitas lanjutan.

## Pengujian penerimaan

Perintah dari direktori proyek adalah `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. Seluruh **187 tes lulus**. Suite luring dan sampel graf aktual di atas merupakan dua pemeriksaan terpisah. Perubahan pada tahap ini hanya penambahan laporan.
