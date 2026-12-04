@extends('layouts.app')

@section('title', 'TuturIn – Asisten Partuturan Batak Toba')
@section('description', 'TuturIn - Asisten Partuturan Batak Toba')
@section('theme-color', '#510d1b')

@push('fonts')
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
@endpush

@push('styles')
<style>
/* ============================================================
       1. ROOT DAN RESET
    ============================================================ */

    :root {
      /* Warna utama TuturIn */
      --maroon: #791b2b;
      --maroon-d: #510d1b;
      --maroon-l: #a42b40;

      /* Warna latar */
      --cream: #fbf2e9;
      --cream-2: #f1dfd0;
      --paper: #fffaf5;

      /* Warna teks */
      --ink: #292322;
      --muted: #76665e;

      /* Aksen tambahan */
      --gold: #c49b68;
      --gold-l: #d4a96a;

      /* Border dan shadow */
      --line: rgba(104, 19, 33, .13);
      --shadow: 0 12px 35px rgba(66, 24, 22, .10);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html,
    body {
      height: 100%;
    }

    body {
      font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
      background: var(--cream);
      color: var(--ink);
      overflow: hidden;
      -webkit-font-smoothing: antialiased;
    }

    button,
    textarea {
      font: inherit;
      color: inherit;
    }

    button {
      cursor: pointer;
      border: 0;
      background: none;
    }

    :focus-visible {
      outline: 2px solid var(--gold);
      outline-offset: 2px;
    }

    svg.i {
      width: 18px;
      height: 18px;
      stroke: currentColor;
      fill: none;
      stroke-width: 1.8;
      stroke-linecap: round;
      stroke-linejoin: round;
      flex: none;
    }

    .app {
      display: flex;
      height: 100vh;
      height: 100dvh;
    }


    /* ============================================================
       2. SIDEBAR
    ============================================================ */

    .sidebar {
      width: 272px;
      background: var(--maroon-d);
      color: var(--cream);
      display: flex;
      flex-direction: column;
      padding: 18px 14px;
      position: relative;
      overflow: hidden;
      transition: margin .3s ease, transform .3s ease;
      z-index: 30;
    }

    .sidebar::after {
      content: "";
      position: absolute;
      inset: auto -40px -50px auto;
      width: 220px;
      height: 220px;
      opacity: .07;
      pointer-events: none;
      background:
        repeating-conic-gradient(
          from 45deg,
          #fff 0 12.5%,
          transparent 0 25%
        ) 0 0 / 28px 28px;
    }

    .app.collapsed .sidebar {
      margin-left: -272px;
    }


    /* Identitas brand TuturIn */

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 5px 6px 20px;
      position: relative;
    }

    .brand > div:first-child {
      position: relative;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }

    /* Wordmark TuturIn */

    .brand-name {
      position: relative;
      display: inline-flex;
      align-items: baseline;
      font-family: 'Playfair Display', serif;
      width: fit-content;
      font-size: 29px;
      font-weight: 800;
      letter-spacing: -1.1px;
      line-height: 1;
      color: var(--paper);
      text-shadow: 0 2px 12px rgba(0, 0, 0, .16);
    }

    /* Aksen emas pada huruf I */

    .brand-name::first-letter {
      color: var(--paper);
    }

    /* Garis dekoratif di bawah nama */

    .brand-name::after {
      content: "";
      position: absolute;
      left: 1px;
      bottom: -8px;
      width: 34px;
      height: 2px;
      border-radius: 10px;
      background: linear-gradient(
        90deg,
        var(--gold),
        rgba(196, 155, 104, .15)
      );
    }

    /* Identitas singkat */

    .brand-subtitle {
      display: block;
      margin-top: 7px;
      font-size: 9px;
      font-weight: 600;
      letter-spacing: 1.05px;
      line-height: 1.5;
      text-transform: uppercase;
      white-space: nowrap;
      color: rgba(251, 242, 233, .68);
    }

    /* Tombol tutup sidebar */

    .brand .tog {
      margin-left: auto;
      color: var(--cream);
      opacity: .75;
      padding: 6px;
      border-radius: 8px;
      transition: background .2s, opacity .2s;
    }

    .brand .tog:hover {
      background: rgba(255, 250, 245, .12);
      opacity: 1;
    }

    .brand-accent {
      color: var(--gold-l);
    }

    /* Tombol percakapan baru */

    .new-chat {
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
      padding: 11px 14px;
      border-radius: 12px;
      background: var(--cream);
      color: var(--maroon-d);
      font-weight: 700;
      font-size: 14px;
      margin-bottom: 18px;
      transition: transform .15s, background .15s;
    }

    .new-chat:hover {
      transform: translateY(-1px);
      background: var(--paper);
    }

    /* Navigasi sidebar */

    .sec {
      font-size: 12px;
      font-weight: 600;
      opacity: .55;
      padding: 0 10px;
      margin: 8px 0 6px;
    }

    .nav {
      display: flex;
      flex-direction: column;
      gap: 2px;
      margin-bottom: 10px;
    }

    .nav a {
      display: flex;
      align-items: center;
      gap: 11px;
      padding: 9px 12px;
      border-radius: 10px;
      color: rgba(251, 242, 233, .82);
      text-decoration: none;
      font-size: 13.5px;
      font-weight: 500;
      transition: background .15s, color .15s;
    }

    .nav a:hover {
      background: rgba(255, 250, 245, .10);
      color: var(--paper);
    }

    .nav a.on {
      background: rgba(255, 250, 245, .16);
      color: var(--paper);
      font-weight: 600;
    }

    .history {
      overflow: auto;
      flex: 1;
      min-height: 0;
      scrollbar-width: thin;
      scrollbar-color: rgba(255, 255, 255, .2) transparent;
    }

   /* ============================================================
   PROFIL PENGGUNA - TUTURIN
============================================================ */

/* ---------- Pengguna belum login ---------- */

 .upgrade {
  margin-top: auto;
  padding: 10px;
  background: linear-gradient(
    180deg,
    rgba(255, 250, 245, .09),
    rgba(255, 250, 245, .04)
  );
  border: 1px solid rgba(255, 250, 245, .10);
  border-radius: 12px;
  box-shadow:
    0 8px 20px rgba(0, 0, 0, .18),
    inset 0 1px 0 rgba(255, 255, 255, .06);
  position: relative;
  z-index: 2;
  flex-shrink: 0;
}

    /* Tampilan untuk pengguna yang belum login */
    .upgrade.guest-profile {
      margin-top: 12px;
      padding: 12px;
      text-align: center;
    }

    .guest-profile .ic {
      width: 34px;
      height: 34px;
      margin: 0 auto 10px;
      border-radius: 50%;
      background: var(--cream);
      color: var(--maroon);
      display: grid;
      place-items: center;
    }

    .guest-profile h4 {
      margin-bottom: 5px;
      color: var(--paper);
      font-size: 14px;
    }

    .guest-profile p {
      margin-bottom: 12px;
      color: rgba(251, 242, 233, .72);
      font-size: 11.5px;
      line-height: 1.5;
    }

    .guest-profile button {
      width: 100%;
      padding: 9px;
      border-radius: 10px;
      background: var(--maroon-l);
      color: var(--paper);
      font-size: 13px;
      font-weight: 600;
      transition: background .2s ease;
    }

    .guest-profile button:hover {
      background: var(--maroon);
    }
/* ---------- Pengguna sudah login ---------- */

.user-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.profile-avatar {
  position: relative;
  width: 36px;
  height: 36px;
  flex: 0 0 36px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: linear-gradient(145deg, var(--gold-l), var(--gold));
  color: var(--maroon-d);
  font-size: 13px;
  font-weight: 800;
  text-transform: uppercase;
  box-shadow:
    0 0 0 2px var(--maroon-d),
    0 0 0 3.5px rgba(196, 155, 104, .55);
}

.profile-info {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.profile-name,
.profile-email {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-name {
  color: var(--paper);
  font-size: 13px;
  font-weight: 700;
  line-height: 1.25;
}

.profile-email {
  color: rgba(251, 242, 233, .55);
  font-size: 11px;
  font-weight: 500;
  line-height: 1.25;
}

/* ---------- Tombol keluar ---------- */

.profile-logout-form {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid rgba(255, 250, 245, .09);
}

.profile-logout {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  padding: 7px 10px;
  border: 1px solid rgba(251, 242, 233, .12);
  border-radius: 10px;
  background: rgba(255, 255, 255, .04);
  color: rgba(251, 242, 233, .85);
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition:
    background .2s ease,
    border-color .2s ease,
    color .2s ease;
}

.profile-logout:hover {
  border-color: rgba(255, 150, 150, .35);
  background: rgba(255, 120, 120, .12);
  color: #ffdcdc;
}

.profile-logout:active {
  transform: scale(.98);
}

.profile-logout svg.i {
  width: 15px;
  height: 15px;
  opacity: .85;
}

/* ============================================================
   RIWAYAT PERCAKAPAN - TUTURIN
============================================================ */

.history-section {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  padding: 6px 0 12px;
  overflow: hidden;
}

/* ---------- Judul ---------- */

.history-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 0 10px 10px;
  margin: 0 0 6px;
  border-bottom: 1px solid rgba(255, 250, 245, .08);
}

.history-heading-title {
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(251, 242, 233, .55);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.history-heading-title svg.i {
  width: 14px;
  height: 14px;
  color: var(--gold);
  opacity: .9;
}

/* ---------- Daftar ---------- */

.history-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 4px 2px 8px;
  scrollbar-width: thin;
  scrollbar-color: rgba(196, 155, 104, .30) transparent;
}

.history-list::-webkit-scrollbar {
  width: 4px;
}

.history-list::-webkit-scrollbar-track {
  background: transparent;
}

.history-list::-webkit-scrollbar-thumb {
  border-radius: 10px;
  background: rgba(196, 155, 104, .25);
}

.history-list::-webkit-scrollbar-thumb:hover {
  background: rgba(196, 155, 104, .45);
}

/* ---------- Item percakapan ---------- */

.history-list .history-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 9px 12px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: rgba(251, 242, 233, .72);
  text-align: left;
  cursor: pointer;
  transition: background .15s ease, color .15s ease;
}

.history-list .history-item:hover {
  background: rgba(255, 250, 245, .07);
  color: var(--paper);
}

.history-list .history-item.active {
  background: rgba(255, 250, 245, .11);
  color: var(--paper);
}

/* Penanda item aktif */
.history-list .history-item.active::before {
  content: "";
  position: absolute;
  left: 0;
  top: 9px;
  bottom: 9px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--gold);
}

.history-list .history-item svg.i {
  width: 15px;
  height: 15px;
  flex-shrink: 0;
  color: var(--gold);
  opacity: .7;
  transition: opacity .15s ease;
}

.history-list .history-item:hover svg.i,
.history-list .history-item.active svg.i {
  opacity: 1;
}

.history-list .history-item span {
  overflow: hidden;
  font-size: 12.5px;
  font-weight: 500;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-list .history-item.active span {
  font-weight: 600;
}

/* ---------- Tampilan kosong ---------- */

.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 36px 16px;
  text-align: center;
}

.history-empty-icon {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  margin-bottom: 14px;
  border: 1px solid rgba(196, 155, 104, .22);
  border-radius: 12px;
  background: rgba(196, 155, 104, .08);
  color: var(--gold-l);
}

.history-empty-icon svg.i {
  width: 19px;
  height: 19px;
}

.history-empty-title {
  margin: 0 0 6px;
  color: var(--paper);
  font-size: 12.5px;
  font-weight: 600;
}

.history-empty-description {
  max-width: 200px;
  margin: 0;
  color: rgba(251, 242, 233, .50);
  font-size: 11.5px;
  line-height: 1.65;
}
    /* ============================================================
       3. MAIN CONTENT
    ============================================================ */

    .main {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      position: relative;
      background:
        radial-gradient(
          900px 420px at 50% 28%,
          rgba(164, 43, 64, .10),
          transparent 70%
        ),
        var(--cream);
    }

    .main::before {
      content: "";
      position: absolute;
      top: 0;
      right: 0;
      width: 300px;
      height: 300px;
      opacity: .06;
      pointer-events: none;
      background:
        repeating-conic-gradient(
          from 45deg,
          var(--maroon) 0 12.5%,
          transparent 0 25%
        ) 0 0 / 30px 30px;
      -webkit-mask: radial-gradient(
        circle at 100% 0,
        #000,
        transparent 70%
      );
      mask: radial-gradient(
        circle at 100% 0,
        #000,
        transparent 70%
      );
    }

    /* Topbar */

    .topbar {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 16px 24px;
      position: relative;
      z-index: 5;
    }

    .burger {
      display: none;
      padding: 8px;
      border-radius: 10px;
      background: var(--paper);
      border: 1px solid var(--line);
      color: var(--ink);
    }

    .app.collapsed .burger {
      display: inline-flex;
    }

    .pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 15px;
      border-radius: 999px;
      background: var(--paper);
      border: 1px solid var(--line);
      color: var(--ink);
      font-size: 13px;
      font-weight: 600;
      transition: background .15s, border-color .15s;
    }

    .pill:hover {
      border-color: var(--maroon-l);
      background: var(--cream-2);
    }

    .spacer {
      flex: 1;
    }

    /* Dropdown model */

    .model {
      position: relative;
    }

    .menu {
      position: absolute;
      top: calc(100% + 8px);
      left: 0;
      min-width: 230px;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 14px;
      box-shadow: var(--shadow);
      padding: 6px;
      display: none;
      z-index: 20;
    }

    .menu.open {
      display: block;
    }

    .menu button {
      display: block;
      width: 100%;
      text-align: left;
      padding: 10px 12px;
      border-radius: 9px;
      font-size: 13px;
      font-weight: 500;
    }

    .menu button small {
      display: block;
      color: var(--muted);
      font-weight: 400;
      font-size: 11.5px;
      margin-top: 1px;
    }

    .menu button:hover,
    .menu button.on {
      background: var(--cream-2);
      color: var(--maroon);
    }


    /* ============================================================
       4. WELCOME DAN STAGE
    ============================================================ */

    .stage {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      position: relative;
      z-index: 2;
    }

    .welcome {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 22px;
      padding: 0 20px;
      text-align: center;
    }

    /* Logo TuturIn pada halaman welcome */

    .welcome-logo {
      width: 100px;
      height: 102px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
      animation: float 5s ease-in-out infinite;
    }

    .welcome-logo svg {
      display: block;
      width: 100%;
      height: 100%;
      overflow: visible;
    }

    .welcome h1 {
      font-size: clamp(24px, 3.4vw, 34px);
      font-weight: 800;
      letter-spacing: -.8px;
      line-height: 1.2;
      max-width: 560px;
      color: var(--ink);
    }

    .welcome h1 em {
      font-style: normal;
      color: var(--maroon);
    }

    .welcome p {
      color: var(--muted);
      font-size: 14px;
      max-width: 460px;
      line-height: 1.6;
      margin-top: -10px;
    }

    @keyframes float {
      0%, 100% {
        transform: translateY(0);
      }

      50% {
        transform: translateY(-4px);
      }
    }

    /* ============================================================
       5. CHAT DAN PESAN
    ============================================================ */

    .messages {
      flex: 1;
      width: 100%;
      overflow: auto;
      padding: 8px 24px 16px;
      display: none;
      scrollbar-width: thin;
    }

    .messages.show {
      display: block;
    }

    .thread {
      max-width: 760px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .msg {
      display: flex;
      gap: 12px;
      animation: in .25s ease;
    }

    @keyframes in {
      from {
        opacity: 0;
        transform: translateY(6px);
      }
    }

    .msg.user {
      flex-direction: row-reverse;
    }

    .av {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      flex: none;
      display: grid;
      place-items: center;
      font-size: 12px;
      font-weight: 700;
    }

    .msg.bot .av {
      background: var(--cream);
      color: var(--maroon);
      border: 1px solid var(--line);
      overflow: hidden;
    }

    .msg.bot .av svg {
      display: block;
      width: 100%;
      height: 100%;
      padding: 5px;
    }

    .msg.user .av {
      background: var(--cream-2);
      color: var(--maroon);
      border: 1px solid var(--line);
    }

    .bubble {
  padding: 12px 16px;
  border-radius: 18px;
  font-size: 14px;
  line-height: 1.6;
  max-width: 82%;
  white-space: normal;
  overflow-wrap: break-word;
}

/* Mengatur jarak antarparagraf */
.bubble p {
  margin: 0 0 10px;
}

/* Paragraf terakhir tidak memiliki jarak bawah */
.bubble p:last-child {
  margin-bottom: 0;
}

/* Mengatur jarak daftar */
.bubble ul,
.bubble ol {
  margin: 8px 0 10px;
  padding-left: 22px;
}

/* Mengatur jarak antaritem daftar */
.bubble li {
  margin: 4px 0;
}

/* Membuat teks tebal tetap rapi */
.bubble strong {
  font-weight: 700;
}

    .msg.bot .bubble {
      background: var(--paper);
      border: 1px solid var(--line);
      border-top-left-radius: 6px;
      color: var(--ink);
    }

    .msg.user .bubble {
      background: var(--maroon);
      color: var(--paper);
      border-top-right-radius: 6px;
    }

    /* Animasi mengetik */

    .dots {
      display: inline-flex;
      gap: 4px;
      padding: 4px 0;
    }

    .dots i {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--maroon-l);
      animation: bounce 1s infinite;
    }

    .dots i:nth-child(2) {
      animation-delay: .15s;
    }

    .dots i:nth-child(3) {
      animation-delay: .3s;
    }

    @keyframes bounce {
      0%,
      60%,
      100% {
        opacity: .3;
        transform: none;
      }

      30% {
        opacity: 1;
        transform: translateY(-4px);
      }
    }


    /* ============================================================
       6. COMPOSER DAN INPUT
    ============================================================ */

    .dock {
      width: 100%;
      max-width: 820px;
      padding: 0 20px 20px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    /* Saran pertanyaan */

    .chips {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      justify-content: flex-start;
    }

    .chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 14px;
      border-radius: 999px;
      background: var(--paper);
      border: 1px solid var(--line);
      font-size: 12.5px;
      font-weight: 600;
      color: var(--maroon-d);
      transition: all .15s;
    }

    .chip:hover {
      background: var(--maroon);
      color: var(--paper);
      border-color: var(--maroon);
    }

    .chip svg.i {
      width: 15px;
      height: 15px;
    }

    /* Kotak composer */

    .composer {
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 20px;
      padding: 14px 14px 10px;
      box-shadow: var(--shadow);
      transition: border-color .15s, box-shadow .15s;
    }

    .composer:focus-within {
      border-color: var(--maroon-l);
      box-shadow:
        0 0 0 4px rgba(164, 43, 64, .10),
        var(--shadow);
    }

    .field {
      display: flex;
      gap: 10px;
      align-items: flex-start;
    }

    .field svg.i {
      color: var(--maroon);
      margin-top: 3px;
    }

    textarea {
      flex: 1;
      border: 0;
      outline: 0;
      resize: none;
      background: transparent;
      color: var(--ink);
      font-size: 14.5px;
      line-height: 1.55;
      max-height: 160px;
      min-height: 48px;
    }

    textarea::placeholder {
      color: #a89589;
    }

    /* Tombol composer */

    .tools {
      display: flex;
      align-items: center;
      gap: 4px;
      margin-top: 6px;
    }

    .tool {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 7px 10px;
      border-radius: 9px;
      font-size: 12.5px;
      font-weight: 500;
      color: var(--muted);
    }

    .tool:hover {
      background: var(--cream-2);
      color: var(--maroon);
    }

    .round {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      display: grid;
      place-items: center;
    }

    .mic {
      color: var(--maroon);
      background: var(--cream-2);
    }

    .mic.rec {
      background: var(--maroon-l);
      color: var(--paper);
      animation: pulse 1.2s infinite;
    }

    @keyframes pulse {
      50% {
        box-shadow: 0 0 0 8px rgba(163, 40, 60, .18);
      }
    }

    .send {
      background: var(--maroon);
      color: var(--paper);
      margin-left: 4px;
      transition: background .15s, transform .15s;
    }

    .send:hover {
      background: var(--maroon-d);
      transform: scale(1.06);
    }

    .send:disabled {
      background: #d8c8bd;
      color: #fffaf5;
      cursor: not-allowed;
      transform: none;
    }


    /* ============================================================
       7. KARTU FITUR
    ============================================================ */

    .cards {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }

    .card {
      text-align: left;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: all .18s;
    }

    .card:hover {
      border-color: var(--maroon-l);
      box-shadow: var(--shadow);
      transform: translateY(-2px);
    }

    .card .row {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .card .ic {
      width: 32px;
      height: 32px;
      border-radius: 9px;
      background: var(--cream-2);
      color: var(--maroon);
      display: grid;
      place-items: center;
    }

    .card .tag {
      font-size: 10.5px;
      font-weight: 700;
      background: var(--maroon);
      color: var(--paper);
      padding: 4px 9px;
      border-radius: 999px;
    }

    .card b {
      font-size: 13.5px;
      color: var(--ink);
    }

    .card p {
      font-size: 12px;
      color: var(--muted);
      line-height: 1.5;
    }

    /* Kondisi ketika chat sudah dimulai */

    .has-chat .chips,
    .has-chat .cards {
      display: none;
    }

    .has-chat .welcome {
      display: none;
    }

    .foot {
      text-align: center;
      font-size: 11px;
      color: var(--muted);
    }


    /* ============================================================
       8. OVERLAY DAN TOAST
    ============================================================ */

    .overlay {
      display: none;
    }

    .toast {
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translate(-50%, 20px);
      background: var(--maroon-d);
      color: var(--paper);
      padding: 10px 18px;
      border-radius: 12px;
      font-size: 13px;
      opacity: 0;
      pointer-events: none;
      transition: all .25s;
      z-index: 60;
    }

    .toast.show {
      opacity: 1;
      transform: translate(-50%, 0);
    }


    /* ============================================================
       9. RESPONSIVE
    ============================================================ */

    @media (max-width: 860px) {
      .sidebar {
        position: fixed;
        inset: 0 auto 0 0;
        margin-left: 0 !important;
        transform: translateX(-100%);
        box-shadow: var(--shadow);
      }

      .app.open .sidebar {
        transform: none;
      }

      .app.open .overlay {
        display: block;
        position: fixed;
        inset: 0;
        background: rgba(41, 35, 34, .48);
        z-index: 25;
      }

      .burger {
        display: inline-flex !important;
      }

      .cards {
        grid-template-columns: 1fr;
      }

      .card p {
        display: none;
      }

      .topbar {
        padding: 12px 14px;
      }

      .pill.hide-m span {
        display: none;
      }

      .dock {
        padding: 0 12px 12px;
      }

      .bubble {
        max-width: 90%;
      }
    }

    @media (prefers-reduced-motion: reduce) {
      *,
      *::before,
      *::after {
        animation: none !important;
        transition: none !important;
        scroll-behavior: auto !important;
      }
    }
</style>
@endpush

@section('content')
<!-- ============================================================
       LOGO TUTURIN - SVG VECTOR
       Definisikan satu kali, gunakan kembali dengan <use>
  ============================================================ -->

  <svg
    xmlns="http://www.w3.org/2000/svg"
    style="position: absolute; width: 0; height: 0; overflow: hidden;"
    aria-hidden="true"
  >
    <symbol id="tuturin-logo" viewBox="0 0 780 793">

      <!-- Bentuk hitam: pohon, tungku, dan akar -->
      <path
        fill="var(--logo-dark, #191919)"
        fill-rule="evenodd"
        d="M 505 485 L 508 491 L 526 498 L 548 502 L 581 505 L 616 505 L 652 501 L 677 495 L 685 491 L 688 487 L 687 483 L 683 479 L 671 474 L 647 469 L 617 466 L 579 466 L 542 470 L 515 477 L 509 480 Z
        M 90 485 L 93 491 L 104 496 L 132 502 L 163 505 L 200 505 L 232 502 L 257 497 L 270 492 L 274 488 L 274 484 L 270 480 L 261 476 L 235 470 L 199 466 L 161 466 L 126 470 L 97 478 Z
        M 41 482 L 39 487 L 39 499 L 46 513 L 2 602 L 0 609 L 3 619 L 11 628 L 39 645 L 61 654 L 105 667 L 150 675 L 180 677 L 206 667 L 257 657 L 283 649 L 302 638 L 314 626 L 321 613 L 323 605 L 322 522 L 314 500 L 307 494 L 297 489 L 289 499 L 279 504 L 251 512 L 205 518 L 159 518 L 130 515 L 93 507 L 71 497 L 64 488 L 66 481 L 71 476 L 84 469 L 116 460 L 163 455 L 167 450 L 165 444 L 163 443 L 129 445 L 87 454 L 60 465 L 51 471 Z
        M 47 608 L 75 548 L 83 538 L 89 535 L 98 535 L 133 542 L 168 545 L 211 544 L 275 535 L 281 538 L 289 549 L 295 571 L 297 586 L 297 603 L 295 611 L 288 623 L 278 632 L 256 641 L 206 650 L 164 651 L 132 647 L 101 640 L 62 625 L 49 615 Z
        M 738 482 L 724 468 L 704 458 L 663 447 L 618 442 L 612 446 L 613 453 L 617 455 L 638 456 L 665 460 L 688 466 L 708 476 L 714 484 L 714 490 L 701 501 L 682 508 L 655 514 L 622 518 L 574 518 L 528 512 L 498 503 L 489 498 L 483 492 L 483 489 L 479 490 L 469 496 L 463 503 L 456 528 L 456 605 L 459 615 L 471 633 L 481 641 L 497 649 L 527 658 L 569 666 L 599 677 L 636 674 L 669 668 L 709 657 L 740 645 L 760 634 L 769 627 L 777 617 L 779 610 L 777 602 L 733 513 L 740 499 L 740 487 Z
        M 482 581 L 490 548 L 499 537 L 504 535 L 511 535 L 539 541 L 584 545 L 628 544 L 665 539 L 680 535 L 690 535 L 694 537 L 704 549 L 727 595 L 732 610 L 728 617 L 720 623 L 699 633 L 674 641 L 651 646 L 614 651 L 572 650 L 523 641 L 508 636 L 498 630 L 489 621 L 483 608 Z
        M 539 342 L 522 333 L 524 336 L 523 343 L 516 349 L 507 353 L 469 362 L 422 367 L 356 367 L 304 361 L 275 354 L 263 349 L 255 342 L 254 337 L 256 334 L 246 338 L 236 346 L 234 351 L 234 360 L 189 447 L 189 450 L 193 455 L 242 460 L 286 472 L 322 489 L 341 506 L 346 518 L 346 601 L 346 517 L 348 515 L 352 519 L 350 521 L 350 526 L 352 528 L 355 527 L 358 532 L 358 537 L 356 540 L 354 540 L 353 546 L 357 550 L 357 546 L 359 546 L 359 575 L 357 575 L 357 568 L 354 569 L 351 583 L 352 595 L 349 599 L 348 598 L 348 603 L 350 604 L 348 609 L 349 639 L 345 658 L 356 639 L 365 611 L 366 635 L 364 647 L 357 667 L 342 690 L 319 711 L 271 739 L 257 749 L 240 765 L 228 783 L 256 789 L 281 792 L 284 791 L 305 769 L 333 747 L 358 721 L 373 695 L 381 666 L 382 632 L 378 599 L 378 529 L 370 509 L 353 490 L 332 476 L 288 458 L 253 450 L 247 445 L 247 438 L 275 383 L 279 379 L 287 376 L 332 383 L 380 386 L 438 384 L 473 380 L 485 377 L 495 377 L 504 384 L 532 439 L 532 444 L 526 450 L 487 459 L 446 476 L 425 490 L 413 502 L 407 511 L 402 524 L 400 536 L 400 609 L 397 628 L 397 658 L 400 676 L 405 692 L 413 709 L 421 721 L 437 739 L 474 769 L 496 791 L 522 789 L 551 783 L 540 766 L 525 751 L 510 740 L 459 710 L 439 692 L 427 676 L 420 662 L 414 643 L 412 627 L 412 612 L 414 610 L 422 635 L 431 653 L 429 621 L 433 601 L 433 523 L 436 509 L 445 498 L 463 485 L 504 468 L 549 458 L 585 455 L 589 451 L 589 445 L 545 360 L 545 351 Z
        M 541 167 L 455 208 L 439 222 L 431 235 L 426 250 L 425 299 L 441 298 L 441 275 L 447 268 L 450 267 L 520 266 L 531 280 L 538 284 L 547 286 L 562 283 L 570 277 L 577 264 L 577 251 L 575 245 L 567 235 L 552 229 L 545 229 L 532 234 L 525 241 L 520 250 L 451 250 L 445 253 L 442 252 L 445 242 L 450 234 L 463 222 L 549 182 L 546 179 Z
        M 238 167 L 231 181 L 232 183 L 316 222 L 331 237 L 336 247 L 337 253 L 336 254 L 327 250 L 259 250 L 253 240 L 245 233 L 234 229 L 226 229 L 211 236 L 203 248 L 202 264 L 206 273 L 214 281 L 223 285 L 232 286 L 241 284 L 248 280 L 258 267 L 329 267 L 334 270 L 338 276 L 338 299 L 354 299 L 353 250 L 349 237 L 340 222 L 327 210 L 317 204 Z
        M 262 75 L 255 83 L 251 93 L 251 106 L 258 120 L 267 127 L 275 130 L 288 130 L 297 126 L 364 170 L 373 180 L 376 191 L 375 308 L 369 313 L 327 316 L 298 322 L 283 328 L 278 334 L 279 337 L 286 342 L 309 348 L 370 354 L 410 354 L 449 351 L 475 347 L 498 339 L 500 337 L 500 332 L 496 328 L 481 322 L 446 315 L 409 313 L 405 310 L 403 305 L 403 190 L 407 178 L 416 169 L 482 126 L 491 130 L 504 130 L 518 123 L 524 116 L 528 106 L 528 93 L 522 80 L 514 73 L 504 69 L 491 69 L 481 73 L 471 83 L 467 93 L 467 106 L 470 114 L 405 157 L 403 156 L 403 82 L 396 84 L 382 84 L 376 82 L 376 156 L 374 157 L 309 114 L 312 106 L 312 93 L 308 83 L 301 75 L 289 69 L 275 69 Z"
      />

      <!-- Ornamen merah dan bulatan merah -->
      <path
        fill="#a20d20"
        fill-rule="evenodd"
        d="M 613 636 L 648 632 L 653 630 L 627 616 Z
        M 165 636 L 151 615 L 125 631 Z
        M 434 600 L 430 623 L 432 655 L 444 673 L 465 693 L 486 706 L 527 724 L 548 736 L 560 745 L 575 760 L 584 773 L 608 764 L 639 746 L 630 733 L 613 716 L 593 702 L 568 690 L 497 670 L 477 661 L 466 654 L 447 636 L 440 625 L 434 607 Z
        M 345 600 L 343 615 L 336 630 L 327 642 L 312 655 L 282 670 L 229 684 L 206 692 L 186 702 L 165 717 L 149 733 L 143 741 L 141 747 L 171 764 L 195 773 L 204 760 L 220 744 L 232 735 L 254 723 L 286 710 L 309 697 L 332 677 L 345 659 L 348 637 L 347 605 Z
        M 176 593 L 161 610 L 177 634 L 193 610 Z
        M 602 592 L 586 610 L 601 634 L 617 610 Z
        M 502 562 L 503 565 L 516 559 L 533 565 L 511 572 L 502 581 L 499 589 L 499 602 L 503 611 L 509 618 L 522 625 L 547 631 L 589 636 L 578 620 L 573 623 L 559 620 L 568 614 L 602 579 L 623 600 L 626 600 L 643 616 L 654 622 L 668 626 L 682 625 L 693 620 L 704 608 L 707 598 L 705 584 L 697 573 L 684 568 L 675 569 L 668 572 L 660 583 L 660 593 L 662 597 L 668 601 L 674 600 L 677 597 L 673 593 L 672 587 L 675 583 L 682 581 L 687 583 L 692 588 L 693 599 L 686 608 L 680 611 L 668 612 L 659 609 L 646 600 L 603 560 L 601 560 L 557 605 L 544 612 L 531 613 L 519 608 L 513 600 L 512 593 L 518 584 L 529 584 L 534 590 L 534 595 L 531 599 L 537 603 L 541 602 L 546 596 L 546 587 L 541 578 L 536 574 L 537 573 L 550 572 L 557 591 L 568 580 L 567 575 L 562 570 L 576 570 L 588 559 L 556 557 L 509 550 L 505 553 Z
        M 693 561 L 685 549 L 639 557 L 617 558 L 629 569 L 646 567 L 647 568 L 642 573 L 640 580 L 651 590 L 655 576 L 664 566 L 681 558 Z
        M 280 589 L 274 577 L 268 572 L 258 568 L 245 566 L 263 559 L 277 565 L 273 553 L 267 549 L 229 556 L 191 558 L 202 570 L 217 570 L 212 575 L 211 580 L 222 591 L 228 573 L 241 573 L 242 575 L 235 581 L 233 585 L 233 596 L 239 602 L 243 603 L 250 599 L 245 593 L 245 589 L 249 584 L 255 582 L 262 585 L 266 591 L 265 602 L 258 609 L 252 612 L 239 613 L 222 605 L 177 559 L 161 571 L 127 603 L 113 611 L 98 611 L 94 609 L 86 599 L 86 590 L 88 586 L 97 581 L 102 582 L 106 586 L 106 592 L 101 596 L 104 600 L 111 601 L 118 595 L 119 585 L 117 579 L 113 574 L 104 569 L 95 568 L 82 573 L 73 585 L 72 601 L 77 612 L 85 620 L 101 626 L 115 625 L 129 619 L 150 601 L 154 601 L 177 579 L 208 612 L 220 620 L 218 622 L 206 623 L 201 620 L 190 635 L 194 636 L 241 629 L 265 621 L 275 612 L 280 601 Z
        M 86 561 L 98 558 L 113 565 L 122 573 L 129 588 L 138 580 L 138 576 L 132 568 L 133 567 L 147 569 L 161 558 L 126 555 L 95 549 L 91 552 Z
        M 510 429 L 504 441 L 515 438 Z
        M 268 429 L 264 439 L 275 441 Z
        M 450 395 L 432 397 L 441 404 Z
        M 328 395 L 336 403 L 345 397 Z
        M 277 414 L 278 431 L 281 437 L 287 443 L 297 448 L 304 449 L 327 458 L 359 476 L 340 455 L 330 448 L 342 443 L 344 444 L 367 475 L 389 511 L 415 470 L 435 444 L 437 443 L 448 448 L 439 454 L 421 475 L 431 468 L 468 451 L 487 446 L 497 438 L 502 427 L 502 415 L 497 404 L 491 398 L 478 393 L 467 394 L 458 398 L 450 406 L 441 423 L 427 435 L 415 424 L 412 418 L 413 412 L 418 408 L 422 408 L 426 412 L 426 418 L 428 420 L 433 417 L 436 410 L 435 406 L 431 400 L 424 397 L 418 397 L 410 400 L 403 409 L 392 398 L 387 398 L 376 410 L 373 405 L 364 398 L 354 397 L 345 402 L 342 409 L 345 417 L 350 420 L 352 418 L 351 412 L 355 408 L 360 408 L 366 416 L 363 425 L 352 436 L 335 420 L 328 406 L 320 398 L 312 394 L 301 393 L 289 397 L 281 405 Z
        M 450 429 L 455 438 L 454 440 L 444 436 Z
        M 329 429 L 335 436 L 324 441 L 323 439 L 327 430 Z
        M 390 415 L 414 442 L 416 447 L 389 485 L 362 445 Z
        M 389 431 L 377 445 L 377 447 L 390 464 L 402 446 Z
        M 471 407 L 482 409 L 488 416 L 488 425 L 486 429 L 477 435 L 468 433 L 463 427 L 463 421 L 460 420 L 462 414 Z
        M 301 407 L 310 408 L 318 418 L 318 420 L 315 421 L 315 428 L 310 433 L 305 435 L 297 433 L 292 428 L 290 423 L 290 418 L 293 412 Z
        M 577 120 L 560 125 L 548 136 L 542 149 L 541 160 L 546 177 L 556 188 L 568 194 L 585 195 L 598 190 L 610 179 L 616 164 L 616 151 L 611 138 L 603 129 L 593 123 Z
        M 199 120 L 186 123 L 177 128 L 171 134 L 164 147 L 163 164 L 169 179 L 178 188 L 190 194 L 206 195 L 220 190 L 231 180 L 237 167 L 238 154 L 233 139 L 222 127 L 209 121 Z
        M 385 0 L 376 2 L 366 7 L 356 17 L 350 29 L 348 44 L 354 63 L 366 76 L 382 83 L 396 83 L 411 77 L 423 66 L 430 51 L 431 37 L 425 20 L 413 7 L 399 1 Z"
      />

    </symbol>
  </svg>


  <div class="app" id="app">


<!-- ============ SIDEBAR ============ -->

<aside class="sidebar" id="sidebar">

    <!-- BRAND -->
    <div class="brand">
        <div>
            <div class="brand-name">
                Tutur<span class="brand-accent">In</span>
            </div>

            <small class="brand-subtitle">
                PARTUTURAN · TAROMBO · BATAK TOBA
            </small>
        </div>

        <button
            type="button"
            class="tog"
            id="closeSide"
            aria-label="Tutup sidebar"
            aria-controls="sidebar"
        >
            <i data-i="panel-left-close"></i>
        </button>
    </div>

    <!-- PERCAKAPAN BARU -->
    <button type="button" class="new-chat" id="newChat">
        <i data-i="plus-circle"></i>
        <span>Percakapan Baru</span>
    </button>

    <!-- RIWAYAT PERCAKAPAN -->
    <section class="history-section">

    <div class="history-heading">
        <div class="history-heading-title">
            <i data-i="messages-square"></i>
            <span>Riwayat Percakapan</span>
        </div>
    </div>

    @auth
        <nav class="history-list" id="historyList">
            <div class="history-empty">
                <div class="history-empty-icon">
                    <i data-i="message-circle"></i>
                </div>

                <p class="history-empty-title">
                    Belum ada percakapan
                </p>

                <p class="history-empty-description">
                    Percakapan Anda akan muncul di sini setelah mulai menggunakan TuturIn.
                </p>
            </div>
        </nav>
    @else
        <div class="history-empty">
            <div class="history-empty-icon">
                <i data-i="lock-keyhole"></i>
            </div>

            <p class="history-empty-title">
                Riwayat belum tersedia
            </p>

            <p class="history-empty-description">
                Masuk ke akun Anda untuk menyimpan dan mengakses kembali percakapan.
            </p>
        </div>
    @endauth

</section>

    <!-- ========================================================
         PROFIL PENGGUNA
    ========================================================= -->

    @guest
        <div class="upgrade guest-profile">
            <div class="ic">
                <i data-i="shield-check"></i>
            </div>

            <h4>Simpan Riwayat Anda</h4>

            <p>
                Masuk ke akun untuk menyimpan dan mengakses kembali
                riwayat percakapan Anda.
            </p>

            <button type="button" id="loginBtn">
                Masuk
            </button>
        </div>
    @endguest

    @auth
        <div class="upgrade">
            <div class="user-profile">
                <div class="profile-avatar" aria-hidden="true">
                    {{ mb_strtoupper(mb_substr(auth()->user()->name, 0, 1)) }}
                </div>

                <div class="profile-info">
                    <span class="profile-name" title="{{ auth()->user()->name }}">
                        {{ auth()->user()->name }}
                    </span>

                    <span class="profile-email" title="{{ auth()->user()->email }}">
                        {{ auth()->user()->email }}
                    </span>
                </div>
            </div>

            <form action="{{ route('logout') }}" method="POST" class="profile-logout-form">
                @csrf

                <button type="submit" class="profile-logout">
                    <i data-i="log-out"></i>
                    <span>Keluar dari akun</span>
                </button>
            </form>
        </div>
    @endauth

</aside>

    <div class="overlay" id="overlay"></div>


    <!-- ============ MAIN ============ -->

    <main class="main">

      <header class="topbar">
        <button
          type="button"
          class="burger"
          id="openSide"
          aria-label="Buka sidebar"
          aria-controls="sidebar"
          aria-expanded="true"
        >
          <i data-i="panel-left-close"></i>
        </button>

        <div class="model">
          <button
            type="button"
            class="pill"
            id="modelBtn"
            aria-haspopup="true"
            aria-expanded="false"
            aria-controls="modelMenu"
          >
            <span id="modelName">TuturIn Graph v1.0</span>
            <i data-i="chev"></i>
          </button>

          <div class="menu" id="modelMenu">
            <button
              type="button"
              class="on"
              data-m="TuturIn Graph v1.0"
            >
              TuturIn Graph v1.0
              <small>Inferensi Knowledge Graph</small>
            </button>

            <button type="button" data-m="TuturIn Cepat">
              TuturIn Cepat
              <small>Jawaban ringkas</small>
            </button>

            <button type="button" data-m="TuturIn Tarombo">
              TuturIn Tarombo
              <small>Fokus silsilah marga</small>
            </button>
          </div>
        </div>

        <div class="spacer"></div>

        <button
          type="button"
          class="pill hide-m"
          data-toast="Panel konfigurasi (dummy)"
        >
          <span>Konfigurasi</span>
          <i data-i="gear"></i>
        </button>

        <button
          type="button"
          class="pill hide-m"
          data-toast="Percakapan diekspor (dummy)"
        >
          <span>Ekspor</span>
          <i data-i="upload"></i>
        </button>
      </header>


      <!-- ============ STAGE ============ -->

      <section class="stage" id="stage">

        <div class="welcome">
          <div class="welcome-logo">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 780 793"
              aria-label="Logo TuturIn"
              role="img"
            >
              <use href="#tuturin-logo" />
            </svg>
          </div>

          <h1>
            Siap menelusuri
            <em>partuturan</em>
            Batak Toba hari ini?
          </h1>

          <p>
            Tanyakan hubungan kekerabatan, sebutan tutur,
            atau struktur tarombo. Saya bantu jelaskan.
          </p>
        </div>

        <div class="messages" id="messages">
          <div class="thread" id="thread"></div>
        </div>


        <!-- ============ COMPOSER ============ -->

        <div class="dock">

          <div class="chips">
            <button
              type="button"
              class="chip"
              data-p="Siapa sebutan untuk saudara laki-laki dari ibu saya?"
            >
              <i data-i="search"></i>
              Cari Hubungan
            </button>

            <button
              type="button"
              class="chip"
              data-p="Jelaskan struktur tarombo marga Simatupang."
            >
              <i data-i="tree"></i>
              Jelajahi Tarombo
            </button>

            <button
              type="button"
              class="chip"
              data-p="Apa itu Dalihan Na Tolu dan hubungannya dengan partuturan?"
            >
              <i data-i="bulb"></i>
              Pelajari Budaya
            </button>
          </div>


          <div class="composer">
            <div class="field">
              <i data-i="spark"></i>

              <textarea
                id="input"
                rows="1"
                placeholder="Tanyakan apa saja, contoh: Anak ni Boru, Tulang, atau marga tertentu…"
                aria-label="Pesan"
              ></textarea>
            </div>

            <div class="tools">
              <button
                type="button"
                class="tool"
                data-toast="Lampirkan file (dummy)"
              >
                <i data-i="clip"></i>
                Lampirkan
              </button>

              <button
                type="button"
                class="tool"
                data-toast="Pengaturan (dummy)"
              >
                <i data-i="sliders"></i>
                Pengaturan
              </button>

              <button
                type="button"
                class="tool"
                data-toast="Opsi lainnya (dummy)"
              >
                <i data-i="grid"></i>
                Opsi
              </button>

              <div class="spacer"></div>

              <button
                type="button"
                class="round mic"
                id="mic"
                aria-label="Input suara"
              >
                <i data-i="mic"></i>
              </button>

              <button
                type="button"
                class="round send"
                id="send"
                aria-label="Kirim"
                disabled
              >
                <i data-i="arrow"></i>
              </button>
            </div>
          </div>


          <!-- Kartu fitur -->

          <div class="cards">
            <button
              type="button"
              class="card"
              data-p="Bagaimana hubungan antara saya dan anak dari paman (tulang) saya?"
            >
              <div class="row">
                <div class="ic">
                  <i data-i="tree"></i>
                </div>

                <span class="tag">Cari Hubungan</span>
              </div>

              <b>Pencari Hubungan</b>

              <p>
                Temukan hubungan kekerabatan dengan mudah dan akurat.
              </p>
            </button>


            <button
              type="button"
              class="card"
              data-p="Tampilkan tarombo dari Si Raja Batak sampai tiga generasi."
            >
              <div class="row">
                <div class="ic">
                  <i data-i="book-open"></i>
                </div>

                <span class="tag">Lihat Tarombo</span>
              </div>

              <b>Penjelajah Tarombo</b>

              <p>
                Pelajari struktur tarombo Batak Toba secara lengkap.
              </p>
            </button>


            <button
              type="button"
              class="card"
              data-p="Jika A adalah Hula-hula B, apa sebutan B untuk A?"
            >
              <div class="row">
                <div class="ic">
                  <i data-i="bulb"></i>
                </div>

                <span class="tag">Inferensi</span>
              </div>

              <b>Inferensi Cerdas</b>

              <p>
                Dapatkan jawaban lebih dalam dengan Knowledge Graph.
              </p>
            </button>
          </div>

          <div class="foot">
            TuturIn dapat keliru. Periksa kembali dengan tetua adat atau keluarga.
          </div>

        </div>
      </section>
    </main>
  </div>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>


  <!-- ============================================================
       JAVASCRIPT
  ============================================================ -->
@endsection


@push('scripts')
<script>
/* ============================================================
       1. DATA IKON
============================================================ */

const P = {
    'panel-left-close':
        '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16M15 9l-3 3 3 3"/>',

    'plus-circle':
        '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',

    'message-circle':
  '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',

'messages-square':
  '<path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5H4l1.5-4A8.5 8.5 0 1 1 21 11.5z"/><path d="M8 10h8M8 14h5"/>',

'lock-keyhole':
  '<rect x="3" y="11" width="18" height="10" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/><circle cx="12" cy="16" r="1"/><path d="M12 17v1"/>',

  archive:
        '<rect x="3" y="4" width="18" height="5" rx="1.5"/><path d="M5 9v10h14V9M10 13h4"/>',

    library:
        '<path d="M4 4v16M9 4v16M14 6v14M19 4v16"/>',

    'book-open':
        '<path d="M3 5.5C5.5 4 9 4 12 6c3-2 6.5-2 9-.5V19c-2.5-1.5-6-1.5-9 .5-3-2-6.5-2-9-.5z"/><path d="M12 6v13.5"/>',

    network:
        '<rect x="9" y="3" width="6" height="5" rx="1"/><rect x="3" y="16" width="6" height="5" rx="1"/><rect x="15" y="16" width="6" height="5" rx="1"/><path d="M12 8v4M6 16v-4h12v4"/>',

    'users-round':
        '<path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M10 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM20 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',

    'git-branch':
        '<circle cx="6" cy="3" r="2"/><circle cx="6" cy="21" r="2"/><circle cx="18" cy="6" r="2"/><path d="M6 5v14M18 8a6 6 0 0 1-6 6H6"/>',

    'graduation-cap':
        '<path d="M2 10l10-5 10 5-10 5-10-5zM6 12v5c3.5 2.5 8.5 2.5 12 0v-5M22 10v6"/>',

    'shield-check':
        '<path d="M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',

    chev:
        '<path d="M6 9l6 6 6-6"/>',

    gear:
        '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',

    upload:
        '<path d="M12 15V4M8 8l4-4 4 4M5 14v5h14v-5"/>',

    'log-out':
        '<path d="M10 17l5-5-5-5M15 12H3M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6"/>',

    search:
        '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',

    tree:
        '<circle cx="12" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="19" r="2"/><path d="M12 7v4M6 17v-3h12v3"/>',

    bulb:
        '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',

    spark:
        '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',

    clip:
        '<path d="M20 11.5l-8.5 8.5a5 5 0 0 1-7-7L13 4.5a3.5 3.5 0 0 1 5 5L9.5 18a2 2 0 0 1-3-3L14 7.5"/>',

    sliders:
        '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',

    grid:
        '<rect x="4" y="4" width="6" height="6" rx="1.5"/><rect x="14" y="4" width="6" height="6" rx="1.5"/><rect x="4" y="14" width="6" height="6" rx="1.5"/><rect x="14" y="14" width="6" height="6" rx="1.5"/>',

    mic:
        '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',

    arrow:
        '<path d="M12 19V5M6 11l6-6 6 6"/>'
};


/* ============================================================
   2. INISIALISASI IKON
============================================================ */

function renderIcons(root = document) {
    root.querySelectorAll('i[data-i]').forEach(element => {
        const iconName = element.dataset.i;
        const iconContent = P[iconName];

        if (!iconContent) {
            console.warn(`Ikon "${iconName}" tidak ditemukan.`);
            return;
        }

        const svg = document.createElementNS(
            'http://www.w3.org/2000/svg',
            'svg'
        );

        svg.setAttribute('class', 'i');
        svg.setAttribute('viewBox', '0 0 24 24');
        svg.setAttribute('aria-hidden', 'true');

        svg.innerHTML = iconContent;

        element.replaceWith(svg);
    });
}

renderIcons();


/* ============================================================
   3. HELPER DAN REFERENSI ELEMENT
============================================================ */

const $ = selector => document.querySelector(selector);

const app = $('#app');
const stage = $('#stage');
const input = $('#input');
const sendBtn = $('#send');
const thread = $('#thread');
const box = $('#messages');
const toastElement = $('#toast');

const isMobile = () =>
    window.matchMedia('(max-width: 860px)').matches;

function toast(message) {
    toastElement.textContent = message;
    toastElement.classList.add('show');

    clearTimeout(toastElement._h);

    toastElement._h = setTimeout(() => {
        toastElement.classList.remove('show');
    }, 1800);
}


/* ============================================================
   4. SIDEBAR TOGGLE
============================================================ */

const closeSide = $('#closeSide');
const openSide = $('#openSide');
const overlay = $('#overlay');

function updateSidebar() {
    const isOpen = isMobile()
        ? app.classList.contains('open')
        : !app.classList.contains('collapsed');

    openSide.setAttribute('aria-expanded', String(isOpen));
}

closeSide.addEventListener('click', () => {
    if (isMobile()) {
        app.classList.remove('open');
    } else {
        app.classList.add('collapsed');
    }

    updateSidebar();
});

openSide.addEventListener('click', () => {
    if (isMobile()) {
        app.classList.add('open');
    } else {
        app.classList.remove('collapsed');
    }

    updateSidebar();
});

overlay.addEventListener('click', () => {
    app.classList.remove('open');
    updateSidebar();
});

window.addEventListener('resize', () => {
    app.classList.remove('open');
    updateSidebar();
});

updateSidebar();


/* ============================================================
   5. DROPDOWN MODEL
============================================================ */

const menu = $('#modelMenu');
const modelBtn = $('#modelBtn');
const modelName = $('#modelName');
const modelButtons = menu.querySelectorAll('button');

function closeModelMenu() {
    menu.classList.remove('open');
    modelBtn.setAttribute('aria-expanded', 'false');
}

modelBtn.addEventListener('click', event => {
    event.stopPropagation();

    const isOpen = menu.classList.toggle('open');

    modelBtn.setAttribute('aria-expanded', String(isOpen));
});

modelButtons.forEach(button => {
    button.addEventListener('click', () => {
        modelButtons.forEach(item => {
            item.classList.remove('on');
        });

        button.classList.add('on');
        modelName.textContent = button.dataset.m;

        closeModelMenu();
    });
});

document.addEventListener('click', event => {
    if (
        !menu.contains(event.target) &&
        !modelBtn.contains(event.target)
    ) {
        closeModelMenu();
    }
});

document.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
        closeModelMenu();

        app.classList.remove('open');
        updateSidebar();
    }
});


/* ============================================================
   6. INPUT DAN VALIDASI PESAN
============================================================ */

function fit() {
    input.style.height = 'auto';

    input.style.height =
        Math.min(input.scrollHeight, 160) + 'px';

    sendBtn.disabled = !input.value.trim();
}

input.addEventListener('input', fit);

input.addEventListener('keydown', event => {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        send();
    }
});

sendBtn.addEventListener('click', send);


/* ============================================================
   7. PERTANYAAN OTOMATIS DAN TOMBOL TOAST
============================================================ */

document.querySelectorAll('[data-p]').forEach(element => {
    element.addEventListener('click', () => {
        input.value = element.dataset.p;

        fit();
        send();
    });
});

document.querySelectorAll('[data-toast]').forEach(element => {
    element.addEventListener('click', () => {
        toast(element.dataset.toast);
    });
});

const loginBtn = $('#loginBtn');

if (loginBtn) {
    loginBtn.addEventListener('click', () => {
        window.location.href = @json(route('login'));
    });
}

$('#mic').addEventListener('click', function () {
    this.classList.toggle('rec');

    toast(
        this.classList.contains('rec')
            ? 'Mendengarkan… (dummy)'
            : 'Perekaman dihentikan'
    );
});


/* ============================================================
   8. CHAT DUMMY
============================================================ */

function esc(value) {
    return value.replace(/[&<>]/g, character => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;'
    })[character]);
}

function add(role, html) {
    const element = document.createElement('div');

    element.className = `msg ${role}`;

    element.innerHTML = `
        <div class="av">
            ${
                role === 'bot'
                    ? `
                        <svg
                            xmlns="http://www.w3.org/2000/svg"
                            viewBox="0 0 780 793"
                            aria-hidden="true"
                        >
                            <use href="#tuturin-logo" />
                        </svg>
                    `
                    : 'A'
            }
        </div>

        <div class="bubble">${html}</div>
    `;

    thread.appendChild(element);
    box.scrollTop = box.scrollHeight;

    return element;
}


/* ============================================================
   9. DATABASE DUMMY CHATBOT
   Mengatur pertanyaan dan jawaban chatbot TuturIn.
============================================================ */

const dummyData = [

    /* ------------------------------------------------------------
       DUMMY 1: TAMBUNAN DAN MANURUNG
    ------------------------------------------------------------ */

    {
        id: 1,

        keywords: [
            'tambunan',
            'manurung',
            'tulang'
        ],

        answer: `
            <p>
                Dalam adat Batak Toba, sebutan <strong>Tulang</strong> digunakan untuk memanggil saudara laki-laki dari ibu, baik abang maupun adik ibu. Jadi, seseorang bermarga Tambunan dapat memanggil orang bermarga Manurung dengan sebutan Tulang apabila orang Manurung tersebut merupakan saudara laki-laki dari ibunya.
            </p>

            <p>
                Panggilan ini bukan ditentukan hanya berdasarkan perbedaan atau kesamaan marga, tetapi berdasarkan hubungan kekerabatan dalam keluarga.
            </p>

            <p><strong>Contohnya:</strong></p>

            <ul>
                <li>Ibu seseorang bermarga Tambunan.</li>
                <li>Saudara laki-laki dari ibunya bermarga Manurung.</li>
                <li>Maka, orang tersebut memanggil saudara laki-laki ibunya dengan sebutan Tulang.</li>
            </ul>

            <p>
                <strong>Intinya:</strong> Sebutan Tulang ditentukan berdasarkan hubungan saudara laki-laki dari pihak ibu, bukan semata-mata berdasarkan marganya.
            </p>
        `
    },


    /* ------------------------------------------------------------
       DUMMY 2: DALIHAN NA TOLU
    ------------------------------------------------------------ */

    {
        id: 2,

        keywords: [
            'hula-hula',
            'boru',
            'dongan tubu',
            'dalihan na tolu'
        ],

        answer: `
            <p>Ketiga istilah tersebut merupakan bagian penting dalam konsep <strong>Dalihan Na Tolu</strong>, yaitu sistem kekerabatan yang menjadi dasar hubungan sosial dan adat masyarakat Batak Toba.</p>

            <ul>
                <li><strong>Hula-hula:</strong> Keluarga dari pihak istri, khususnya pihak laki-laki dari keluarga asal istri. Dalam adat Batak Toba, hula-hula dihormati karena dianggap sebagai sumber berkat bagi pihak boru.</li>

                <li><strong>Boru:</strong> Pihak keluarga yang menerima perempuan untuk dijadikan istri. Dalam hubungan adat, pihak boru memiliki tanggung jawab membantu dan melayani hula-hula dalam pelaksanaan kegiatan adat.</li>

                <li><strong>Dongan Tubu:</strong> Orang-orang yang memiliki hubungan satu marga atau satu garis keturunan. Mereka berkedudukan sebagai saudara dan harus saling menghormati serta menjaga hubungan kekeluargaan.</li>
            </ul>

            <p><strong>Contohnya:</strong> Ketika sebuah keluarga Manurung menikahkan anak laki-lakinya dengan perempuan bermarga Sihombing:</p>

            <ul>
                <li>Keluarga Sihombing menjadi pihak Hula-hula.</li>
                <li>Keluarga Manurung menjadi pihak Boru.</li>
                <li>Sesama keluarga yang memiliki hubungan semarga Manurung menjadi Dongan Tubu.</li>
            </ul>

            <p><strong>Intinya:</strong> Dalihan Na Tolu mengatur bagaimana seseorang harus bersikap dan menjalankan tanggung jawab terhadap pihak keluarga lainnya dalam kehidupan adat Batak Toba.</p>
        `
    },


    /* ------------------------------------------------------------
       DUMMY 3: PARTUTURAN DAN MARGA
    ------------------------------------------------------------ */

    {
        id: 3,

        keywords: [
            'partuturan',
            'marga',
            'panggilan kekerabatan'
        ],

        answer: `
            <p>Menentukan partuturan seseorang tidak cukup hanya dengan mengetahui marganya. Kita juga perlu mengetahui hubungan keluarga antara kedua orang tersebut, misalnya melalui ayah, ibu, kakek, nenek, atau hubungan perkawinan.</p>

            <p>Hal ini karena satu marga bisa memiliki hubungan partuturan yang berbeda tergantung dari posisi hubungan keluarganya.</p>

            <p><strong>Contohnya:</strong></p>

            <ul>
                <li><strong>Tulang:</strong> Saudara laki-laki dari ibu.</li>
                <li><strong>Namboru:</strong> Saudara perempuan dari ayah.</li>
                <li><strong>Amang Uda:</strong> Adik laki-laki dari ayah.</li>
                <li><strong>Amang Tua:</strong> Abang laki-laki dari ayah.</li>
                <li><strong>Bere:</strong> Anak dari saudara perempuan.</li>
                <li><strong>Ito:</strong> Sebutan untuk saudara laki-laki atau perempuan, dengan penggunaan yang bergantung pada jenis kelamin dan hubungan kekerabatan.</li>
            </ul>

            <p>Misalnya, seseorang bermarga Manurung belum tentu menjadi Tulang bagi semua orang bermarga Tambunan. Hubungan Tulang baru dapat ditentukan apabila orang Manurung tersebut merupakan saudara laki-laki dari ibu orang Tambunan yang dimaksud.</p>

            <p><strong>Intinya:</strong> Untuk menentukan partuturan secara tepat, kita harus memahami hubungan silsilah keluarga, jenis kelamin, dan posisi kekerabatan, bukan hanya melihat kesamaan atau perbedaan marga.</p>
        `
    }

];


/* ============================================================
   10. PENCARIAN JAWABAN DUMMY
   Mencocokkan pertanyaan pengguna dengan database dummy.
============================================================ */

function cariJawabanDummy(question) {

    const normalizedQuestion = question.toLowerCase();

    let bestMatch = null;
    let highestScore = 0;

    dummyData.forEach(item => {

        const score = item.keywords.filter(keyword =>
            normalizedQuestion.includes(keyword)
        ).length;

        if (score > highestScore) {
            highestScore = score;
            bestMatch = item;
        }

    });

    // Minimal harus cocok dengan dua kata kunci.
    if (highestScore < 2) {
        return null;
    }

    return bestMatch;
}


/* ============================================================
   11. FUNGSI KIRIM PESAN DAN RIWAYAT PERCAKAPAN
============================================================ */

// Status login pengguna.
const isAuthenticated = @json(auth()->check());

// Penanda bahwa pengguna baru saja berhasil login.
const startNewChat = @json(session('start_new_chat', false));

// Alamat route penyimpanan riwayat.
const chatHistoryUrl = @json(route('chat.history.store'));

// Alamat route untuk mengambil riwayat percakapan.
const chatHistoryIndexUrl = @json(route('chat.history.index'));

// Elemen daftar riwayat pada sidebar.
const historyList = document.getElementById('historyList');

// Token keamanan Laravel.
const csrfToken = @json(csrf_token());

// ID sesi Laravel untuk membedakan setiap sesi login.
const activeConversationStorageKey =
    'tuturin_active_conversation_' + @json(session()->getId());

// ID percakapan yang sedang aktif.
let conversationId = null;

// Menyimpan seluruh timeout jawaban yang masih berjalan.
const typingTimeouts = new Set();

// Menyimpan data riwayat percakapan yang berhasil diambil.
let cachedConversations = [];


// Menghentikan seluruh proses animasi mengetik yang masih berjalan.
function clearTypingTimeouts() {
    typingTimeouts.forEach(timeoutId => {
        clearTimeout(timeoutId);
    });

    typingTimeouts.clear();
}


// Menampilkan isi percakapan yang dipilih.
function openConversation(conversation) {

    if (!conversation) return;

    // Hentikan animasi mengetik sebelumnya.
    clearTypingTimeouts();

    // Atur ID percakapan yang sedang aktif.
    conversationId = conversation.id;

    // Simpan ID percakapan terakhir.
    if (isAuthenticated) {
        sessionStorage.setItem(
    activeConversationStorageKey,
    String(conversation.id)
);
    }

    // Bersihkan pesan yang sedang ditampilkan.
    thread.innerHTML = '';

    // Tampilkan area percakapan.
    app.classList.add('has-chat');
    stage.classList.add('has-chat');
    box.classList.add('show');

    // Tampilkan seluruh pesan dari database.
    conversation.messages.forEach(message => {

        if (message.role === 'user') {
            add('user', esc(message.content));
        }

        if (message.role === 'assistant') {
            add('bot', message.content);
        }

    });

    // Gulir ke pesan paling bawah.
    box.scrollTop = box.scrollHeight;

    // Tutup sidebar pada tampilan mobile.
    if (isMobile()) {
        app.classList.remove('open');
        updateSidebar();
    }
}


// Mengambil dan menampilkan riwayat percakapan.
async function loadChatHistory(restoreConversation = true) {

    // Riwayat hanya tersedia untuk pengguna yang sudah login.
    if (!isAuthenticated || !historyList) return;

    try {

        const response = await fetch(chatHistoryIndexUrl, {
            method: 'GET',

            headers: {
                'Accept': 'application/json'
            }
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error('Gagal mengambil riwayat percakapan.');
        }

        // Simpan data percakapan yang diterima dari server.
        cachedConversations = result.conversations || [];

        // Jika belum ada riwayat.
        if (cachedConversations.length === 0) {

            historyList.innerHTML = `
                <div class="history-empty">
                    <div class="history-empty-icon">
                        <i data-i="message-circle"></i>
                    </div>

                    <p class="history-empty-title">
                        Belum ada percakapan
                    </p>

                    <p class="history-empty-description">
                        Percakapan Anda akan muncul di sini setelah mulai menggunakan TuturIn.
                    </p>
                </div>
            `;

            renderIcons();

            return;
        }

        // Menampilkan daftar percakapan.
        historyList.innerHTML = cachedConversations.map(conversation => `
            <button
                type="button"
                class="history-item"
                data-conversation-id="${conversation.id}"
                title="${esc(conversation.title)}"
            >
                <i data-i="message-circle"></i>
                <span>${esc(conversation.title)}</span>
            </button>
        `).join('');

        renderIcons();

        // Jangan memulihkan percakapan jika hanya memperbarui sidebar.
        if (!restoreConversation) {
            return;
        }

        // Ambil ID percakapan terakhir yang tersimpan.
const lastConversationId = sessionStorage.getItem(
    activeConversationStorageKey
);

// Jika pengguna sedang berada di percakapan baru,
// jangan membuka percakapan lama.
if (lastConversationId === 'new') {
    return;
}

// Cari percakapan berdasarkan ID yang tersimpan.
const lastConversation = cachedConversations.find(conversation =>
    String(conversation.id) === lastConversationId
);

// Buka hanya percakapan yang sebelumnya sedang dipilih.
// Jika ID tidak ditemukan, biarkan halaman tetap kosong.
if (lastConversation) {
    openConversation(lastConversation);
}

    } catch (error) {

        console.error('Gagal memuat riwayat percakapan:', error);

    }
}


// Membuka percakapan ketika judul riwayat diklik.
if (historyList) {

    historyList.addEventListener('click', event => {

        const historyItem = event.target.closest('.history-item');

        if (!historyItem) return;

        const selectedConversationId =
            historyItem.dataset.conversationId;

        // Cari percakapan yang dipilih.
        const selectedConversation = cachedConversations.find(
            conversation =>
                String(conversation.id) === selectedConversationId
        );

        // Tampilkan percakapan yang dipilih.
        if (selectedConversation) {
            openConversation(selectedConversation);
        }

    });

}


// Fungsi kirim pesan.
function send() {

    // Ambil pertanyaan sebelum input dikosongkan.
    const message = input.value.trim();

    // Validasi pesan kosong.
    if (!message) {
        return;
    }

    // Simpan pertanyaan untuk pencarian jawaban dummy.
    const question = message.toLowerCase();

    // Tampilkan tampilan percakapan.
    app.classList.add('has-chat');
    stage.classList.add('has-chat');
    box.classList.add('show');

    // Tampilkan pesan pengguna.
    add('user', esc(message));

    // Kosongkan input.
    input.value = '';
    fit();

    // Tampilkan animasi mengetik.
    const typing = add(
        'bot',
        '<span class="dots"><i></i><i></i><i></i></span>'
    );

    // Jalankan proses pencarian jawaban.
    const timeoutId = setTimeout(async () => {

        typingTimeouts.delete(timeoutId);

        // Pastikan elemen pesan masih tersedia.
        if (!typing.isConnected) {
            return;
        }

        const bubble = typing.querySelector('.bubble');

        if (!bubble) {
            return;
        }

        // Cari jawaban dari database dummy.
        const matched = cariJawabanDummy(question);

        // Tentukan jawaban chatbot.
        const reply = matched
            ? matched.answer
            : `
                <p>Maaf, saat ini saya belum memiliki pengetahuan untuk pertanyaan tersebut.</p>
                <p>Silakan coba pertanyaan lain seputar Partuturan dan adat Batak Toba.</p>
            `;

        // Tampilkan jawaban chatbot.
        bubble.innerHTML = reply;

        // Gulir ke pesan terbaru.
        box.scrollTop = box.scrollHeight;

        // Simpan riwayat hanya untuk pengguna yang sudah login.
        if (isAuthenticated) {

            try {

                const response = await fetch(chatHistoryUrl, {
                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'X-CSRF-TOKEN': csrfToken
                    },

                    body: JSON.stringify({
                        conversation_id: conversationId,
                        message: message,
                        reply: reply
                    })
                });

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.message || 'Gagal menyimpan percakapan.'
                    );
                }

                // Gunakan ID percakapan untuk pesan berikutnya.
                conversationId = result.conversation_id;

                // Simpan ID percakapan terakhir.
                sessionStorage.setItem(
    activeConversationStorageKey,
    String(conversationId)
);

                // Perbarui daftar riwayat tanpa membuka ulang percakapan.
                await loadChatHistory(false);

            } catch (error) {

                console.error('Gagal menyimpan riwayat:', error);

                toast('Pesan tampil, tetapi riwayat gagal disimpan.');

            }
        }

    }, 1100);

    typingTimeouts.add(timeoutId);
}


/* ============================================================
   12. PERCAKAPAN BARU
============================================================ */

$('#newChat').addEventListener('click', () => {

    // Hentikan semua timeout jawaban sebelumnya.
    clearTypingTimeouts();

    // Hapus seluruh pesan.
    thread.innerHTML = '';

    // Mulai percakapan baru.
    conversationId = null;

    // Tandai bahwa pengguna sedang berada di percakapan baru.
    if (isAuthenticated) {
        sessionStorage.setItem(
            activeConversationStorageKey,
            'new'
        );
    }

    // Kembalikan tampilan awal.
    box.classList.remove('show');
    stage.classList.remove('has-chat');

    app.classList.remove('has-chat', 'open');

    // Kosongkan input.
    input.value = '';
    fit();

    // Perbarui status sidebar.
    updateSidebar();

    // Fokuskan kembali input.
    input.focus();
});

// Jika pengguna baru saja login, mulai dari percakapan baru.
if (startNewChat && isAuthenticated) {
    sessionStorage.setItem(
        activeConversationStorageKey,
        'new'
    );
}

// Memuat riwayat percakapan.
loadChatHistory();

</script>
@endpush
