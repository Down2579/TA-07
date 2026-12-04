<header class="header">
        <div class="container navbar">

            <!-- Brand -->
            <a href="#beranda" class="brand">
                <div class="brand-logo">
                    <svg viewBox="0 0 780 793" aria-label="Logo TuturIn" role="img">
                        <use href="#tuturin-logo"></use>
                    </svg>
                </div>

                <div>
                    <div class="brand-name">TuturIn</div>
                    <span class="brand-tagline">Partuturan · Tarombo · Batak Toba</span>
                </div>
            </a>

            <!-- Mobile Menu Button -->
            <button
                type="button"
                class="menu-toggle"
                id="menuToggle"
                aria-label="Buka navigasi"
                aria-controls="navMenu"
                aria-expanded="false"
            >
                ☰
            </button>

            <!-- Navigation Links -->
            <nav class="nav-menu" id="navMenu" aria-label="Navigasi utama">
                <a href="#beranda" class="nav-link active">Beranda</a>
                <a href="#fitur" class="nav-link">Jelajahi</a>
                <a href="#tentang" class="nav-link">Tentang Kami</a>
                <a href="#pengetahuan" class="nav-link">Budaya Batak</a>
                <a href="#kontak" class="nav-link">Kontak</a>
                <a href="{{ route('chatbot') }}" class="nav-cta">Mulai Bertanya ↗</a>
            </nav>

        </div>
    </header>
