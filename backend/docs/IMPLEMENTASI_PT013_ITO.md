# Implementasi PT013 Ito pada TuturIn v4.0

Pada matriks audit 162 kasus, **96 dari 96 hubungan yang memenuhi kontrak menghasilkan Ito**, dan **0 dari 66 kontrol menghasilkan Ito**. Sebelum perbaikan, 36 hubungan yang memenuhi kontrak dan 27 kontrol menghasilkan Ito. Acuan domain ialah enam kondisi yang disetujui dan keputusan pemilik domain bahwa satu orang tua bersama cukup apabila jalurnya terverifikasi. Pengujian dilakukan dengan graf sintetis melalui pipeline asli. Tidak ada akses atau operasi tulis ke Neo4j dalam pekerjaan ini.

## Bukti per kondisi budaya

Jumlah dihitung menurut arah ego saat inferensi dijalankan. Maju dan balik menggunakan keluarga yang sama. Kolom sebelum dan sesudah menghitung pemilihan PT013.

| Hubungan ego dengan target | Gender ego → target | Kasus | Sebelum | Sesudah | Aturan pada seluruh hasil baru |
|---|---|---:|---:|---:|---|
| Saudara dengan orang tua bersama | L → P | 12 | 6 | 12 | PT013-R01 |
| Saudara dengan orang tua bersama | P → L | 12 | 6 | 12 | PT013-R02 |
| Anak saudara laki-laki ayah | L → P | 18 | 6 | 18 | PT013-R01 |
| Anak saudara laki-laki ayah | P → L | 18 | 6 | 18 | PT013-R02 |
| Anak saudara perempuan ibu | L → P | 18 | 6 | 18 | PT013-R01 |
| Anak saudara perempuan ibu | P → L | 18 | 6 | 18 | PT013-R02 |

Pada tiga topologi tersebut, hasil tetap berlaku untuk urutan kelahiran lebih tua, lebih muda, atau tidak tersedia. Pada sepupu, angka urutan kelahiran berasal dari keluarga masing-masing. Kasus kontrol marga mengubah marga satu endpoint menjadi Nababan atau kosong dan menjalankan kedua arah. Tes tambahan memeriksa kedua marga kosong dan hanya satu orang tua bersama.

## Alur implementasi dan evidence

1. Analyzer meneruskan sisi terverifikasi dari saudara orang tua menuju target segera setelah sisi ditemukan. Status `BLOOD_PARENT_VERIFIED` menandai bukti itu saat pasangan dan orang tua kedua belum terverifikasi. Pemeriksaan khusus pasangan tetap berlaku untuk PT014-R02.
2. Mapper memakai `ITO_KINSHIP` untuk saudara berlainan gender dan dua cabang sepupu paralel. Untuk saudara sejenis, pemetaan usia tetap berlaku. Anak saudara laki-laki ibu mencapai aturan PT014/PT015 yang sudah ada. Anak laki-laki saudara perempuan ayah mencapai PT014-R02 jika bukti pasangan dan kedua sisi orang tua tersedia.
3. Mapper, adaptor dan evaluator master memakai pemeriksaan jalur yang sama. Jalur harus mengikat ID fakta untuk ego dan target ke endpoint dengan gender yang sesuai, memiliki ID jalur konsisten dan node berbeda, serta membuktikan setiap sisi PARENT_OF beserta arah tersimpan dan arah traversal. Saudara memerlukan UP–DOWN. Sepupu memerlukan UP–UP–DOWN–DOWN dengan gender kedua orang tua sama dan diketahui. Adaptor mempertahankan kategori saudara atau anak saudara orang tua menurut jalur. Fakta dengan kode saja tidak mencukupi pada pemanggilan master langsung.
4. R01 dan R02 mempertahankan arah gender dan jarak generasi nol. Syarat semarga dihapus pada kedua aturan tersebut. Evidence memuat rule_id, fact_id, path_id, endpoint, orang tua ego, leluhur bersama, arah, dan saudara orang tua bila relevan. Path asli tetap tersedia melalui fakta sumber. R03 mempertahankan ID, definisi historis cabang, sumber dan status CONFIRMED. Flag enabled=False dan disabled_reason menyimpan keputusan penghentian penerapannya.
5. Bila hanya marga yang tersedia, jalur provisional mengembalikan daftar kandidat kosong. Pada marga sama dalam cakupan lama, status UNVERIFIED_KINSHIP tetap meminta data silsilah.

Contoh sintetis, dua ibu dengan anak berlainan marga: E ← P ← G → B → T. Keputusan maju mengikat PT013-R01 ke F0/P0 dengan orang tua ego P, leluhur G, dan saudara orang tua B. Pada arah balik, peran P dan B tertukar dan PT013-R02 yang terpilih. ID F0/P0 bersifat lokal bagi setiap eksekusi fixture. Pada fixture dengan tambahan jalur pasangan, hanya jalur darah tersebut menyumbangkan evidence Ito. Untuk saudara dengan dua jalur orang tua bersama, kedua fakta pendukung dapat ditelusuri secara terpisah.

## Pembandingan 162 probe

Matriks [audit awal](AUDIT_PT013_ITO.md) direkonstruksi sebagai tes berparameter. Retriever menggunakan fixture di memori. Analyzer, mapper, adaptor, penggabungan evidence, dan rule engine dijalankan pada setiap kasus. Baseline diambil sebelum perubahan kode produksi.

| Status akhir dan term | Sebelum | Sesudah |
|---|---:|---:|
| MATCH_FOUND · PT013 | 63 | 96 |
| MATCH_FOUND · PT014 | 0 | 18 |
| MATCH_FOUND · PT015 | 3 | 15 |
| MATCH_FOUND · PT018/PT019/PT020/PT021 | 8 | 8 |
| INCOMPLETE | 76 | 10 |
| NO_MATCH | 12 | 0 |
| RULES_NOT_ELIGIBLE | 0 | 15 |
| **Total** | **162** | **162** |

- Pada 48 probe cabang silang berlainan gender, 24 sebelumnya menghasilkan Ito. Sesudah perubahan, tidak satu pun memilih atau mencalonkan PT013. Pada enam probe cabang silang perempuan → perempuan, tiga hasil maju R03 berhenti pada RULES_NOT_ELIGIBLE dan tiga hasil balik tetap PT015-R01.
- Dari 10 hasil INCOMPLETE akhir, enam adalah anak laki-laki saudara perempuan ayah dengan bukti pasangan kurang untuk PT014-R02. Empat lainnya adalah saudara sejenis dengan usia tidak diketahui. Seluruh 15 RULES_NOT_ELIGIBLE adalah cabang anak perempuan saudara perempuan ayah yang sebelumnya dapat mencapai R03. Tidak ada istilah alternatif baru yang ditetapkan untuk cabang tersebut.
- Kontrol anak dari saudara ego melalui UP–DOWN–DOWN memeriksa PT022-R02, PT023-R01, PT030-R01, PT038-R02, PT039-R01, dan PT040-R01 berikut ID fakta, jalur, dan perantara. Kontrol cabang silang memeriksa PT014-R01/R02 serta PT015-R01. Kasus langsung mencakup kode lama tanpa jalur, kode baru tanpa jalur, endpoint atau gender bertentangan, sisi terbalik/tidak konsisten, sisi pasangan, ID jalur berbeda, serta R03 nonaktif.

## Acceptance tests dan integritas master

Perintah dari akar proyek: `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`. Baseline **211 lulus**. Setelah implementasi **389 lulus**, termasuk **162 probe**. Dua parameter lama yang menguji ketercapaian semua aturan aktif tidak lagi mengikutsertakan R03, karena R03 kini nonaktif. Tes khusus menguji bahwa R03 tetap tercatat dan ditolak bahkan dengan konfigurasi inklusif. Ekspektasi lama yang mewajibkan marga sama atau memberi kandidat Ito tanpa jalur diperbarui mengikuti kontrak domain.

SHA-256 dihitung atas `json.dumps(data, sort_keys=True).encode()` dengan urutan daftar sumber dipertahankan.

| Data | Sebelum | Sesudah |
|---|---|---|
| TERMS | `324dfeccc85de9c99bef88ef844236ec951115d1c8d5686146fe5af9af1c07bd` | `4dbd4ee9722fdd2935fb3645b39c48ef1d1cc503254a5d4751100d9373e29c9c` |
| RULES | `e988cabe4c202938aeac6e6f87825e4d18580a24a020466e56bf8ec223b31740` | `f9a8f9c26cf4e3298068b02d416c72c33f2031192dcfcb920075bec5aa110b37` |
| TERMS selain PT013 | `45d282e4fab9577e4ca092ec068eafab00516e75720f93bfe745e9bb3ffe1e7f` | identik |
| RULES selain PT013 | `53b93f01b2f2a88e5bc8f7756a64e78016404946e6e6a76445154247fa6801d5` | identik |

## Berkas yang berubah

| Berkas | Perubahan |
|---|---|
| [analyzer/relationship_analyzer.py](../analyzer/relationship_analyzer.py) | Penerusan bukti biologis tunggal dan statusnya. |
| [domain/ito.py](../domain/ito.py) | Pemeriksaan jalur PT013 dan identitas pendukung. |
| [engine/relationship_code_mapper.py](../engine/relationship_code_mapper.py) | Pemetaan saudara dan sepupu serta pemilihan cabang silang. |
| [engine/inference_engine.py](../engine/inference_engine.py) | Registrasi kode Ito, verifikasi saat adaptasi, dan kategori struktural. |
| [tuturin_rule_engine.py](../tuturin_rule_engine.py) | Deskripsi PT013, R01/R02, penonaktifan historis R03, pemeriksaan master, evidence dan tes bawaan. |
| [domain/provisional.py](../domain/provisional.py) | Penghapusan kandidat Ito berbasis marga. |
| [tests/test_iteration4_contract.py](../tests/test_iteration4_contract.py) | Kontrak bukti struktural dan ketercapaian aturan aktif. |
| [tests/test_iteration4_graph_pipeline.py](../tests/test_iteration4_graph_pipeline.py) | Pemeriksaan kandidat kosong pada graf tanpa jalur. |
| [tests/test_pt013.py](../tests/test_pt013.py) | Reproduksi matriks audit serta kontrol jalur, bukti, aturan tetangga dan panggilan langsung. |
| [README.md](../README.md) | Cakupan PT013 dan standar bukti. |
| `docs/IMPLEMENTASI_PT013_ITO.md` | Laporan implementasi dan verifikasi. |

## Batas verifikasi

Perilaku atas data keluarga aktual bergantung pada jalur yang dikembalikan retriever, kelengkapan gender, serta akurasi sisi PARENT_OF pada tarombo. Pemeriksaan master menguji konsistensi fakta terstruktur yang diberikan pemanggil. Ia tidak melakukan kueri ke Neo4j untuk mengautentikasi asal fakta. Tidak ada perubahan data keluarga, skema database, ID master, atau status validasi aturan.

