# Audit PT001, PT002, PT034 dan PT035 · TuturIn v4.0

**24 November 2026. Implementasi belum memenuhi kontrak prioritas.** Pada keempat kombinasi yang diuji pada database aktual, pipeline mengenali gender kakek/nenek dan pihak keluarga dengan tepat. Satu jalur menghasilkan dua hit aturan. ConflictResolver mempertahankan kedua kandidat dengan status AMBIGUOUS dan selected_term_id kosong. Ada pula perbedaan kontrak bukti antara pipeline graf dan master yang dipanggil langsung.

## Matriks positif pada Neo4j aktual

Pengujian memakai database `partuturan`, sesi `READ_ACCESS`, dan kueri MATCH yang sama untuk seluruh kondisi: `(ego:Person)<-[:PARENT_OF]-(orang_tua:Person)<-[:PARENT_OF]-(target:Person)`. Satu pasangan dipilih per kombinasi menurut gender orang tua perantara dan target. Tiap pasangan kemudian dijalankan dari ID melalui InferencePipeline dan FamilyRetriever produksi. Gender ego tidak disyaratkan oleh keempat aturan.

| Pihak / gender target | Ego → orang tua → target | Evidence umum | Evidence spesifik | Utama menurut kontrak | Hasil aktual |
|---|---|---|---|---|---|
| Ayah / laki-laki | P006 → P003 → P001 | PT001-R01 · Oppung Doli | PT034-R01 | Oppung Suhut | AMBIGUOUS · kosong |
| Ayah / perempuan | P053 → P047 → P183 | PT002-R01 · Oppung Boru | PT034-R01 | Oppung Suhut | AMBIGUOUS · kosong |
| Ibu / laki-laki | P053 → P064 → P061 | PT001-R01 · Oppung Doli | PT035-R01 | Oppung Bao | AMBIGUOUS · kosong |
| Ibu / perempuan | P053 → P064 → P062 | PT002-R01 · Oppung Boru | PT035-R01 | Oppung Bao | AMBIGUOUS · kosong |

**Hasil per kriteria:** 4/4 tepat untuk klasifikasi gender, 4/4 tepat untuk garis keluarga, 0/4 tepat untuk pemilihan istilah utama. Pada setiap baris, kedua evidence memiliki rule_id berbeda dan menunjuk source_fact_id serta path_id yang sama. Keempat probe graf di memori mereproduksi status, pasangan rule ID, dan hasil utama kosong yang sama.

| Jalur aktual | source_fact_id bersama | path_id bersama |
|---|---|---|
| P006 → P003 → P001 | `FACT-CE6FADEE09E0164A5D99C6001A39B539AF7F9285285A1C8E2A320B0AC0A0254B` | `PATH-80448259E047432DFBED59D472B65ABB63FA6ACACAD41BD1482A5193AF9EFA03` |
| P053 → P047 → P183 | `FACT-BDB2B81C41E2BA8F69F1940E67D8B3DE21A90C8A7AD93A4E5E1166AF88959793` | `PATH-42DBE2696BE8E5F84426AC48CBC9A4CF37BC86EFC1D27D9EC642CDF102C0EAF4` |
| P053 → P064 → P061 | `FACT-D9AA92D9ACAF929CE268B013C604DAB6CB649BF48582F7EC35605AEACA95E98F` | `PATH-16B300709D68EA22AE23CF8086A475B028D324B02F48CF0C8AA868FA93C10AB7` |
| P053 → P064 → P062 | `FACT-83AABC1D53FA6057D7380119A9DBD0103A478ED3033AE520C7AE4562377D29F9` | `PATH-DA271A5AF727E967F40B255EA01C3BF3E348AB1486342033936300C3030717A0` |

## Master dan alur implementasi

| Komponen | Perilaku yang menentukan hasil |
|---|---|
| TERMS dan RULES | PT001-R01 (`GRANDFATHER`) menerima target MALE pada PATERNAL atau MATERNAL. PT002-R01 (`GRANDMOTHER`) menerima FEMALE pada kedua pihak. PT034-R01 (`PATERNAL_GRANDPARENT`) hanya menerima nilai lineage PATERNAL, PT035-R01 (`MATERNAL_GRANDPARENT`) hanya MATERNAL. Keduanya menerima MALE dan FEMALE. Keempatnya meminta generation_distance=2. Nama tersimpan PT034/PT035 ialah **Opung Suhut / Opung Bao** (satu p), sedangkan kontrak menggunakan **Oppung**. Nilai CONFIRMED merupakan metadata master. |
| FamilyRetriever | `_normalize_edge` mempertahankan orientasi PARENT_OF dan `_determine_family_side` mengambil gender node pertama setelah ego pada langkah UP. Orang tua laki-laki memberi PATERNAL, perempuan memberi MATERNAL. |
| RelationshipAnalyzer | `_classify_lineal_relationship` memeriksa sisi PARENT_OF dan arah sebenarnya untuk setiap UP. Dua UP memberi ANCESTOR berjarak 2. `_resolve_family_side` membaca gender node perantara. Jika gender tidak dikenali, ia dapat memakai field legacy family_side dari fakta sumber. |
| RelationshipCodeMapper | `_map_ancestor_descendant` membentuk dua kandidat dari struktur yang sama. Gender target menghasilkan GRANDFATHER atau GRANDMOTHER, sedangkan pihak menghasilkan PATERNAL_GRANDPARENT atau MATERNAL_GRANDPARENT. Saat pihak atau gender target tidak tersedia, pipeline standar tidak menghasilkan istilah. |
| InferenceEngine | Mengembangkan kandidat menjadi fakta evaluasi terpisah dan mempertahankan referensi ke fakta sumber serta jalur. `_validate_generational_candidate` memeriksa jarak, gender atau lineage sesuai kode kandidat. |
| FactValidator dan RuleEvaluator | Menormalisasi masukan, mencocokkan kode dan kondisi target_gender, lineage serta generation_distance. Pada empat rule ini evaluator tidak mensyaratkan path atau mencocokkan lineage yang diklaim dengan node orang tua pada path. Karena itu pembatas PT034/PT035 bersifat atribut pada master langsung dan diperkuat oleh traversal pada pipeline standar. |
| ConflictResolver | `_specific_selection` hanya menerapkan keluarga spesifisitas Pahompu, Angkang dan Anggi. PT001/PT002/PT034/PT035 tidak termasuk. `resolve` menetapkan AMBIGUOUS ketika lebih dari satu istilah lolos dan tidak ada pemenang spesifik. |

Sumber kode: [retriever](../graph/family_retriever.py), [analyzer](../analyzer/relationship_analyzer.py), [mapper](../engine/relationship_code_mapper.py), [adaptor inferensi](../engine/inference_engine.py), [master dan resolver](../tuturin_rule_engine.py).

## Probe negatif dan batas kontrak bukti

| Masukan / pemeriksaan | Hasil teramati | Penilaian |
|---|---|---|
| Dua jalur pihak ayah pada matriks aktual; dua jalur pihak ibu | Tidak ada PT035 pada sampel ayah dan tidak ada PT034 pada sampel ibu | Lulus pemisahan pihak pada graf standar |
| UP–UP, ayah diketahui, gender target UNKNOWN | INCOMPLETE, tanpa kandidat terpilih atau hit | Lulus pencegahan tebakan gender |
| UP–UP, target laki-laki, gender orang tua dan pihak tidak diketahui | INCOMPLETE, tanpa hit | Lulus pencegahan tebakan pihak. Aturan umum pun belum dikeluarkan pada masukan ini. |
| UP–UP, gender orang tua UNKNOWN tetapi metadata legacy menyatakan PATERNAL | AMBIGUOUS, evidence PT001-R01 dan PT034-R01 | Risiko pada fakta masukan legacy. Klaim pihak cukup untuk menghasilkan evidence spesifik meski identitas ayah sebagai ayah belum dibuktikan. |
| Master langsung, kode spesifik berlawanan dengan atribut lineage (kedua arah) | NO_MATCH pada kedua probe | Lulus konsistensi kode–atribut |
| Master langsung, gender target diketahui, lineage hilang | Kode PATERNAL_GRANDPARENT dan GRANDFATHER masing-masing INCOMPLETE | Tanpa istilah spesifik; master juga mensyaratkan salah satu lineage untuk aturan umum |
| Master langsung, MATERNAL_GRANDPARENT, lineage MATERNAL, target UNKNOWN | INCOMPLETE | Gender tidak ditebak |
| Master langsung tanpa path, jarak 2, gender dan lineage terisi sesuai kode spesifik | MATCH_FOUND PT034 untuk klaim paternal, MATCH_FOUND PT035 untuk klaim maternal | Gagal persyaratan bukti garis keluarga |
| Master langsung dengan path E → P → G melalui orang tua laki-laki, tetapi kode dan lineage mengklaim MATERNAL | MATCH_FOUND PT035 | Gagal. Bahkan keberadaan path yang bertentangan tidak menggugurkan klaim. |

## Pengujian yang dijalankan

- **Aktual:** empat panggilan pipeline terhadap pasangan di matriks. Tidak ada operasi tulis ke Neo4j. Uji ini dimulai dari ID individu, tanpa parser percakapan.
- **Di memori:** empat probe positif pipeline, tiga variasi pipeline untuk data kurang/legacy, dan delapan probe master langsung. Pemeriksaan negatif antarpihak juga menggunakan evidence keempat sampel positif. Data negatif tidak dimasukkan ke database.
- **Tes repository:** `python -B -m pytest -q -p no:cacheprovider tests/test_iteration4_contract.py -k "PT001-R01 or PT002-R01 or PT034-R01 or PT035-R01"` memberi **8 passed, 164 deselected** di modul tersebut. Tes parametrik ini memeriksa ketercapaian rule per fakta sintetis; kelulusannya konsisten dengan kegagalan pemilihan utama pada matriks. Suite lainnya tidak dijalankan.

## Perubahan minimal yang direkomendasikan untuk tahap implementasi

1. **Resolver:** tambahkan kebijakan terbatas pada empat ID ini. Jika ada tepat satu pihak yang **terbukti** dan satu klasifikasi gender yang konsisten pada fakta/jalur yang sama, pilih PT034 atau PT035 dan pertahankan PT001 atau PT002 sebagai alternatif dengan evidence asal. Hindari menutupi konflik bila dua pihak berbeda, gender bertentangan, atau ada kandidat keluarga aturan lain. Penambahan ini tidak memerlukan empat pola traversal ataupun perubahan prioritas global.
2. **Kontrak bukti:** pada evaluasi PT034/PT035, verifikasi path_id, endpoint, dua sisi PARENT_OF yang berorientasi UP, ID orang tua perantara serta gender perantara yang mendukung lineage. Periksa juga kesesuaian gender target dengan node akhir. Pakai pemeriksaan yang sama untuk fakta pipeline dan master langsung. Perlakukan lineage legacy yang belum ditopang jalur sebagai informasi belum lengkap. Tentukan secara eksplisit bersama pemilik domain apakah istilah umum saja boleh dipilih ketika target diketahui kakek/nenek tetapi pihak belum terverifikasi.
3. **Regresi:** jadikan matriks empat kondisi dan probe negatif sebagai tes permanen saat implementasi disetujui. Periksa selected_term_id, alternative_term_ids, kedua rule_id dan referensi source_fact_id/path_id. Tambahkan kasus dua pihak sekaligus agar perbaikan tidak menghilangkan ambiguitas yang sah.
4. **Berkas yang perlu diubah:** [tuturin_rule_engine.py](../tuturin_rule_engine.py) untuk resolver serta evaluasi struktural rule spesifik; [tests/test_iteration4_graph_pipeline.py](../tests/test_iteration4_graph_pipeline.py) untuk prioritas dan provenance; [tests/test_iteration4_contract.py](../tests/test_iteration4_contract.py) untuk masukan langsung dan penyesuaian fixture ketercapaian. Periksa [analyzer/relationship_analyzer.py](../analyzer/relationship_analyzer.py) jika status bukti legacy perlu ditandai sebelum mapping. Konfirmasikan ejaan tampilan secara terpisah sebelum menyentuh TERMS.

**Kesimpulan:** jalur dan gender pada keempat sampel aktual sudah menghasilkan evidence yang diharapkan. Implementasi memerlukan perubahan pada pemilihan hasil utama dan verifikasi bukti pihak keluarga. Satu-satunya berkas yang dibuat pada tahap ini adalah laporan audit ini.
