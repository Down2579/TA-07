
import json
import re
import math
from pathlib import Path


# ============================================================
# KONFIGURASI FILE
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FILE_PENGETAHUAN = (
    PROJECT_ROOT / "data" / "pengetahuan_batak.json"
)


# ============================================================
# KONFIGURASI KATA
# ============================================================

KATA_UMUM = {
    "apa", "itu", "siapa", "arti", "artinya",
    "pengertian", "jelaskan", "adalah", "dalam",
    "dari", "istilah", "ya", "kah", "yang",
    "dimaksud", "tentang", "dan", "atau",
    "maksud", "makna", "dengan",
    "sebutan", "untuk", "seorang", "seseorang",
    "memiliki", "mempunyai", "sebuah",
    "disebut", "adalahnya"
}


# Kata yang terlalu umum untuk menentukan topik utama.
# Kata-kata ini tetap dapat digunakan sebagai konteks,
# tetapi tidak menjadi penentu utama hasil pencarian.
KATA_KONTEKS = {
    "batak",
    "toba"
}


# Istilah yang terlalu umum dan tidak boleh mendapatkan
# bonus kecocokan judul secara otomatis.
ISTILAH_UMUM = {
    "anak",
    "orang",
    "keluarga",
    "hubungan",
    "partuturan",
    "marga"
}


# Kata umum yang tetap diperhitungkan dalam pencarian,
# tetapi bobotnya dikurangi agar tidak mendominasi hasil.
KATA_BOBOT_RENDAH = {
    "kelompok",
    "keluarga",
    "hubungan",
    "kehidupan",
    "kerabat",
    "masyarakat",
    "digunakan",
    "seseorang",
    "melalui",
    "adat",
    "pihak",
    "orang",
    "sistem",
    "kekerabatan",
    "memiliki",
    "sebutan",
    "untuk"
}

# Kata yang umum digunakan untuk membentuk pertanyaan.
# Tidak digunakan sebagai penentu relevansi topik.
KATA_PERTANYAAN_UMUM = {
    "penyebab",
    "utama",
    "terjadinya",
    "bagaimana",
    "fungsi",
    "pada",
    "cara",
    "kerja",
    "tahapan"
}

# Alias satu kata yang terlalu ambigu untuk langsung
# menentukan bahwa pertanyaan berkaitan dengan Batak.
ALIAS_AMBIGU = {
    "abang",
    "lae",
    "ito",
    "cucu"
}


# ============================================================
# ALIAS PENGETAHUAN BATAK TOBA
# ============================================================

# Nilai alias harus sesuai dengan judul entri yang ada di JSON.
ALIAS_PENGETAHUAN = {

    # --------------------------------------------------------
    # Partuturan dan Dalihan Na Tolu
    # --------------------------------------------------------

    "hula hula": [
        "Pengertian Hula-hula"
    ],
    "dongan tubu merupakan salah satu unsur dalam dalihan na tolu": [
        "Pengertian Dongan Tubu"
    ],
    "berdasarkan apa seseorang menentukan hubungan dan panggilan dalam partuturan": [
        "Pengertian Partuturan"
    ],
    "dalihan na tolu terdiri dari hula hula dongan tubu dan boru": [
    "Kedudukan dan Fungsi Tiga Unsur Dalihan Na Tolu"
    ],
    "fungsi marga dalam mengenali asal usul dan hubungan kekerabatan seseorang": [
        "Pengertian Marga Batak Toba"
    ],
    "orang orang yang memiliki marga sama pasti mempunyai hubungan kekerabatan yang dekat": [
        "Pengertian Marga Batak Toba"
    ],
    "informasi yang diperlukan untuk mengetahui hubungan kekerabatan yang lebih spesifik antara dua orang yang memiliki marga sama": [
        "Pengertian Marga Batak Toba"
    ],
    "informasi apa yang diperlukan untuk mengetahui hubungan kekerabatan yang lebih spesifik antara dua orang yang memiliki marga sama": [
        "Pengertian Marga Batak Toba"
    ],
    "hubungan tarombo dengan garis keturunan keluarga": [
        "Pengertian Tarombo Batak Toba"
    ],
    "apa hubungan antara tarombo dengan garis keturunan keluarga": [
        "Pengertian Tarombo Batak Toba"
    ],
    "hubungan antara tarombo dengan garis keturunan keluarga": [
        "Pengertian Tarombo Batak Toba"
    ],
    "tarombo dengan garis keturunan keluarga": [
        "Pengertian Tarombo Batak Toba"
    ],
    "boru dalam dalihan na tolu": [
        "Pengertian Boru"
    ],
    "unsur yang membentuk sistem kekerabatan": [
    "Kedudukan dan Fungsi Tiga Unsur Dalihan Na Tolu"
    ],
    "unsur pembentuk sistem kekerabatan": [
    "Kedudukan dan Fungsi Tiga Unsur Dalihan Na Tolu"
    ],
    "sebutan yang digunakan seorang perempuan untuk menyebut saudara perempuan ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "anak dalam hubungan kekerabatan": [
        "Pengertian Anak"
    ],
    "sebutan untuk saudara yang lebih tua": [
        "Pengertian Angkang",
        "Angkang Baoa",
        "Pengertian Angkang Boru"
    ],
    "sebutan untuk saudara yang lebih muda": [
        "Pengertian Anggi",
        "Anggi Baoa",
        "Pengertian Anggi Boru"
    ],
    "panggilan untuk kakak kandung": [
        "Pengertian Angkang",
        "Pengertian Angkang Boru",
        "Angkang Baoa"
    ],

    "istilah untuk adik": [
        "Pengertian Anggi",
        "Pengertian Anggi Boru",
        "Anggi Baoa"
    ],
    "apa arti angkang boru dalam partuturan batak toba": [
        "Pengertian Angkang Boru"
    ],
    "arti angkang boru": [
        "Pengertian Angkang Boru"
    ],
    "apakah inang tua merupakan sebutan untuk saudara perempuan ibu yang lebih tua": [
        "Pengertian Inang Tua"
    ],
    "apakah pahompu merupakan sebutan untuk cucu baik dari anak laki-laki maupun anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],
    "apakah pahompu baoa merupakan sebutan untuk cucu laki-laki": [
        "Pengertian Pahompu Baoa"
    ],
    "apakah angkang mangulak merupakan sebutan yang digunakan perempuan untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "bagaimana seorang laki laki menyebut namboru atau bou dalam partuturan batak toba": [
        "Pengertian Ito Mangulak"
    ],


    # --------------------------------------------------------
    # Pariban
    # --------------------------------------------------------

    "hubungan seorang laki laki dengan anak perempuan dari saudara laki laki ibunya": [
        "Pengertian Pariban"
    ],
    "anak perempuan dari saudara laki laki ibunya": [
        "Pengertian Pariban"
    ],
    "anak perempuan dari saudara laki laki ibu bukan anak perempuan dari saudara perempuan ibu": [
        "Pengertian Pariban"
    ],

    # --------------------------------------------------------
    # Anggi
    # --------------------------------------------------------

    "perbedaan anggi baoa dan anggi boru": [
        "Pengertian Anggi",
        "Anggi Baoa"
    ],
   
    "adik perempuan disebut apa": [
        "Pengertian Anggi Boru",
        "Pengertian Anggi"
    ],
    "apa sebutan untuk adik perempuan": [
        "Pengertian Anggi Boru",
        "Pengertian Anggi"
    ],
    "sebutan untuk adik perempuan dalam partuturan batak toba": [
        "Pengertian Anggi Boru",
        "Pengertian Anggi"
    ],
    "saudara perempuan yang lebih muda": [
        "Pengertian Anggi Boru",
        "Pengertian Anggi"
    ],
    "apa sebutan untuk saudara perempuan yang lebih muda": [
        "Pengertian Anggi Boru",
        "Pengertian Anggi"
    ],
    "apa perbedaan anggi boru dan angkang boru": [
        "Pengertian Anggi Boru",
        "Pengertian Angkang Boru"
    ],

    # Alias khusus Anggi Boru (istri dari adik laki-laki).
    "apa sebutan dalam partuturan batak toba untuk perempuan yang menjadi istri adik laki laki seseorang": [
        "Pengertian Anggi Boru"
    ],
    "perempuan yang menjadi istri dari adik laki laki seseorang": [
        "Pengertian Anggi Boru"
    ],
    "perempuan yang menjadi istri adik laki laki seseorang": [
        "Pengertian Anggi Boru"
    ],
    "sebutan untuk istri dari adik laki laki": [
        "Pengertian Anggi Boru"
    ],
    "istri dari adik laki laki": [
        "Pengertian Anggi Boru"
    ],
    "istri adik laki laki": [
        "Pengertian Anggi Boru"
    ],

    # Alias khusus Anggi Baoa (adik laki-laki).
    "saudara laki laki yang lebih muda": [
        "Anggi Baoa"
    ],
    "apa sebutan untuk saudara laki laki yang lebih muda": [
        "Anggi Baoa"
    ],
    "sebutan untuk adik laki laki": [
        "Anggi Baoa"
    ],
    "apa sebutan adik laki laki": [
        "Anggi Baoa"
    ],
    "apakah anggi baoa merupakan sebutan untuk adik laki-laki": [
        "Anggi Baoa"
    ],

    # --------------------------------------------------------
    # Angkang
    # --------------------------------------------------------

    # Alias khusus Angkang Boru.
    "saudara perempuan yang lebih tua": [
        "Pengertian Angkang Boru"
    ],
    "apa sebutan untuk saudara perempuan yang lebih tua": [
        "Pengertian Angkang Boru"
    ],
    "sebutan untuk kakak perempuan": [
        "Pengertian Angkang Boru"
    ],
    "apa sebutan kakak perempuan": [
        "Pengertian Angkang Boru"
    ],

    # Alias khusus Angkang Baoa (kakak laki-laki).
    "saudara laki laki yang lebih tua": [
        "Angkang Baoa"
    ],
    "apa sebutan untuk saudara laki laki yang lebih tua": [
        "Angkang Baoa"
    ],
    "sebutan untuk kakak laki laki": [
        "Angkang Baoa"
    ],
    "apa sebutan kakak laki laki": [
        "Angkang Baoa"
    ],
    "abang": [
        "Angkang Baoa"
    ],

    # --------------------------------------------------------
    # Nantulang
    # --------------------------------------------------------

    "istri dari tulang": [
        "Pengertian Nantulang"
    ],
    "istri tulang": [
        "Pengertian Nantulang"
    ],
    "istri dari saudara laki laki ibu": [
        "Pengertian Nantulang"
    ],
    "istri saudara laki laki ibu": [
        "Pengertian Nantulang"
    ],
    "perempuan yang menikah dengan saudara laki laki ibu": [
        "Pengertian Nantulang"
    ],
    "perempuan yang menjadi istri dari saudara laki laki ibu": [
        "Pengertian Nantulang"
    ],
    "istri dari saudara kandung ibu": [
        "Pengertian Nantulang"
    ],
    "pasangan saudara laki laki ibu": [
        "Pengertian Nantulang"
    ],

    # --------------------------------------------------------
    # Tulang
    # --------------------------------------------------------

    "saudara kandung ibu": [
        "Pengertian Tulang"
    ],
    "saudara laki laki ibu": [
        "Pengertian Tulang"
    ],
    "saudara laki laki dari ibu": [
        "Pengertian Tulang"
    ],
    "abang atau adik laki laki ibu": [
        "Pengertian Tulang"
    ],
    "saudara laki laki dari seorang ibu": [
        "Pengertian Tulang"
    ],

    # --------------------------------------------------------
    # Bou
    # --------------------------------------------------------

    "saudara kandung ayah": [
        "Pengertian Bou"
    ],
    "saudara perempuan dari ayah": [
        "Pengertian Bou"
    ],
    "kakak perempuan ayah": [
        "Pengertian Bou"
    ],
    "adik perempuan ayah": [
        "Pengertian Bou"
    ],

    # --------------------------------------------------------
    # Amang
    # --------------------------------------------------------

    "panggilan untuk ayah": [
        "Pengertian Amang"
    ],
    "sebutan untuk ayah atau bapak": [
        "Pengertian Amang"
    ],
    "panggilan anak kepada ayah": [
        "Pengertian Amang"
    ],
    "sebutan anak untuk ayah": [
        "Pengertian Amang"
    ],
    "ayah atau bapak": [
        "Pengertian Amang"
    ],
    "seorang anak untuk memanggil ayah atau bapaknya": [
        "Pengertian Amang"
    ],
    "anak untuk memanggil ayah atau bapaknya": [
        "Pengertian Amang"
    ],

    # --------------------------------------------------------
    # Amangboru
    # --------------------------------------------------------

    "suami dari saudara perempuan ayah": [
        "Pengertian Amangboru"
    ],
    "suami saudara perempuan ayah": [
        "Pengertian Amangboru"
    ],
    "laki laki yang menikah dengan saudara perempuan ayah": [
        "Pengertian Amangboru"
    ],
    "suami bou": [
        "Pengertian Amangboru"
    ],
    "suami namboru": [
        "Pengertian Amangboru"
    ],

    # --------------------------------------------------------
    # Namboru
    # --------------------------------------------------------

    "saudara perempuan ayah baik kakak maupun adik": [
        "Pengertian Namboru"
    ],
    "kakak atau adik perempuan ayah": [
        "Pengertian Namboru"
    ],
    "saudara perempuan dari seorang ayah": [
        "Pengertian Namboru"
    ],
    "saudara perempuan ayah": [
        "Pengertian Namboru"
    ],

    # --------------------------------------------------------
    # Bapa uda
    # --------------------------------------------------------
    "adik laki laki dari ayah": [
        "Pengertian Bapa Uda"
    ],

    "adik laki laki ayah": [
        "Pengertian Bapa Uda"
    ],

    "saudara laki laki ayah yang lebih muda": [
        "Pengertian Bapa Uda"
    ],

    "suami dari adik perempuan ibu": [
        "Pengertian Bapa Uda"
    ],

    # --------------------------------------------------------
    # Bapa Tua
    # --------------------------------------------------------

    "abang dari ayah": [
        "Pengertian Bapa Tua"
    ],
    "saudara laki laki dari ayah": [
        "Pengertian Bapa Tua"
    ],
    "saudara laki laki ayah lebih tua": [
        "Pengertian Bapa Tua"
    ],
    "suami dari kakak perempuan ibu": [
        "Pengertian Bapa Tua"
    ],
    "suami kakak perempuan ibu": [
        "Pengertian Bapa Tua"
    ],

    # --------------------------------------------------------
    # Inang
    # --------------------------------------------------------
    "anak untuk memanggil ibu": [
        "Pengertian Inang"
    ],
    "memanggil ibu atau ibunya": [
        "Pengertian Inang"
    ],
    "sebutan anak untuk ibu": [
        "Pengertian Inang"
    ],

    # --------------------------------------------------------
    # Tante, Inang Tua, dan Inang Uda
    # --------------------------------------------------------

    "saudara perempuan dari ibu": [
        "Pengertian Tante",
        "Pengertian Inang Tua",
        "Pengertian Inang Uda"
    ],
    "saudara perempuan ibu": [
        "Pengertian Tante",
        "Pengertian Inang Tua",
        "Pengertian Inang Uda"
    ],
    "sebutan untuk saudara perempuan ibu": [
        "Pengertian Tante",
        "Pengertian Inang Tua",
        "Pengertian Inang Uda"
    ],
    "panggilan untuk saudara perempuan ibu": [
        "Pengertian Tante",
        "Pengertian Inang Tua",
        "Pengertian Inang Uda"
    ],

    # Alias khusus Tante.
    "sapaan umum untuk saudara perempuan dari ayah atau ibu": [
        "Pengertian Tante"
    ],
    "saudara perempuan dari ayah atau ibu": [
        "Pengertian Tante"
    ],
    "saudara perempuan ayah atau ibu": [
        "Pengertian Tante"
    ],
    "sapaan untuk saudara perempuan ayah atau ibu": [
        "Pengertian Tante"
    ],
    "saudara perempuan dari ayah atau ibu yang lebih tua maupun lebih muda": [
        "Pengertian Tante"
    ],

    # --------------------------------------------------------
    # Amang Bao
    # --------------------------------------------------------

    "suami dari saudara perempuan suami": [
        "Pengertian Amang Bao"
    ],
    "suami saudara perempuan suami": [
        "Pengertian Amang Bao"
    ],
    "suami dari saudara perempuan suami seorang perempuan": [
        "Pengertian Amang Bao"
    ],
    "suami saudara perempuan suami seorang perempuan": [
        "Pengertian Amang Bao"
    ],
    "suami dari saudara perempuan suaminya": [
        "Pengertian Amang Bao"
    ],
    "sebutan untuk suami dari saudara perempuan suaminya": [
        "Pengertian Amang Bao"
    ],

    # --------------------------------------------------------
    # Parumaen
    # --------------------------------------------------------

    "istri dari anak laki laki seseorang": [
        "Pengertian Parumaen"
    ],
    "istri anak laki laki seseorang": [
        "Pengertian Parumaen"
    ],
    "istri dari anak laki laki": [
        "Pengertian Parumaen"
    ],
    "sebutan untuk istri dari anak laki laki": [
        "Pengertian Parumaen"
    ],
    "istri dari anak laki lakinya": [
        "Pengertian Parumaen"
    ],
    "sebutan orang tua untuk istri dari anak laki lakinya": [
        "Pengertian Parumaen"
    ],

    # --------------------------------------------------------
    # Eda
    # --------------------------------------------------------

    "saudara perempuan suaminya": [
        "Pengertian Eda"
    ],
    "saudara perempuan dari suaminya": [
        "Pengertian Eda"
    ],
    "sebutan seorang perempuan untuk saudara perempuan suaminya": [
        "Pengertian Eda"
    ],

    # --------------------------------------------------------
    # Tunggane
    # --------------------------------------------------------
    "tunggane mencakup abang maupun adik laki laki dari istri": [
        "Pengertian Tunggane"
    ],
    "saudara laki laki dari istri": [
        "Pengertian Tunggane"
    ],
    "abang dari istri": [
        "Pengertian Tunggane"
    ],
    "adik dari istri": [
        "Pengertian Tunggane"
    ],
    "abang atau adik laki laki istri": [
        "Pengertian Tunggane"
    ],
    "saudara laki laki perempuan tersebut dengan suaminya": [
        "Pengertian Tunggane"
    ],
    "perempuan memiliki saudara laki laki dengan suaminya": [
        "Pengertian Tunggane"
    ],
    "saudara laki laki tersebut dengan suaminya": [
        "Pengertian Tunggane"
    ],

    # Alias khusus Tunggane Lae.
    "tunggane lae": [
        "Pengertian Tunggane Lae"
    ],
    "arti tunggane lae": [
        "Pengertian Tunggane Lae"
    ],
    "pengertian tunggane lae": [
        "Pengertian Tunggane Lae"
    ],
    "suami dari adik perempuan seorang laki laki": [
        "Pengertian Tunggane Lae"
    ],
    "suami adik perempuan seorang laki laki": [
        "Pengertian Tunggane Lae"
    ],
    "apa sebutan untuk suami dari adik perempuan seorang laki laki": [
        "Pengertian Tunggane Lae"
    ],
    "sebutan seorang laki laki kepada suami dari adik perempuannya": [
        "Pengertian Tunggane Lae"
    ],

    # --------------------------------------------------------
    # Maen
    # --------------------------------------------------------

    "anak perempuan dari saudara laki laki istri": [
        "Pengertian Maen"
    ],
    "anak perempuan saudara laki laki istri": [
        "Pengertian Maen"
    ],
    "anak perempuan dari tunggane": [
        "Pengertian Maen"
    ],
    "anak perempuan saudara laki laki tersebut": [
        "Pengertian Maen"
    ],
    "anak perempuan dari siapa yang disebut maen": [
        "Pengertian Maen"
    ],

    # --------------------------------------------------------
    # Ito dan Iboto
    # --------------------------------------------------------

    "iboto": [
        "Pengertian Ito atau Iboto"
    ],
    "ito": [
        "Pengertian Ito atau Iboto"
    ],
    "arti ito": [
        "Pengertian Ito atau Iboto"
    ],
    "pengertian ito": [
        "Pengertian Ito atau Iboto"
    ],

    # --------------------------------------------------------
    # Ito Mangulak
    # --------------------------------------------------------

    "ito mangulak": [
        "Pengertian Ito Mangulak"
    ],
    "hubungan seorang laki laki dengan saudara perempuan ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "seorang laki laki dengan saudara perempuan ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "laki laki menyebut saudara perempuan ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "panggilan laki laki untuk saudara perempuan ayah": [
        "Pengertian Ito Mangulak"
    ],
    "panggilan laki laki untuk saudara perempuan ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "laki laki dengan saudara perempuan ayah": [
        "Pengertian Ito Mangulak"
    ],
    "laki laki dengan saudara perempuan ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "sebutan yang digunakan seorang laki laki untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Ito Mangulak"
    ],
    "sebutan dalam partuturan batak toba yang digunakan seorang laki laki untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Ito Mangulak"
    ],

    # --------------------------------------------------------
    # Angkang Mangulak
    # --------------------------------------------------------

    "panggilan seorang perempuan untuk saudara perempuan ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "panggilan perempuan untuk saudara perempuan ayah": [
        "Pengertian Angkang Mangulak"
    ],
    "perempuan menyebut saudara perempuan ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "perempuan dengan saudara perempuan ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "sapaan perempuan kepada namboru": [
        "Pengertian Angkang Mangulak"
    ],
    "perempuan menyebut bou": [
        "Pengertian Angkang Mangulak"
    ],
    "istilah partuturan bagi seorang perempuan yang menyebut saudara perempuan ayahnya sebagai bou": [
        "Pengertian Angkang Mangulak"
    ],
    "sebutan yang digunakan seorang perempuan untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "seorang perempuan untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Angkang Mangulak"
    ],
    "sebutan yang digunakan seorang perempuan dalam partuturan batak toba untuk menyebut saudara perempuan dari ayahnya": [
        "Pengertian Angkang Mangulak"
    ],

    # --------------------------------------------------------
    # Paraman
    # --------------------------------------------------------

    "sebutan seorang perempuan untuk anak laki-laki dari saudara laki-lakinya": [
        "Pengertian Paraman"
    ],
    "sebutan perempuan untuk anak laki-laki saudara laki-laki": [
        "Pengertian Paraman"
    ],
    "anak laki-laki dari saudara laki-laki": [
        "Pengertian Paraman"
    ],
    "anak laki-laki dari abang": [
        "Pengertian Paraman"
    ],
    "anak laki-laki dari adik laki-laki": [
        "Pengertian Paraman"
    ],
    "perempuan menyebut anak laki-laki saudara laki-lakinya": [
        "Pengertian Paraman"
    ],
    "paraman merupakan sebutan yang digunakan oleh seorang perempuan untuk menyebut anak laki laki dari saudara laki lakinya": [
        "Pengertian Paraman"
    ],
    "sebutan dalam partuturan batak toba yang digunakan oleh seorang perempuan untuk menyebut anak laki laki dari saudara laki lakinya": [
        "Pengertian Paraman"
    ],
    "seorang perempuan menyebut anak laki laki dari abang atau adik laki lakinya dengan sebutan apa": [
        "Pengertian Paraman"
    ],

    # --------------------------------------------------------
    # Inang Bao
    # --------------------------------------------------------

    "sebutan untuk istri dari saudara laki-laki istri": [
        "Pengertian Inang Bao"
    ],
    "istri dari saudara laki-laki istri": [
        "Pengertian Inang Bao"
    ],
    "istri saudara laki-laki istri": [
        "Pengertian Inang Bao"
    ],

    # --------------------------------------------------------
    # Ripe dan Dongan Saripe
    # --------------------------------------------------------

    "apa yang dimaksud dengan dongan saripe": [
        "Pengertian Ripe"
    ],
    "pengertian dongan saripe": [
        "Pengertian Ripe"
    ],
    "siapa saja yang termasuk dalam dongan saripe": [
        "Pengertian Ripe"
    ],
    "anggota dongan saripe": [
        "Pengertian Ripe"
    ],
    "orang-orang dalam satu keluarga": [
        "Pengertian Ripe"
    ],
    "istilah dalam partuturan batak toba untuk menyebut orang orang yang berada dalam satu keluarga": [
        "Pengertian Ripe"
    ],

    # --------------------------------------------------------
    # Lae
    # --------------------------------------------------------

    "lae": [
        "Pengertian Lae"
    ],
    "arti lae": [
        "Pengertian Lae"
    ],
    "pengertian lae": [
        "Pengertian Lae"
    ],
    "siapa itu lae": [
        "Pengertian Lae"
    ],
    "siapa yang disebut lae": [
        "Pengertian Lae"
    ],
    "anak laki laki dari tulang": [
        "Pengertian Lae"
    ],
    "anak laki laki tulang": [
        "Pengertian Lae"
    ],
    "anak laki laki dari amangboru": [
        "Pengertian Lae"
    ],
    "anak laki laki amangboru": [
        "Pengertian Lae"
    ],

    # --------------------------------------------------------
    # Anak
    # --------------------------------------------------------

    "sebutan untuk keturunan seseorang dalam hubungan keluarga": [
        "Pengertian Anak"
    ],
    "keturunan seseorang dalam hubungan keluarga": [
        "Pengertian Anak"
    ],
    "hubungan antara orang tua dan anaknya": [
        "Pengertian Anak"
    ],
    "dalam hubungan keluarga istilah apa yang digunakan untuk menyebut keturunan seseorang": [
        "Pengertian Anak"
    ],

    # --------------------------------------------------------
    # Hela
    # --------------------------------------------------------

    "suami dari anak perempuan seseorang": [
        "Pengertian Hela"
    ],
    "suami anak perempuan seseorang": [
        "Pengertian Hela"
    ],
    "suami dari anak perempuan": [
        "Pengertian Hela"
    ],
    "sebutan untuk suami dari anak perempuan": [
        "Pengertian Hela"
    ],
    "suami dari anak perempuannya": [
        "Pengertian Hela"
    ],
    "sebutan orang tua untuk suami dari anak perempuannya": [
        "Pengertian Hela"
    ],

    # --------------------------------------------------------
    # Ibebere
    # --------------------------------------------------------

    "anak perempuan dari saudara perempuan seseorang": [
        "Pengertian Ibebere"
    ],
    "anak perempuan saudara perempuan seseorang": [
        "Pengertian Ibebere"
    ],
    "anak perempuan dari saudara perempuan": [
        "Pengertian Ibebere"
    ],
    "sebutan untuk anak perempuan dari saudara perempuan": [
        "Pengertian Ibebere"
    ],

    # --------------------------------------------------------
    # Pahompu
    # --------------------------------------------------------

    "anak dari anak laki laki maupun anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],
    "anak dari anak laki laki dan anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],
    "cucu dari anak laki laki maupun anak perempuan": [
        "Pengertian Pahompu"
    ],
    "sebutan untuk anak dari anak laki laki maupun anak perempuan": [
        "Pengertian Pahompu"
    ],
    "cucu": [
        "Pengertian Pahompu"
    ],
    "arti cucu": [
        "Pengertian Pahompu"
    ],
    "pengertian cucu": [
        "Pengertian Pahompu"
    ],
    "sebutan untuk cucu": [
        "Pengertian Pahompu"
    ],
    "cucu dari anak laki laki maupun anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],
    "sebutan untuk cucu dari anak laki laki maupun anak perempuan": [
        "Pengertian Pahompu"
    ],
    "anak dari anak laki laki seseorang": [
        "Pengertian Pahompu"
    ],
    "anak dari anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],
    "sebutan untuk anak dari anak laki laki seseorang": [
        "Pengertian Pahompu"
    ],
    "sebutan untuk anak dari anak perempuan seseorang": [
        "Pengertian Pahompu"
    ],

    # --------------------------------------------------------
    # Pahompu Boru
    # --------------------------------------------------------

    "cucu perempuan seseorang": [
        "Pengertian Pahompu Boru"
    ],
    "cucu perempuan": [
        "Pengertian Pahompu Boru"
    ],
    "sebutan untuk cucu perempuan": [
        "Pengertian Pahompu Boru"
    ],
    "cucu perempuan dalam partuturan": [
        "Pengertian Pahompu Boru"
    ],
    "membedakan cucu berdasarkan jenis kelamin perempuan": [
        "Pengertian Pahompu Boru"
    ],
    "pahompu boru digunakan untuk membedakan cucu": [
        "Pengertian Pahompu Boru"
    ],
    "membedakan cucu perempuan dan laki laki": [
        "Pengertian Pahompu Boru"
    ],
    "penggunaan pahompu boru untuk cucu laki laki": [
        "Pengertian Pahompu Boru",
        "Pengertian Pahompu Baoa"
    ],
    "pahompu boru untuk cucu laki laki": [
        "Pengertian Pahompu Boru",
        "Pengertian Pahompu Baoa"
    ],

    # --------------------------------------------------------
    # Pahompu Baoa
    # --------------------------------------------------------

    "cucu laki laki seseorang": [
        "Pengertian Pahompu Baoa"
    ],
    "cucu laki laki": [
        "Pengertian Pahompu Baoa"
    ],
    "sebutan untuk cucu laki laki": [
        "Pengertian Pahompu Baoa"
    ],
    "cucu laki laki dalam partuturan": [
        "Pengertian Pahompu Baoa"
    ],
    "membedakan cucu berdasarkan jenis kelamin laki laki": [
        "Pengertian Pahompu Baoa"
    ],
    "pahompu baoa digunakan untuk membedakan cucu": [
        "Pengertian Pahompu Baoa"
    ],
    "membedakan cucu laki laki dan perempuan": [
        "Pengertian Pahompu Baoa"
    ],

    # --------------------------------------------------------
    # Opung Doli
    # --------------------------------------------------------

    "kakek yaitu orang tua laki laki dari ayah maupun ibu seseorang": [
        "Pengertian Opung Doli"
    ],
    "orang tua laki laki dari ayah maupun ibu seseorang": [
        "Pengertian Opung Doli"
    ],
    "sebutan untuk kakek dari pihak ayah maupun ibu": [
        "Pengertian Opung Doli"
    ],
    "kakek dari pihak ayah maupun ibu": [
        "Pengertian Opung Doli"
    ],

    # --------------------------------------------------------
    # Opung Boru
    # --------------------------------------------------------

    "nenek yaitu orang tua perempuan dari ayah maupun ibu seseorang": [
        "Pengertian Opung Boru"
    ],
    "orang tua perempuan dari ayah maupun ibu seseorang": [
        "Pengertian Opung Boru"
    ],
    "sebutan untuk nenek dari pihak ayah maupun ibu": [
        "Pengertian Opung Boru"
    ],
    "nenek dari pihak ayah maupun ibu": [
        "Pengertian Opung Boru"
    ],

    # --------------------------------------------------------
    # Opung Suhut
    # --------------------------------------------------------

    "kakek atau nenek dari pihak ayah": [
        "Pengertian Opung Suhut"
    ],
    "sebutan untuk kakek atau nenek dari pihak ayah": [
        "Pengertian Opung Suhut"
    ],
    "opung dari pihak ayah": [
        "Pengertian Opung Suhut"
    ],
    "kakek atau nenek pihak ayah": [
        "Pengertian Opung Suhut"
    ],

    # --------------------------------------------------------
    # Opung Bao
    # --------------------------------------------------------

    "kakek atau nenek dari pihak ibu": [
        "Pengertian Opung Bao"
    ],
    "sebutan untuk kakek atau nenek dari pihak ibu": [
        "Pengertian Opung Bao"
    ],
    "opung dari pihak ibu": [
        "Pengertian Opung Bao"
    ],
    "kakek atau nenek pihak ibu": [
        "Pengertian Opung Bao"
    ],


    # --------------------------------------------------------
    # Bere
    # --------------------------------------------------------

    "hubungan seseorang dengan anak laki laki dari saudara perempuannya": [
        "Pengertian Bere"
    ],
    "anak laki laki dari saudara perempuannya": [
        "Pengertian Bere"
    ],
    "anak laki laki dari saudara perempuan": [
        "Pengertian Bere"
    ],
}


# ============================================================
# FUNGSI NORMALISASI DAN TOKENISASI
# ============================================================

def normalisasi(teks):
    """Menyeragamkan huruf, tanda hubung, dan tanda baca."""

    if not isinstance(teks, str):
        return ""

    teks = teks.lower().strip()
    teks = teks.replace("-", " ")
    teks = re.sub(r"[^\w\s]", " ", teks)
    teks = re.sub(r"\s+", " ", teks)

    return teks.strip()


def tokenisasi(teks):
    """Memecah teks menjadi kumpulan kata untuk pencarian."""

    teks = normalisasi(teks)

    return {
        kata
        for kata in teks.split()
        if len(kata) > 2
    }


# ============================================================
# FUNGSI PEMUATAN PENGETAHUAN
# ============================================================

def muat_pengetahuan_batak():
    """Membaca data pengetahuan dari file JSON."""

    if not FILE_PENGETAHUAN.exists():
        raise FileNotFoundError(
            f"File pengetahuan tidak ditemukan: {FILE_PENGETAHUAN}"
        )

    with open(FILE_PENGETAHUAN, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            "Format JSON harus berupa daftar entri pengetahuan."
        )

    return data


# ============================================================
# FUNGSI PENGOLAHAN PERTANYAAN
# ============================================================

def _kata_pertanyaan(pertanyaan):
    """Mengambil kata inti dari pertanyaan pengguna."""

    kata = tokenisasi(pertanyaan)

    return kata - KATA_UMUM

# Istilah yang cukup khas dan dapat menjadi penanda
# bahwa pertanyaan berkaitan dengan pengetahuan Batak Toba.
ISTILAH_BATAK_KHUSUS = {
    "partuturan",
    "dalihan",
    "hula",
    "dongan",
    "tubu",
    "boru",
    "amang",
    "inang",
    "iboto",
    "ito",
    "angkang",
    "anggi",
    "namboru",
    "opung",
    "tunggane",
    "maen",
    "parumaen",
    "paraman",
    "pahompu",
    "bere",
    "hela",
    "lae",
    "amangboru",
    "inangbao",
    "parna",
    "tarombo",
    "suhut",
    "mangulak",
    "baoa",
    "ibebere",
    "ripe",
    "saripe"
}


def _berkaitan_dengan_batak(pertanyaan):
    """
    Memeriksa apakah pertanyaan berkaitan dengan pengetahuan Batak.

    Pengenalan domain dilakukan melalui:
    1. Penanda eksplisit Batak Toba.
    2. Istilah khusus Batak.
    3. Alias pengetahuan.
    4. Kecocokan istilah definisi dengan judul entri
       yang sudah terverifikasi.

    Istilah umum seperti 'anak' tidak otomatis dianggap
    sebagai domain Batak tanpa konteks pertanyaan definisi.
    """

    if not isinstance(pertanyaan, str) or not pertanyaan.strip():
        return False

    teks_pertanyaan = normalisasi(pertanyaan)
    kata = tokenisasi(teks_pertanyaan)

    # 1. Penanda konteks eksplisit Batak Toba.
    penanda_konteks = {
        "batak",
        "toba",
        "partuturan",
    }

    if kata & penanda_konteks:
        return True

    # 2. Istilah khusus Batak.
    if kata & ISTILAH_BATAK_KHUSUS:
        return True

    # 3. Alias yang sudah dikenali sistem.
    if kenali_istilah_batak(pertanyaan):
        return True

    # 4. Pengenalan pertanyaan definisi berdasarkan judul
    #    entri yang sudah terverifikasi.
    pola_definisi = (
        r"\bapa\s+itu\b",
        r"\bapa\s+arti\b",
        r"\bapa\s+pengertian\b",
        r"\barti\b",
        r"\bpengertian\b",
        r"\bdefinisi\b",
        r"\bmakna\b",
        r"\bmaksud\b",
        r"\bdimaksud\b",
        r"\bdisebut\b",
        r"\bsebutan\b",
    )

    meminta_definisi = any(
        re.search(pola, teks_pertanyaan)
        for pola in pola_definisi
    )

    if not meminta_definisi:
        return False

    data = muat_pengetahuan_batak()

    # Kata yang hanya berfungsi sebagai pembentuk pertanyaan.
    # Jangan menghapus istilah pokok seperti anak, orang,
    # keluarga, saudara, atau marga dari pertanyaan.
    kata_penghubung = KATA_UMUM | {
        "siapa",
        "seorang",
        "seseorang",
        "merupakan",
        "bagaimana",
        "untuk",
        "disebut",
        "sebutan",
    }

    kata_topik_pertanyaan = kata - kata_penghubung

    if not kata_topik_pertanyaan:
        return False

    for catatan in data:
        status = normalisasi(
            catatan.get("status_verifikasi", "")
        )

        if status != "terverifikasi":
            continue

        judul = normalisasi(
            catatan.get("judul", "")
        )

        if not judul:
            continue

        for awalan in (
            "pengertian ",
            "definisi ",
            "arti ",
            "makna ",
        ):
            if judul.startswith(awalan):
                judul = judul[len(awalan):].strip()
                break

        if not judul:
            continue

        # Istilah pokok judul tidak dihapus hanya karena
        # termasuk kata umum dalam bahasa sehari-hari.
        kata_judul = tokenisasi(judul)

        if (
            kata_judul
            and kata_judul.issubset(kata_topik_pertanyaan)
        ):
            return True

    return False

def _cocok_dengan_entri(kata_pertanyaan, catatan):
    """Memeriksa kecocokan pertanyaan dengan entri pengetahuan."""

    teks_entri = " ".join([
        catatan.get("judul", ""),
        catatan.get("isi", ""),
        " ".join(catatan.get("kata_kunci", []))
    ])

    kata_entri = tokenisasi(teks_entri) - KATA_UMUM

    kata_judul = (
        tokenisasi(catatan.get("judul", "")) - KATA_UMUM
    )

    if kata_judul and kata_judul.issubset(kata_pertanyaan):
        return True

    return bool(kata_pertanyaan & kata_entri)


def meminta_unsur_dalihan(pertanyaan):
    """Mendeteksi pertanyaan yang meminta daftar unsur Dalihan Na Tolu."""
    teks = normalisasi(pertanyaan)
    kata = tokenisasi(teks)

    menyebut_dalihan = "dalihan" in kata and "tolu" in kata

    meminta_daftar = bool(kata & {
    "unsur",
    "unsurnya",
    "elemen",
    "komponen",
    "bagian",
    "terdiri",
})

    meminta_hubungan = bool(
        kata & {
            "hubungan", "keterkaitan", "kaitan",
            "keterhubungan"
        }
    )

    meminta_peran = bool(
        kata & {"peran", "fungsi", "kedudukan", "tugas"}
    )

    menyebut_tiga_unsur = {
        "hula", "dongan", "tubu", "boru"
    }.issubset(kata)

    # Pertanyaan hubungan dan peran tidak boleh dianggap
    # sebagai pertanyaan daftar unsur.
    if meminta_hubungan or meminta_peran:
        return False

    return (
        (menyebut_dalihan and meminta_daftar)
        or menyebut_tiga_unsur
    )



def meminta_peran_keseluruhan_dalihan(pertanyaan):
    """
    Mendeteksi pertanyaan tentang peran, fungsi, kedudukan,
    tugas, atau hubungan unsur Dalihan Na Tolu.

    Pertanyaan yang secara eksplisit meminta arti, pengertian,
    definisi, atau makna istilah tidak dianggap sebagai
    pertanyaan peran hanya karena mengandung kata hubungan.
    """
    teks = normalisasi(pertanyaan)
    kata = tokenisasi(teks)

    menyebut_dalihan = (
        "dalihan" in kata and "tolu" in kata
    )

    meminta_definisi = bool(
        kata & {
            "arti",
            "pengertian",
            "definisi",
            "makna",
        }
    )

    meminta_peran_eksplisit = bool(
        kata & {
            "peran",
            "fungsi",
            "kedudukan",
            "tugas",
        }
    )

    meminta_hubungan = bool(
        kata & {
            "hubungan",
            "keterkaitan",
            "kaitan",
            "keterhubungan",
        }
    )

    # Kata hubungan dalam konteks definisi tidak otomatis
    # menjadikan pertanyaan sebagai pertanyaan peran.
    meminta_peran_atau_hubungan = (
        meminta_peran_eksplisit
        or (
            meminta_hubungan
            and not meminta_definisi
        )
    )

    unsur_dalihan = {
        "hula",
        "dongan",
        "tubu",
        "boru",
    }

    menyebut_unsur = bool(
        kata & unsur_dalihan
    )

    return (
        meminta_peran_atau_hubungan
        and (
            menyebut_dalihan
            or menyebut_unsur
        )
    )

def meminta_unsur_dan_peran_dalihan(pertanyaan):
    """Kompatibilitas dengan pemanggil lama."""
    return (
        meminta_unsur_dalihan(pertanyaan)
        or meminta_peran_keseluruhan_dalihan(pertanyaan)
    )

# ============================================================
# FUNGSI PENCARIAN PENGETAHUAN BATAK
# ============================================================

def cari_pengetahuan_batak(
    pertanyaan,
    batas=5,
    mode_uji=False
):
    """
    Mencari pengetahuan berdasarkan judul, isi, dan kata kunci.

    Mode normal hanya menampilkan entri terverifikasi.
    mode_uji=True juga mengizinkan entri yang belum terverifikasi.
    """

    if not isinstance(pertanyaan, str) or not pertanyaan.strip():
        return []

    if (
        not isinstance(batas, int)
        or isinstance(batas, bool)
        or batas < 1
    ):
        return []

    teks_pertanyaan = normalisasi(pertanyaan)

    # --------------------------------------------------------
    # PENYARINGAN DOMAIN PENGETAHUAN BATAK TOBA
    # --------------------------------------------------------

    if not _berkaitan_dengan_batak(pertanyaan):
        print("\n--- RETRIEVAL DIHENTIKAN ---")
        print(f"Pertanyaan : {pertanyaan}")
        print("Alasan     : Tidak ditemukan penanda pengetahuan Batak Toba.")
        print("Hasil      : Tidak ada konteks yang diberikan kepada Qwen.")
        return []

    data = muat_pengetahuan_batak()
    kata_pertanyaan = _kata_pertanyaan(pertanyaan)

    if not kata_pertanyaan:
        return []

    kata_spesifik = kata_pertanyaan - KATA_KONTEKS

    if not kata_spesifik:
        kata_spesifik = kata_pertanyaan

    teks_topik = teks_pertanyaan

    frasa_konteks = [
        "dalam partuturan batak toba",
        "dalam partuturan batak",
        "dalam adat batak toba",
        "dalam adat batak",
        "masyarakat batak toba",
    ]

    for frasa in frasa_konteks:
        teks_topik = teks_topik.replace(frasa, " ")

    teks_topik = re.sub(r"\s+", " ", teks_topik).strip()
    kata_topik = tokenisasi(teks_topik) - KATA_UMUM
    kata_topik -= KATA_KONTEKS

    # --------------------------------------------------------
    # PRIORITAS KONSEP PARTUTURAN DAN ISTILAH PANGGILAN
    # --------------------------------------------------------

    pola_dasar_partuturan = [
        "dasar menentukan panggilan",
        "menentukan panggilan yang tepat",
        "cara mengetahui panggilan",
        "mengetahui panggilan yang tepat",
        "apa yang perlu saya pahami",
        "apa yang harus saya pahami",
        "perlu saya pahami terlebih dahulu",
        "harus saya pahami terlebih dahulu",
        "perlu dipahami terlebih dahulu",
        "harus dipahami terlebih dahulu",
        "perlu diketahui terlebih dahulu",
        "harus diketahui terlebih dahulu"
    ]

    meminta_dasar_partuturan = (
        any(
            frasa in teks_pertanyaan
            for frasa in pola_dasar_partuturan
        )
        or (
            bool(re.search(
                r"\bterlebih dahulu\b",
                teks_pertanyaan
            ))
            and bool(re.search(
                r"\b(?:panggilan|dipanggil|sapaan)\b",
                teks_pertanyaan
            ))
        )
    )

    istilah_panggilan = {
        "amang": "Pengertian Amang",
        "inang": "Pengertian Inang",
        "ito": "Pengertian Ito atau Iboto",
        "iboto": "Pengertian Ito atau Iboto"
    }

    istilah_disebut = []

    for istilah, judul_target in istilah_panggilan.items():
        pola = (
            r"(?<!\w)"
            + re.escape(istilah)
            + r"(?!\w)"
        )

        if re.search(pola, teks_pertanyaan):
            if judul_target not in istilah_disebut:
                istilah_disebut.append(judul_target)

    if meminta_dasar_partuturan and istilah_disebut:

        judul_prioritas = [
            "Pengertian Partuturan"
        ] + istilah_disebut

        hasil_prioritas = []

        for judul_target in judul_prioritas:
            for catatan in data:
                status = catatan.get("status_verifikasi")

                if status != "terverifikasi" and not mode_uji:
                    continue

                if normalisasi(catatan.get("judul", "")) == (
                    normalisasi(judul_target)
                ):
                    hasil_prioritas.append(catatan)
                    break

        if hasil_prioritas:
            return hasil_prioritas[:batas]


    # --------------------------------------------------------
    # PRIORITAS PERTANYAAN DEFINISI DALIHAN NA TOLU
    # PT011, PT012, PT013
    # --------------------------------------------------------

    teks_definisi_dalihan = normalisasi(pertanyaan)
    kata_definisi_dalihan = tokenisasi(teks_definisi_dalihan)

    menyebut_konsep_dalihan = (
        "dalihan" in kata_definisi_dalihan
        and "tolu" in kata_definisi_dalihan
    )

    meminta_definisi_dalihan = (
        "apa itu" in teks_definisi_dalihan
        or bool(
            kata_definisi_dalihan & {
                "pengertian",
                "definisi",
                "makna",
                "arti",
            }
        )
    )

    # Pertanyaan tentang peran, fungsi, tugas, dan hubungan
    # tetap diprioritaskan ke PT018.
    merupakan_pertanyaan_peran = (
        meminta_peran_keseluruhan_dalihan(pertanyaan)
    )

    if (
        menyebut_konsep_dalihan
        and meminta_definisi_dalihan
        and not merupakan_pertanyaan_peran
    ):
        
        judul_target_definisi = (
            "kedudukan dan fungsi tiga unsur dalihan na tolu"
        )

        catatan_dalihan = None

        for catatan in data:
            if normalisasi(catatan.get("judul", "")) != (
                judul_target_definisi
            ):
                continue

            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            catatan_dalihan = catatan
            break

        if catatan_dalihan is not None:
            print("\n--- PRIORITAS DEFINISI DALIHAN NA TOLU ---")
            print("Konsep: Pengertian dan kedudukan Dalihan Na Tolu.")
            print("Referensi:", catatan_dalihan.get("id"))

            return [catatan_dalihan]

        # Jangan menggunakan PT011-PT013 sebagai pengganti
        # jika sumber utama PT018 belum terverifikasi.
        return []

    # --------------------------------------------------------
    # PRIORITAS PERTANYAAN KEWAJIBAN / TANGGUNG JAWAB
    # UNSUR DALIHAN NA TOLU - PT018
    # --------------------------------------------------------

    kata_kewajiban_dalihan = {
        "kewajiban",
        "tanggung jawab",
        "bertanggung jawab",
        "keharusan",
        "diharuskan",
        "diwajibkan",
        "wajib",
    }

    kata_unsur_dalihan = {
        "hula",
        "dongan",
        "tubu",
        "boru",
    }

    teks_lower = normalisasi(pertanyaan)
    token_pertanyaan = tokenisasi(teks_lower)

    meminta_kewajiban_dalihan = (
        any(
            istilah in teks_lower
            for istilah in kata_kewajiban_dalihan
        )
        and bool(token_pertanyaan & kata_unsur_dalihan)
    )

    if meminta_kewajiban_dalihan:
        judul_pt018 = (
            "kedudukan dan fungsi tiga unsur dalihan na tolu"
        )

        for catatan in data:
            if normalisasi(catatan.get("judul", "")) != judul_pt018:
                continue

            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            print("\n--- PRIORITAS PT018 ---")
            print("Konsep: Kewajiban atau tanggung jawab unsur Dalihan Na Tolu.")
            print("Referensi:", catatan.get("id"))

            return [catatan]

        # Jangan mengganti PT018 dengan PT011-PT013
        # jika sumber khusus belum terverifikasi.
        return []

    # --------------------------------------------------------
    # PRIORITAS PERTANYAAN PERAN DALIHAN NA TOLU - PT018
    # --------------------------------------------------------

    if meminta_peran_keseluruhan_dalihan(pertanyaan):

        judul_pt018 = (
            "kedudukan dan fungsi tiga unsur dalihan na tolu"
        )

        for catatan in data:
            if normalisasi(catatan.get("judul", "")) != judul_pt018:
                continue

            if (
                catatan.get("status_verifikasi") == "terverifikasi"
                or mode_uji
            ):
                return [catatan]

        # Jangan mengambil PT011-PT013 sebagai pengganti
        # jawaban tentang peran jika PT018 belum terverifikasi.
        return []

    # --------------------------------------------------------
    # PRIORITAS PERTANYAAN DAFTAR UNSUR DALIHAN NA TOLU
    # --------------------------------------------------------

    if meminta_unsur_dalihan(pertanyaan):

        judul_target = [
            "pengertian hula hula",
            "pengertian dongan tubu",
            "pengertian boru",
        ]

        hasil_dalihan = []

        for judul in judul_target:
            for catatan in data:

                if (
                    catatan.get("status_verifikasi") != "terverifikasi"
                    and not mode_uji
                ):
                    continue

                if normalisasi(catatan.get("judul", "")) == judul:
                    hasil_dalihan.append(catatan)
                    break

        if len(hasil_dalihan) == 3:
            return hasil_dalihan[:batas]

        return []
        
    # --------------------------------------------------------
    # PRIORITAS PT018 - KEDUDUKAN DAN FUNGSI DALIHAN NA TOLU
    # --------------------------------------------------------

    menyebut_dalihan = (
        "dalihan" in kata_spesifik
        and "tolu" in kata_spesifik
    )

    menyebut_jumlah_unsur = bool(
        kata_spesifik & {"tiga", "ketiga", "unsur"}
    )

    menyebut_dongan_sabutuha = (
        "dongan" in kata_spesifik
        and "sabutuha" in kata_spesifik
    )

    print("\n--- DEBUG PEMERIKSAAN PT018 ---")
    print("Kata spesifik:", kata_spesifik)
    print("Judul PT018 ditemukan:", any(
        normalisasi(catatan.get("judul", "")) ==
        "kedudukan dan fungsi tiga unsur dalihan na tolu"
        for catatan in data
    ))

    print("\n--- DEBUG STATUS PRIORITAS PT018 ---")
    print("menyebut_dalihan:", menyebut_dalihan)
    print("menyebut_jumlah_unsur:", menyebut_jumlah_unsur)
    print("mode_uji:", mode_uji)

    for catatan in data:
        if normalisasi(catatan.get("judul", "")) == (
            "kedudukan dan fungsi tiga unsur dalihan na tolu"
        ):
            print("Status PT018:", catatan.get("status_verifikasi"))

    if menyebut_dalihan and (
        menyebut_jumlah_unsur
        or menyebut_dongan_sabutuha
    ):
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                "kedudukan dan fungsi tiga unsur dalihan na tolu"
            ):
                print("\n--- PRIORITAS PT018 ---")
                print("Konsep: Tiga unsur Dalihan Na Tolu.")
                print("Referensi: PT018")

                return [catatan]

    # --------------------------------------------------------
    # PENGENALAN GABUNGAN UNSUR DALIHAN NA TOLU
    # --------------------------------------------------------

    unsur_dalihan = {
        "hula",
        "dongan",
        "tubu",
        "boru"
    }

    kata_peran = {
        "peran",
        "fungsi",
        "kedudukan",
        "tugas"
    }

    if unsur_dalihan.issubset(kata_spesifik):

        meminta_peran = bool(
            kata_spesifik & kata_peran
        )

        if meminta_peran:
            judul_target = {
                "pengertian hula hula",
                "pengertian dongan tubu",
                "pengertian boru"
            }

            hasil_peran = []

            for catatan in data:
                status = catatan.get("status_verifikasi")

                if status != "terverifikasi" and not mode_uji:
                    continue

                judul_normal = normalisasi(
                    catatan.get("judul", "")
                )

                if judul_normal in judul_target:
                    hasil_peran.append(catatan)

            if hasil_peran:
                return hasil_peran[:batas]

        else:
            for catatan in data:
                status = catatan.get("status_verifikasi")

                if status != "terverifikasi" and not mode_uji:
                    continue

                if normalisasi(catatan.get("judul", "")) == (
                    "pengertian dalihan na tolu"
                ):
                    return [catatan]

    # --------------------------------------------------------
    # PRIORITAS ALIAS DENGAN KEC0C0KAN PERSIS
    # --------------------------------------------------------

    judul_alias_eksak = ALIAS_PENGETAHUAN.get(
        teks_pertanyaan
    )

    if judul_alias_eksak:
        target_alias = {
            normalisasi(judul)
            for judul in judul_alias_eksak
        }

        hasil_alias_eksak = [
            catatan
            for catatan in data
            if (
                catatan.get("status_verifikasi") == "terverifikasi"
                or mode_uji
            )
            and normalisasi(catatan.get("judul", "")) in target_alias
        ]

        if hasil_alias_eksak:
            print("\n--- ALIAS PERSIS DITEMUKAN ---")
            print(f"Pertanyaan : {teks_pertanyaan}")
            print(f"Referensi  : {judul_alias_eksak}")

            return hasil_alias_eksak[:batas]

    # --------------------------------------------------------
    # PRIORITAS OPPUNG DARI PIHAK AYAH DAN IBU
    # --------------------------------------------------------

    menyebut_opung_doli = bool(
        re.search(
            r"\b(?:opung|ompung|oppung)\s+doli\b",
            teks_pertanyaan
        )
    )

    menyebut_opung_boru = bool(
        re.search(
            r"\b(?:opung|ompung|oppung)\s+boru\b",
            teks_pertanyaan
        )
    )

    menyebut_opung_suhut = bool(
        re.search(
            r"\b(?:opung|ompung|oppung)\s+suhut\b",
            teks_pertanyaan
        )
    )

    menyebut_opung_bao = bool(
        re.search(
            r"\b(?:opung|ompung|oppung)\s+bao\b",
            teks_pertanyaan
        )
    )

    menyebut_kedua_pihak = (
        bool(re.search(r"\b(?:oppung|opung)\b", teks_pertanyaan))
        and bool(re.search(r"\b(?:ayah|bapak)\b", teks_pertanyaan))
        and bool(re.search(r"\bibu\b", teks_pertanyaan))
        and not menyebut_opung_doli
        and not menyebut_opung_boru
        and not menyebut_opung_suhut
        and not menyebut_opung_bao
    )

    if menyebut_kedua_pihak:
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                "pengertian oppung"
            ):
                print("\n--- PRIORITAS KONSEP OPPUNG ---")
                print("Pertanyaan mencakup pihak ayah dan ibu.")
                print("Referensi: Pengertian Oppung")

                return [catatan]

    # --------------------------------------------------------
    # PRIORITAS BAPA UDA
    # --------------------------------------------------------

    menyebut_adik_laki_laki_ayah = bool(
        re.search(
            r"\badik laki laki (?:dari )?ayah\b",
            teks_pertanyaan
        )
        or re.search(
            r"\bsaudara laki laki (?:dari )?ayah "
            r"yang lebih muda\b",
            teks_pertanyaan
        )
    )

    if menyebut_adik_laki_laki_ayah:
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                "pengertian bapa uda"
            ):
                print("\n--- PRIORITAS BAPA UDA ---")
                print("Konsep: Adik laki-laki dari ayah.")
                print("Referensi:", catatan.get("id"))

                return [catatan]


    # --------------------------------------------------------
    # PRIORITAS INANG TUA
    # --------------------------------------------------------

    menyebut_istri_amang_tua = bool(
        re.search(
            r"\bistri (?:dari )?amang tua\b",
            teks_pertanyaan
        )
    )

    menyebut_saudara_perempuan_ibu_lebih_tua = bool(
        re.search(
            r"\bkakak perempuan ibu\b",
            teks_pertanyaan
        )
        or re.search(
            r"\bsaudara perempuan ibu "
            r"(?:yang )?lebih tua\b",
            teks_pertanyaan
        )
    )

    if (
        menyebut_istri_amang_tua
        or menyebut_saudara_perempuan_ibu_lebih_tua
    ):
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                "pengertian inang tua"
            ):
                print("\n--- PRIORITAS INANG TUA ---")

                if menyebut_istri_amang_tua:
                    print("Konsep: Istri dari Amang Tua.")

                if menyebut_saudara_perempuan_ibu_lebih_tua:
                    print(
                        "Konsep: Saudara perempuan ibu yang lebih tua."
                    )

                print("Referensi:", catatan.get("id"))

                return [catatan]


    # --------------------------------------------------------
    # PRIORITAS INANG UDA
    # --------------------------------------------------------

    menyebut_istri_amang_uda = bool(
        re.search(
            r"\bistri (?:dari )?amang uda\b",
            teks_pertanyaan
        )
        or re.search(
            r"\bistri (?:dari )?adik laki laki "
            r"(?:dari )?ayah\b",
            teks_pertanyaan
        )
    )

    menyebut_saudara_perempuan_ibu_lebih_muda = bool(
        re.search(
            r"\bsaudara perempuan ibu "
            r"(?:yang )?lebih muda\b",
            teks_pertanyaan
        )
        or re.search(
            r"\badik perempuan ibu\b",
            teks_pertanyaan
        )
    )

    if (
        menyebut_istri_amang_uda
        or menyebut_saudara_perempuan_ibu_lebih_muda
    ):
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                "pengertian inang uda"
            ):
                print("\n--- PRIORITAS INANG UDA ---")

                if menyebut_istri_amang_uda:
                    print("Konsep: Istri dari Amang Uda.")

                if menyebut_saudara_perempuan_ibu_lebih_muda:
                    print(
                        "Konsep: Saudara perempuan ibu yang lebih muda."
                    )

                print("Referensi:", catatan.get("id"))

                return [catatan]

    # --------------------------------------------------------
    # PRIORITAS NAMA ISTILAH OPUNG YANG DISEBUT LANGSUNG
    # --------------------------------------------------------

    istilah_opung_disebut = {
        "doli": "Pengertian Opung Doli",
        "boru": "Pengertian Opung Boru",
        "suhut": "Pengertian Opung Suhut",
        "bao": "Pengertian Opung Bao"
    }

    istilah_opung_cocok = []

    for istilah, judul_target in istilah_opung_disebut.items():
        pola = (
            r"\b(?:opung|ompung|oppung)\s+"
            + re.escape(istilah)
            + r"\b"
        )

        if re.search(pola, teks_pertanyaan):
            istilah_opung_cocok.append(judul_target)

    kata_perbandingan_opung = {
        "perbedaan",
        "beda",
        "dibandingkan",
        "membedakan",
        "perbandingan"
    }

    if (
        len(istilah_opung_cocok) == 1
        and not (kata_spesifik & kata_perbandingan_opung)
    ):
        judul_target = normalisasi(
            istilah_opung_cocok[0]
        )

        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == judul_target:
                print("\n--- PRIORITAS NAMA ISTILAH OPUNG ---")
                print("Istilah disebut:", istilah_opung_cocok[0])
                print("Referensi:", catatan.get("id"))

                return [catatan]


    # --------------------------------------------------------
    # PRIORITAS NAMA ISTILAH ANGKANG MANGULAK
    # --------------------------------------------------------

    menyebut_angkang_mangulak = bool(
        re.search(
            r"\bangkang\s+mangulak\b",
            teks_pertanyaan
        )
    )

    if menyebut_angkang_mangulak:
        judul_target = normalisasi(
            "Pengertian Angkang Mangulak"
        )

        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == judul_target:
                print(
                    "\n--- PRIORITAS NAMA ISTILAH ANGKANG MANGULAK ---"
                )
                print("Istilah disebut: Angkang Mangulak")
                print("Referensi:", catatan.get("id"))

                return [catatan]

    # --------------------------------------------------------
    # PRIORITAS NAMA ISTILAH ITO MANGULAK
    # --------------------------------------------------------

    menyebut_ito_mangulak = bool(
        re.search(
            r"\bito\s+mangulak\b",
            teks_pertanyaan
        )
    )

    if menyebut_ito_mangulak:
        judul_target = normalisasi(
            "Pengertian Ito Mangulak"
        )

        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == judul_target:
                print(
                    "\n--- PRIORITAS NAMA ISTILAH ITO MANGULAK ---"
                )
                print("Istilah disebut: Ito Mangulak")
                print("Referensi:", catatan.get("id"))

                return [catatan]

    # --------------------------------------------------------
    # PRIORITAS PERBANDINGAN MAEN DAN PARAMAN
    # --------------------------------------------------------

    kata_perbandingan_maen_paraman = {
        "perbedaan",
        "beda",
        "dibandingkan",
        "membedakan",
        "perbandingan"
    }

    menyebut_maen_paraman = (
        re.search(r"\bmaen\b", teks_pertanyaan)
        and re.search(r"\bparaman\b", teks_pertanyaan)
    )

    meminta_perbandingan_maen_paraman = bool(
        kata_spesifik & kata_perbandingan_maen_paraman
    )

    if menyebut_maen_paraman and meminta_perbandingan_maen_paraman:
        judul_target = {
            normalisasi("Pengertian Maen"),
            normalisasi("Pengertian Paraman")
        }

        hasil_perbandingan = []

        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) in judul_target:
                hasil_perbandingan.append(catatan)

        if len(hasil_perbandingan) == 2:
            print(
                "\n--- PRIORITAS PERBANDINGAN MAEN DAN PARAMAN ---"
            )
            print("Referensi: PT052 dan PT051")

            return hasil_perbandingan

    # --------------------------------------------------------
    # PRIORITAS NAMA ISTILAH PARAMAN
    # --------------------------------------------------------

    menyebut_paraman = bool(
        re.search(
            r"\bparaman\b",
            teks_pertanyaan
        )
    )

    if menyebut_paraman:
        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == (
                normalisasi("Pengertian Paraman")
            ):
                print("\n--- PRIORITAS NAMA ISTILAH PARAMAN ---")
                print("Istilah disebut: Paraman")
                print("Referensi:", catatan.get("id"))

                return [catatan]


    # --------------------------------------------------------
    # PRIORITAS NAMA ISTILAH MAEN
    # --------------------------------------------------------

    menyebut_maen = bool(
        re.search(
            r"\bmaen\b",
            teks_pertanyaan
        )
    )

    kata_perbandingan_maen = {
        "perbedaan",
        "beda",
        "dibandingkan",
        "membedakan",
        "perbandingan"
    }

    meminta_perbandingan_maen = bool(
        kata_spesifik & kata_perbandingan_maen
    )

    if menyebut_maen and not meminta_perbandingan_maen:
        judul_target = normalisasi(
            "Pengertian Maen"
        )

        for catatan in data:
            status = catatan.get("status_verifikasi")

            if status != "terverifikasi" and not mode_uji:
                continue

            if normalisasi(catatan.get("judul", "")) == judul_target:
                print(
                    "\n--- PRIORITAS NAMA ISTILAH MAEN ---"
                )
                print("Istilah disebut: Maen")
                print("Referensi:", catatan.get("id"))

                return [catatan]
    # --------------------------------------------------------
    # PENCOCOKAN ALIAS
    # --------------------------------------------------------

    kata_inti_alias = (
        kata_spesifik - KATA_BOBOT_RENDAH
    )

    alias_cocok = []

    for alias, daftar_judul in ALIAS_PENGETAHUAN.items():
        alias_normal = normalisasi(alias)

        pola_alias = (
            r"(?<!\w)"
            + re.escape(alias_normal)
            + r"(?!\w)"
        )

        if re.search(pola_alias, teks_pertanyaan):

            kata_alias = (
                tokenisasi(alias_normal)
                - KATA_UMUM
                - KATA_KONTEKS
            )

            if not kata_alias or not kata_inti_alias:
                continue

            jumlah_cocok = len(
                kata_alias & kata_inti_alias
            )

            cakupan_alias = (
                jumlah_cocok / len(kata_alias)
            )

            if cakupan_alias >= 0.60:
                print(
                    f"[DEBUG ALIAS COCOK] "
                    f"Alias: {alias} | "
                    f"Target: {daftar_judul} | "
                    f"Cakupan: {cakupan_alias:.2f}"
                )

            alias_cocok.append(
                (len(alias_normal), daftar_judul)
            )

    
    judul_alias = []
    
    if alias_cocok:
        panjang_alias_terbaik = max(
            item[0] for item in alias_cocok
        )

        for panjang, daftar_judul in alias_cocok:
            if panjang == panjang_alias_terbaik:
                for judul in daftar_judul:
                    judul_normal = normalisasi(judul)

                    if judul_normal not in judul_alias:
                        judul_alias.append(judul_normal)

    if judul_alias:
        hasil_alias = []

        for judul in judul_alias:
            for catatan in data:
                status = catatan.get("status_verifikasi")

                if status != "terverifikasi" and not mode_uji:
                    continue

                judul_normal = normalisasi(
                    catatan.get("judul", "")
                )

                if judul_normal == judul:
                    hasil_alias.append(catatan)
                    break

        if hasil_alias:
            return hasil_alias[:batas]

    # --------------------------------------------------------
    # PENCOCOKAN JUDUL LANGSUNG
    # --------------------------------------------------------

    hasil_judul_langsung = []

    for indeks, catatan in enumerate(data):
        status = catatan.get("status_verifikasi")

        if status != "terverifikasi" and not mode_uji:
            continue

        judul_normal = normalisasi(
            catatan.get("judul", "")
        )

        if judul_normal.startswith("pengertian "):
            istilah_judul = judul_normal[len("pengertian "):]
        else:
            istilah_judul = judul_normal

        kata_istilah = (
            tokenisasi(istilah_judul)
            - KATA_UMUM
            - KATA_KONTEKS
        )

        if not kata_istilah:
            continue

        istilah_cocok = " ".join(
            kata
            for kata in istilah_judul.split()
            if kata not in KATA_KONTEKS
        )

        pola = (
            r"(?<!\w)"
            + re.escape(istilah_cocok)
            + r"(?!\w)"
        )

        if re.search(pola, teks_topik):
            hasil_judul_langsung.append(
                (len(kata_istilah), indeks, catatan)
            )


    # --------------------------------------------------------
    # FILTER JUDUL PENDEK YANG SUDAH TERCakUP JUDUL PANJANG
    # --------------------------------------------------------

    hasil_judul_tersaring = []

    for item in hasil_judul_langsung:
        _, _, catatan = item

        judul_normal = normalisasi(
            catatan.get("judul", "")
        )

        if judul_normal.startswith("pengertian "):
            istilah_singkat = judul_normal[len("pengertian "):]
        else:
            istilah_singkat = judul_normal

        pola_singkat = (
            r"(?<!\w)"
            + re.escape(istilah_singkat)
            + r"(?!\w)"
        )

        kemunculan_singkat = list(
            re.finditer(pola_singkat, teks_topik)
        )

        semua_sudah_dicakup = False

        for item_lain in hasil_judul_langsung:
            _, _, catatan_lain = item_lain

            judul_panjang = normalisasi(
                catatan_lain.get("judul", "")
            )

            if judul_panjang.startswith("pengertian "):
                istilah_panjang = judul_panjang[len("pengertian "):]
            else:
                istilah_panjang = judul_panjang

            if len(istilah_panjang) <= len(istilah_singkat):
                continue

            pola_di_judul_panjang = (
                r"(?<!\w)"
                + re.escape(istilah_singkat)
                + r"(?!\w)"
            )

            if not re.search(
                pola_di_judul_panjang,
                istilah_panjang
            ):
                continue

            pola_panjang = (
                r"(?<!\w)"
                + re.escape(istilah_panjang)
                + r"(?!\w)"
            )

            kemunculan_panjang = list(
                re.finditer(pola_panjang, teks_topik)
            )

            if kemunculan_panjang and kemunculan_singkat:
                if all(
                    any(
                        panjang.start() <= singkat.start()
                        and panjang.end() >= singkat.end()
                        for panjang in kemunculan_panjang
                    )
                    for singkat in kemunculan_singkat
                ):
                    semua_sudah_dicakup = True
                    break

        if not semua_sudah_dicakup:
            hasil_judul_tersaring.append(item)

    hasil_judul_langsung = hasil_judul_tersaring

    judul_unik = {
        normalisasi(catatan.get("judul", ""))
        for _, _, catatan in hasil_judul_langsung
    }

    kata_perbandingan = {
        "perbedaan",
        "beda",
        "dibandingkan",
        "membedakan",
        "perbandingan"
    }

    kata_hubungan = {
        "hubungan",
        "keterkaitan",
        "kaitan",
        "keterhubungan"
    }

    kata_pertanyaan = tokenisasi(teks_topik)

    pertanyaan_multi_konsep = bool(
        kata_pertanyaan & (kata_perbandingan | kata_hubungan)
    )

    if pertanyaan_multi_konsep and len(judul_unik) > 1:

        hasil_prioritas = []
        judul_ditambahkan = set()

        for _, _, catatan in hasil_judul_langsung:
            judul_normal = normalisasi(
                catatan.get("judul", "")
            )

            if judul_normal not in judul_ditambahkan:
                hasil_prioritas.append(catatan)
                judul_ditambahkan.add(judul_normal)

        return hasil_prioritas[:batas]

    if len(judul_unik) == 1:
        panjang_terbaik = max(
            item[0] for item in hasil_judul_langsung
        )

        hasil_prioritas = [
            catatan
            for panjang, _, catatan in hasil_judul_langsung
            if panjang == panjang_terbaik
        ]

        return hasil_prioritas[:batas]

    # --------------------------------------------------------
    # PERSIAPAN DATA AKTIF DAN FREKUENSI DOKUMEN
    # --------------------------------------------------------

    data_aktif = [
        catatan
        for catatan in data
        if catatan.get("status_verifikasi") == "terverifikasi"
        or mode_uji
    ]

    frekuensi_dokumen = {}

    for catatan in data_aktif:
        teks_entri = " ".join([
            catatan.get("judul", ""),
            catatan.get("isi", ""),
            " ".join(catatan.get("kata_kunci", []))
        ])

        kata_dokumen = tokenisasi(teks_entri)

        for kata in kata_dokumen:
            frekuensi_dokumen[kata] = (
                frekuensi_dokumen.get(kata, 0) + 1
            )

    jumlah_dokumen = len(data_aktif)

    # --------------------------------------------------------
    # PEMBENTUKAN FRASA PERTANYAAN
    # --------------------------------------------------------

    teks_frasa = teks_pertanyaan

    for frasa in frasa_konteks:
        teks_frasa = teks_frasa.replace(frasa, " ")

    teks_frasa = re.sub(r"\s+", " ", teks_frasa).strip()
    kata_frasa = teks_frasa.split()

    kata_tidak_spesifik = (
        KATA_UMUM
        | KATA_KONTEKS
        | KATA_BOBOT_RENDAH
    )

    kata_penilaian = (
        kata_spesifik
        - KATA_PERTANYAAN_UMUM
    )

    kata_bermakna = (
        kata_penilaian
        - KATA_BOBOT_RENDAH
        - KATA_UMUM
        - KATA_KONTEKS
    )

    daftar_frasa = []

    for panjang in (3, 2):
        for i in range(len(kata_frasa) - panjang + 1):
            frasa = " ".join(
                kata_frasa[i:i + panjang]
            )

            kata_dalam_frasa = set(frasa.split())

            if kata_dalam_frasa & kata_bermakna:
                if kata_dalam_frasa - kata_tidak_spesifik:
                    daftar_frasa.append(frasa)

    # DEBUG FRASA: diletakkan di luar perulangan entri.
    print("\n--- DEBUG FRASA PERTANYAAN ---")
    for frasa in daftar_frasa:
        print(frasa)

    # --------------------------------------------------------
    # PERHITUNGAN SKOR SETIAP ENTRI
    # --------------------------------------------------------

    hasil = []

    for indeks, catatan in enumerate(data_aktif):

        judul = catatan.get("judul", "")
        isi = catatan.get("isi", "")
        kata_kunci = catatan.get("kata_kunci", [])

        judul_normal = normalisasi(judul)
        teks_isi = normalisasi(isi)
        teks_kunci = normalisasi(" ".join(kata_kunci))

        kata_judul = tokenisasi(judul_normal)
        kata_isi = tokenisasi(teks_isi)
        kata_kunci_entri = tokenisasi(teks_kunci)

        # Pastikan entri memiliki kecocokan dengan kata inti pertanyaan.
        kata_entri = (
            kata_judul
            | kata_isi
            | kata_kunci_entri
        )

        if not (kata_bermakna & kata_entri):
            continue

        skor = 0

        # Hitung bobot berdasarkan frekuensi kata.
        for kata in kata_penilaian:

            frekuensi = frekuensi_dokumen.get(kata, 0)

            bobot_idf = math.log(
                (jumlah_dokumen + 1) / (frekuensi + 1)
            ) + 1

            if kata in KATA_BOBOT_RENDAH:
                bobot_idf *= 0.2

            kontribusi_kata = bobot_idf * (
                3 * (kata in kata_judul)
                + 2 * (kata in kata_kunci_entri)
                + 1 * (kata in kata_isi)
            )

            skor += kontribusi_kata

            # Debug kontribusi kata untuk PT016 dan PT017.
            if catatan.get("id") in {"PT016", "PT017"}:
                print(
                    f"[{catatan.get('id')}] "
                    f"Kata: {kata} | "
                    f"Frekuensi: {frekuensi} | "
                    f"Bobot IDF: {bobot_idf:.4f} | "
                    f"Kontribusi: {kontribusi_kata:.4f}"
                )

        # Hitung bonus kecocokan frasa.
        bonus_frasa = 0
        frasa_cocok = []

        for frasa in daftar_frasa:

            pola_frasa = (
                r"(?<!\w)"
                + re.escape(frasa)
                + r"(?!\w)"
            )

            if re.search(pola_frasa, teks_kunci):
                bonus_frasa = max(bonus_frasa, 10)
                frasa_cocok.append(
                    (frasa, "KATA KUNCI", 10)
                )

            elif re.search(pola_frasa, teks_isi):
                bonus_frasa = max(bonus_frasa, 6)
                frasa_cocok.append(
                    (frasa, "ISI", 6)
                )

        skor += bonus_frasa

        # Debug hanya untuk PT017 dan PT012.
        if catatan.get("id") in {"PT017", "PT012"}:
            print(
                f"\n--- DEBUG KECOCOKAN FRASA "
                f"{catatan.get('id')} ---"
            )

            print(f"Judul       : {judul}")
            print(f"Bonus frasa : {bonus_frasa}")

            if frasa_cocok:
                for frasa, sumber, bonus in frasa_cocok:
                    print(
                        f"Frasa: '{frasa}' | "
                        f"Sumber: {sumber} | "
                        f"Bonus: {bonus}"
                    )
            else:
                print("Tidak ada frasa yang cocok.")

        # Simpan skor setiap entri untuk proses pemeringkatan.
        hasil.append((skor, indeks, catatan))
    # --------------------------------------------------------
    # PENENTUAN HASIL RELEVAN
    # --------------------------------------------------------

    hasil.sort(
        key=lambda item: (-item[0], item[1])
    )

    if not hasil:
        return []

    skor_tertinggi = hasil[0][0]
    skor_minimum = max(2, skor_tertinggi * 0.70)

    hasil_relevan = [
        item
        for item in hasil
        if item[0] >= skor_minimum
    ]

    # --------------------------------------------------------
    # DEBUG RETRIEVAL
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("DEBUG RETRIEVAL PENGETAHUAN BATAK")
    print("=" * 65)

    print(f"Pertanyaan      : {pertanyaan}")
    print(f"Kata spesifik   : {kata_spesifik}")
    print(f"Kata topik      : {kata_topik}")
    print(f"Jumlah kandidat : {len(hasil)}")
    print(f"Skor tertinggi  : {skor_tertinggi:.4f}")
    print(f"Skor minimum    : {skor_minimum:.4f}")

    print("\n--- SELURUH HASIL BERDASARKAN SKOR ---")

    for skor, indeks, catatan in hasil:
        status = (
            "LOLOS"
            if skor >= skor_minimum
            else "TIDAK LOLOS"
        )

        print(
            f"ID: {catatan.get('id')} | "
            f"Judul: {catatan.get('judul')} | "
            f"Skor: {skor:.4f} | "
            f"Status: {status}"
        )

    print("\n--- HASIL AKHIR RETRIEVAL ---")

    for skor, indeks, catatan in hasil_relevan[:batas]:
        print(
            f"ID: {catatan.get('id')} | "
            f"Judul: {catatan.get('judul')} | "
            f"Skor: {skor:.4f}"
        )

    print("=" * 65 + "\n")

    return [
        catatan
        for _, _, catatan in hasil_relevan[:batas]
    ]


# ============================================================
# FUNGSI PENGENALAN ISTILAH BATAK
# ============================================================

def kenali_istilah_batak(pertanyaan):
    """
    Memeriksa apakah pertanyaan berkaitan dengan
    pengetahuan Partuturan Batak Toba.

    Pengenalan dilakukan berdasarkan:
    1. Alias khusus yang sudah ditentukan.
    2. Kecocokan istilah pada judul entri.
    3. Kecocokan minimal dua kata khusus pada kata kunci.

    Isi pengetahuan tidak digunakan sebagai dasar tunggal
    untuk menentukan intent Batak.
    """

    if not isinstance(pertanyaan, str) or not pertanyaan.strip():
        return False

    teks_pertanyaan = normalisasi(pertanyaan)

    kata_umum_pengenalan = KATA_UMUM | {
        "ibu",
        "ayah",
        "bapak",
        "orang",
        "keluarga",
        "hubungan",
        "saudara",
        "anak",
        "laki",
        "perempuan",
        "negara",
        "kota",
        "bagaimana",
        "abang",
        "lae",
        "ito",
        "cucu",
        "presiden",
        "pertama",
        "indonesia"
    }

    kata_pertanyaan = (
        tokenisasi(pertanyaan)
        - kata_umum_pengenalan
        - KATA_KONTEKS
    )

    # 1. Periksa alias khusus.
    for alias in ALIAS_PENGETAHUAN:
        alias_normal = normalisasi(alias)

        if alias_normal in ALIAS_AMBIGU:
            continue

        pola_alias = (
            r"(?<!\w)"
            + re.escape(alias_normal)
            + r"(?!\w)"
        )

        if re.search(pola_alias, teks_pertanyaan):
            return True

    if not kata_pertanyaan:
        return False

    # 2. Periksa judul dan kata kunci entri JSON.
    data = muat_pengetahuan_batak()

    for catatan in data:
        judul = catatan.get("judul", "")
        kata_kunci = catatan.get("kata_kunci", [])

        judul_normal = normalisasi(judul)

        if judul_normal.startswith("pengertian "):
            istilah_judul = judul_normal[len("pengertian "):]
        else:
            istilah_judul = judul_normal

        kata_judul = (
            tokenisasi(istilah_judul)
            - kata_umum_pengenalan
            - KATA_KONTEKS
        )

        if (
            kata_judul
            and not kata_judul.issubset(ISTILAH_UMUM)
            and kata_judul.issubset(kata_pertanyaan)
        ):
            return True

        kata_kunci_entri = (
            tokenisasi(" ".join(kata_kunci))
            - kata_umum_pengenalan
            - KATA_KONTEKS
        )

        kecocokan_kata_kunci = (
            kata_pertanyaan & kata_kunci_entri
        )

        if len(kecocokan_kata_kunci) >= 2:
            return True

    return False
