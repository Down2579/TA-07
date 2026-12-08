# Matriks Keterjangkauan Master Rule Engine — Iterasi 4

**Makna kolom:** "Teregistrasi" berarti kode diterima oleh `InferenceEngine` saat diadaptasi. "Aturan uji sintetik" berarti tersedia **dua kasus uji langsung** (sumber Manurung dan Sihombing), dengan fakta sengaja memenuhi kondisi rule. **Ini bukan bukti bahwa analyzer graf dapat menurunkan kode itu dari semua struktur keluarga**. Kolom Neo4j nyata dibiarkan belum diverifikasi, bukan dipaksakan berstatus selesai.

Basis audit: 44 istilah, 69 aturan, 67 aktif, 2 unresolved dan 64 kode relasi aktif yang unik.

| Rule ID | Istilah | Kode relasi rule | Teregistrasi | Aturan uji sintetik | Status graf nyata |
|---|---|---|---|---|---|
| `PT001-R01` | Oppung Doli | `GRANDFATHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT002-R01` | Oppung Boru | `GRANDMOTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT003-R01` | Bou | `PATERNAL_AUNT` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT004-R01` | Amangboru | `PATERNAL_AUNT_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT005-R01` | Bapa Tua | `OLDER_PATERNAL_UNCLE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT005-R02` | Bapa Tua | `OLDER_MATERNAL_AUNT_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT006-R01` | Bapa Uda | `YOUNGER_PATERNAL_UNCLE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT006-R02` | Bapa Uda | `YOUNGER_MATERNAL_AUNT_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT007-R01` | Inang Tua | `OLDER_PATERNAL_UNCLE_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT007-R02` | Inang Tua | `OLDER_MATERNAL_AUNT` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT008-R01` | Inang Uda | `YOUNGER_PATERNAL_UNCLE_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT008-R02` | Inang Uda | `YOUNGER_MATERNAL_AUNT` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT009-R01` | Tulang | `MATERNAL_UNCLE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT009-R02` | Tulang | `MATERNAL_CLAN_MALE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT010-R01` | Nantulang | `MATERNAL_UNCLE_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT011-R01` | Amang | `FATHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT012-R01` | Inang | `MOTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT013-R01` | Ito | `SAME_CLAN_OPPOSITE_GENDER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT013-R02` | Ito | `SAME_CLAN_OPPOSITE_GENDER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT013-R03` | Ito | `PATERNAL_AUNT_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT014-R01` | Lae | `MATERNAL_CLAN_MALE_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT014-R02` | Lae | `PATERNAL_AUNT_SPOUSE_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT015-R01` | Pariban | `MATERNAL_CLAN_MALE_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT016-R01` | Angkang | `OLDER_SIBLING` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT016-R02` | Angkang | `OLDER_PATERNAL_UNCLE_CHILD` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT016-R03` | Angkang | `OLDER_MATERNAL_AUNT_CHILD` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT017-R01` | Anggi | `YOUNGER_SIBLING` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT017-R02` | Anggi | `YOUNGER_PATERNAL_UNCLE_CHILD` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT017-R03` | Anggi | `YOUNGER_MATERNAL_AUNT_CHILD` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT018-R01` | Angkang Boru | `OLDER_SISTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT018-R02` | Angkang Boru | `OLDER_PATERNAL_UNCLE_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT018-R03` | Angkang Boru | `OLDER_MATERNAL_AUNT_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT019-R01` | Anggi Boru | `YOUNGER_SISTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT019-R02` | Anggi Boru | `YOUNGER_PATERNAL_UNCLE_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT019-R03` | Anggi Boru | `YOUNGER_MATERNAL_AUNT_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT020-R01` | Angkang Baoa | `OLDER_BROTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT020-R02` | Angkang Baoa | `OLDER_PATERNAL_UNCLE_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT020-R03` | Angkang Baoa | `OLDER_MATERNAL_AUNT_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT021-R01` | Anggi Baoa | `YOUNGER_BROTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT021-R02` | Anggi Baoa | `YOUNGER_PATERNAL_UNCLE_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT021-R03` | Anggi Baoa | `YOUNGER_MATERNAL_AUNT_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT022-R01` | Boru | `DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT022-R02` | Boru | `BROTHER_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT023-R01` | Bere | `SISTER_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT024-R01` | Simatua Doli | `SPOUSE_FATHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT025-R01` | Simatua Boru | `SPOUSE_MOTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT026-R01` | Eda | `HUSBAND_SISTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT027-R01` | Tunggane | `WIFE_BROTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT028-R01` | Amang Bao | `HUSBAND_SISTER_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT029-R01` | Parumaen | `SON_WIFE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT030-R01` | Ibebere | `SISTER_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT031-R01` | Pahompu | `GRANDCHILD` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT032-R01` | Pahompu Baoa | `GRANDSON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT033-R01` | Pahompu Boru | `GRANDDAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT034-R01` | Opung Suhut | `PATERNAL_GRANDPARENT` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT035-R01` | Opung Bao | `MATERNAL_GRANDPARENT` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT038-R01` | Anak | `SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT038-R02` | Anak | `BROTHER_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT039-R01` | Paraman | `BROTHER_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT039-R02` | Paraman | `WIFE_BROTHER_SON` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT040-R01` | Maen | `BROTHER_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT040-R02` | Maen | `WIFE_BROTHER_DAUGHTER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT041-R01` | Inang Bao | `WIFE_BROTHER_SPOUSE` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT042-R01` | Tulang Rorobot | `MATERNAL_GRANDMOTHER_BROTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT043-R01` | Tulang Rorobot | `WIFE_MOTHER_BROTHER` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT044-R01` | Hela | `DAUGHTER_HUSBAND` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |
| `PT044-R02` | Hela | `BROTHER_DAUGHTER_HUSBAND` | Ya | 2/2 | Belum diverifikasi per aturan pada Neo4j asli |

## Tindak lanjut pengujian lapangan

Untuk setiap kode, buat kasus graf riil berisi pasangan ego–target yang sudah disepakati kekerabatannya. Simpan `path_id` dan audit rantai jalur → analyzer → mapper → rule ID → hasil, lalu isi kolom status menggunakan bukti kasus nyata. Jangan menambah aturan baru semata-mata demi membuat semua kolom hijau; jaga kesesuaian dengan master budaya.
