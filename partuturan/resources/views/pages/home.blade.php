@extends('layouts.app')

@section('title', 'TuturIn - Mengenal Partuturan Batak Toba')
@section('description', 'TuturIn - Jelajahi Partuturan, Tarombo, dan warisan budaya Batak Toba melalui teknologi modern.')
@section('theme-color', '#681321')

@push('fonts')
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
@endpush

@push('styles')
<style>
/* ==================================================
           1. GLOBAL STYLE
        ================================================== */

        :root {
            --maroon: #791b2b;
            --maroon-dark: #510d1b;
            --maroon-light: #a42b40;

            --cream: #fbf2e9;
            --cream-dark: #f1dfd0;
            --white: #fffaf5;

            --ink: #292322;
            --muted: #76665e;
            --gold: #b8894f;

            --border: rgba(104, 19, 33, .13);

            --shadow: 0 12px 35px rgba(66, 24, 22, .10);
            --maroon-muted: rgba(122, 27, 44, .08);
            --gold-l: #d4a96a;

            --shadow-sm: 0 2px 8px rgba(78, 13, 26, .07);
            --shadow-md: 0 8px 28px rgba(78, 13, 26, .11);
            --shadow-lg: 0 20px 50px rgba(78, 13, 26, .14);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        html {
            scroll-behavior: smooth;
        }

        body {
            font-family: 'DM Sans', sans-serif;
            color: var(--ink);
            background: var(--cream);
            overflow-x: hidden;
        }

        button,
        a {
            font: inherit;
        }

        a {
            color: inherit;
            text-decoration: none;
        }

        button {
            cursor: pointer;
        }

        .container {
            width: min(1180px, calc(100% - 48px));
            margin: 0 auto;
        }


        /* ==================================================
           2. HEADER & NAVIGATION
        ================================================== */

        /* Navbar sebelum halaman di-scroll */
        .header {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            z-index: 100;

            background: rgba(251, 242, 233, 0.10);
            backdrop-filter: blur(0px);
            -webkit-backdrop-filter: blur(0px);

            border-bottom: 1px solid transparent;

            transition:
                background .35s ease,
                backdrop-filter .35s ease,
                border-color .35s ease,
                box-shadow .35s ease;
        }

        /* Navbar ketika halaman di-scroll */
        .header.scrolled {
            background: rgba(251, 242, 233, 0.88);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);

            border-bottom-color: rgba(121, 27, 43, 0.12);
            box-shadow: 0 5px 25px rgba(81, 13, 27, 0.08);
        }

        .navbar {
            height: 88px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .brand-logo {
            width: 49px;
            height: 55px;
            display: grid;
            place-items: center;
            flex-shrink: 0;
            overflow: hidden;
        }

        .brand-logo svg {
            display: block;
            width: 100%;
            height: 100%;
        }

        .brand-name {
            font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
            font-size: 27px;
            font-weight: 650;
            letter-spacing: -1.2px;
            color: var(--maroon-dark);
        }

        .brand-tagline {
            display: block;
            font-size: 9px;
            letter-spacing: .5px;
            color: var(--muted);
            font-weight: 600;
        }

        .nav-menu {
            display: flex;
            align-items: center;
            gap: 9px;
        }

        .nav-link {
            padding: 11px 16px;
            border-radius: 30px;
            font-size: 13px;
            font-weight: 700;
            color: #3d2928;
            transition: .25s;
        }

        .nav-link:hover {
            color: var(--maroon);
            background: rgba(121, 27, 43, .07);
        }

        .nav-link.active {
            background: var(--maroon);
            color: white;
        }

        .nav-cta {
            padding: 12px 25px;
            border-radius: 30px;
            background: var(--maroon);
            color: white;
            font-size: 13px;
            font-weight: 700;
            box-shadow: 0 5px 15px rgba(121, 27, 43, .18);
            transition: .25s;
        }

        .nav-cta:hover {
            background: var(--maroon-dark);
            transform: translateY(-2px);
        }

        .menu-toggle {
            display: none;
            background: none;
            border: 0;
            color: var(--maroon);
            font-size: 27px;
        }


        /* ==================================================
           3. HERO SECTION
        ================================================== */

        .hero {
            min-height: 690px;
            position: relative;
            display: flex;
            align-items: center;
            padding: 125px 0 100px;
            overflow: hidden;

            /* Background Danau Toba dan Rumah Adat Batak */
            background-image:
                linear-gradient(
                    90deg,
                    rgba(251, 242, 233, .94) 0%,
                    rgba(251, 242, 233, .87) 32%,
                    rgba(251, 242, 233, .48) 53%,
                    rgba(251, 242, 233, .08) 78%,
                    rgba(251, 242, 233, .02) 100%
                ),
                url("{{ asset('images/Rumah Adat di Tepi Danau Saat Senja.png') }}");

            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
        }

        /* Overlay dekoratif */
        .hero::before {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(
                135deg,
                rgba(121, 27, 43, .04),
                transparent 55%
            );
            pointer-events: none;
            z-index: 1;
        }

        /* Gradasi bagian bawah */
        .hero::after {
            content: "";
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 85px;
            background: linear-gradient(
                0deg,
                var(--cream) 0%,
                rgba(251, 242, 233, .65) 35%,
                transparent 100%
            );
            pointer-events: none;
            z-index: 1;
        }

        .hero-content {
            position: relative;
            z-index: 2;
            max-width: 660px;
        }

        .eyebrow {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 22px;
            color: var(--maroon);
            font-size: 13px;
            font-weight: 800;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        .eyebrow::before {
            content: "";
            width: 30px;
            height: 2px;
            background: var(--gold);
        }

        .hero-logo {
            display: flex;
            align-items: center;
            gap: 18px;
            margin-bottom: 22px;
        }

        .hero-symbol {
            width: 82px;
            height: 95px;
            flex-shrink: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }

        .hero-symbol svg {
            display: block;
            width: 100%;
            height: 100%;
        }

        .hero-brand {
            font-family: 'Playfair Display', serif;
            font-size: clamp(52px, 7vw, 80px);
            line-height: .95;
            font-weight: 700;
            letter-spacing: -2px;
            color: var(--ink);
        }

        .hero-brand span {
            color: var(--maroon);
        }

        .hero-subtitle {
            font-size: 11px;
            letter-spacing: 2px;
            color: var(--muted);
            margin-top: 10px;
        }

        .hero h1 {
            font-family: 'Playfair Display', serif;
            font-size: clamp(34px, 4vw, 48px);
            line-height: 1.2;
            letter-spacing: -.9px;
            max-width: 650px;
            margin-bottom: 18px;
            color: #281f1e;
        }

        .hero h1 span {
            color: var(--maroon);
        }

        .hero-description {
            max-width: 510px;
            font-size: 15px;
            line-height: 1.8;
            color: #62534c;
            margin-bottom: 30px;
        }

        .hero-actions {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 13px;
        }

        .btn-primary,
        .btn-outline {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 11px;
            padding: 15px 25px;
            border-radius: 35px;
            font-size: 14px;
            font-weight: 700;
            transition: .25s;
        }

        .btn-primary {
            background: var(--maroon);
            color: white;
            box-shadow: 0 8px 22px rgba(121, 27, 43, .22);
        }

        .btn-primary:hover {
            background: var(--maroon-dark);
            transform: translateY(-3px);
        }

        .btn-outline {
            border: 1px solid rgba(121, 27, 43, .35);
            color: var(--maroon);
            background: rgba(255, 250, 245, .7);
        }

        .btn-outline:hover {
            background: white;
            transform: translateY(-3px);
        }

        .hero-note {
            margin-top: 25px;
            display: flex;
            align-items: center;
            gap: 9px;
            font-size: 12px;
            color: var(--muted);
        }

        .hero-note span {
            color: var(--maroon);
            font-weight: 800;
        }


        /* ==================================================
           4. CULTURAL PATTERN
        ================================================== */

        .pattern-strip {
            height: 13px;
            background-color: var(--maroon);
            background-image: repeating-linear-gradient(
                45deg,
                transparent 0 9px,
                rgba(255, 255, 255, .19) 9px 11px,
                transparent 11px 20px
            );
            border-top: 2px solid var(--gold);
            border-bottom: 2px solid var(--gold);
        }


        /* ==================================================
           5. FEATURE SECTION
        ================================================== */

        .features {
            position: relative;
            z-index: 5;
            margin-top: -45px;
        }

        .feature-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
        }

        .feature-card {
            min-height: 130px;
            padding: 23px 20px;
            display: flex;
            align-items: center;
            gap: 15px;
            background: rgba(255, 250, 245, .97);
            border: 1px solid rgba(121, 27, 43, .08);
            border-radius: 17px;
            box-shadow: var(--shadow);
            transition: .3s;
        }

        .feature-card:hover {
            transform: translateY(-7px);
            border-color: rgba(121, 27, 43, .25);
        }

        .feature-icon {
            width: 52px;
            height: 52px;
            min-width: 52px;
            border-radius: 14px;
            display: grid;
            place-items: center;
            background: #f6e7dc;
            color: var(--maroon);
        }

        .feature-icon svg {
            width: 27px;
            height: 27px;
            stroke-width: 1.8;
        }

        .feature-card h3 {
            font-size: 15px;
            margin-bottom: 6px;
            color: var(--maroon-dark);
        }

        .feature-card p {
            font-size: 11px;
            line-height: 1.6;
            color: var(--muted);
        }


        /* ==================================================
           6. ABOUT TUTURIN
        ================================================== */

        .about {
            padding: 105px 0 90px;
            position: relative;
            overflow: hidden;
        }

        .section-heading {
            color: var(--maroon);
            font-size: 12px;
            font-weight: 800;
            letter-spacing: 1.5px;
            text-transform: uppercase;
            margin-bottom: 17px;
        }

        .about-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            align-items: center;
            gap: 80px;
        }

        .about-title {
            font-family: 'Playfair Display', serif;
            font-size: clamp(30px, 3.5vw, 44px);
            line-height: 1.22;
            font-weight: 700;
            color: var(--ink);
            margin-bottom: 20px;
        }

        .about-title span {
            color: #7a1b2c;
        }

        .about-text {
            color: var(--muted);
            font-size: 14px;
            line-height: 1.9;
            margin-bottom: 25px;
        }

        .about-visual {
            position: relative;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .family-art {
            width: 100%;
            max-width: 540px;
        }

        .family-art svg {
            display: block;
            width: 100%;
            height: auto;
        }

        /* ==================================================
           7. CULTURAL KNOWLEDGE
        ================================================== */

        .knowledge {
            padding: 90px 0;
            background: var(--maroon-dark);
            color: white;
            position: relative;
            overflow: hidden;
        }

        .knowledge::before {
            content: "";
            position: absolute;
            inset: 0;
            opacity: .12;
            background-image: repeating-linear-gradient(
                45deg,
                transparent 0 20px,
                #f4d6b8 20px 22px,
                transparent 22px 42px
            );
            pointer-events: none;
        }

        .knowledge-content {
            position: relative;
            z-index: 1;
        }

        .knowledge-top {
            text-align: center;
            max-width: 680px;
            margin: 0 auto 45px;
        }

        .knowledge-top .section-heading {
            color: #e3b985;
        }

        .knowledge-top h2 {
            font-family: 'Playfair Display', serif;
            font-size: clamp(30px, 4vw, 42px);
            line-height: 1.25;
            margin-bottom: 15px;
        }

        .knowledge-top p {
            font-size: 14px;
            color: rgba(255, 255, 255, .72);
            line-height: 1.8;
        }

        .knowledge-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
        }

        .knowledge-card {
            padding: 29px 25px;
            border: 1px solid rgba(255, 255, 255, .16);
            background: rgba(255, 255, 255, .06);
            border-radius: 17px;
            transition: .3s;
        }

        .knowledge-card:hover {
            background: rgba(255, 255, 255, .11);
            transform: translateY(-5px);
        }

        .knowledge-number {
            font-family: 'Playfair Display', serif;
            font-size: 35px;
            color: #e2b785;
            margin-bottom: 14px;
        }

        .knowledge-card h3 {
            font-size: 18px;
            margin-bottom: 11px;
        }

        .knowledge-card p {
            font-size: 13px;
            line-height: 1.8;
            color: rgba(255, 255, 255, .68);
        }


        /* ==================================================
           8. CALL TO ACTION
        ================================================== */

        .cta {
            padding: 95px 0;
            background: var(--cream);
        }

        .cta-box {
            position: relative;
            overflow: hidden;
            text-align: center;
            padding: 65px 25px;
            border-radius: 25px;
            background: linear-gradient(
                110deg,
                rgba(81, 13, 27, .97),
                rgba(121, 27, 43, .94)
            );
            color: white;
            box-shadow: 0 18px 45px rgba(81, 13, 27, .2);
        }

        .cta-box::before,
        .cta-box::after {
            content: "";
            position: absolute;
            width: 210px;
            height: 210px;
            border: 1px solid rgba(255, 255, 255, .16);
            transform: rotate(45deg);
        }

        .cta-box::before {
            left: -115px;
            top: -110px;
        }

        .cta-box::after {
            right: -115px;
            bottom: -110px;
        }

        .cta-box h2 {
            position: relative;
            z-index: 1;
            font-family: 'Playfair Display', serif;
            font-size: clamp(29px, 4vw, 40px);
            margin-bottom: 15px;
        }

        .cta-box p {
            position: relative;
            z-index: 1;
            max-width: 550px;
            margin: 0 auto 27px;
            color: rgba(255, 255, 255, .75);
            line-height: 1.8;
            font-size: 14px;
        }

        .cta-box .btn-primary {
            position: relative;
            z-index: 1;
            background: var(--cream);
            color: var(--maroon-dark);
        }

        .cta-box .btn-primary:hover {
            background: white;
        }


        /* ==================================================
           9. FOOTER
        ================================================== */

        .footer {
            --logo-dark: #f8e8d8;
            background: #3f0a16;
            color: white;
            padding: 45px 0 25px;
        }

        .footer-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 25px;
            padding-bottom: 30px;
        }

        .footer .brand-name {
            color: white;
        }

        .footer .brand-tagline {
            color: rgba(255, 255, 255, .58);
        }

        .footer-description {
            margin-top: 12px;
            max-width: 330px;
            color: rgba(255, 255, 255, .6);
            font-size: 12px;
            line-height: 1.7;
        }

        .footer-links {
            display: flex;
            gap: 25px;
            flex-wrap: wrap;
        }

        .footer-links a {
            font-size: 12px;
            color: rgba(255, 255, 255, .75);
            transition: .2s;
        }

        .footer-links a:hover {
            color: #e3b985;
        }

        .copyright {
            border-top: 1px solid rgba(255, 255, 255, .12);
            padding-top: 20px;
            text-align: center;
            color: rgba(255, 255, 255, .48);
            font-size: 11px;
        }


        /* ==================================================
           10. RESPONSIVE DESIGN
        ================================================== */

        /* Tablet */
        @media (max-width: 950px) {
            .nav-menu {
                gap: 2px;
            }

            .nav-link {
                padding: 10px;
                font-size: 12px;
            }

            .feature-grid {
                grid-template-columns: repeat(2, 1fr);
            }

            .about-grid {
                gap: 35px;
            }
        }

        /* Mobile */
        @media (max-width: 720px) {
            .container {
                width: min(100% - 34px, 550px);
            }

            .navbar {
                height: 75px;
            }

            .menu-toggle {
                display: block;
            }

            .nav-menu {
                position: absolute;
                top: 75px;
                left: 17px;
                right: 17px;
                display: none;
                flex-direction: column;
                align-items: stretch;
                padding: 15px;
                border-radius: 15px;
                background: var(--white);
                box-shadow: var(--shadow);
                border: 1px solid var(--border);
            }

            .nav-menu.show {
                display: flex;
            }

            .nav-link {
                padding: 13px 15px;
                font-size: 14px;
            }

            .nav-cta {
                text-align: center;
                margin-top: 5px;
            }

            /* Hero */
            .hero {
                min-height: 680px;
                padding: 115px 0 95px;
                background-image:
                    linear-gradient(
                        90deg,
                        rgba(251, 242, 233, .94) 0%,
                        rgba(251, 242, 233, .86) 55%,
                        rgba(251, 242, 233, .55) 100%
                    ),
                    url("{{ asset('images/Rumah Adat di Tepi Danau Saat Senja.png') }}");
                background-size: cover;
                background-position: 65% center;
                background-repeat: no-repeat;
            }

            .hero-content {
                max-width: 100%;
            }

            .hero-logo {
                gap: 10px;
            }

            .hero-symbol {
                width: 62px;
                height: 75px;
            }

            .hero-brand {
                font-size: 58px;
            }

            .hero h1 {
                font-size: 35px;
            }

            .hero-description {
                font-size: 14px;
            }

            /* Features */
            .feature-grid {
                gap: 11px;
            }

            .feature-card {
                padding: 16px 12px;
                min-height: 120px;
                gap: 10px;
            }

            .feature-icon {
                width: 42px;
                height: 42px;
                min-width: 42px;
            }

            .feature-icon svg {
                width: 23px;
                height: 23px;
            }

            .feature-card h3 {
                font-size: 13px;
            }

            .feature-card p {
                font-size: 10px;
            }

            /* About */
            .about {
                padding: 75px 0;
            }

            .about-grid {
                grid-template-columns: 1fr;
                gap: 30px;
            }

            /* Knowledge */
            .knowledge {
                padding: 70px 0;
            }

            .knowledge-grid {
                grid-template-columns: 1fr;
                gap: 13px;
            }

            .knowledge-card {
                padding: 22px;
            }

            /* CTA */
            .cta {
                padding: 65px 0;
            }

            /* Footer */
            .footer-content {
                flex-direction: column;
                align-items: flex-start;
            }

            .footer-links {
                gap: 17px;
            }
        }

        /* Small Mobile */
        @media (max-width: 400px) {
            .hero-brand {
                font-size: 49px;
            }

            .hero h1 {
                font-size: 30px;
            }

            .hero-actions {
                flex-direction: column;
                align-items: stretch;
            }

            .btn-primary,
            .btn-outline {
                width: 100%;
            }

            .feature-card {
                flex-direction: column;
                align-items: flex-start;
            }
        }


        /* ==================================================
           11. SCROLL ANIMATION
        ================================================== */

        .reveal {
            opacity: 0;
            transform: translateY(22px);
            transition: opacity .7s ease, transform .7s ease;
        }

        .reveal.visible {
            opacity: 1;
            transform: translateY(0);
        }


        /* ==================================================
           12. ACCESSIBILITY: REDUCED MOTION
        ================================================== */

        @media (prefers-reduced-motion: reduce) {
            html {
                scroll-behavior: auto;
            }

            *,
            *::before,
            *::after {
                transition-duration: .01ms !important;
                animation-duration: .01ms !important;
                animation-iteration-count: 1 !important;
            }
        }
</style>
@endpush

@section('content')
<!-- ==================================================
         LOGO TUTURIN - SVG VECTOR
         Definisikan satu kali, gunakan kembali dengan <use>
    ================================================== -->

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


    <!-- ==================================================
         HEADER & NAVIGATION
    ================================================== -->

    @include('layouts.navbar')

    <!-- ==================================================
         MAIN CONTENT
    ================================================== -->

    <main>

        <!-- HERO SECTION -->
        <section class="hero" id="beranda">
            <div class="container">
                <div class="hero-content">

                    <div class="eyebrow">
                        Warisan Budaya Batak Toba
                    </div>

                    <!-- Hero Brand -->
                    <div class="hero-logo">

                        <div class="hero-symbol">
                            <svg viewBox="0 0 780 793" aria-label="Logo TuturIn" role="img">
                                <use href="#tuturin-logo"></use>
                            </svg>
                        </div>

                        <div>
                            <div class="hero-brand">
                                Tutur<span>In</span>
                            </div>

                            <div class="hero-subtitle">
                                PARTUTURAN · TAROMBO · BATAK TOBA
                            </div>
                        </div>

                    </div>

                    <h1>
                        Mengenal Akar,
                        <span>Memahami Hubungan,</span>
                        Melestarikan Budaya.
                    </h1>

                    <p class="hero-description">
                        Jelajahi kekayaan Partuturan dan Tarombo Batak Toba.
                        Temukan hubungan kekerabatan, pahami makna setiap
                        panggilan, dan kenali warisan budaya leluhur melalui
                        teknologi modern.
                    </p>

                    <div class="hero-actions">
                        <a href="{{ route('chatbot') }}" class="btn-primary">
                            Mulai Jelajahi
                            <span>→</span>
                        </a>

                        <a href="#tentang" class="btn-outline">
                            Kenali TuturIn
                            <span>↗</span>
                        </a>
                    </div>

                    <div class="hero-note">
                        <span>✦</span>
                        Mengenal budaya, menjaga identitas, menghubungkan generasi.
                    </div>

                </div>
            </div>
        </section>


        <!-- CULTURAL PATTERN -->
        <div class="pattern-strip" aria-hidden="true"></div>


        <!-- FEATURE SECTION -->
        <section class="features" id="fitur">
            <div class="container">
                <div class="feature-grid">

                    <!-- Feature 1 -->
                    <a href="{{ route('chatbot') }}" class="feature-card reveal">
                        <div class="feature-icon">
                            <svg
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                            >
                                <circle cx="12" cy="5" r="2.5"/>
                                <circle cx="5" cy="19" r="2.5"/>
                                <circle cx="19" cy="19" r="2.5"/>
                                <path d="M12 7.5V12M5 16.5V13H19V16.5"/>
                            </svg>
                        </div>

                        <div>
                            <h3>Partuturan</h3>
                            <p>Kenali hubungan kekerabatan dan panggilan dalam adat Batak.</p>
                        </div>
                    </a>

                    <!-- Feature 2 -->
                    <a href="{{ route('chatbot') }}" class="feature-card reveal">
                        <div class="feature-icon">
                            <svg
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                            >
                                <path d="M3 5.5C6 4 9 4 12 6V21C9 19 6 19 3 20V5.5Z"/>
                                <path d="M21 5.5C18 4 15 4 12 6V21C15 19 18 19 21 20V5.5Z"/>
                            </svg>
                        </div>

                        <div>
                            <h3>Tarombo</h3>
                            <p>Pelajari silsilah keluarga dan garis keturunan Batak Toba.</p>
                        </div>
                    </a>

                    <!-- Feature 3 -->
                    <a href="{{ route('chatbot') }}" class="feature-card reveal">
                        <div class="feature-icon">
                            <svg
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                            >
                                <circle cx="12" cy="12" r="9"/>
                                <path d="M8 12L11 15L16.5 9"/>
                                <path d="M12 3V1M12 23V21"/>
                            </svg>
                        </div>

                        <div>
                            <h3>Pengetahuan Batak</h3>
                            <p>Temukan informasi dan pengetahuan adat Batak Toba.</p>
                        </div>
                    </a>

                    <!-- Feature 4 -->
                    <a href="#pengetahuan" class="feature-card reveal">
                        <div class="feature-icon">
                            <svg
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                aria-hidden="true"
                            >
                                <path d="M12 3L21 7.5V16.5L12 21L3 16.5V7.5L12 3Z"/>
                                <path d="M12 8V16M8 12H16"/>
                            </svg>
                        </div>

                        <div>
                            <h3>Pelestarian Budaya</h3>
                            <p>Jaga warisan leluhur agar tetap dikenal generasi muda.</p>
                        </div>
                    </a>

                </div>
            </div>
        </section>


        <!-- ABOUT TUTURIN -->
        <section class="about" id="tentang">
            <div class="container">
                <div class="about-grid">

                    <!-- About Description -->
                    <div class="reveal">

                        <div class="section-heading">
                            ✧ Tentang TuturIn
                        </div>

                        <h2 class="about-title">
                            Lebih dari Sekadar Pencarian,
                            <span>Ini tentang Menjaga Identitas.</span>
                        </h2>

                        <p class="about-text">
                            TuturIn hadir sebagai media untuk membantu
                            masyarakat mengenal dan memahami sistem
                            kekerabatan Batak Toba. Melalui teknologi,
                            pengetahuan mengenai Partuturan, Tarombo,
                            dan budaya Batak dapat diakses dengan lebih
                            mudah dan informatif.
                        </p>

                        <p class="about-text">
                            Karena memahami siapa kita dan bagaimana
                            hubungan kita dengan orang lain merupakan
                            bagian penting dalam menjaga identitas
                            dan warisan budaya leluhur.
                        </p>

                        <a href="{{ route('chatbot') }}" class="btn-primary">
                            Kenali TuturIn Lebih Dekat →
                        </a>

                    </div>


                   <!-- Family Illustration -->
                    <div class="about-visual reveal">
                        <div class="family-art">
                            <svg viewBox="0 0 540 275" fill="none" role="img" aria-label="Ilustrasi silsilah keluarga Batak: kakek, dua anak, dan lima cucu">

                                <defs>
                                    <!-- Panel & potongan -->
                                    <linearGradient id="panelG" x1="0" y1="0" x2="1" y2="1">
                                        <stop offset="0" stop-color="#f6e7db"/>
                                        <stop offset="1" stop-color="#f3dfd1"/>
                                    </linearGradient>
                                    <clipPath id="pc"><rect x="14" y="44" width="498" height="214" rx="38"/></clipPath>
                                    <clipPath id="cc"><circle r="30"/></clipPath>

                                    <!-- Motif tenun ulos -->
                                    <pattern id="ul" width="7" height="7" patternUnits="userSpaceOnUse">
                                        <rect width="7" height="7" fill="#9a1f2e"/>
                                        <path d="M0 .3H7" stroke="#6e1220" stroke-width=".7"/>
                                        <path d="M3.5 1L6 3.5L3.5 6L1 3.5Z" stroke="#e2b27e" stroke-width=".7"/>
                                        <circle cx="3.5" cy="3.5" r=".75" fill="#f1dcc0"/>
                                    </pattern>

                                    <!-- Ornamen batik latar -->
                                    <g id="mt" stroke="#e2c8b2" stroke-width="1.4">
                                        <path d="M0-42L24 0L0 42L-24 0Z"/>
                                        <path d="M0-28L15 0L0 28L-15 0Z"/>
                                        <path d="M0-42Q16-54 0-66Q-16-54 0-42Z" fill="#ead3c0"/>
                                        <path d="M0 42Q16 54 0 66Q-16 54 0 42Z" fill="#ead3c0"/>
                                        <path d="M24 0Q36 14 48 0Q36-14 24 0Z" fill="#ead3c0"/>
                                        <path d="M-24 0Q-36 14-48 0Q-36-14-24 0Z" fill="#ead3c0"/>
                                        <circle r="6" fill="#e6cdb8"/>
                                        <circle r="2" fill="#f3e3d5" stroke="none"/>
                                    </g>

                                    <!-- Jaket ulos merah -->
                                    <path id="jkRed" d="M-34 34L-32 17Q-22 11-9 9.5H9Q22 11 32 17L34 34Z" fill="url(#ul)"/>

                                    <!-- Jaket gelap berhias merah-emas -->
                                    <g id="jkDark">
                                        <path d="M-34 34L-32 17Q-22 11-9 9.5H9Q22 11 32 17L34 34Z" fill="#2b2624"/>
                                        <path d="M-32 19Q-22 13-9 11.5M32 19Q22 13 9 11.5" stroke="#b32a3a" stroke-width="2.2"/>
                                        <path d="M-33 26Q-22 20-10 18.5M33 26Q22 20 10 18.5" stroke="#e2b27e" stroke-width="1" stroke-dasharray="2 1.5"/>
                                    </g>

                                    <!-- Kemeja & kerah -->
                                    <path id="shW" d="M-9 9L0 28L9 9L4.5 7.5H-4.5Z" fill="#efe9e3"/>
                                    <path id="shG" d="M-9 9L0 28L9 9L4.5 7.5H-4.5Z" fill="#b9b4b0"/>
                                    <path id="lap" d="M-9 9.5L0 29L9 9.5" stroke="#4f0b17" stroke-width="1.4" stroke-linejoin="round"/>
                                    <path id="lapD" d="M-9 9.5L0 29L9 9.5" stroke="#000" stroke-opacity=".45" stroke-width="1.4" stroke-linejoin="round"/>

                                    <!-- Kepala -->
                                    <g id="head">
                                        <rect x="-4.5" y="2" width="9" height="12" fill="#d99f78"/>
                                        <circle cx="-11.8" cy="-6" r="2.6" fill="#e8b088"/>
                                        <circle cx="11.8" cy="-6" r="2.6" fill="#e8b088"/>
                                        <ellipse cy="-7" rx="11.5" ry="13.5" fill="#f2c299"/>
                                        <circle cx="-7.2" cy="-1.5" r="2.2" fill="#f0a98a" opacity=".35"/>
                                        <circle cx="7.2" cy="-1.5" r="2.2" fill="#f0a98a" opacity=".35"/>
                                        <ellipse cx="-4.6" cy="-6.5" rx="1.4" ry="1.6" fill="#2b1d18"/>
                                        <ellipse cx="4.6" cy="-6.5" rx="1.4" ry="1.6" fill="#2b1d18"/>
                                        <path d="M-.1 -3.5Q-1.3 -1 0 -.5" stroke="#d99f78" stroke-width=".9"/>
                                        <path d="M-3.8 2.2Q0 5.8 3.8 2.2" stroke="#b5503e" stroke-width="1.3" stroke-linecap="round"/>
                                    </g>
                                    <path id="brow" d="M-8 -11.6Q-5 -13.4-2 -11.6M2 -11.6Q5 -13.4 8 -11.6" stroke="#2b1d18" stroke-width="1" stroke-linecap="round"/>

                                    <!-- Rambut -->
                                    <path id="hairM" d="M-12.5 -8Q-14.5 -27 0 -27.5Q14.5 -27 12.5 -8Q10 -17 3 -19Q-6 -17-9 -13Q-11 -11-12.5 -8Z" fill="#1b1412"/>
                                    <path id="hairBobBack" d="M-15 -8Q-16 -30 0 -30Q16 -30 15 -8L15.5 7Q14 10 11 9L11 -6H-11L-11 9Q-14 10-15.5 7Z" fill="#1b1412"/>
                                    <path id="hairBang" d="M-12.5 -8Q-14 -27 0 -27Q14 -27 12.5 -8Q9 -14 0 -15.5Q-9 -14-12.5 -8Z" fill="#1b1412"/>
                                    <path id="hairLongBack" d="M-15 -8Q-16.5 -30 0 -30Q16.5 -30 15 -8L18 22Q0 27-18 22Z" fill="#1b1412"/>

                                    <!-- ========== ORANG ========== -->

                                    <!-- Kakek -->
                                    <g id="p_grandpa">
                                        <circle r="30" fill="#d3cdc8"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#jkRed"/><use href="#shG"/><use href="#lap"/>
                                            <use href="#head"/>
                                            <path d="M-8 -12Q-5 -13.6-2 -12M2 -12Q5 -13.6 8 -12" stroke="#c9c9c9" stroke-width="1.2" stroke-linecap="round"/>
                                            <path d="M-12.5 -8Q-15.5 -20-7 -25Q2 -29.5 11 -24Q15.5 -18 12.5 -8Q11 -14 6 -17Q-2 -19.5-8 -16Q-11 -13-12.5 -8Z" fill="#f4f4f4" stroke="#cfcfcf" stroke-width=".6"/>
                                            <path d="M-11.8 -4Q-12.5 12 0 13.5Q12.5 12 11.8 -4Q8 4.5 4 4Q0 2-4 4Q-8 4.5-11.8 -4Z" fill="#f6f6f6" stroke="#cfcfcf" stroke-width=".6"/>
                                            <path d="M-5.5 2.6Q0 -.8 5.5 2.6Q0 4.6-5.5 2.6Z" fill="#fafafa" stroke="#d6d6d6" stroke-width=".4"/>
                                            <circle cx="-4.8" cy="-6.7" r="4.5" stroke="#c4452e" stroke-width="1.2"/>
                                            <circle cx="4.8" cy="-6.7" r="4.5" stroke="#c4452e" stroke-width="1.2"/>
                                            <path d="M-.4 -7H.4" stroke="#c4452e" stroke-width="1.2"/>
                                        </g>
                                        <circle r="30" stroke="#c9bdb4" stroke-width=".8"/>
                                    </g>

                                    <!-- Anak laki-laki (berdasi) -->
                                    <g id="p_man">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#jkRed"/><use href="#shG"/>
                                            <path d="M-1.6 13L1.6 13L2.2 25L0 28L-2.2 25Z" fill="#4a2e33"/>
                                            <use href="#lap"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairM"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>

                                    <!-- Anak perempuan (bob) -->
                                    <g id="p_woman">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#hairBobBack"/>
                                            <use href="#jkRed"/><use href="#shW"/><use href="#lap"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairBang"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>

                                    <!-- Cucu laki-laki: jaket ulos merah -->
                                    <g id="p_boyR">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#jkRed"/><use href="#shG"/><use href="#lap"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairM"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>

                                    <!-- Cucu laki-laki: jaket gelap -->
                                    <g id="p_boyD">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#jkDark"/><use href="#shG"/><use href="#lapD"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairM"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>

                                    <!-- Cucu perempuan: rambut panjang -->
                                    <g id="p_girlL">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#hairLongBack"/>
                                            <use href="#jkRed"/><use href="#shW"/><use href="#lap"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairBang"/>
                                            <path d="M-15 -4L-17 22H-10L-11.5 -4Z M15 -4L17 22H10L11.5 -4Z" fill="#1b1412"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>

                                    <!-- Cucu perempuan: bob -->
                                    <g id="p_girlB">
                                        <circle r="30" fill="#eadcd2"/>
                                        <g clip-path="url(#cc)">
                                            <use href="#hairBobBack"/>
                                            <use href="#jkRed"/><use href="#shW"/><use href="#lap"/>
                                            <use href="#head"/><use href="#brow"/><use href="#hairBang"/>
                                        </g>
                                        <circle r="30" stroke="#d8c3b4" stroke-width=".8"/>
                                    </g>
                                </defs>

                                <!-- Panel latar -->
                                <rect x="14" y="44" width="498" height="214" rx="38" fill="url(#panelG)"/>

                                <!-- Motif batik -->
                                <g clip-path="url(#pc)" opacity=".75">
                                    <use href="#mt" transform="translate(78 104) rotate(-14) scale(1.05)"/>
                                    <use href="#mt" transform="translate(40 205) rotate(22) scale(.9)"/>
                                    <use href="#mt" transform="translate(445 98) rotate(16) scale(1)"/>
                                    <use href="#mt" transform="translate(492 190) rotate(-20) scale(.95)"/>
                                    <use href="#mt" transform="translate(120 250) rotate(40) scale(.6)"/>
                                </g>

                                <!-- Garis hubungan -->
                                <g stroke="#7a1b2b" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M255 84V94M163 94H350M163 94V101M350 94V101"/>
                                    <path d="M163 159V173M118 173H207M118 173V186M207 173V186"/>
                                    <path d="M350 159V173M295 173H405M295 173V186M350 173V186M405 173V186"/>
                                </g>

                                <!-- Generasi 1 -->
                                <use href="#p_grandpa" transform="translate(255 50) scale(1.12)"/>

                                <!-- Generasi 2 -->
                                <use href="#p_man"   transform="translate(163 130) scale(.96)"/>
                                <use href="#p_woman" transform="translate(350 130) scale(.96)"/>

                                <!-- Generasi 3 -->
                                <use href="#p_boyR"  transform="translate(118 214) scale(.93)"/>
                                <use href="#p_boyD"  transform="translate(207 214) scale(.93)"/>
                                <use href="#p_girlL" transform="translate(295 214) scale(.93)"/>
                                <use href="#p_girlB" transform="translate(350 214) scale(.93)"/>
                                <use href="#p_boyR"  transform="translate(405 214) scale(.93)"/>

                            </svg>
                        </div>
                    </div>

                </div>
            </div>
        </section>


        <!-- CULTURAL KNOWLEDGE -->
        <section class="knowledge" id="pengetahuan">
            <div class="container knowledge-content">

                <div class="knowledge-top reveal">
                    <div class="section-heading">
                        Warisan Budaya
                    </div>

                    <h2>Mengenal Nilai dan Kearifan Budaya Batak Toba</h2>

                    <p>
                        Budaya bukan hanya tentang masa lalu.
                        Ia merupakan identitas yang terus hidup
                        melalui hubungan, nilai, dan generasi.
                    </p>
                </div>

                <div class="knowledge-grid">

                    <!-- Partuturan -->
                    <article class="knowledge-card reveal">
                        <div class="knowledge-number">01</div>
                        <h3>Partuturan</h3>
                        <p>
                            Sistem hubungan kekerabatan yang menjadi
                            pedoman dalam mengenali hubungan dan
                            menentukan panggilan yang tepat dalam
                            kehidupan masyarakat Batak Toba.
                        </p>
                    </article>

                    <!-- Tarombo -->
                    <article class="knowledge-card reveal">
                        <div class="knowledge-number">02</div>
                        <h3>Tarombo</h3>
                        <p>
                            Pengetahuan mengenai silsilah dan garis
                            keturunan yang membantu mengenali asal-usul
                            keluarga serta hubungan antarmarga.
                        </p>
                    </article>

                    <!-- Dalihan Na Tolu -->
                    <article class="knowledge-card reveal">
                        <div class="knowledge-number">03</div>
                        <h3>Dalihan Na Tolu</h3>
                        <p>
                            Falsafah kehidupan masyarakat Batak Toba
                            yang mengatur hubungan sosial melalui
                            prinsip Somba Marhula-hula, Manat Mardongan
                            Tubu, dan Elek Marboru.
                        </p>
                    </article>

                </div>
            </div>
        </section>


        <!-- CALL TO ACTION -->
        <section class="cta" id="mulai">
            <div class="container">

                <div class="cta-box reveal">

                    <h2>Mari Mengenal Lebih Dekat Budaya Kita.</h2>

                    <p>
                        Mulai perjalananmu mengenal Partuturan,
                        memahami Tarombo, dan menemukan pengetahuan
                        tentang kekerabatan Batak Toba bersama TuturIn.
                    </p>

                    <a href="{{ route('chatbot') }}" class="btn-primary">
                        Mulai Jelajahi TuturIn
                        <span>→</span>
                    </a>

                </div>
            </div>
        </section>

    </main>


    <!-- ==================================================
         FOOTER
    ================================================== -->

    @include('layouts.footer')


    <!-- ==================================================
         JAVASCRIPT
    ================================================== -->
@endsection

@push('scripts')
<script>
/* ==================================================
           1. MOBILE NAVIGATION
        ================================================== */

        const menuToggle = document.getElementById('menuToggle');
        const navMenu = document.getElementById('navMenu');

        // Toggle menu mobile
        menuToggle.addEventListener('click', () => {
            const isOpen = navMenu.classList.toggle('show');

            menuToggle.setAttribute('aria-expanded', isOpen);
            menuToggle.setAttribute(
                'aria-label',
                isOpen ? 'Tutup navigasi' : 'Buka navigasi'
            );

            menuToggle.textContent = isOpen ? '✕' : '☰';
        });


        // Tutup menu setelah memilih navigasi
        navMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navMenu.classList.remove('show');

                menuToggle.setAttribute('aria-expanded', 'false');
                menuToggle.setAttribute('aria-label', 'Buka navigasi');

                menuToggle.textContent = '☰';
            });
        });


        /* ==================================================
           2. SCROLL REVEAL ANIMATION
        ================================================== */

        const revealElements = document.querySelectorAll('.reveal');

        if ('IntersectionObserver' in window) {
            const observer = new IntersectionObserver((entries, obs) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');

                        // Hentikan pengamatan setelah elemen muncul
                        obs.unobserve(entry.target);
                    }
                });
            }, {
                threshold: 0.12
            });

            // Amati seluruh elemen dengan class reveal
            revealElements.forEach(element => {
                observer.observe(element);
            });

        } else {
            // Fallback untuk browser yang tidak mendukung IntersectionObserver
            revealElements.forEach(element => {
                element.classList.add('visible');
            });
        }


        /* ==================================================
           3. HEADER SCROLL EFFECT
        ================================================== */

        const header = document.querySelector('.header');

        window.addEventListener('scroll', () => {
            if (window.scrollY > 30) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        });
</script>
@endpush
