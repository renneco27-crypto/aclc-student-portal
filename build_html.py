#!/usr/bin/env python3
import json
import math
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "assets_b64.json")) as f:
    b64 = json.load(f)

fonts_blocks = []
for w in ["400", "500", "600", "700", "800"]:
    fonts_blocks.append(f"""@font-face {{
  font-family: 'Plus Jakarta Sans';
  font-style: normal;
  font-weight: {w};
  font-display: block;
  src: url('{b64["fonts_ext"][w]}') format('woff2');
  unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF;
}}""")
    fonts_blocks.append(f"""@font-face {{
  font-family: 'Plus Jakarta Sans';
  font-style: normal;
  font-weight: {w};
  font-display: block;
  src: url('{b64["fonts"][w]}') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}}""")
fonts_css = "\n".join(fonts_blocks)


def aclc_logo_html(variant="nav"):
    cls = f"aclc-lockup aclc-lockup--{variant}"
    return (
        f'<div class="{cls}" role="img" aria-label="ACLC College Ormoc">'
        f'<img class="aclc-lockup__emblem" src="{b64["images"]["aclc_diamond"]}" alt="" />'
        f'<svg class="aclc-lockup__wordmark" viewBox="0 0 112 46" aria-hidden="true">'
        f'<text x="0" y="28" font-family="\'Plus Jakarta Sans\', sans-serif" font-weight="800" font-size="31" letter-spacing="1.2" fill="currentColor">ACLC</text>'
        f'<text x="0.8" y="41.5" font-family="\'Plus Jakarta Sans\', sans-serif" font-weight="700" font-size="8.8" letter-spacing="1.5" textLength="95.5" lengthAdjust="spacing" fill="currentColor">COLLEGE ORMOC</text>'
        f'</svg></div>'
    )


def make_wide_gauge_svg(submitted=0, total=5):
    cx, cy = 170, 186
    rings = [
        (160, 35, 2.3, 4.0),
        (146, 33, 2.4, 4.2),
        (132, 31, 2.5, 4.4),
    ]
    ratio = max(0.0, min(1.0, submitted / max(1, total)))
    circles = []
    for rad, count, r_small, r_big in rings:
        active_cutoff = round(count * ratio)
        for i in range(count):
            t = i / (count - 1)
            ang = math.pi * (1.0 - t)
            x = cx + rad * math.cos(ang)
            y = cy - rad * math.sin(ang)
            pole_weight = abs(t - 0.5) * 2.0
            dot_r = r_small + (r_big - r_small) * (pole_weight ** 1.35)
            if i < active_cutoff:
                color = "#0d5bd9" if t < 0.35 else ("#1a68e8" if t < 0.65 else "#2b76f0")
            else:
                color = "#d6dfec"
            circles.append(
                f'<circle class="req-dot" data-ring="{rad}" data-idx="{i}" data-total="{count}" cx="{x:.1f}" cy="{y:.1f}" r="{dot_r:.2f}" fill="{color}" />'
            )
    return f'<svg class="req-gauge-svg" id="req-gauge-svg" viewBox="0 0 340 200" aria-hidden="true">{"".join(circles)}</svg>'


gauge_svg = make_wide_gauge_svg(0, 5)

NAV_ITEMS = [
    (
        "home",
        "Dashboard",
        "screen-home",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5.2 9.5V20h13.6V9.5"/><path d="M9.5 20v-5.8h5V20"/></svg>',
    ),
    (
        "student-id",
        "Student ID",
        "screen-student-id",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5.2" width="18" height="13.6" rx="2.3"/><circle cx="8.7" cy="10.8" r="1.8"/><path d="M6.1 15.4c.5-1.4 1.4-2.1 2.6-2.1s2.1.7 2.6 2.1"/><path d="M13.8 10.2h4.2M13.8 13.6h3.4"/></svg>',
    ),
    (
        "profile",
        "Profile",
        "screen-profile",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3.6"/><path d="M5 19.5c0-3.3 3.1-5.5 7-5.5s7 2.2 7 5.5"/></svg>',
    ),
]


def bottom_nav(active_tab):
    active_idx = next((i for i, it in enumerate(NAV_ITEMS) if it[0] == active_tab), 0)
    btns = []
    for idx, (key, label, target_screen, svg) in enumerate(NAV_ITEMS):
        is_act = key == active_tab
        cls = "bottom-nav__item is-active" if is_act else "bottom-nav__item"
        btns.append(
            f'<button type="button" class="{cls}" data-nav-idx="{idx}" data-nav-key="{key}" data-goto="{target_screen}" aria-current="{"page" if is_act else "false"}">'
            f'<span class="bottom-nav__icon" aria-hidden="true">{svg}</span>'
            f'<span class="bottom-nav__label">{label}</span>'
            f'</button>'
        )
    return (
        f'<nav class="bottom-nav" id="app-bottom-nav" style="--active-idx: {active_idx};" aria-label="Bottom Navigation">'
        f'<svg class="bottom-nav__arch" viewBox="0 0 120 28" preserveAspectRatio="none" aria-hidden="true">'
        f'<path d="M0,28 C22,28 30,2 60,2 C90,2 98,28 120,28 Z" fill="var(--nav-bg, #ffffff)"/>'
        f'</svg>'
        f'<span class="bottom-nav__orb" aria-hidden="true"></span>'
        f'{"".join(btns)}</nav>'
    )


bell_btn = (
    '<button type="button" class="icon-circle-btn js-bell-btn" aria-label="Notifications" aria-expanded="false">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M18 8a6 6 0 1 0-12 0c0 7-3 8.5-3 8.5h18S18 15 18 8"/>'
    '<path d="M13.73 20a2 2 0 0 1-3.46 0"/></svg><span class="bell-dot" aria-hidden="true"></span></button>'
)

qr_svg = """<svg viewBox="0 0 120 120" fill="#0a1f44" aria-label="Student ID QR Code">
  <rect width="120" height="120" rx="8" fill="#ffffff"/>
  <path d="M10 10h30v30H10V10zm6 6v18h18V16H16zm6 6h6v6h-6v-6zm58-12h30v30H80V10zm6 6v18h18V16H86zm6 6h6v6h-6v-6zM10 80h30v30H10V80zm6 6v18h18V86H16zm6 6h6v6h-6v-6z"/>
  <path d="M48 12h6v12h-6zm12 0h12v6H60zm-6 18h12v6H54zm12 6h6v12h-6zM48 44h12v6H48zm-36 4h12v6H12zm18 0h12v6H30zm-18 12h6v12h-6zm12 6h12v6H24zm24-10h18v18H48V56zm6 6v6h6v-6h-6zm18-14h12v6H72zm18 0h18v6H90zm-12 12h12v12H78zm18 6h12v12H96zM48 80h12v6H48zm18 0h6v18h-6zm12 6h18v6H78zm-30 12h12v12H48zm24 6h12v6H72zm18-6h18v12H90z"/>
</svg>"""

# Read raw HTML template and substitute tokens safely without f-string brace escaping!
template = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ACLC College Ormoc — Student Portal</title>
  <style>
%%FONTS_CSS%%

    :root {
      --font-sans: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --bg-app: #f4f7fc;
      --bg-card: #ffffff;
      --ink-navy: #0a1f44;
      --ink-body: #1f3354;
      --ink-muted: #70809b;
      --ink-subtle: #97a4ba;
      --navy-btn: #061b49;
      --blue-brand: #0c58d3;
      --blue-soft: #deecfd;
      --yellow-soft: #fef0cb;
      --peach-soft: #fbe0d2;
      --coral-logout: #fdc5bc;
      --coral-text: #c93d2b;
      --green-ok: #46a76c;
      --orange-miss: #d1643c;
      --border-light: #e5ecf6;
      --shadow-card: 0 8px 22px rgba(13, 35, 74, 0.055);
      --shadow-pill: 0 4px 12px rgba(13, 35, 74, 0.06);
      --bento-lime: #c8f94b;
      --bento-peach: #ffc599;
      --bento-sky: #a7d8ff;
      --bento-lavender: #d2c8ff;
      --bento-sand: #ebe6d8;
      --bento-dark: #131722;
    }

    *, *::before, *::after { box-sizing: border-box; }

    html {
      -webkit-text-size-adjust: 100%;
      text-size-adjust: 100%;
    }

    body {
      margin: 0;
      font-family: var(--font-sans);
      background: #e3eaf5;
      color: var(--ink-navy);
      min-block-size: 100dvh;
      display: flex;
      flex-direction: column;
    }

    img, svg { display: block; max-inline-size: 100%; }
    button, input, select { font: inherit; }

    /* Top Preview Switcher */
    .preview-toolbar {
      flex: 0 0 auto;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 0.38rem;
      padding: 0.5rem 0.75rem;
      background: #081838;
      color: #ffffff;
      z-index: 20;
    }

    .preview-toolbar__btn {
      appearance: none;
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(255, 255, 255, 0.08);
      color: #dbe7ff;
      padding: 0.35rem 0.72rem;
      min-block-size: 1.9rem;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: background 0.16s ease, color 0.16s ease;
    }

    .preview-toolbar__btn.is-selected {
      background: #1666e8;
      border-color: #5492fa;
      color: #ffffff;
    }

    .admin-floating-bar {
      flex: 0 0 auto;
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      padding: 0.45rem 0.85rem;
      background: var(--bento-dark);
      color: #ffffff;
      font-size: 0.74rem;
      font-weight: 700;
      z-index: 20;
    }

    body.is-admin-session .admin-floating-bar { display: flex; }
    .admin-floating-bar__badge { display: inline-flex; align-items: center; gap: 0.35rem; }
    .admin-floating-bar__pill {
      background: var(--bento-lime);
      color: #132200;
      padding: 0.14rem 0.48rem;
      border-radius: 999px;
      font-size: 0.64rem;
      font-weight: 800;
    }
    .admin-floating-bar__btn {
      appearance: none;
      border: 0;
      background: var(--bento-lime);
      color: #132200;
      font-size: 0.7rem;
      font-weight: 800;
      padding: 0.3rem 0.72rem;
      border-radius: 999px;
      cursor: pointer;
      white-space: nowrap;
    }

    /* ==========================================================
       ACLC LOGO LOCKUPS
       ========================================================== */
    .aclc-lockup {
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      flex-shrink: 0;
      user-select: none;
    }

    /* Profile keeps >= 48px lockup */
    .aclc-lockup--nav {
      block-size: 48px;
      min-block-size: 48px;
      color: var(--ink-navy);
    }
    .aclc-lockup--nav .aclc-lockup__emblem { block-size: 48px; inline-size: auto; object-fit: contain; }
    .aclc-lockup--nav .aclc-lockup__wordmark { block-size: 36px; inline-size: auto; }

    /* Home: smaller logo matching "Mabuhay, Juan" height in one row */
    .aclc-lockup--home {
      block-size: 32px;
      min-block-size: 32px;
      color: var(--ink-navy);
      gap: 0.26rem;
    }
    .aclc-lockup--home .aclc-lockup__emblem { block-size: 30px; inline-size: auto; object-fit: contain; }
    .aclc-lockup--home .aclc-lockup__wordmark { block-size: 24px; inline-size: auto; }

    /* Sign In black notch tab */
    .aclc-lockup--signin {
      block-size: 42px;
      color: #ffffff;
    }
    .aclc-lockup--signin .aclc-lockup__emblem { block-size: 38px; inline-size: auto; object-fit: contain; }
    .aclc-lockup--signin .aclc-lockup__wordmark { block-size: 31px; inline-size: auto; }

    /* ==========================================================
       STAGE & FIXED-HEADER / FIXED-BOTTOM-NAV SHELL
       ========================================================== */
    .screens-stage {
      flex: 1 1 auto;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(330px, 1fr));
      gap: 1.1rem;
      max-inline-size: 1960px;
      inline-size: 100%;
      padding: 1rem;
      margin-inline: auto;
    }

    body[data-view-mode="single"] {
      block-size: 100dvh;
      overflow: hidden;
    }

    body[data-view-mode="single"] .screens-stage {
      display: flex;
      justify-content: center;
      align-items: center;
      padding: 0.75rem 0;
      max-inline-size: none;
      min-block-size: 0;
      overflow: hidden;
    }

    body[data-view-mode="single"] .phone-screen {
      display: none;
      inline-size: 100%;
      max-inline-size: 420px;
      block-size: min(844px, 100%);
      border-radius: 1.55rem;
      overflow: hidden;
      box-shadow: 0 18px 48px rgba(7, 22, 52, 0.16);
    }

    body[data-view-mode="single"] .phone-screen.is-current {
      display: flex;
    }

    body[data-view-mode="all"] .phone-screen {
      block-size: 820px;
      overflow: hidden;
    }

    @media (max-width: 640px) {
      .preview-toolbar {
        padding: 0.4rem 0.42rem;
        gap: 0.28rem;
      }
      .preview-toolbar__btn {
        padding: 0.3rem 0.56rem;
        font-size: 0.68rem;
      }
      body[data-view-mode="single"] .screens-stage {
        padding: 0;
        align-items: stretch;
      }
      body[data-view-mode="single"] .phone-screen {
        max-inline-size: 100%;
        block-size: 100%;
        border-radius: 0;
        box-shadow: none;
      }
      .screens-stage {
        grid-template-columns: minmax(0, 1fr);
        padding: 0;
        gap: 0.85rem;
      }
      .phone-screen {
        border-radius: 0 !important;
      }
    }

    body.is-clean-audit .preview-toolbar { display: none; }
    body.is-clean-audit[data-view-mode="single"] .screens-stage {
      padding: 0;
      align-items: stretch;
    }
    body.is-clean-audit[data-view-mode="single"] .phone-screen {
      max-inline-size: 100%;
      block-size: 100%;
      border-radius: 0;
      box-shadow: none;
    }

    .phone-screen {
      container: screen / inline-size;
      display: flex;
      flex-direction: column;
      min-inline-size: 0;
      background: linear-gradient(180deg, #f6f9fd 0%, #edf2fa 100%);
      border-radius: 1.35rem;
      overflow: hidden;
      box-shadow: 0 12px 30px rgba(9, 25, 58, 0.09);
      position: relative;
    }

    /* Scrolling Header inside .screen-scroll (only bottom navbar stays fixed) */
    .screen-header {
      flex: 0 0 auto;
      background: transparent;
      padding: 0.72rem clamp(0.88rem, 4.3cqi, 1.08rem) 0.52rem;
    }

    /* Header + content between top and fixed bottom nav scroll together */
    .screen-scroll {
      flex: 1 1 auto;
      min-block-size: 0;
      overflow-y: auto;
      overflow-x: clip;
      -webkit-overflow-scrolling: touch;
      overscroll-behavior-y: contain;
    }

    .screen-scroll--flush {
      display: flex;
      flex-direction: column;
    }

    .screen-scroll--sid {
      display: flex;
      flex-direction: column;
      overflow-y: auto;
      overflow-x: hidden;
    }

    .screen-body {
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      gap: clamp(0.72rem, 3.5cqi, 0.92rem);
      padding: 0.25rem clamp(0.88rem, 4.3cqi, 1.08rem) 1.75rem;
      min-inline-size: 0;
    }

    /* ==========================================================
       SCREEN 1: SIGN IN (Black top bar 24% taller!)
       ========================================================== */
    .phone-screen--signin {
      background: #ffffff;
    }

    .signin-topbar {
      flex: 0 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      background: #050507;
      color: #ffffff;
      /* 24% taller than original ~45px */
      padding: 0.65rem 0.82rem;
      min-block-size: 56px;
      z-index: 5;
    }

    .signin-burger {
      appearance: none;
      border: 0;
      background: transparent;
      color: #ffffff;
      padding: 0.2rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .signin-burger svg { inline-size: 1.28rem; block-size: 1.28rem; }

    .signin-sem { text-align: end; line-height: 1.15; }
    .signin-sem__title { font-size: 0.7rem; font-weight: 700; color: #ffffff; }
    .signin-sem__meta { font-size: 0.54rem; color: rgba(255, 255, 255, 0.8); }

    .signin-hero {
      position: relative;
      flex: 0 0 auto;
      inline-size: 100%;
      aspect-ratio: 768 / 899;
      background: #183a6c;
      overflow: visible;
    }

    .signin-hero__img {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 100%;
      block-size: auto;
      min-block-size: 100%;
      display: block;
      z-index: 0;
      pointer-events: none;
    }

    .signin-hero__atmosphere {
      position: absolute;
      inset: 0;
      z-index: 1;
      background: linear-gradient(
        102deg,
        rgba(9, 43, 98, 0.64) 0%,
        rgba(15, 62, 132, 0.34) 44%,
        rgba(15, 62, 132, 0.0) 72%
      );
      pointer-events: none;
    }

    .signin-hero__lines {
      position: absolute;
      inset-block-start: 10%;
      inset-inline-start: -4%;
      inline-size: 56%;
      block-size: 72%;
      opacity: 0.28;
      z-index: 1;
      pointer-events: none;
    }

    .signin-black-notch {
      position: absolute;
      inset-block-start: -1px;
      inset-inline-start: 50%;
      transform: translateX(-50%);
      background: #050507;
      padding: 0.28rem 1.35rem 0.58rem;
      border-end-start-radius: 1.35rem;
      border-end-end-radius: 1.35rem;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 2;
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.22);
    }

    .signin-black-notch::before,
    .signin-black-notch::after {
      content: "";
      position: absolute;
      inset-block-start: 0;
      inline-size: 16px;
      block-size: 16px;
      background-repeat: no-repeat;
      background-size: 100% 100%;
      pointer-events: none;
    }
    .signin-black-notch::before {
      inset-inline-start: -15px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M0 0 H16 V16 A16 16 0 0 0 0 0 Z' fill='%23050507'/%3E%3C/svg%3E");
    }
    .signin-black-notch::after {
      inset-inline-end: -15px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M16 0 H0 V16 A16 16 0 0 1 16 0 Z' fill='%23050507'/%3E%3C/svg%3E");
    }

    .signin-hero__slogan {
      position: absolute;
      inset-inline-start: 5.5%;
      inset-block-end: 13%;
      margin: 0;
      display: flex;
      flex-direction: column;
      font-size: clamp(2.05rem, 11.2cqi, 2.75rem);
      font-weight: 800;
      line-height: 0.96;
      letter-spacing: -0.03em;
      color: #ffffff;
      text-shadow: 0 4px 16px rgba(5, 19, 49, 0.35);
      z-index: 1;
      pointer-events: none;
    }
    .signin-hero__slogan-gold { color: #f6c215; }

    .signin-card {
      position: relative;
      flex: 1 0 auto;
      display: flex;
      flex-direction: column;
      gap: 0.62rem;
      background: #ffffff;
      border-start-start-radius: 2.25rem;
      border-start-end-radius: 2.25rem;
      margin-block-start: -1.55rem;
      padding: 1.25rem 1.25rem 1.35rem;
      z-index: 2;
    }

    .signin-accent-bar {
      display: flex;
      inline-size: 48%;
      block-size: 0.24rem;
      border-radius: 999px;
      overflow: clip;
      margin-block-start: -1.36rem;
      margin-inline-start: 0.85rem;
      margin-block-end: 0.3rem;
    }
    .signin-accent-bar__red { flex: 52; background: #e31c25; }
    .signin-accent-bar__gold { flex: 28; background: #f4c414; }
    .signin-accent-bar__blue { flex: 20; background: #0d5bd9; }

    .signin-card__header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }

    .signin-title {
      margin: 0;
      font-size: clamp(1.34rem, 6.8cqi, 1.56rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      color: var(--ink-navy);
    }

    .signin-header-icons { display: inline-flex; align-items: center; gap: 0.45rem; color: #6b7b96; }
    .signin-mini-icon {
      appearance: none;
      border: 0;
      background: transparent;
      color: inherit;
      padding: 0;
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      inline-size: 1.75rem;
      block-size: 1.75rem;
      border-radius: 50%;
      cursor: pointer;
    }
    .signin-mini-icon svg { inline-size: 1.15rem; block-size: 1.15rem; }

    .notif-dot {
      position: absolute;
      inset-block-start: 0.16rem;
      inset-inline-end: 0.18rem;
      inline-size: 0.38rem;
      block-size: 0.38rem;
      border-radius: 50%;
      background: #e1262d;
    }

    .signin-form { display: flex; flex-direction: column; gap: 0.58rem; flex: 1 1 auto; }
    .field-group { display: flex; flex-direction: column; gap: 0.28rem; min-inline-size: 0; }
    .field-label { font-size: 0.76rem; font-weight: 700; color: var(--ink-navy); }

    .input-shell {
      display: flex;
      align-items: center;
      gap: 0.4rem;
      background: #fbfcfe;
      border: 1px solid #dce4f0;
      border-radius: 0.62rem;
      padding: 0.54rem 0.78rem;
      min-block-size: 2.42rem;
    }
    .input-shell:focus-within { border-color: #266ee8; box-shadow: 0 0 0 3px rgba(22, 102, 232, 0.12); }
    .input-shell input {
      flex: 1 1 auto;
      min-inline-size: 0;
      border: 0;
      outline: none;
      background: transparent;
      font-size: 0.8rem;
      color: var(--ink-navy);
    }
    .input-shell input::placeholder { color: #a0adbf; }

    .eye-btn {
      appearance: none;
      border: 0;
      background: transparent;
      color: #8b99b0;
      padding: 0.1rem;
      display: inline-flex;
      cursor: pointer;
      flex-shrink: 0;
    }
    .eye-btn svg { inline-size: 1.05rem; block-size: 1.05rem; }

    .forgot-row { display: flex; justify-content: flex-end; margin-block-start: -0.15rem; }
    .forgot-link {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.1rem 0;
      font-size: 0.7rem;
      font-weight: 600;
      color: #c23934;
      cursor: pointer;
    }

    .primary-navy-btn {
      appearance: none;
      border: 0;
      border-radius: 0.62rem;
      background: var(--navy-btn);
      color: #ffffff;
      font-size: 0.86rem;
      font-weight: 700;
      padding: 0.7rem 1.2rem;
      min-block-size: 2.65rem;
      inline-size: 100%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      box-shadow: 0 6px 16px rgba(6, 27, 73, 0.22);
      margin-block-start: auto;
    }

    .signin-corner-dots { display: flex; justify-content: flex-end; padding-block-start: 0.1rem; }
    .signin-corner-dots svg { inline-size: 1.45rem; block-size: 1.05rem; }

    /* ==========================================================
       SHARED TOP APP HEADER
       ========================================================== */
    .app-topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.45rem;
      min-inline-size: 0;
    }

    #screen-home .app-topbar {
      flex-wrap: nowrap;
      gap: 0.35rem;
    }

    .user-greet {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.48rem;
      min-inline-size: 0;
    }

    .user-greet__avatar {
      inline-size: 37px;
      block-size: 37px;
      border-radius: 50%;
      object-fit: cover;
      flex-shrink: 0;
      box-shadow: 0 3px 8px rgba(13, 35, 74, 0.1);
    }

    .user-greet__text {
      display: flex;
      flex-direction: column;
      line-height: 1.15;
      min-inline-size: 0;
    }

    .user-greet__hello { font-size: 0.72rem; font-weight: 500; color: var(--ink-muted); }
    .user-greet__name { font-size: 0.98rem; font-weight: 800; color: var(--ink-navy); }

    .topbar-right {
      display: flex;
      align-items: center;
      gap: 0.4rem;
      flex-shrink: 0;
      margin-inline-start: auto;
    }

    .icon-circle-btn {
      appearance: none;
      border: 0;
      background: #ffffff;
      color: var(--ink-navy);
      inline-size: 35px;
      block-size: 35px;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-shadow: var(--shadow-pill);
      cursor: pointer;
      flex-shrink: 0;
    }
    .icon-circle-btn svg { inline-size: 1.08rem; block-size: 1.08rem; }

    .page-heading {
      margin: 0.15rem 0 0.05rem;
      font-size: clamp(1.52rem, 8.4cqi, 1.86rem);
      font-weight: 800;
      line-height: 1.12;
      letter-spacing: -0.025em;
      color: var(--ink-navy);
    }

    .page-submeta {
      display: flex;
      align-items: center;
      gap: 0.32rem;
      margin: -0.18rem 0 0.05rem;
      font-size: 0.74rem;
      font-weight: 500;
      color: var(--ink-muted);
    }
    .page-submeta svg { inline-size: 0.88rem; block-size: 0.88rem; flex-shrink: 0; color: #8c9bb3; }

    /* ==========================================================
       HOME ("Your Day at ACLC") + 4-SLIDE CAROUSEL
       ========================================================== */
    .search-pill {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      background: #ffffff;
      border-radius: 999px;
      padding: 0.58rem 0.92rem;
      min-block-size: 2.52rem;
      box-shadow: var(--shadow-card);
    }
    .search-pill input {
      flex: 1 1 auto;
      min-inline-size: 0;
      border: 0;
      outline: none;
      background: transparent;
      font-size: 0.79rem;
      color: var(--ink-navy);
    }
    .search-pill input::placeholder { color: #9ba8bc; }
    .search-pill__btn {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.1rem;
      color: #7d8ca3;
      display: inline-flex;
      cursor: pointer;
      flex-shrink: 0;
    }
    .search-pill__btn svg { inline-size: 1rem; block-size: 1rem; }

    .quick-actions {
      display: flex;
      flex-wrap: wrap;
      flex-wrap: balance;
      justify-content: space-between;
      gap: 0.35rem 0.2rem;
      align-items: flex-start;
      padding-block: 0.15rem;
    }
    .quick-action {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.08rem 0.12rem;
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.34rem;
      cursor: pointer;
      min-inline-size: 0;
    }
    .quick-action__circle {
      position: relative;
      inline-size: 2.52rem;
      block-size: 2.52rem;
      border-radius: 50%;
      background: #ffffff;
      box-shadow: var(--shadow-pill);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #263c63;
    }
    .quick-action__circle svg { inline-size: 1.15rem; block-size: 1.15rem; }
    .quick-action__badge {
      position: absolute;
      inset-block-start: 0.08rem;
      inset-inline-end: 0.08rem;
      inline-size: 0.48rem;
      block-size: 0.48rem;
      border-radius: 50%;
      background: #e32b2b;
      border: 1.5px solid #ffffff;
    }
    .quick-action__badge.is-hidden { display: none; }
    .quick-action__label {
      font-size: clamp(0.55rem, 2.55cqi, 0.65rem);
      font-weight: 600;
      letter-spacing: -0.015em;
      color: var(--ink-body);
      text-align: center;
      line-height: 1.15;
      white-space: nowrap;
    }

    /* 4-Slide Swipeable Banner Carousel */
    .promo-carousel-wrap {
      position: relative;
      border-radius: 1rem;
      box-shadow: var(--shadow-card);
      overflow: hidden;
      background: #ffffff;
    }

    .promo-carousel-track {
      display: flex;
      overflow-x: auto;
      scroll-snap-type: x mandatory;
      scrollbar-width: none;
      -webkit-overflow-scrolling: touch;
      touch-action: pan-x pan-y;
      cursor: grab;
    }
    .promo-carousel-track::-webkit-scrollbar { display: none; }

    .promo-slide {
      flex: 0 0 100%;
      inline-size: 100%;
      scroll-snap-align: start;
      position: relative;
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      aspect-ratio: 16 / 9;
      background: #ffffff;
      cursor: pointer;
    }

    .promo-slide__img {
      grid-area: 1 / 1;
      inline-size: 100%;
      block-size: 100%;
      object-fit: cover;
      object-position: center;
      pointer-events: none;
      user-select: none;
    }

    .promo-slide__img--midterm {
      object-position: right center;
    }

    .promo-banner__copy {
      grid-area: 1 / 1;
      max-inline-size: 55%;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 0.25rem;
      padding: 0.82rem 0.4rem 0.82rem 0.86rem;
      z-index: 1;
      min-inline-size: 0;
    }
    .promo-banner__title-row { display: flex; align-items: flex-start; gap: 0.4rem; }
    .promo-banner__cal {
      inline-size: 1.38rem;
      block-size: 1.38rem;
      border-radius: 0.38rem;
      background: #eef4fd;
      color: #194a99;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      margin-block-start: 0.08rem;
    }
    .promo-banner__cal svg { inline-size: 0.92rem; block-size: 0.92rem; }
    .promo-banner__heading {
      margin: 0;
      font-size: clamp(0.76rem, 3.6cqi, 0.88rem);
      font-weight: 800;
      line-height: 1.2;
      color: var(--ink-navy);
    }
    .promo-banner__date {
      display: block;
      font-size: clamp(0.88rem, 4.1cqi, 1.02rem);
      font-weight: 800;
      color: #0f5ed7;
    }
    .promo-banner__rule {
      inline-size: 2.4rem;
      block-size: 0.14rem;
      border-radius: 99px;
      background: #efc229;
      margin-block: 0.12rem;
    }
    .promo-banner__note { margin: 0; font-size: 0.65rem; line-height: 1.3; color: #5d6e89; }

    /* Single Carousel Arrow: right on slides 0..2, left on last slide (3) */
    .promo-arrow-btn {
      position: absolute;
      inset-block-start: 50%;
      inset-inline-end: 0.5rem;
      inset-inline-start: auto;
      transform: translateY(-50%);
      appearance: none;
      border: 0;
      inline-size: 1.95rem;
      block-size: 1.95rem;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.9);
      color: var(--ink-navy);
      box-shadow: 0 4px 12px rgba(10, 31, 68, 0.2);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      z-index: 3;
      transition: transform 0.18s ease, background 0.18s ease;
    }
    .promo-arrow-btn:active { transform: translateY(-50%) scale(0.92); }
    .promo-arrow-btn.is-on-left {
      inset-block-start: 50%;
      inset-inline-start: 0.5rem;
      inset-inline-end: auto;
      transform: translateY(-50%);
    }
    .promo-arrow-btn.is-on-left:active { transform: translateY(-50%) scale(0.92); }
    .promo-arrow-btn svg {
      inline-size: 1rem;
      block-size: 1rem;
      transition: transform 0.2s ease;
    }
    .promo-arrow-btn.is-on-left svg { transform: rotate(180deg); }

    .promo-dots {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.34rem;
      margin-block-start: -0.15rem;
    }
    .promo-dot-btn {
      appearance: none;
      border: 0;
      padding: 0;
      block-size: 0.34rem;
      inline-size: 0.34rem;
      border-radius: 999px;
      background: #cbd6e8;
      cursor: pointer;
      transition: inline-size 0.22s ease, background-color 0.22s ease;
    }
    .promo-dot-btn.is-active { inline-size: 1.15rem; background: #0d5bd9; }

    /* +24px below Midterm banner dots before week calendar */
    .week-strip {
      margin-block-start: 24px;
      display: grid;
      grid-template-columns: repeat(7, minmax(0, 1fr));
      gap: 0.2rem;
      background: #ffffff;
      border-radius: 0.9rem;
      padding: 0.7rem 0.5rem;
      box-shadow: var(--shadow-card);
      text-align: center;
    }
    .week-day {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.1rem 0;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.32rem;
      min-inline-size: 0;
    }
    .week-day__dow { font-size: 0.62rem; font-weight: 600; color: var(--ink-muted); }
    .week-day__num {
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink-navy);
      min-inline-size: 1.68rem;
      min-block-size: 1.68rem;
      padding: 0.15rem 0.25rem;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: background 0.16s ease, color 0.16s ease;
    }
    .week-day.is-today .week-day__num { background: var(--navy-btn); color: #ffffff; }

    .dual-mini-cards {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(8.2rem, 1fr));
      gap: 0.5rem;
    }
    .mini-stat-card {
      appearance: none;
      border: 0;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.42rem;
      padding: 0.64rem 0.56rem;
      border-radius: 0.88rem;
      min-inline-size: 0;
    }
    .mini-stat-card--blue { background: var(--blue-soft); }
    .mini-stat-card--peach { background: var(--peach-soft); }
    .mini-stat-card__icon {
      inline-size: 1.82rem;
      block-size: 1.82rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      color: var(--ink-navy);
    }
    .mini-stat-card__icon svg { inline-size: 0.94rem; block-size: 0.94rem; }
    .mini-stat-card__body { flex: 1 1 auto; min-inline-size: 0; }
    .mini-stat-card__title {
      font-size: clamp(0.66rem, 3.1cqi, 0.74rem);
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.15;
      overflow-wrap: anywhere;
    }
    .mini-stat-card__sub { font-size: 0.63rem; font-weight: 600; color: #5b6d8a; margin-block-start: 0.08rem; }
    .mini-stat-card--peach .mini-stat-card__sub { color: #c25532; }
    .mini-stat-card__chev { inline-size: 0.74rem; block-size: 0.74rem; color: #5a6c88; flex-shrink: 0; }

    /* ==========================================================
       ACADEMICS / GRADES + SCROLLABLE 13-CLASS SCHEDULE
       ========================================================== */
    .kpi-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.65rem; }
    .kpi-card {
      appearance: none;
      border: 0;
      text-align: start;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
      padding: 0.9rem 0.86rem 0.94rem;
      border-radius: 0.95rem;
      min-inline-size: 0;
      box-shadow: 0 6px 16px rgba(13, 35, 74, 0.04);
    }
    .kpi-card--blue { background: #dcebfd; }
    .kpi-card--yellow { background: var(--yellow-soft); }
    .kpi-card__top { display: flex; align-items: center; justify-content: space-between; inline-size: 100%; }
    .kpi-card__badge {
      inline-size: 1.95rem;
      block-size: 1.95rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
    }
    .kpi-card__badge svg { inline-size: 1rem; block-size: 1rem; }
    .kpi-card__chev { inline-size: 0.85rem; block-size: 0.85rem; color: #566885; }
    .kpi-card__label { font-size: 0.75rem; font-weight: 600; color: #495d7d; }
    .kpi-card__value {
      font-size: clamp(1.48rem, 7.6cqi, 1.78rem);
      font-weight: 800;
      line-height: 1.05;
      color: var(--ink-navy);
      margin-block-start: -0.22rem;
    }

    .section-subtitle {
      margin: 0.22rem 0 -0.15rem;
      font-size: 0.94rem;
      font-weight: 800;
      color: var(--ink-navy);
    }

    .progress-card {
      background: #ffffff;
      border-radius: 1rem;
      padding: 1.08rem 0.45rem 0.95rem;
      box-shadow: var(--shadow-card);
      overflow: hidden;
    }
    .bars-viewport {
      inline-size: 100%;
      overflow-x: auto;
      overscroll-behavior-x: contain;
      scrollbar-width: none;
      -webkit-overflow-scrolling: touch;
      cursor: grab;
    }
    .bars-viewport::-webkit-scrollbar { display: none; }
    .bars-track { display: flex; align-items: flex-end; inline-size: 100%; }
    .bar-col {
      flex: 0 0 calc(100% / 3);
      inline-size: calc(100% / 3);
      padding-inline: 0.3rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.42rem;
      min-inline-size: 0;
      cursor: pointer;
      transition: opacity 500ms cubic-bezier(0.22, 1, 0.36, 1), transform 500ms cubic-bezier(0.22, 1, 0.36, 1);
    }
    .bar-Bubble {
      position: relative;
      background: #171b24;
      color: #ffffff;
      font-size: 0.7rem;
      font-weight: 800;
      padding: 0.22rem 0.56rem;
      border-radius: 999px;
      line-height: 1.1;
      transition: opacity 500ms ease, transform 500ms cubic-bezier(0.22, 1, 0.36, 1);
    }
    .bar-Bubble::after {
      content: "";
      position: absolute;
      inset-inline-start: 50%;
      inset-block-end: -0.22rem;
      transform: translateX(-50%);
      border-inline: 0.24rem solid transparent;
      border-block-start: 0.26rem solid #171b24;
    }
    .bar-track {
      inline-size: 2.8rem;
      max-inline-size: 100%;
      block-size: 9rem;
      border-radius: 999px;
      background: repeating-linear-gradient(-45deg, #f2f5fa, #f2f5fa 4px, #e9eef6 4px, #e9eef6 8px);
      display: flex;
      align-items: flex-end;
      padding: 0.16rem;
    }
    .bar-fill {
      inline-size: 100%;
      border-radius: 999px;
      transition: block-size 500ms cubic-bezier(0.22, 1, 0.36, 1);
    }
    .bar-fill--blue { background: linear-gradient(180deg, #8ec0fb 0%, #98c7fc 100%); }
    .bar-fill--yellow { background: linear-gradient(180deg, #ffd16b 0%, #ffd87d 100%); }
    .bar-fill--coral { background: linear-gradient(180deg, #ff9b76 0%, #ffa887 100%); }
    .bar-subject {
      font-size: 0.7rem;
      font-weight: 700;
      color: var(--ink-body);
      text-align: center;
      line-height: 1.2;
      min-block-size: 1.72rem;
      display: flex;
      align-items: flex-start;
      justify-content: center;
      max-inline-size: 100%;
      overflow-wrap: anywhere;
    }

    /* Scrollable Class Schedule List */
    .schedule-groups { display: flex; flex-direction: column; gap: 0.65rem; }
    .schedule-group-card {
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.55rem 0.78rem 0.3rem;
      box-shadow: var(--shadow-card);
    }
    .schedule-day-badge {
      display: inline-flex;
      align-items: center;
      background: #edf3fe;
      color: #0d4db8;
      font-size: 0.64rem;
      font-weight: 800;
      letter-spacing: 0.06em;
      padding: 0.2rem 0.55rem;
      border-radius: 999px;
      margin-block-end: 0.32rem;
    }
    .schedule-row {
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.6rem;
      padding: 0.54rem 0.38rem;
      border-block-end: 1px solid #eef2f8;
      border-radius: 0.5rem;
      min-inline-size: 0;
    }
    .schedule-row:last-child { border-block-end: none; }
    .schedule-row.is-next {
      background: #0b0d12;
      color: #ffffff;
      border-block-end-color: transparent;
      padding: 0.62rem 0.68rem;
      margin-block: 0.14rem;
    }
    .schedule-row.is-next .schedule-row__title {
      color: #ffffff;
    }
    .schedule-row.is-next .schedule-row__time {
      color: rgba(255, 255, 255, 0.78);
    }
    .schedule-row__info { flex: 1 1 auto; min-inline-size: 0; }
    .schedule-row__title {
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink-navy);
      line-height: 1.25;
      overflow-wrap: anywhere;
    }
    .schedule-row__time {
      font-size: 0.65rem;
      font-weight: 500;
      color: var(--ink-muted);
      margin-block-start: 0.1rem;
    }
    .schedule-row__room {
      flex: 0 0 auto;
      background: #f1f5fc;
      color: #214072;
      font-size: 0.62rem;
      font-weight: 800;
      padding: 0.2rem 0.48rem;
      border-radius: 0.42rem;
      white-space: nowrap;
    }
    .schedule-row.is-next .schedule-row__room {
      background: #ffffff;
      color: #0b0d12;
    }

    .action-banner-card {
      appearance: none;
      border: 0;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.65rem;
      background: #deecfd;
      border-radius: 0.95rem;
      padding: 0.7rem 0.76rem;
      min-inline-size: 0;
    }
    .action-banner-card--yellow { background: #fdf0c4; }
    .action-banner-card__icon {
      inline-size: 2.15rem;
      block-size: 2.15rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
      flex-shrink: 0;
    }
    .action-banner-card__icon svg { inline-size: 1.05rem; block-size: 1.05rem; }
    .action-banner-card__body { flex: 1 1 auto; min-inline-size: 0; }
    .action-banner-card__title {
      font-size: 0.8rem;
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.2;
      overflow-wrap: anywhere;
    }
    .action-banner-card__sub { font-size: 0.68rem; font-weight: 500; color: #5b6e8c; margin-block-start: 0.1rem; }
    .action-banner-card--yellow .action-banner-card__sub { color: #4f462c; }
    .action-banner-card__go {
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
      flex-shrink: 0;
    }
    .action-banner-card__go svg { inline-size: 0.9rem; block-size: 0.9rem; }

    /* ==========================================================
       STUDENT ID LANYARD WITH VERLET ROPE + PENDULUM SWAY
       ========================================================== */
    .phone-screen--student-id {
      background: linear-gradient(180deg, #f6f8fc 0%, #f1f5fb 100%);
    }

    .sid-body {
      position: relative;
      flex: 1 0 auto;
      display: flex;
      flex-direction: column;
      padding: 0 0 2.2rem;
      min-inline-size: 0;
      overflow-x: hidden;
    }

    .sid-top-stage {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 1.05rem;
      display: flex;
      flex-direction: column;
      padding-block-start: 1rem;
      pointer-events: none;
      z-index: 8;
    }

    .sid-back-btn {
      pointer-events: auto;
      appearance: none;
      border: 0;
      background: transparent;
      color: var(--ink-navy);
      padding: 0.35rem 0.35rem 0.35rem 0;
      inline-size: fit-content;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }
    .sid-back-btn svg { inline-size: 1.35rem; block-size: 1.35rem; }

    .sid-heading {
      margin: 0.65rem 0 0;
      font-size: clamp(1.48rem, 7.6cqi, 1.78rem);
      font-weight: 800;
      letter-spacing: -0.025em;
      color: var(--ink-navy);
      inline-size: fit-content;
      white-space: nowrap;
    }

    .sid-lanyard-rig {
      position: relative;
      flex: 0 0 584px;
      inline-size: 100%;
      block-size: 584px;
      min-block-size: 584px;
      margin-block-end: 0.35rem;
      touch-action: pan-y;
      user-select: none;
      overflow-x: visible;
      overflow-y: clip;
    }
    .sid-lanyard-rig:active { cursor: grabbing; }

    .sid-ribbon-canvas {
      position: absolute;
      inset: 0;
      inline-size: 100%;
      block-size: 100%;
      pointer-events: none;
      z-index: 2;
      filter: drop-shadow(0 6px 10px rgba(10, 26, 62, 0.14));
    }

    .sid-dring-img,
    .sid-hook-img {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 46px;
      block-size: auto;
      transform-origin: 50% 10px;
      pointer-events: none;
      user-select: none;
      will-change: transform;
      z-index: 4;
      filter: drop-shadow(0 3px 5px rgba(10, 26, 62, 0.2));
    }
    .sid-dring-img { clip-path: inset(0 0 59.5% 0); z-index: 3; }
    .sid-hook-img { clip-path: inset(38.5% 0 0 0); z-index: 5; }
    .sid-collar-loop {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 38px;
      block-size: auto;
      transform-origin: 50% 72%;
      pointer-events: none;
      user-select: none;
      will-change: transform;
      z-index: 6;
      filter: drop-shadow(0 2px 3px rgba(10, 26, 62, 0.22));
    }

    .sid-card-tilt-wrap {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 204px;
      transform-origin: 50% 19px;
      perspective: 1000px;
      will-change: transform;
      touch-action: none;
      z-index: 3;
      cursor: grab;
    }
    .sid-lanyard-rig:active .sid-card-tilt-wrap { cursor: grabbing; }

    .sid-card-3d {
      position: relative;
      inline-size: 100%;
      aspect-ratio: 252 / 420;
      transform-style: preserve-3d;
      -webkit-transform-style: preserve-3d;
      will-change: transform;
    }

    .sid-card-face {
      position: absolute;
      inset: 0;
      backface-visibility: hidden;
      -webkit-backface-visibility: hidden;
      border-radius: 0.95rem;
      overflow: clip;
      box-shadow: 0 14px 24px rgba(14, 32, 68, 0.14);
    }
    .sid-card-face--front { transform: rotateY(0deg); }
    .sid-card-face--front img { inline-size: 100%; block-size: 100%; object-fit: contain; pointer-events: none; }

    .sid-card-face--back {
      transform: rotateY(180deg);
      background: #ffffff;
      border: 1px solid #d9e3f2;
      padding: 1.5rem 0.9rem 0.9rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      text-align: center;
      color: var(--ink-navy);
    }
    .sid-back-slot {
      inline-size: 3.1rem;
      block-size: 0.72rem;
      border-radius: 999px;
      background: #eef3fa;
      border: 1px solid #d5e0f0;
      margin-inline: auto;
      margin-block-start: -0.65rem;
    }
    .sid-back-title { font-size: 0.66rem; font-weight: 800; letter-spacing: 0.04em; text-transform: uppercase; color: #0e4fb8; }
    .sid-back-box { background: #f5f8fd; border-radius: 0.6rem; padding: 0.55rem; font-size: 0.62rem; line-height: 1.38; color: var(--ink-body); }
    .sid-back-box strong { display: block; color: var(--ink-navy); font-size: 0.66rem; margin-block-end: 0.12rem; }
    .sid-back-note { font-size: 0.55rem; line-height: 1.32; color: var(--ink-muted); }

    .sid-footer-meta {
      position: relative;
      z-index: 6;
      flex: 0 0 auto;
      margin-block-start: auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.42rem;
      text-align: center;
      padding: 0.85rem 1.05rem 0.25rem;
    }
    .sid-flip-hint { margin: 0; font-size: 0.76rem; font-weight: 500; color: #8b96a8; }
    .sid-enrolled-status { margin: 0 0 0.45rem; font-size: 0.88rem; font-weight: 500; color: #2c3a52; }
    .sid-qr-outline-btn {
      appearance: none;
      background: transparent;
      border: 1.35px solid #2b67c5;
      color: #0e56c2;
      border-radius: 0.68rem;
      padding: 0.76rem 1.25rem;
      min-block-size: 2.85rem;
      inline-size: 100%;
      font-size: 0.88rem;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }

    /* ==========================================================
       REQUIREMENTS (Starts 0 of 5, Animated Gauge + Counter!)
       ========================================================== */
    .gauge-card {
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.85rem 0.5rem 1.05rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }
    .req-gauge-wrap { position: relative; inline-size: 100%; display: flex; flex-direction: column; align-items: center; }
    .req-gauge-svg { inline-size: 100%; block-size: auto; }
    .req-dot { transition: fill 0.16s ease; }
    .req-gauge-caption {
      margin-block-start: -4.45rem;
      max-inline-size: 11.2rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.16rem;
    }
    .req-gauge-count {
      font-size: 1.52rem;
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.05;
      display: inline-block;
      transition: transform 0.28s cubic-bezier(0.22, 1.4, 0.36, 1);
    }
    .req-gauge-count.is-pop { transform: scale(1.22); }
    .req-gauge-count span { font-size: 0.72em; font-weight: 700; }
    .req-gauge-title { font-size: 0.68rem; font-weight: 700; color: var(--ink-body); line-height: 1.18; }
    .req-gauge-sub { font-size: 0.61rem; color: var(--ink-muted); line-height: 1.18; }

    .checklist-card {
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.35rem 0.82rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
    }
    .checklist-row {
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.65rem;
      padding: 0.68rem 0.25rem;
      border-block-end: 1px solid #edf2f9;
      border-radius: 0.5rem;
      min-inline-size: 0;
      transition: background 0.35s ease;
    }
    .checklist-row.is-just-submitted { background: #e9f9ef; }
    .checklist-row:last-child { border-block-end: none; }
    .checklist-row__icon {
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      background: #f4f7fc;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #364b70;
      flex-shrink: 0;
    }
    .checklist-row__icon svg { inline-size: 0.95rem; block-size: 0.95rem; }
    .checklist-row__name { flex: 1 1 auto; min-inline-size: 0; font-size: 0.76rem; font-weight: 700; color: var(--ink-navy); }
    .checklist-row__status { font-size: 0.68rem; font-weight: 700; flex-shrink: 0; }
    .checklist-row__status--ok { color: var(--green-ok); }
    .checklist-row__status--missing { color: var(--orange-miss); }

    /* ==========================================================
       COUNCIL DUES (Official GCash SVG + 0 receipts at start)
       ========================================================== */
    .council-card {
      position: relative;
      background:
        radial-gradient(120% 90% at 38% 12%, rgba(86, 152, 255, 0.52) 0%, rgba(18, 78, 204, 0) 54%),
        linear-gradient(135deg, #06216b 0%, #093cb5 48%, #04257a 100%);
      color: #ffffff;
      border-radius: 1.05rem;
      padding: 1.05rem 1.05rem 1rem;
      box-shadow: 0 12px 26px rgba(7, 38, 122, 0.24);
      display: flex;
      flex-direction: column;
      gap: 0.32rem;
      overflow: clip;
    }
    .council-card::after {
      content: "";
      position: absolute;
      inset-block-start: -35%;
      inset-inline-start: 18%;
      inline-size: 95%;
      block-size: 130%;
      border-radius: 50%;
      background: radial-gradient(ellipse at center, rgba(135, 188, 255, 0.24) 0%, rgba(255, 255, 255, 0) 65%);
      transform: rotate(22deg);
      pointer-events: none;
    }
    .council-card__month {
      font-size: 0.68rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: rgba(226, 238, 255, 0.9);
      z-index: 1;
    }
    .council-card__amount {
      font-size: clamp(1.95rem, 9.8cqi, 2.35rem);
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 1.08;
      margin-block: 0.05rem 0.65rem;
      z-index: 1;
    }
    .council-card__footer {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      z-index: 1;
    }
    .council-card__student { font-size: 0.8rem; font-weight: 700; color: #ffffff; }

    .gcash-pay-btn {
      appearance: none;
      border: 0;
      background: #ffffff;
      color: #0b51c9;
      border-radius: 999px;
      padding: 0.48rem 0.86rem;
      min-block-size: 2.15rem;
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      font-size: 0.74rem;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 0 4px 12px rgba(0, 15, 60, 0.18);
      white-space: nowrap;
    }
    .gcash-logo-img {
      block-size: 1.05rem;
      inline-size: auto;
      object-fit: contain;
      flex-shrink: 0;
    }

    .dues-stepper-card {
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.78rem 0.85rem 0.68rem;
      box-shadow: var(--shadow-card);
    }
    .dues-stepper { display: flex; align-items: flex-start; justify-content: space-between; position: relative; }
    .dues-step {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0;
      cursor: pointer;
      flex: 0 0 auto;
      min-inline-size: 2.2rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.35rem;
      position: relative;
    }
    .dues-step__seg { flex: 1 1 0; block-size: 2px; background: #d7dfe9; margin-block-start: 0.64rem; }
    .dues-step__seg.is-paid { background: #0d2142; }
    .dues-step__node {
      inline-size: 1.32rem;
      block-size: 1.32rem;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: #ffffff;
      border: 2px solid #c6d0df;
      color: transparent;
      z-index: 1;
    }
    .dues-step.is-paid .dues-step__node { background: #0b1c38; border-color: #0b1c38; color: #ffffff; }
    .dues-step.is-due .dues-step__node { background: #ffffff; border-color: #d94a38; }
    .dues-step__node svg { inline-size: 0.76rem; block-size: 0.76rem; }
    .dues-step__label { font-size: 0.68rem; font-weight: 600; color: #7c899e; }
    .dues-step.is-paid .dues-step__label { color: var(--ink-navy); font-weight: 700; }
    .dues-step.is-due .dues-step__label { color: #d94a38; font-weight: 700; }

    .receipt-empty {
      padding: 1.05rem 0.45rem;
      text-align: center;
      font-size: 0.74rem;
      color: var(--ink-muted);
      line-height: 1.4;
    }
    .receipt-row {
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.68rem;
      padding: 0.7rem 0;
      border-block-end: 1px solid #edf2f9;
      min-inline-size: 0;
    }
    .receipt-row:last-child { border-block-end: none; }
    .receipt-row__icon {
      inline-size: 2rem;
      block-size: 2rem;
      border-radius: 50%;
      background: #f1f6fd;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #1f3c6d;
      flex-shrink: 0;
    }
    .receipt-row__icon svg { inline-size: 1rem; block-size: 1rem; }
    .receipt-row__body { flex: 1 1 auto; min-inline-size: 0; }
    .receipt-row__date { font-size: 0.8rem; font-weight: 800; color: var(--ink-navy); }
    .receipt-row__ref { font-size: 0.66rem; font-weight: 500; color: var(--ink-muted); margin-block-start: 0.08rem; }
    .receipt-row__amt { font-size: 0.82rem; font-weight: 800; color: var(--ink-navy); flex-shrink: 0; }
    .receipt-row__chev { inline-size: 0.82rem; block-size: 0.82rem; color: #4d5f7c; flex-shrink: 0; }

    /* ==========================================================
       PROFILE (With Change Photo!)
       ========================================================== */
    .profile-hero-card {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.72rem;
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.88rem 0.85rem;
      box-shadow: var(--shadow-card);
      min-inline-size: 0;
    }
    .profile-avatar-btn {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0;
      position: relative;
      cursor: pointer;
      flex-shrink: 0;
      border-radius: 50%;
    }
    .profile-hero-card__avatar {
      inline-size: 3.5rem;
      block-size: 3.5rem;
      border-radius: 50%;
      object-fit: cover;
    }
    .profile-hero-card__info { flex: 1 1 7.5rem; min-inline-size: 0; }
    .profile-hero-card__name { margin: 0; font-size: 0.92rem; font-weight: 800; color: var(--ink-navy); line-height: 1.2; }
    .profile-hero-card__meta { margin: 0.15rem 0 0; font-size: 0.66rem; font-weight: 500; color: var(--ink-muted); }
    .profile-hero-actions {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 0.34rem;
      flex-shrink: 0;
      margin-inline-start: auto;
    }
    .edit-pill-btn {
      appearance: none;
      border: 0;
      background: #e6f0fd;
      color: #1557c0;
      font-size: 0.7rem;
      font-weight: 700;
      padding: 0.34rem 0.76rem;
      min-block-size: 1.7rem;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      white-space: nowrap;
      cursor: pointer;
    }
    .change-photo-btn {
      appearance: none;
      border: 1px solid #d4e1f5;
      background: #f8fbff;
      color: #1e4280;
      font-size: 0.62rem;
      font-weight: 700;
      padding: 0.22rem 0.56rem;
      border-radius: 999px;
      white-space: nowrap;
      cursor: pointer;
    }

    .group-label { margin: 0.15rem 0 -0.25rem; font-size: 0.76rem; font-weight: 800; color: var(--ink-navy); }
    .list-group-card {
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.22rem 0.75rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
    }
    .list-item {
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.6rem;
      padding: 0.48rem 0;
      border-block-end: 1px solid #edf2f9;
      min-inline-size: 0;
    }
    .list-item:last-child { border-block-end: none; }
    .list-item__icon {
      inline-size: 1.65rem;
      block-size: 1.65rem;
      border-radius: 50%;
      background: #f4f7fc;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #4a5e80;
      flex-shrink: 0;
    }
    .list-item__icon svg { inline-size: 0.86rem; block-size: 0.86rem; }
    .list-item__content { flex: 1 1 auto; min-inline-size: 0; }
    .list-item__kicker { font-size: 0.58rem; font-weight: 500; color: var(--ink-muted); line-height: 1.1; }
    .list-item__val { font-size: 0.71rem; font-weight: 700; color: var(--ink-navy); line-height: 1.22; overflow-wrap: anywhere; }
    .list-item__chev { inline-size: 0.78rem; block-size: 0.78rem; color: #95a3b9; flex-shrink: 0; }

    .logout-pill-btn {
      appearance: none;
      border: 0;
      background: var(--coral-logout);
      color: var(--coral-text);
      border-radius: 0.85rem;
      padding: 0.54rem 0.75rem 0.54rem 0.95rem;
      min-block-size: 2.45rem;
      inline-size: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 0.84rem;
      font-weight: 800;
      cursor: pointer;
    }
    .logout-pill-btn__circle {
      inline-size: 1.65rem;
      block-size: 1.65rem;
      border-radius: 50%;
      background: #ffffff;
      color: var(--coral-text);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .logout-pill-btn__circle svg { inline-size: 0.86rem; block-size: 0.86rem; }

    /* ==========================================================
       6-BUTTON FIXED BOTTOM NAVBAR WITH SLIDING BLUE CIRCLE
       ========================================================== */
    .bottom-nav {
      --active-idx: 0;
      flex: 0 0 auto;
      position: relative;
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      align-items: end;
      background: #ffffff;
      padding: 0.42rem 0.12rem 0.48rem;
      margin-block-start: 0;
      box-shadow: 0 -4px 16px rgba(13, 35, 74, 0.055);
      z-index: 6;
      overflow: visible;
    }
    .bottom-nav__arch {
      position: absolute;
      inset-block-start: -1.12rem;
      inset-inline-start: calc((var(--active-idx) + 0.5) * (100% / 6));
      transform: translateX(-50%);
      inline-size: 5rem;
      block-size: 1.18rem;
      pointer-events: none;
      filter: drop-shadow(0 -3px 5px rgba(13, 35, 74, 0.045));
      transition: inset-inline-start 0.3s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .bottom-nav__item {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.06rem 0.02rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      gap: 0.22rem;
      color: #465775;
      cursor: pointer;
      min-inline-size: 0;
      position: relative;
      z-index: 1;
    }
    .bottom-nav__icon {
      inline-size: 1.45rem;
      block-size: 1.45rem;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.22s ease, box-shadow 0.22s ease, color 0.2s ease;
    }
    .bottom-nav__icon svg { inline-size: 1.2rem; block-size: 1.2rem; }
    .bottom-nav__item.is-active .bottom-nav__icon {
      inline-size: 2.58rem;
      block-size: 2.58rem;
      margin-block-start: -1.34rem;
      background: linear-gradient(180deg, #1364e2 0%, #094ec2 100%);
      color: #ffffff;
      box-shadow: 0 6px 14px rgba(11, 82, 205, 0.32);
    }
    .bottom-nav__item.is-active .bottom-nav__icon svg { inline-size: 1.26rem; block-size: 1.26rem; }
    .bottom-nav__label {
      font-size: clamp(7.5px, 2.2cqi, 10px);
      font-weight: 500;
      letter-spacing: -0.02em;
      line-height: 1.1;
      text-align: center;
      white-space: nowrap;
      color: #465775;
    }
    .bottom-nav__item.is-active .bottom-nav__label { color: var(--blue-brand); font-weight: 800; }

    /* ==========================================================
       SUB-PANELS & VIBRANT PURE-BLUR POP-UPS
       ========================================================== */
    .subpanel-overlay {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 60;
      background: rgba(255, 255, 255, 0.35);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      align-items: center;
      justify-content: center;
      padding: 0;
    }
    .subpanel-overlay.is-open { display: flex; }
    .subpanel-sheet {
      inline-size: 100%;
      max-inline-size: 420px;
      block-size: 100dvh;
      max-block-size: 860px;
      background: #f6f8fc;
      display: flex;
      flex-direction: column;
      box-shadow: 0 22px 60px rgba(12, 28, 64, 0.16);
      overflow: hidden;
    }
    @media (min-width: 641px) {
      .subpanel-sheet { block-size: 90dvh; border-radius: 1.45rem; border: 1px solid rgba(15, 35, 75, 0.08); }
    }
    .subpanel-header {
      flex: 0 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.6rem;
      padding: 0.85rem 1rem;
      background: #ffffff;
      border-block-end: 1px solid #e7edf7;
    }
    .subpanel-back {
      appearance: none;
      border: 0;
      background: #f1f5fc;
      color: var(--ink-navy);
      border-radius: 999px;
      padding: 0.42rem 0.78rem;
      font-size: 0.76rem;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      gap: 0.32rem;
      cursor: pointer;
    }
    .subpanel-back svg { inline-size: 0.95rem; block-size: 0.95rem; }
    .subpanel-title { margin: 0; font-size: 0.96rem; font-weight: 800; color: var(--ink-navy); }
    .subpanel-tag {
      background: var(--bento-dark);
      color: #ffffff;
      font-size: 0.62rem;
      font-weight: 800;
      padding: 0.2rem 0.52rem;
      border-radius: 999px;
      letter-spacing: 0.04em;
    }
    .subpanel-content { flex: 1 1 auto; overflow-y: auto; padding: 1rem; display: flex; flex-direction: column; gap: 0.85rem; }

    .vpopup-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 90;
      background: rgba(255, 255, 255, 0.24);
      backdrop-filter: blur(16px) saturate(1.12);
      -webkit-backdrop-filter: blur(16px) saturate(1.12);
      align-items: center;
      justify-content: center;
      padding: 1rem;
    }
    .vpopup-backdrop.is-open { display: flex; }
    .vpopup-card {
      inline-size: 100%;
      max-inline-size: 22.5rem;
      max-block-size: 88dvh;
      overflow-y: auto;
      background: #ffffff;
      border-radius: 1.35rem;
      border: 1.5px solid rgba(15, 35, 75, 0.09);
      box-shadow: 0 20px 54px rgba(15, 35, 75, 0.14);
      padding: 1.05rem;
      display: flex;
      flex-direction: column;
      gap: 0.8rem;
      animation: vpopIn 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }
    @keyframes vpopIn {
      from { opacity: 0; transform: scale(0.95) translateY(8px); }
      to { opacity: 1; transform: scale(1) translateY(0); }
    }
    .vpopup-top { display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; }
    .vpopup-brand { display: flex; align-items: center; gap: 0.45rem; font-size: 0.96rem; font-weight: 800; color: var(--ink-navy); }
    .vpopup-pill-badge {
      display: inline-flex;
      align-items: center;
      gap: 0.25rem;
      border: 1px solid #d7e0ee;
      background: #f8fafd;
      border-radius: 999px;
      padding: 0.16rem 0.52rem;
      font-size: 0.62rem;
      font-weight: 800;
      color: var(--ink-navy);
    }
    .vpopup-pill-badge span { background: var(--bento-dark); color: #ffffff; border-radius: 999px; padding: 0.08rem 0.36rem; font-size: 0.58rem; }
    .vpopup-close {
      appearance: none;
      border: 0;
      background: #f1f5fb;
      color: var(--ink-navy);
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      font-size: 0.9rem;
      font-weight: 800;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .bento-dark-strip {
      background: var(--bento-dark);
      color: #ffffff;
      border-radius: 0.95rem;
      padding: 0.72rem 0.82rem;
      display: flex;
      align-items: center;
      gap: 0.65rem;
    }
    .bento-dark-strip__orb {
      inline-size: 2.1rem;
      block-size: 2.1rem;
      border-radius: 50%;
      background: var(--bento-lime);
      color: #142200;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      flex-shrink: 0;
    }
    .bento-dark-strip__body { flex: 1 1 auto; min-inline-size: 0; }
    .bento-dark-strip__title { font-size: 0.8rem; font-weight: 800; }
    .bento-dark-strip__sub { font-size: 0.64rem; color: rgba(255, 255, 255, 0.74); margin-block-start: 0.08rem; }
    .bento-dark-strip__tag {
      background: var(--bento-lime);
      color: #122000;
      font-size: 0.58rem;
      font-weight: 800;
      padding: 0.18rem 0.45rem;
      border-radius: 0.35rem;
      text-transform: uppercase;
      flex-shrink: 0;
    }

    .bento-digits { display: inline-flex; align-items: center; gap: 0.22rem; }
    .bento-digit {
      background: var(--bento-dark);
      color: var(--bento-lime);
      font-size: 0.92rem;
      font-weight: 800;
      padding: 0.18rem 0.42rem;
      border-radius: 0.35rem;
      font-variant-numeric: tabular-nums;
    }

    .bento-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.58rem; }
    .bento-tile {
      appearance: none;
      border: 0;
      text-align: start;
      border-radius: 1rem;
      padding: 0.78rem;
      display: flex;
      flex-direction: column;
      gap: 0.48rem;
      min-inline-size: 0;
      cursor: pointer;
      transition: transform 0.14s ease;
    }
    .bento-tile:active { transform: scale(0.98); }
    .bento-tile--lime { background: var(--bento-lime); color: #162404; }
    .bento-tile--peach { background: var(--bento-peach); color: #2f1606; }
    .bento-tile--sky { background: var(--bento-sky); color: #082446; }
    .bento-tile--lavender { background: var(--bento-lavender); color: #1c1447; }
    .bento-tile--sand { background: var(--bento-sand); color: #26231c; }
    .bento-tile__icon {
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.92);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 0.85rem;
      font-weight: 800;
      color: #131722;
    }
    .bento-tile__title { font-size: 0.8rem; font-weight: 800; line-height: 1.18; }
    .bento-tile__sub { font-size: 0.63rem; opacity: 0.82; line-height: 1.28; }

    .bento-form-card {
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.85rem;
      border: 1px solid #e4ecf7;
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
    }
    .bento-input-row { display: flex; flex-wrap: wrap; gap: 0.45rem; }

    /* Short rectangle inputs in column forms — never stretch tall! */
    .bento-field-label {
      font-size: 0.68rem;
      font-weight: 700;
      color: #415575;
      margin-block-end: -0.26rem;
    }
    .bento-input {
      flex: 0 0 auto;
      inline-size: 100%;
      block-size: 2.3rem;
      min-block-size: 2.3rem;
      min-inline-size: 0;
      border: 1px solid #d5e0f0;
      border-radius: 0.48rem;
      padding: 0.4rem 0.68rem;
      font-size: 0.78rem;
      color: var(--ink-navy);
      background: #fbfcfe;
    }
    .bento-input-row > .bento-input {
      flex: 1 1 7rem;
      inline-size: auto;
    }

    .bento-action-btn {
      appearance: none;
      border: 0;
      border-radius: 0.62rem;
      background: var(--bento-dark);
      color: #ffffff;
      font-size: 0.78rem;
      font-weight: 800;
      padding: 0.58rem 0.95rem;
      min-block-size: 2.35rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.35rem;
    }
    .bento-action-btn--lime { background: var(--bento-lime); color: #132200; }
    .bento-action-btn--blue { background: #0d5bd9; color: #ffffff; }

    .avatar-swatch-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 0.5rem;
    }
    .avatar-swatch {
      appearance: none;
      border: 2px solid #e2eaf6;
      background: #ffffff;
      border-radius: 0.75rem;
      padding: 0.35rem;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.25rem;
      font-size: 0.6rem;
      font-weight: 700;
      color: var(--ink-body);
    }
    .avatar-swatch img { inline-size: 2.75rem; block-size: 2.75rem; border-radius: 50%; object-fit: cover; }

    .toggle-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.6rem;
      padding-block: 0.45rem;
      border-block-end: 1px solid #eef2f9;
      font-size: 0.78rem;
      font-weight: 700;
    }
    .toggle-row:last-child { border-block-end: none; }
    .pill-switch {
      appearance: none;
      border: 0;
      inline-size: 2.55rem;
      block-size: 1.42rem;
      border-radius: 999px;
      background: #cbd5e6;
      position: relative;
      cursor: pointer;
      transition: background 0.18s ease;
      flex-shrink: 0;
    }
    .pill-switch::after {
      content: "";
      position: absolute;
      inset-block-start: 0.16rem;
      inset-inline-start: 0.18rem;
      inline-size: 1.1rem;
      block-size: 1.1rem;
      border-radius: 50%;
      background: #ffffff;
      transition: transform 0.18s ease;
    }
    .pill-switch.is-on { background: #1463e0; }
    .pill-switch.is-on::after { transform: translateX(1.1rem); }

    /* ==========================================================
       FRONT-END FIXES, DARK THEME & MICRO-ANIMATIONS (A–O)
       ========================================================== */
    :root {
      --ease: ease-in-out;
      --nav-bg: #ffffff;
      --surface-bg: #f4f7fc;
      --card-bg: #ffffff;
      --border-soft: #e4ecf7;
    }

    /* Full-bleed single-app viewport (no top preview toolbar) */
    .preview-toolbar { display: none !important; }
    .screens-stage {
      position: relative;
      padding-block: 0 !important;
      min-block-size: 100dvh;
    }

    /* Micro-animation A: Any button shrinks to 96% on press (100ms) */
    button {
      transition: transform 100ms var(--ease);
    }
    button:active:not(:disabled) {
      transform: scale(0.96);
    }

    /* Item 21: Light dim backdrop instead of heavy blur */
    .vpopup-backdrop {
      background: rgba(10, 22, 46, 0.28) !important;
      backdrop-filter: none !important;
      -webkit-backdrop-filter: none !important;
      transition: opacity 200ms var(--ease);
    }
    .subpanel-overlay {
      background: rgba(10, 22, 46, 0.28) !important;
      backdrop-filter: none !important;
      -webkit-backdrop-filter: none !important;
    }
    .vpopup-card.is-sheet {
      align-self: flex-end;
      border-radius: 1.45rem 1.45rem 0 0;
      max-inline-size: 26rem;
      margin-block-end: -1rem;
      padding-block-end: 1.5rem;
      animation: sheetSlideUp 350ms var(--ease) forwards;
    }
    .vpopup-card.is-sheet.is-closing {
      animation: sheetSlideDown 260ms var(--ease) forwards;
    }
    @keyframes sheetSlideUp {
      from { opacity: 0; transform: translateY(100%); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes sheetSlideDown {
      from { opacity: 1; transform: translateY(0); }
      to { opacity: 0; transform: translateY(100%); }
    }

    /* Item 1 & Micro-animation M: Sign In fits screen + sticky scroll logo in topbar */
    .phone-screen--signin .signin-topbar {
      position: sticky;
      top: 0;
      z-index: 12;
      min-block-size: 3.45rem;
      padding-block: 0.5rem;
    }
    .signin-topbar__logo {
      position: absolute;
      inset-inline-start: 50%;
      inset-block-start: 50%;
      transform: translate(-50%, -50%) scale(0.72);
      opacity: 0;
      pointer-events: none;
      will-change: transform, opacity;
    }
    /* Curvy 2.25rem top corners + smooth fast-to-slow 760ms slide-up entrance */
    .phone-screen--signin.is-current .signin-card {
      animation: signinPanelSlideUp 760ms cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    @keyframes signinPanelSlideUp {
      from { transform: translateY(100%); opacity: 0.15; }
      to { transform: translateY(0); opacity: 1; }
    }
    .phone-screen--signin .signin-black-notch {
      transform-origin: 50% 0%;
      will-change: transform, opacity;
    }

    /* Item 7 & Micro-animation B: 3-item shared Bottom Nav with sliding blue circle & notch */
    .bottom-nav {
      --active-idx: 0;
      position: fixed;
      inset-block-end: 0;
      inset-inline-start: 50%;
      transform: translateX(-50%);
      inline-size: 100%;
      max-inline-size: 430px;
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      align-items: end;
      background: var(--nav-bg);
      padding: 0.46rem 0 calc(0.5rem + env(safe-area-inset-bottom, 0px));
      box-shadow: 0 -4px 18px rgba(13, 35, 74, 0.08);
      z-index: 30;
      overflow: visible;
      transition: transform 240ms var(--ease), opacity 200ms var(--ease), background-color 280ms var(--ease);
    }
    .bottom-nav.is-hidden,
    body.is-keyboard-open .bottom-nav {
      transform: translate(-50%, 135%);
      opacity: 0;
      pointer-events: none;
    }
    .bottom-nav__arch {
      position: absolute;
      inset-block-start: -1.12rem;
      inset-inline-start: calc((var(--active-idx) + 0.5) * (100% / 3));
      transform: translateX(-50%);
      inline-size: 5.4rem;
      block-size: 1.18rem;
      pointer-events: none;
      filter: drop-shadow(0 -3px 5px rgba(13, 35, 74, 0.045));
      transition: inset-inline-start 300ms var(--ease);
    }
    .bottom-nav__orb {
      position: absolute;
      inset-block-start: -0.92rem;
      inset-inline-start: calc((var(--active-idx) + 0.5) * (100% / 3));
      transform: translateX(-50%);
      inline-size: 2.68rem;
      block-size: 2.68rem;
      border-radius: 50%;
      background: linear-gradient(180deg, #1364e2 0%, #094ec2 100%);
      box-shadow: 0 6px 14px rgba(11, 82, 205, 0.34);
      pointer-events: none;
      z-index: 1;
      transition: inset-inline-start 300ms var(--ease);
    }
    .bottom-nav__item {
      z-index: 2;
      padding: 0.1rem 0;
      inline-size: 100%;
      justify-self: center;
    }
    .bottom-nav__icon {
      position: relative;
      inline-size: 1.5rem;
      block-size: 1.5rem;
      background: transparent !important;
      box-shadow: none !important;
      margin: 0 !important;
      transform: translateY(0);
      transition: transform 300ms var(--ease), color 220ms var(--ease);
    }
    .bottom-nav__item.is-active .bottom-nav__icon {
      inline-size: 1.5rem !important;
      block-size: 1.5rem !important;
      margin: 0 !important;
      background: transparent !important;
      box-shadow: none !important;
      color: #ffffff !important;
      transform: translateY(-0.86rem);
    }
    .bottom-nav__label {
      font-size: 0.68rem !important;
      margin-block-start: 0.14rem;
    }
    /* Reserve space at bottom of 3 main screens for shared fixed bottom nav */
    #screen-home .screen-scroll,
    #screen-student-id .screen-scroll,
    #screen-profile .screen-scroll {
      padding-block-end: 4.8rem;
    }

    /* Subpage Back button (Academics, Requirements, Council Dues) */
    .subpage-back-btn {
      appearance: none;
      border: 0;
      background: rgba(13, 91, 217, 0.09);
      color: var(--ink-navy);
      border-radius: 999px;
      padding: 0.42rem 0.78rem 0.42rem 0.56rem;
      display: inline-flex;
      align-items: center;
      gap: 0.34rem;
      font-size: 0.78rem;
      font-weight: 700;
      cursor: pointer;
    }
    .subpage-back-btn svg { inline-size: 1.05rem; block-size: 1.05rem; }

    /* Micro-animation C: Shortcut to page circular expansion */
    .shortcut-morph-layer {
      position: fixed;
      inset: 0;
      z-index: 55;
      pointer-events: none;
      opacity: 0;
      background: var(--surface-bg);
      clip-path: circle(0px at 50% 50%);
      transition: clip-path 350ms var(--ease), opacity 180ms var(--ease);
    }
    .shortcut-morph-layer.is-active {
      opacity: 1;
    }
    @keyframes pageContentSlideUp {
      from { opacity: 0; transform: translateY(16px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .phone-screen.is-entering .screen-body {
      animation: pageContentSlideUp 260ms var(--ease) both;
    }

    /* Micro-animation D: Bell Notification Dropdown */
    .icon-circle-btn.js-bell-btn { position: relative; }
    .bell-dot {
      position: absolute;
      inset-block-start: 0.42rem;
      inset-inline-end: 0.46rem;
      inline-size: 0.44rem;
      block-size: 0.44rem;
      border-radius: 50%;
      background: #e3242b;
      border: 1.5px solid #ffffff;
    }
    .notif-dropdown-backdrop {
      position: fixed;
      inset: 0;
      z-index: 64;
      background: rgba(10, 22, 46, 0.28);
      backdrop-filter: none;
      -webkit-backdrop-filter: none;
      opacity: 0;
      pointer-events: none;
      transition: opacity 250ms ease-out;
    }
    .notif-dropdown-backdrop.is-open {
      opacity: 1;
      pointer-events: auto;
    }
    .notif-dropdown {
      position: fixed;
      z-index: 65;
      left: 16px;
      right: 16px;
      max-inline-size: calc(430px - 32px);
      margin-inline: auto;
      background: #ffffff;
      border-radius: 22px;
      padding: 22px;
      box-shadow: 0 18px 44px rgba(10, 24, 56, 0.16);
      transform-origin: top right;
      opacity: 0;
      transform: scale(0.9);
      pointer-events: none;
      transition: transform 250ms ease-out, opacity 250ms ease-out;
    }
    .notif-dropdown.is-open {
      opacity: 1;
      transform: scale(1);
      pointer-events: auto;
    }
    .notif-dropdown__pointer {
      position: absolute;
      top: -6px;
      right: 18px;
      width: 14px;
      height: 14px;
      background: inherit;
      transform: rotate(45deg);
      border-radius: 2px 0 0 0;
      pointer-events: none;
    }
    .notif-dropdown__count {
      font-size: 22px;
      font-weight: 800;
      line-height: 1.2;
      letter-spacing: -0.02em;
      color: #0a1f44;
      margin-block-end: 6px;
    }
    body.theme-dark .notif-dropdown__count { color: #edf3ff; }
    .notif-dropdown__list {
      display: flex;
      flex-direction: column;
    }
    .notif-row {
      display: grid;
      grid-template-columns: 44px minmax(0, 1fr);
      column-gap: 14px;
      align-items: baseline;
      padding: 13px 0;
      background: transparent;
      border: 0;
      text-align: start;
      width: 100%;
      cursor: pointer;
      opacity: 0;
      transform: translateY(-8px);
      transition: transform 220ms var(--ease), opacity 220ms var(--ease);
    }
    .notif-dropdown.is-open .notif-row.is-shown {
      opacity: 1;
      transform: translateY(0);
    }
    .notif-row--divider {
      border-block-start: 1px solid #e9eef6;
    }
    body.theme-dark .notif-row--divider {
      border-block-start-color: #24324d;
    }
    .notif-row__time {
      font-size: 12px;
      font-weight: 500;
      color: #8a96aa;
      white-space: nowrap;
    }
    .notif-row__text {
      min-inline-size: 0;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .notif-row__title {
      font-size: 15px;
      font-weight: 700;
      line-height: 1.3;
      color: #0a1f44;
    }
    body.theme-dark .notif-row__title { color: #edf3ff; }
    .notif-row__sub {
      font-size: 14px;
      font-weight: 400;
      line-height: 1.35;
      color: #6c7a91;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    body.theme-dark .notif-row__sub { color: #94a7c6; }
    .notif-row.is-read .notif-row__title {
      font-weight: 400;
      color: #8a96aa;
    }

    /* Item 3 & Micro-animation E: Inline expandable Calendar + Schedule under it */
    .home-cal-shell {
      display: flex;
      flex-direction: column;
      background: var(--card-bg);
      border-radius: 1.05rem;
      padding: 0.52rem 0.55rem;
      box-shadow: var(--shadow-card);
      transition: background-color 280ms var(--ease);
    }
    .home-cal-shell .week-strip {
      margin-block-start: 0 !important;
      padding: 0 !important;
      background: transparent !important;
      box-shadow: none !important;
      max-block-size: 5rem;
      opacity: 1;
      overflow: hidden;
      transition: max-block-size 280ms var(--ease), opacity 200ms var(--ease);
    }
    .home-cal-shell.is-expanded .week-strip {
      max-block-size: 0;
      opacity: 0;
      pointer-events: none;
    }
    .inline-cal-panel {
      display: grid;
      grid-template-rows: 0fr;
      opacity: 0;
      transition: grid-template-rows 350ms var(--ease), opacity 250ms var(--ease), margin-block-start 350ms var(--ease);
    }
    .inline-cal-panel > * { overflow: hidden; }
    .home-cal-shell.is-expanded .inline-cal-panel {
      grid-template-rows: 1fr;
      opacity: 1;
      margin-block-start: 0;
    }
    .inline-cal-inner {
      overflow: hidden;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }
    .inline-cal-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-inline: 0.25rem;
    }
    .inline-cal-month { font-size: 0.8rem; font-weight: 800; color: var(--ink-navy); }
    .inline-cal-close {
      appearance: none;
      border: 0;
      background: #0a101d;
      color: #ffffff;
      border-radius: 999px;
      padding: 0.28rem 0.72rem;
      font-size: 0.68rem;
      font-weight: 700;
      cursor: pointer;
    }
    .inline-cal-dows {
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      text-align: center;
      font-size: 0.62rem;
      font-weight: 700;
      color: var(--ink-muted);
    }
    .inline-cal-grid-wrap { position: relative; }
    .cal-active-pill {
      position: absolute;
      inline-size: 32px;
      block-size: 32px;
      border-radius: 50%;
      background: #0a1f44;
      pointer-events: none;
      z-index: 0;
      transition: transform 280ms var(--ease), opacity 200ms var(--ease);
      opacity: 0;
    }
    .inline-cal-grid {
      position: relative;
      z-index: 1;
      display: grid;
      grid-template-columns: repeat(7, 1fr);
      gap: 0.14rem;
    }
    .cal-cell {
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 32px;
      block-size: 32px;
      justify-self: center;
      align-self: center;
      border-radius: 50%;
      font-size: 0.72rem;
      font-weight: 700;
      color: var(--ink-navy);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: color 200ms var(--ease);
    }
    .cal-cell.is-muted { opacity: 0.32; }
    .cal-cell.is-today-ring { box-shadow: inset 0 0 0 1.8px #0d5bd9; }
    .cal-cell.is-selected { color: #ffffff; }
    .cal-cell { position: relative; }
    .cal-cell.has-events::after {
      content: "";
      position: absolute;
      inset-block-end: 2px;
      inset-inline-start: 50%;
      transform: translateX(-50%);
      inline-size: 4px;
      block-size: 4px;
      border-radius: 50%;
      background: #0d5bd9;
      pointer-events: none;
    }
    .cal-cell.has-events.is-selected::after { background: #ffffff; }

    /* Flat editorial timeline under month grid (zero nested boxes / div-in-a-div) */
    .inline-cal-sched {
      border-block-start: 1px solid var(--border-soft);
      margin-block-start: 4px;
      padding-block-start: 12px;
      display: flex;
      flex-direction: column;
    }
    .inline-cal-sched__head {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      padding-inline: 2px;
      margin-block-end: 4px;
    }
    .inline-cal-sched__title { font-size: 13px; font-weight: 800; color: var(--ink-navy); }
    .inline-cal-sched__count { font-size: 11.5px; font-weight: 600; color: var(--ink-muted); }
    .inline-cal-row {
      display: grid;
      grid-template-columns: 74px minmax(0, 1fr);
      column-gap: 10px;
      align-items: start;
      padding: 9px 2px;
      border-block-start: 1px solid var(--border-soft);
      background: transparent;
      animation: schedSlideUp 200ms var(--ease) both;
    }
    .inline-cal-row:first-of-type { border-block-start: 0; }
    .inline-cal-row__time {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 11.5px;
      font-weight: 600;
      color: var(--ink-muted);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
      padding-block-start: 1px;
    }
    .inline-cal-row__dot {
      inline-size: 6px;
      block-size: 6px;
      border-radius: 50%;
      background: #0d5bd9;
      flex-shrink: 0;
    }
    .inline-cal-row__body { min-inline-size: 0; display: flex; flex-direction: column; gap: 1px; }
    .inline-cal-row__subj { font-size: 13px; font-weight: 700; color: var(--ink-navy); line-height: 1.3; }
    .inline-cal-row__meta { font-size: 11.5px; font-weight: 500; color: var(--ink-muted); line-height: 1.3; }
    .inline-cal-empty {
      padding: 10px 2px 4px;
      font-size: 12.5px;
      font-weight: 500;
      color: var(--ink-muted);
    }
    @keyframes schedSlideUp {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }

    /* Item 5: Inline Search Results Box */
    .search-results-box {
      display: none;
      flex-direction: column;
      gap: 0.32rem;
      background: var(--card-bg);
      border: 1px solid var(--border-soft);
      border-radius: 0.9rem;
      padding: 0.5rem;
      box-shadow: 0 10px 24px rgba(10, 24, 56, 0.1);
      margin-block-start: -0.25rem;
    }
    .search-results-box.is-open { display: flex; }
    .search-result-item {
      appearance: none;
      border: 0;
      background: #f5f8fd;
      border-radius: 0.62rem;
      padding: 0.5rem 0.68rem;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      color: var(--ink-navy);
      font-size: 0.74rem;
      font-weight: 700;
    }
    .search-result-item small { font-size: 0.64rem; font-weight: 600; color: var(--ink-muted); }
    .search-no-results {
      text-align: center;
      padding: 0.68rem 0.4rem;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--ink-muted);
    }

    /* Item 4 & Micro-animation F: Promo dots stretching pill indicator (4 distinct dots, dead-center pill) */
    .promo-dots {
      position: relative;
      display: inline-flex !important;
      align-items: center;
      justify-content: center;
      gap: 0.72rem !important;
      margin-inline: auto;
      padding-inline: 0.4rem;
    }
    .promo-dot-btn {
      inline-size: 0.42rem !important;
      block-size: 0.42rem !important;
      border-radius: 50% !important;
      background: rgba(13, 91, 217, 0.24) !important;
      padding: 0 !important;
      flex: 0 0 auto;
    }
    .promo-dots__pill {
      position: absolute;
      inset-block-start: 50%;
      inset-inline-start: 0;
      block-size: 0.44rem;
      inline-size: 0.95rem;
      border-radius: 999px;
      background: #0d5bd9;
      transform: translate(-50%, -50%);
      pointer-events: none;
      transition: left 420ms var(--ease), inline-size 240ms var(--ease);
      z-index: 2;
    }

    /* Item 10 & Micro-animation G: Student ID Tap-to-Focus upright with QR */
    .sid-lanyard-rig .sid-ribbon-canvas,
    .sid-lanyard-rig .sid-dring-img,
    .sid-lanyard-rig .sid-hook-img,
    .sid-lanyard-rig .sid-collar-loop {
      transition: opacity 250ms var(--ease);
    }
    .sid-lanyard-rig.is-focused .sid-ribbon-canvas,
    .sid-lanyard-rig.is-focused .sid-dring-img,
    .sid-lanyard-rig.is-focused .sid-hook-img,
    .sid-lanyard-rig.is-focused .sid-collar-loop {
      opacity: 0;
      pointer-events: none;
    }
    .sid-card-tilt-wrap.is-focus-anim {
      transition: transform 400ms var(--ease) !important;
    }
    .sid-card-3d.is-focus-anim {
      transition: transform 400ms var(--ease) !important;
    }

    /* Items 11, 12, 13 & Micro-animations J, K: Dues green sweep + GCash InstaPay + Check circle */
    .dues-step__seg {
      position: relative;
      overflow: hidden;
      background: #d7dfe9;
    }
    .dues-step__seg-fill {
      position: absolute;
      inset: 0;
      background: #0d2142;
      transform-origin: left center;
      transform: scaleX(0);
      transition: transform 400ms var(--ease), background-color 450ms var(--ease);
    }
    .dues-step__seg.is-paid .dues-step__seg-fill { transform: scaleX(1); }
    .dues-stepper.is-all-paid .dues-step__seg-fill { background: #16a34a; }
    .dues-stepper.is-all-paid .dues-step.is-paid .dues-step__node {
      background: #16a34a;
      border-color: #16a34a;
      transition: background-color 400ms var(--ease), border-color 400ms var(--ease);
    }
    .dues-stepper.is-all-paid .dues-step.is-paid .dues-step__label { color: #15803d; }

    .gcash-instapay-box {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.42rem;
      background: #f5f8fd;
      border: 1px solid #dce6f5;
      border-radius: 1rem;
      padding: 0.85rem 0.9rem 0.72rem;
      position: relative;
    }
    .gcash-instapay-badge {
      font-size: 0.64rem;
      font-weight: 800;
      letter-spacing: 0.04em;
      color: #0b51c9;
      background: #e5f0ff;
      padding: 0.16rem 0.55rem;
      border-radius: 999px;
    }
    .gcash-instapay-qr {
      inline-size: 8.6rem;
      block-size: 8.6rem;
      padding: 0.4rem;
      background: #ffffff;
      border-radius: 0.72rem;
      border: 1px solid #dce6f5;
      position: relative;
    }
    .gcash-instapay-qr svg { inline-size: 100%; block-size: 100%; opacity: 0.88; }
    .gcash-instapay-amt {
      position: absolute;
      inset-inline-end: 0.72rem;
      inset-block-end: 0.52rem;
      font-size: 0.74rem;
      font-weight: 800;
      color: var(--ink-navy);
    }

    /* Circle-check morphing button (Micro-animations I & J) */
    .btn-morph-circle {
      transition: inline-size 300ms var(--ease), border-radius 300ms var(--ease), background-color 250ms var(--ease), padding 300ms var(--ease) !important;
      margin-inline: auto;
    }
    .btn-morph-circle.is-checking {
      inline-size: 2.7rem !important;
      min-inline-size: 2.7rem !important;
      block-size: 2.7rem !important;
      padding: 0 !important;
      border-radius: 50% !important;
      background: #16a34a !important;
      color: #ffffff !important;
    }
    .check-draw-svg { inline-size: 1.35rem; block-size: 1.35rem; }
    .check-draw-path {
      stroke-dasharray: 28;
      stroke-dashoffset: 28;
      animation: drawCheckStroke 360ms var(--ease) 80ms forwards;
    }
    @keyframes drawCheckStroke {
      to { stroke-dashoffset: 0; }
    }
    .pay-success-fade {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.45rem;
      text-align: center;
      animation: pageContentSlideUp 280ms var(--ease) both;
    }

    /* Items 14, 15 & Micro-animations H, I: Inline Profile Confirm + Inline Edit */
    .inline-row-drawer {
      background: #f5f8fd;
      border-block-end: 1px solid var(--border-soft);
      padding: 0.62rem 0.78rem;
      display: flex;
      flex-direction: column;
      gap: 0.48rem;
      transform-origin: top center;
      animation: inlineGrowIn 200ms var(--ease) both;
    }
    @keyframes inlineGrowIn {
      from { opacity: 0; transform: scaleY(0.82) translateY(-4px); }
      to { opacity: 1; transform: scaleY(1) translateY(0); }
    }
    .inline-row-drawer.is-shrinking {
      animation: inlineShrinkOut 170ms var(--ease) forwards;
    }
    @keyframes inlineShrinkOut {
      from { opacity: 1; transform: scaleY(1); }
      to { opacity: 0; transform: scaleY(0.75); }
    }
    .inline-row-drawer__q { font-size: 0.74rem; font-weight: 700; color: var(--ink-navy); }
    .inline-row-drawer__actions {
      display: flex;
      gap: 0.45rem;
      animation: schedSlideUp 250ms var(--ease) both;
    }
    .inline-mini-btn {
      appearance: none;
      border: 0;
      border-radius: 0.52rem;
      padding: 0.42rem 0.85rem;
      font-size: 0.72rem;
      font-weight: 800;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }
    .inline-mini-btn--primary { background: #0d5bd9; color: #ffffff; }
    .inline-mini-btn--ghost { background: #e6eef9; color: var(--ink-navy); }

    /* Item 16 & Micro-animation N: Avatar strictly clipped inside circle + flying clone */
    .avatar-swatch img,
    .profile-hero-card__avatar,
    .user-greet__avatar {
      border-radius: 50%;
      overflow: hidden;
      clip-path: circle(50% at 50% 50%);
      object-fit: cover;
    }
    .flying-avatar-clone {
      position: fixed;
      z-index: 95;
      border-radius: 50%;
      object-fit: cover;
      pointer-events: none;
      box-shadow: 0 10px 24px rgba(10, 24, 56, 0.28);
      transition: transform 400ms var(--ease), inline-size 400ms var(--ease), block-size 400ms var(--ease);
    }

    /* Item 17 & Micro-animation L: Light / Dark Sun-Moon Switch & Circular Theme Reveal */
    .theme-toggle-card {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      padding: 0.85rem 0.95rem;
      background: var(--card-bg);
      border: 1px solid var(--border-soft);
      border-radius: 0.95rem;
    }
    .theme-sunmoon-btn {
      appearance: none;
      border: 0;
      inline-size: 4.1rem;
      block-size: 2.15rem;
      border-radius: 999px;
      background: #e4eefc;
      position: relative;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 0.48rem;
      transition: background-color 300ms var(--ease);
    }
    .theme-sunmoon-btn.is-dark { background: #162447; }
    .theme-sunmoon-btn__thumb {
      position: absolute;
      inset-block-start: 0.2rem;
      inset-inline-start: 0.22rem;
      inline-size: 1.75rem;
      block-size: 1.75rem;
      border-radius: 50%;
      background: #ffffff;
      box-shadow: 0 2px 6px rgba(10, 24, 56, 0.18);
      transition: transform 300ms var(--ease), background-color 300ms var(--ease);
    }
    .theme-sunmoon-btn.is-dark .theme-sunmoon-btn__thumb {
      transform: translateX(1.92rem);
      background: #0d5bd9;
    }
    .theme-icon-sun,
    .theme-icon-moon {
      position: relative;
      z-index: 1;
      inline-size: 1rem;
      block-size: 1rem;
      transition: transform 300ms var(--ease), opacity 300ms var(--ease);
    }
    .theme-icon-sun { color: #e59d00; transform: rotate(0deg) scale(1); opacity: 1; }
    .theme-icon-moon { color: #8fb4ff; transform: rotate(-40deg) scale(0.65); opacity: 0.45; }
    .theme-sunmoon-btn.is-dark .theme-icon-sun { transform: rotate(90deg) scale(0.55); opacity: 0.35; }
    .theme-sunmoon-btn.is-dark .theme-icon-moon { color: #ffffff; transform: rotate(0deg) scale(1.05); opacity: 1; }

    .theme-reveal-layer {
      position: fixed;
      inset: 0;
      z-index: 90;
      pointer-events: none;
      opacity: 0;
      clip-path: circle(0px at 50% 50%);
      transition: clip-path 500ms var(--ease), opacity 220ms var(--ease);
    }

    /* Micro-animation O: Requirement upload green sweep left-to-right */
    .checklist-row { position: relative; overflow: hidden; }
    .checklist-row.is-just-uploaded::before {
      content: "";
      position: absolute;
      inset: 0;
      background: rgba(22, 163, 74, 0.16);
      transform-origin: left center;
      animation: reqSweepGreen 450ms var(--ease) forwards;
      pointer-events: none;
    }
    @keyframes reqSweepGreen {
      0% { transform: scaleX(0); opacity: 1; }
      70% { transform: scaleX(1); opacity: 1; }
      100% { transform: scaleX(1); opacity: 0; }
    }

    /* ==========================================================
       DARK THEME (body.theme-dark — changes the whole app)
       ========================================================== */
    body.theme-dark {
      --ink-navy: #edf3ff;
      --ink-body: #c4d1e8;
      --ink-muted: #8a9bb8;
      --nav-bg: #11192b;
      --surface-bg: #0c1322;
      --card-bg: #151f33;
      --border-soft: #24324d;
      background: #090f1c;
      color: #edf3ff;
    }
    body.theme-dark .phone-screen {
      background: linear-gradient(180deg, #0d1424 0%, #0a101d 100%) !important;
      color: #edf3ff;
    }
    body.theme-dark .screen-header,
    body.theme-dark .home-cal-shell,
    body.theme-dark .list-group-card,
    body.theme-dark .checklist-card,
    body.theme-dark .gauge-card,
    body.theme-dark .dues-stepper-card,
    body.theme-dark .profile-hero-card,
    body.theme-dark .schedule-group-card,
    body.theme-dark .bento-form-card,
    body.theme-dark .vpopup-card,
    body.theme-dark .subpanel-sheet,
    body.theme-dark .subpanel-header,
    body.theme-dark .signin-card,
    body.theme-dark .search-results-box,
    body.theme-dark .notif-dropdown,
    body.theme-dark .theme-toggle-card {
      background: #151f33 !important;
      border-color: #24324d !important;
      color: #edf3ff !important;
    }
    body.theme-dark .search-pill,
    body.theme-dark .input-shell,
    body.theme-dark .bento-input,
    body.theme-dark .inline-row-drawer,
    body.theme-dark .notif-card-item,
    body.theme-dark .search-result-item,
    body.theme-dark .gcash-instapay-box,
    body.theme-dark .action-banner-card {
      background: #1c2942 !important;
      border-color: #2b3c5e !important;
      color: #edf3ff !important;
    }
    body.theme-dark input,
    body.theme-dark .bento-input {
      color: #edf3ff !important;
    }
    body.theme-dark .quick-action__circle,
    body.theme-dark .icon-circle-btn,
    body.theme-dark .list-item__icon,
    body.theme-dark .receipt-row__icon,
    body.theme-dark .action-banner-card__go {
      background: #1e2d4a !important;
      color: #9ec0ff !important;
    }
    body.theme-dark .bottom-nav {
      background: #11192b !important;
      box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.45);
    }
    body.theme-dark .bottom-nav__label,
    body.theme-dark .bottom-nav__item {
      color: #94a7c6 !important;
    }
    body.theme-dark .bottom-nav__item.is-active .bottom-nav__label {
      color: #63a0ff !important;
    }
    body.theme-dark .list-item,
    body.theme-dark .checklist-row,
    body.theme-dark .receipt-row,
    body.theme-dark .toggle-row {
      border-color: #23314c !important;
    }
    body.theme-dark .mini-stat-card--blue { background: #16294a !important; }
    body.theme-dark .mini-stat-card--peach { background: #2d2120 !important; }
    body.theme-dark .cal-active-pill { background: #1b6cf2; }
    body.theme-dark .subpage-back-btn,
    body.theme-dark .subpanel-back,
    body.theme-dark .vpopup-close,
    body.theme-dark .inline-mini-btn--ghost {
      background: #223252 !important;
      color: #edf3ff !important;
    }
    body.theme-dark .sid-qr-outline-btn {
      border-color: #4f8dff;
      color: #8bb5ff;
    }

    /* Reduce Motion Accessibility Rule */
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }


    /* ==========================================================
       SOURCE-OF-TRUTH UI UPGRADES (5-COL SHORTCUTS, EXAMS, HITBOX)
       ========================================================== */
    .page-heading--greet {
      font-size: clamp(1.38rem, 6.6cqi, 1.66rem) !important;
      line-height: 1.16 !important;
    }

    /* 5 equal columns centered, outer edges aligned with cards below */
    .quick-actions {
      display: grid !important;
      grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
      justify-items: center !important;
      align-items: start !important;
      gap: 0.25rem !important;
      inline-size: 100% !important;
      padding-inline: 0 !important;
    }
    .quick-action {
      inline-size: 100%;
      align-items: center;
    }
    .quick-action__label {
      text-align: center;
      font-size: 0.66rem !important;
      white-space: nowrap;
    }

    /* Bigger, clearer red indicator dots */
    .quick-action__badge {
      inline-size: 0.72rem !important;
      block-size: 0.72rem !important;
      inset-block-start: -0.05rem !important;
      inset-inline-end: -0.05rem !important;
      border: 2px solid #ffffff !important;
      background: #e11d48 !important;
    }
    .mini-card-dot {
      position: absolute;
      inset-block-start: -0.2rem;
      inset-inline-end: -0.2rem;
      inline-size: 0.68rem;
      block-size: 0.68rem;
      border-radius: 50%;
      background: #e11d48;
      border: 2px solid #ffffff;
      box-shadow: 0 2px 6px rgba(225, 29, 72, 0.35);
      pointer-events: none;
    }
    .mini-card-dot.is-hidden { display: none; }

    /* Bigger hitbox for popup X close button (44x44px touch target) */
    .vpopup-close {
      inline-size: 2.75rem !important;
      block-size: 2.75rem !important;
      min-inline-size: 44px !important;
      min-block-size: 44px !important;
      font-size: 1.05rem !important;
    }

    /* Notifications header row + clickable "Clear" word */
    .notif-dropdown__header-row {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 0.75rem;
      margin-block-end: 6px;
    }
    .notif-dropdown__header-row .notif-dropdown__count { margin-block-end: 0; }
    .notif-clear-word {
      appearance: none;
      border: 0;
      background: transparent;
      padding: 4px 2px;
      font-size: 13px;
      font-weight: 600;
      color: #0d5bd9;
      cursor: pointer;
    }
    .notif-clear-word[hidden] { display: none; }

    /* Dynamic ID strip synced from getCurrentStudent() */
    .sid-id-live-strip {
      position: absolute;
      inset-inline: 0.65rem;
      inset-block-end: 0.45rem;
      background: rgba(10, 31, 68, 0.88);
      color: #ffffff;
      font-size: 0.56rem;
      font-weight: 700;
      text-align: center;
      padding: 0.16rem 0.4rem;
      border-radius: 999px;
      pointer-events: none;
      letter-spacing: 0.02em;
    }

    /* Pending approval pill on Profile */
    .pending-course-pill {
      display: inline-flex;
      align-items: center;
      background: #fef3c7;
      color: #b45309;
      font-size: 0.64rem;
      font-weight: 800;
      padding: 0.14rem 0.48rem;
      border-radius: 999px;
      margin-inline-start: 0.35rem;
    }
    .pending-course-pill[hidden] { display: none; }

    /* Schedule Timetable days bar & current class highlight */
    .tt-days-bar {
      display: grid;
      grid-template-columns: repeat(6, 1fr);
      gap: 0.32rem;
    }
    .tt-day-btn {
      appearance: none;
      border: 1px solid var(--border-soft);
      background: var(--card-bg);
      color: var(--ink-navy);
      border-radius: 0.65rem;
      padding: 0.45rem 0.2rem;
      font-size: 0.72rem;
      font-weight: 700;
      cursor: pointer;
      text-align: center;
    }
    .tt-day-btn.is-active {
      background: #0d5bd9;
      border-color: #0d5bd9;
      color: #ffffff;
    }
    .tt-class-card {
      background: var(--card-bg);
      border: 1px solid var(--border-soft);
      border-radius: 0.85rem;
      padding: 0.72rem 0.82rem;
      display: flex;
      flex-direction: column;
      gap: 0.22rem;
    }
    .tt-class-card.is-current-class {
      border-color: #0b0d12;
      background: #0b0d12;
      color: #ffffff;
      box-shadow: 0 6px 18px rgba(11, 13, 18, 0.2);
    }
    .tt-class-time { font-size: 0.68rem; font-weight: 800; color: #0d5bd9; display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; }
    .tt-class-room-tag {
      background: #f1f5fc;
      color: #214072;
      font-size: 0.62rem;
      font-weight: 800;
      padding: 0.16rem 0.48rem;
      border-radius: 0.42rem;
      white-space: nowrap;
    }
    .tt-class-subj { font-size: 0.82rem; font-weight: 800; color: var(--ink-navy); }
    .tt-class-meta { font-size: 0.7rem; color: var(--ink-muted); font-weight: 600; }
    .tt-class-card.is-current-class .tt-class-time { color: rgba(255, 255, 255, 0.84); }
    .tt-class-card.is-current-class .tt-class-subj { color: #ffffff; }
    .tt-class-card.is-current-class .tt-class-meta { color: rgba(255, 255, 255, 0.76); }
    .tt-class-card.is-current-class .tt-class-room-tag {
      background: #ffffff;
      color: #0b0d12;
    }

    /* ABCD Online Exam cards */
    .exam-q-card {
      background: var(--card-bg);
      border: 1.5px solid var(--border-soft);
      border-radius: 0.9rem;
      padding: 0.78rem;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
      transition: border-color 200ms var(--ease), box-shadow 200ms var(--ease);
    }
    .exam-q-card.is-unanswered {
      border-color: #dc2626;
      box-shadow: 0 0 0 2px rgba(220, 38, 38, 0.14);
    }
    .exam-q-error {
      font-size: 0.72rem;
      font-weight: 700;
      color: #dc2626;
      margin-block-start: 0.18rem;
      padding-inline-start: 0.1rem;
    }
    .exam-q-text { font-size: 0.78rem; font-weight: 800; color: var(--ink-navy); line-height: 1.35; }
    .exam-opt-btn {
      appearance: none;
      border: 1.5px solid var(--border-soft);
      background: transparent;
      color: var(--ink-navy);
      border-radius: 0.62rem;
      padding: 0.52rem 0.72rem;
      text-align: start;
      font-size: 0.74rem;
      font-weight: 600;
      cursor: pointer;
    }
    .exam-opt-btn.is-picked { border-color: #0d5bd9; background: rgba(13, 91, 217, 0.1); font-weight: 800; }
    .exam-opt-btn.is-correct { border-color: #16a34a; background: rgba(22, 163, 74, 0.14); color: #15803d; font-weight: 800; }
    .exam-opt-btn.is-wrong { border-color: #dc2626; background: rgba(220, 38, 38, 0.12); color: #b91c1c; font-weight: 800; }

    /* Requirement uploaded thumbnail */
    .req-thumb {
      inline-size: 2rem;
      block-size: 2rem;
      border-radius: 0.45rem;
      object-fit: cover;
      border: 1px solid var(--border-soft);
      flex-shrink: 0;
    }
    .checklist-row__status--declined { color: #dc2626 !important; font-weight: 800; }
    .checklist-row__status--approved { color: #16a34a !important; font-weight: 800; }


    /* ==========================================================
       PRIVACY BOTTOM SHEET (300ms), CLEAN QR VIEW, HELP & SUPPORT,
       AND STAGGERED LIST ITEM ANIMATIONS
       ========================================================== */
    .vpopup-card.is-sheet-300 {
      animation: sheetSlideUp 300ms ease-out forwards !important;
    }
    .vpopup-card.is-sheet-clean {
      background: #ffffff;
      border: 0;
      border-radius: 1.45rem 1.45rem 0 0;
      padding: 0.75rem 1.35rem 1.6rem;
      box-shadow: 0 -10px 36px rgba(10, 22, 46, 0.16);
      gap: 0.55rem;
    }
    body.theme-dark .vpopup-card.is-sheet-clean {
      background: #141c2c;
    }
    .vpopup-card.is-sheet-clean .vpopup-top {
      display: none;
    }
    .vpopup-card.is-sheet-clean .notif-row {
      opacity: 1;
      transform: none;
    }
    .sheet-handle {
      inline-size: 2.4rem;
      block-size: 0.26rem;
      border-radius: 999px;
      background: #d8e0ec;
      margin: 0 auto 0.55rem;
      flex-shrink: 0;
    }
    body.theme-dark .sheet-handle {
      background: #2f3e59;
    }
    .sid-card-face--front {
      position: relative;
    }
    .sid-id-avatar-overlay {
      position: absolute;
      left: 26.5%;
      top: 27.6%;
      width: 47%;
      height: 28.6%;
      object-fit: cover;
      object-position: center top;
      border-radius: 7px;
      pointer-events: none;
      z-index: 2;
      background: #eef2f7;
    }
    .course-submit-btn {
      position: relative;
      overflow: hidden;
      inline-size: 100%;
      min-block-size: 2.95rem;
      border: 0;
      border-radius: 0.9rem;
      background: #0a1f44;
      color: #ffffff;
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.4rem;
      margin-block-start: 0.35rem;
      transition: transform 120ms ease-in-out;
    }
    .course-submit-btn::before {
      content: "";
      position: absolute;
      inset: 0;
      background: #16a34a;
      transform: scaleX(0);
      transform-origin: left center;
      transition: transform 380ms cubic-bezier(0.22, 1, 0.36, 1);
      z-index: 0;
    }
    .course-submit-btn.is-submitted::before {
      transform: scaleX(1);
    }
    .course-submit-btn__label {
      position: relative;
      z-index: 1;
      display: inline-flex;
      align-items: center;
      gap: 0.36rem;
      transition: opacity 180ms ease-in-out, transform 220ms ease-in-out;
    }
    .course-submit-btn.is-submitted .course-submit-btn__label {
      animation: submittedPop 320ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
    @keyframes submittedPop {
      0% { opacity: 0; transform: translateY(6px) scale(0.95); }
      100% { opacity: 1; transform: translateY(0) scale(1); }
    }
    .vpopup-card.is-alert {
      max-inline-size: 20.5rem;
      padding: 1.65rem 1.4rem 1.35rem;
      border-radius: 1.35rem;
      border: 0;
      box-shadow: 0 22px 50px rgba(10, 25, 55, 0.2);
      text-align: center;
      gap: 0;
    }
    .vpopup-card.is-alert .vpopup-top {
      display: none;
    }
    .alert-popup-title {
      margin: 0;
      font-size: 1.06rem;
      font-weight: 800;
      color: var(--ink-navy);
      letter-spacing: -0.015em;
    }
    .alert-popup-msg {
      margin: 0.55rem 0 0;
      font-size: 0.85rem;
      line-height: 1.52;
      color: #1e293b;
      font-weight: 500;
    }
    .alert-popup-btn {
      margin-block-start: 1.35rem;
      inline-size: 100%;
      min-block-size: 2.95rem;
      border: 0;
      border-radius: 0.9rem;
      background: #0a1f44;
      color: #ffffff;
      font-size: 0.9rem;
      font-weight: 700;
      letter-spacing: 0.01em;
      cursor: pointer;
      transition: transform 120ms ease-in-out, opacity 160ms ease-in-out;
    }
    .alert-popup-btn:active { transform: scale(0.97); }
    body.theme-dark .alert-popup-title { color: #f3f7ff; }
    body.theme-dark .alert-popup-msg { color: #9db0ce; }
    body.theme-dark .alert-popup-btn { background: #1e6bff; color: #ffffff; }
    .export-sheet-body {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 0.72rem;
      padding: 0.4rem 0.25rem 0.2rem;
    }
    .export-sheet-icon {
      inline-size: 3rem;
      block-size: 3rem;
      border-radius: 50%;
      background: #eef4ff;
      color: #0a1f44;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }
    body.theme-dark .export-sheet-icon {
      background: #1e2d4a;
      color: #9ec0ff;
    }
    .export-sheet-icon svg { inline-size: 1.35rem; block-size: 1.35rem; }
    .export-sheet-title {
      margin: 0;
      font-size: 1.12rem;
      font-weight: 800;
      color: var(--ink-navy);
      letter-spacing: -0.02em;
    }
    .export-sheet-text {
      margin: 0;
      font-size: 0.84rem;
      line-height: 1.5;
      color: var(--ink-muted);
      max-inline-size: 18rem;
    }

    /* Clean Full-Screen Student QR Pass (Name + QR + ID Number only) */
    .qr-fullscreen-clean {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.78rem;
      padding: 0.25rem 0.2rem;
      text-align: center;
    }
    .qr-fullscreen-name {
      font-size: 1.1rem;
      font-weight: 800;
      color: var(--ink-navy);
    }
    .qr-fullscreen-box {
      inline-size: 13.5rem;
      block-size: 13.5rem;
      padding: 0.65rem;
      border-radius: 1.1rem;
      border: 1.5px solid var(--border-soft);
      background: #ffffff;
    }
    .qr-fullscreen-id {
      font-size: 0.86rem;
      font-weight: 700;
      color: var(--ink-muted);
      letter-spacing: 0.02em;
    }

    /* Help and Support — Clean Fitts/Hick Hierarchy (Navy, Blue, White) */
    .help-clean-wrap {
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }
    .help-clean-heading {
      margin: 0;
      font-size: 1.55rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      color: var(--ink-navy);
      line-height: 1.15;
    }
    .help-clean-form {
      display: flex;
      flex-direction: column;
      gap: 0.68rem;
      background: var(--card-bg);
      border: 1px solid var(--border-soft);
      border-radius: 1rem;
      padding: 1rem;
    }
    .help-topic-label {
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink-muted);
    }
    .help-topic-chips {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.48rem;
    }
    .help-topic-chip {
      appearance: none;
      border: 1.5px solid var(--border-soft);
      background: transparent;
      color: var(--ink-navy);
      border-radius: 0.72rem;
      min-block-size: 2.75rem;
      padding: 0.5rem 0.75rem;
      font-size: 0.8rem;
      font-weight: 700;
      cursor: pointer;
      transition: background-color 200ms ease-in-out, border-color 200ms ease-in-out, color 200ms ease-in-out, transform 100ms ease-in-out;
    }
    .help-topic-chip.is-selected {
      background: #0d5bd9;
      border-color: #0d5bd9;
      color: #ffffff;
    }
    .help-textarea {
      inline-size: 100%;
      border: 1.5px solid var(--border-soft);
      border-radius: 0.72rem;
      padding: 0.72rem 0.82rem;
      font-family: inherit;
      font-size: 0.84rem;
      line-height: 1.45;
      color: var(--ink-navy);
      background: transparent;
      resize: vertical;
      min-block-size: 5.5rem;
    }
    .help-textarea:focus {
      outline: none;
      border-color: #0d5bd9;
    }
    .help-info-list {
      display: flex;
      flex-direction: column;
      padding-inline: 0.25rem;
    }
    .help-info-row {
      display: flex;
      align-items: center;
      gap: 0.68rem;
      padding: 0.62rem 0;
      border-block-end: 1px solid var(--border-soft);
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--ink-muted);
    }
    .help-info-row:last-child { border-block-end: 0; }
    .help-info-row svg {
      inline-size: 1.05rem;
      block-size: 1.05rem;
      color: #0d5bd9;
      flex-shrink: 0;
    }

    /* Staggered list item slide-up animations (Item 7) */
    @keyframes listItemRise {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .phone-screen.is-current .list-item,
    .phone-screen.is-current .checklist-row,
    .phone-screen.is-current .receipt-row,
    .subpanel-overlay.is-open .tt-class-card,
    .subpanel-overlay.is-open .exam-q-card {
      animation: listItemRise 260ms ease-in-out both;
    }
    .phone-screen.is-current .list-item:nth-child(2),
    .phone-screen.is-current .checklist-row:nth-child(2),
    .subpanel-overlay.is-open .tt-class-card:nth-child(2) { animation-delay: 40ms; }
    .phone-screen.is-current .list-item:nth-child(3),
    .phone-screen.is-current .checklist-row:nth-child(3),
    .subpanel-overlay.is-open .tt-class-card:nth-child(3) { animation-delay: 80ms; }
    .phone-screen.is-current .list-item:nth-child(4),
    .phone-screen.is-current .checklist-row:nth-child(4),
    .subpanel-overlay.is-open .tt-class-card:nth-child(4) { animation-delay: 120ms; }
    .phone-screen.is-current .list-item:nth-child(5),
    .phone-screen.is-current .checklist-row:nth-child(5),
    .subpanel-overlay.is-open .tt-class-card:nth-child(5) { animation-delay: 160ms; }
    .phone-screen.is-current .list-item:nth-child(6) { animation-delay: 200ms; }

  </style>
</head>
<body data-view-mode="single">
  <div class="admin-floating-bar" id="admin-floating-bar">
    <span class="admin-floating-bar__badge">
      <span class="admin-floating-bar__pill">ADMIN1234</span>
      <span>Teacher Simulation Active</span>
    </span>
    <button type="button" class="admin-floating-bar__btn" id="reopen-teacher-panel">Open Teacher Panel</button>
  </div>



  <main class="screens-stage" id="screens-stage">
    <!-- ========================================================
         SCREEN 1: SIGN IN (Only change: black top bar 24% taller)
         ======================================================== -->
    <section class="phone-screen phone-screen--signin" id="screen-signin" aria-label="Sign in screen">
      <div class="signin-topbar" id="signin-topbar">
        <button type="button" class="signin-burger" id="signin-menu-btn" aria-label="Open campus menu">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <path d="M4 7h16M4 12h16M4 17h12"/>
          </svg>
        </button>
        <div class="signin-topbar__logo" id="signin-topbar-logo" aria-hidden="true">%%LOGO_SIGNIN%%</div>
        <div class="signin-sem">
          <div class="signin-sem__title">2nd Sem</div>
          <div class="signin-sem__meta">2026–2027<br/><span class="js-real-date-short">Dec 31, 2026</span></div>
        </div>
      </div>

      <div class="screen-scroll screen-scroll--flush">
        <div class="signin-hero">
          <img class="signin-hero__img" src="%%IMG_LOGIN_HERO%%" alt="ACLC College Ormoc Campus Student" />
          <div class="signin-hero__atmosphere" aria-hidden="true"></div>
          <svg class="signin-hero__lines" viewBox="0 0 200 260" fill="none" stroke="#ffffff" stroke-width="1" aria-hidden="true">
            <path d="M24 18 L155 245 H-20 Z"/>
            <path d="M36 56 L138 245 H-10 Z"/>
          </svg>
          <div class="signin-black-notch" id="signin-black-notch">%%LOGO_SIGNIN%%</div>
          <p class="signin-hero__slogan" aria-hidden="true">
            <span>LEARN.</span>
            <span>LEAD.</span>
            <span class="signin-hero__slogan-gold">BELONG.</span>
          </p>
        </div>

        <div class="signin-card">
          <div class="signin-accent-bar" aria-hidden="true">
            <span class="signin-accent-bar__red"></span>
            <span class="signin-accent-bar__gold"></span>
            <span class="signin-accent-bar__blue"></span>
          </div>

          <div class="signin-card__header">
            <h1 class="signin-title">Sign in</h1>
            <div class="signin-header-icons">
              <button type="button" class="signin-mini-icon js-calendar-sheet-btn" id="signin-cal-btn" aria-label="Academic calendar">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                  <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17"/>
                </svg>
              </button>
              <button type="button" class="signin-mini-icon js-bell-btn" aria-label="Campus announcements" aria-expanded="false">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M18 8a6 6 0 1 0-12 0c0 7-3 8.5-3 8.5h18S18 15 18 8"/>
                  <path d="M13.73 20a2 2 0 0 1-3.46 0"/>
                </svg>
                <span class="notif-dot"></span>
              </button>
            </div>
          </div>

          <form class="signin-form" id="signin-form">
            <div class="field-group">
              <label class="field-label" for="student-id-input">Student ID</label>
              <div class="input-shell">
                <input id="student-id-input" type="text" placeholder="Enter your Student ID (or admin1234)" autocomplete="username" />
              </div>
            </div>

            <div class="field-group">
              <label class="field-label" for="password-input">Password</label>
              <div class="input-shell">
                <input id="password-input" type="password" placeholder="Enter your password" autocomplete="current-password" />
                <button type="button" class="eye-btn" aria-label="Show password" id="toggle-pw">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Z"/>
                    <circle cx="12" cy="12" r="2.8"/>
                  </svg>
                </button>
              </div>
            </div>

            <div class="forgot-row">
              <button type="button" class="forgot-link" id="forgot-pw-btn">Forgot password?</button>
            </div>

            <button type="submit" class="primary-navy-btn">Sign In</button>
          </form>

          <div class="signin-corner-dots" aria-hidden="true">
            <svg viewBox="0 0 36 26" fill="none">
              <rect x="31" y="1" width="3.5" height="3.5" rx="0.8" fill="#0a2351"/>
              <rect x="31" y="7.5" width="3.5" height="3.5" rx="0.8" fill="#d9242b"/>
              <rect x="31" y="14" width="3.5" height="3.5" rx="0.8" fill="#f3c116"/>
              <rect x="11.5" y="20.5" width="3.5" height="3.5" rx="0.8" fill="#0d5bd9"/>
              <rect x="18" y="20.5" width="3.5" height="3.5" rx="0.8" fill="#d9242b"/>
              <rect x="24.5" y="20.5" width="3.5" height="3.5" rx="0.8" fill="#f3c116"/>
              <rect x="31" y="20.5" width="3.5" height="3.5" rx="0.8" fill="#f3c116"/>
            </svg>
          </div>
        </div>
      </div>
    </section>

    <!-- ========================================================
         TAB 1: HOME ("Your Day at ACLC")
         ======================================================== -->
    <section class="phone-screen is-current" id="screen-home" aria-label="Home screen">
      <div class="screen-scroll">
        <header class="screen-header">
          <div class="app-topbar">
            <button type="button" class="user-greet" data-goto="screen-profile">
              <img class="user-greet__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
              <div class="user-greet__text">
                <span class="user-greet__hello" id="home-topbar-greeting">Good morning,</span>
                <span class="user-greet__name js-student-first">Juan</span>
              </div>
            </button>
            <div class="topbar-right">
              %%LOGO_HOME%%
              %%BELL_BTN%%
            </div>
          </div>
        </header>

        <div class="screen-body">
          <h2 class="page-heading">Your Day at<br/>ACLC</h2>
          <p class="page-submeta">
            <span id="home-time-icon" style="display:inline-flex;align-items:center;" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round">
                <circle cx="12" cy="12" r="4.2"/>
                <path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>
              </svg>
            </span>
            <span><span class="js-home-city">Ormoc City</span> · <span id="home-real-date">Thu, Dec 31</span></span>
          </p>

          <form class="search-pill" id="portal-search-form" aria-label="Search portal">
            <input type="search" id="portal-search-input" placeholder="Search like Grades" />
            <button type="submit" class="search-pill__btn" aria-label="Search">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                <circle cx="11" cy="11" r="7"/>
                <path d="m20 20-3.5-3.5"/>
              </svg>
            </button>
          </form>
          <div class="search-results-box" id="search-results-box" aria-live="polite"></div>

          <div class="quick-actions">
            <button type="button" class="quick-action" data-goto="screen-grades">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/>
                  <path d="M14 3v5h5M9 13h6M9 17h4"/>
                </svg>
              </span>
              <span class="quick-action__label">Grades</span>
            </button>

            <button type="button" class="quick-action js-open-subpanel" data-subpanel="schedule">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                  <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17M8 13.5h8M8 17h5"/>
                </svg>
              </span>
              <span class="quick-action__label">Schedule</span>
            </button>

            <button type="button" class="quick-action js-open-subpanel" data-subpanel="attendance">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                  <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17M9.5 14.5l1.8 1.8 3.4-3.4"/>
                </svg>
              </span>
              <span class="quick-action__label">Attendance</span>
            </button>

            <button type="button" class="quick-action js-open-subpanel" data-subpanel="modules">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z"/>
                  <path d="M8 7.5h8M8 11.5h6"/>
                </svg>
              </span>
              <span class="quick-action__label">Modules</span>
            </button>

            <button type="button" class="quick-action" data-goto="screen-dues">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="5.5" width="18" height="13.5" rx="2.5"/>
                  <path d="M16 12.2h5"/>
                </svg>
                <span class="quick-action__badge" id="home-dues-badge" aria-label="Pending dues"></span>
              </span>
              <span class="quick-action__label">Dues</span>
            </button>
          </div>

          <!-- Swipeable 4-Slide Banner Carousel -->
          <div class="promo-carousel-wrap" id="promo-carousel">
            <div class="promo-carousel-track" id="promo-carousel-track" aria-label="Campus announcements carousel">
              <article class="promo-slide" data-slide-idx="0" role="button" tabindex="0" aria-label="Midterm Examinations, January 18">
                <img class="promo-slide__img promo-slide__img--midterm" src="%%IMG_MIDTERM%%" alt="Midterm Examinations — ACLC students" />
                <div class="promo-banner__copy">
                  <div class="promo-banner__title-row">
                    <span class="promo-banner__cal" aria-hidden="true">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                        <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17"/>
                      </svg>
                    </span>
                    <h3 class="promo-banner__heading">
                      Midterm Examinations,
                      <span class="promo-banner__date">January 18</span>
                    </h3>
                  </div>
                  <div class="promo-banner__rule" aria-hidden="true"></div>
                  <p class="promo-banner__note">Don't forget to review<br/>your modules.</p>
                </div>
              </article>

              <article class="promo-slide" data-slide-idx="1" role="button" tabindex="0" aria-label="Enroll Now — BS Hospitality Management & BS Tourism Management">
                <img class="promo-slide__img" src="%%IMG_BANNER_HMTM%%" alt="Enroll Now: BS Hospitality Management & BS Tourism Management A.Y. 2026-2027" />
              </article>

              <article class="promo-slide" data-slide-idx="2" role="button" tabindex="0" aria-label="New Course — BS Criminology">
                <img class="promo-slide__img" src="%%IMG_BANNER_CRIM%%" alt="New Course: BS Criminology Enroll Now A.Y. 2026-2027" />
              </article>

              <article class="promo-slide" data-slide-idx="3" role="button" tabindex="0" aria-label="Enroll Now — BS Information Technology & BS Computer Science">
                <img class="promo-slide__img" src="%%IMG_BANNER_ITCS%%" alt="Enroll Now: BS Information Technology & BS Computer Science A.Y. 2026-2027" />
              </article>
            </div>

            <button type="button" class="promo-arrow-btn" id="promo-arrow-btn" aria-label="Next slide">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="m9 6 6 6-6 6"/>
              </svg>
            </button>
          </div>

          <div class="promo-dots" id="promo-dots" role="tablist" aria-label="Announcement slides">
            <span class="promo-dots__pill" id="promo-dots-pill" aria-hidden="true"></span>
            <button type="button" class="promo-dot-btn is-active" data-slide="0" aria-label="Slide 1"></button>
            <button type="button" class="promo-dot-btn" data-slide="1" aria-label="Slide 2"></button>
            <button type="button" class="promo-dot-btn" data-slide="2" aria-label="Slide 3"></button>
            <button type="button" class="promo-dot-btn" data-slide="3" aria-label="Slide 4"></button>
          </div>

          <div class="home-cal-shell" id="home-cal-shell">
            <div class="week-strip" id="home-week-strip" aria-label="Current week"></div>
            <div class="inline-cal-panel" id="inline-cal-panel" aria-hidden="true">
              <div class="inline-cal-header">
                <span class="inline-cal-month" id="inline-cal-month">December 2026</span>
                <button type="button" class="inline-cal-close" id="inline-cal-close" aria-label="Collapse calendar">Collapse</button>
              </div>
              <div class="inline-cal-dows" aria-hidden="true">
                <span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span><span>S</span>
              </div>
              <div class="inline-cal-grid-wrap" id="inline-cal-grid-wrap">
                <span class="cal-active-pill" id="cal-active-pill" aria-hidden="true"></span>
                <div class="inline-cal-grid" id="inline-cal-grid"></div>
              </div>
              <div class="inline-cal-sched" id="inline-cal-sched"></div>
            </div>
          </div>

          <div class="dual-mini-cards">
            <button type="button" class="mini-stat-card mini-stat-card--blue js-open-subpanel" data-subpanel="exams-abcd">
              <span class="mini-stat-card__icon" style="position:relative;overflow:visible;" aria-hidden="true">
                <span class="mini-card-dot" id="home-exams-badge" aria-label="Pending exams"></span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="5" y="4" width="14" height="17" rx="2"/>
                  <path d="M9.5 13l2 2 3.5-3.5"/>
                </svg>
              </span>
              <div class="mini-stat-card__body">
                <div class="mini-stat-card__title">Exams</div>
                <div class="mini-stat-card__sub" id="home-exams-sub">2 to take</div>
              </div>
              <svg class="mini-stat-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="mini-stat-card mini-stat-card--peach" data-goto="screen-requirements">
              <span class="mini-stat-card__icon" style="position:relative;overflow:visible;" aria-hidden="true">
                <span class="mini-card-dot" id="home-req-badge" aria-label="Missing requirements"></span>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/>
                  <path d="M9 12h6M9 16h4"/>
                </svg>
              </span>
              <div class="mini-stat-card__body">
                <div class="mini-stat-card__title">Requirements</div>
                <div class="mini-stat-card__sub" id="home-req-sub">5 missing</div>
              </div>
              <svg class="mini-stat-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>
          </div>
        </div>
      </div>

    </section>

    <!-- ========================================================
         TAB 2: ACADEMICS / GRADES + SCROLLABLE SUBJECT SCHEDULE
         ======================================================== -->
    <section class="phone-screen" id="screen-grades" aria-label="Grades screen">
      <div class="screen-scroll">
        <header class="screen-header">
          <div class="app-topbar">
            <button type="button" class="subpage-back-btn" data-back-home aria-label="Back to Dashboard">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m6-6-6 6 6 6"/></svg>
              <span>Back</span>
            </button>
            %%BELL_BTN%%
          </div>
        </header>

        <div class="screen-body">
          <h2 class="page-heading">Your Grades<br/>This Sem</h2>

          <div class="kpi-grid">
            <button type="button" class="kpi-card kpi-card--blue js-open-subpanel" data-subpanel="gradeslip">
              <div class="kpi-card__top">
                <span class="kpi-card__badge" aria-hidden="true">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M5 18v-5M10 18v-8M15 18v-4M19 18V7"/>
                    <path d="m5 10 5-3 4 2 5-4"/>
                  </svg>
                </span>
                <svg class="kpi-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
              </div>
              <div class="kpi-card__label">Average</div>
              <div class="kpi-card__value" id="grades-avg-val">90</div>
            </button>

            <button type="button" class="kpi-card kpi-card--yellow js-open-subpanel" data-subpanel="attendance">
              <div class="kpi-card__top">
                <span class="kpi-card__badge" aria-hidden="true">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                    <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17M9.5 14.5l1.8 1.8 3.4-3.4"/>
                  </svg>
                </span>
                <svg class="kpi-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
              </div>
              <div class="kpi-card__label">Attendance</div>
              <div class="kpi-card__value" id="grades-att-val">93%</div>
            </button>
          </div>

          <h3 class="section-subtitle">Progress</h3>

          <div class="progress-card">
            <div class="bars-viewport" id="bars-viewport" aria-label="Subject progress bars — swipe horizontally when 4 bars are active">
              <div class="bars-track" id="bars-track"></div>
            </div>
          </div>

          <h3 class="section-subtitle">Up next</h3>

          <button type="button" class="action-banner-card" id="upnext-class-card">
            <span class="action-banner-card__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M3 6.5A2.5 2.5 0 0 1 5.5 4H12v15H5.5A2.5 2.5 0 0 0 3 21.5v-15Z"/>
                <path d="M21 6.5A2.5 2.5 0 0 0 18.5 4H12v15h6.5a2.5 2.5 0 0 1 2.5 2.5v-15Z"/>
              </svg>
            </span>
            <div class="action-banner-card__body">
              <div class="action-banner-card__title" id="upnext-class-title">Loading next class...</div>
              <div class="action-banner-card__sub" id="upnext-class-sub">Checking schedule</div>
            </div>
            <span class="action-banner-card__go" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>
            </span>
          </button>

          <h3 class="section-subtitle">Class Schedule</h3>
          <div class="schedule-groups" id="academics-schedule-list"></div>
        </div>
      </div>

    </section>

    <!-- ========================================================
         TAB 3: STUDENT ID LANYARD WITH VERLET SWAY PHYSICS
         ======================================================== -->
    <section class="phone-screen phone-screen--student-id" id="screen-student-id" aria-label="Student ID screen">
      <div class="screen-scroll screen-scroll--sid">
        <div class="sid-body">
          <div class="sid-top-stage">
            <button type="button" class="sid-back-btn" data-goto="screen-home" aria-label="Back to Home">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                <path d="M19 12H5m6-6-6 6 6 6"/>
              </svg>
            </button>
            <h2 class="sid-heading">Student ID</h2>
          </div>

          <div class="sid-lanyard-rig" id="sid-lanyard-rig" aria-label="Drag to swing lanyard ID">
            <canvas class="sid-ribbon-canvas" id="sid-ribbon-canvas" data-strap-src="%%IMG_LANYARD_STRAP%%" aria-hidden="true"></canvas>
            <img class="sid-dring-img" id="sid-dring-img" src="%%IMG_LANYARD_HOOK_CLEAN%%" alt="" aria-hidden="true" />
            <img class="sid-hook-img" id="sid-hook-img" src="%%IMG_LANYARD_HOOK_CLEAN%%" alt="" aria-hidden="true" />
            <img class="sid-collar-loop" id="sid-collar-loop" src="%%IMG_LANYARD_COLLAR%%" alt="" aria-hidden="true" />
            <div class="sid-card-tilt-wrap" id="sid-card-flip" aria-label="Student Identification Card">
              <div class="sid-card-3d" id="sid-card-3d">
                <div class="sid-card-face sid-card-face--front">
                  <img src="%%IMG_ID_FRONT%%" alt="ACLC College Student Identification Card" />
                  <img class="sid-id-avatar-overlay" src="%%IMG_AVATAR%%" alt="Student account photo" />
                </div>
                <div class="sid-card-face sid-card-face--back">
                  <div class="sid-back-slot" aria-hidden="true"></div>
                  <div class="sid-back-title">ACLC College Ormoc</div>
                  <div class="sid-back-box">
                    <strong>In Case of Emergency</strong>
                    <span class="js-guardian-val">Maria Dela Cruz</span><br/>
                    <span class="js-phone-val">+63 912 345 6789</span><br/>
                    <span class="js-address-val">Ormoc City</span>
                  </div>
                  <div class="sid-back-box">
                    <strong>Validated · 2nd Sem</strong>
                    AY 2026–2027 · Enrolled
                  </div>
                  <div class="sid-back-note">
                    Non-transferable property of ACLC College of Ormoc.
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="sid-footer-meta">
            <p class="sid-flip-hint" id="sid-flip-hint">Drag to swing · Tap card to inspect</p>
            <p class="sid-enrolled-status">2nd Sem 2026-2027, Enrolled</p>
            <button type="button" class="sid-qr-outline-btn" id="open-qr-popup">Show QR full screen</button>
          </div>
        </div>
      </div>

    </section>

    <!-- ========================================================
         TAB 4: REQUIREMENTS (Starts 0 of 5, All Missing!)
         ======================================================== -->
    <section class="phone-screen" id="screen-requirements" aria-label="Requirements screen">
      <div class="screen-scroll">
        <header class="screen-header">
          <div class="app-topbar">
            <button type="button" class="subpage-back-btn" data-back-home aria-label="Back to Dashboard">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m6-6-6 6 6 6"/></svg>
              <span>Back</span>
            </button>
            %%BELL_BTN%%
          </div>
        </header>

        <div class="screen-body">
          <h2 class="page-heading">Your<br/>Requirements</h2>

          <div class="gauge-card">
            <div class="req-gauge-wrap">
              %%GAUGE_SVG%%
              <div class="req-gauge-caption" id="req-gauge-caption">
                <div class="req-gauge-count" id="req-gauge-count">0 <span>of</span> 5</div>
                <div class="req-gauge-title" id="req-gauge-title">Requirements Submitted</div>
                <div class="req-gauge-sub" id="req-gauge-sub">5 remaining to submit.</div>
              </div>
            </div>
          </div>

          <div class="checklist-card" id="req-checklist-card"></div>
          <input type="file" id="req-image-input" accept="image/*" hidden />

          <button type="button" class="action-banner-card" id="req-upload-btn">
            <span class="action-banner-card__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 16V5m-4 4 4-4 4 4"/><path d="M5 18.5h14"/>
              </svg>
            </span>
            <div class="action-banner-card__body">
              <div class="action-banner-card__title">Upload</div>
              <div class="action-banner-card__sub" id="req-upload-sub">Tap to submit next requirement</div>
            </div>
            <span class="action-banner-card__go" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>
            </span>
          </button>
        </div>
      </div>

    </section>

    <!-- ========================================================
         TAB 5: YOUR COUNCIL DUES (Peso entity + Official GCash SVG + 0 Receipts at start)
         ======================================================== -->
    <section class="phone-screen" id="screen-dues" aria-label="Council Dues screen">
      <div class="screen-scroll">
        <header class="screen-header">
          <div class="app-topbar">
            <button type="button" class="subpage-back-btn" data-back-home aria-label="Back to Dashboard">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m6-6-6 6 6 6"/></svg>
              <span>Back</span>
            </button>
            %%BELL_BTN%%
          </div>
        </header>

        <div class="screen-body">
          <h2 class="page-heading">Your Council<br/>Dues</h2>

          <article class="council-card">
            <div class="council-card__month" id="dues-active-month">JANUARY 2027</div>
            <div class="council-card__amount" id="dues-total-amount">&#8369;50.00</div>
            <div class="council-card__footer">
              <span class="council-card__student js-student-full">Juan Dela Cruz</span>
              <button type="button" class="gcash-pay-btn" id="open-gcash-popup">
                <span>Pay with</span>
                <img class="gcash-logo-img" src="%%IMG_GCASH%%" alt="GCash" />
              </button>
            </div>
          </article>

          <div class="dues-stepper-card">
            <div class="dues-stepper" id="dues-stepper"></div>
          </div>

          <h3 class="section-subtitle">Receipts</h3>

          <div class="checklist-card" id="dues-receipts-list"></div>

          <button type="button" class="action-banner-card action-banner-card--yellow js-open-subpanel" data-subpanel="cash-council">
            <span class="action-banner-card__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="6" width="18" height="12" rx="2"/>
                <circle cx="12" cy="11" r="1.8"/>
                <path d="M9.4 15.2c.6-1.1 1.5-1.7 2.6-1.7s2 .6 2.6 1.7"/>
              </svg>
            </span>
            <div class="action-banner-card__body">
              <div class="action-banner-card__title">Paid in cash?</div>
              <div class="action-banner-card__sub">Show this to the Council</div>
            </div>
            <span class="action-banner-card__go" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>
            </span>
          </button>
        </div>
      </div>

    </section>

    <!-- ========================================================
         TAB 6: PROFILE (Change photo + Dedicated Settings Panels)
         ======================================================== -->
    <section class="phone-screen" id="screen-profile" aria-label="Profile screen">
      <div class="screen-scroll">
        <header class="screen-header">
          <div class="app-topbar">
            %%LOGO_PROFILE%%
            %%BELL_BTN%%
          </div>
        </header>

        <div class="screen-body">
          <h2 class="page-heading">Your Profile</h2>
          <p class="page-submeta"><span class="js-student-course-year">BSIT · 2nd Year</span> <span class="pending-course-pill" id="profile-pending-pill" hidden>Pending approval</span></p>

          <div class="profile-hero-card">
            <button type="button" class="profile-avatar-btn js-change-photo" aria-label="Change profile photo">
              <img class="profile-hero-card__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            </button>
            <div class="profile-hero-card__info">
              <h3 class="profile-hero-card__name js-student-full">Juan Dela Cruz</h3>
              <p class="profile-hero-card__meta"><span class="js-student-id-no">2026-00123</span> · <span class="js-student-course-year">BSIT · 2nd Year</span></p>
            </div>
            <div class="profile-hero-actions">
              <button type="button" class="edit-pill-btn" id="edit-profile-btn">Edit</button>
            </div>
          </div>

          <input type="file" id="profile-photo-input" accept="image/*" hidden />

          <h3 class="group-label">Student info</h3>

          <div class="list-group-card" id="profile-student-info-card">
            <button type="button" class="list-item js-edit-info" data-field="email" data-label="Email">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="m4 7 8 6 8-6"/>
                </svg>
              </span>
              <div class="list-item__content">
                <div class="list-item__kicker">Email</div>
                <div class="list-item__val js-email-val">juan.delacruz@aclc.edu.ph</div>
              </div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-edit-info" data-field="phone" data-label="Phone">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M21 16.5v3a1.8 1.8 0 0 1-2 1.8A17.8 17.8 0 0 1 2.7 5a1.8 1.8 0 0 1 1.8-2h3a1.8 1.8 0 0 1 1.8 1.5l.5 2.7a1.8 1.8 0 0 1-.5 1.6l-1.3 1.3a14 14 0 0 0 6.9 6.9l1.3-1.3a1.8 1.8 0 0 1 1.6-.5l2.7.5a1.8 1.8 0 0 1 1.5 1.8Z"/>
                </svg>
              </span>
              <div class="list-item__content">
                <div class="list-item__kicker">Phone</div>
                <div class="list-item__val js-phone-val">+63 912 345 6789</div>
              </div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-edit-info" data-field="address" data-label="Address">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 21s7-5.8 7-11.2A7 7 0 0 0 5 9.8C5 15.2 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.3"/>
                </svg>
              </span>
              <div class="list-item__content">
                <div class="list-item__kicker">Address</div>
                <div class="list-item__val js-address-val">Ormoc City</div>
              </div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-edit-info" data-field="guardian" data-label="Guardian">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="9" cy="8.5" r="2.8"/><path d="M4 18.5c0-2.5 2.2-4.2 5-4.2s5 1.7 5 4.2"/><circle cx="16.5" cy="9.5" r="2.1"/><path d="M15.5 14.6c2.2.2 4 1.6 4 3.9"/>
                </svg>
              </span>
              <div class="list-item__content">
                <div class="list-item__kicker">Guardian</div>
                <div class="list-item__val js-guardian-val">Maria Dela Cruz</div>
              </div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item" id="request-course-btn">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M2.2 9.2 12 4.2l9.8 5-9.8 5-9.8-5Z"/>
                  <path d="M6.2 11.6v4.6c0 1.7 2.6 3.1 5.8 3.1s5.8-1.4 5.8-3.1v-4.6"/>
                  <path d="M21.8 9.2v5.4"/>
                </svg>
              </span>
              <div class="list-item__content">
                <div class="list-item__kicker">Academic program</div>
                <div class="list-item__val">Change course/year</div>
              </div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>
          </div>

          <h3 class="group-label">Settings</h3>

          <div class="list-group-card">
            <button type="button" class="list-item js-change-photo" id="change-photo-btn">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M4 8.5A2.5 2.5 0 0 1 6.5 6h2l1.2-1.8h4.6L15.5 6h2A2.5 2.5 0 0 1 20 8.5v9A2.5 2.5 0 0 1 17.5 20h-11A2.5 2.5 0 0 1 4 17.5v-9Z"/>
                  <circle cx="12" cy="13" r="3.2"/>
                </svg>
              </span>
              <div class="list-item__content"><div class="list-item__val">Profile photo</div></div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-open-subpanel" data-subpanel="settings-notif">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M18 8a6 6 0 1 0-12 0c0 7-3 8.5-3 8.5h18S18 15 18 8"/><path d="M13.73 20a2 2 0 0 1-3.46 0"/>
                </svg>
              </span>
              <div class="list-item__content"><div class="list-item__val">Notifications</div></div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-open-subpanel" data-subpanel="settings-appearance">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
                  <circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.3M12 19.2v2.3M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.3M19.2 12h2.3M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>
                </svg>
              </span>
              <div class="list-item__content"><div class="list-item__val">Appearance</div></div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-open-subpanel" data-subpanel="settings-privacy">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 3 5 6v5.5c0 4.6 3 8.5 7 9.8 4-1.3 7-5.2 7-9.8V6l-7-3Z"/><path d="m9.5 12 1.8 1.8 3.5-3.5"/>
                </svg>
              </span>
              <div class="list-item__content"><div class="list-item__val">Privacy</div></div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="list-item js-open-subpanel" data-subpanel="settings-help">
              <span class="list-item__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.7 2.2c-.8.4-1.3 1-1.3 1.9M12 16.8h.01"/>
                </svg>
              </span>
              <div class="list-item__content"><div class="list-item__val">Help and support</div></div>
              <svg class="list-item__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>
          </div>

          <button type="button" class="logout-pill-btn" id="logout-btn">
            <span>Log out</span>
            <span class="logout-pill-btn__circle" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10 6H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h4"/><path d="M14 16l4-4-4-4M9 12h9"/>
              </svg>
            </span>
          </button>
        </div>
      </div>

    </section>
    %%SHARED_BOTTOM_NAV%%
  </main>

  <!-- Bell Notification Dropdown (Micro-animation D) -->
  <div class="notif-dropdown-backdrop" id="notif-dropdown-backdrop"></div>
  <div class="notif-dropdown" id="notif-dropdown" role="dialog" aria-label="Notifications" aria-hidden="true">
    <span class="notif-dropdown__pointer" id="notif-dropdown-pointer" aria-hidden="true"></span>
    <div class="notif-dropdown__header-row">
      <div class="notif-dropdown__count" id="notif-dropdown-count">2 new</div>
      <button type="button" class="notif-clear-word" id="notif-clear-word">Clear</button>
    </div>
    <div class="notif-dropdown__list" id="notif-dropdown-list"></div>
  </div>

  <!-- Shortcut-to-page circular expansion layer (Micro-animation C) -->
  <div class="shortcut-morph-layer" id="shortcut-morph-layer" aria-hidden="true"></div>

  <!-- Circular Theme Reveal Layer (Micro-animation L) -->
  <div class="theme-reveal-layer" id="theme-reveal-layer" aria-hidden="true"></div>

  <div class="subpanel-overlay" id="subpanel-overlay" role="dialog" aria-modal="true" aria-labelledby="subpanel-title">
    <div class="subpanel-sheet">
      <header class="subpanel-header">
        <button type="button" class="subpanel-back" id="subpanel-close-btn">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5m6-6-6 6 6 6"/></svg>
          <span>Back</span>
        </button>
        <h2 class="subpanel-title" id="subpanel-title">Panel</h2>
        <span class="subpanel-tag" id="subpanel-tag">ACLC</span>
      </header>
      <div class="subpanel-content" id="subpanel-content"></div>
    </div>
  </div>

  <div class="vpopup-backdrop" id="vpopup-backdrop" role="dialog" aria-modal="true" aria-labelledby="vpopup-title">
    <div class="vpopup-card" id="vpopup-card">
      <div class="vpopup-top">
        <div class="vpopup-brand" id="vpopup-title">ACLC Action</div>
        <div style="display:flex;align-items:center;gap:0.4rem;">
          <span id="vpopup-chip" hidden></span>
          <button type="button" class="vpopup-close" id="vpopup-close-btn" aria-label="Close pop-up">✕</button>
        </div>
      </div>
      <div id="vpopup-body" style="display:flex;flex-direction:column;gap:0.72rem;"></div>
    </div>
  </div>

  <script>
    (function () {
      const ORIGINAL_AVATAR_SRC = "%%IMG_AVATAR%%";
      const PESO = "\u20B1";

      /* Editable Progress Bar Subjects */
      const INITIAL_PROGRESS_BARS = [
        { id: 's1', subject: 'Data Structures', score: 92, tone: 'blue' },
        { id: 's2', subject: 'Programming', score: 88, tone: 'yellow' },
        { id: 's3', subject: 'Discrete Math', score: 90, tone: 'coral' }
      ];

      const PROGRESS_SUBJECT_QUEUE = [
        { id: 'q1', subject: 'Web Systems', score: 94, tone: 'blue' },
        { id: 'q2', subject: 'Database Mgmt', score: 89, tone: 'yellow' },
        { id: 'q3', subject: 'Networking 1', score: 91, tone: 'coral' },
        { id: 'q4', subject: 'OOP in Java', score: 87, tone: 'blue' },
        { id: 'q5', subject: 'HCI Design', score: 95, tone: 'yellow' },
        { id: 'q6', subject: 'OS Concepts', score: 90, tone: 'coral' },
        { id: 'q7', subject: 'Info Assurance', score: 93, tone: 'blue' },
        { id: 'q8', subject: 'System Analysis', score: 88, tone: 'yellow' },
        { id: 'q9', subject: 'Capstone Prep', score: 96, tone: 'coral' }
      ];

      /* Exact 13-Subject Academics Schedule */
      const CLASS_SCHEDULE = [
        { group: 'MON/THU', days: [1, 4], subject: 'Data Communications and Networking 1 LEC', time: '8:00-9:00', startMin: 480, endMin: 540, room: 'B404' },
        { group: 'MON/THU', days: [1, 4], subject: 'Data Communications and Networking 1 LAB', time: '9:00-10:30', startMin: 540, endMin: 630, room: 'SLAB 2' },
        { group: 'MON/THU', days: [1, 4], subject: 'Human Computer Interaction LAB', time: '10:30-12:00', startMin: 630, endMin: 720, room: 'SLAB 2' },
        { group: 'MON/THU', days: [1, 4], subject: 'Data Analysis', time: '1:00-2:30', startMin: 780, endMin: 870, room: 'C106' },
        { group: 'MON/THU', days: [1, 4], subject: 'Calculus-Based Physics 1', time: '2:30-4:00', startMin: 870, endMin: 960, room: 'C106' },
        { group: 'MON/THU', days: [1, 4], subject: 'Database Management System 1 LAB', time: '4:00-5:30', startMin: 960, endMin: 1050, room: 'SLAB 1' },
        { group: 'MON/THU', days: [1, 4], subject: 'Database Management System 1 LEC', time: '5:30-6:30', startMin: 1050, endMin: 1110, room: 'C106' },

        { group: 'WED', days: [3], subject: 'Human Computer Interaction LEC', time: '8:30-10:30', startMin: 510, endMin: 630, room: 'C106' },
        { group: 'WED', days: [3], subject: 'Homeroom', time: '5:30-6:30', startMin: 1050, endMin: 1110, room: 'C106' },

        { group: 'WED/SAT', days: [3, 6], subject: 'Data Structures and Algorithms LAB', time: '10:30-12:00', startMin: 630, endMin: 720, room: 'SLAB 2' },
        { group: 'WED/SAT', days: [3, 6], subject: 'Data Structures and Algorithms LEC', time: '1:30-2:30', startMin: 810, endMin: 870, room: 'C106' },
        { group: 'WED/SAT', days: [3, 6], subject: 'Science, Technology and Society', time: '4:00-5:30', startMin: 960, endMin: 1050, room: 'C106' },

        { group: 'SAT', days: [6], subject: 'Individual/Dual Sports', time: '2:30-3:30', startMin: 870, endMin: 930, room: 'C106' }
      ];

      const DAY_NAMES = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

      /* Reactive Portal State */
      const state = {
        isAdminSession: false,
        student: {
          first: 'Juan',
          full: 'Juan Dela Cruz',
          email: 'juan.delacruz@aclc.edu.ph',
          phone: '+63 912 345 6789',
          address: 'Ormoc City',
          guardian: 'Maria Dela Cruz',
          avatar: ORIGINAL_AVATAR_SRC
        },
        attendancePct: 93,
        activeBars: INITIAL_PROGRESS_BARS.slice(),
        subjectQueue: PROGRESS_SUBJECT_QUEUE.slice(),
        nextPhaseIsAdd: true,
        isUserDraggingBars: false,
        /* Starts at 0 of 5, ALL Missing! */
        requirements: [
          { id: 'form138', name: 'Form 138', submitted: false, note: 'Registrar original & photocopy needed' },
          { id: 'goodmoral', name: 'Good Moral', submitted: false, note: 'Signed certificate from previous school' },
          { id: 'birthcert', name: 'Birth Certificate', submitted: false, note: 'PSA copy required for enrollment' },
          { id: 'photo2x2', name: '2x2 Photo', submitted: false, note: 'White background ID photo (2 pcs)' },
          { id: 'medcert', name: 'Medical Certificate', submitted: false, note: 'Campus Clinic clearance needed' }
        ],
        duesMonths: [
          { key: 'Oct', full: 'OCTOBER 2026', amount: 50, status: 'paid', ref: '#014729', date: 'Oct 10, 2026' },
          { key: 'Nov', full: 'NOVEMBER 2026', amount: 50, status: 'paid', ref: '#019482', date: 'Nov 12, 2026' },
          { key: 'Dec', full: 'DECEMBER 2026', amount: 50, status: 'paid', ref: '#023812', date: 'Dec 15, 2026' },
          { key: 'Jan', full: 'JANUARY 2027', amount: 50, status: 'due', ref: null, date: null },
          { key: 'Feb', full: 'FEBRUARY 2027', amount: 50, status: 'upcoming', ref: null, date: null }
        ],
        extraDuesItems: [],
        /* Zero receipts at start — appears only after demo GCash payment! */
        receipts: [],
        quizzes: [
          { id: 'qz4', subject: 'Computer Programming', title: 'Quiz 4 · Arrays & Pointers', due: 'Jan 8', done: false },
          { id: 'qz5', subject: 'Data Structures', title: 'Quiz 3 · Binary Trees', due: 'Jan 11', done: false }
        ],
        daySchedules: {
          'Mon, Dec 28': ['8:00-9:00 · Data Comm & Networking 1 LEC (B404)', '9:00-10:30 · Data Comm & Networking 1 LAB (SLAB 2)', '10:30-12:00 · HCI LAB (SLAB 2)', '1:00-2:30 · Data Analysis (C106)'],
          'Tue, Dec 29': ['Self-paced module review & lab prep'],
          'Wed, Dec 30': ['8:30-10:30 · HCI LEC (C106)', '10:30-12:00 · Data Structures LAB (SLAB 2)', '1:30-2:30 · Data Structures LEC (C106)', '4:00-5:30 · STS (C106)', '5:30-6:30 · Homeroom (C106)'],
          'Thu, Dec 31': ['8:00-9:00 · Data Comm & Networking 1 LEC (B404)', '2:30-4:00 · Calculus-Based Physics 1 (C106)', '4:00-6:30 · DBMS 1 LAB/LEC'],
          'Fri, Jan 1': ["New Year's Day · No Classes"],
          'Sat, Jan 2': ['10:30-12:00 · Data Structures LAB (SLAB 2)', '1:30-2:30 · Data Structures LEC (C106)', '2:30-3:30 · Individual/Dual Sports (C106)', '4:00-5:30 · STS (C106)'],
          'Sun, Jan 3': ['Rest Day · Midterm Module Review']
        },
        notifications: [
          { time: '2h', title: 'Midterm permit cleared', detail: 'Exams start January 18.', unread: true },
          { time: '1d', title: `January dues, ${PESO}50.00`, detail: 'GCash or cash to your officer.', unread: true },
          { time: '2d', title: 'Requirements needed', detail: '', unread: false }
        ],
        prefs: {
          examAlerts: true,
          duesReminders: true,
          gradePosts: true,
          quietHours: false,
          accentMode: 'ACLC Blue',
          textSize: 'Standard',
          compactCards: false,
          twoFactorLogin: true,
          hideGradesPreview: false,
          shareWithGuardian: true
        }
      };

      const params = new URLSearchParams(window.location.search);
      const toolbarBtns = document.querySelectorAll('.preview-toolbar__btn');
      const screens = document.querySelectorAll('.phone-screen');

      const SCREEN_TO_TAB = {
        'screen-home': 0,
        'screen-student-id': 1,
        'screen-profile': 2
      };
      const sharedBottomNav = document.getElementById('app-bottom-nav');
      const shortcutMorphLayer = document.getElementById('shortcut-morph-layer');
      let lastShortcutOrigin = null;

      /* ==========================================================
         POP-UP, OK CONFIRMATION, SUB-PANEL & BELL DROPDOWN
         ========================================================== */
      const vpopupBackdrop = document.getElementById('vpopup-backdrop');
      const vpopupCard = document.getElementById('vpopup-card');
      const vpopupTitle = document.getElementById('vpopup-title');
      const vpopupChip = document.getElementById('vpopup-chip');
      const vpopupBody = document.getElementById('vpopup-body');
      const subpanelOverlay = document.getElementById('subpanel-overlay');
      const subpanelTitle = document.getElementById('subpanel-title');
      const subpanelTag = document.getElementById('subpanel-tag');
      const subpanelContent = document.getElementById('subpanel-content');

      function openPopup(title, chipText, htmlContent, onMount, opts) {
        const isSheet = opts && opts.sheet;
        const isSheetClean = opts && opts.sheetClean;
        const isAlert = opts && opts.alert;
        vpopupCard.classList.toggle('is-sheet', !!(isSheet || isSheetClean));
        vpopupCard.classList.toggle('is-sheet-300', !!(isSheet || isSheetClean));
        vpopupCard.classList.toggle('is-sheet-clean', !!isSheetClean);
        vpopupCard.classList.toggle('is-alert', !!isAlert);
        vpopupCard.classList.remove('is-closing');
        vpopupTitle.textContent = title;
        if (vpopupChip) vpopupChip.textContent = chipText || '';
        vpopupBody.innerHTML = htmlContent;
        vpopupBackdrop.classList.add('is-open');
        if (typeof onMount === 'function') onMount(vpopupBody);
      }

      function openOkConfirm(title, message, badgeText) {
        openPopup(title, badgeText || '', `
          <h3 class="alert-popup-title">${title}</h3>
          <p class="alert-popup-msg">${message}</p>
          <button type="button" class="alert-popup-btn" id="ok-confirm-dismiss">OK</button>
        `, (root) => {
          root.querySelector('#ok-confirm-dismiss').addEventListener('click', closePopup);
        }, { alert: true });
      }

      function closePopup() {
        if (vpopupCard.classList.contains('is-sheet') && vpopupBackdrop.classList.contains('is-open')) {
          vpopupCard.classList.add('is-closing');
          setTimeout(() => {
            vpopupBackdrop.classList.remove('is-open');
            vpopupCard.classList.remove('is-closing', 'is-sheet', 'is-sheet-300', 'is-sheet-clean', 'is-alert');
          }, 240);
        } else {
          vpopupBackdrop.classList.remove('is-open');
          vpopupCard.classList.remove('is-sheet-300', 'is-sheet-clean', 'is-alert');
        }
      }
      document.getElementById('vpopup-close-btn').addEventListener('click', closePopup);
      vpopupBackdrop.addEventListener('click', (e) => { if (e.target === vpopupBackdrop) closePopup(); });

      function openSubpanel(title, tag, htmlContent, onMount) {
        subpanelTitle.textContent = title;
        subpanelTag.textContent = tag || 'ACLC';
        subpanelContent.innerHTML = htmlContent;
        subpanelOverlay.classList.add('is-open');
        if (typeof onMount === 'function') onMount(subpanelContent);
      }

      function closeSubpanel() { subpanelOverlay.classList.remove('is-open'); }
      document.getElementById('subpanel-close-btn').addEventListener('click', closeSubpanel);
      subpanelOverlay.addEventListener('click', (e) => { if (e.target === subpanelOverlay) closeSubpanel(); });

      /* Bell Notification Bottom Sheet (unified white sheet, 300ms slide up, dimmed background) */
      const notifDropdown = document.getElementById('notif-dropdown');
      const notifBackdrop = document.getElementById('notif-dropdown-backdrop');
      let activeBellBtn = null;

      function closeNotifDropdown() {
        if (notifDropdown) {
          notifDropdown.classList.remove('is-open');
          notifDropdown.setAttribute('aria-hidden', 'true');
        }
        if (notifBackdrop) notifBackdrop.classList.remove('is-open');
        if (activeBellBtn) {
          activeBellBtn.setAttribute('aria-expanded', 'false');
          activeBellBtn = null;
        }
      }

      function renderNotifRows(animateStagger) {
        const unread = state.notifications.filter((n) => n.unread);
        const read = state.notifications.filter((n) => !n.unread);
        const ordered = unread.concat(read);

        // Update red dot visibility on all bell buttons (login + dashboard)
        document.querySelectorAll('.bell-dot, .notif-dot').forEach((d) => {
          d.style.display = unread.length > 0 ? '' : 'none';
        });

        const sheetCountEl = vpopupBody.querySelector('#notif-sheet-count');
        const sheetListEl = vpopupBody.querySelector('#notif-sheet-list');
        const sheetClearEl = vpopupBody.querySelector('#notif-sheet-clear');
        if (!sheetListEl || !sheetCountEl) return;

        sheetCountEl.textContent = unread.length > 0 ? `${unread.length} new` : 'All caught up';
        if (sheetClearEl) sheetClearEl.hidden = state.notifications.length === 0;

        sheetListEl.innerHTML = '';
        if (ordered.length === 0) {
          sheetListEl.innerHTML = '<div class="inline-cal-empty" style="padding:0.75rem 0 0.25rem;">You have no notifications right now.</div>';
          return;
        }
        let firstReadSeen = false;
        ordered.forEach((n) => {
          const isRead = !n.unread;
          const addDivider = isRead && !firstReadSeen && unread.length > 0;
          if (isRead) firstReadSeen = true;

          const row = document.createElement('button');
          row.type = 'button';
          row.className = `notif-row is-shown${isRead ? ' is-read' : ''}${addDivider ? ' notif-row--divider' : ''}`;
          row.innerHTML = `
            <span class="notif-row__time">${n.time}</span>
            <span class="notif-row__text">
              <span class="notif-row__title">${n.title}</span>
              ${!isRead && n.detail ? `<span class="notif-row__sub">${n.detail}</span>` : ''}
            </span>
          `;
          row.addEventListener('click', () => {
            if (n.unread) {
              n.unread = false;
              renderNotifRows(false);
            }
          });
          sheetListEl.appendChild(row);
        });
      }

      function openNotifDropdown(bellEl) {
        activeBellBtn = bellEl;
        if (bellEl) bellEl.setAttribute('aria-expanded', 'true');
        openPopup('', '', `
          <div class="sheet-handle" aria-hidden="true"></div>
          <div class="notif-dropdown__header-row">
            <div class="notif-dropdown__count" id="notif-sheet-count">All caught up</div>
            <button type="button" class="notif-clear-word" id="notif-sheet-clear">Clear</button>
          </div>
          <div class="notif-dropdown__list" id="notif-sheet-list"></div>
        `, (root) => {
          renderNotifRows(false);
          const clearBtn = root.querySelector('#notif-sheet-clear');
          if (clearBtn) {
            clearBtn.addEventListener('click', async (e) => {
              e.stopPropagation();
              state.notifications = [];
              renderNotifRows(false);
              if (typeof apiPost === 'function') await apiPost('/api/notifications/clear', {});
            });
          }
        }, { sheet: true, sheetClean: true });
      }

      document.querySelectorAll('.js-bell-btn').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          openNotifDropdown(btn);
        });
      });
      if (notifBackdrop) notifBackdrop.addEventListener('click', closeNotifDropdown);

      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') { closePopup(); closeSubpanel(); closeNotifDropdown(); }
      });

      /* ==========================================================
         3-TAB BOTTOM NAV, SHORTCUT MORPH (C), KEYBOARD HIDE (6)
         ========================================================== */
      function syncNavHighlight(activeIdx) {
        if (!sharedBottomNav) return;
        sharedBottomNav.style.setProperty('--active-idx', String(activeIdx));
        sharedBottomNav.querySelectorAll('.bottom-nav__item').forEach((item, idx) => {
          const active = idx === activeIdx;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-current', active ? 'page' : 'false');
        });
      }

      function showScreen(screenId, withEnterAnim) {
        closeNotifDropdown();
        document.body.setAttribute('data-view-mode', 'single');
        screens.forEach((s) => {
          const match = s.id === screenId;
          s.classList.toggle('is-current', match);
          s.classList.remove('is-entering');
          if (match && withEnterAnim) {
            void s.offsetWidth;
            s.classList.add('is-entering');
          }
        });
        if (sharedBottomNav) {
          const isMainTab = screenId in SCREEN_TO_TAB;
          sharedBottomNav.classList.toggle('is-hidden', !isMainTab);
          if (isMainTab) syncNavHighlight(SCREEN_TO_TAB[screenId]);
        }
        if (screenId === 'screen-student-id' && typeof window.__aclcLanyardSync === 'function') {
          window.__aclcLanyardSync(true);
        }
      }

      /* Micro-animation C: Shortcut round button expands into page, Back shrinks into button */
      function openFromShortcut(targetScreenId, triggerEl) {
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!triggerEl || !shortcutMorphLayer || reduced) {
          showScreen(targetScreenId, true);
          return;
        }
        const circle = triggerEl.querySelector('.quick-action__circle') || triggerEl;
        const r = circle.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        const maxR = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy));
        lastShortcutOrigin = { cx, cy, startR: Math.max(20, r.width / 2), maxR };

        shortcutMorphLayer.style.transition = 'none';
        shortcutMorphLayer.style.clipPath = `circle(${lastShortcutOrigin.startR}px at ${cx}px ${cy}px)`;
        shortcutMorphLayer.classList.add('is-active');
        void shortcutMorphLayer.offsetWidth;

        shortcutMorphLayer.style.transition = 'clip-path 350ms cubic-bezier(0.4, 0, 0.2, 1), opacity 180ms cubic-bezier(0.4, 0, 0.2, 1)';
        shortcutMorphLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;

        const iconClone = circle.cloneNode(true);
        iconClone.style.position = 'fixed';
        iconClone.style.left = `${r.left}px`;
        iconClone.style.top = `${r.top}px`;
        iconClone.style.width = `${r.width}px`;
        iconClone.style.height = `${r.height}px`;
        iconClone.style.zIndex = '56';
        iconClone.style.pointerEvents = 'none';
        iconClone.style.transition = 'transform 200ms cubic-bezier(0.4,0,0.2,1), opacity 200ms cubic-bezier(0.4,0,0.2,1)';
        document.body.appendChild(iconClone);

        setTimeout(() => {
          showScreen(targetScreenId, true);
          iconClone.style.transform = 'scale(0.01)';
          iconClone.style.opacity = '0';
          shortcutMorphLayer.style.opacity = '0';
          setTimeout(() => {
            iconClone.remove();
            shortcutMorphLayer.classList.remove('is-active');
            shortcutMorphLayer.style.opacity = '';
          }, 210);
        }, 350);
      }

      function returnToDashboardFromSubpage() {
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!lastShortcutOrigin || !shortcutMorphLayer || reduced) {
          showScreen('screen-home', false);
          return;
        }
        const { cx, cy, startR, maxR } = lastShortcutOrigin;
        shortcutMorphLayer.style.transition = 'none';
        shortcutMorphLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;
        shortcutMorphLayer.classList.add('is-active');
        showScreen('screen-home', false);
        void shortcutMorphLayer.offsetWidth;
        shortcutMorphLayer.style.transition = 'clip-path 260ms cubic-bezier(0.4, 0, 0.2, 1), opacity 180ms cubic-bezier(0.4, 0, 0.2, 1)';
        shortcutMorphLayer.style.clipPath = `circle(${startR}px at ${cx}px ${cy}px)`;
        setTimeout(() => {
          shortcutMorphLayer.classList.remove('is-active');
          lastShortcutOrigin = null;
        }, 260);
      }

      showScreen(params.get('screen') || 'screen-home', false);

      document.querySelectorAll('.bottom-nav__item').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          const idx = Number(btn.getAttribute('data-nav-idx'));
          const target = btn.getAttribute('data-goto');
          syncNavHighlight(idx);
          showScreen(target, false);
        });
      });

      document.querySelectorAll('[data-goto]:not(.bottom-nav__item)').forEach((el) => {
        el.addEventListener('click', () => {
          const target = el.getAttribute('data-goto');
          if (el.classList.contains('quick-action') || el.classList.contains('mini-stat-card')) openFromShortcut(target, el);
          else showScreen(target, true);
        });
      });

      document.querySelectorAll('[data-back-home]').forEach((btn) => {
        btn.addEventListener('click', returnToDashboardFromSubpage);
      });

      /* Item 6: Hide bottom nav while keyboard is open */
      document.addEventListener('focusin', (e) => {
        if (e.target && e.target.matches && e.target.matches('input, textarea, select')) {
          document.body.classList.add('is-keyboard-open');
        }
      });
      document.addEventListener('focusout', () => {
        setTimeout(() => {
          const ae = document.activeElement;
          if (!ae || !ae.matches || !ae.matches('input, textarea, select')) {
            document.body.classList.remove('is-keyboard-open');
          }
        }, 90);
      });
      if (window.visualViewport) {
        let baseVh = window.visualViewport.height;
        window.visualViewport.addEventListener('resize', () => {
          const vh = window.visualViewport.height;
          if (vh > baseVh) baseVh = vh;
          const kbLikely = baseVh - vh > 140;
          document.body.classList.toggle('is-keyboard-open', kbLikely);
        });
      }

      /* Item 1 & Micro-animation M: Sign-In scroll shrinks ACLC logo into topbar following finger */
      const signinScroll = document.querySelector('#screen-signin .screen-scroll');
      const signinNotch = document.getElementById('signin-black-notch');
      const signinTopLogo = document.getElementById('signin-topbar-logo');
      if (signinScroll && signinNotch && signinTopLogo) {
        const updateSigninLogoScroll = () => {
          const p = Math.max(0, Math.min(1, signinScroll.scrollTop / 110));
          signinNotch.style.transform = `translateX(-50%) scale(${(1 - p * 0.34).toFixed(3)}) translateY(${(-p * 18).toFixed(1)}px)`;
          signinNotch.style.opacity = String((1 - p * 1.15).toFixed(3));
          signinTopLogo.style.opacity = String(Math.max(0, Math.min(1, (p - 0.32) / 0.55)).toFixed(3));
          signinTopLogo.style.transform = `translate(-50%, -50%) scale(${(0.68 + p * 0.14).toFixed(3)})`;
        };
        signinScroll.addEventListener('scroll', updateSigninLogoScroll, { passive: true });
        updateSigninLogoScroll();
      }

      /* ==========================================================
         HOME: AUTO PING-PONG 4-SLIDE CAROUSEL + STRETCHING PILL DOT
         ========================================================== */
      const promoTrack = document.getElementById('promo-carousel-track');
      const promoArrowBtn = document.getElementById('promo-arrow-btn');
      const promoDotsWrap = document.getElementById('promo-dots');
      let promoDotBtns = Array.from(document.querySelectorAll('#promo-dots .promo-dot-btn'));
      const promoPill = document.getElementById('promo-dots-pill');
      const DEFAULT_BANNER_SLIDES_HTML = promoTrack ? promoTrack.innerHTML : '';
      let TOTAL_SLIDES = 4;
      let currentSlide = 0;
      let slideDir = 1;

      function positionPromoPill(idx, stretch) {
        if (!promoPill || !promoDotBtns[idx]) return;
        const dot = promoDotBtns[idx];
        const centerPx = dot.offsetLeft + dot.offsetWidth / 2;
        if (stretch) {
          promoPill.style.inlineSize = '1.4rem';
          setTimeout(() => { promoPill.style.inlineSize = '0.95rem'; }, 220);
        }
        promoPill.style.left = `${centerPx.toFixed(1)}px`;
      }

      function updateCarouselUI(idx, animatePill) {
        currentSlide = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        promoDotBtns.forEach((d, i) => d.classList.toggle('is-active', i === currentSlide));
        const isLast = currentSlide === TOTAL_SLIDES - 1;
        promoArrowBtn.classList.toggle('is-on-left', isLast);
        promoArrowBtn.setAttribute('aria-label', isLast ? 'Previous slide' : 'Next slide');
        positionPromoPill(currentSlide, !!animatePill);
      }

      function easeStandard(t) {
        // Matches cubic-bezier(0.4, 0, 0.2, 1)
        return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      }

      let promoAnimRaf = null;
      let isAutoScrolling = false;
      function goToSlide(idx) {
        const target = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        const slideW = promoTrack.clientWidth || 350;
        const startLeft = promoTrack.scrollLeft;
        const endLeft = target * slideW;
        updateCarouselUI(target, true);

        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (reduced || Math.abs(endLeft - startLeft) < 1) {
          promoTrack.scrollLeft = endLeft;
          return;
        }
        if (promoAnimRaf) cancelAnimationFrame(promoAnimRaf);
        isAutoScrolling = true;
        promoTrack.style.scrollSnapType = 'none';
        const duration = 500;
        const t0 = performance.now();
        const step = (now) => {
          const p = Math.min(1, (now - t0) / duration);
          promoTrack.scrollLeft = startLeft + (endLeft - startLeft) * easeStandard(p);
          if (p < 1) {
            promoAnimRaf = requestAnimationFrame(step);
          } else {
            promoTrack.scrollLeft = endLeft;
            promoTrack.style.scrollSnapType = '';
            isAutoScrolling = false;
            promoAnimRaf = null;
          }
        };
        promoAnimRaf = requestAnimationFrame(step);
      }

      let promoScrollTimer = null;
      promoTrack.addEventListener('scroll', () => {
        if (isAutoScrolling) return;
        clearTimeout(promoScrollTimer);
        promoScrollTimer = setTimeout(() => {
          if (promoTrack.clientWidth > 0) {
            updateCarouselUI(Math.round(promoTrack.scrollLeft / promoTrack.clientWidth), false);
          }
        }, 60);
      });

      let bannerAutoTimer = null;
      function scheduleNextBannerTick() {
        clearTimeout(bannerAutoTimer);
        bannerAutoTimer = setTimeout(() => {
          const homeScreen = document.getElementById('screen-home');
          if (homeScreen && homeScreen.classList.contains('is-current') && !bannerUserTouching && TOTAL_SLIDES > 1) {
            if (currentSlide >= TOTAL_SLIDES - 1) slideDir = -1;
            else if (currentSlide <= 0) slideDir = 1;
            goToSlide(currentSlide + slideDir);
          }
          scheduleNextBannerTick();
        }, 4000);
      }

      function bindPromoDotClicks() {
        promoDotBtns.forEach((btn) => {
          btn.addEventListener('click', () => {
            goToSlide(Number(btn.getAttribute('data-slide')));
            scheduleNextBannerTick();
          });
        });
      }

      function bindDefaultSlideClicks() {
        promoTrack.querySelectorAll('.promo-slide').forEach((slide) => {
          slide.addEventListener('click', () => {
            const customTitle = slide.getAttribute('data-custom-title');
            const customSub = slide.getAttribute('data-custom-sub');
            if (slide.hasAttribute('data-custom-banner')) {
              if (customTitle || customSub) {
                openOkConfirm(customTitle || 'Campus Announcement', customSub || '', '');
              }
              return;
            }
            const idx = Number(slide.getAttribute('data-slide-idx'));
            if (idx === 0) launchSubpanelByKey('exams');
            else if (idx === 1) openOkConfirm('BS HM & BS TM Enrollment', 'Enroll now for A.Y. 2026–2027 at ACLC College of Ormoc Admissions Office.', '');
            else if (idx === 2) openOkConfirm('BS Criminology — New Course', 'Now accepting freshmen and transferees for BS Criminology A.Y. 2026–2027.', '');
            else openOkConfirm('BSIT & BSCS Enrollment', 'Enroll now in BS Information Technology or BS Computer Science at ACLC College of Ormoc.', '');
          });
        });
      }

      function syncDashboardBanners(customBanners) {
        if (!promoTrack || !promoDotsWrap) return;
        const extras = Array.isArray(customBanners) ? customBanners : [];
        const customHtml = extras.map((b, i) => {
          const esc = (v) => String(v || '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
          return `
            <article class="promo-slide" data-slide-idx="${4 + i}" data-custom-banner="1" data-custom-title="${esc(b.title)}" data-custom-sub="${esc(b.subtitle)}" role="button" tabindex="0" aria-label="${esc(b.title || 'Custom Banner')}">
              <img class="promo-slide__img" src="${esc(b.image_url)}" alt="${esc(b.title || 'Campus Banner')}" />
            </article>
          `;
        }).join('');
        promoTrack.innerHTML = DEFAULT_BANNER_SLIDES_HTML + customHtml;
        TOTAL_SLIDES = 4 + extras.length;

        // Rebuild dots preserving the stretching pill element
        promoDotsWrap.querySelectorAll('.promo-dot-btn').forEach((el) => el.remove());
        for (let i = 0; i < TOTAL_SLIDES; i++) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `promo-dot-btn${i === 0 ? ' is-active' : ''}`;
          btn.setAttribute('data-slide', String(i));
          btn.setAttribute('aria-label', `Slide ${i + 1}`);
          promoDotsWrap.appendChild(btn);
        }
        promoDotBtns = Array.from(promoDotsWrap.querySelectorAll('.promo-dot-btn'));
        bindPromoDotClicks();
        bindDefaultSlideClicks();
        currentSlide = Math.min(currentSlide, TOTAL_SLIDES - 1);
        updateCarouselUI(currentSlide, false);
        requestAnimationFrame(() => positionPromoPill(currentSlide, false));
      }
      window.syncDashboardBanners = syncDashboardBanners;

      promoArrowBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (currentSlide === TOTAL_SLIDES - 1) { slideDir = -1; goToSlide(currentSlide - 1); }
        else if (currentSlide === 0) { slideDir = 1; goToSlide(currentSlide + 1); }
        else goToSlide(currentSlide + slideDir);
        scheduleNextBannerTick();
      });

      bindPromoDotClicks();

      let bannerUserTouching = false;
      const onBannerTouchStart = () => {
        bannerUserTouching = true;
        if (promoAnimRaf) {
          cancelAnimationFrame(promoAnimRaf);
          promoAnimRaf = null;
          isAutoScrolling = false;
          promoTrack.style.scrollSnapType = '';
        }
      };
      const onBannerTouchEnd = () => {
        bannerUserTouching = false;
        scheduleNextBannerTick();
      };
      promoTrack.addEventListener('pointerdown', onBannerTouchStart, { passive: true });
      promoTrack.addEventListener('pointerup', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('pointercancel', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('touchend', onBannerTouchEnd, { passive: true });
      promoTrack.addEventListener('touchcancel', onBannerTouchEnd, { passive: true });

      scheduleNextBannerTick();
      requestAnimationFrame(() => positionPromoPill(0, false));
      window.addEventListener('resize', () => positionPromoPill(currentSlide, false));

      promoTrack.querySelectorAll('.promo-slide').forEach((slide) => {
        slide.addEventListener('click', () => {
          const idx = Number(slide.getAttribute('data-slide-idx'));
          if (idx === 0) launchSubpanelByKey('exams');
          else if (idx === 1) openOkConfirm('BS HM & BS TM Enrollment', 'Enroll now for A.Y. 2026–2027 at ACLC College of Ormoc Admissions Office.', '');
          else if (idx === 2) openOkConfirm('BS Criminology — New Course', 'Now accepting freshmen and transferees for BS Criminology A.Y. 2026–2027.', '');
          else openOkConfirm('BSIT & BSCS Enrollment', 'Enroll now in BS Information Technology or BS Computer Science at ACLC College of Ormoc.', '');
        });
      });

      /* ==========================================================
         ACADEMICS: 5s ANIMATED PROGRESS BARS + 13-SUBJECT SCHEDULE & UP NEXT
         ========================================================== */
      const barsViewport = document.getElementById('bars-viewport');
      const barsTrack = document.getElementById('bars-track');

      function formatSubjectTwoLine(name) {
        const parts = name.trim().split(/\s+/);
        if (parts.length === 2) return `${parts[0]}<br/>${parts[1]}`;
        return name;
      }

      function createBarNode(item, startZero) {
        const col = document.createElement('div');
        col.className = 'bar-col';
        col.dataset.subject = item.subject;
        col.dataset.score = String(item.score);
        const initHeight = startZero ? '0%' : `${Math.max(25, Math.min(100, item.score))}%`;
        col.innerHTML = `
          <span class="bar-Bubble" style="${startZero ? 'opacity:0;transform:translateY(8px);' : ''}">${item.score}</span>
          <div class="bar-track">
            <div class="bar-fill bar-fill--${item.tone}" style="block-size:${initHeight};"></div>
          </div>
          <div class="bar-subject">${formatSubjectTwoLine(item.subject)}</div>
        `;
        col.addEventListener('click', () => {
          openOkConfirm(
            item.subject,
            `Grade: <strong>${item.score}</strong><br/>2nd Sem 2026–2027 · Standing: Passed`,
            ''
          );
        });
        return col;
      }

      function animateScrollLeft(el, targetLeft, durationMs, onDone) {
        const startLeft = el.scrollLeft;
        const delta = targetLeft - startLeft;
        if (Math.abs(delta) < 0.5) { el.scrollLeft = targetLeft; if (onDone) onDone(); return; }
        const t0 = performance.now();
        function frame(now) {
          const p = Math.min(1, (now - t0) / durationMs);
          const ease = 1 - Math.pow(1 - p, 3);
          el.scrollLeft = startLeft + delta * ease;
          if (p < 1) requestAnimationFrame(frame);
          else { el.scrollLeft = targetLeft; if (onDone) onDone(); }
        }
        requestAnimationFrame(frame);
      }

      function renderInitialBars() {
        barsTrack.innerHTML = '';
        state.activeBars.forEach((item) => barsTrack.appendChild(createBarNode(item, false)));
        barsViewport.scrollLeft = 0;
        recalcAverage();
      }

      function recalcAverage() {
        if (!state.activeBars.length) return;
        const avg = Math.round(state.activeBars.reduce((acc, b) => acc + Number(b.score), 0) / state.activeBars.length);
        const avgEl = document.getElementById('grades-avg-val');
        if (avgEl) avgEl.textContent = String(avg);
      }

      function stepProgressCycle() {
        if (state.isUserDraggingBars) return;
        const vpWidth = barsViewport.clientWidth;
        if (state.nextPhaseIsAdd) {
          if (!state.subjectQueue.length) return;
          const nextItem = state.subjectQueue.shift();
          state.activeBars.push(nextItem);
          const newNode = createBarNode(nextItem, true);
          barsTrack.appendChild(newNode);
          recalcAverage();
          requestAnimationFrame(() => requestAnimationFrame(() => {
            const fill = newNode.querySelector('.bar-fill');
            const bub = newNode.querySelector('.bar-Bubble');
            if (fill) fill.style.blockSize = `${Math.max(25, Math.min(100, nextItem.score))}%`;
            if (bub) { bub.style.opacity = '1'; bub.style.transform = 'translateY(0)'; }
            if (vpWidth > 0) animateScrollLeft(barsViewport, vpWidth / 3, 500);
          }));
          state.nextPhaseIsAdd = false;
        } else {
          if (state.activeBars.length <= 3) { state.nextPhaseIsAdd = true; return; }
          const firstNode = barsTrack.firstElementChild;
          const removed = state.activeBars.shift();
          state.subjectQueue.push(removed);
          recalcAverage();
          if (!firstNode) { state.nextPhaseIsAdd = true; return; }
          const colW = vpWidth > 0 ? vpWidth / 3 : 0;
          firstNode.style.opacity = '0';
          if (vpWidth > 0 && barsViewport.scrollLeft < colW - 2) {
            animateScrollLeft(barsViewport, colW, 500, () => { firstNode.remove(); barsViewport.scrollLeft = 0; });
          } else {
            setTimeout(() => {
              const prevScroll = barsViewport.scrollLeft;
              firstNode.remove();
              barsViewport.scrollLeft = Math.max(0, prevScroll - colW);
            }, 500);
          }
          state.nextPhaseIsAdd = true;
        }
      }

      let dragStartX = 0, dragScrollStart = 0;
      barsViewport.addEventListener('pointerdown', (e) => {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        state.isUserDraggingBars = true; dragStartX = e.clientX; dragScrollStart = barsViewport.scrollLeft;
      });
      window.addEventListener('pointermove', (e) => {
        if (!state.isUserDraggingBars) return;
        const dx = e.clientX - dragStartX;
        if (Math.abs(dx) > 4) barsViewport.scrollLeft = dragScrollStart - dx;
      });
      window.addEventListener('pointerup', () => {
        if (state.isUserDraggingBars) setTimeout(() => { state.isUserDraggingBars = false; }, 800);
      });

      renderInitialBars();
      setInterval(stepProgressCycle, 5000);

      /* Live Next-Class Resolver + Grouped Scrollable Schedule */
      function getNextClass(now) {
        const nowDay = now.getDay();
        const nowMin = now.getHours() * 60 + now.getMinutes();
        for (let offset = 0; offset <= 7; offset++) {
          const checkDay = (nowDay + offset) % 7;
          const todays = CLASS_SCHEDULE
            .filter((c) => c.days.includes(checkDay))
            .sort((a, b) => a.startMin - b.startMin);
          for (const cls of todays) {
            if (offset > 0 || cls.startMin > nowMin) {
              return { ...cls, dayLabel: offset === 0 ? 'Today' : (offset === 1 ? 'Tomorrow' : DAY_NAMES[checkDay]) };
            }
          }
        }
        return { ...CLASS_SCHEDULE[0], dayLabel: 'Mon' };
      }

      function renderScheduleAndUpNext() {
        const next = getNextClass(new Date());
        document.getElementById('upnext-class-title').textContent = next.subject;
        document.getElementById('upnext-class-sub').textContent = `${next.dayLabel} · ${next.time} · ${next.room}`;

        const upCard = document.getElementById('upnext-class-card');
        upCard.onclick = () => openOkConfirm(
          'Up Next Class',
          `<strong>${next.subject}</strong><br/>${next.dayLabel} · ${next.time}<br/>Room: ${next.room} (${next.group})`,
          'NEXT'
        );

        const listWrap = document.getElementById('academics-schedule-list');
        listWrap.innerHTML = '';
        ['MON/THU', 'WED', 'WED/SAT', 'SAT'].forEach((grp) => {
          const items = CLASS_SCHEDULE.filter((c) => c.group === grp);
          const card = document.createElement('div');
          card.className = 'schedule-group-card';
          card.innerHTML = `<div class="schedule-day-badge">${grp}</div>`;
          items.forEach((cls) => {
            const isNext = cls.subject === next.subject && cls.group === next.group && cls.time === next.time;
            const row = document.createElement('button');
            row.type = 'button';
            row.className = `schedule-row ${isNext ? 'is-next' : ''}`;
            row.innerHTML = `
              <div class="schedule-row__info">
                <div class="schedule-row__title">${cls.subject}</div>
                <div class="schedule-row__time">${cls.time}${isNext ? ' · Up next' : ''}</div>
              </div>
              <span class="schedule-row__room">${cls.room}</span>
            `;
            row.addEventListener('click', () => openOkConfirm(
              cls.subject,
              `Schedule: ${cls.group} · ${cls.time}<br/>Room: ${cls.room}`,
              'CLASS'
            ));
            card.appendChild(row);
          });
          listWrap.appendChild(card);
        });
      }

      renderScheduleAndUpNext();
      setInterval(renderScheduleAndUpNext, 60000);

      /* ==========================================================
         STUDENT ID: REAL-IMAGE LANYARD + SMOOTH 4-WAY SPRING PHYSICS
         (Uses real lanyard_strap.png textured onto a smooth Bezier
         mesh + metal hook clasp; effortless 4-way drag including up,
         zero buckling, zero snapping, mathematically locked hook)
         ========================================================== */
      class LanyardImageSim {
        constructor(rigEl) {
          this.rigEl = rigEl;
          this.canvas = document.getElementById('sid-ribbon-canvas');
          this.gl = null;
          this.glOk = false;
          this.ctx = null;
          this.dringEl = document.getElementById('sid-dring-img');
          this.hookEl = document.getElementById('sid-hook-img');
          this.collarEl = document.getElementById('sid-collar-loop');
          this.cardWrap = document.getElementById('sid-card-flip');
          this.card3d = document.getElementById('sid-card-3d');

          this.initGL();

          this.strapImg = new Image();
          this.strapLoaded = false;
          this.strapImg.onload = () => {
            this.strapLoaded = true;
            this.uploadStrapTexture();
            this.render();
          };
          if (this.canvas && this.canvas.dataset.strapSrc) {
            this.strapImg.src = this.canvas.dataset.strapSrc;
            if (this.strapImg.complete && this.strapImg.naturalWidth > 0) {
              this.strapLoaded = true;
              this.uploadStrapTexture();
            }
          }

          this.cardW = 204;
          this.cardH = 340;
          this.holeOffset = 19;
          this.dRingOriginY = 10;
          this.CLASP_LEN = 66;
          this.HOLE_TO_COM = this.cardH / 2 - this.holeOffset; // 151px

          this.rigW = 390;
          this.rigH = 556;
          this.dpr = 1;
          this.pinX = 195;
          this.pinY = -14;
          this.baseRopeLen = 164;

          // Smooth clip (D-ring) state
          this.clipX = this.pinX;
          this.clipY = this.pinY + this.baseRopeLen;
          this.vx = 0;
          this.vy = 0;
          this.prevVx = 0;

          // Smooth Bezier control point for natural strap drape & whip
          this.ctrlX = this.pinX;
          this.ctrlY = this.pinY + this.baseRopeLen * 0.5;
          this.ctrlVx = 0;
          this.ctrlVy = 0;
          this.bowSign = 0.65;

          // Secondary card pendulum angle (radians; 0 = straight down, + = bottom right)
          this.swayClock = 0;
          this.cardAng = 0.155; // ~9 deg natural sway start (never stuck dead upright)
          this.cardAngVel = 0;
          this.claspAng = 0;
          this.lastSlackRatio = 0;
          this.swivelAng = 0;
          this.swivelVel = 0;
          this.focused = false;
          this.hintEl = document.getElementById('sid-flip-hint');

          // Drag state
          this.drag = {
            active: false,
            pointerId: null,
            grabOffX: 0,
            grabOffY: 0,
            targetX: this.clipX,
            targetY: this.clipY,
          };

          this.fixedDt = 1 / 120;
          this.maxSubSteps = 6;
          this.acc = 0;
          this.measuredOnce = false;

          this.measure(false);
          this.bindEvents();
          if (typeof ResizeObserver !== 'undefined') {
            this.ro = new ResizeObserver(() => this.measure(false));
            this.ro.observe(this.rigEl);
          }
          this.lastTime = performance.now();
          this.loop = (now) => this.tick(now);
          requestAnimationFrame(this.loop);
        }

        measure(withEntranceSwing) {
          const w = this.rigEl.clientWidth || 390;
          const h = this.rigEl.clientHeight || 584;
          if (w < 40 || h < 40) return;

          const sizeChanged = !this.measuredOnce || Math.abs(w - this.rigW) > 2 || Math.abs(h - this.rigH) > 2;
          this.rigW = w;
          this.rigH = h;
          this.dpr = Math.min(window.devicePixelRatio || 1, 2.5);
          this.pinX = Math.round(this.rigW * 0.50);
          this.pinY = -14;
          this.baseRopeLen = 158;

          if (this.canvas) {
            this.canvas.width = Math.round(this.rigW * this.dpr);
            this.canvas.height = Math.round(this.rigH * this.dpr);
          }

          if (sizeChanged) {
            this.clipX = this.pinX;
            this.clipY = this.pinY + this.baseRopeLen;
            this.vx = 0;
            this.vy = 0;
            this.prevVx = 0;
            this.ctrlX = this.pinX;
            this.ctrlY = this.pinY + this.baseRopeLen * 0.5;
            this.ctrlVx = 0;
            this.ctrlVy = 0;
            this.cardAng = 0;
            this.cardAngVel = 0;
            this.claspAng = 0;
            this.swivelAng = 0;
            this.swivelVel = 0;
            this.measuredOnce = true;
          }

          if (withEntranceSwing) {
            this.vx = 165;
            this.cardAngVel = -0.65;
            this.swivelVel = 2.4;
          }
          this.render();
        }

        softClampTarget(rawX, rawY) {
          // Keep card and lanyard strictly inside screen and never covering the "Student ID" title
          const minX = Math.max(108, this.cardW * 0.54);
          const maxX = this.rigW - Math.max(108, this.cardW * 0.54);
          const minY = 26; // Full upward lift range
          const maxY = this.rigH - 195;

          let tx = Math.max(minX, Math.min(maxX, rawX));
          let ty = Math.max(minY, Math.min(maxY, rawY));

          // Smooth asymptotic rubber-band beyond rest length (never a hard snap wall)
          const dx = tx - this.pinX;
          const dy = ty - this.pinY;
          const d = Math.hypot(dx, dy) || 1;
          if (d > this.baseRopeLen) {
            const maxStretch = 46;
            const effD = this.baseRopeLen + maxStretch * Math.tanh((d - this.baseRopeLen) / maxStretch);
            tx = this.pinX + (dx / d) * effD;
            ty = this.pinY + (dy / d) * effD;
          }
          return { x: tx, y: ty };
        }

        bindEvents() {
          this.rigEl.addEventListener('pointerdown', (e) => {
            if (!this.measuredOnce) this.measure(false);
            const onCard = !!(e.target && e.target.closest && e.target.closest('#sid-card-flip'));
            // Only intercept touch/drag on the ID card itself so swiping outside it scrolls the panel freely!
            if (!onCard) return;

            this.drag.startX = e.clientX;
            this.drag.startY = e.clientY;
            this.drag.moved = 0;
            this.drag.onCard = true;
            this.drag.active = true;
            this.drag.pointerId = e.pointerId;

            const r = this.rigEl.getBoundingClientRect();
            const px = e.clientX - r.left;
            const py = e.clientY - r.top;
            this.drag.grabOffX = px - this.clipX;
            this.drag.grabOffY = py - this.clipY;
            this.drag.targetX = this.clipX;
            this.drag.targetY = this.clipY;
            try { this.rigEl.setPointerCapture(e.pointerId); } catch (_) {}
          });

          this.rigEl.addEventListener('pointermove', (e) => {
            if (!this.drag.active) return;
            this.drag.moved = Math.max(this.drag.moved, Math.hypot(e.clientX - this.drag.startX, e.clientY - this.drag.startY));
            // If user starts dragging while in focused inspect mode, smoothly exit focus so they can drag immediately!
            if (this.focused) {
              if (this.drag.moved > 12) {
                this.exitFocusImmediate();
              } else {
                return;
              }
            }
            const r = this.rigEl.getBoundingClientRect();
            const px = e.clientX - r.left;
            const py = e.clientY - r.top;
            const clamped = this.softClampTarget(px - this.drag.grabOffX, py - this.drag.grabOffY);
            this.drag.targetX = clamped.x;
            this.drag.targetY = clamped.y;
          });

          const end = (e) => {
            if (!this.drag.active) return;
            this.drag.active = false;
            this.drag.pointerId = null;
            if (e && e.type === 'pointerup' && this.drag.moved <= 8 && this.drag.onCard) {
              this.toggleFocus();
              return;
            }
            if (this.focused) return;
            this.vx = Math.max(-1100, Math.min(1100, this.vx));
            this.vy = Math.max(-1100, Math.min(1100, this.vy));
            this.swivelVel = Math.max(-3.6, Math.min(3.6, this.swivelVel - this.vx * 0.0032));
          };
          this.rigEl.addEventListener('pointerup', end);
          this.rigEl.addEventListener('pointercancel', end);
        }

        exitFocusImmediate() {
          this.focused = false;
          this.rigEl.classList.remove('is-focused');
          if (this.hintEl) this.hintEl.textContent = 'Drag to swing · Tap card to inspect';
          if (this.canvas) { this.canvas.style.transition = ''; this.canvas.style.transform = 'translate3d(0, 0, 0)'; }
          if (this.dringEl) this.dringEl.style.transition = '';
          if (this.hookEl) this.hookEl.style.transition = '';
          if (this.collarEl) this.collarEl.style.transition = '';
          if (this.cardWrap) this.cardWrap.classList.remove('is-focus-anim');
          if (this.card3d) this.card3d.classList.remove('is-focus-anim');
        }

        toggleFocus() {
          this.focused = !this.focused;
          if (this.focused) {
            // Micro-animation G: Lanyard slides up & out (250ms), then card straightens, centers, and grows (400ms)
            this.rigEl.classList.add('is-focused');
            if (this.hintEl) this.hintEl.textContent = 'Tap card to go back';
            const slideUp = 'translate3d(0, -220px, 0)';
            if (this.canvas) { this.canvas.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.canvas.style.transform = slideUp; }
            if (this.dringEl) { this.dringEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.dringEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(1)}px, -220px, 0)`; }
            if (this.hookEl) { this.hookEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.hookEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(1)}px, -220px, 0)`; }
            if (this.collarEl) { this.collarEl.style.transition = 'transform 250ms cubic-bezier(0.4,0,0.2,1), opacity 250ms cubic-bezier(0.4,0,0.2,1)'; this.collarEl.style.transform = `translate3d(${(this.clipX - 19).toFixed(1)}px, -220px, 0)`; }

            setTimeout(() => {
              if (!this.focused) return;
              const cx = (this.rigW - this.cardW) * 0.5;
              const cy = Math.max(96, (this.rigH - this.cardH) * 0.36);
              if (this.cardWrap) {
                this.cardWrap.classList.add('is-focus-anim');
                this.cardWrap.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0) rotate(0deg) scale(1.03)`;
              }
              if (this.card3d) {
                this.card3d.classList.add('is-focus-anim');
                this.card3d.style.transform = 'rotateX(0deg) rotateY(0deg)';
              }
            }, 130);
          } else {
            if (this.hintEl) this.hintEl.textContent = 'Drag to swing · Tap card to inspect';
            this.vx = 0; this.vy = 0; this.cardAngVel = 0; this.swivelAng = 0; this.swivelVel = 0;
            this.clipX = this.pinX; this.clipY = this.pinY + this.baseRopeLen;
            const holeX = this.clipX;
            const holeY = this.clipY + this.CLASP_LEN;
            if (this.cardWrap) {
              this.cardWrap.classList.add('is-focus-anim');
              this.cardWrap.style.transform = `translate3d(${(holeX - 102).toFixed(1)}px, ${(holeY - this.holeOffset).toFixed(1)}px, 0) rotate(0deg) scale(1)`;
            }
            setTimeout(() => {
              this.rigEl.classList.remove('is-focused');
              if (this.canvas) this.canvas.style.transform = 'translate3d(0, 0, 0)';
              setTimeout(() => {
                if (this.canvas) this.canvas.style.transition = '';
                if (this.dringEl) this.dringEl.style.transition = '';
                if (this.hookEl) this.hookEl.style.transition = '';
                if (this.collarEl) this.collarEl.style.transition = '';
                if (this.cardWrap) this.cardWrap.classList.remove('is-focus-anim');
                if (this.card3d) this.card3d.classList.remove('is-focus-anim');
              }, 280);
            }, 160);
          }
        }

        stepPhysics(dt) {
          if (this.focused) return;
          this.prevVx = this.vx;

          if (this.drag.active) {
            // Ultra-responsive critically-damped 1:1 follow in all 4 directions
            const follow = 1 - Math.exp(-36 * dt);
            const nx = this.clipX + (this.drag.targetX - this.clipX) * follow;
            const ny = this.clipY + (this.drag.targetY - this.clipY) * follow;
            const instVx = (nx - this.clipX) / dt;
            const instVy = (ny - this.clipY) / dt;
            const vBlend = 1 - Math.exp(-26 * dt);
            this.vx += (instVx - this.vx) * vBlend;
            this.vy += (instVy - this.vy) * vBlend;
            this.clipX = nx;
            this.clipY = ny;
          } else {
            // Free gravity + unilateral elastic rope tension (pulls when taut, free-falls smoothly when slack)
            const gravity = 2050;
            this.vy += gravity * dt;

            const dx = this.clipX - this.pinX;
            const dy = this.clipY - this.pinY;
            const dist = Math.hypot(dx, dy) || 1e-4;
            const rx = dx / dist;
            const ry = dy / dist;

            if (dist > this.baseRopeLen) {
              const stretch = dist - this.baseRopeLen;
              const vRad = this.vx * rx + this.vy * ry;
              const aRad = -260 * stretch - 16 * vRad;
              this.vx += rx * aRad * dt;
              this.vy += ry * aRad * dt;
            }

            // Smooth viscous air damping
            const air = Math.exp(-1.2 * dt);
            this.vx *= air;
            this.vy *= air;

            this.clipX += this.vx * dt;
            this.clipY += this.vy * dt;

            // Gentle safety cap on extreme flicks so card never leaves screen
            const ndx = this.clipX - this.pinX;
            const ndy = this.clipY - this.pinY;
            const nd = Math.hypot(ndx, ndy) || 1;
            const maxLen = this.baseRopeLen + 52;
            if (nd > maxLen) {
              const s = maxLen / nd;
              this.clipX = this.pinX + ndx * s;
              this.clipY = this.pinY + ndy * s;
              const vOut = (this.vx * ndx + this.vy * ndy) / nd;
              if (vOut > 0) {
                this.vx -= (ndx / nd) * vOut * 0.85;
                this.vy -= (ndy / nd) * vOut * 0.85;
              }
            }
            this.clipX = Math.max(106, Math.min(this.rigW - 106, this.clipX));
            this.clipY = Math.max(20, Math.min(this.rigH - 175, this.clipY));
          }

          // Advance continuous sway clock
          this.swayClock += dt;

          // Smooth cubic Bezier lower control point (no sideways hairpin kinks!)
          const dx = this.clipX - this.pinX;
          const dy = this.clipY - this.pinY;
          const dist = Math.hypot(dx, dy) || 1;
          const lowerX = this.pinX * 0.35 + this.clipX * 0.65;
          const lowerY = this.pinY * 0.35 + this.clipY * 0.65;

          const slack = Math.max(0, this.baseRopeLen - dist);
          this.lastSlackRatio = Math.min(1, slack / (this.baseRopeLen * 0.72));

          const cAx = (lowerX - this.ctrlX) * 145 - this.ctrlVx * 17;
          const cAy = (lowerY - this.ctrlY) * 145 - this.ctrlVy * 17;
          this.ctrlVx += cAx * dt;
          this.ctrlVy += cAy * dt;
          this.ctrlX += this.ctrlVx * dt;
          this.ctrlY += this.ctrlVy * dt;

          // Gentle continuous natural sway (~6° to 12° pendulum feel, never frozen dead-upright)
          const idleTargetAng = (9.0 * Math.sin(this.swayClock * 1.15) + 2.6 * Math.sin(this.swayClock * 0.53)) * (Math.PI / 180);

          // Secondary card pendulum angle (smooth inertia, zero hard clamps!)
          // A slack ribbon exerts no torque on the card — only taut tension couples the angle
          const taut = Math.max(0, 1 - this.lastSlackRatio * 1.15);
          const ropeEndAng = Math.atan2(this.clipX - this.ctrlX, Math.max(18, this.clipY - this.ctrlY));
          const clipAx = Math.max(-1800, Math.min(1800, (this.vx - this.prevVx) / dt));

          let angTorque = -24 * Math.sin(this.cardAng - idleTargetAng)
            + (ropeEndAng - this.cardAng) * (9.5 * taut)
            - clipAx * 0.00052;

          // Soft smooth angular restoring cushion past ±34 deg (never snaps)
          const softLim = 0.59;
          if (Math.abs(this.cardAng) > softLim) {
            angTorque -= (this.cardAng - Math.sign(this.cardAng) * softLim) * 42;
          }

          this.cardAngVel += angTorque * dt;
          this.cardAngVel *= Math.exp(-3.4 * dt);
          this.cardAng += this.cardAngVel * dt;

          this.claspAng = ropeEndAng * (0.42 * taut) + this.cardAng * (1 - 0.42 * taut);

          // Single swivel joint between D-ring and hook (capped at scaleX >= 0.80, settles flat)
          const maxSwivel = 0.6435; // acos(0.80) ≈ 36.87 deg
          const swivelAcc = -24 * this.swivelAng - 2.3 * this.swivelVel - clipAx * 0.00085;
          this.swivelVel += swivelAcc * dt;
          this.swivelAng += this.swivelVel * dt;
          if (Math.abs(this.swivelAng) > maxSwivel) {
            this.swivelAng = Math.sign(this.swivelAng) * maxSwivel;
            this.swivelVel *= -0.25;
          }
          if (!this.drag.active && Math.abs(this.swivelAng) < 0.004 && Math.abs(this.swivelVel) < 0.015) {
            this.swivelAng = 0;
            this.swivelVel = 0;
          }
        }

        drawTexturedTri(ctx, img, x0, y0, x1, y1, x2, y2, u0, v0, u1, v1, u2, v2, expAmt, brightness) {
          const area2 = Math.abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0));
          if (area2 < 0.25) return;

          // Slight outward expansion eliminates anti-aliasing hairline seams without poking past fold crests
          const cx = (x0 + x1 + x2) / 3;
          const cy = (y0 + y1 + y2) / 3;
          const exp = expAmt;
          const ex = (x, y) => {
            const dx = x - cx;
            const dy = y - cy;
            const l = Math.hypot(dx, dy) || 1;
            return [x + (dx / l) * exp, y + (dy / l) * exp];
          };
          const [px0, py0] = ex(x0, y0);
          const [px1, py1] = ex(x1, y1);
          const [px2, py2] = ex(x2, y2);

          const denom = u0 * (v1 - v2) + u1 * (v2 - v0) + u2 * (v0 - v1);
          if (Math.abs(denom) < 1e-6) return;

          const a = (x0 * (v1 - v2) + x1 * (v2 - v0) + x2 * (v0 - v1)) / denom;
          const b = (y0 * (v1 - v2) + y1 * (v2 - v0) + y2 * (v0 - v1)) / denom;
          const c = (x0 * (u2 - u1) + x1 * (u0 - u2) + x2 * (u1 - u0)) / denom;
          const d = (y0 * (u2 - u1) + y1 * (u0 - u2) + y2 * (u1 - u0)) / denom;
          const e = (x0 * (u1 * v2 - u2 * v1) + x1 * (u2 * v0 - u0 * v2) + x2 * (u0 * v1 - u1 * v0)) / denom;
          const f = (y0 * (u1 * v2 - u2 * v1) + y1 * (u2 * v0 - u0 * v2) + y2 * (u0 * v1 - u1 * v0)) / denom;

          ctx.save();
          if (brightness < 0.99) {
            ctx.filter = `brightness(${brightness.toFixed(2)})`;
          }
          ctx.beginPath();
          ctx.moveTo(px0, py0);
          ctx.lineTo(px1, py1);
          ctx.lineTo(px2, py2);
          ctx.closePath();
          ctx.clip();
          ctx.transform(a, b, c, d, e, f);
          ctx.drawImage(img, 0, 0);
          ctx.restore();
        }

        initGL() {
          if (!this.canvas) return;
          try {
            const gl = this.canvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true });
            if (!gl) throw new Error('no-webgl');
            const vsSrc = `
              attribute vec2 a_pos;
              attribute vec2 a_uv;
              attribute float a_shade;
              uniform vec2 u_res;
              varying vec2 v_uv;
              varying float v_shade;
              void main() {
                vec2 clip = (a_pos / u_res) * 2.0 - 1.0;
                gl_Position = vec4(clip.x, -clip.y, 0.0, 1.0);
                v_uv = a_uv;
                v_shade = a_shade;
              }
            `;
            const fsSrc = `
              precision mediump float;
              uniform sampler2D u_tex;
              varying vec2 v_uv;
              varying float v_shade;
              void main() {
                vec4 c = texture2D(u_tex, v_uv);
                gl_FragColor = vec4(c.rgb * v_shade, c.a);
              }
            `;
            const compile = (type, src) => {
              const s = gl.createShader(type);
              gl.shaderSource(s, src);
              gl.compileShader(s);
              if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
              return s;
            };
            const prog = gl.createProgram();
            gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
            gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
            gl.linkProgram(prog);
            if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));

            this.gl = gl;
            this.glProg = prog;
            this.aPos = gl.getAttribLocation(prog, 'a_pos');
            this.aUv = gl.getAttribLocation(prog, 'a_uv');
            this.aShade = gl.getAttribLocation(prog, 'a_shade');
            this.uRes = gl.getUniformLocation(prog, 'u_res');
            this.uTex = gl.getUniformLocation(prog, 'u_tex');
            this.glBuf = gl.createBuffer();
            this.glTex = gl.createTexture();
            this.glOk = true;
          } catch (_) {
            this.gl = null;
            this.glOk = false;
            this.ctx = this.canvas.getContext('2d');
          }
        }

        uploadStrapTexture() {
          if (!this.glOk || !this.gl || !this.strapLoaded) return;
          const gl = this.gl;
          gl.bindTexture(gl.TEXTURE_2D, this.glTex);
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.strapImg);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          this.glTexReady = true;
        }

        renderStrap() {
          if (!this.strapLoaded || (!this.glOk && !this.ctx)) return;

          const img = this.strapImg;
          const sw = img.naturalWidth;
          const sh = img.naturalHeight;
          const halfW = ((this.baseRopeLen + 4) * (sw / sh)) * 0.5;

          // Base monotonic cubic Bezier: p0 & p1 stay straight down at the top edge
          // and p1y never drops below p3y so the cross-section normal NEVER flips!
          const p0x = this.pinX;
          const p0y = this.pinY;
          // Tuck strap end 9px into D-ring along claspAng so collar & D-ring are permanently welded
          const p3x = this.clipX + Math.sin(this.claspAng) * 9;
          const p3y = this.clipY + Math.cos(this.claspAng) * 9;
          const spanY = Math.max(18, p3y - p0y);
          const p1x = this.pinX;
          const p1y = p0y + Math.min(72, spanY * 0.48);
          const p2x = this.ctrlX;
          const p2y = Math.max(p1y + 4, Math.min(p3y - 2, this.ctrlY));

          // 3D Y-Z arc fold amount when lifted upward (folds smoothly over itself in Z, zero 2D inversion!)
          const dist = Math.hypot(p3x - p0x, p3y - p0y);
          const slack = Math.max(0, this.baseRopeLen - dist);

          const steps = 64;
          const leftPts = new Array(steps + 1);
          const rightPts = new Array(steps + 1);
          const zVals = new Array(steps + 1);
          const yVals = new Array(steps + 1);
          const vShades = new Array(steps + 1);

          for (let i = 0; i <= steps; i++) {
            const t = i / steps;
            const mt = 1 - t;
            const mt2 = mt * mt;
            const t2 = t * t;

            const bx = mt2 * mt * p0x + 3 * mt2 * t * p1x + 3 * mt * t2 * p2x + t2 * t * p3x;
            const baseY = mt2 * mt * p0y + 3 * mt2 * t * p1y + 3 * mt * t2 * p2y + t2 * t * p3y;

            // Smooth 3D cloth arc in Y-Z plane: z(0)=0 and z(1)=0 so bottom collar width ALWAYS matches D-ring 1:1
            const foldY = slack > 0.5 ? slack * 0.34 * Math.sin(Math.PI * t) : 0;
            const z = slack > 0.5 ? slack * 0.42 * Math.sin(Math.PI * t) : 0;
            const by = baseY + foldY;

            // Width normal comes from monotonic base curve, smoothly welded to exact claspAng at bottom (t -> 1)
            let tx = 3 * mt2 * (p1x - p0x) + 6 * mt * t * (p2x - p1x) + 3 * t2 * (p3x - p2x);
            let ty = 3 * mt2 * (p1y - p0y) + 6 * mt * t * (p2y - p1y) + 3 * t2 * (p3y - p2y);
            ty = Math.max(12, ty);
            const len = Math.hypot(tx, ty) || 1;
            tx /= len;
            ty /= len;
            let nx = ty;
            let ny = -tx;
            if (t > 0.70) {
              const wWeld = (t - 0.70) / 0.30;
              const sWeld = wWeld * wWeld * (3 - 2 * wWeld);
              const cNx = Math.cos(this.claspAng);
              const cNy = -Math.sin(this.claspAng);
              nx = nx * (1 - sWeld) + cNx * sWeld;
              ny = ny * (1 - sWeld) + cNy * sWeld;
              const nl = Math.hypot(nx, ny) || 1;
              nx /= nl;
              ny /= nl;
            }

            // Subtle 3D perspective lift as the front of the fold arches closer to the viewer
            const perspW = halfW * (1 + z * 0.00075);
            leftPts[i] = [bx - nx * perspW, by - ny * perspW];
            rightPts[i] = [bx + nx * perspW, by + ny * perspW];
            zVals[i] = z;
            yVals[i] = by;
          }

          // Smooth per-vertex cylindrical fold shading
          for (let i = 0; i <= steps; i++) {
            const i0 = Math.max(0, i - 1);
            const i1 = Math.min(steps, i + 1);
            const dySeg = yVals[i1] - yVals[i0];
            const dzSeg = zVals[i1] - zVals[i0];
            const seg3d = Math.hypot(dySeg, dzSeg) || 1;
            const facing = Math.abs(dySeg) / seg3d;
            const shade = slack > 2 ? (1 - facing) * 0.22 + (dySeg < 0 ? 0.0 : 0.04 * (slack / this.baseRopeLen)) : 0;
            vShades[i] = Math.max(0.74, 1 - shade);
          }

          // Painter-sort quads back-to-front by Z so the folded arc overlaps cleanly over itself
          const quads = new Array(steps);
          for (let i = 0; i < steps; i++) {
            quads[i] = {
              i,
              avgZ: (zVals[i] + zVals[i + 1]) * 0.5,
              segH: Math.abs(yVals[i + 1] - yVals[i]),
            };
          }
          quads.sort((a, b) => a.avgZ - b.avgZ || a.i - b.i);

          // WebGL GPU rendering of real lanyard_strap.png -> ZERO white seams between triangles!
          if (this.glOk && this.gl && this.glTexReady) {
            const gl = this.gl;
            gl.viewport(0, 0, this.canvas.width, this.canvas.height);
            gl.clearColor(0, 0, 0, 0);
            gl.clear(gl.COLOR_BUFFER_BIT);
            gl.enable(gl.BLEND);
            gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
            gl.useProgram(this.glProg);
            gl.uniform2f(this.uRes, this.rigW, this.rigH);
            gl.activeTexture(gl.TEXTURE0);
            gl.bindTexture(gl.TEXTURE_2D, this.glTex);
            gl.uniform1i(this.uTex, 0);

            const verts = new Float32Array(steps * 6 * 5);
            let p = 0;
            for (let q = 0; q < quads.length; q++) {
              const i = quads[q].i;
              const v0 = i / steps;
              const v1 = (i + 1) / steps;
              const [lx0, ly0] = leftPts[i];
              const [rx0, ry0] = rightPts[i];
              const [lx1, ly1] = leftPts[i + 1];
              const [rx1, ry1] = rightPts[i + 1];
              const s0 = vShades[i];
              const s1 = vShades[i + 1];

              // Tri 1: L0, R0, L1
              verts[p++] = lx0; verts[p++] = ly0; verts[p++] = 0; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = rx0; verts[p++] = ry0; verts[p++] = 1; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = lx1; verts[p++] = ly1; verts[p++] = 0; verts[p++] = v1; verts[p++] = s1;
              // Tri 2: R0, R1, L1
              verts[p++] = rx0; verts[p++] = ry0; verts[p++] = 1; verts[p++] = v0; verts[p++] = s0;
              verts[p++] = rx1; verts[p++] = ry1; verts[p++] = 1; verts[p++] = v1; verts[p++] = s1;
              verts[p++] = lx1; verts[p++] = ly1; verts[p++] = 0; verts[p++] = v1; verts[p++] = s1;
            }

            gl.bindBuffer(gl.ARRAY_BUFFER, this.glBuf);
            gl.bufferData(gl.ARRAY_BUFFER, verts, gl.DYNAMIC_DRAW);
            const stride = 5 * 4;
            gl.enableVertexAttribArray(this.aPos);
            gl.vertexAttribPointer(this.aPos, 2, gl.FLOAT, false, stride, 0);
            gl.enableVertexAttribArray(this.aUv);
            gl.vertexAttribPointer(this.aUv, 2, gl.FLOAT, false, stride, 2 * 4);
            gl.enableVertexAttribArray(this.aShade);
            gl.vertexAttribPointer(this.aShade, 1, gl.FLOAT, false, stride, 4 * 4);
            gl.drawArrays(gl.TRIANGLES, 0, steps * 6);
            return;
          }

          // Canvas 2D fallback (only if WebGL is unavailable)
          if (!this.ctx) return;
          const ctx = this.ctx;
          ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
          ctx.clearRect(0, 0, this.rigW, this.rigH);
          ctx.imageSmoothingEnabled = true;
          ctx.imageSmoothingQuality = 'high';
          for (let q = 0; q < quads.length; q++) {
            const { i, segH } = quads[q];
            const v0 = (i / steps) * sh;
            const v1 = ((i + 1) / steps) * sh;
            const [lx0, ly0] = leftPts[i];
            const [rx0, ry0] = rightPts[i];
            const [lx1, ly1] = leftPts[i + 1];
            const [rx1, ry1] = rightPts[i + 1];
            const expAmt = Math.min(0.55, Math.max(0.15, segH * 0.35));
            const brightness = (vShades[i] + vShades[i + 1]) * 0.5;
            this.drawTexturedTri(ctx, img, lx0, ly0, rx0, ry0, lx1, ly1, 0, v0, sw, v0, 0, v1, expAmt, brightness);
            this.drawTexturedTri(ctx, img, rx0, ry0, rx1, ry1, lx1, ly1, sw, v0, sw, v1, 0, v1, expAmt, brightness);
          }
        }

        render() {
          if (this.focused) return;
          const radToDeg = 180 / Math.PI;
          const claspDeg = -this.claspAng * radToDeg;
          const cardDeg = -this.cardAng * radToDeg;

          // Mathematically welded hook throat position
          const holeX = this.clipX + Math.sin(this.claspAng) * this.CLASP_LEN;
          const holeY = this.clipY + Math.cos(this.claspAng) * this.CLASP_LEN;

          this.renderStrap();

          const swivelScale = Math.max(0.80, Math.cos(this.swivelAng));
          const swivelDeg = this.swivelAng * radToDeg;

          if (this.dringEl) {
            this.dringEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(2)}px, ${(this.clipY - this.dRingOriginY).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg)`;
          }

          if (this.collarEl) {
            this.collarEl.style.transform = `translate3d(${(this.clipX - 19).toFixed(2)}px, ${(this.clipY - 21).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg)`;
          }

          if (this.hookEl) {
            this.hookEl.style.transform = `translate3d(${(this.clipX - 23).toFixed(2)}px, ${(this.clipY - this.dRingOriginY).toFixed(2)}px, 0) rotate(${claspDeg.toFixed(2)}deg) scaleX(${swivelScale.toFixed(3)})`;
          }

          if (this.cardWrap) {
            this.cardWrap.style.transform = `translate3d(${(holeX - 102).toFixed(2)}px, ${(holeY - this.holeOffset).toFixed(2)}px, 0) rotate(${cardDeg.toFixed(2)}deg)`;
          }

          if (this.card3d) {
            const tiltX = Math.max(-5, Math.min(5, this.vy * 0.006));
            this.card3d.style.transform = `rotateX(${tiltX.toFixed(2)}deg) rotateY(${swivelDeg.toFixed(2)}deg)`;
          }
        }

        tick(now) {
          const dt = Math.min(0.08, Math.max(0, (now - this.lastTime) / 1000));
          this.lastTime = now;
          this.acc += dt;
          let steps = 0;
          while (this.acc >= this.fixedDt && steps < this.maxSubSteps) {
            this.stepPhysics(this.fixedDt);
            this.acc -= this.fixedDt;
            steps++;
          }
          if (steps === this.maxSubSteps) this.acc = 0;
          if (this.measuredOnce) this.render();
          requestAnimationFrame(this.loop);
        }
      }

      const sidRig = document.getElementById('sid-lanyard-rig');
      const lanyardSim = sidRig ? new LanyardImageSim(sidRig) : null;
      window.__aclcLanyardSync = (withEntrance) => {
        if (lanyardSim) {
          requestAnimationFrame(() => lanyardSim.measure(!!withEntrance));
        }
      };
      window.__aclcLanyardState = () => {
        if (!lanyardSim) return null;
        const holeX = lanyardSim.clipX + Math.sin(lanyardSim.claspAng) * lanyardSim.CLASP_LEN;
        const holeY = lanyardSim.clipY + Math.cos(lanyardSim.claspAng) * lanyardSim.CLASP_LEN;
        return {
          clip: { x: Math.round(lanyardSim.clipX), y: Math.round(lanyardSim.clipY) },
          hole: { x: Math.round(holeX), y: Math.round(holeY) },
          cardAngleDeg: Number((-lanyardSim.cardAng * 180 / Math.PI).toFixed(2)),
          slack: Number((lanyardSim.lastSlackRatio || 0).toFixed(2)),
          strapLoaded: !!lanyardSim.strapLoaded,
        };
      };
      if (document.getElementById('screen-student-id')?.classList.contains('is-current')) {
        window.__aclcLanyardSync(true);
      }

      document.getElementById('open-qr-popup').addEventListener('click', () => {
        openPopup('Campus Gate QR Pass', 'ACTIVE', `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">QR</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">${state.student.full}</div>
              <div class="bento-dark-strip__sub">ID No. 2026-00123 · 2nd Sem Enrolled</div>
            </div>
            <span class="bento-dark-strip__tag">VALID</span>
          </div>
          <div style="inline-size:11.8rem;block-size:11.8rem;margin:0.25rem auto;padding:0.6rem;border-radius:1rem;border:1.5px solid #dce5f4;background:#fff;">
            %%QR_SVG%%
          </div>
          <button type="button" class="bento-action-btn bento-action-btn--blue" id="qr-ok-btn">OK</button>
        `, (root) => root.querySelector('#qr-ok-btn').addEventListener('click', closePopup));
      });

      /* ==========================================================
         REQUIREMENTS (Starts 0 of 5, Animates Gauge + Number on Upload!)
         ========================================================== */
      const REQ_ICONS = [
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 14h6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="10" r="5"/><path d="m9.5 14.5-1 6 3.5-2 3.5 2-1-6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3.5" width="14" height="17" rx="2"/><circle cx="12" cy="10" r="2.2"/><path d="M8.8 15.8c.7-1.4 1.8-2.1 3.2-2.1s2.5.7 3.2 2.1"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2.5"/><circle cx="9" cy="9" r="1.5"/><path d="m20 15-4.5-4.5L6 20"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M12 11v5m-2.5-2.5h5"/></svg>'
      ];

      let lastGaugeRatio = 0;
      let gaugeAnimId = null;

      function paintGaugeDots(ratio) {
        document.querySelectorAll('#req-gauge-svg .req-dot').forEach((dot) => {
          const i = Number(dot.getAttribute('data-idx'));
          const cnt = Number(dot.getAttribute('data-total'));
          const t = i / Math.max(1, cnt - 1);
          const cutoff = Math.round(cnt * ratio);
          if (i < cutoff) {
            dot.setAttribute('fill', t < 0.35 ? '#0d5bd9' : (t < 0.65 ? '#1a68e8' : '#2b76f0'));
          } else {
            dot.setAttribute('fill', '#d6dfec');
          }
        });
      }

      function animateGaugeTo(targetRatio, newCount, total) {
        if (gaugeAnimId) cancelAnimationFrame(gaugeAnimId);
        const startRatio = lastGaugeRatio;
        const countEl = document.getElementById('req-gauge-count');
        countEl.innerHTML = `${newCount} <span>of</span> ${total}`;
        countEl.classList.remove('is-pop');
        void countEl.offsetWidth;
        countEl.classList.add('is-pop');
        setTimeout(() => countEl.classList.remove('is-pop'), 320);

        const t0 = performance.now();
        function frame(now) {
          const p = Math.min(1, (now - t0) / 620);
          const ease = 1 - Math.pow(1 - p, 3);
          const cur = startRatio + (targetRatio - startRatio) * ease;
          paintGaugeDots(cur);
          if (p < 1) {
            gaugeAnimId = requestAnimationFrame(frame);
          } else {
            lastGaugeRatio = targetRatio;
            paintGaugeDots(targetRatio);
          }
        }
        gaugeAnimId = requestAnimationFrame(frame);
      }

      function renderRequirements(animate, justSubmittedId) {
        const total = state.requirements.length;
        const subCount = state.requirements.filter((r) => r.submitted).length;
        const missing = total - subCount;
        const ratio = subCount / Math.max(1, total);

        if (animate) {
          setTimeout(() => animateGaugeTo(ratio, subCount, total), 220);
        } else {
          lastGaugeRatio = ratio;
          document.getElementById('req-gauge-count').innerHTML = `${subCount} <span>of</span> ${total}`;
          paintGaugeDots(ratio);
        }

        document.getElementById('req-gauge-sub').textContent =
          missing === 0 ? 'All complete! Cleared for semester.' : `${missing} remaining to submit.`;

        const badge = document.getElementById('home-req-badge');
        const homeSub = document.getElementById('home-req-sub');
        const uploadSub = document.getElementById('req-upload-sub');
        if (badge) badge.classList.toggle('is-hidden', missing === 0);
        if (homeSub) homeSub.textContent = missing === 0 ? 'All complete' : `${missing} missing`;
        if (uploadSub) uploadSub.textContent = missing === 0 ? 'All requirements submitted' : 'Tap to submit next requirement';

        const card = document.getElementById('req-checklist-card');
        card.innerHTML = '';
        state.requirements.forEach((req, idx) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `checklist-row ${req.id === justSubmittedId ? 'is-just-submitted is-just-uploaded' : ''}`;
          btn.innerHTML = `
            <span class="checklist-row__icon" aria-hidden="true">${REQ_ICONS[idx % REQ_ICONS.length]}</span>
            <span class="checklist-row__name">${req.name}</span>
            <span class="checklist-row__status ${req.submitted ? 'checklist-row__status--ok' : 'checklist-row__status--missing'}">${req.submitted ? 'Submitted' : 'Missing'}</span>
          `;
          btn.addEventListener('click', () => {
            if (req.submitted) {
              openOkConfirm(req.name, `${req.name} is already marked Submitted.<br/>${req.note}`, 'OK');
            } else {
              req.submitted = true;
              req.note = 'Uploaded via Student Portal · Dec 30, 2026';
              renderRequirements(true, req.id);
            }
          });
          card.appendChild(btn);
        });
      }

      /* Each Upload tap submits one missing requirement & animates gauge + counter */
      document.getElementById('req-upload-btn').addEventListener('click', () => {
        const nextMissing = state.requirements.find((r) => !r.submitted);
        if (!nextMissing) {
          openOkConfirm('Requirements Complete', 'All 5 requirements are already submitted.', '5 / 5');
          return;
        }
        nextMissing.submitted = true;
        nextMissing.note = 'Uploaded via Student Portal · Dec 30, 2026';
        renderRequirements(true, nextMissing.id);
      });

      renderRequirements(false, null);

      /* ==========================================================
         COUNCIL DUES (Items 11, 12, 13 & Micro-animations J, K)
         ========================================================== */
      function computePendingDues() {
        const monthDue = state.duesMonths.filter((m) => m.status === 'due');
        const extraDue = state.extraDuesItems.filter((x) => !x.paid);
        const total = monthDue.reduce((s, m) => s + m.amount, 0) + extraDue.reduce((s, x) => s + x.amount, 0);
        const headline = extraDue.length
          ? `${monthDue[0] ? monthDue[0].full : 'COUNCIL DUES'} + ${extraDue.length} FEE`
          : (monthDue[0] ? monthDue[0].full : 'ALL COUNCIL DUES PAID');
        return { total, headline, monthDue, extraDue };
      }

      const INSTAPAY_QR_PLACEHOLDER = `<svg viewBox="0 0 120 120" fill="#0a2351" aria-label="InstaPay QR Placeholder">
        <rect width="120" height="120" rx="6" fill="#ffffff"/>
        <rect x="10" y="10" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="18" y="18" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="82" y="10" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="90" y="18" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="10" y="82" width="28" height="28" rx="4" fill="none" stroke="#0a2351" stroke-width="5"/>
        <rect x="18" y="90" width="12" height="12" rx="2" fill="#0d5bd9"/>
        <rect x="48" y="14" width="8" height="8" rx="1.5" fill="#9fb2cf"/>
        <rect x="62" y="14" width="10" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="30" width="18" height="7" rx="1.5" fill="#c5d4ea"/>
        <rect x="16" y="50" width="18" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="44" y="48" width="32" height="24" rx="5" fill="#e8f1ff" stroke="#0d5bd9" stroke-width="2"/>
        <text x="60" y="63" text-anchor="middle" font-size="8.5" font-weight="800" fill="#0b51c9" font-family="Plus Jakarta Sans, sans-serif">QR Ph</text>
        <rect x="86" y="50" width="18" height="8" rx="1.5" fill="#9fb2cf"/>
        <rect x="84" y="66" width="22" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="84" width="14" height="8" rx="1.5" fill="#0a2351"/>
        <rect x="68" y="84" width="10" height="18" rx="1.5" fill="#9fb2cf"/>
        <rect x="86" y="84" width="20" height="10" rx="1.5" fill="#0a2351"/>
        <rect x="48" y="100" width="22" height="8" rx="1.5" fill="#c5d4ea"/>
        <rect x="86" y="100" width="14" height="8" rx="1.5" fill="#0d5bd9"/>
      </svg>`;

      function formatRealDateShort(d) {
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
      }

      function openGcashCheckout(singleMonth) {
        const info = singleMonth
          ? { total: singleMonth.amount, headline: singleMonth.full }
          : computePendingDues();
        if (info.total <= 0) {
          openOkConfirm('No Balance Due', 'All Council Dues are already paid.', '');
          return;
        }
        openPopup('GCash Checkout', '', `
          <div class="gcash-instapay-box">
            <div class="gcash-instapay-qr">${INSTAPAY_QR_PLACEHOLDER}</div>
            <span class="gcash-instapay-amt">${PESO}${Math.round(info.total)}</span>
          </div>
          <form id="gcash-pay-form" style="display:flex;flex-direction:column;gap:0.52rem;">
            <label class="bento-field-label" for="gcash-mobile-input">GCash Mobile Number</label>
            <input class="bento-input" id="gcash-mobile-input" type="tel" placeholder="09XX XXX XXXX" value="" required />
            <div id="gcash-err" style="display:none;font-size:0.68rem;color:#c93d2b;font-weight:700;">Please enter at least 10 digits.</div>
            <button type="submit" class="bento-action-btn bento-action-btn--blue btn-morph-circle" id="gcash-submit-btn">Pay ${PESO}${Math.round(info.total)}</button>
          </form>
        `, (root) => {
          root.querySelector('#gcash-pay-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const rawNum = (root.querySelector('#gcash-mobile-input').value || '').trim();
            if (rawNum.replace(/\D/g, '').length < 10) {
              root.querySelector('#gcash-err').style.display = 'block';
              return;
            }
            const submitBtn = root.querySelector('#gcash-submit-btn');
            submitBtn.disabled = true;
            // Micro-animation J: button shrinks into circle & draws animated checkmark (400ms)
            submitBtn.classList.add('is-checking');
            submitBtn.innerHTML = `<svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>`;

            const ref = '#0' + Math.floor(25000 + Math.random() * 7000);
            const todayStr = formatRealDateShort(new Date());

            setTimeout(() => {
              // Item 13: check mark animation, amount, reference number and Done (no repeated title, no "demo")
              vpopupTitle.textContent = 'Payment Complete';
              vpopupBody.innerHTML = `
                <div class="pay-success-fade">
                  <div style="inline-size:3.1rem;block-size:3.1rem;border-radius:50%;background:#16a34a;color:#fff;display:inline-flex;align-items:center;justify-content:center;">
                    <svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>
                  </div>
                  <div style="font-size:1.55rem;font-weight:800;color:var(--ink-navy);margin-block-start:0.15rem;">${PESO}${info.total.toFixed(2)}</div>
                  <div style="font-size:0.74rem;font-weight:700;color:var(--ink-muted);">Reference No. ${ref}</div>
                  <button type="button" class="bento-action-btn bento-action-btn--blue" id="pay-done-btn" style="inline-size:100%;margin-block-start:0.5rem;">Done</button>
                </div>
              `;
              vpopupBody.querySelector('#pay-done-btn').addEventListener('click', () => {
                // Micro-animation K: sheet slides down, month fills, line draws left-to-right, Feb turns all green
                closePopup();
                setTimeout(() => {
                  let newlyPaidIdx = -1;
                  if (singleMonth) {
                    singleMonth.status = 'paid';
                    singleMonth.date = todayStr;
                    singleMonth.ref = ref;
                    newlyPaidIdx = state.duesMonths.indexOf(singleMonth);
                    const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
                    if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) nextUp.status = 'due';
                  } else {
                    state.duesMonths.forEach((m, idx) => {
                      if (m.status === 'due') { m.status = 'paid'; m.date = todayStr; m.ref = ref; newlyPaidIdx = idx; }
                    });
                    const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
                    if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) nextUp.status = 'due';
                    state.extraDuesItems.forEach((x) => { x.paid = true; });
                  }
                  state.receipts.unshift({
                    date: todayStr,
                    ref,
                    amount: info.total,
                    label: info.headline,
                    channel: `GCash · ${rawNum}`
                  });
                  renderDues(newlyPaidIdx);
                }, 260);
              });
            }, 460);
          });
        }, { sheet: true });
      }

      function renderDues(animateIdx) {
        const info = computePendingDues();
        document.getElementById('dues-active-month').textContent = info.headline;
        document.getElementById('dues-total-amount').textContent = `${PESO}${info.total.toFixed(2)}`;

        const stepper = document.getElementById('dues-stepper');
        const allPaid = state.duesMonths.every((m) => m.status === 'paid');
        stepper.classList.toggle('is-all-paid', allPaid);
        stepper.innerHTML = '';

        state.duesMonths.forEach((m, idx) => {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `dues-step ${m.status === 'paid' ? 'is-paid' : (m.status === 'due' ? 'is-due' : '')}`;
          btn.innerHTML = `
            <span class="dues-step__node">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>
            </span>
            <span class="dues-step__label">${m.key}</span>
          `;
          btn.addEventListener('click', () => {
            if (m.status === 'paid') {
              openOkConfirm(`${m.full} Council Due`, `Status: Paid<br/>Amount: ${PESO}${m.amount.toFixed(2)} (${m.ref || 'Verified'})`, '');
            } else {
              openGcashCheckout(m);
            }
          });
          stepper.appendChild(btn);
          if (idx < state.duesMonths.length - 1) {
            const seg = document.createElement('span');
            const isPaidSeg = m.status === 'paid';
            seg.className = `dues-step__seg ${isPaidSeg && animateIdx !== idx ? 'is-paid' : ''}`;
            seg.setAttribute('aria-hidden', 'true');
            const fill = document.createElement('span');
            fill.className = 'dues-step__seg-fill';
            if (allPaid) fill.style.transitionDelay = `${180 + idx * 70}ms`;
            seg.appendChild(fill);
            stepper.appendChild(seg);
            if (isPaidSeg && animateIdx === idx) {
              requestAnimationFrame(() => requestAnimationFrame(() => seg.classList.add('is-paid')));
            }
          }
        });

        const rList = document.getElementById('dues-receipts-list');
        rList.innerHTML = '';
        if (state.receipts.length === 0) {
          rList.innerHTML = '<div class="receipt-empty">No receipts yet.<br/>Tap <strong>Pay with GCash</strong> to record a payment.</div>';
          return;
        }
        state.receipts.slice(0, 6).forEach((r) => {
          const row = document.createElement('button');
          row.type = 'button';
          row.className = 'receipt-row';
          row.innerHTML = `
            <span class="receipt-row__icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3Z"/><path d="M9 8h6M9 12h6M9 15.5h4"/>
              </svg>
            </span>
            <div class="receipt-row__body">
              <div class="receipt-row__date">${r.date}</div>
              <div class="receipt-row__ref">Ref: ${r.ref}</div>
            </div>
            <span class="receipt-row__amt">${PESO}${r.amount.toFixed(2)}</span>
            <svg class="receipt-row__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
          `;
          row.addEventListener('click', () => {
            openOkConfirm('Payment Receipt', `${r.label}<br/><strong>${PESO}${r.amount.toFixed(2)}</strong> · ${r.channel}<br/>Ref: ${r.ref} · ${r.date}`, '');
          });
          rList.appendChild(row);
        });
      }

      document.getElementById('open-gcash-popup').addEventListener('click', () => openGcashCheckout(null));
      renderDues(-1);

      /* ==========================================================
         HOME: REAL DATE (2), INLINE CALENDAR (3 & E), SEARCH (5)
         ========================================================== */
      const todayReal = new Date();
      const homeDateEl = document.getElementById('home-real-date');
      if (homeDateEl) {
        homeDateEl.textContent = todayReal.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
      }
      document.querySelectorAll('.js-real-date-short').forEach((el) => {
        el.textContent = formatRealDateShort(todayReal);
      });

      function getScheduleRowsForDate(dateObj) {
        const dow = dateObj.getDay(); // 0=Sun..6=Sat
        if (Array.isArray(state.schedules) && state.schedules.length) {
          return state.schedules
            .filter((c) => Number(c.day_of_week) === dow)
            .map((c) => ({
              time: (c.time_range || '').split('–')[0].trim(),
              subject: c.subject,
              meta: `${c.time_range} · ${c.room}${c.teacher ? ' · ' + c.teacher : ''}`
            }));
        }
        return CLASS_SCHEDULE
          .filter((c) => c.days.includes(dow))
          .map((c) => ({
            time: (c.time || '').split('-')[0].trim(),
            subject: c.subject,
            meta: `${c.time} · ${c.room}`
          }));
      }

      const calShell = document.getElementById('home-cal-shell');
      const weekStripEl = document.getElementById('home-week-strip');
      const inlineCalPanel = document.getElementById('inline-cal-panel');
      const inlineCalMonth = document.getElementById('inline-cal-month');
      const inlineCalGrid = document.getElementById('inline-cal-grid');
      const inlineCalSched = document.getElementById('inline-cal-sched');
      const calActivePill = document.getElementById('cal-active-pill');
      let selectedCalDate = new Date(todayReal.getFullYear(), todayReal.getMonth(), todayReal.getDate());

      // Wrap inline-cal-panel children in .inline-cal-inner for smooth CSS grid-template-rows stretch
      if (inlineCalPanel && !inlineCalPanel.querySelector('.inline-cal-inner')) {
        const inner = document.createElement('div');
        inner.className = 'inline-cal-inner';
        while (inlineCalPanel.firstChild) inner.appendChild(inlineCalPanel.firstChild);
        inlineCalPanel.appendChild(inner);
      }

      function sameDay(a, b) {
        return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
      }

      function renderWeekStrip() {
        if (!weekStripEl) return;
        weekStripEl.innerHTML = '';
        const dow = todayReal.getDay();
        const mondayOffset = dow === 0 ? -6 : 1 - dow;
        const dows = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
        for (let i = 0; i < 7; i++) {
          const d = new Date(todayReal.getFullYear(), todayReal.getMonth(), todayReal.getDate() + mondayOffset + i);
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `week-day ${sameDay(d, selectedCalDate) ? 'is-today' : ''}`;
          btn.innerHTML = `<span class="week-day__dow">${dows[i]}</span><span class="week-day__num">${d.getDate()}</span>`;
          btn.addEventListener('click', () => {
            selectedCalDate = d;
            renderWeekStrip();
            openInlineCalendar(d);
          });
          weekStripEl.appendChild(btn);
        }
      }

      function moveCalPillToCell(cellBtn) {
        if (!calActivePill || !cellBtn) return;
        const wrapRect = document.getElementById('inline-cal-grid-wrap').getBoundingClientRect();
        const cellRect = cellBtn.getBoundingClientRect();
        const x = cellRect.left - wrapRect.left + (cellRect.width - 32) / 2;
        const y = cellRect.top - wrapRect.top + (cellRect.height - 32) / 2;
        calActivePill.style.opacity = '1';
        calActivePill.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      }

      function renderInlineSchedule(d) {
        const label = d.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
        const rows = getScheduleRowsForDate(d);
        const countText = rows.length === 0 ? 'Free day' : `${rows.length} ${rows.length === 1 ? 'class' : 'classes'}`;
        inlineCalSched.innerHTML = `
          <div class="inline-cal-sched__head">
            <span class="inline-cal-sched__title">${label}</span>
            <span class="inline-cal-sched__count">${countText}</span>
          </div>
          ${rows.length === 0
            ? '<div class="inline-cal-empty">No classes scheduled for this day.</div>'
            : rows.map((r, idx) => `
                <div class="inline-cal-row" style="animation-delay:${idx * 35}ms;">
                  <span class="inline-cal-row__time"><span class="inline-cal-row__dot" aria-hidden="true"></span>${r.time}</span>
                  <div class="inline-cal-row__body">
                    <div class="inline-cal-row__subj">${r.subject}</div>
                    <div class="inline-cal-row__meta">${r.meta}</div>
                  </div>
                </div>
              `).join('')}
        `;
      }

      function openCalendarSheet(targetDate) {
        const activeDate = targetDate || selectedCalDate || todayReal;
        const y = activeDate.getFullYear();
        const m = activeDate.getMonth();
        const monthTitle = activeDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });

        openPopup('', '', `
          <div class="sheet-handle" aria-hidden="true"></div>
          <div class="inline-cal-header" style="margin-block-end:0.35rem;">
            <span class="inline-cal-month" style="font-size:1rem;">${monthTitle}</span>
            <button type="button" class="inline-cal-close" id="sheet-cal-close">Done</button>
          </div>
          <div class="inline-cal-dows" aria-hidden="true">
            <span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span><span>S</span>
          </div>
          <div class="inline-cal-grid-wrap" id="sheet-cal-grid-wrap">
            <span class="cal-active-pill" id="sheet-cal-pill" aria-hidden="true"></span>
            <div class="inline-cal-grid" id="sheet-cal-grid"></div>
          </div>
          <div class="inline-cal-sched" id="sheet-cal-sched"></div>
        `, (root) => {
          const grid = root.querySelector('#sheet-cal-grid');
          const wrap = root.querySelector('#sheet-cal-grid-wrap');
          const pill = root.querySelector('#sheet-cal-pill');
          const sched = root.querySelector('#sheet-cal-sched');

          function moveSheetPill(cellBtn) {
            if (!pill || !cellBtn || !wrap) return;
            const wrapRect = wrap.getBoundingClientRect();
            const cellRect = cellBtn.getBoundingClientRect();
            const x = cellRect.left - wrapRect.left + (cellRect.width - 32) / 2;
            const yPos = cellRect.top - wrapRect.top + (cellRect.height - 32) / 2;
            pill.style.opacity = '1';
            pill.style.transform = `translate(${x.toFixed(1)}px, ${yPos.toFixed(1)}px)`;
          }

          function drawSheetSched(d) {
            const label = d.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
            const rows = getScheduleRowsForDate(d);
            const countText = rows.length === 0 ? 'Free day' : `${rows.length} ${rows.length === 1 ? 'class' : 'classes'}`;
            sched.innerHTML = `
              <div class="inline-cal-sched__head">
                <span class="inline-cal-sched__title">${label}</span>
                <span class="inline-cal-sched__count">${countText}</span>
              </div>
              ${rows.length === 0
                ? '<div class="inline-cal-empty">No classes scheduled for this day.</div>'
                : rows.map((r, idx) => `
                    <div class="inline-cal-row" style="animation-delay:${idx * 35}ms;">
                      <span class="inline-cal-row__time"><span class="inline-cal-row__dot" aria-hidden="true"></span>${r.time}</span>
                      <div class="inline-cal-row__body">
                        <div class="inline-cal-row__subj">${r.subject}</div>
                        <div class="inline-cal-row__meta">${r.meta}</div>
                      </div>
                    </div>
                  `).join('')}
            `;
          }

          const firstDay = new Date(y, m, 1);
          const startOffset = firstDay.getDay() === 0 ? 6 : firstDay.getDay() - 1;
          const daysInMonth = new Date(y, m + 1, 0).getDate();
          let selectedCell = null;

          for (let i = 0; i < startOffset; i++) {
            const pad = document.createElement('span');
            pad.className = 'cal-cell is-muted';
            grid.appendChild(pad);
          }
          for (let day = 1; day <= daysInMonth; day++) {
            const d = new Date(y, m, day);
            const cell = document.createElement('button');
            cell.type = 'button';
            cell.className = 'cal-cell';
            if (getScheduleRowsForDate(d).length > 0) cell.classList.add('has-events');
            if (sameDay(d, todayReal)) cell.classList.add('is-today-ring');
            if (sameDay(d, activeDate)) { cell.classList.add('is-selected'); selectedCell = cell; }
            cell.textContent = String(day);
            cell.addEventListener('click', () => {
              selectedCalDate = d;
              renderWeekStrip();
              grid.querySelectorAll('.cal-cell').forEach((c) => c.classList.remove('is-selected'));
              cell.classList.add('is-selected');
              moveSheetPill(cell);
              drawSheetSched(d);
            });
            grid.appendChild(cell);
          }

          drawSheetSched(activeDate);
          setTimeout(() => { if (selectedCell) moveSheetPill(selectedCell); }, 80);
          root.querySelector('#sheet-cal-close').addEventListener('click', closePopup);
        }, { sheet: true, sheetClean: true });
      }

      function openInlineCalendar(targetDate) {
        openCalendarSheet(targetDate);
      }

      document.querySelectorAll('.js-calendar-sheet-btn').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          openCalendarSheet(selectedCalDate);
        });
      });

      document.getElementById('inline-cal-close').addEventListener('click', () => {
        calShell.classList.remove('is-expanded');
        inlineCalPanel.setAttribute('aria-hidden', 'true');
      });

      renderWeekStrip();

      /* Item 5: Working Search with "No results" */
      const searchInput = document.getElementById('portal-search-input');
      const searchResultsBox = document.getElementById('search-results-box');

      function buildSearchIndex() {
        const items = [
          { title: 'Grades & Schedule', sub: 'Academics', screen: 'screen-grades', action: () => showScreen('screen-grades', true) },
          { title: 'Student ID & QR', sub: 'ID Card', screen: 'screen-student-id', action: () => showScreen('screen-student-id', true) },
          { title: 'Requirements', sub: 'Upload documents', screen: 'screen-requirements', action: () => showScreen('screen-requirements', true) },
          { title: 'Council Dues', sub: 'GCash & receipts', screen: 'screen-dues', action: () => showScreen('screen-dues', true) },
          { title: 'Profile & Appearance', sub: 'Settings & Theme', screen: 'screen-profile', action: () => showScreen('screen-profile', true) },
          { title: 'Quizzes & Practice', sub: 'Academics', action: () => launchSubpanelByKey('quizzes') },
          { title: 'Attendance Record', sub: 'Academics', action: () => launchSubpanelByKey('attendance') },
          { title: 'Midterm Examinations', sub: 'Jan 18', action: () => launchSubpanelByKey('exams') }
        ];
        CLASS_SCHEDULE.forEach((c) => {
          items.push({ title: c.subject, sub: `${c.group} · ${c.time} · ${c.room}`, action: () => showScreen('screen-grades', true) });
        });
        state.requirements.forEach((r) => {
          items.push({ title: r.name, sub: r.submitted ? 'Submitted' : 'Missing', action: () => showScreen('screen-requirements', true) });
        });
        return items;
      }

      function runPortalSearch(rawQuery) {
        const q = (rawQuery || '').trim().toLowerCase();
        if (!q) {
          searchResultsBox.classList.remove('is-open');
          searchResultsBox.innerHTML = '';
          return;
        }
        const matches = buildSearchIndex().filter((it) =>
          it.title.toLowerCase().includes(q) || it.sub.toLowerCase().includes(q)
        ).slice(0, 6);

        searchResultsBox.innerHTML = '';
        if (matches.length === 0) {
          searchResultsBox.innerHTML = '<div class="search-no-results">No results</div>';
        } else {
          matches.forEach((m) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'search-result-item';
            btn.innerHTML = `<span>${m.title}</span><small>${m.sub}</small>`;
            btn.addEventListener('click', () => {
              searchResultsBox.classList.remove('is-open');
              searchInput.value = '';
              if (m.screen) openFromShortcut(m.screen, btn); else m.action();
            });
            searchResultsBox.appendChild(btn);
          });
        }
        searchResultsBox.classList.add('is-open');
      }

      searchInput.addEventListener('input', () => runPortalSearch(searchInput.value));
      document.getElementById('portal-search-form').addEventListener('submit', (e) => {
        e.preventDefault();
        runPortalSearch(searchInput.value);
      });

      /* ==========================================================
         PROFILE: INLINE EDIT CONFIRM (14, 15, H, I) & PHOTO FLY-IN (16, N)
         ========================================================== */
      function syncProfileDOM() {
        document.querySelectorAll('.js-student-first').forEach((el) => { el.textContent = state.student.first; });
        document.querySelectorAll('.js-student-full').forEach((el) => { el.textContent = state.student.full; });
        document.querySelectorAll('.js-email-val').forEach((el) => { el.textContent = state.student.email; });
        document.querySelectorAll('.js-phone-val').forEach((el) => { el.textContent = state.student.phone; });
        document.querySelectorAll('.js-address-val').forEach((el) => { el.textContent = state.student.address; });
        document.querySelectorAll('.js-guardian-val').forEach((el) => { el.textContent = state.student.guardian; });
        document.querySelectorAll('.user-greet__avatar, .profile-hero-card__avatar, .sid-id-avatar-overlay').forEach((img) => { img.src = state.student.avatar; });
      }

      // Item 16: Person silhouette clipped cleanly inside circle (never spills out)
      const PRESET_AVATARS = [
        { label: 'Default', src: ORIGINAL_AVATAR_SRC },
        { label: 'Blue', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><clipPath id="c"><circle cx="50" cy="50" r="49"/></clipPath></defs><g clip-path="url(#c)"><circle cx="50" cy="50" r="50" fill="#0c58d3"/><circle cx="50" cy="39" r="15" fill="#dbeafe"/><path d="M24 88c2-16 12-24 26-24s24 8 26 24" fill="#dbeafe"/></g></svg>') },
        { label: 'Gold', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><clipPath id="c"><circle cx="50" cy="50" r="49"/></clipPath></defs><g clip-path="url(#c)"><circle cx="50" cy="50" r="50" fill="#e6a800"/><circle cx="50" cy="39" r="15" fill="#fff8dc"/><path d="M24 88c2-16 12-24 26-24s24 8 26 24" fill="#fff8dc"/></g></svg>') },
        { label: 'Navy', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><clipPath id="c"><circle cx="50" cy="50" r="49"/></clipPath></defs><g clip-path="url(#c)"><circle cx="50" cy="50" r="50" fill="#0a1f44"/><circle cx="50" cy="39" r="15" fill="#c8f94b"/><path d="M24 88c2-16 12-24 26-24s24 8 26 24" fill="#c8f94b"/></g></svg>') }
      ];

      const photoInput = document.getElementById('profile-photo-input');
      photoInput.addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          state.student.avatar = String(reader.result);
          syncProfileDOM();
        };
        reader.readAsDataURL(file);
        e.target.value = '';
      });

      function flyAvatarToProfile(sourceImg, newSrc) {
        const targetImg = document.querySelector('#screen-profile .profile-hero-card__avatar');
        const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (!sourceImg || !targetImg || reduced) {
          state.student.avatar = newSrc;
          syncProfileDOM();
          closePopup();
          return;
        }
        const sRect = sourceImg.getBoundingClientRect();
        const tRect = targetImg.getBoundingClientRect();
        const clone = document.createElement('img');
        clone.src = newSrc;
        clone.className = 'flying-avatar-clone';
        clone.style.left = `${sRect.left}px`;
        clone.style.top = `${sRect.top}px`;
        clone.style.width = `${sRect.width}px`;
        clone.style.height = `${sRect.height}px`;
        document.body.appendChild(clone);
        closePopup();
        requestAnimationFrame(() => {
          clone.style.transform = `translate(${(tRect.left - sRect.left).toFixed(1)}px, ${(tRect.top - sRect.top).toFixed(1)}px)`;
          clone.style.width = `${tRect.width}px`;
          clone.style.height = `${tRect.height}px`;
        });
        setTimeout(() => {
          state.student.avatar = newSrc;
          syncProfileDOM();
          clone.remove();
        }, 410);
      }

      function openChangePhotoModal() {
        openPopup('Change Photo', '', `
          <div class="avatar-swatch-grid">
            ${PRESET_AVATARS.map((p, i) => `
              <button type="button" class="avatar-swatch" data-preset="${i}">
                <img src="${p.src}" alt="${p.label}" />
                <span>${p.label}</span>
              </button>
            `).join('')}
          </div>
          <button type="button" class="bento-action-btn bento-action-btn--blue" id="upload-device-photo">Upload from Device</button>
        `, (root) => {
          root.querySelector('#upload-device-photo').addEventListener('click', () => {
            closePopup();
            photoInput.click();
          });
          root.querySelectorAll('[data-preset]').forEach((b) => {
            b.addEventListener('click', () => {
              const p = PRESET_AVATARS[Number(b.getAttribute('data-preset'))];
              flyAvatarToProfile(b.querySelector('img'), p.src);
            });
          });
        }, { sheet: true });
      }

      document.querySelectorAll('.js-change-photo').forEach((el) => el.addEventListener('click', openChangePhotoModal));

      /* Items 14 & 15 + Micro-animations H & I: Inline Confirm -> Inline Field -> Save Circle Check */
      const infoCard = document.getElementById('profile-student-info-card');
      function clearInlineDrawers() {
        if (!infoCard) return;
        infoCard.querySelectorAll('.inline-row-drawer').forEach((d) => d.remove());
      }

      function morphSaveAndFinish(saveBtn, onDone) {
        saveBtn.disabled = true;
        saveBtn.classList.add('btn-morph-circle', 'is-checking');
        saveBtn.innerHTML = `<svg class="check-draw-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path class="check-draw-path" d="M5 13l4 4L19 7"/></svg>`;
        setTimeout(onDone, 360);
      }

      function openInlineRowEdit(row) {
        const field = row.getAttribute('data-field');
        const label = row.getAttribute('data-label');
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <label class="bento-field-label" style="margin:0;">${label}</label>
          <input class="bento-input" type="text" value="${state.student[field] || ''}" />
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-inline-save">Save</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-inline-cancel">Cancel</button>
          </div>
        `;
        row.insertAdjacentElement('afterend', drawer);
        const inp = drawer.querySelector('input');
        inp.focus();
        drawer.querySelector('.js-inline-cancel').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-inline-save').addEventListener('click', (e) => {
          const val = (inp.value || '').trim();
          if (val) { state.student[field] = val; syncProfileDOM(); }
          morphSaveAndFinish(e.currentTarget, () => {
            drawer.classList.add('is-shrinking');
            setTimeout(() => drawer.remove(), 170);
          });
        });
      }

      function openInlineAllRowsEdit() {
        clearInlineDrawers();
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <label class="bento-field-label" style="margin:0;">Email</label>
          <input class="bento-input" data-f="email" value="${state.student.email}" />
          <label class="bento-field-label" style="margin:0;">Phone</label>
          <input class="bento-input" data-f="phone" value="${state.student.phone}" />
          <label class="bento-field-label" style="margin:0;">Address</label>
          <input class="bento-input" data-f="address" value="${state.student.address}" />
          <label class="bento-field-label" style="margin:0;">Guardian</label>
          <input class="bento-input" data-f="guardian" value="${state.student.guardian}" />
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-all-save">Save</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-all-cancel">Cancel</button>
          </div>
        `;
        infoCard.appendChild(drawer);
        drawer.querySelector('.js-all-cancel').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-all-save').addEventListener('click', (e) => {
          drawer.querySelectorAll('input[data-f]').forEach((inp) => {
            const v = (inp.value || '').trim();
            if (v) state.student[inp.getAttribute('data-f')] = v;
          });
          syncProfileDOM();
          morphSaveAndFinish(e.currentTarget, () => {
            drawer.classList.add('is-shrinking');
            setTimeout(() => drawer.remove(), 170);
          });
        });
      }

      function askInlineEditConfirm(anchorEl, onYes) {
        clearInlineDrawers();
        const drawer = document.createElement('div');
        drawer.className = 'inline-row-drawer';
        drawer.innerHTML = `
          <div class="inline-row-drawer__q">Are you sure you want to edit?</div>
          <div class="inline-row-drawer__actions">
            <button type="button" class="inline-mini-btn inline-mini-btn--primary js-confirm-yes">Yes</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost js-confirm-no">Cancel</button>
          </div>
        `;
        if (anchorEl) anchorEl.insertAdjacentElement('afterend', drawer);
        else infoCard.prepend(drawer);

        drawer.querySelector('.js-confirm-no').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => drawer.remove(), 170);
        });
        drawer.querySelector('.js-confirm-yes').addEventListener('click', () => {
          drawer.classList.add('is-shrinking');
          setTimeout(() => { drawer.remove(); onYes(); }, 165);
        });
      }

      document.querySelectorAll('.js-edit-info').forEach((row) => {
        row.addEventListener('click', () => askInlineEditConfirm(row, () => openInlineRowEdit(row)));
      });

      document.getElementById('edit-profile-btn').addEventListener('click', () => {
        askInlineEditConfirm(null, openInlineAllRowsEdit);
      });

      /* Sign-In & admin1234 Teacher Simulation */
      document.getElementById('signin-menu-btn').addEventListener('click', () => {
        openPopup('', '', `
          <div class="sheet-handle" aria-hidden="true"></div>
          <h3 class="alert-popup-title" style="text-align:start;font-size:1.1rem;">ACLC Ormoc Campus Menu</h3>
          <p class="alert-popup-msg" style="text-align:start;margin-block:0.25rem 0.9rem;">Sign in with <strong>admin</strong> / <strong>1234</strong> to open the Admin &amp; Dues panel, or continue as a student.</p>
          <div style="display:flex;flex-direction:column;gap:0.55rem;">
            <button type="button" class="primary-navy-btn" id="quick-fill-admin" style="inline-size:100%;min-block-size:2.9rem;">Open Admin Panel</button>
            <button type="button" class="inline-mini-btn inline-mini-btn--ghost" id="quick-fill-juan" style="inline-size:100%;min-block-size:2.85rem;justify-content:center;font-size:0.86rem;">Continue as Student</button>
          </div>
        `, (root) => {
          root.querySelector('#quick-fill-admin').addEventListener('click', () => { closePopup(); activateFullAdminPanel(); });
          root.querySelector('#quick-fill-juan').addEventListener('click', () => { closePopup(); showScreen('screen-home'); });
        }, { sheet: true, sheetClean: true });
      });

      document.getElementById('forgot-pw-btn').addEventListener('click', () => {
        openPopup('Reset Portal Password', 'RECOVERY', `
          <form id="reset-pw-form" style="display:flex;flex-direction:column;gap:0.55rem;">
            <label class="bento-field-label" for="rst-id">Student ID or Email</label>
            <input class="bento-input" id="rst-id" placeholder="2024-00123 or email" required />
            <button type="submit" class="bento-action-btn bento-action-btn--blue">Send Reset Link</button>
          </form>
        `, (root) => {
          root.querySelector('#reset-pw-form').addEventListener('submit', (e) => {
            e.preventDefault();
            openOkConfirm('Reset Link Sent', `Check ${state.student.email} or visit MIS Office Rm 102.`, 'OK');
          });
        });
      });

      const pwBtn = document.getElementById('toggle-pw');
      const pwInput = document.getElementById('password-input');
      if (pwBtn && pwInput) {
        pwBtn.addEventListener('click', () => { pwInput.type = pwInput.type === 'password' ? 'text' : 'password'; });
      }

      document.getElementById('signin-form').addEventListener('submit', (e) => {
        e.preventDefault();
        const sidVal = (document.getElementById('student-id-input').value || '').trim().toLowerCase();
        const pwVal = (document.getElementById('password-input').value || '').trim().toLowerCase();
        if (sidVal === 'admin1234' || pwVal === 'admin1234') activateTeacherAdmin();
        else showScreen('screen-home');
      });

      document.getElementById('logout-btn').addEventListener('click', () => {
        state.isAdminSession = false;
        document.body.classList.remove('is-admin-session');
        showScreen('screen-signin');
      });
      document.getElementById('reopen-teacher-panel').addEventListener('click', () => activateTeacherAdmin());

      /* ==========================================================
         DEDICATED SUB-PANELS (4 Distinct Settings Panels + Teacher Sim)
         ========================================================== */
      function activateTeacherAdmin() {
        state.isAdminSession = true;
        document.body.classList.add('is-admin-session');
        openSubpanel('Teacher & Council Simulator', 'ADMIN1234', '', (container) => renderTeacherSimulator(container));
      }

      function renderTeacherSimulator(container) {
        const duesInfo = computePendingDues();
        const subReqs = state.requirements.filter((r) => r.submitted).length;
        container.innerHTML = `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">⚡</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">Faculty &amp; Council Simulation</div>
              <div class="bento-dark-strip__sub">Every change updates Juan's Student Portal live</div>
            </div>
            <span class="bento-dark-strip__tag">LIVE</span>
          </div>
          <div class="bento-grid">
            <div class="bento-tile bento-tile--sky" style="cursor:default;">
              <span class="bento-tile__icon">${PESO}</span>
              <div class="bento-tile__title">Dues: ${PESO}${duesInfo.total.toFixed(0)}</div>
              <div class="bento-tile__sub">${duesInfo.monthDue.length + duesInfo.extraDue.length} active unpaid item(s)</div>
            </div>
            <div class="bento-tile bento-tile--lime" style="cursor:default;">
              <span class="bento-tile__icon">★</span>
              <div class="bento-tile__title">${state.activeBars.length + state.subjectQueue.length} Subjects</div>
              <div class="bento-tile__sub">Reqs: ${subReqs}/${state.requirements.length} · Quizzes: ${state.quizzes.filter(q => !q.done).length}</div>
            </div>
          </div>
          <div class="bento-form-card">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <strong style="font-size:0.84rem;">1. Council Dues Controls</strong>
              <span style="font-size:0.68rem;color:#0d5bd9;font-weight:700;">Total Due: ${PESO}${duesInfo.total.toFixed(2)}</span>
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-dues-label" value="FEB 2027 COUNCIL FEE" placeholder="Fee Label" />
              <input class="bento-input" id="sim-dues-amt" type="number" min="10" step="5" value="50" style="max-inline-size:5.8rem;" />
              <input class="bento-input" id="sim-dues-qty" type="number" min="1" max="10" value="1" style="max-inline-size:4.4rem;" />
            </div>
            <div class="bento-input-row">
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-add-dues-btn" style="flex:1;">+ Add Council Due(s)</button>
              <button type="button" class="bento-action-btn bento-action-btn--lime" id="sim-mark-cash-btn">Mark All Paid</button>
            </div>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">2. Publish Grade to Progress Chart</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-sub-name" value="Mobile Dev" />
              <input class="bento-input" id="sim-sub-score" type="number" min="65" max="100" value="95" style="max-inline-size:5.2rem;" />
            </div>
            <button type="button" class="bento-action-btn" id="sim-push-grade-btn">Push Subject to Progress Queue</button>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">3. Toggle Requirement Clearance (${subReqs} of ${state.requirements.length})</strong>
            <div>
              ${state.requirements.map((r, idx) => `
                <div class="toggle-row">
                  <span>${r.name}</span>
                  <button type="button" class="pill-switch ${r.submitted ? 'is-on' : ''}" data-req-toggle="${idx}" aria-label="Toggle ${r.name}"></button>
                </div>
              `).join('')}
            </div>
          </div>
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">4. What's My Grade? (Random Demo)</strong>
            <div style="font-size:0.74rem;color:#5a6b86;">Check a random grade preview for any subject (demo only).</div>
            <div class="bento-input-row">
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-whats-grade-btn" style="flex:1;">What's my grade?</button>
              <button type="button" class="bento-action-btn" id="sim-clear-all-btn" style="background:#ffeae6;color:#b83227;border:1px solid #f5c2ba;">Clear all simulation</button>
            </div>
          </div>
        `;
        container.querySelector('#sim-add-dues-btn').addEventListener('click', () => {
          const lbl = (container.querySelector('#sim-dues-label').value || 'COUNCIL FEE').trim().toUpperCase();
          const amt = Math.max(5, Number(container.querySelector('#sim-dues-amt').value) || 50);
          const qty = Math.max(1, Math.min(12, Number(container.querySelector('#sim-dues-qty').value) || 1));
          for (let i = 0; i < qty; i++) {
            const upMonth = state.duesMonths.find((m) => m.status === 'upcoming');
            if (upMonth) { upMonth.status = 'due'; upMonth.amount = amt; }
            else state.extraDuesItems.push({ label: qty > 1 ? `${lbl} #${i + 1}` : lbl, amount: amt, paid: false });
          }
          renderDues();
          renderTeacherSimulator(container);
        });
        container.querySelector('#sim-mark-cash-btn').addEventListener('click', () => {
          const info = computePendingDues();
          if (info.total > 0) {
            const ref = '#0' + Math.floor(31000 + Math.random() * 8000);
            state.duesMonths.forEach((m) => { if (m.status === 'due') { m.status = 'paid'; m.date = 'Dec 30, 2026'; m.ref = ref; } });
            state.extraDuesItems.forEach((x) => { x.paid = true; });
            state.receipts.unshift({ date: 'Dec 30, 2026', ref, amount: info.total, label: 'Cash Cleared by Teacher/Council', channel: 'Cash · Council' });
            renderDues();
            renderTeacherSimulator(container);
          }
        });
        container.querySelector('#sim-push-grade-btn').addEventListener('click', () => {
          const name = (container.querySelector('#sim-sub-name').value || 'Elective').trim();
          const score = Math.max(60, Math.min(100, Number(container.querySelector('#sim-sub-score').value) || 92));
          const tones = ['blue', 'yellow', 'coral'];
          state.subjectQueue.unshift({ id: 't' + Date.now(), subject: name, score, tone: tones[(state.subjectQueue.length + state.activeBars.length) % 3] });
          state.nextPhaseIsAdd = true;
          stepProgressCycle();
          renderTeacherSimulator(container);
        });
        container.querySelectorAll('[data-req-toggle]').forEach((sw) => {
          sw.addEventListener('click', () => {
            const idx = Number(sw.getAttribute('data-req-toggle'));
            state.requirements[idx].submitted = !state.requirements[idx].submitted;
            renderRequirements(true, state.requirements[idx].submitted ? state.requirements[idx].id : null);
            renderTeacherSimulator(container);
          });
        });
        container.querySelector('#sim-whats-grade-btn').addEventListener('click', () => {
          const allSubs = [...state.activeBars, ...state.subjectQueue];
          const pick = allSubs.length ? allSubs[Math.floor(Math.random() * allSubs.length)] : { subject: 'Data Structures' };
          const randScore = Math.floor(80 + Math.random() * 19); // 80-98
          const remark = randScore >= 95 ? 'Excellent (1.00)' : randScore >= 90 ? 'Very Good (1.25)' : randScore >= 85 ? 'Good (1.75)' : 'Passed (2.00)';
          openOkConfirm(
            "What's My Grade?",
            `<strong>${pick.subject}</strong><br/>Random Demo Grade: <strong>${randScore}</strong><br/>Standing: ${remark}`,
            'RANDOM'
          );
        });
        container.querySelector('#sim-clear-all-btn').addEventListener('click', () => {
          state.duesMonths.forEach((m, i) => {
            m.status = i < 3 ? 'paid' : (i === 3 ? 'due' : 'upcoming');
            if (m.status === 'due') m.amount = 50;
          });
          state.extraDuesItems = [];
          state.receipts = [];
          state.requirements.forEach((r) => { r.submitted = false; });
          state.quizzes.forEach((q) => { q.done = false; });
          renderDues();
          renderRequirements(false, null);
          syncQuizCounters();
          renderTeacherSimulator(container);
          openOkConfirm('Simulation Cleared', 'All simulated dues, receipts, requirements, and quiz statuses have been reset.', 'RESET');
        });
      }

      function syncQuizCounters() {
        const pending = state.quizzes.filter((q) => !q.done);
        const subEl = document.getElementById('home-quizzes-sub');
        if (subEl) subEl.textContent = pending.length === 0 ? 'All done!' : `${pending.length} to take`;
      }

      function launchSubpanelByKey(key) {
        if (key === 'notifications') {
          openSubpanel('Notifications', `${state.notifications.length} NEW`, state.notifications.map((n, i) => `
            <div class="bento-tile ${i === 0 ? 'bento-tile--lime' : (i === 1 ? 'bento-tile--sky' : 'bento-tile--peach')}" style="cursor:default;">
              <div style="display:flex;justify-content:space-between;font-size:0.65rem;font-weight:700;"><span>ACLC PORTAL</span><span>${n.time}</span></div>
              <div class="bento-tile__title">${n.title}</div>
              <div class="bento-tile__sub">${n.detail}</div>
            </div>
          `).join(''));
        } else if (key === 'quizzes') {
          openSubpanel('Quizzes & Practice', 'ACADEMICS', '', (container) => {
            function drawQuizzes() {
              container.innerHTML = state.quizzes.map((q, idx) => `
                <div class="bento-form-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.84rem;">${q.subject}</strong>
                    <span style="font-size:0.68rem;font-weight:800;color:${q.done ? 'var(--green-ok)' : '#0d5bd9'};">${q.done ? 'Completed' : 'Due ' + q.due}</span>
                  </div>
                  <div style="font-size:0.74rem;color:var(--ink-muted);">${q.title}</div>
                  <button type="button" class="bento-action-btn ${q.done ? '' : 'bento-action-btn--lime'}" data-take-quiz="${idx}">${q.done ? 'Retake Practice' : 'Start Quiz Now'}</button>
                </div>
              `).join('');
              container.querySelectorAll('[data-take-quiz]').forEach((b) => {
                b.addEventListener('click', () => {
                  const q = state.quizzes[Number(b.getAttribute('data-take-quiz'))];
                  q.done = true; syncQuizCounters(); drawQuizzes();
                  openOkConfirm('Quiz Submitted', `Completed ${q.subject} — ${q.title}.`, 'DONE');
                });
              });
            }
            drawQuizzes();
          });
        } else if (key === 'attendance') {
          openSubpanel('Attendance Record', `${state.attendancePct}%`, `
            <div class="bento-grid">
              <div class="bento-tile bento-tile--lime" style="cursor:default;"><span class="bento-tile__icon">✓</span><div class="bento-tile__title">42 Present</div><div class="bento-tile__sub">Gate QR scans</div></div>
              <div class="bento-tile bento-tile--peach" style="cursor:default;"><span class="bento-tile__icon">!</span><div class="bento-tile__title">3 Excused</div><div class="bento-tile__sub">0 unexcused</div></div>
            </div>
            <div class="bento-form-card">
              <div class="toggle-row"><span>Data Comm &amp; Networking 1</span><span style="color:var(--green-ok);">95%</span></div>
              <div class="toggle-row"><span>Human Computer Interaction</span><span style="color:var(--green-ok);">92%</span></div>
              <div class="toggle-row"><span>Data Structures &amp; Algorithms</span><span style="color:var(--green-ok);">96%</span></div>
              <div class="toggle-row"><span>Calculus-Based Physics 1</span><span style="color:var(--green-ok);">91%</span></div>
            </div>
          `);
        } else if (key === 'gradeslip') {
          const allSubs = state.activeBars.concat(state.subjectQueue.slice(0, 4));
          openSubpanel('2nd Sem Grade Slip', 'GWA 90', `
            <div class="bento-form-card">
              ${allSubs.map((s) => `<div class="toggle-row"><span>${s.subject}</span><span style="color:#0d5bd9;font-weight:800;">${s.score}</span></div>`).join('')}
            </div>
          `);
        } else if (key === 'exams') {
          openSubpanel('Midterm Examinations', 'JAN 18', `
            <div class="bento-form-card">
              <div class="toggle-row"><span>Jan 18 · Data Comm &amp; Net 1</span><span>8:00 AM · B404</span></div>
              <div class="toggle-row"><span>Jan 18 · Data Analysis</span><span>1:00 PM · C106</span></div>
              <div class="toggle-row"><span>Jan 19 · Data Structures</span><span>10:30 AM · SLAB 2</span></div>
              <div class="toggle-row"><span>Jan 20 · Calculus-Based Physics 1</span><span>2:30 PM · C106</span></div>
            </div>
          `);
        } else if (key === 'cash-council') {
          const info = computePendingDues();
          openSubpanel('Council Cash Verification', 'SSC PASS', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">${PESO}</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">Show to SSC Treasurer</div>
                <div class="bento-dark-strip__sub">${state.student.full} · Amount: ${PESO}${info.total.toFixed(2)}</div>
              </div>
              <span class="bento-dark-strip__tag">CASH</span>
            </div>
            <div style="inline-size:11.5rem;block-size:11.5rem;margin:0.2rem auto;padding:0.6rem;background:#fff;border-radius:1rem;border:1.5px solid #dce5f4;">%%QR_SVG%%</div>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="cash-ok-btn">OK</button>
          `, (root) => root.querySelector('#cash-ok-btn').addEventListener('click', () => openOkConfirm('Cash Pass Ready', 'Present this pass at the Student Council Office to record payment.', 'OK')));
        } else if (key === 'settings-notif') {
          openSubpanel('Notifications', 'ALERTS', '', (container) => {
            const rows = [
              ['examAlerts', 'Midterm & Quiz Push Alerts'],
              ['duesReminders', 'Monthly Council Dues Reminders'],
              ['gradePosts', 'New Grade Published Alerts'],
              ['quietHours', 'Quiet Hours (10 PM – 6 AM)']
            ];
            container.innerHTML = `
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Notification Channels</strong>
                ${rows.map(([k, lbl]) => `<div class="toggle-row"><span>${lbl}</span><button type="button" class="pill-switch ${state.prefs[k] ? 'is-on' : ''}" data-pref="${k}"></button></div>`).join('')}
              </div>
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="notif-save-btn">Save Alert Preferences</button>
            `;
            container.querySelectorAll('[data-pref]').forEach((sw) => sw.addEventListener('click', () => {
              const k = sw.getAttribute('data-pref'); state.prefs[k] = !state.prefs[k]; sw.classList.toggle('is-on', state.prefs[k]);
            }));
            container.querySelector('#notif-save-btn').addEventListener('click', () => openOkConfirm('Notifications Saved', 'Your push alert preferences have been saved.', 'OK'));
          });
        } else if (key === 'settings-appearance') {
          openSubpanel('Appearance', 'THEME', '', (container) => {
            const isDark = document.body.classList.contains('theme-dark');
            container.innerHTML = `
              <div class="theme-toggle-card">
                <div>
                  <strong style="font-size:0.86rem;display:block;color:var(--ink-navy);">Theme</strong>
                  <span id="theme-mode-label" style="font-size:0.72rem;color:var(--ink-muted);">${isDark ? 'Dark mode' : 'Light mode'}</span>
                </div>
                <button type="button" class="theme-sunmoon-btn ${isDark ? 'is-dark' : ''}" id="theme-sunmoon-switch" aria-label="Toggle light and dark theme" aria-pressed="${isDark ? 'true' : 'false'}">
                  <span class="theme-sunmoon-btn__thumb" aria-hidden="true"></span>
                  <svg class="theme-icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
                    <circle cx="12" cy="12" r="4.2"/>
                    <path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>
                  </svg>
                  <svg class="theme-icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a6.8 6.8 0 0 0 9.8 9.8Z"/>
                  </svg>
                </button>
              </div>
            `;
            const sw = container.querySelector('#theme-sunmoon-switch');
            const lbl = container.querySelector('#theme-mode-label');
            const revealLayer = document.getElementById('theme-reveal-layer');
            sw.addEventListener('click', () => {
              const nextDark = !document.body.classList.contains('theme-dark');
              sw.classList.toggle('is-dark', nextDark);
              sw.setAttribute('aria-pressed', nextDark ? 'true' : 'false');
              lbl.textContent = nextDark ? 'Dark mode' : 'Light mode';

              const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
              if (!revealLayer || reduced) {
                document.body.classList.toggle('theme-dark', nextDark);
                return;
              }
              const r = sw.getBoundingClientRect();
              const cx = r.left + r.width / 2;
              const cy = r.top + r.height / 2;
              const maxR = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy));

              revealLayer.style.transition = 'none';
              revealLayer.style.background = nextDark ? 'rgba(9, 15, 28, 0.92)' : 'rgba(244, 247, 252, 0.92)';
              revealLayer.style.opacity = '1';
              revealLayer.style.clipPath = `circle(18px at ${cx}px ${cy}px)`;
              void revealLayer.offsetWidth;

              revealLayer.style.transition = 'clip-path 500ms cubic-bezier(0.4, 0, 0.2, 1), opacity 220ms cubic-bezier(0.4, 0, 0.2, 1)';
              revealLayer.style.clipPath = `circle(${maxR}px at ${cx}px ${cy}px)`;

              setTimeout(() => {
                document.body.classList.toggle('theme-dark', nextDark);
                revealLayer.style.opacity = '0';
              }, 260);
            });
          });
        } else if (key === 'settings-privacy') {
          openSubpanel('Privacy', 'SECURITY', '', (container) => {
            const rows = [
              ['twoFactorLogin', '2-Step Student Email Verification'],
              ['hideGradesPreview', 'Hide Grades on Home Quick View'],
              ['shareWithGuardian', 'Allow Guardian Clearance Updates']
            ];
            container.innerHTML = `
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Account Privacy Controls</strong>
                ${rows.map(([k, lbl]) => `<div class="toggle-row"><span>${lbl}</span><button type="button" class="pill-switch ${state.prefs[k] ? 'is-on' : ''}" data-pref="${k}"></button></div>`).join('')}
              </div>
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="export-data-btn">Download My Portal Data</button>
            `;
            container.querySelectorAll('[data-pref]').forEach((sw) => sw.addEventListener('click', () => {
              const k = sw.getAttribute('data-pref'); state.prefs[k] = !state.prefs[k]; sw.classList.toggle('is-on', state.prefs[k]);
            }));
            container.querySelector('#export-data-btn').addEventListener('click', () => {
              openPopup('', '', `
                <div class="export-sheet-body">
                  <div class="export-sheet-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 4v11m-4-4 4 4 4-4"/><path d="M5 19h14"/>
                    </svg>
                  </div>
                  <h3 class="export-sheet-title">Data Export Requested</h3>
                  <p class="export-sheet-text">A copy of your student portal summary is ready for download.</p>
                  <button type="button" class="primary-navy-btn" id="export-sheet-done" style="inline-size:100%;margin-block-start:0.4rem;">Done</button>
                </div>
              `, (root) => {
                vpopupCard.classList.add('is-sheet-300');
                root.querySelector('#export-sheet-done').addEventListener('click', () => {
                  vpopupCard.classList.remove('is-sheet-300');
                  closePopup();
                });
              }, { sheet: true });
            });
          });
        } else if (key === 'settings-help') {
          openSubpanel('Help and support', '', '', (container) => {
            let selectedTopic = 'Student ID';
            const topics = ['Student ID', 'Enrollment', 'Grades', 'Other'];
            container.innerHTML = `
              <div class="help-clean-wrap">
                <h2 class="help-clean-heading">How can we help?</h2>
                <form class="help-clean-form" id="help-ticket-form">
                  <div class="help-topic-label">Select a topic</div>
                  <div class="help-topic-chips" role="radiogroup" aria-label="Support topic">
                    ${topics.map((t, i) => `<button type="button" class="help-topic-chip ${i === 0 ? 'is-selected' : ''}" data-topic="${t}" aria-pressed="${i === 0 ? 'true' : 'false'}">${t}</button>`).join('')}
                  </div>
                  <label class="help-topic-label" for="help-message">Message</label>
                  <textarea class="help-textarea" id="help-message" rows="4" placeholder="Describe what you need help with..." required></textarea>
                  <button type="submit" class="primary-navy-btn" style="inline-size:100%;min-block-size:3rem;font-size:0.9rem;">Send request</button>
                </form>

                <div class="help-info-list">
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.8 7-11.2A7 7 0 0 0 5 9.8C5 15.2 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.3"/></svg>
                    <span>Room 102</span>
                  </div>
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="m4 7 8 6 8-6"/></svg>
                    <span>mis.ormoc@aclc.edu.ph</span>
                  </div>
                  <div class="help-info-row">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/></svg>
                    <span>Mon–Sat, 8:00 AM–5:00 PM</span>
                  </div>
                </div>
              </div>
            `;
            container.querySelectorAll('.help-topic-chip').forEach((chip) => {
              chip.addEventListener('click', () => {
                selectedTopic = chip.getAttribute('data-topic');
                container.querySelectorAll('.help-topic-chip').forEach((c) => {
                  const sel = c === chip;
                  c.classList.toggle('is-selected', sel);
                  c.setAttribute('aria-pressed', sel ? 'true' : 'false');
                });
              });
            });
            container.querySelector('#help-ticket-form').addEventListener('submit', (e) => {
              e.preventDefault();
              const msg = (container.querySelector('#help-message').value || '').trim();
              container.querySelector('#help-message').value = '';
              openPopup('', '', `
                <div class="export-sheet-body">
                  <div class="export-sheet-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>
                  </div>
                  <h3 class="export-sheet-title">Request Sent</h3>
                  <p class="export-sheet-text">MIS received your <strong>${selectedTopic}</strong> request${msg ? '.' : '.'}</p>
                  <button type="button" class="primary-navy-btn" id="help-sent-done" style="inline-size:100%;margin-block-start:0.4rem;">Done</button>
                </div>
              `, (root) => root.querySelector('#help-sent-done').addEventListener('click', closePopup), { sheet: true });
            });
          });
        }
      }

      document.querySelectorAll('.js-open-subpanel').forEach((el) => {
        el.addEventListener('click', () => launchSubpanelByKey(el.getAttribute('data-subpanel')));
      });

      /* ==========================================================
         SOURCE OF TRUTH: getCurrentStudent(), SQLite API SYNC,
         TIME GREETING, GEOLOCATION, SCHEDULE, MODULES, ABCD EXAMS,
         REQUIREMENT IMAGE UPLOAD, CASH QR SCANNER & ADMIN PANEL
         ========================================================== */
      state.student.student_id_no = '2026-00123';
      state.student.course = 'BS Information Technology';
      state.student.course_short = 'BSIT';
      state.student.year_level = '2nd Year';
      state.student.gate_enrolled = 0;
      state.pendingCourseRequest = null;
      state.courseRequests = [];
      state.schedules = [];
      state.modules = [];
      state.exams = [];
      state.examSubmissions = [];
      state.cashTokens = [];

      function getCurrentStudent() {
        return {
          id: state.student.id || 1,
          student_id_no: state.student.student_id_no || '2026-00123',
          first: state.student.first || 'Juan',
          full: state.student.full || 'Juan Dela Cruz',
          course: state.student.course || 'BS Information Technology',
          course_short: state.student.course_short || 'BSIT',
          year_level: state.student.year_level || '2nd Year',
          email: state.student.email || 'juan.delacruz@aclc.edu.ph',
          phone: state.student.phone || '+63 912 345 6789',
          address: state.student.address || 'Ormoc City',
          guardian: state.student.guardian || 'Maria Dela Cruz',
          avatar: state.student.avatar || ORIGINAL_AVATAR_SRC,
          gate_enrolled: !!state.student.gate_enrolled,
        };
      }
      window.getCurrentStudent = getCurrentStudent;

      async function apiPost(url, payload) {
        try {
          const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload || {}),
          });
          const data = await res.json();
          if (data && data.state) applyServerState(data.state);
          return data;
        } catch (_) {
          return { ok: false, offline: true };
        }
      }

      function updateTimeGreeting() {
        const hr = new Date().getHours();
        const isMorning = hr >= 5 && hr <= 11;
        const isAfternoon = hr >= 12 && hr <= 17;
        const prefix = isMorning ? 'Good morning,' : (isAfternoon ? 'Good afternoon,' : 'Good evening,');
        const greetEl = document.getElementById('home-topbar-greeting');
        if (greetEl) greetEl.textContent = prefix;

        const iconWrap = document.getElementById('home-time-icon');
        if (iconWrap) {
          if (isMorning) {
            // Morning: Crisp Sun
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/></svg>`;
          } else if (isAfternoon) {
            // Afternoon: Cloudy with Sun
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v1.6M17.2 5.2l-1.1 1.1M19.5 10.5H18M6.8 5.2l1.1 1.1"/><path d="M9.5 10.5a3.5 3.5 0 0 1 6.3-2"/><path d="M7.5 19h9.2a3.3 3.3 0 0 0 .5-6.56A4.5 4.5 0 0 0 8.5 11.4a3.2 3.2 0 0 0-1 7.6Z"/></svg>`;
          } else {
            // Evening / Night: Crescent Moon + Star
            iconWrap.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 13.8A8 8 0 1 1 10.2 3.5a6.4 6.4 0 0 0 10.3 10.3Z"/><path d="M17.5 4.5v2.2M16.4 5.6h2.2"/></svg>`;
          }
        }
      }

      function syncAllStudentViews() {
        const s = getCurrentStudent();
        syncProfileDOM();
        updateTimeGreeting();
        document.querySelectorAll('.js-student-id-no').forEach((el) => { el.textContent = s.student_id_no; });
        document.querySelectorAll('.js-student-course-year').forEach((el) => { el.textContent = `${s.course_short} · ${s.year_level}`; });
        document.querySelectorAll('.js-home-city').forEach((el) => { el.textContent = s.address; });
        const pendPill = document.getElementById('profile-pending-pill');
        if (pendPill) pendPill.hidden = !state.pendingCourseRequest;

        // Sync red indicator badges (Exams, Requirements, Dues)
        const pendingExams = state.exams.filter((ex) => !ex.submitted).length;
        const examSub = document.getElementById('home-exams-sub');
        const examDot = document.getElementById('home-exams-badge');
        if (examSub) examSub.textContent = pendingExams === 0 ? 'All completed' : `${pendingExams} to take`;
        if (examDot) examDot.classList.toggle('is-hidden', pendingExams === 0);

        const missingReqs = state.requirements.filter((r) => r.status !== 'submitted' && r.status !== 'approved').length;
        const reqDot = document.getElementById('home-req-badge');
        const reqSub = document.getElementById('home-req-sub');
        if (reqDot) reqDot.classList.toggle('is-hidden', missingReqs === 0);
        if (reqSub) reqSub.textContent = missingReqs === 0 ? 'All complete' : `${missingReqs} missing`;

        const duesPending = computePendingDues().total > 0;
        const duesDot = document.getElementById('home-dues-badge');
        if (duesDot) duesDot.classList.toggle('is-hidden', !duesPending);
      }

      function applyServerState(sv) {
        if (!sv || !sv.student) return;
        const st = sv.student;
        state.student.id = st.id;
        state.student.student_id_no = st.student_id_no;
        state.student.first = st.first_name;
        state.student.full = st.full_name;
        state.student.course = st.course;
        state.student.course_short = st.course_short;
        state.student.year_level = st.year_level;
        state.student.email = st.email;
        state.student.phone = st.phone;
        state.student.address = st.address;
        state.student.guardian = st.guardian;
        if (st.avatar) state.student.avatar = st.avatar;
        state.student.gate_enrolled = !!st.gate_enrolled;

        state.pendingCourseRequest = sv.pendingCourseRequest || null;
        state.courseRequests = sv.courseRequests || [];
        state.schedules = sv.schedules || [];
        state.modules = sv.modules || [];
        state.exams = sv.exams || [];
        state.examSubmissions = sv.examSubmissions || [];
        state.cashTokens = sv.cashTokens || [];
        state.banners = Array.isArray(sv.banners) ? sv.banners : [];
        state.supabaseConnected = !!sv.supabaseConnected;
        if (typeof window.syncDashboardBanners === 'function') {
          window.syncDashboardBanners(state.banners);
        }

        if (Array.isArray(sv.requirements) && sv.requirements.length) {
          state.requirements = sv.requirements.map((r) => ({
            id: r.id,
            name: r.name,
            status: r.status,
            submitted: r.status === 'submitted' || r.status === 'approved',
            image_data: r.image_data || '',
            note: r.note || '',
          }));
          renderRequirementsWithImages(false, null);
        }
        if (Array.isArray(sv.duesMonths) && sv.duesMonths.length) {
          state.duesMonths = sv.duesMonths.map((m) => ({
            id: m.id,
            key: m.month_key,
            full: m.month_full,
            amount: Number(m.amount),
            status: m.status,
            ref: m.ref_no,
            date: m.paid_at,
          }));
        }
        if (Array.isArray(sv.receipts)) {
          state.receipts = sv.receipts.map((r) => ({
            date: r.paid_at,
            ref: r.ref_no,
            amount: Number(r.amount),
            label: r.label,
            channel: r.channel,
          }));
        }
        if (Array.isArray(sv.notifications)) {
          state.notifications = sv.notifications;
          renderNotifRows(false);
        }
        renderDues(-1);
        syncAllStudentViews();
      }

      // Deterministic SVG QR generator from any real database string (for Gate QR & Admin Cash QR)
      function makeDeterministicQrSvg(textVal) {
        let hash = 2166136261;
        for (let i = 0; i < textVal.length; i++) {
          hash ^= textVal.charCodeAt(i);
          hash = Math.imul(hash, 16777619);
        }
        const cells = [];
        const N = 21;
        const inFinder = (r, c) =>
          (r < 7 && c < 7) || (r < 7 && c >= N - 7) || (r >= N - 7 && c < 7);
        let seed = hash >>> 0;
        for (let r = 0; r < N; r++) {
          for (let c = 0; c < N; c++) {
            if (inFinder(r, c)) continue;
            seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
            if ((seed >>> 24) % 2 === 0) {
              cells.push(`<rect x="${8 + c * 5}" y="${8 + r * 5}" width="4.6" height="4.6" rx="0.8"/>`);
            }
          }
        }
        return `<svg viewBox="0 0 120 120" fill="#0a1f44" aria-label="QR Code for ${textVal}">
          <rect width="120" height="120" rx="8" fill="#ffffff"/>
          <path d="M8 8h35v35H8V8zm5 5v25h25V13H13zm5 5h15v15H18V18zm59-10h35v35H77V8zm5 5v25h25V13H82zm5 5h15v15H87V18zM8 77h35v35H8V77zm5 5v25h25V82H13zm5 5h15v15H18V87z"/>
          ${cells.join('')}
        </svg>`;
      }

      // Override Gate QR Pass button to use real database student ID from getCurrentStudent()
      const qrBtn = document.getElementById('open-qr-popup');
      if (qrBtn) {
        const freshQrBtn = qrBtn.cloneNode(true);
        qrBtn.replaceWith(freshQrBtn);
        freshQrBtn.addEventListener('click', () => {
          const s = getCurrentStudent();
          const gatePayload = `ACLC-GATE:${s.student_id_no}`;
          openPopup('', '', `
            <div class="qr-fullscreen-clean">
              <div class="qr-fullscreen-name">${s.full}</div>
              <div class="qr-fullscreen-box">
                ${makeDeterministicQrSvg(gatePayload)}
              </div>
              <div class="qr-fullscreen-id">ID No. ${s.student_id_no}</div>
              <button type="button" class="primary-navy-btn" id="close-gate-qr" style="inline-size:100%;margin-block-start:0.5rem;">Done</button>
            </div>
          `, (root) => root.querySelector('#close-gate-qr').addEventListener('click', closePopup), { sheet: true });
        });
      }

      // Notifications "Clear" word action
      const clearWordBtn = document.getElementById('notif-clear-word');
      if (clearWordBtn) {
        clearWordBtn.addEventListener('click', async (e) => {
          e.stopPropagation();
          state.notifications = [];
          renderNotifRows(false);
          await apiPost('/api/notifications/clear', {});
        });
      }

      // One-time browser Geolocation prompt (never asks again if denied!)
      function requestCityLocationOnce(forceFromProfile) {
        if (!forceFromProfile && localStorage.getItem('aclc_geo_asked') === '1') return;
        if (!navigator.geolocation) return;
        localStorage.setItem('aclc_geo_asked', '1');
        navigator.geolocation.getCurrentPosition(
          async () => {
            // Keep clean city label (Ormoc City) and persist permission state
            localStorage.setItem('aclc_geo_granted', '1');
            const city = state.student.address || 'Ormoc City';
            state.student.address = city;
            syncAllStudentViews();
            await apiPost('/api/profile/update', { address: city });
          },
          () => {
            // Denied: keep current city and never re-prompt automatically
            localStorage.setItem('aclc_geo_granted', '0');
          },
          { timeout: 5000 }
        );
      }
      setTimeout(() => requestCityLocationOnce(false), 1200);

      // Profile: Academic program -> asks "Are you sure you want to edit?" first, then clean sheet with green-fill Submitted button
      const reqCourseBtn = document.getElementById('request-course-btn');
      if (reqCourseBtn) {
        function openCourseChangeSheet() {
          const s = getCurrentStudent();
          openPopup('', '', `
            <div class="sheet-handle" aria-hidden="true"></div>
            <h3 class="alert-popup-title" style="text-align:start;font-size:1.08rem;margin-block-end:0.35rem;">Change course / year</h3>
            <form id="course-req-form" style="display:flex;flex-direction:column;gap:0.62rem;">
              <label class="bento-field-label" for="req-course-sel">Course</label>
              <select class="bento-input" id="req-course-sel">
                <option value="BS Information Technology">BS Information Technology</option>
                <option value="BS Computer Science">BS Computer Science</option>
                <option value="BS Hospitality Management">BS Hospitality Management</option>
                <option value="BS Tourism Management">BS Tourism Management</option>
                <option value="BS Criminology">BS Criminology</option>
              </select>
              <label class="bento-field-label" for="req-year-sel">Year level</label>
              <select class="bento-input" id="req-year-sel">
                <option value="1st Year">1st Year</option>
                <option value="2nd Year">2nd Year</option>
                <option value="3rd Year">3rd Year</option>
                <option value="4th Year">4th Year</option>
              </select>
              <button type="submit" class="course-submit-btn" id="course-req-submit-btn">
                <span class="course-submit-btn__label" id="course-req-submit-lbl">Submit request</span>
              </button>
            </form>
          `, (root) => {
            const cSel = root.querySelector('#req-course-sel');
            const ySel = root.querySelector('#req-year-sel');
            if (cSel && s.course) cSel.value = s.course;
            if (ySel && s.year_level) ySel.value = s.year_level;
            root.querySelector('#course-req-form').addEventListener('submit', async (e) => {
              e.preventDefault();
              const btn = root.querySelector('#course-req-submit-btn');
              const lbl = root.querySelector('#course-req-submit-lbl');
              if (btn.disabled) return;
              btn.disabled = true;
              const rc = cSel.value;
              const ry = ySel.value;
              btn.classList.add('is-submitted');
              if (lbl) lbl.textContent = '✓ Submitted';
              state.pendingCourseRequest = { requested_course: rc, requested_year: ry, status: 'pending' };
              syncAllStudentViews();
              await apiPost('/api/course-requests/create', { requested_course: rc, requested_year: ry });
              setTimeout(() => closePopup(), 780);
            });
          }, { sheet: true, sheetClean: true });
        }
        reqCourseBtn.addEventListener('click', () => {
          askInlineEditConfirm(reqCourseBtn, openCourseChangeSheet);
        });
      }

      // Requirements: Real Image Upload via native storage file picker
      let pendingReqUploadId = null;
      const reqImgInput = document.getElementById('req-image-input');

      function renderRequirementsWithImages(animate, justSubmittedId) {
        const total = state.requirements.length;
        const subCount = state.requirements.filter((r) => r.status === 'submitted' || r.status === 'approved').length;
        const missing = total - subCount;
        const ratio = subCount / Math.max(1, total);

        if (animate) setTimeout(() => animateGaugeTo(ratio, subCount, total), 220);
        else {
          lastGaugeRatio = ratio;
          document.getElementById('req-gauge-count').innerHTML = `${subCount} <span>of</span> ${total}`;
          paintGaugeDots(ratio);
        }
        document.getElementById('req-gauge-sub').textContent =
          missing === 0 ? 'All complete! Cleared for semester.' : `${missing} remaining to submit.`;

        const uploadSub = document.getElementById('req-upload-sub');
        if (uploadSub) uploadSub.textContent = missing === 0 ? 'All requirements uploaded' : 'Tap to choose an image to upload';

        const card = document.getElementById('req-checklist-card');
        card.innerHTML = '';
        state.requirements.forEach((req, idx) => {
          const st = req.status || (req.submitted ? 'submitted' : 'missing');
          const statusLabel = st === 'approved' ? 'Approved' : (st === 'declined' ? 'Declined' : (st === 'submitted' ? 'Submitted' : 'Missing'));
          const statusCls = st === 'approved' ? 'checklist-row__status--approved' : (st === 'declined' ? 'checklist-row__status--declined' : (st === 'submitted' ? 'checklist-row__status--ok' : 'checklist-row__status--missing'));
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `checklist-row ${req.id === justSubmittedId ? 'is-just-submitted is-just-uploaded' : ''}`;
          btn.innerHTML = `
            ${req.image_data ? `<img class="req-thumb" src="${req.image_data}" alt="${req.name}" />` : `<span class="checklist-row__icon" aria-hidden="true">${REQ_ICONS[idx % REQ_ICONS.length]}</span>`}
            <span class="checklist-row__name">${req.name}</span>
            <span class="checklist-row__status ${statusCls}">${statusLabel}</span>
          `;
          btn.addEventListener('click', () => {
            if (st === 'approved') {
              openOkConfirm(req.name, `${req.name} is verified and approved.`, '');
            } else {
              pendingReqUploadId = req.id;
              if (reqImgInput) reqImgInput.click();
            }
          });
          card.appendChild(btn);
        });
        syncAllStudentViews();
      }

      if (reqImgInput) {
        reqImgInput.addEventListener('change', (e) => {
          const file = e.target.files && e.target.files[0];
          if (!file || pendingReqUploadId == null) return;
          const reader = new FileReader();
          reader.onload = async () => {
            const imgData = String(reader.result);
            const target = state.requirements.find((r) => r.id === pendingReqUploadId);
            if (target) {
              target.status = 'submitted';
              target.submitted = true;
              target.image_data = imgData;
              renderRequirementsWithImages(true, target.id);
              await apiPost('/api/requirements/upload', { id: target.id, image_data: imgData });
            }
            pendingReqUploadId = null;
          };
          reader.readAsDataURL(file);
          e.target.value = '';
        });
      }

      const reqUpBtn = document.getElementById('req-upload-btn');
      if (reqUpBtn) {
        const freshReqUp = reqUpBtn.cloneNode(true);
        reqUpBtn.replaceWith(freshReqUp);
        freshReqUp.addEventListener('click', () => {
          const next = state.requirements.find((r) => r.status !== 'submitted' && r.status !== 'approved');
          if (!next) {
            openOkConfirm('Requirements Complete', 'All requirements are already uploaded.', '');
            return;
          }
          pendingReqUploadId = next.id;
          if (reqImgInput) reqImgInput.click();
        });
      }

      // Override Sign In to validate against SQLite student_id_no (or admin1234)
      const signForm = document.getElementById('signin-form');
      if (signForm) {
        const freshForm = signForm.cloneNode(true);
        signForm.replaceWith(freshForm);
        const pwToggle = freshForm.querySelector('#toggle-pw');
        const pwInp = freshForm.querySelector('#password-input');
        if (pwToggle && pwInp) pwToggle.addEventListener('click', () => { pwInp.type = pwInp.type === 'password' ? 'text' : 'password'; });
        freshForm.addEventListener('submit', async (e) => {
          e.preventDefault();
          const sidVal = (freshForm.querySelector('#student-id-input').value || '').trim();
          const pwVal = (freshForm.querySelector('#password-input').value || '').trim();
          const isAdminLogin =
            sidVal.toLowerCase() === 'admin1234' ||
            pwVal.toLowerCase() === 'admin1234' ||
            (sidVal.toLowerCase() === 'admin' && (pwVal === '1234' || pwVal.toLowerCase() === 'admin1234'));
          if (isAdminLogin) {
            activateFullAdminPanel();
            return;
          }
          const resp = await apiPost('/api/signin', { student_id_no: sidVal, password: pwVal });
          if (resp && resp.ok && resp.role === 'admin') {
            activateFullAdminPanel();
            return;
          }
          if (resp && resp.ok === false && resp.error) {
            openOkConfirm('Sign In', resp.error, '');
            return;
          }
          showScreen('screen-home', true);
        });
      }

      // Schedule Timetable Subpanel (Days across top, Subject/Room/Teacher, current class highlighted)
      function openScheduleTimetable() {
        const now = new Date();
        const todayDow = now.getDay();
        const nowMin = now.getHours() * 60 + now.getMinutes();
        let activeDay = (todayDow >= 1 && todayDow <= 6) ? todayDow : 1;
        const days = [
          { d: 1, lbl: 'Mon' }, { d: 2, lbl: 'Tue' }, { d: 3, lbl: 'Wed' },
          { d: 4, lbl: 'Thu' }, { d: 5, lbl: 'Fri' }, { d: 6, lbl: 'Sat' }
        ];

        openSubpanel('Class Schedule', 'TIMETABLE', '', (container) => {
          function draw() {
            const items = state.schedules.filter((c) => Number(c.day_of_week) === activeDay);
            container.innerHTML = `
              <div class="tt-days-bar">
                ${days.map((x) => `<button type="button" class="tt-day-btn ${x.d === activeDay ? 'is-active' : ''}" data-tt-day="${x.d}">${x.lbl}</button>`).join('')}
              </div>
              <div style="display:flex;flex-direction:column;gap:0.5rem;">
                ${items.length === 0
                  ? '<div class="bento-form-card" style="text-align:center;color:var(--ink-muted);font-size:0.78rem;">No classes scheduled for this day.</div>'
                  : items.map((cls) => {
                      const isNow = (activeDay === todayDow && nowMin >= cls.start_min && nowMin <= cls.end_min);
                      return `
                        <div class="tt-class-card ${isNow ? 'is-current-class' : ''}">
                          <div class="tt-class-time"><span>${cls.time_range}${isNow ? ' · Up next' : ''}</span><span class="tt-class-room-tag">${cls.room}</span></div>
                          <div class="tt-class-subj">${cls.subject}</div>
                          <div class="tt-class-meta">${cls.teacher}</div>
                        </div>
                      `;
                    }).join('')}
              </div>
            `;
            container.querySelectorAll('[data-tt-day]').forEach((b) => {
              b.addEventListener('click', () => { activeDay = Number(b.getAttribute('data-tt-day')); draw(); });
            });
          }
          draw();
        });
      }

      // Modules Subpanel (Learning materials per subject: Title + Link, Admin-managed)
      function openModulesSubpanel() {
        openSubpanel('Modules', 'MATERIALS', '', (container) => {
          if (!state.modules.length) {
            container.innerHTML = '<div class="bento-form-card" style="text-align:center;color:var(--ink-muted);font-size:0.78rem;">No learning modules uploaded yet.</div>';
            return;
          }
          const bySubj = {};
          state.modules.forEach((m) => {
            if (!bySubj[m.subject]) bySubj[m.subject] = [];
            bySubj[m.subject].push(m);
          });
          container.innerHTML = Object.keys(bySubj).map((subj) => `
            <div class="bento-form-card">
              <strong style="font-size:0.84rem;color:var(--ink-navy);">${subj}</strong>
              ${bySubj[subj].map((m) => `
                <a href="${m.url}" target="_blank" rel="noopener noreferrer" class="toggle-row" style="text-decoration:none;color:var(--ink-navy);">
                  <span style="font-weight:700;font-size:0.76rem;">${m.title}</span>
                  <span style="color:#0d5bd9;font-size:0.7rem;font-weight:800;flex-shrink:0;">Open ↗</span>
                </a>
              `).join('')}
            </div>
          `).join('');
        });
      }

      // Online Exams (ABCD multiple choice, review correct/wrong, sent to Admin, NO retake!)
      function openExamsSubpanel() {
        openSubpanel('Online Exams', 'EXAMS', '', (container) => {
          let activeExamId = null;
          let pickedAnswers = [];
          let flaggedMissingIdx = -1;

          function drawList() {
            flaggedMissingIdx = -1;
            container.innerHTML = state.exams.map((ex) => `
              <div class="bento-form-card">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;">
                  <strong style="font-size:0.84rem;">${ex.subject}</strong>
                  <span style="font-size:0.68rem;font-weight:800;color:${ex.submitted ? '#16a34a' : '#0d5bd9'};">
                    ${ex.submitted ? `Submitted · ${ex.submission.score}/${ex.submission.total}` : `Due ${ex.due}`}
                  </span>
                </div>
                <div style="font-size:0.74rem;color:var(--ink-muted);">${ex.title}</div>
                <button type="button" class="bento-action-btn ${ex.submitted ? '' : 'bento-action-btn--blue'}" data-open-exam="${ex.id}">
                  ${ex.submitted ? 'Review Answers (Locked)' : 'Start Exam'}
                </button>
              </div>
            `).join('');
            container.querySelectorAll('[data-open-exam]').forEach((b) => {
              b.addEventListener('click', () => {
                activeExamId = Number(b.getAttribute('data-open-exam'));
                const ex = state.exams.find((x) => x.id === activeExamId);
                pickedAnswers = ex && ex.submission ? ex.submission.answers.slice() : new Array(ex.questions.length).fill(-1);
                flaggedMissingIdx = -1;
                drawExamDetail(ex);
              });
            });
          }

          function drawExamDetail(ex) {
            const locked = !!ex.submitted;
            container.innerHTML = `
              <button type="button" class="inline-mini-btn inline-mini-btn--ghost" id="exam-back-list" style="align-self:flex-start;">← All Exams</button>
              <div style="font-size:0.88rem;font-weight:800;color:var(--ink-navy);">${ex.subject} — ${ex.title}</div>
              ${locked ? `<div class="bento-tile bento-tile--lime" style="cursor:default;"><div class="bento-tile__title">Score: ${ex.submission.score} / ${ex.submission.total}</div><div class="bento-tile__sub">Sent to Admin · Retakes disabled</div></div>` : ''}
              ${ex.questions.map((q, qi) => {
                const isMissing = !locked && flaggedMissingIdx === qi && pickedAnswers[qi] < 0;
                return `
                  <div class="exam-q-wrap" data-q-wrap="${qi}">
                    <div class="exam-q-card ${isMissing ? 'is-unanswered' : ''}">
                      <div class="exam-q-text">${qi + 1}. ${q.q}</div>
                      ${q.options.map((opt, oi) => {
                        let cls = 'exam-opt-btn';
                        if (locked) {
                          if (oi === q.answer) cls += ' is-correct';
                          else if (pickedAnswers[qi] === oi && oi !== q.answer) cls += ' is-wrong';
                        } else if (pickedAnswers[qi] === oi) {
                          cls += ' is-picked';
                        }
                        return `<button type="button" class="${cls}" data-q="${qi}" data-o="${oi}" ${locked ? 'disabled' : ''}>${opt}</button>`;
                      }).join('')}
                    </div>
                    ${isMissing ? '<div class="exam-q-error">Choose an answer</div>' : ''}
                  </div>
                `;
              }).join('')}
              ${locked ? '' : '<button type="button" class="bento-action-btn bento-action-btn--blue" id="exam-submit-btn">Submit Exam</button>'}
            `;
            container.querySelector('#exam-back-list').addEventListener('click', drawList);
            if (!locked) {
              container.querySelectorAll('.exam-opt-btn').forEach((btn) => {
                btn.addEventListener('click', () => {
                  const qIdx = Number(btn.getAttribute('data-q'));
                  pickedAnswers[qIdx] = Number(btn.getAttribute('data-o'));
                  if (flaggedMissingIdx === qIdx) flaggedMissingIdx = -1;
                  drawExamDetail(ex);
                });
              });
              container.querySelector('#exam-submit-btn').addEventListener('click', async () => {
                const firstMissing = pickedAnswers.findIndex((a) => a < 0);
                if (firstMissing >= 0) {
                  flaggedMissingIdx = firstMissing;
                  drawExamDetail(ex);
                  const targetWrap = container.querySelector(`[data-q-wrap="${firstMissing}"]`);
                  if (targetWrap) targetWrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
                  return;
                }
                const resp = await apiPost('/api/exams/submit', { exam_id: ex.id, answers: pickedAnswers });
                const updated = state.exams.find((x) => x.id === ex.id);
                if (updated) {
                  if (!updated.submitted) {
                    const sc = ex.questions.reduce((acc, q, i) => acc + (pickedAnswers[i] === q.answer ? 1 : 0), 0);
                    updated.submitted = true;
                    updated.submission = { answers: pickedAnswers.slice(), score: sc, total: ex.questions.length };
                  }
                  syncAllStudentViews();
                  drawExamDetail(updated);
                }
              });
            }
          }
          drawList();
        });
      }

      // Paid in Cash? -> QR Scanner for Admin-generated Cash QR Code
      function openCashQrScanner() {
        let camStream = null;
        openSubpanel('Scan Cash QR', 'SCANNER', `
          <div class="bento-form-card" style="align-items:center;text-align:center;">
            <video id="cash-qr-video" autoplay playsinline muted style="inline-size:100%;max-block-size:13rem;border-radius:0.8rem;background:#0a1f44;object-fit:cover;"></video>
            <div id="cash-qr-cam-status" style="font-size:0.7rem;color:var(--ink-muted);">Point camera at the Admin Cash QR code, or enter the code below.</div>
          </div>
          <form class="bento-form-card" id="cash-scan-form">
            <label class="bento-field-label" for="cash-qr-token-input">Admin Cash QR Code</label>
            <input class="bento-input" id="cash-qr-token-input" placeholder="e.g. ACLC-CASH-JAN-1234" required />
            <button type="submit" class="bento-action-btn bento-action-btn--blue">Verify &amp; Mark Paid</button>
          </form>
        `, (container) => {
          const video = container.querySelector('#cash-qr-video');
          const statusEl = container.querySelector('#cash-qr-cam-status');
          if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
              .then((stream) => { camStream = stream; video.srcObject = stream; statusEl.textContent = 'Camera active — scan Admin QR or paste token below.'; })
              .catch(() => { statusEl.textContent = 'Camera unavailable — enter the Admin Cash QR token below.'; });
          }
          const stopCam = () => { if (camStream) { camStream.getTracks().forEach((t) => t.stop()); camStream = null; } };
          document.getElementById('subpanel-close-btn').addEventListener('click', stopCam, { once: true });

          container.querySelector('#cash-scan-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const tok = (container.querySelector('#cash-qr-token-input').value || '').trim();
            const resp = await apiPost('/api/dues/cash-scan', { token: tok });
            if (resp && resp.ok) {
              stopCam();
              closeSubpanel();
              openOkConfirm('Cash Payment Verified', `Reference No. <strong>${resp.ref}</strong> (${PESO}${Number(resp.amount).toFixed(2)}) recorded.`, '');
            } else {
              openOkConfirm('Invalid QR Code', (resp && resp.error) || 'Please scan a valid Admin Cash QR token.', '');
            }
          });
        });
      }

      // Full SQLite Admin Panel (Student ID issuance, Course/Year approval, Exam scores, Schedule, Modules, Requirements, Payments, Cash QR, Gate Scanner)
      function activateFullAdminPanel() {
        state.isAdminSession = true;
        document.body.classList.add('is-admin-session');
        openSubpanel('Admin SMS Panel', 'SQLITE', '', (container) => renderFullAdminPanel(container));
      }

      function renderFullAdminPanel(container) {
        const s = getCurrentStudent();
        const pendingCourseReqs = state.courseRequests.filter((r) => r.status === 'pending');
        container.innerHTML = `
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">1. Student Record (Single Source of Truth)</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-sid" value="${s.student_id_no}" placeholder="Student ID No." />
              <input class="bento-input" id="adm-name" value="${s.full}" placeholder="Full Name" />
            </div>
            <input class="bento-input" id="adm-addr" value="${s.address}" placeholder="City / Address" />
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-save-student">Save &amp; Sync Student</button>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">2. Course &amp; Year Requests (${pendingCourseReqs.length} pending)</strong>
            ${pendingCourseReqs.length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No pending requests.</div>'
              : pendingCourseReqs.map((r) => `
                  <div style="display:flex;flex-direction:column;gap:0.35rem;padding-block:0.35rem;border-bottom:1px solid var(--border-soft);">
                    <div style="font-size:0.74rem;font-weight:700;">${r.full_name} → ${r.requested_course} (${r.requested_year})</div>
                    <div style="display:flex;gap:0.4rem;">
                      <button type="button" class="inline-mini-btn inline-mini-btn--primary" data-creq-ok="${r.id}">Approve</button>
                      <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-creq-no="${r.id}">Reject</button>
                    </div>
                  </div>
                `).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">3. Campus Gate QR Scanner</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-gate-input" value="ACLC-GATE:${s.student_id_no}" placeholder="Scan or paste ACLC-GATE:..." />
              <button type="button" class="bento-action-btn bento-action-btn--lime" id="adm-gate-scan-btn">Scan &amp; Enroll</button>
            </div>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">4. Cash Dues QR Generator &amp; Payments (${state.receipts.length})</strong>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-gen-cash-qr">Generate Cash Payment QR</button>
            ${state.cashTokens.length ? `<div style="font-size:0.72rem;font-weight:800;color:#0d5bd9;text-align:center;">Active Cash QR: ${state.cashTokens[0].token} (${PESO}${state.cashTokens[0].amount})</div>` : ''}
            ${state.receipts.slice(0, 4).map((r) => `<div class="toggle-row"><span>${r.ref} · ${r.channel}</span><span>${PESO}${r.amount.toFixed(2)}</span></div>`).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">5. Requirements Review</strong>
            ${state.requirements.map((r) => `
              <div class="toggle-row">
                <span style="display:flex;align-items:center;gap:0.4rem;">
                  ${r.image_data ? `<img class="req-thumb" src="${r.image_data}" alt="" />` : ''}
                  <span>${r.name} <small style="color:var(--ink-muted);">(${r.status})</small></span>
                </span>
                <span style="display:flex;gap:0.3rem;">
                  <button type="button" class="inline-mini-btn inline-mini-btn--primary" data-req-ok="${r.id}">✓</button>
                  <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-req-no="${r.id}">✕</button>
                </span>
              </div>
            `).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">6. Exam Submissions (${state.examSubmissions.length})</strong>
            ${state.examSubmissions.length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No exams submitted yet.</div>'
              : state.examSubmissions.map((es) => `<div class="toggle-row"><span>${es.subject} (${es.student_id_no})</span><strong>${es.score}/${es.total}</strong></div>`).join('')}
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">7. Add Class Schedule Row</strong>
            <div class="bento-input-row">
              <select class="bento-input" id="adm-sch-day" style="max-inline-size:5.2rem;">
                <option value="1">Mon</option><option value="2">Tue</option><option value="3">Wed</option>
                <option value="4">Thu</option><option value="5">Fri</option><option value="6">Sat</option>
              </select>
              <input class="bento-input" id="adm-sch-subj" placeholder="Subject" />
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-sch-time" placeholder="1:00–2:30 PM" />
              <input class="bento-input" id="adm-sch-room" placeholder="Room (C106)" />
              <input class="bento-input" id="adm-sch-teacher" placeholder="Teacher" />
            </div>
            <button type="button" class="bento-action-btn" id="adm-add-sched">Add to Timetable</button>
          </div>

          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">8. Add Learning Module</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-mod-subj" placeholder="Subject" />
              <input class="bento-input" id="adm-mod-title" placeholder="Module Title" />
            </div>
            <input class="bento-input" id="adm-mod-url" placeholder="https://..." />
            <button type="button" class="bento-action-btn" id="adm-add-mod">Add Module</button>
          </div>

          <div class="bento-form-card">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:0.4rem;">
              <strong style="font-size:0.84rem;">9. Dashboard Banners (${(state.banners || []).length} custom)</strong>
              <span style="font-size:0.65rem;font-weight:800;padding:0.14rem 0.48rem;border-radius:999px;background:${state.supabaseConnected ? '#dcfce7' : '#eef2f8'};color:${state.supabaseConnected ? '#15803d' : '#475569'};">
                ${state.supabaseConnected ? 'Supabase Live' : 'Local SQLite'}
              </span>
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="adm-banner-title" placeholder="Title (optional)" />
              <input class="bento-input" id="adm-banner-sub" placeholder="Details (optional)" />
            </div>
            <input class="bento-input" id="adm-banner-url" placeholder="Paste image URL (or upload below)" />
            <input type="file" id="adm-banner-file" accept="image/*" style="font-size:0.72rem;" />
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="adm-add-banner">Add Banner</button>
            ${(state.banners || []).length === 0
              ? '<div style="font-size:0.72rem;color:var(--ink-muted);">No custom banners yet. Add as many as you want!</div>'
              : (state.banners || []).map((b) => `
                  <div class="toggle-row" style="gap:0.5rem;">
                    <span style="display:flex;align-items:center;gap:0.48rem;min-inline-size:0;">
                      <img src="${b.image_url}" alt="" style="inline-size:3.2rem;block-size:1.9rem;object-fit:cover;border-radius:0.42rem;flex-shrink:0;border:1px solid var(--border-soft);" />
                      <span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:0.74rem;font-weight:700;">${b.title || 'Custom Banner'}</span>
                    </span>
                    <button type="button" class="inline-mini-btn inline-mini-btn--ghost" data-banner-del="${b.id}">Delete</button>
                  </div>
                `).join('')}
          </div>
        `;

        container.querySelector('#adm-save-student').addEventListener('click', async () => {
          await apiPost('/api/admin/student/issue', {
            student_id_no: container.querySelector('#adm-sid').value,
            full_name: container.querySelector('#adm-name').value,
            address: container.querySelector('#adm-addr').value,
          });
          renderFullAdminPanel(container);
        });
        container.querySelectorAll('[data-creq-ok]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/course-requests/decide', { id: Number(b.getAttribute('data-creq-ok')), decision: 'approved' });
          renderFullAdminPanel(container);
        }));
        container.querySelectorAll('[data-creq-no]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/course-requests/decide', { id: Number(b.getAttribute('data-creq-no')), decision: 'rejected' });
          renderFullAdminPanel(container);
        }));
        container.querySelector('#adm-gate-scan-btn').addEventListener('click', async () => {
          const resp = await apiPost('/api/admin/gate/scan', { qr_value: container.querySelector('#adm-gate-input').value });
          openOkConfirm('Gate Scan', resp && resp.ok ? `Enrolled & verified ${resp.student.full_name} (${resp.student.student_id_no}).` : (resp.error || 'Not found'), '');
          renderFullAdminPanel(container);
        });
        container.querySelector('#adm-gen-cash-qr').addEventListener('click', async () => {
          const resp = await apiPost('/api/admin/cash-qr/generate', { amount: 50 });
          if (resp && resp.ok) {
            openPopup('Admin Cash Payment QR', '', `
              <div style="inline-size:11rem;block-size:11rem;margin:0 auto;padding:0.45rem;background:#fff;border-radius:0.9rem;border:1px solid #dce5f4;">
                ${makeDeterministicQrSvg(resp.token)}
              </div>
              <div style="text-align:center;font-weight:800;font-size:0.86rem;color:#0d5bd9;">${resp.token}</div>
              <div style="text-align:center;font-size:0.72rem;color:var(--ink-muted);">Have the student scan or enter this code in "Paid in cash?"</div>
            `);
          }
          renderFullAdminPanel(container);
        });
        container.querySelectorAll('[data-req-ok]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/requirements/decide', { id: Number(b.getAttribute('data-req-ok')), status: 'approved' });
          renderFullAdminPanel(container);
        }));
        container.querySelectorAll('[data-req-no]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/requirements/decide', { id: Number(b.getAttribute('data-req-no')), status: 'declined' });
          renderFullAdminPanel(container);
        }));
        container.querySelector('#adm-add-sched').addEventListener('click', async () => {
          await apiPost('/api/admin/schedule/add', {
            day_of_week: Number(container.querySelector('#adm-sch-day').value),
            subject: container.querySelector('#adm-sch-subj').value,
            time_range: container.querySelector('#adm-sch-time').value,
            room: container.querySelector('#adm-sch-room').value,
            teacher: container.querySelector('#adm-sch-teacher').value,
          });
          openOkConfirm('Schedule Updated', 'Class added to student timetable.', '');
        });
        container.querySelector('#adm-add-mod').addEventListener('click', async () => {
          await apiPost('/api/admin/modules/add', {
            subject: container.querySelector('#adm-mod-subj').value,
            title: container.querySelector('#adm-mod-title').value,
            url: container.querySelector('#adm-mod-url').value,
          });
          openOkConfirm('Module Added', 'Learning material is now visible in Modules.', '');
        });
        container.querySelector('#adm-add-banner').addEventListener('click', async () => {
          const title = (container.querySelector('#adm-banner-title').value || '').trim();
          const subtitle = (container.querySelector('#adm-banner-sub').value || '').trim();
          const urlVal = (container.querySelector('#adm-banner-url').value || '').trim();
          const fileInput = container.querySelector('#adm-banner-file');
          const file = fileInput && fileInput.files && fileInput.files[0];

          const submitBanner = async (imgSrc) => {
            if (!imgSrc) {
              openOkConfirm('Missing Image', 'Please upload an image or paste an image URL first.', '');
              return;
            }
            const resp = await apiPost('/api/admin/banners/add', {
              title,
              subtitle,
              image_data: imgSrc.startsWith('data:') ? imgSrc : '',
              image_url: imgSrc.startsWith('data:') ? '' : imgSrc,
            });
            if (resp && resp.ok) {
              renderFullAdminPanel(container);
              openOkConfirm('Banner Added', resp.supabase ? 'Saved to Supabase and live on the Dashboard.' : 'Saved and live on the Dashboard.', '');
            } else {
              openOkConfirm('Banner Error', (resp && resp.error) || 'Could not save banner.', '');
            }
          };

          if (file) {
            const reader = new FileReader();
            reader.onload = () => submitBanner(String(reader.result));
            reader.readAsDataURL(file);
          } else {
            await submitBanner(urlVal);
          }
        });
        container.querySelectorAll('[data-banner-del]').forEach((b) => b.addEventListener('click', async () => {
          await apiPost('/api/admin/banners/delete', { id: Number(b.getAttribute('data-banner-del')) });
          renderFullAdminPanel(container);
        }));
      }

      // Hook up new subpanels (schedule, modules, exams-abcd, cash-council -> QR scanner)
      document.querySelectorAll('.js-open-subpanel').forEach((el) => {
        const key = el.getAttribute('data-subpanel');
        if (key === 'schedule' || key === 'modules' || key === 'exams-abcd' || key === 'cash-council') {
          const clone = el.cloneNode(true);
          el.replaceWith(clone);
          clone.addEventListener('click', () => {
            if (key === 'schedule') openScheduleTimetable();
            else if (key === 'modules') openModulesSubpanel();
            else if (key === 'exams-abcd') openExamsSubpanel();
            else if (key === 'cash-council') openCashQrScanner();
          });
        }
      });

      const reopenBtn = document.getElementById('reopen-teacher-panel');
      if (reopenBtn) {
        const freshReopen = reopenBtn.cloneNode(true);
        reopenBtn.replaceWith(freshReopen);
        freshReopen.addEventListener('click', activateFullAdminPanel);
      }

      // Initial hydrate from SQLite backend (/api/state)
      fetch('/api/state').then((r) => r.json()).then(applyServerState).catch(() => syncAllStudentViews());
      updateTimeGreeting();

    })();
  </script>
</body>
</html>
"""

replacements = {
    "%%FONTS_CSS%%": fonts_css,
    "%%LOGO_SIGNIN%%": aclc_logo_html("signin"),
    "%%LOGO_HOME%%": aclc_logo_html("home"),
    "%%LOGO_PROFILE%%": aclc_logo_html("nav"),
    "%%BELL_BTN%%": bell_btn,
    "%%GAUGE_SVG%%": gauge_svg,
    "%%QR_SVG%%": qr_svg,
    "%%SHARED_BOTTOM_NAV%%": bottom_nav("home"),
    "%%IMG_LOGIN_HERO%%": b64["images"]["login_hero_hi"],
    "%%IMG_AVATAR%%": b64["images"]["student_avatar"],
    "%%IMG_MIDTERM%%": b64["images"]["midterm_full"],
    "%%IMG_BANNER_HMTM%%": b64["images"]["banner_hm_tm"],
    "%%IMG_BANNER_CRIM%%": b64["images"]["banner_crim"],
    "%%IMG_BANNER_ITCS%%": b64["images"]["banner_it_cs"],
    "%%IMG_LANYARD_STRAP%%": b64["images"]["lanyard_strap"],
    "%%IMG_LANYARD_COLLAR%%": b64["images"]["lanyard_collar_real"],
    "%%IMG_LANYARD_HOOK_CLEAN%%": b64["images"]["lanyard_hook_clean"],
    "%%IMG_ID_FRONT%%": b64["images"]["id_card_front"],
    "%%IMG_GCASH%%": b64["images"]["gcash_logo"],
}

html = template
for token, val in replacements.items():
    assert token in html, f"Missing placeholder {token}"
    html = html.replace(token, val)

out_path = os.path.join(BASE_DIR, "index.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated {out_path} ({len(html):,} bytes)")
