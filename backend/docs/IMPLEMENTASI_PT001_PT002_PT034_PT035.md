# Implementasi PT001, PT002, PT034 dan PT035

24 November 2026 · TuturIn v4.0

**Empat pasangan Neo4j yang sebelumnya AMBIGUOUS kini menghasilkan MATCH_FOUND.** Bukti pihak ayah memilih PT034, bukti pihak ibu memilih PT035. Klasifikasi kakek/nenek tetap tersedia sebagai alternatif, lengkap dengan rule_id, source_fact_id dan path_id yang sama dengan hasil utama. Master menyimpan ejaan **Opung Suhut** dan **Opung Bao**, sementara kontrak pemilik domain menggunakan **Oppung**. Ejaan TERMS dipertahankan. [Audit sebelum implementasi](AUDIT_PT001_PT002_PT034_PT035.md)

## Hasil sebelum dan sesudah

| Kondisi | Pasangan atau jenis uji | Sebelum | Sesudah · hasil utama | Alternatif dengan evidence |
|---|---|---|---|---|
| Ayah → kakek | P006 → P003 → P001 | AMBIGUOUS | PT034-R01 · Opung Suhut | PT001-R01 · Oppung Doli |
| Ayah → nenek | P053 → P047 → P183 | AMBIGUOUS | PT034-R01 · Opung Suhut | PT002-R01 · Oppung Boru |
| Ibu → kakek | P053 → P064 → P061 | AMBIGUOUS | PT035-R01 · Opung Bao | PT001-R01 · Oppung Doli |
| Ibu → nenek | P053 → P064 → P062 | AMBIGUOUS | PT035-R01 · Opung Bao | PT002-R01 · Oppung Boru |
| Pihak tidak diketahui, UP–UP dan target laki-laki terbukti | Pipeline sintetis dan master | Pihak diwajibkan; INCOMPLETE pada probe audit | PT001-R01 · Oppung Doli | Tidak ada |
| Pihak tidak diketahui, UP–UP dan target perempuan terbukti | Pipeline sintetis dan master | Pihak diwajibkan pada master dan mapper | PT002-R01 · Oppung Boru | Tidak ada |
| Gender target UNKNOWN | Pipeline sintetis dan master | Pipeline INCOMPLETE | INCOMPLETE | Tidak ada |
| Kode dan atribut spesifik tanpa path | Master langsung | Klaim paternal/maternal dapat MATCH_FOUND | Tanpa MATCH_FOUND | Tidak ada |
| Dua UP dengan gender orang tua tidak diketahui, metadata mencantumkan pihak | Pipeline sintetis dan master | Klaim legacy dapat memunculkan evidence spesifik | Hanya istilah umum sesuai gender target | Tidak ada |
| Dua jalur terverifikasi menuju satu target melalui pihak berbeda | Pipeline sintetis dan master | Prioritas spesifik belum diterapkan | AMBIGUOUS, tanpa pilihan utama | Seluruh kandidat dan bukti dipertahankan |

Keempat pasangan aktual dijalankan melalui FamilyRetriever dan InferencePipeline produksi pada database partuturan menggunakan sesi READ_ACCESS. Pada setiap pasangan, kedua hit tetap menunjuk fakta sumber dan jalur aktual yang dicatat dalam tabel provenance [audit awal](AUDIT_PT001_PT002_PT034_PT035.md). Sebagai contoh pada P006 → P001, PT034-R01 dan PT001-R01 sama-sama menunjuk `FACT-CE6FADEE09E0164A5D99C6001A39B539AF7F9285285A1C8E2A320B0AC0A0254B` dan `PATH-80448259E047432DFBED59D472B65ABB63FA6ACACAD41BD1482A5193AF9EFA03`.

## Kontrak bukti dan pemilihan

1. Pemeriksaan bersama menggunakan validasi node dan orientasi sisi dari RelationshipAnalyzer. Bukti wajib menghubungkan ego ← orang tua ← target melalui tepat dua PARENT_OF. Validator memeriksa endpoint tiap sisi, arah UP, identitas jalur dan fakta sumber, konsistensi provenance yang disertakan, dan kecocokan gender target pada fakta dan node. Evidence menyimpan ID ketiga aktor, gender orang tua dan target, lineage yang terbukti, serta kedua sisi.
2. Mapper membentuk kode umum dari gender target dan menambahkan kode spesifik hanya jika gender orang tua perantara diketahui. Tanpa gender orang tua, aturan umum tetap mensyaratkan bukti kakek/nenek. Klaim legacy dengan gender perantara tidak diketahui tidak dapat menetapkan pihak. Evaluator master memeriksa kembali bukti yang sama, termasuk saat dipanggil langsung. Kode spesifik yang menunjuk pihak berlawanan dengan jalur tidak dapat lolos.
3. Untuk fakta mentah yang sesuai, master dapat mengevaluasi kedua klasifikasi dari satu jalur. Untuk kandidat yang sudah dipecah adaptor, ID evaluasi masing-masing tetap terhubung ke fakta sumber. Jalur yang valid dengan gender target tidak diketahui tetap belum cukup untuk memilih salah satu dari empat istilah.
4. Kebijakan resolver hanya berlaku untuk kombinasi satu rule spesifik PT034-R01/PT035-R01 dan satu rule umum PT001-R01/PT002-R01 dengan himpunan saksi yang sama. Kunci pembanding mencakup source_fact_id, path_id, aktor dan klasifikasi. Bukti pihak/gender yang bertentangan, tabrakan identitas, atau kandidat umum dan spesifik dengan dukungan berbeda tidak mendapat prioritas paksa. Kebijakan spesifisitas Pahompu, Angkang dan Anggi tetap memakai jalur sebelumnya.

## Perubahan berkas

| Berkas | Alasan |
|---|---|
| [domain/grandparent.py](../domain/grandparent.py) | Pemeriksaan struktural dan penurunan kode dari bukti yang dipakai bersama mapper dan master. |
| [analyzer/relationship_analyzer.py](../analyzer/relationship_analyzer.py) | Memeriksa keselarasan ID dan arah path UP–UP sebelum normalisasi serta memperlakukan pihak sebagai UNKNOWN jika gender orang tua belum teridentifikasi. |
| [engine/relationship_code_mapper.py](../engine/relationship_code_mapper.py) | Membentuk kandidat umum dan kandidat pihak berdasarkan saksi terverifikasi. |
| [tuturin_rule_engine.py](../tuturin_rule_engine.py) | Menghapus prasyarat lineage pada PT001-R01/PT002-R01, mengikat hit ke bukti, membatasi prioritas resolver dan menyelaraskan self-test dengan kewajiban jalur. |
| [tests/test_iteration4_contract.py](../tests/test_iteration4_contract.py) | Memberikan bukti UP–UP untuk tes ketercapaian empat rule. |
| [tests/test_grandparent_contract.py](../tests/test_grandparent_contract.py) | Matriks positif/fallback, kontrol bukti rusak/hilang, metadata berlawanan, konflik lintas jalur, alternatif dan regresi resolver. |
| `docs/IMPLEMENTASI_PT001_PT002_PT034_PT035.md` | Laporan implementasi dan verifikasi. |

## Pengujian

| Lingkup | Lulus | Gagal |
|---|---:|---:|
| Modul baru empat aturan, termasuk kontrol resolver Pahompu, Angkang dan Anggi | 58 | 0 |
| Tes ketercapaian empat rule dan pemilihan cucu spesifik di test_iteration4_contract.py | 10 | 0 |
| Regresi PT013, PT014, PT015 dan PT026 (test_pt013.py + test_cross_cousin_contract.py) | 217 | 0 |
| Seluruh acceptance suite | **490** | **0** |

Suite lengkap mencakup kelompok di atas dan berjalan dalam 3,26 detik dengan `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` (0 skipped, 0 error). Regresi memeriksa pemilihan istilah, kedua rule_id dan referensi pendukung. Cakupan negatif meliputi sisi terbalik, endpoint atau perantara keliru, sisi perkawinan, gender hilang, path_id atau source_fact_id tidak konsisten dan masukan tanpa path.

## Integritas dan batas verifikasi

SHA-256 dihitung atas `json.dumps(data, sort_keys=True).encode()` dalam urutan master.

| Data | Sebelum | Sesudah |
|---|---|---|
| TERMS · 44 entri | `a1f01ca903a7225211e89aef1d8a0a429323b438e75780ecdea6d957772faac1` | Identik |
| RULES · 71 entri | `518e1e6cf443078321c98ef7d0fb85b2d4f2a7d993c141048e519ec37303f9c9` | `b99f2aa234bdbacda90bfc776efa17efa2f3d67833726b0b67106a90aa810cfd` |
| 67 rule di luar cakupan | `855f958d9c026476f3994c89a3203dd710bb06f925546a6a59abb9360a03f4de` | Identik |

Semua ID dan status validasi dipertahankan. Perubahan isi RULES hanya menghapus syarat lineage pada dua aturan umum. Tidak ada operasi tulis atau migrasi Neo4j. Pengujian aktual dimulai dari ID, mencakup empat sampel dengan pihak diketahui. Fallback dan konflik diuji di memori. Verifikasi master langsung membuktikan konsistensi struktur yang disuplai pemanggil; keaslian data keluarga bergantung pada sumbernya. Bukti yang terpotong oleh batas retrieval tetap menjadi batas sistem.

