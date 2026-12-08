# Perlu Validasi Pemilik Sistem / Pakar Adat

Perubahan di bawah ini **sengaja belum ditebak atau diaktifkan secara sepihak**. Mohon konfirmasi sebelum pembaruan berikutnya.

1. **Istilah untuk kakek/nenek:** bila jalur yang sama memenuhi nama berbasis gender (`Oppung Doli` atau `Oppung Boru`) sekaligus berbasis pihak (`Opung Suhut` atau `Opung Bao`), manakah jawaban **utama**? Apakah salah satu istilah cukup menjadi sinonim/alternatif, atau semuanya harus ditampilkan sebagai konteks yang berbeda? (Saat ini konflik yang belum punya kebijakan tetap ditandai ambigu.)
2. **Tulang Rorobot PT042/PT043:** dua ID aturan mengandung nama yang sama tetapi definisi berbeda. Apakah keduanya memang disebut **Tulang Rorobot**, atau salah satu istilah/definisi master perlu diperbaiki? (Saat ini keduanya dipertahankan persis sebagai dua entri terpisah.)
3. **Saudara laki-laki istri:** aturan `WIFE_BROTHER` dari master mensyaratkan informasi umur relatif untuk memilih istilah terkait. Apakah jika umur tidak diketahui sistem harus meminta umur, atau ada istilah umum yang sah secara adat untuk ditampilkan tanpa membedakan umur? (Saat ini `INCOMPLETE`, tidak menebak.)
4. **Kandidat marga tanpa silsilah:** untuk pasangan semarga dengan gender yang sama, apakah sistem boleh menampilkan **kandidat bersyarat** menurut umur (mis. Angkang/Anggi) *jika umur tersedia*, atau cukup meminta informasi silsilah lebih dahulu? (Saat ini pilihan konservatif: tidak memberikan kandidat tanpa jalur.)

### Telah disepakati dan diterapkan

- Domain utama penelitian: Manurung dan Sihombing.
- Ito hanya jika kesamaan marga terbukti.
- Pahompu Baoa/Boru sebagai istilah utama; Pahompu sebagai alternatif umum.
- Anak/Boru dapat dilihat dari ayah dan ibu.
- Semarga tetapi tidak mempunyai silsilah penghubung → kandidat **belum terverifikasi**; tidak boleh diakui hubungan pasti.

Perubahan definisi partuturan di luar keputusan di atas harus menambah uji penerimaan dan mempertahankan catatan sumber/validator.
