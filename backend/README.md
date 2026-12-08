# TuturIn — Iterasi 4 Profesional (Rule-First, Evidence-Based)

**Status:** prototipe penelitian dengan pengujian luring, **bukan** sistem partuturan yang sudah tervalidasi seluruhnya oleh pakar budaya. Iterasi ini adalah peningkatan kode berbasis ZIP sistem sebelumnya, bukan penulisan ulang dengan data silsilah yang direka.

## Tujuan

TuturIn membantu menjawab pertanyaan *partuturan* Batak Toba berdasarkan **fakta tarombo dalam Neo4j** dan **aturan eksplisit** pada `tuturin_rule_engine.py`. Model bahasa Ollama membantu memahami pertanyaan; pemilihan istilah kekerabatan tetap melalui rule engine. Sebuah jawaban harus memiliki arah ego→target, status, dan bukti jalur bila ada.

### Batas domain yang diterapkan

- `sources` pada istilah dan aturan mencatat referensi dokumentasi **Manurung** dan **Sihombing**. Semua marga dapat dievaluasi berdasarkan fakta kekerabatan. Evidence yang cocok menyimpan `rule_sources` dan `term_sources` secara terpisah dari `source` fakta.
- **Ito** berlaku timbal balik untuk saudara berlainan gender, anak berlainan gender dari dua saudara laki-laki atau dua saudara perempuan, serta ego perempuan kepada anak laki-laki Tulang dan arah baliknya. Jalur darah harus terverifikasi. Satu orang tua bersama cukup untuk membuktikan hubungan saudara.
- **Lae, Pariban, Eda** pada jalur anak Tulang dibedakan menurut gender ego dan target. Pada anak laki-laki Amangboru, ego laki-laki menggunakan Lae dan ego perempuan menggunakan Pariban. Kedua sisi orang tua target serta hubungan perkawinan mereka wajib terbukti. Usia dan marga tidak menentukan hasil pada jalur ini.
- **Anak** atau **Boru** dapat ditentukan dari perspektif ayah **atau ibu**.
- **Pahompu Baoa/Boru** menjadi istilah utama jika bukti gender tersedia; **Pahompu** tetap sebagai alternatif umum.
- Ketika jalur silsilah tidak tersedia tetapi marga cocok, aplikasi tidak mengklaim satu hubungan sebagai fakta. Hasil `UNVERIFIED_KINSHIP` meminta tarombo tambahan dan hanya memperlihatkan kandidat bersyarat apabila layak.
- Dua aturan asli `PT036` dan `PT037` tetap **dinonaktifkan** karena belum terselesaikan dalam sumber master, bukan diisi dengan tebakan.

## Instalasi (Windows / PowerShell)

Gunakan Python **3.10 atau lebih baru**, instalasi Neo4j, dan Ollama pada komputer Anda.

```powershell
cd TuturIn_Iterasi_4
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` dan isi `NEO4J_PASSWORD`. Pastikan `NEO4J_DATABASE` sesuai nama database yang benar-benar ada pada server Neo4j (misalnya `neo4j` untuk server dengan database default). Untuk penggunaan relasi perkawinan, isi `NEO4J_SPOUSE_RELATIONSHIP` sesuai jenis relasi yang terdapat di graf; contoh `.env.example` memakai `MARRIED_TO`. Sistem tidak mengubah skema basis data secara otomatis.

Pastikan Ollama aktif dan model yang **sama persis** dengan `OLLAMA_MODEL` sudah diunduh di komputer Anda. Jika menggunakan model lain, ganti variabel tersebut. Jalankan:

```powershell
python main.py
```

Jika Anda menggunakan Linux/macOS, gunakan `python3 -m venv .venv`, `source .venv/bin/activate`, lalu perintah instalasi/jalankan yang setara.

## Pengujian tanpa layanan eksternal

```powershell
python -m pytest -q
python -m compileall -q .
```

Saat dikemas: **177 pengujian penerimaan lulus** (24 kontrak khusus + 134 keterjangkauan aturan + 19 jalur graf sintetis). **18/18 tes internal rule engine lulus.** Tes graf memakai *fake retriever* dengan jalur sintetis, **bukan** Neo4j produksi; demikian pula NLP live belum diuji end-to-end. Lihat `docs/ITERASI_4_LAPORAN.md`.

Pengujian dari iterasi lama dipertahankan di `tests_legacy/`, terpisah dari suite penerimaan karena sejumlah tes lama menggunakan kontrak/ekspektasi versi sebelumnya atau memerlukan layanan langsung. Keseluruhan tes legacy tidak dinyatakan lulus.

## Arsitektur

```
Pertanyaan pengguna
    │
    ▼
QuestionParser (Ollama) ──> normalisasi arah pertanyaan eksplisit
    │
    ▼
EntityResolver (Neo4j) ──> klarifikasi jika nama ambigu
    │
    ▼
FamilyRetriever (Neo4j) ──> fakta jalur + provenance
    │                          └── tidak ada path: UNVERIFIED_KINSHIP
    ▼
RelationshipAnalyzer ──> RelationshipCodeMapper
    │
    ▼
InferenceEngine ──> Rule Engine (master term/rule)
    │
    ▼
ConflictResolver (spesifik>umum; konflik tetap ambigu)
    │
    ▼
ResponseGenerator (istilah deterministik + alasan/bukti)
```

Modul `knowledge/` memproses pertanyaan informasi budaya, secara terpisah dari penentuan hubungan dua individu. `ConversationPipeline` menjaga konteks klarifikasi.

## Hasil dan batas kepastian

- `MATCH_FOUND`: aturan terpenuhi dengan fakta yang cukup.
- `AMBIGUOUS`: terdapat kandidat yang benar-benar bersaing dan tidak dapat diurutkan dengan hierarki yang telah disetujui.
- `INCOMPLETE`: jalur ada tetapi metadata/aturan tidak cukup untuk konfirmasi. **Bukan** kesalahan teknis otomatis.
- `UNVERIFIED_KINSHIP`: marga cocok tetapi tidak ada silsilah yang menghubungkan; tidak boleh ditafsirkan sebagai hubungan pasti.
- `NO_MATCH`: tidak ada aturan cocok dari fakta yang cukup atau hasil lain yang lebih sesuai.

**Arah perspektif:** untuk frasa `Apa hubungan X dengan Y?`, sistem menetapkan **X sebagai ego**, **Y sebagai target**. Untuk `Y itu apanya X?`, ego=X, target=Y. Membalik urutan nama harus mengubah perspektif; ini tidak berarti istilah harus tetap sama. Pola lain yang ambigu tetap menggunakan parser dan mekanisme klarifikasi, sehingga sistem tidak mengklaim akurasi semua variasi bahasa tanpa pengujian.

## Penempatan file penting

- `tuturin_rule_engine.py` — master 44 istilah dan 69 aturan (67 aktif, dua unresolved), serta pengambilan keputusan.
- `engine/relationship_code_mapper.py` — konversi hubungan genealogis ke kode aturan.
- `engine/inference_engine.py` — normalisasi fakta dan pemanggilan rule engine.
- `analyzer/relationship_analyzer.py` — interpretasi jalur graf termasuk pola hubungan melalui perkawinan yang ada di master.
- `domain/provisional.py` — kandidat marga tanpa silsilah, status tidak terverifikasi.
- `nlp/relationship_query_normalizer.py` — arah perspektif dari bentuk kalimat eksplisit.
- `tests/` — pengujian penerimaan iterasi 4.
- `tests_legacy/` — pengujian historis untuk rujukan.
- `docs/VALIDASI_ATURAN.md` — daftar hal yang **harus** dikonfirmasi dengan pemilik domain/pakar.
- `docs/MATRIKS_CAKUPAN_ATURAN.md` — audit per-aturan yang membedakan *terdaftar*, *dapat dipicu sintetis*, dan *terverifikasi graf nyata*.

## Keamanan

`.env` asli dari file sumber **sengaja tidak disertakan**. Password default keras dalam kode telah dihapus. Jangan menyertakan kredensial, export tarombo personal, maupun hasil debugging dengan nama individu asli di repository yang dibagikan. Jika password lama pernah dibagikan, rotasi password tersebut.

## Catatan untuk pengembangan lanjutan

Registry `InferenceEngine` mencakup seluruh **64 kode hubungan unik** dari aturan aktif, tetapi **belum semua kode tersebut memiliki jalur graf yang diuji end-to-end**. Registrasi sebuah kode bukan bukti semua variasi silsilah didukung. Jalankan validasi dengan dataset Neo4j nyata, dan minta konfirmasi pada pertanyaan dalam `docs/VALIDASI_ATURAN.md` sebelum menambah atau mengubah definisi adat.
