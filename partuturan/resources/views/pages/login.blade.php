@extends('layouts.app')

@section('title', 'Masuk · TuturIn — Portal Budaya Batak Toba')
@section('description', 'Masuk ke TuturIn - Platform cerdas penelusuran partuturan dan tarombo silsilah Batak Toba.')
@section('theme-color', '#510d1b')

@push('fonts')
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
@endpush

@push('styles')
<style>
/* ==========================================================================
   1. DESIGN SYSTEM & CUSTOM PROPERTIES
   ========================================================================== */
:root {
    /* Brand */
    --maroon: #791b2b;
    --maroon-dark: #510d1b;
    --maroon-darker: #380812;
    --maroon-light: #9e2338;
    --maroon-soft: rgba(121, 27, 43, 0.08);

    --cream: #fbf2e9;
    --cream-dark: #f1dfd0;

    --gold: #c49b68;
    --gold-light: #d4a96a;
    --gold-soft: rgba(184, 137, 79, 0.12);

    /* Surface */
    --white: #ffffff;
    --paper: #ffffff;

    /* Netral hangat untuk form (border, kolom, tab) */
    --field-bg: #faf9f8;
    --field-border: #e8e1dc;
    --field-border-hover: #cfc3bb;
    --surface-muted: #f6f3f1;
    --line: #ebe4df;
    --line-strong: #e2d9d3;
    --icon-muted: #9d8b84;

    /* Teks */
    --ink: #292322;
    --ink-secondary: #574a46;
    --muted: #76665e;
    --border-subtle: rgba(121, 27, 43, 0.12);
    --border-hover: rgba(121, 27, 43, 0.28);

    /* Status */
    --error: #b92c2c;
    --error-bg: #fff1f0;
    --success: #1e7e45;
    --success-bg: #edf8f1;

    /* Tipografi */
    --font-serif: 'Playfair Display', Georgia, serif;
    --font-sans: 'DM Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;

    /* Bayangan */
    --shadow-sm: 0 2px 8px rgba(56, 8, 18, 0.05);
    --shadow-md: 0 10px 30px rgba(56, 8, 18, 0.08);
    --shadow-lg: 0 20px 50px rgba(56, 8, 18, 0.13);
    --shadow-glow: 0 0 24px rgba(184, 137, 79, 0.25);

    --transition-smooth: cubic-bezier(0.16, 1, 0.3, 1);
}

/* ==========================================================================
   2. RESET & BASE
   ========================================================================== */
*, *::before, *::after {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

html, body {
    min-height: 100%;
}

body {
    font-family: var(--font-sans);
    color: var(--ink);
    background-color: var(--paper);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    overflow-x: hidden;

    display: flex;
    align-items: center;
    justify-content: center;

    min-height: 100vh;
    padding: 24px 16px;
    position: relative;
}

body::before {
    content: "";
    position: fixed;
    inset: 0;
    background:
        radial-gradient(900px 550px at 0% 0%, rgba(184, 137, 79, 0.15), transparent 60%),
        radial-gradient(800px 600px at 100% 100%, rgba(121, 27, 43, 0.12), transparent 60%),
        radial-gradient(600px 400px at 50% 20%, rgba(212, 169, 106, 0.08), transparent 70%);
    z-index: -2;
    pointer-events: none;
}

body::after {
    content: "";
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(121, 27, 43, 0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(121, 27, 43, 0.02) 1px, transparent 1px);
    background-size: 32px 32px;
    z-index: -1;
    pointer-events: none;
    opacity: 0.8;
}

a {
    color: inherit;
    text-decoration: none;
    transition: color 0.2s ease;
}

button, input {
    font: inherit;
}

:focus-visible {
    outline: 2px solid var(--maroon);
    outline-offset: 3px;
}

/* ==========================================================================
   3. MAIN AUTH CONTAINER
   ========================================================================== */
.auth-container {
    width: 100%;
    max-width: 1080px;

    min-height: min(640px, calc(100vh - 48px));
    max-height: none;

    background: var(--white);
    border-radius: 24px;
    border: 1px solid var(--border-subtle);

    box-shadow:
        var(--shadow-lg),
        0 0 0 1px rgba(255, 255, 255, 0.8) inset;

    display: grid;
    grid-template-columns: 1fr 1fr;

    overflow: hidden;
    position: relative;
    z-index: 1;

    animation: authEntrance 0.7s var(--transition-smooth) both;
}

@keyframes authEntrance {
    from {
        opacity: 0;
        transform: translateY(18px) scale(0.985);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

/* ==========================================================================
   4. LEFT EXPERIENCE PANE
   ========================================================================== */
.auth-showcase {
    position: relative;
    isolation: isolate;

    background: var(--maroon-dark);
    color: var(--white);

    padding: 34px 36px;

    display: flex;
    flex-direction: column;
    justify-content: space-between;

    overflow: hidden;
}

.auth-showcase-bg {
    position: absolute;
    inset: 0;
    z-index: 0;

    background-image: url("{{ asset('images/Rumah Adat di Tepi Danau Saat Senja.png') }}");
    background-size: cover;
    background-position: 55% center;
    background-repeat: no-repeat;

    filter: brightness(0.88) contrast(1.08) saturate(1.12);

    transform: scale(1);
    transition: transform 1.2s ease;
}

.auth-container:hover .auth-showcase-bg {
    transform: scale(1.045);
}

/* Overlay agar tulisan tetap terbaca */
.auth-showcase::before {
    content: "";
    position: absolute;
    inset: 0;
    z-index: 1;
    pointer-events: none;

    background:
        linear-gradient(
            90deg,
            rgba(56, 8, 18, 0.88) 0%,
            rgba(81, 13, 27, 0.78) 34%,
            rgba(81, 13, 27, 0.52) 62%,
            rgba(56, 8, 18, 0.20) 100%
        ),
        linear-gradient(
            180deg,
            rgba(56, 8, 18, 0.20) 0%,
            rgba(56, 8, 18, 0.02) 45%,
            rgba(56, 8, 18, 0.48) 100%
        );
}

.auth-showcase::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;

    background: linear-gradient(
        90deg,
        var(--gold),
        var(--gold-light),
        var(--maroon-light),
        var(--gold)
    );

    background-size: 200% 100%;
    z-index: 3;

    animation: goldFlow 8s linear infinite;
}

@keyframes goldFlow {
    0% {
        background-position: 0% 50%;
    }
    100% {
        background-position: 200% 50%;
    }
}

.showcase-content {
    position: relative;
    z-index: 2;

    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: space-between;
}

/* ==========================================================================
   5. SHOWCASE TOP BAR
   ========================================================================== */
.showcase-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
}

.showcase-brand {
    display: inline-flex;
    align-items: center;
    gap: 12px;
}

.showcase-logo-wrap {
    width: 44px;
    height: 44px;
    flex-shrink: 0;

    border-radius: 12px;
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(8px);

    border: 1px solid rgba(212, 169, 106, 0.35);

    display: flex;
    align-items: center;
    justify-content: center;

    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
}

.showcase-logo-wrap svg {
    width: 29px;
    height: 29px;
    display: block;
    overflow: visible;
}

.showcase-brand-text {
    display: flex;
    flex-direction: column;
}

.showcase-brand-name {
    font-family: var(--font-serif);
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.3px;
    color: #fff;
    line-height: 1.1;
}

.showcase-brand-name span {
    color: var(--gold-light);
}

.showcase-brand-tag {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: rgba(255, 255, 255, 0.72);
    font-weight: 600;
}

/* ==========================================================================
   6. SHOWCASE MIDDLE CONTENT
   ========================================================================== */
.showcase-middle {
    margin: 30px 0 26px;
}

.showcase-tagline {
    display: inline-block;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: var(--paper);
    font-weight: 700;
    margin-bottom: 12px;
}

.showcase-quote {
    font-family: var(--font-serif);
    font-size: 26px;
    line-height: 1.32;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 14px;
    letter-spacing: -0.5px;
}

.showcase-quote em {
    font-style: italic;
    color: var(--gold-light);
    font-family: var(--font-serif);
}

.showcase-desc {
    font-size: 13px;
    line-height: 1.65;
    color: rgba(255, 245, 238, 0.82);
    max-width: 420px;
}

/* ==========================================================================
   7. DALIHAN NA TOLU CARDS
   ========================================================================== */
.philosophy-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 9px;
    margin-top: 20px;
}

.philosophy-card {
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(12px);

    padding: 10px 11px;
    border-radius: 12px;

    transition: all 0.25s ease;
}

.philosophy-card:hover {
    background: rgba(255, 255, 255, 0.12);
    border-color: rgba(212, 169, 106, 0.5);
    transform: translateY(-2px);
}

.philosophy-pill-num {
    font-size: 8.5px;
    text-transform: uppercase;
    letter-spacing: 1.3px;
    color: var(--gold-light);
    font-weight: 700;
    display: block;
    margin-bottom: 3px;
}

.philosophy-card h4 {
    font-size: 12px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 2px;
}

.philosophy-card p {
    font-size: 10px;
    color: rgba(255, 255, 255, 0.7);
    line-height: 1.35;
}

/* ==========================================================================
   8. SHOWCASE BOTTOM STATS
   ========================================================================== */
.showcase-bottom {
    padding-top: 17px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);

    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.meta-stat {
    display: flex;
    align-items: center;
    gap: 9px;
}

.stat-icon {
    width: 32px;
    height: 32px;
    border-radius: 50%;

    background: rgba(184, 137, 79, 0.2);
    border: 1px solid rgba(212, 169, 106, 0.3);

    display: grid;
    place-items: center;

    color: var(--gold-light);
    flex-shrink: 0;
}

.stat-text {
    display: flex;
    flex-direction: column;
}

.stat-number {
    font-size: 12px;
    font-weight: 700;
    color: #fff;
    letter-spacing: -0.2px;
}

.stat-label {
    font-size: 10px;
    color: rgba(255, 255, 255, 0.65);
}

/* ==========================================================================
   9. RIGHT AUTH PANEL
   ========================================================================== */
.auth-panel {
    padding: 40px 48px;

    display: flex;
    flex-direction: column;
    justify-content: center;

    background: var(--white);
    position: relative;
    gap: 28px;
}

/* Form berada di tengah vertikal, footer tetap menempel di bawah */
.auth-panel > div:first-child {
    margin: auto 0;
}

/* ==========================================================================
   10. AUTH HEADER
   ========================================================================== */
.auth-header {
    margin-bottom: 18px;
}

.auth-header h1 {
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    font-size: 30px;
    font-weight: 650;
    color: var(--maroon-dark);
    letter-spacing: -0.8px;
    line-height: 1.2;
    margin-bottom: 7px;
}

.auth-header p {
    font-size: 14px;
    color: var(--muted);
    line-height: 1.5;
}

/* ==========================================================================
   11. AUTH TABS
   ========================================================================== */
.auth-tabs {
    display: grid;
    grid-template-columns: 1fr 1fr;

    background: var(--surface-muted);
    padding: 4px;
    border-radius: 12px;
    border: 1px solid var(--line);

    margin-bottom: 18px;
    position: relative;
}

.tab-btn {
    background: transparent;
    border: 0;

    padding: 9px 14px;

    font-size: 13px;
    font-weight: 600;
    color: var(--muted);

    border-radius: 9px;
    cursor: pointer;

    transition: all 0.2s ease;

    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
}

.tab-btn:hover {
    color: var(--ink);
}

.tab-btn.active {
    background: var(--white);
    color: var(--maroon-dark);
    font-weight: 700;
    box-shadow: 0 2px 10px rgba(56, 8, 18, 0.08);
}

/* ==========================================================================
   12. ALERT FEEDBACK
   ========================================================================== */
.alert-box {
    display: none;
    align-items: flex-start;
    gap: 12px;

    padding: 11px 14px;
    border-radius: 11px;

    font-size: 12.5px;
    line-height: 1.45;

    margin-bottom: 15px;
    animation: slideDown 0.3s var(--transition-smooth);
}

@keyframes slideDown {
    from {
        opacity: 0;
        transform: translateY(-8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.alert-box.error {
    background: var(--error-bg);
    border: 1px solid rgba(185, 44, 44, 0.25);
    color: var(--error);
}

.alert-box.success {
    background: var(--success-bg);
    border: 1px solid rgba(30, 126, 69, 0.25);
    color: var(--success);
}

.alert-box.show {
    display: flex;
}

.alert-icon {
    width: 18px;
    height: 18px;
    flex-shrink: 0;
    margin-top: 1px;
}

/* ==========================================================================
   13. FORM PANES
   ========================================================================== */
.form-pane {
    display: none;
}

.form-pane.active {
    display: block;
    animation: paneFadeIn 0.3s ease;
}

@keyframes paneFadeIn {
    from {
        opacity: 0;
        transform: translateY(6px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.form-group {
    margin-bottom: 13px;
    position: relative;
}

.form-label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 5px;
}

.form-label {
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-secondary);
    display: block;
    letter-spacing: 0.1px;
}

.form-forgot-link {
    font-size: 12.5px;
    font-weight: 600;
    color: var(--maroon);
    transition: color 0.2s;
}

.form-forgot-link:hover {
    color: var(--maroon-light);
    text-decoration: underline;
}

/* ==========================================================================
   14. INPUT FIELDS
   ========================================================================== */
.input-wrapper {
    position: relative;
    display: flex;
    align-items: center;
}

.input-icon {
    position: absolute;
    left: 13px;

    color: var(--icon-muted);
    width: 17px;
    height: 17px;

    pointer-events: none;
    transition: color 0.2s;
}

.form-input {
    width: 100%;
    height: 48px;

    padding: 0 43px 0 40px;

    border-radius: 11px;
    background: var(--field-bg);
    border: 1.5px solid var(--field-border);

    font-size: 14px;
    color: var(--ink);

    transition: all 0.2s ease;
    box-shadow: none;
}

.form-input::placeholder {
    color: #a99d96;
    font-size: 12.5px;
}

.form-input:hover {
    border-color: var(--field-border-hover);
    background: var(--white);
}

.form-input:focus {
    outline: none;
    border-color: var(--maroon);
    background: var(--white);
    box-shadow: 0 0 0 4px rgba(121, 27, 43, 0.09);
}

.input-wrapper:focus-within .input-icon {
    color: var(--maroon);
}

/* Autofill Chrome: warna mengikuti kolom, bukan biru/kuning bawaan */
.form-input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px var(--field-bg) inset;
    -webkit-text-fill-color: var(--ink);
    transition: background-color 9999s ease-in-out 0s;
}

.form-input:-webkit-autofill:hover,
.form-input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px var(--white) inset;
    -webkit-text-fill-color: var(--ink);
}

/* ==========================================================================
   15. VALIDATION
   ========================================================================== */
.form-group.has-error .form-input {
    border-color: var(--error);
    background: #fffafa;
}

.form-group.has-error .form-input:focus {
    box-shadow: 0 0 0 4px rgba(185, 44, 44, 0.1);
}

.form-group.has-error .form-label,
.form-group.has-error .input-icon {
    color: var(--error);
}

.field-feedback {
    display: none;
    font-size: 11.5px;
    color: var(--error);
    margin-top: 5px;
    font-weight: 500;
    padding-left: 2px;
}

.form-group.has-error .field-feedback {
    display: block;
    animation: slideDown 0.2s ease;
}

/* ==========================================================================
   16. PASSWORD TOGGLE
   ========================================================================== */
.btn-toggle-pass {
    position: absolute;
    right: 7px;
    top: 50%;
    transform: translateY(-50%);

    width: 32px;
    height: 32px;

    border-radius: 8px;
    border: 0;
    background: transparent;
    color: var(--icon-muted);

    display: grid;
    place-items: center;
    cursor: pointer;

    transition: all 0.2s;
}

.btn-toggle-pass:hover {
    color: var(--maroon);
    background: var(--maroon-soft);
}

.btn-toggle-pass svg {
    width: 17px;
    height: 17px;
}

/* ==========================================================================
   17. REMEMBER ME
   ========================================================================== */
.form-aux {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 15px 0 17px;
}

.checkbox-container {
    display: inline-flex;
    align-items: center;
    gap: 9px;

    font-size: 13px;
    color: var(--ink-secondary);

    cursor: pointer;
    user-select: none;
    font-weight: 500;
}

.checkbox-container input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
}

.custom-checkmark {
    width: 18px;
    height: 18px;

    border-radius: 5px;
    border: 1.5px solid var(--field-border-hover);
    background: var(--white);

    display: grid;
    place-items: center;
    flex-shrink: 0;

    transition: all 0.2s ease;
}

.custom-checkmark svg {
    width: 11px;
    height: 11px;

    stroke: #fff;
    fill: none;
    stroke-width: 3;
    stroke-linecap: round;
    stroke-linejoin: round;

    opacity: 0;
    transform: scale(0.4);

    transition: all 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.checkbox-container:hover .custom-checkmark {
    border-color: var(--maroon-light);
    box-shadow: 0 0 0 3px rgba(121, 27, 43, 0.05);
}

.checkbox-container input:checked ~ .custom-checkmark {
    background: var(--maroon);
    border-color: var(--maroon);
    box-shadow: 0 2px 8px rgba(121, 27, 43, 0.25);
}

.checkbox-container input:checked ~ .custom-checkmark svg {
    opacity: 1;
    transform: scale(1);
}

.checkbox-container input:focus-visible ~ .custom-checkmark {
    outline: 2px solid var(--maroon);
    outline-offset: 2px;
}

/* ==========================================================================
   18. SUBMIT BUTTON
   ========================================================================== */
.btn-submit {
    width: 100%;
    height: 50px;

    border-radius: 12px;
    border: 0;

    background: linear-gradient(
        145deg,
        var(--maroon) 0%,
        var(--maroon-dark) 100%
    );

    color: #ffffff;
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: 0.2px;

    cursor: pointer;

    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;

    box-shadow:
        0 7px 20px rgba(81, 13, 27, 0.24),
        0 2px 6px rgba(81, 13, 27, 0.12);

    transition: all 0.25s ease;

    position: relative;
    overflow: hidden;
}

.btn-submit::before {
    content: "";
    position: absolute;
    inset: 0;

    background: linear-gradient(
        90deg,
        transparent,
        rgba(255, 255, 255, 0.15),
        transparent
    );

    transform: translateX(-100%);
    transition: transform 0.6s ease;
}

.btn-submit:hover {
    transform: translateY(-2px);

    box-shadow:
        0 12px 26px rgba(81, 13, 27, 0.30),
        0 4px 10px rgba(81, 13, 27, 0.16);

    background: linear-gradient(
        145deg,
        var(--maroon-light) 0%,
        var(--maroon-dark) 100%
    );
}

.btn-submit:hover::before {
    transform: translateX(100%);
}

.btn-submit:active {
    transform: translateY(0);
}

.btn-submit[disabled] {
    opacity: 0.92;
    cursor: not-allowed;
    filter: grayscale(0.2);
}

/* ==========================================================================
   19. LOADING SPINNER
   ========================================================================== */
.spinner {
    display: none;

    width: 18px;
    height: 18px;

    border-radius: 50%;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: #ffffff;

    animation: spinCircle 0.7s linear infinite;
}

.btn-submit.loading .spinner {
    display: block;
}

.btn-submit.loading .btn-text {
    display: none;
}

.btn-submit.loading > svg {
    display: none;
}
@keyframes spinCircle {
    to {
        transform: rotate(360deg);
    }
}

/* ==========================================================================
   20. DIVIDER & GOOGLE BUTTON
   ========================================================================== */
.divider {
    display: flex;
    align-items: center;
    gap: 14px;

    margin: 18px 0 15px;

    color: #a4948a;
    font-size: 11.5px;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-weight: 600;
}

.divider::before,
.divider::after {
    content: "";
    flex: 1;
    height: 1px;
    background: var(--line);
}

.btn-sso {
    width: 100%;
    height: 48px;

    border-radius: 11px;
    background: var(--white);
    border: 1.5px solid var(--line-strong);

    color: var(--ink);
    font-size: 13.5px;
    font-weight: 600;

    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;

    cursor: pointer;
    transition: all 0.2s ease;
}

.btn-sso:hover {
    border-color: var(--field-border-hover);
    background: var(--field-bg);
    transform: translateY(-1px);
    box-shadow: var(--shadow-sm);
}

.btn-sso svg {
    width: 17px;
    height: 17px;
}

/* ==========================================================================
   21. PANEL FOOTER
   ========================================================================== */
.panel-footer {
    margin-top: auto;
    padding-top: 15px;

    border-top: 1px solid var(--line);

    display: flex;
    align-items: center;
    justify-content: space-between;

    font-size: 11px;
    color: var(--muted);
}

.security-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;

    color: var(--muted);
    font-weight: 500;
}

.security-badge svg {
    width: 14px;
    height: 14px;
    color: var(--gold);
}

.footer-copyright {
    color: #9c8a81;
}

/* ==========================================================================
   22. PASSWORD STRENGTH
   ========================================================================== */
.strength-bar {
    height: 4px;
    border-radius: 4px;

    background: var(--line);
    margin-top: 7px;

    overflow: hidden;
    display: flex;
    gap: 4px;
}

.strength-segment {
    flex: 1;
    height: 100%;
    background: transparent;
    transition: background 0.3s ease;
    border-radius: 2px;
}

.strength-segment.active-weak {
    background: var(--error);
}

.strength-segment.active-medium {
    background: var(--gold);
}

.strength-segment.active-strong {
    background: var(--success);
}

/* ==========================================================================
   23. RESPONSIVE - TABLET
   ========================================================================== */
@media (max-width: 960px) {
    body {
        padding: 22px 16px;
    }

    .auth-container {
        grid-template-columns: 1fr;
        max-width: 540px;
        min-height: auto;
        max-height: none;
        border-radius: 22px;
    }

    .auth-showcase {
        padding: 30px 28px;
    }

    .showcase-middle {
        margin: 28px 0 24px;
    }

    .showcase-quote {
        font-size: 23px;
    }

    .philosophy-grid {
        grid-template-columns: repeat(3, 1fr);
        gap: 8px;
    }

    .auth-panel {
        padding: 30px 32px;
    }
}

/* ==========================================================================
   24. RESPONSIVE - MOBILE
   ========================================================================== */
@media (max-width: 480px) {
    body {
        padding: 12px 10px;
        align-items: flex-start;
    }

    .auth-container {
        border-radius: 18px;
    }

    .auth-showcase {
        padding: 24px 20px;
    }

    .showcase-logo-wrap {
        width: 40px;
        height: 40px;
    }

    .showcase-logo-wrap svg {
        width: 26px;
        height: 26px;
    }

    .showcase-brand-name {
        font-size: 20px;
    }

    .showcase-brand-tag {
        font-size: 9px;
    }

    .showcase-middle {
        margin: 24px 0 22px;
    }

    .showcase-quote {
        font-size: 20px;
    }

    .showcase-desc {
        font-size: 12px;
    }

    .philosophy-grid {
        grid-template-columns: 1fr;
        gap: 7px;
    }

    .philosophy-card {
        padding: 10px 12px;
    }

    .showcase-bottom {
        align-items: flex-start;
        flex-direction: column;
        gap: 12px;
    }

    .showcase-bottom .meta-stat:last-child {
        text-align: left !important;
    }

    .auth-panel {
        padding: 25px 20px;
    }

    .auth-header h1 {
        font-size: 26px;
    }

    .auth-header p {
        font-size: 13px;
    }

    .tab-btn {
        font-size: 12px;
        padding: 9px 8px;
    }

    .form-input {
        height: 44px;
        font-size: 13px;
    }

    .panel-footer {
        flex-direction: column;
        gap: 8px;
        text-align: center;
    }

    .form-aux {
        flex-direction: column;
        align-items: flex-start;
        gap: 12px;
    }
}

/* ==========================================================================
   25. LAYAR TINGGI & LAYAR PENDEK
   ========================================================================== */

/* 25a. Layar pendek (laptop ±768px): padatkan agar tidak perlu scroll */
@media (min-width: 961px) and (max-height: 760px) {
    body { padding-top: 16px; padding-bottom: 16px; }
    .auth-container { min-height: 560px; }
    .auth-showcase { padding-top: 28px; padding-bottom: 28px; }
    .showcase-middle { margin: 22px 0 20px; }
    .showcase-quote { font-size: 24px; }
    .auth-panel { padding-top: 26px; padding-bottom: 26px; }
    .auth-header { margin-bottom: 15px; }
    .auth-tabs { margin-bottom: 15px; }
    .form-group { margin-bottom: 11px; }
    .form-aux { margin-top: 12px; margin-bottom: 14px; }
    .divider { margin-top: 15px; margin-bottom: 12px; }
    .panel-footer { margin-top: 15px; padding-top: 12px; }
}

/* 25b. Layar tinggi: hanya naikkan tinggi minimum */
@media (min-width: 961px) and (min-height: 860px) {
    .auth-container { min-height: 700px; }
}

/* ==========================================================================
   26. ACCESSIBILITY
   ========================================================================== */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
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

    <!-- ==========================================================================
         MAIN WRAPPER & SPLIT-PANE STRUCTURE
         ========================================================================== -->

    <div class="auth-container">

        <!-- ======================= LEFT HERO SHOWCASE ======================= -->

        <aside class="auth-showcase">
            <div class="auth-showcase-bg" aria-hidden="true"></div>

            <div class="showcase-content">

                <!-- Top Brand Showcase -->

                <div class="showcase-top">
                    <a href="{{ route('home') }}" class="showcase-brand" title="Menuju Beranda TuturIn">
                        <div class="showcase-logo-wrap">
                            <svg viewBox="0 0 780 793" role="img" aria-label="Logo TuturIn">
                                <use href="#tuturin-logo"/>
                            </svg>
                        </div>

                        <div class="showcase-brand-text">
                            <span class="showcase-brand-name">Tutur<span>In</span></span>
                            <span class="showcase-brand-tag">Batak Toba</span>
                        </div>
                    </a>
                </div>

                <!-- Middle Editorial / Quotes -->

                <div class="showcase-middle">
                    <span class="showcase-tagline">Tatanan Kekerabatan Leluhur</span>

                    <h2 class="showcase-quote">
                        “Partuturan <em>Tarombo</em> Batak Toba.”
                    </h2>

                    <p class="showcase-desc">
                        Akses sistem penelusuran silsilah, asisten cerdas partuturan, dan dokumentasi warisan Batak Toba dalam balutan teknologi terkini.
                    </p>
                </div>

                <!-- Bottom Meta Stats -->

                <div class="showcase-bottom">
                    <div class="meta-stat">
                        <div class="stat-icon">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                            </svg>
                        </div>

                        <div class="stat-text">
                            <span class="stat-number">Silsilah & Hubungan Kekerabatan</span>
                        </div>
                    </div>
                </div>

            </div>
        </aside>

        <!-- ======================= RIGHT AUTH PANEL ======================= -->

        <main class="auth-panel">
            <div>

                <!-- Header Greeting -->

                <header class="auth-header">
                    <h1 id="authTitle">Selamat Datang</h1>

                    <p id="authSubtitle">
                        Masuk dengan akun Anda untuk menjelajahi partuturan dan tarombo.
                    </p>
                </header>

                <!-- Navigation Tabs (Masuk vs Daftar) -->

                <div class="auth-tabs" role="tablist" aria-label="Pilihan Autentikasi">

                    <button
                        type="button"
                        class="tab-btn active"
                        id="tabLogin"
                        role="tab"
                        aria-selected="true"
                        aria-controls="paneLogin"
                    >
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3"/>
                        </svg>

                        <span>Masuk Akun</span>
                    </button>

                    <button
                        type="button"
                        class="tab-btn"
                        id="tabRegister"
                        role="tab"
                        aria-selected="false"
                        aria-controls="paneRegister"
                    >
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                            <circle cx="8.5" cy="7" r="4"/>
                            <line x1="20" y1="8" x2="20" y2="14"/>
                            <line x1="23" y1="11" x2="17" y2="11"/>
                        </svg>

                        <span>Daftar Baru</span>
                    </button>

                </div>

            <!-- Global Feedback Alert Box -->

            @php
                $alertType = session('success') ? 'success' : 'error';
                $alertMessageText = session('success') ?? ($errors->first() ?? '');
            @endphp

            <div
                class="alert-box {{ $alertMessageText ? 'show ' . $alertType : '' }}"
                id="globalAlert"
                role="alert"
                aria-live="polite"
            >
                <svg class="alert-icon" id="alertIcon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="10"/>
                    <line x1="12" y1="8" x2="12" y2="12"/>
                    <line x1="12" y1="16" x2="12.01" y2="16"/>
                </svg>

                <span id="alertMessage">
                    {{ $alertMessageText }}
                </span>
            </div>

                <!-- =================== 1. FORM LOGIN PANE =================== -->

                <div class="form-pane active" id="paneLogin" role="tabpanel" aria-labelledby="tabLogin">

                    <form
                        id="loginForm"
                        action="{{ route('login.process') }}"
                        method="POST"
                    >
                        @csrf

                        <!-- Field Email -->

                        <div class="form-group" id="grpUser">
                            <div class="form-label-row">
                                <label class="form-label" for="username">
                                    Alamat Email
                                </label>
                            </div>

                            <div class="input-wrapper">
                                <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2-2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                                    <polyline points="22,6 12,13 2,6"/>
                                </svg>

                                <input
                                    class="form-input"
                                    type="email"
                                    id="username"
                                    name="email"
                                    value="{{ old('email') }}"
                                    placeholder="Masukkan alamat email Anda"
                                    autocomplete="email"
                                    spellcheck="false"
                                    autocapitalize="none"
                                    required
                                >
                            </div>

                            <div class="field-feedback" id="feedbackUser">
                                Silakan isi alamat email Anda.
                            </div>
                        </div>

                        <!-- Field Kata Sandi -->

                        <div class="form-group" id="grpPass">
                            <div class="form-label-row">
                                <label class="form-label" for="password">
                                    Kata Sandi
                                </label>

                                <a href="javascript:void(0)" class="form-forgot-link" id="linkForgot">
                                    Lupa sandi?
                                </a>
                            </div>

                            <div class="input-wrapper">
                                <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                                    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                                </svg>

                                <input
                                    class="form-input"
                                    type="password"
                                    id="password"
                                    name="password"
                                    placeholder="Masukkan kata sandi akun Anda"
                                    autocomplete="current-password"
                                    required
                                >

                                <button
                                    type="button"
                                    class="btn-toggle-pass"
                                    id="btnTogglePass"
                                    aria-label="Tampilkan kata sandi"
                                >
                                    <svg id="iconEye" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                                        <circle cx="12" cy="12" r="3"/>
                                    </svg>
                                </button>
                            </div>

                            <div class="field-feedback" id="feedbackPass">
                                Kata sandi wajib diisi.
                            </div>
                        </div>

                        <!-- Remember Me & Actions -->

                        <div class="form-aux">
                            <label class="checkbox-container">
                                <input
                                    type="checkbox"
                                    id="rememberMe"
                                    name="remember"
                                    value="1"
                                >

                                <span class="custom-checkmark">
                                    <svg viewBox="0 0 24 24">
                                        <path d="M20 6L9 17l-5-5"/>
                                    </svg>
                                </span>

                                <span>Ingat saya di perangkat ini</span>
                            </label>
                        </div>

                        <!-- Submit Button -->

                        <button type="submit" class="btn-submit" id="btnSubmitLogin">
                            <span class="btn-text">Masuk ke TuturIn</span>
                            <span class="spinner" aria-hidden="true"></span>

                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="5" y1="12" x2="19" y2="12"/>
                                <polyline points="12 5 19 12 12 19"/>
                            </svg>
                        </button>

                    </form>

                    <!-- Divider -->

                    <div class="divider">
                        <span>atau masuk cepat</span>
                    </div>

                    <!-- Google SSO Button -->

                    <button type="button" class="btn-sso" id="btnSsoGoogle">
                        <svg viewBox="0 0 24 24">
                            <path fill="#EA4335" d="M12 5c1.6 0 3 .6 4.1 1.7l3.1-3.1C17.3 1.8 14.8 1 12 1 7.5 1 3.7 3.6 1.9 7.3l3.7 2.9C6.5 7.4 9 5 12 5z"/>
                            <path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.7-.2-2.3H12v4.6h6.5c-.3 1.5-1.1 2.8-2.4 3.7l3.7 2.9c2.2-2 3.7-5 3.7-8.9z"/>
                            <path fill="#FBBC05" d="M5.6 14.8c-.2-.7-.4-1.5-.4-2.3 0-.8.1-1.6.4-2.3L1.9 7.3C.7 9.7 0 10.8 0 12s.7 2.3 1.9 4.7l3.7-2.9z"/>
                            <path fill="#34A853" d="M12 23c3.2 0 6-1.1 8-3l-3.7-2.9c-1.1.7-2.5 1.2-4.3 1.2-3 0-5.5-2.4-6.4-5.2L1.9 16c1.8 3.7 5.6 7 10.1 7z"/>
                        </svg>

                        <span>Lanjutkan dengan Google</span>
                    </button>

                </div>

                <!-- =================== 2. FORM REGISTER PANE =================== -->

                <div class="form-pane" id="paneRegister" role="tabpanel" aria-labelledby="tabRegister">

                    <form
                        id="registerForm"
                        action="{{ route('register') }}"
                        method="POST"
                    >
                        @csrf

                        <!-- Field Nama Lengkap -->

                        <div class="form-group" id="grpRegName">
                            <div class="form-label-row">
                                <label class="form-label" for="regFullName">
                                    Nama Lengkap
                                </label>
                            </div>

                            <div class="input-wrapper">
                                <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                                    <circle cx="12" cy="7" r="4"/>
                                </svg>

                                <input
                                    class="form-input"
                                    type="text"
                                    id="regFullName"
                                    name="name"
                                    value="{{ old('name') }}"
                                    placeholder="Nama lengkap Anda"
                                    autocomplete="name"
                                    required
                                >
                            </div>

                            <div class="field-feedback" id="feedbackRegName">
                                Nama lengkap harus diisi.
                            </div>
                        </div>

                        <!-- Field Email -->

                        <div class="form-group" id="grpRegEmail">
                            <div class="form-label-row">
                                <label class="form-label" for="regEmail">
                                    Alamat Email
                                </label>
                            </div>

                            <div class="input-wrapper">
                                <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                                    <polyline points="22,6 12,13 2,6"/>
                                </svg>

                                <input
                                    class="form-input"
                                    type="email"
                                    id="regEmail"
                                    name="email"
                                    value="{{ old('email') }}"
                                    placeholder="nama@email.com"
                                    autocomplete="email"
                                    required
                                >
                            </div>

                            <div class="field-feedback" id="feedbackRegEmail">
                                Format email tidak valid.
                            </div>
                        </div>

                        <!-- Field Kata Sandi Baru -->

                        <div class="form-group" id="grpRegPass">
                            <div class="form-label-row">
                                <label class="form-label" for="regPassword">
                                    Kata Sandi Baru
                                </label>
                            </div>

                            <div class="input-wrapper">
                                <svg class="input-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                                    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                                </svg>

                                <input
                                    class="form-input"
                                    type="password"
                                    id="regPassword"
                                    name="password"
                                    placeholder="Minimal 8 karakter"
                                    autocomplete="new-password"
                                    required
                                >

                                <button
                                    type="button"
                                    class="btn-toggle-pass"
                                    id="btnToggleRegPass"
                                    aria-label="Tampilkan kata sandi"
                                >
                                    <svg id="iconRegEye" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                                        <circle cx="12" cy="12" r="3"/>
                                    </svg>
                                </button>
                            </div>

                            <div class="strength-bar" id="strengthBar">
                                <div class="strength-segment" id="seg1"></div>
                                <div class="strength-segment" id="seg2"></div>
                                <div class="strength-segment" id="seg3"></div>
                            </div>

                            <div class="field-feedback" id="feedbackRegPass">
                                Kata sandi minimal berisi 8 karakter.
                            </div>
                        </div>

                        <!-- Field Konfirmasi Kata Sandi -->

                        <div class="form-group" id="grpRegPasswordConfirmation">
                            <div class="form-label-row">
                                <label class="form-label" for="regPasswordConfirmation">
                                    Konfirmasi Kata Sandi
                                </label>
                            </div>

                            <div class="input-wrapper">
                                <input
                                    class="form-input"
                                    type="password"
                                    id="regPasswordConfirmation"
                                    name="password_confirmation"
                                    placeholder="Masukkan kembali kata sandi"
                                    autocomplete="new-password"
                                    required
                                >
                            </div>

                            <div class="field-feedback" id="feedbackRegPasswordConfirmation">
                                Konfirmasi kata sandi harus sama.
                            </div>
                        </div>

                        <!-- Submit Button Register -->

                        <button
                            type="submit"
                            class="btn-submit"
                            id="btnSubmitRegister"
                            style="margin-top: 14px;"
                        >
                            <span class="btn-text">Daftar Akun TuturIn</span>
                            <span class="spinner" aria-hidden="true"></span>

                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                                <circle cx="8.5" cy="7" r="4"/>
                                <line x1="20" y1="8" x2="20" y2="14"/>
                                <line x1="23" y1="11" x2="17" y2="11"/>
                            </svg>
                        </button>

                    </form>
                </div>

            </div>

            <!-- Panel Footer / Security Guarantee -->

            <footer class="panel-footer">
                <div class="security-badge">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                    </svg>

                    <span>Enkripsi Aman & Terjaga</span>
                </div>

                <div class="footer-copyright">
                    © 2026 TuturIn · Melestarikan Warisan
                </div>
            </footer>

        </main>
    </div>

@endsection

<!-- ==========================================================================
     INTERACTIVE JAVASCRIPT LOGIC
     ========================================================================== -->

@push('scripts')
<script>
(function () {
    'use strict';

    // ============================================================
    // ELEMENT REFERENCES
    // ============================================================

    const tabLogin = document.getElementById('tabLogin');
    const tabRegister = document.getElementById('tabRegister');

    const paneLogin = document.getElementById('paneLogin');
    const paneRegister = document.getElementById('paneRegister');

    const authTitle = document.getElementById('authTitle');
    const authSubtitle = document.getElementById('authSubtitle');

    const loginForm = document.getElementById('loginForm');
    const userInput = document.getElementById('username');
    const passInput = document.getElementById('password');

    const grpUser = document.getElementById('grpUser');
    const grpPass = document.getElementById('grpPass');

    const btnSubmitLogin = document.getElementById('btnSubmitLogin');

    const registerForm = document.getElementById('registerForm');

    const regFullName = document.getElementById('regFullName');
    const regEmail = document.getElementById('regEmail');
    const regPassword = document.getElementById('regPassword');
    const regPasswordConfirmation = document.getElementById('regPasswordConfirmation');

    const grpRegName = document.getElementById('grpRegName');
    const grpRegEmail = document.getElementById('grpRegEmail');
    const grpRegPass = document.getElementById('grpRegPass');
    const grpRegPasswordConfirmation = document.getElementById('grpRegPasswordConfirmation');

    const btnSubmitRegister = document.getElementById('btnSubmitRegister');

    const seg1 = document.getElementById('seg1');
    const seg2 = document.getElementById('seg2');
    const seg3 = document.getElementById('seg3');

    const globalAlert = document.getElementById('globalAlert');
    const alertMessage = document.getElementById('alertMessage');

    const btnTogglePass = document.getElementById('btnTogglePass');
    const iconEye = document.getElementById('iconEye');

    const btnToggleRegPass = document.getElementById('btnToggleRegPass');
    const iconRegEye = document.getElementById('iconRegEye');

    const linkForgot = document.getElementById('linkForgot');
    const btnSsoGoogle = document.getElementById('btnSsoGoogle');

    // ============================================================
    // SVG STRINGS FOR PASSWORD VISIBILITY
    // ============================================================

    const eyeOpenSvg = `
        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
        <circle cx="12" cy="12" r="3"/>
    `;

    const eyeCloseSvg = `
        <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/>
        <line x1="1" y1="1" x2="23" y2="23"/>
    `;

    // ============================================================
    // 1. TAB SWITCHING (LOGIN / REGISTER)
    // ============================================================

    function switchTab(mode) {
        hideAlert();

        if (mode === 'login') {
            tabLogin.classList.add('active');
            tabLogin.setAttribute('aria-selected', 'true');

            tabRegister.classList.remove('active');
            tabRegister.setAttribute('aria-selected', 'false');

            paneLogin.classList.add('active');
            paneRegister.classList.remove('active');

            authTitle.textContent = 'Selamat Datang';

            authSubtitle.textContent =
                'Masuk dengan akun Anda untuk menjelajahi partuturan dan tarombo.';

        } else {
            tabRegister.classList.add('active');
            tabRegister.setAttribute('aria-selected', 'true');

            tabLogin.classList.remove('active');
            tabLogin.setAttribute('aria-selected', 'false');

            paneRegister.classList.add('active');
            paneLogin.classList.remove('active');

            authTitle.textContent = 'Daftar Akun Baru';

            authSubtitle.textContent =
                'Lengkapi data diri untuk membuat akun TuturIn.';
        }
    }

    tabLogin.addEventListener('click', () => switchTab('login'));
    tabRegister.addEventListener('click', () => switchTab('register'));

    // Membuka tab pendaftaran jika URL menggunakan #daftar atau #register.

    if (
        window.location.hash === '#daftar' ||
        window.location.hash === '#register'
    ) {
        switchTab('register');
    }

    // ============================================================
    // 2. PASSWORD VISIBILITY TOGGLE
    // ============================================================

    function setupPasswordToggle(button, input, icon) {
        button.addEventListener('click', () => {
            const isPassword = input.type === 'password';

            input.type = isPassword ? 'text' : 'password';

            icon.innerHTML = isPassword
                ? eyeCloseSvg
                : eyeOpenSvg;

            button.setAttribute(
                'aria-label',
                isPassword
                    ? 'Sembunyikan kata sandi'
                    : 'Tampilkan kata sandi'
            );

            input.focus();
        });
    }

    setupPasswordToggle(btnTogglePass, passInput, iconEye);

    setupPasswordToggle(
        btnToggleRegPass,
        regPassword,
        iconRegEye
    );

    // ============================================================
    // 3. ALERT & VALIDATION FEEDBACK HELPERS
    // ============================================================

    function showAlert(message, type = 'error') {
    alertMessage.textContent = message;

    globalAlert.className = `alert-box show ${type}`;
    }

    function hideAlert() {
    globalAlert.classList.remove('show');
    }

    function setFieldState(group, input, isError) {
        if (isError) {
            group.classList.add('has-error');
            input.setAttribute('aria-invalid', 'true');
        } else {
            group.classList.remove('has-error');
            input.removeAttribute('aria-invalid');
        }
    }

    // Membersihkan status error ketika pengguna mulai mengetik.

    [
        [userInput, grpUser],
        [passInput, grpPass],
        [regFullName, grpRegName],
        [regEmail, grpRegEmail],
        [regPassword, grpRegPass],
        [regPasswordConfirmation, grpRegPasswordConfirmation]
    ].forEach(([input, group]) => {
        input.addEventListener('input', () => {
            setFieldState(group, input, false);
            hideAlert();
        });
    });

    // ============================================================
    // 4. PASSWORD STRENGTH METER (REGISTER)
    // ============================================================

    regPassword.addEventListener('input', () => {
        const value = regPassword.value;

        seg1.className = 'strength-segment';
        seg2.className = 'strength-segment';
        seg3.className = 'strength-segment';

        if (!value) {
            return;
        }

        if (
            value.length >= 8 &&
            /[A-Z]/.test(value) &&
            /[0-9]/.test(value)
        ) {
            seg1.classList.add('active-strong');
            seg2.classList.add('active-strong');
            seg3.classList.add('active-strong');

        } else if (value.length >= 8) {
            seg1.classList.add('active-medium');
            seg2.classList.add('active-medium');

        } else {
            seg1.classList.add('active-weak');
        }
    });

    // ============================================================
    // 5. LOGIN SUBMISSION
    // ============================================================

    loginForm.addEventListener('submit', () => {
        hideAlert();

        const emailValue = userInput.value.trim();
        const passwordValue = passInput.value;

        let hasError = false;

        if (!emailValue) {
            setFieldState(grpUser, userInput, true);
            hasError = true;
        }

        if (!passwordValue) {
            setFieldState(grpPass, passInput, true);
            hasError = true;
        }

        if (hasError) {
            return;
        }

        // Menampilkan loading saat form dikirim ke Laravel.

        btnSubmitLogin.disabled = true;
        btnSubmitLogin.classList.add('loading');
    });

    // ============================================================
    // 6. REGISTER SUBMISSION
    // ============================================================

    registerForm.addEventListener('submit', (event) => {
        hideAlert();

        const nameValue = regFullName.value.trim();
        const emailValue = regEmail.value.trim();
        const passwordValue = regPassword.value;
        const confirmationValue = regPasswordConfirmation.value;

        let hasError = false;

        if (!nameValue) {
            setFieldState(grpRegName, regFullName, true);
            hasError = true;
        }

        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!emailValue || !emailPattern.test(emailValue)) {
            setFieldState(grpRegEmail, regEmail, true);
            hasError = true;
        }

        if (!passwordValue || passwordValue.length < 8) {
            setFieldState(grpRegPass, regPassword, true);
            hasError = true;
        }

        if (
            !confirmationValue ||
            confirmationValue !== passwordValue
        ) {
            setFieldState(
                grpRegPasswordConfirmation,
                regPasswordConfirmation,
                true
            );

            hasError = true;
        }

        if (hasError) {
            event.preventDefault();
            return;
        }

        // Menampilkan loading saat form dikirim ke Laravel.

        btnSubmitRegister.disabled = true;
        btnSubmitRegister.classList.add('loading');
    });

    // ============================================================
    // 7. FORGOT PASSWORD HANDLER
    // ============================================================

    linkForgot.addEventListener('click', () => {
        showAlert(
            'Fitur pemulihan kata sandi belum tersedia.',
            'error'
        );
    });

    // ============================================================
    // 8. GOOGLE SIGN-IN HANDLER
    // ============================================================

    btnSsoGoogle.addEventListener('click', () => {
        showAlert(
            'Login menggunakan Google belum tersedia.',
            'error'
        );
    });

})();
</script>
@endpush
