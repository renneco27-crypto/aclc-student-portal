#!/usr/bin/env python3
import json
import math
import os

with open("/home/antigravity/aclc-portal/assets_b64.json") as f:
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
        "Home",
        "screen-home",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5.2 9.5V20h13.6V9.5"/><path d="M9.5 20v-5.8h5V20"/></svg>',
    ),
    (
        "academics",
        "Academics",
        "screen-grades",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M2.2 8.8 12 3.8l9.8 5-9.8 5-9.8-5Z"/><path d="M6.2 11.2v4.8c0 1.7 2.6 3.2 5.8 3.2s5.8-1.5 5.8-3.2v-4.8"/><path d="M21.8 8.8v5.8"/></svg>',
    ),
    (
        "student-id",
        "Student ID",
        "screen-student-id",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5.2" width="18" height="13.6" rx="2.3"/><circle cx="8.7" cy="10.8" r="1.8"/><path d="M6.1 15.4c.5-1.4 1.4-2.1 2.6-2.1s2.1.7 2.6 2.1"/><path d="M13.8 10.2h4.2M13.8 13.6h3.4"/></svg>',
    ),
    (
        "requirements",
        "Requirements",
        "screen-requirements",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="4.2" width="14" height="16.8" rx="2.2"/><path d="M9 4.2a3 3 0 0 1 6 0"/><path d="m9.3 13 2 2 3.6-3.8"/></svg>',
    ),
    (
        "dues",
        "Dues",
        "screen-dues",
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><rect x="3.2" y="5.5" width="17.6" height="13.2" rx="2.3"/><path d="M15.8 12.1h5"/><circle cx="17.2" cy="12.1" r="0.9" fill="currentColor"/></svg>',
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
        f'<nav class="bottom-nav" style="--active-idx: {active_idx};" aria-label="Bottom Navigation">'
        f'<svg class="bottom-nav__arch" viewBox="0 0 120 28" preserveAspectRatio="none" aria-hidden="true">'
        f'<path d="M0,28 C22,28 30,2 60,2 C90,2 98,28 120,28 Z" fill="#ffffff"/>'
        f'</svg>{"".join(btns)}</nav>'
    )


bell_btn = (
    '<button type="button" class="icon-circle-btn js-open-subpanel" data-subpanel="notifications" aria-label="Notifications">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M18 8a6 6 0 1 0-12 0c0 7-3 8.5-3 8.5h18S18 15 18 8"/>'
    '<path d="M13.73 20a2 2 0 0 1-3.46 0"/></svg></button>'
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

    /* Fixed Header at top of each screen */
    .screen-header {
      flex: 0 0 auto;
      z-index: 5;
      background: rgba(246, 249, 253, 0.96);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      padding: 0.72rem clamp(0.88rem, 4.3cqi, 1.08rem) 0.52rem;
    }

    /* Only middle content between header and bottom nav scrolls */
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
      overflow: clip;
    }

    .signin-hero__img {
      inline-size: 100%;
      block-size: 100%;
      object-fit: cover;
      object-position: center top;
    }

    .signin-hero__atmosphere {
      position: absolute;
      inset: 0;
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
      pointer-events: none;
    }
    .signin-hero__slogan-gold { color: #f6c215; }

    .signin-card {
      position: relative;
      flex: 1 0 auto;
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
      background: #ffffff;
      border-start-start-radius: 1.45rem;
      border-start-end-radius: 1.45rem;
      margin-block-start: -0.85rem;
      padding: 0.95rem 1.05rem 1.2rem;
      z-index: 2;
    }

    .signin-accent-bar {
      display: flex;
      inline-size: 56%;
      block-size: 0.24rem;
      border-radius: 999px;
      overflow: clip;
      margin-block-start: -1.06rem;
      margin-block-end: 0.2rem;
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
      background: #eaf2ff;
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
      background: #0c58d3;
      color: #ffffff;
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
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      padding: 0 0 1.45rem;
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
      inline-size: 100%;
      block-size: 556px;
      margin-block-end: 0.2rem;
      touch-action: none;
      cursor: grab;
      user-select: none;
      overflow: hidden;
    }
    .sid-lanyard-rig:active { cursor: grabbing; }

    .sid-ribbon-canvas {
      position: absolute;
      inset: 0;
      inline-size: 100%;
      block-size: 100%;
      pointer-events: none;
      z-index: 4;
    }

    .sid-clasp-img {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 46px;
      block-size: auto;
      transform-origin: 50% 10px;
      pointer-events: none;
      user-select: none;
      will-change: transform;
      z-index: 3;
      filter: drop-shadow(0 3px 5px rgba(10, 26, 62, 0.2));
    }

    .sid-collar-fold {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 36px;
      block-size: 26px;
      border-radius: 3px 3px 5px 5px;
      background: linear-gradient(90deg, #163d82 0%, #225ac0 26%, #2e70da 50%, #225ac0 74%, #163d82 100%);
      box-shadow:
        inset 0 6px 0 -4px rgba(8, 22, 54, 0.55),
        inset 0 8px 0 -6px rgba(180, 212, 255, 0.28),
        inset 0 -3px 4px rgba(8, 22, 54, 0.35),
        0 2px 5px rgba(10, 28, 68, 0.22);
      transform-origin: 50% 58%;
      pointer-events: none;
      will-change: transform;
      z-index: 5;
    }

    .sid-card-tilt-wrap {
      position: absolute;
      inset-block-start: 0;
      inset-inline-start: 0;
      inline-size: 204px;
      transform-origin: 50% 19px;
      perspective: 1000px;
      will-change: transform;
      z-index: 2;
      cursor: pointer;
    }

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
      margin-block-start: auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.42rem;
      text-align: center;
      padding-block-start: 0.45rem;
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

  <header class="preview-toolbar" aria-label="View Mode Switcher">
    <button type="button" class="preview-toolbar__btn is-selected" data-screen="screen-home">Home</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-grades">Academics</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-student-id">Student ID</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-requirements">Requirements</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-dues">Council Dues</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-profile">Profile</button>
    <button type="button" class="preview-toolbar__btn" data-screen="screen-signin">Sign In</button>
    <button type="button" class="preview-toolbar__btn" data-mode="all">All Screens</button>
  </header>

  <main class="screens-stage" id="screens-stage">
    <!-- ========================================================
         SCREEN 1: SIGN IN (Only change: black top bar 24% taller)
         ======================================================== -->
    <section class="phone-screen phone-screen--signin" id="screen-signin" aria-label="Sign in screen">
      <div class="signin-topbar">
        <button type="button" class="signin-burger" id="signin-menu-btn" aria-label="Open campus menu">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
            <path d="M4 7h16M4 12h16M4 17h12"/>
          </svg>
        </button>
        <div class="signin-sem">
          <div class="signin-sem__title">2nd Sem</div>
          <div class="signin-sem__meta">2026–2027<br/>Dec 30, 2026</div>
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
          <div class="signin-black-notch">%%LOGO_SIGNIN%%</div>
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
              <button type="button" class="signin-mini-icon js-open-subpanel" data-subpanel="exams" aria-label="Academic calendar">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                  <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17"/>
                </svg>
              </button>
              <button type="button" class="signin-mini-icon js-open-subpanel" data-subpanel="notifications" aria-label="Campus announcements">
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
      <header class="screen-header">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Mabuhay,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          <div class="topbar-right">
            %%LOGO_HOME%%
            %%BELL_BTN%%
          </div>
        </div>
      </header>

      <div class="screen-scroll">
        <div class="screen-body">
          <h2 class="page-heading">Your Day at<br/>ACLC</h2>
          <p class="page-submeta">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round">
              <circle cx="12" cy="12" r="4.2"/>
              <path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>
            </svg>
            <span>Ormoc City · Wed, Dec 30</span>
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

            <button type="button" class="quick-action js-open-subpanel" data-subpanel="quizzes">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="5" y="4" width="14" height="17" rx="2"/>
                  <path d="M9 4.5h6M9.5 13l2 2 3.5-3.5"/>
                </svg>
              </span>
              <span class="quick-action__label">Quizzes</span>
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

            <button type="button" class="quick-action" data-goto="screen-requirements">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/>
                  <path d="M9 12h6M9 16h6"/>
                </svg>
                <span class="quick-action__badge" id="home-req-badge" aria-label="Missing requirements"></span>
              </span>
              <span class="quick-action__label">Requirements</span>
            </button>

            <button type="button" class="quick-action" data-goto="screen-dues">
              <span class="quick-action__circle">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="5.5" width="18" height="13.5" rx="2.5"/>
                  <path d="M16 12.2h5"/>
                </svg>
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
            <button type="button" class="promo-dot-btn is-active" data-slide="0" aria-label="Slide 1"></button>
            <button type="button" class="promo-dot-btn" data-slide="1" aria-label="Slide 2"></button>
            <button type="button" class="promo-dot-btn" data-slide="2" aria-label="Slide 3"></button>
            <button type="button" class="promo-dot-btn" data-slide="3" aria-label="Slide 4"></button>
          </div>

          <div class="week-strip" id="home-week-strip" aria-label="Current week">
            <button type="button" class="week-day" data-day="Mon, Dec 28"><span class="week-day__dow">M</span><span class="week-day__num">28</span></button>
            <button type="button" class="week-day" data-day="Tue, Dec 29"><span class="week-day__dow">T</span><span class="week-day__num">29</span></button>
            <button type="button" class="week-day is-today" data-day="Wed, Dec 30"><span class="week-day__dow">W</span><span class="week-day__num">30</span></button>
            <button type="button" class="week-day" data-day="Thu, Dec 31"><span class="week-day__dow">T</span><span class="week-day__num">31</span></button>
            <button type="button" class="week-day" data-day="Fri, Jan 1"><span class="week-day__dow">F</span><span class="week-day__num">1</span></button>
            <button type="button" class="week-day" data-day="Sat, Jan 2"><span class="week-day__dow">S</span><span class="week-day__num">2</span></button>
            <button type="button" class="week-day" data-day="Sun, Jan 3"><span class="week-day__dow">S</span><span class="week-day__num">3</span></button>
          </div>

          <div class="dual-mini-cards">
            <button type="button" class="mini-stat-card mini-stat-card--blue js-open-subpanel" data-subpanel="quizzes">
              <span class="mini-stat-card__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="5" y="4" width="14" height="17" rx="2"/>
                  <path d="M9.5 13l2 2 3.5-3.5"/>
                </svg>
              </span>
              <div class="mini-stat-card__body">
                <div class="mini-stat-card__title">Quizzes</div>
                <div class="mini-stat-card__sub" id="home-quizzes-sub">2 to take</div>
              </div>
              <svg class="mini-stat-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
            </button>

            <button type="button" class="mini-stat-card mini-stat-card--peach" data-goto="screen-requirements">
              <span class="mini-stat-card__icon" aria-hidden="true">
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

      %%NAV_HOME%%
    </section>

    <!-- ========================================================
         TAB 2: ACADEMICS / GRADES + SCROLLABLE SUBJECT SCHEDULE
         ======================================================== -->
    <section class="phone-screen" id="screen-grades" aria-label="Grades screen">
      <header class="screen-header">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          %%BELL_BTN%%
        </div>
      </header>

      <div class="screen-scroll">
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

      %%NAV_ACADEMICS%%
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

          <div class="sid-lanyard-rig" id="sid-lanyard-rig" aria-label="Drag to swing lanyard ID, tap card to flip">
            <canvas class="sid-ribbon-canvas" id="sid-ribbon-canvas" aria-hidden="true"></canvas>
            <img class="sid-clasp-img" id="sid-clasp-img" src="%%IMG_LANYARD_HOOK_CLEAN%%" alt="" aria-hidden="true" />
            <div class="sid-collar-fold" id="sid-collar-fold" aria-hidden="true"></div>
            <div class="sid-card-tilt-wrap" id="sid-card-flip" role="button" tabindex="0" aria-label="Student Identification Card — Tap card to flip">
              <div class="sid-card-3d" id="sid-card-3d">
                <div class="sid-card-face sid-card-face--front">
                  <img src="%%IMG_ID_FRONT%%" alt="ACLC College Student Identification Card — Juan Dela Cruz" />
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
            <p class="sid-flip-hint">Drag to swing · Tap card to flip</p>
            <p class="sid-enrolled-status">2nd Sem 2026-2027, Enrolled</p>
            <button type="button" class="sid-qr-outline-btn" id="open-qr-popup">Show QR full screen</button>
          </div>
        </div>
      </div>

      %%NAV_STUDENT_ID%%
    </section>

    <!-- ========================================================
         TAB 4: REQUIREMENTS (Starts 0 of 5, All Missing!)
         ======================================================== -->
    <section class="phone-screen" id="screen-requirements" aria-label="Requirements screen">
      <header class="screen-header">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          %%BELL_BTN%%
        </div>
      </header>

      <div class="screen-scroll">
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

      %%NAV_REQUIREMENTS%%
    </section>

    <!-- ========================================================
         TAB 5: YOUR COUNCIL DUES (Peso entity + Official GCash SVG + 0 Receipts at start)
         ======================================================== -->
    <section class="phone-screen" id="screen-dues" aria-label="Council Dues screen">
      <header class="screen-header">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          %%BELL_BTN%%
        </div>
      </header>

      <div class="screen-scroll">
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

      %%NAV_DUES%%
    </section>

    <!-- ========================================================
         TAB 6: PROFILE (Change photo + Dedicated Settings Panels)
         ======================================================== -->
    <section class="phone-screen" id="screen-profile" aria-label="Profile screen">
      <header class="screen-header">
        <div class="app-topbar">
          %%LOGO_PROFILE%%
          %%BELL_BTN%%
        </div>
      </header>

      <div class="screen-scroll">
        <div class="screen-body">
          <h2 class="page-heading">Your Profile</h2>
          <p class="page-submeta"><span>BSIT · 2nd Year</span></p>

          <div class="profile-hero-card">
            <button type="button" class="profile-avatar-btn js-change-photo" aria-label="Change profile photo">
              <img class="profile-hero-card__avatar" src="%%IMG_AVATAR%%" alt="Juan Dela Cruz" />
            </button>
            <div class="profile-hero-card__info">
              <h3 class="profile-hero-card__name js-student-full">Juan Dela Cruz</h3>
              <p class="profile-hero-card__meta">2024-00123 · BSIT 2nd Year</p>
            </div>
            <div class="profile-hero-actions">
              <button type="button" class="edit-pill-btn" id="edit-profile-btn">Edit</button>
              <button type="button" class="change-photo-btn js-change-photo" id="change-photo-btn">Change photo</button>
            </div>
          </div>

          <input type="file" id="profile-photo-input" accept="image/*" hidden />

          <h3 class="group-label">Student info</h3>

          <div class="list-group-card">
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
          </div>

          <h3 class="group-label">Settings</h3>

          <div class="list-group-card">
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

      %%NAV_PROFILE%%
    </section>
  </main>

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
          <span class="vpopup-pill-badge"><span id="vpopup-chip">LIVE</span> Portal</span>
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
          { title: 'Midterm Permit Cleared', time: '2h ago', detail: 'You are cleared to take the January 18 Midterm Examinations.' },
          { title: `January Council Dues (${PESO}50.00)`, time: '1d ago', detail: 'Pay via GCash demo or present cash pass to your BSIT Council officer.' },
          { title: 'Requirements Needed', time: '2d ago', detail: 'Submit your enrollment requirements in the Requirements tab.' }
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
        'screen-grades': 1,
        'screen-student-id': 2,
        'screen-requirements': 3,
        'screen-dues': 4,
        'screen-profile': 5
      };

      /* ==========================================================
         POP-UP, OK CONFIRMATION & SUB-PANEL CONTROLLERS
         ========================================================== */
      const vpopupBackdrop = document.getElementById('vpopup-backdrop');
      const vpopupTitle = document.getElementById('vpopup-title');
      const vpopupChip = document.getElementById('vpopup-chip');
      const vpopupBody = document.getElementById('vpopup-body');
      const subpanelOverlay = document.getElementById('subpanel-overlay');
      const subpanelTitle = document.getElementById('subpanel-title');
      const subpanelTag = document.getElementById('subpanel-tag');
      const subpanelContent = document.getElementById('subpanel-content');

      function openPopup(title, chipText, htmlContent, onMount) {
        vpopupTitle.textContent = title;
        vpopupChip.textContent = chipText || 'LIVE';
        vpopupBody.innerHTML = htmlContent;
        vpopupBackdrop.classList.add('is-open');
        if (typeof onMount === 'function') onMount(vpopupBody);
      }

      function openOkConfirm(title, message, badgeText) {
        openPopup(title, badgeText || 'INFO', `
          <div class="bento-tile bento-tile--sky" style="cursor:default;">
            <div class="bento-tile__title">${title}</div>
            <div class="bento-tile__sub" style="font-size:0.74rem;opacity:0.92;line-height:1.4;">${message}</div>
          </div>
          <button type="button" class="bento-action-btn bento-action-btn--blue" id="ok-confirm-dismiss">OK</button>
        `, (root) => {
          root.querySelector('#ok-confirm-dismiss').addEventListener('click', closePopup);
        });
      }

      function closePopup() { vpopupBackdrop.classList.remove('is-open'); }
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

      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') { closePopup(); closeSubpanel(); }
      });

      /* ==========================================================
         6-BUTTON NAVIGATION & VIEW SWITCHING
         ========================================================== */
      function syncNavHighlight(navEl, activeIdx) {
        navEl.style.setProperty('--active-idx', String(activeIdx));
        navEl.querySelectorAll('.bottom-nav__item').forEach((item, idx) => {
          const active = idx === activeIdx;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-current', active ? 'page' : 'false');
        });
      }

      function showScreen(screenId) {
        document.body.setAttribute('data-view-mode', 'single');
        screens.forEach((s) => {
          const match = s.id === screenId;
          s.classList.toggle('is-current', match);
          if (match && screenId in SCREEN_TO_TAB) {
            const nav = s.querySelector('.bottom-nav');
            if (nav) syncNavHighlight(nav, SCREEN_TO_TAB[screenId]);
          }
        });
        toolbarBtns.forEach((b) => {
          b.classList.toggle('is-selected', b.getAttribute('data-screen') === screenId);
        });
        if (screenId === 'screen-student-id' && typeof window.__aclcLanyardSync === 'function') {
          window.__aclcLanyardSync(true);
        }
      }

      function showAll() {
        document.body.setAttribute('data-view-mode', 'all');
        toolbarBtns.forEach((b) => {
          b.classList.toggle('is-selected', b.getAttribute('data-mode') === 'all');
        });
        if (typeof window.__aclcLanyardSync === 'function') {
          window.__aclcLanyardSync(false);
        }
      }

      if (params.get('audit') === '1') document.body.classList.add('is-clean-audit');
      if (params.get('mode') === 'all') showAll();
      else showScreen(params.get('screen') || 'screen-home');

      toolbarBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
          if (btn.getAttribute('data-mode') === 'all') showAll();
          else showScreen(btn.getAttribute('data-screen'));
        });
      });

      document.querySelectorAll('.bottom-nav__item').forEach((btn) => {
        btn.addEventListener('click', (e) => {
          e.stopPropagation();
          const idx = Number(btn.getAttribute('data-nav-idx'));
          const target = btn.getAttribute('data-goto');
          const parentNav = btn.closest('.bottom-nav');
          if (parentNav) syncNavHighlight(parentNav, idx);
          if (document.body.getAttribute('data-view-mode') === 'single') {
            showScreen(target);
          } else {
            const targetScreen = document.getElementById(target);
            if (targetScreen) targetScreen.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
          }
        });
      });

      document.querySelectorAll('[data-goto]:not(.bottom-nav__item)').forEach((el) => {
        el.addEventListener('click', () => showScreen(el.getAttribute('data-goto')));
      });

      /* ==========================================================
         HOME: 4-SLIDE SWIPEABLE CAROUSEL + DYNAMIC ARROW BUTTON
         ========================================================== */
      const promoTrack = document.getElementById('promo-carousel-track');
      const promoArrowBtn = document.getElementById('promo-arrow-btn');
      const promoDotBtns = Array.from(document.querySelectorAll('#promo-dots .promo-dot-btn'));
      const TOTAL_SLIDES = 4;
      let currentSlide = 0;

      function updateCarouselUI(idx) {
        currentSlide = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        promoDotBtns.forEach((d, i) => d.classList.toggle('is-active', i === currentSlide));
        const isLast = currentSlide === TOTAL_SLIDES - 1;
        promoArrowBtn.classList.toggle('is-on-left', isLast);
        promoArrowBtn.setAttribute('aria-label', isLast ? 'Back to first slide' : 'Next slide');
      }

      function goToSlide(idx) {
        const target = Math.max(0, Math.min(TOTAL_SLIDES - 1, idx));
        promoTrack.scrollTo({ left: target * promoTrack.clientWidth, behavior: 'smooth' });
        updateCarouselUI(target);
      }

      let promoScrollTimer = null;
      promoTrack.addEventListener('scroll', () => {
        clearTimeout(promoScrollTimer);
        promoScrollTimer = setTimeout(() => {
          if (promoTrack.clientWidth > 0) {
            updateCarouselUI(Math.round(promoTrack.scrollLeft / promoTrack.clientWidth));
          }
        }, 40);
      });

      promoArrowBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (currentSlide === TOTAL_SLIDES - 1) goToSlide(0);
        else goToSlide(currentSlide + 1);
      });

      promoDotBtns.forEach((dot) => {
        dot.addEventListener('click', () => goToSlide(Number(dot.getAttribute('data-slide'))));
      });

      // Mouse drag-to-swipe + 10px tap guard on slides
      let pDown = false, pStartX = 0, pStartScroll = 0, pMoved = 0;
      promoTrack.addEventListener('pointerdown', (e) => {
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        pDown = true; pStartX = e.clientX; pStartScroll = promoTrack.scrollLeft; pMoved = 0;
      });
      window.addEventListener('pointermove', (e) => {
        if (!pDown) return;
        const dx = e.clientX - pStartX;
        pMoved = Math.max(pMoved, Math.abs(dx));
        if (Math.abs(dx) > 4) promoTrack.scrollLeft = pStartScroll - dx;
      });
      window.addEventListener('pointerup', () => {
        if (!pDown) return;
        pDown = false;
        if (pMoved > 10 && promoTrack.clientWidth > 0) {
          goToSlide(Math.round(promoTrack.scrollLeft / promoTrack.clientWidth));
        }
      });

      const SLIDE_META = [
        null,
        { title: 'BS Hospitality & Tourism', msg: 'Enrollment is open for A.Y. 2026-2027. Visit the Admissions Office at ACLC Ormoc Campus to reserve your slot.' },
        { title: 'BS Criminology (New Course)', msg: 'Applications for our new BS Criminology program for A.Y. 2026-2027 are now open. Tap OK to close.' },
        { title: 'BSIT & BS Computer Science', msg: 'Now enrolling for A.Y. 2026-2027. Visit Room 102 or the Admissions Desk for transferee and freshman details.' }
      ];
      promoTrack.querySelectorAll('.promo-slide').forEach((slide) => {
        slide.addEventListener('click', () => {
          if (pMoved > 10) return;
          const idx = Number(slide.getAttribute('data-slide-idx'));
          if (idx === 0) launchSubpanelByKey('exams');
          else openOkConfirm(SLIDE_META[idx].title, SLIDE_META[idx].msg, 'ENROLL');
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
          openPopup(item.subject, `GRADE ${item.score}`, `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">${item.score}</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">${item.subject}</div>
                <div class="bento-dark-strip__sub">2nd Sem 2026–2027 · Standing: Passed</div>
              </div>
              <span class="bento-dark-strip__tag">TOP</span>
            </div>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="bar-ok-btn">OK</button>
          `, (root) => root.querySelector('#bar-ok-btn').addEventListener('click', closePopup));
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
         STUDENT ID: 2-PLY VERLET/PBD + WEBGL 3D WOVEN RIBBON
         (Inspired by xu-yaoting/hanging-pass — smooth fabric drape,
         zero cardboard folding, clip locked in punch hole)
         ========================================================== */
      function paintAclcRibbonTexture() {
        const c = document.createElement('canvas');
        c.width = 1024;
        c.height = 128; // power-of-2 for WebGL1 mipmaps
        const ctx = c.getContext('2d');
        const W = c.width, H = c.height;

        // Royal blue webbing cross-width roundness gradient
        const grad = ctx.createLinearGradient(0, 0, 0, H);
        grad.addColorStop(0.0, '#173e85');
        grad.addColorStop(0.24, '#2157b5');
        grad.addColorStop(0.5, '#2e70da');
        grad.addColorStop(0.76, '#2157b5');
        grad.addColorStop(1.0, '#173e85');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);

        // Fine diagonal nylon twill weave
        ctx.save();
        ctx.lineWidth = 2;
        ctx.strokeStyle = 'rgba(255,255,255,0.06)';
        for (let x = -H; x < W + H; x += 6) {
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + H, H); ctx.stroke();
        }
        ctx.strokeStyle = 'rgba(8,22,58,0.07)';
        for (let x = -H + 3; x < W + H; x += 6) {
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + H, H); ctx.stroke();
        }
        ctx.restore();

        // Woven selvage stitch lines along both borders
        ctx.strokeStyle = 'rgba(220,236,255,0.22)';
        ctx.lineWidth = 2.5;
        ctx.setLineDash([8, 4]);
        ctx.beginPath(); ctx.moveTo(0, 5.5); ctx.lineTo(W, 5.5); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, H - 5.5); ctx.lineTo(W, H - 5.5); ctx.stroke();
        ctx.setLineDash([]);

        // Repeating crisp ACLC lettering along u-axis; reserve last 12% near collar solid blue
        ctx.save();
        ctx.fillStyle = '#e4efff';
        ctx.font = '800 54px "Plus Jakarta Sans", sans-serif';
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        const printLimit = W * 0.88;
        const word = 'ACLC';
        const step = 235;
        for (let x = 36; x + 150 < printLimit; x += step) {
          ctx.save();
          ctx.translate(x + 80, H / 2 + 2);
          ctx.fillText(word, -80, 0);
          ctx.restore();
        }
        ctx.restore();

        // Subtle collar crimp stitching highlight near clip end
        ctx.strokeStyle = 'rgba(8,22,58,0.28)';
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(W * 0.90, 8); ctx.lineTo(W * 0.90, H - 8); ctx.stroke();
        return c;
      }

      class RibbonWebGLRenderer {
        constructor(canvas) {
          this.canvas = canvas;
          this.segments = 64;
          this.w = 390;
          this.h = 556;
          this.dpr = 1;
          this.texCanvas = paintAclcRibbonTexture();
          this.gl = null;
          this.ctx2d = null;
          this.ok = false;

          try {
            const gl = canvas.getContext('webgl', { alpha: true, antialias: true, preserveDrawingBuffer: true });
            if (gl) {
              this.initGL(gl);
            }
          } catch (_) {}

          if (!this.ok) {
            this.ctx2d = canvas.getContext('2d');
          }
        }

        initGL(gl) {
          const vsSrc = `
            attribute vec3 a_pos;
            attribute vec2 a_uv;
            attribute float a_shade;
            uniform vec2 u_res;
            varying vec2 v_uv;
            varying float v_shade;
            void main() {
              vec2 clip = (a_pos.xy / u_res) * 2.0 - 1.0;
              float cz = -a_pos.z / 160.0;
              gl_Position = vec4(clip.x, -clip.y, cz, 1.0);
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
              vec4 t = texture2D(u_tex, v_uv);
              float side = gl_FrontFacing ? 1.0 : 0.76;
              gl_FragColor = vec4(t.rgb * v_shade * side, t.a);
            }
          `;
          const compile = (type, src) => {
            const s = gl.createShader(type);
            gl.shaderSource(s, src);
            gl.compileShader(s);
            if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || 'shader err');
            return s;
          };
          const prog = gl.createProgram();
          gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
          gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
          gl.linkProgram(prog);
          if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog) || 'link err');

          gl.useProgram(prog);
          this.gl = gl;
          this.prog = prog;
          this.locPos = gl.getAttribLocation(prog, 'a_pos');
          this.locUv = gl.getAttribLocation(prog, 'a_uv');
          this.locShade = gl.getAttribLocation(prog, 'a_shade');
          this.locRes = gl.getUniformLocation(prog, 'u_res');
          this.locTex = gl.getUniformLocation(prog, 'u_tex');

          this.posBuf = gl.createBuffer();
          this.uvBuf = gl.createBuffer();
          this.shadeBuf = gl.createBuffer();

          const vCount = (this.segments + 1) * 2;
          this.posArr = new Float32Array(vCount * 3);
          this.uvArr = new Float32Array(vCount * 2);
          this.shadeArr = new Float32Array(vCount);

          this.tex = gl.createTexture();
          gl.bindTexture(gl.TEXTURE_2D, this.tex);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.texCanvas);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
          gl.generateMipmap(gl.TEXTURE_2D);

          gl.enable(gl.DEPTH_TEST);
          gl.depthFunc(gl.LEQUAL);
          gl.enable(gl.BLEND);
          gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
          gl.clearColor(0, 0, 0, 0);
          this.ok = true;
        }

        resize(w, h) {
          this.w = Math.max(1, w);
          this.h = Math.max(1, h);
          this.dpr = Math.min(2, window.devicePixelRatio || 1);
          this.canvas.width = Math.round(this.w * this.dpr);
          this.canvas.height = Math.round(this.h * this.dpr);
          if (this.ok) {
            this.gl.viewport(0, 0, this.canvas.width, this.canvas.height);
          }
        }

        // Centripetal Catmull-Rom spline resampling into uniform smooth arc samples
        sampleSpline(pts) {
          const n = pts.length;
          if (n < 2) return pts.slice();
          const dense = [];
          const sub = 6;
          const catmull = (p0, p1, p2, p3, t) => {
            const t2 = t * t, t3 = t2 * t;
            return {
              x: 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3),
              y: 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3),
            };
          };
          for (let i = 0; i < n - 1; i++) {
            const p0 = pts[Math.max(0, i - 1)];
            const p1 = pts[i];
            const p2 = pts[i + 1];
            const p3 = pts[Math.min(n - 1, i + 2)];
            for (let k = 0; k < sub; k++) dense.push(catmull(p0, p1, p2, p3, k / sub));
          }
          dense.push({ x: pts[n - 1].x, y: pts[n - 1].y });

          // Uniform arc-length re-parameterization
          const arc = [0];
          for (let i = 1; i < dense.length; i++) {
            arc.push(arc[i - 1] + Math.hypot(dense[i].x - dense[i - 1].x, dense[i].y - dense[i - 1].y));
          }
          const total = arc[arc.length - 1] || 1;
          const out = [];
          let j = 1;
          for (let i = 0; i <= this.segments; i++) {
            const target = (total * i) / this.segments;
            while (j < arc.length - 1 && arc[j] < target) j++;
            const seg = (arc[j] - arc[j - 1]) || 1;
            const k = (target - arc[j - 1]) / seg;
            out.push({
              x: dense[j - 1].x + (dense[j].x - dense[j - 1].x) * k,
              y: dense[j - 1].y + (dense[j].y - dense[j - 1].y) * k,
            });
          }
          return out;
        }

        drawStrand(pts, halfW, zTop, zBot, shadeBase, twistPeak, dynTwist, uvOffset) {
          const samples = this.sampleSpline(pts);
          const count = samples.length;
          for (let i = 0; i < count; i++) {
            const prev = samples[Math.max(0, i - 1)];
            const next = samples[Math.min(count - 1, i + 1)];
            const dx = next.x - prev.x;
            const dy = next.y - prev.y;
            const len = Math.hypot(dx, dy) || 1;
            const tx = dx / len, ty = dy / len;
            const nx = -ty, ny = tx;

            const u = i / (count - 1);
            const smoothU = u * u * (3 - 2 * u);
            const theta = twistPeak * smoothU + dynTwist * Math.sin(Math.PI * u);
            const cosT = Math.cos(theta);
            const sinT = Math.sin(theta);

            const wx = nx * halfW * cosT;
            const wy = ny * halfW * cosT;
            const wz = halfW * sinT;
            const zc = zTop + (zBot - zTop) * u;
            const shade = shadeBase * (0.84 + 0.16 * Math.abs(cosT));
            const texU = Math.max(0, Math.min(0.999, uvOffset + u * (1 - uvOffset)));

            const pIdx = i * 6;
            this.posArr[pIdx + 0] = samples[i].x - wx;
            this.posArr[pIdx + 1] = samples[i].y - wy;
            this.posArr[pIdx + 2] = zc - wz;
            this.posArr[pIdx + 3] = samples[i].x + wx;
            this.posArr[pIdx + 4] = samples[i].y + wy;
            this.posArr[pIdx + 5] = zc + wz;

            const uIdx = i * 4;
            this.uvArr[uIdx + 0] = texU;
            this.uvArr[uIdx + 1] = 0;
            this.uvArr[uIdx + 2] = texU;
            this.uvArr[uIdx + 3] = 1;

            this.shadeArr[i * 2 + 0] = shade;
            this.shadeArr[i * 2 + 1] = shade;
          }

          if (this.ok) {
            const gl = this.gl;
            gl.bindBuffer(gl.ARRAY_BUFFER, this.posBuf);
            gl.bufferData(gl.ARRAY_BUFFER, this.posArr, gl.DYNAMIC_DRAW);
            gl.enableVertexAttribArray(this.locPos);
            gl.vertexAttribPointer(this.locPos, 3, gl.FLOAT, false, 0, 0);

            gl.bindBuffer(gl.ARRAY_BUFFER, this.uvBuf);
            gl.bufferData(gl.ARRAY_BUFFER, this.uvArr, gl.DYNAMIC_DRAW);
            gl.enableVertexAttribArray(this.locUv);
            gl.vertexAttribPointer(this.locUv, 2, gl.FLOAT, false, 0, 0);

            gl.bindBuffer(gl.ARRAY_BUFFER, this.shadeBuf);
            gl.bufferData(gl.ARRAY_BUFFER, this.shadeArr, gl.DYNAMIC_DRAW);
            gl.enableVertexAttribArray(this.locShade);
            gl.vertexAttribPointer(this.locShade, 1, gl.FLOAT, false, 0, 0);

            gl.drawArrays(gl.TRIANGLE_STRIP, 0, count * 2);
          } else if (this.ctx2d) {
            const ctx = this.ctx2d;
            ctx.save();
            ctx.scale(this.dpr, this.dpr);
            ctx.lineCap = 'butt';
            ctx.lineJoin = 'round';
            const midCos = Math.max(0.28, Math.abs(Math.cos(twistPeak * 0.5 + dynTwist * 0.5)));
            ctx.strokeStyle = shadeBase < 0.95 ? '#1b4799' : '#245dc4';
            ctx.lineWidth = halfW * 2 * midCos;
            ctx.beginPath();
            ctx.moveTo(samples[0].x, samples[0].y);
            for (let i = 1; i < count - 1; i++) {
              const mx = (samples[i].x + samples[i + 1].x) * 0.5;
              const my = (samples[i].y + samples[i + 1].y) * 0.5;
              ctx.quadraticCurveTo(samples[i].x, samples[i].y, mx, my);
            }
            ctx.lineTo(samples[count - 1].x, samples[count - 1].y);
            ctx.stroke();
            ctx.restore();
          }
        }

        render(leftPts, rightPts, twistPeak, dynTwist) {
          if (this.ok) {
            const gl = this.gl;
            gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
            gl.useProgram(this.prog);
            gl.uniform2f(this.locRes, this.w, this.h);
            gl.activeTexture(gl.TEXTURE0);
            gl.bindTexture(gl.TEXTURE_2D, this.tex);
            gl.uniform1i(this.locTex, 0);
          } else if (this.ctx2d) {
            this.ctx2d.clearRect(0, 0, this.canvas.width, this.canvas.height);
          }
          // Left strand behind, right strand in front (matches real ACLC V-cross lanyard)
          this.drawStrand(leftPts, 13.5, -12, -2, 0.88, twistPeak, dynTwist * 0.85, 0.08);
          this.drawStrand(rightPts, 13.5, 12, 2, 1.0, twistPeak, dynTwist, 0.0);
        }
      }

      class LanyardRibbonSim {
        constructor(rigEl) {
          this.rigEl = rigEl;
          this.canvas = document.getElementById('sid-ribbon-canvas');
          this.claspEl = document.getElementById('sid-clasp-img');
          this.collarEl = document.getElementById('sid-collar-fold');
          this.cardWrap = document.getElementById('sid-card-flip');
          this.card3d = document.getElementById('sid-card-3d');
          this.renderer = new RibbonWebGLRenderer(this.canvas);

          this.N = 20;
          this.cardW = 204;
          this.cardH = 340;
          this.holeOffset = 19;
          this.dRingOriginY = 10;
          this.CLASP_LEN = 72; // exact measured hook throat distance from D-ring bar at 46px width
          this.HOLE_TO_COM = this.cardH / 2 - this.holeOffset; // 151px

          this.rigW = 390;
          this.rigH = 556;
          this.pinX = 213;
          this.pinY = -18;
          this.baseRopeLen = 168;
          this.ropeLen = 168;
          this.ropeVel = 0;

          this.leftPts = [];
          this.rightPts = [];
          this.clipPt = { x: 0, y: 0, ox: 0, oy: 0, pinned: false, w: 0.42 };
          this.holePt = { x: 0, y: 0, ox: 0, oy: 0, pinned: false, w: 0.55 };
          this.comPt = { x: 0, y: 0, ox: 0, oy: 0, pinned: false, w: 1.0 };

          this.drag = { active: false, x: 0, y: 0, vx: 0, vy: 0, offX: 0, offY: 0, startX: 0, startY: 0, moved: 0, onCard: false };
          this.bowSign = 1;
          this.flipAngle = 0;
          this.flipVel = 0;
          this.flipTarget = 0;
          this.acc = 0;
          this.lastTime = 0;
          this.fixedDt = 1 / 120;
          this.maxSubSteps = 6;
          this.iterations = 24;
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
          const h = this.rigEl.clientHeight || 556;
          if (w < 40 || h < 40) return;

          const sizeChanged = !this.measuredOnce || Math.abs(w - this.rigW) > 2 || Math.abs(h - this.rigH) > 2;
          this.rigW = w;
          this.rigH = h;
          this.pinX = Math.round(this.rigW * 0.545);
          this.pinY = -18;
          this.baseRopeLen = Math.max(150, 222 - this.CLASP_LEN - this.pinY);
          this.renderer.resize(this.rigW, this.rigH);

          if (sizeChanged) {
            this.ropeLen = this.baseRopeLen;
            this.ropeVel = 0;
            this.leftPts = [];
            this.rightPts = [];
            const seg = this.baseRopeLen / (this.N - 1);
            this.clipPt = { x: this.pinX, y: this.pinY + this.baseRopeLen, ox: this.pinX, oy: this.pinY + this.baseRopeLen, pinned: false, w: 0.42 };
            for (let i = 0; i < this.N - 1; i++) {
              const t = i / (this.N - 1);
              const spread = 20 * Math.pow(1 - t, 1.15);
              const py = this.pinY + i * seg;
              this.leftPts.push({ x: this.pinX - spread, y: py, ox: this.pinX - spread, oy: py, pinned: i === 0, w: 0.12 });
              this.rightPts.push({ x: this.pinX + spread, y: py, ox: this.pinX + spread, oy: py, pinned: i === 0, w: 0.12 });
            }
            // SHARED tail point: both strands weld permanently into D-ring!
            this.leftPts.push(this.clipPt);
            this.rightPts.push(this.clipPt);

            const hy = this.clipPt.y + this.CLASP_LEN;
            const cy = hy + this.HOLE_TO_COM;
            this.holePt = { x: this.pinX, y: hy, ox: this.pinX, oy: hy, pinned: false, w: 0.55 };
            this.comPt = { x: this.pinX, y: cy, ox: this.pinX, oy: cy, pinned: false, w: 1.0 };
            this.measuredOnce = true;
          }

          if (withEntranceSwing) {
            // Subtle lively entrance flick
            this.clipPt.ox = this.clipPt.x - 1.1;
            this.holePt.ox = this.holePt.x - 1.6;
            this.comPt.ox = this.comPt.x - 2.4;
            this.ropeVel = 45;
          }
          this.render();
        }

        constrain(a, b, len, strength) {
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const dist = Math.hypot(dx, dy) || 1e-4;
          const diff = ((len - dist) / dist) * strength;
          const mx = dx * diff;
          const my = dy * diff;
          const wa = a.pinned ? 0 : a.w;
          const wb = b.pinned ? 0 : b.w;
          const tot = wa + wb;
          if (tot <= 0) return;
          a.x -= mx * (wa / tot);
          a.y -= my * (wa / tot);
          b.x += mx * (wb / tot);
          b.y += my * (wb / tot);
        }

        clampTarget(tx, ty) {
          const minX = this.cardW * 0.52;
          const maxX = this.rigW - this.cardW * 0.52;
          const minY = 245;
          const maxY = this.rigH - this.cardH * 0.25;
          let x = Math.max(minX, Math.min(maxX, tx));
          let y = Math.max(minY, Math.min(maxY, ty));
          const maxReach = this.baseRopeLen * 1.18 + this.CLASP_LEN + this.HOLE_TO_COM;
          const dx = x - this.pinX;
          const dy = y - this.pinY;
          const d = Math.hypot(dx, dy) || 1;
          if (d > maxReach) {
            x = this.pinX + (dx / d) * maxReach;
            y = this.pinY + (dy / d) * maxReach;
          }
          return { x, y };
        }

        bindEvents() {
          this.rigEl.addEventListener('pointerdown', (e) => {
            if (!this.measuredOnce) this.measure(false);
            const r = this.rigEl.getBoundingClientRect();
            const px = e.clientX - r.left;
            const py = e.clientY - r.top;
            this.drag.active = true;
            this.drag.startX = e.clientX;
            this.drag.startY = e.clientY;
            this.drag.moved = 0;
            this.drag.offX = px - this.comPt.x;
            this.drag.offY = py - this.comPt.y;
            this.drag.x = this.comPt.x;
            this.drag.y = this.comPt.y;
            this.drag.vx = 0;
            this.drag.vy = 0;
            this.drag.onCard = !!(e.target && e.target.closest && e.target.closest('#sid-card-flip'));
            this.drag.lastMove = performance.now();
            try { this.rigEl.setPointerCapture(e.pointerId); } catch (_) {}
          });

          this.rigEl.addEventListener('pointermove', (e) => {
            if (!this.drag.active) return;
            this.drag.moved = Math.max(this.drag.moved, Math.hypot(e.clientX - this.drag.startX, e.clientY - this.drag.startY));
            const r = this.rigEl.getBoundingClientRect();
            const now = performance.now();
            const dt = Math.max(0.004, Math.min(0.05, (now - this.drag.lastMove) / 1000));
            this.drag.lastMove = now;
            const clamped = this.clampTarget((e.clientX - r.left) - this.drag.offX, (e.clientY - r.top) - this.drag.offY);
            const vx = Math.max(-900, Math.min(900, (clamped.x - this.drag.x) / dt));
            const vy = Math.max(-900, Math.min(900, (clamped.y - this.drag.y) / dt));
            this.drag.vx = this.drag.vx * 0.4 + vx * 0.6;
            this.drag.vy = this.drag.vy * 0.4 + vy * 0.6;
            this.drag.x = clamped.x;
            this.drag.y = clamped.y;
            if (Math.abs(clamped.x - this.pinX) > 6) {
              this.bowSign = clamped.x >= this.pinX ? 1 : -1;
            }
          });

          const end = (e) => {
            if (!this.drag.active) return;
            const wasCardTap = e && e.type === 'pointerup' && this.drag.onCard && this.drag.moved <= 8;
            this.drag.active = false;
            this.drag.onCard = false;
            // Clear accumulated constraint velocity on rope & hardware before imparting clean throw
            for (let i = 1; i < this.N - 1; i++) {
              this.leftPts[i].ox = this.leftPts[i].x; this.leftPts[i].oy = this.leftPts[i].y;
              this.rightPts[i].ox = this.rightPts[i].x; this.rightPts[i].oy = this.rightPts[i].y;
            }
            this.clipPt.ox = this.clipPt.x; this.clipPt.oy = this.clipPt.y;
            this.holePt.ox = this.holePt.x; this.holePt.oy = this.holePt.y;
            if (wasCardTap) {
              this.comPt.ox = this.comPt.x; this.comPt.oy = this.comPt.y;
              this.toggleFlip();
            } else {
              // Impart bounded smooth throw velocity from pointer drag
              const tvx = Math.max(-6, Math.min(6, this.drag.vx * this.fixedDt * 0.65));
              const tvy = Math.max(-6, Math.min(6, this.drag.vy * this.fixedDt * 0.65));
              this.comPt.ox = this.comPt.x - tvx;
              this.comPt.oy = this.comPt.y - tvy;
            }
          };
          this.rigEl.addEventListener('pointerup', end);
          this.rigEl.addEventListener('pointercancel', end);

          if (this.cardWrap) {
            this.cardWrap.addEventListener('keydown', (e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.toggleFlip();
              }
            });
          }
        }

        toggleFlip() {
          this.flipTarget = this.flipTarget === 0 ? 180 : 0;
          if (this.cardWrap) {
            this.cardWrap.classList.toggle('is-flipped', this.flipTarget === 180);
          }
        }

        stepPhysics(dt) {
          const damping = Math.pow(0.985, dt * 60);
          const g = 2600 * dt * dt;

          // Elastic rope spring (stretches up to 1.18x during drag, bounces back on release)
          if (this.drag.active) {
            const desiredDist = Math.hypot(this.drag.x - this.pinX, this.drag.y - this.pinY) - (this.CLASP_LEN + this.HOLE_TO_COM);
            const targetLen = Math.max(this.baseRopeLen, Math.min(this.baseRopeLen * 1.18, desiredDist));
            this.ropeLen += (targetLen - this.ropeLen) * 0.25;
            this.ropeVel = 0;
          } else {
            const springF = (this.baseRopeLen - this.ropeLen) * 165 - this.ropeVel * 11;
            this.ropeVel += springF * dt;
            this.ropeLen = Math.max(this.baseRopeLen * 0.92, Math.min(this.baseRopeLen * 1.18, this.ropeLen + this.ropeVel * dt));
          }

          // Smooth upward fabric bow slack ratio (activates smoothly as clip rises toward pin)
          const distPinToClip = Math.hypot(this.clipPt.x - this.pinX, this.clipPt.y - this.pinY);
          const slackRatio = Math.max(0, Math.min(1, (this.ropeLen * 0.99 - distPinToClip) / (this.ropeLen * 0.36)));

          // Verlet integrate both strands + shared clip + hole + card COM (velocity clamped for stability)
          const maxV = 12;
          const integrateNode = (p, tNorm, isInterior) => {
            if (p.pinned) return;
            const vx = Math.max(-maxV, Math.min(maxV, (p.x - p.ox) * damping));
            const vy = Math.max(-maxV, Math.min(maxV, (p.y - p.oy) * damping));
            p.ox = p.x;
            p.oy = p.y;
            let fx = 0;
            if (isInterior && slackRatio > 0.04 && this.drag.active) {
              // Silky sideways ribbon drape when lifted upward (never buckles into cardboard!)
              fx = this.bowSign * slackRatio * 2400 * Math.sin(Math.PI * tNorm) * dt * dt;
            }
            if (!this.drag.active) {
              fx += (this.pinX - p.x) * (isInterior ? 18 : 14) * dt * dt;
            }
            p.x += vx + fx;
            p.y += vy + g;
          };

          for (let i = 1; i < this.N - 1; i++) {
            const t = i / (this.N - 1);
            integrateNode(this.leftPts[i], t, true);
            integrateNode(this.rightPts[i], t, true);
          }
          integrateNode(this.clipPt, 1, false);
          integrateNode(this.holePt, 1, false);
          integrateNode(this.comPt, 1, false);

          // Flip spring in lockstep with 3D ribbon twist
          const flipForce = (this.flipTarget - this.flipAngle) * 95 - this.flipVel * 13;
          this.flipVel += flipForce * dt;
          this.flipAngle += this.flipVel * dt;
          if (Math.abs(this.flipTarget - this.flipAngle) < 0.08 && Math.abs(this.flipVel) < 0.4) {
            this.flipAngle = this.flipTarget;
            this.flipVel = 0;
          }

          // PBD constraint relaxation (24 iterations)
          const segLen = this.ropeLen / (this.N - 1);
          const lPinX = this.pinX - 20;
          const rPinX = this.pinX + 20;

          for (let iter = 0; iter < this.iterations; iter++) {
            if (this.drag.active) {
              this.comPt.x = this.drag.x;
              this.comPt.y = this.drag.y;
              this.comPt.ox = this.comPt.x;
              this.comPt.oy = this.comPt.y;
              this.comPt.pinned = true;
            } else {
              this.comPt.pinned = false;
            }

            // Distance constraints along both strands
            for (let i = 0; i < this.N - 1; i++) {
              this.constrain(this.leftPts[i], this.leftPts[i + 1], segLen, 1.0);
              this.constrain(this.rightPts[i], this.rightPts[i + 1], segLen, 1.0);
            }

            // 1st-order & 2nd-order bend stiffness (silky smooth arc, zero sharp kinks)
            for (let i = 1; i < this.N - 1; i++) {
              this.constrain(this.leftPts[i - 1], this.leftPts[i + 1], segLen * 2, 0.48);
              this.constrain(this.rightPts[i - 1], this.rightPts[i + 1], segLen * 2, 0.48);
            }
            for (let i = 2; i < this.N - 2; i++) {
              this.constrain(this.leftPts[i - 2], this.leftPts[i + 2], segLen * 4, 0.22);
              this.constrain(this.rightPts[i - 2], this.rightPts[i + 2], segLen * 4, 0.22);
            }

            // Cohesive V-spread cross-tie between left and right webbing legs
            for (let i = 1; i < this.N - 1; i++) {
              const t = i / (this.N - 1);
              const spread = 40 * Math.pow(1 - t, 1.15);
              this.constrain(this.leftPts[i], this.rightPts[i], spread, 0.28);
            }

            // Permanently anchor top pins flush above viewport edge
            this.leftPts[0].x = lPinX; this.leftPts[0].y = this.pinY;
            this.rightPts[0].x = rPinX; this.rightPts[0].y = this.pinY;

            // Keep hole -> com distance rigid (pushes holePt directly when dragging comPt!)
            this.constrain(this.holePt, this.comPt, this.HOLE_TO_COM, 1.0);

            // Clamp clasp angle (±48°) and keep clip -> hole rigid
            const claspAng = Math.atan2(this.holePt.x - this.clipPt.x, this.holePt.y - this.clipPt.y);
            const maxClaspAng = 48 * Math.PI / 180;
            const safeClasp = Math.max(-maxClaspAng, Math.min(maxClaspAng, claspAng));
            if (Math.abs(claspAng - safeClasp) > 1e-4) {
              this.clipPt.x = this.holePt.x - Math.sin(safeClasp) * this.CLASP_LEN;
              this.clipPt.y = this.holePt.y - Math.cos(safeClasp) * this.CLASP_LEN;
            }
            this.constrain(this.clipPt, this.holePt, this.CLASP_LEN, 1.0);

            if (!this.drag.active) {
              const cardAng = Math.atan2(this.comPt.x - this.holePt.x, this.comPt.y - this.holePt.y);
              const relAng = Math.max(-22 * Math.PI / 180, Math.min(22 * Math.PI / 180, cardAng - safeClasp));
              const safeCard = safeClasp + relAng;
              if (Math.abs(cardAng - safeCard) > 1e-4) {
                this.comPt.x = this.holePt.x + Math.sin(safeCard) * this.HOLE_TO_COM;
                this.comPt.y = this.holePt.y + Math.cos(safeCard) * this.HOLE_TO_COM;
              }
              this.constrain(this.holePt, this.comPt, this.HOLE_TO_COM, 1.0);
            }
          }
          this.comPt.pinned = false;

          // Finite bounds safety clamp so rapid gestures can never escape the viewport space
          const boundPt = (p) => {
            if (!Number.isFinite(p.x) || !Number.isFinite(p.y)) { p.x = this.pinX; p.y = this.pinY + this.baseRopeLen; p.ox = p.x; p.oy = p.y; }
            p.x = Math.max(-80, Math.min(this.rigW + 80, p.x));
            p.y = Math.max(-60, Math.min(this.rigH + 80, p.y));
          };
          for (let i = 1; i < this.N - 1; i++) { boundPt(this.leftPts[i]); boundPt(this.rightPts[i]); }
          boundPt(this.clipPt); boundPt(this.holePt); boundPt(this.comPt);

          this.lastSlackRatio = slackRatio;
        }

        render() {
          const tailL = this.leftPts[this.N - 3] || this.leftPts[0];
          const tailR = this.rightPts[this.N - 3] || this.rightPts[0];
          const tailMx = (tailL.x + tailR.x) * 0.5;
          const tailMy = (tailL.y + tailR.y) * 0.5;
          const ribbonAngDeg = -Math.atan2(this.clipPt.x - tailMx, this.clipPt.y - tailMy) * (180 / Math.PI);
          const claspAngDeg = -Math.atan2(this.holePt.x - this.clipPt.x, this.holePt.y - this.clipPt.y) * (180 / Math.PI);
          const cardAngDeg = -Math.atan2(this.comPt.x - this.holePt.x, this.comPt.y - this.holePt.y) * (180 / Math.PI);
          const flipRad = this.flipAngle * Math.PI / 180;
          const flipScale = Math.max(0.16, Math.abs(Math.cos(flipRad)));

          const cardVelX = (this.comPt.x - this.comPt.ox) / this.fixedDt;
          const cardVelY = (this.comPt.y - this.comPt.oy) / this.fixedDt;
          const flipTwist = Math.sin(flipRad) * Math.PI;
          const slackRatio = this.lastSlackRatio || 0;
          const dynTwist = Math.max(-0.88, Math.min(0.88, cardVelX * 0.0011 + this.bowSign * slackRatio * 0.95));

          // 1. Render smooth 3D twisted woven ribbons in WebGL (or Canvas 2D fallback)
          this.renderer.render(this.leftPts, this.rightPts, flipTwist, dynTwist);

          // 2. Lock metal clasp D-ring to shared clipPt
          if (this.claspEl) {
            this.claspEl.style.transform = `translate3d(${(this.clipPt.x - 23).toFixed(2)}px, ${(this.clipPt.y - this.dRingOriginY).toFixed(2)}px, 0) rotate(${claspAngDeg.toFixed(2)}deg) scaleX(${flipScale.toFixed(3)})`;
          }

          // 3. Lock stitched blue collar fold aligned seamlessly with the ribbon end + D-ring
          if (this.collarEl) {
            const collarAng = ribbonAngDeg * 0.65 + claspAngDeg * 0.35;
            this.collarEl.style.transform = `translate3d(${(this.clipPt.x - 18).toFixed(2)}px, ${(this.clipPt.y - 17).toFixed(2)}px, 0) rotate(${collarAng.toFixed(2)}deg) scaleX(${flipScale.toFixed(3)})`;
          }

          // 4. Lock ID card punch hole directly onto clasp hook throat
          if (this.cardWrap) {
            this.cardWrap.style.transform = `translate3d(${(this.holePt.x - 102).toFixed(2)}px, ${(this.holePt.y - this.holeOffset).toFixed(2)}px, 0) rotate(${cardAngDeg.toFixed(2)}deg)`;
          }

          // 5. Spring-driven 3D flip + subtle velocity tilt
          if (this.card3d) {
            const tiltX = Math.max(-10, Math.min(10, cardVelY * 0.012));
            const tiltY = Math.max(-12, Math.min(12, -cardVelX * 0.014));
            this.card3d.style.transform = `rotateX(${tiltX.toFixed(2)}deg) rotateY(${(this.flipAngle + tiltY).toFixed(2)}deg)`;
          }
        }

        tick(now) {
          const dt = Math.min(0.25, Math.max(0, (now - this.lastTime) / 1000));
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
      const lanyardSim = sidRig ? new LanyardRibbonSim(sidRig) : null;
      window.__aclcLanyardSync = (withEntrance) => {
        if (lanyardSim) {
          requestAnimationFrame(() => lanyardSim.measure(!!withEntrance));
        }
      };
      window.__aclcLanyardState = () => lanyardSim ? {
        clip: { x: Math.round(lanyardSim.clipPt.x), y: Math.round(lanyardSim.clipPt.y) },
        hole: { x: Math.round(lanyardSim.holePt.x), y: Math.round(lanyardSim.holePt.y) },
        com: { x: Math.round(lanyardSim.comPt.x), y: Math.round(lanyardSim.comPt.y) },
        cardAngleDeg: Number((-Math.atan2(lanyardSim.comPt.x - lanyardSim.holePt.x, lanyardSim.comPt.y - lanyardSim.holePt.y) * 180 / Math.PI).toFixed(2)),
        ropeLen: Number(lanyardSim.ropeLen.toFixed(1)),
        baseRopeLen: Number(lanyardSim.baseRopeLen.toFixed(1)),
        slack: Number((lanyardSim.lastSlackRatio || 0).toFixed(2)),
        flipAngle: Number(lanyardSim.flipAngle.toFixed(1)),
        webglOk: !!lanyardSim.renderer.ok,
      } : null;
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
          animateGaugeTo(ratio, subCount, total);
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
          btn.className = `checklist-row ${req.id === justSubmittedId ? 'is-just-submitted' : ''}`;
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
         COUNCIL DUES (0 receipts at start, demo GCash number flow)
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

      function openGcashDemoModal(singleMonth) {
        const info = singleMonth
          ? { total: singleMonth.amount, headline: singleMonth.full }
          : computePendingDues();
        if (info.total <= 0) {
          openOkConfirm('No Balance Due', 'All current Council Dues are already paid.', 'PAID');
          return;
        }
        const digits = String(Math.round(info.total)).padStart(3, '0').split('');
        openPopup('GCash Demo Checkout', 'DEMO', `
          <div style="display:flex;align-items:center;justify-content:space-between;gap:0.5rem;">
            <div>
              <div style="font-size:0.65rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">Amount Due (PHP)</div>
              <div class="bento-digits" style="margin-block-start:0.2rem;">
                ${digits.map((d) => `<span class="bento-digit">${d}</span>`).join('')}
                <span style="font-size:0.8rem;font-weight:800;margin-inline-start:0.2rem;">.00 PHP</span>
              </div>
            </div>
            <img src="%%IMG_GCASH%%" alt="GCash" style="block-size:1.3rem;inline-size:auto;" />
          </div>
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">G</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">Demo only — no real payment</div>
              <div class="bento-dark-strip__sub">${info.headline} · Generates a demo receipt below</div>
            </div>
            <span class="bento-dark-strip__tag">DEMO</span>
          </div>
          <form id="gcash-demo-form" style="display:flex;flex-direction:column;gap:0.5rem;">
            <label class="bento-field-label" for="gcash-mobile-input">GCash Mobile Number</label>
            <input class="bento-input" id="gcash-mobile-input" type="tel" placeholder="09XX XXX XXXX" value="" required />
            <div id="gcash-err" style="display:none;font-size:0.68rem;color:#c93d2b;font-weight:700;">Please enter at least 10 digits (demo number).</div>
            <button type="submit" class="bento-action-btn bento-action-btn--blue">Submit Demo Payment (${PESO}${info.total.toFixed(2)})</button>
          </form>
        `, (root) => {
          root.querySelector('#gcash-demo-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const rawNum = (root.querySelector('#gcash-mobile-input').value || '').trim();
            const digitCount = rawNum.replace(/\D/g, '').length;
            if (digitCount < 10) {
              root.querySelector('#gcash-err').style.display = 'block';
              return;
            }
            const ref = '#0' + Math.floor(25000 + Math.random() * 7000);
            if (singleMonth) {
              singleMonth.status = 'paid';
              singleMonth.date = 'Dec 30, 2026';
              singleMonth.ref = ref;
              const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
              if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) nextUp.status = 'due';
            } else {
              state.duesMonths.forEach((m) => {
                if (m.status === 'due') { m.status = 'paid'; m.date = 'Dec 30, 2026'; m.ref = ref; }
              });
              state.extraDuesItems.forEach((x) => { x.paid = true; });
            }
            state.receipts.unshift({
              date: 'Dec 30, 2026',
              ref,
              amount: info.total,
              label: info.headline,
              channel: `GCash Demo · ${rawNum}`
            });
            renderDues();
            openOkConfirm('Demo Payment Recorded', `Receipt <strong>${ref}</strong> for <strong>${PESO}${info.total.toFixed(2)}</strong> (${rawNum}) has been added.<br/>Demo only — no real payment was made.`, 'PAID');
          });
        });
      }

      function renderDues() {
        const info = computePendingDues();
        document.getElementById('dues-active-month').textContent = info.headline;
        document.getElementById('dues-total-amount').textContent = `${PESO}${info.total.toFixed(2)}`;

        const stepper = document.getElementById('dues-stepper');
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
              openOkConfirm(`${m.full} Council Due`, `Status: Paid<br/>Amount: ${PESO}${m.amount.toFixed(2)} (${m.ref || 'Verified'})`, 'PAID');
            } else {
              openGcashDemoModal(m);
            }
          });
          stepper.appendChild(btn);
          if (idx < state.duesMonths.length - 1) {
            const seg = document.createElement('span');
            seg.className = `dues-step__seg ${m.status === 'paid' ? 'is-paid' : ''}`;
            seg.setAttribute('aria-hidden', 'true');
            stepper.appendChild(seg);
          }
        });

        const rList = document.getElementById('dues-receipts-list');
        rList.innerHTML = '';
        if (state.receipts.length === 0) {
          rList.innerHTML = '<div class="receipt-empty">No receipts yet.<br/>Tap <strong>Pay with GCash</strong> and enter a demo number to generate one.</div>';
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
            openOkConfirm('Official Demo Receipt', `${r.label}<br/><strong>${PESO}${r.amount.toFixed(2)}</strong> · ${r.channel}<br/>Ref: ${r.ref} · ${r.date}`, 'PAID');
          });
          rList.appendChild(row);
        });
      }

      document.getElementById('open-gcash-popup').addEventListener('click', () => openGcashDemoModal(null));
      renderDues();

      /* ==========================================================
         HOME CALENDAR & SEARCH
         ========================================================== */
      document.querySelectorAll('.week-day').forEach((dayBtn) => {
        dayBtn.addEventListener('click', () => {
          document.querySelectorAll('.week-day').forEach((b) => b.classList.remove('is-today'));
          dayBtn.classList.add('is-today');
          const dayKey = dayBtn.getAttribute('data-day');
          const items = state.daySchedules[dayKey] || ['No scheduled classes'];
          openPopup(dayKey, 'SCHEDULE', `
            <div style="display:flex;flex-direction:column;gap:0.45rem;">
              ${items.map((it, i) => `
                <div class="bento-tile ${i % 2 === 0 ? 'bento-tile--sky' : 'bento-tile--lavender'}" style="cursor:default;padding:0.65rem 0.78rem;">
                  <div class="bento-tile__title">${it}</div>
                </div>
              `).join('')}
            </div>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="day-ok-btn">OK</button>
          `, (root) => root.querySelector('#day-ok-btn').addEventListener('click', closePopup));
        });
      });

      document.getElementById('portal-search-form').addEventListener('submit', (e) => {
        e.preventDefault();
        const q = (document.getElementById('portal-search-input').value || '').trim().toLowerCase();
        openPopup(q ? `Search: "${q}"` : 'Quick Portal Jump', 'FIND', `
          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--sky" data-jump="screen-grades">
              <span class="bento-tile__icon">90</span>
              <div class="bento-tile__title">Grades &amp; Schedule</div>
              <div class="bento-tile__sub">Progress bars &amp; classes</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lime" data-jump="screen-dues">
              <span class="bento-tile__icon">${PESO}</span>
              <div class="bento-tile__title">Council Dues</div>
              <div class="bento-tile__sub">GCash demo &amp; receipts</div>
            </button>
            <button type="button" class="bento-tile bento-tile--peach" data-jump="screen-requirements">
              <span class="bento-tile__icon">Req</span>
              <div class="bento-tile__title">Requirements</div>
              <div class="bento-tile__sub">Upload documents</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lavender" data-jump="screen-student-id">
              <span class="bento-tile__icon">ID</span>
              <div class="bento-tile__title">Student ID</div>
              <div class="bento-tile__sub">Lanyard &amp; gate QR</div>
            </button>
          </div>
        `, (root) => {
          root.querySelectorAll('[data-jump]').forEach((b) => {
            b.addEventListener('click', () => { closePopup(); showScreen(b.getAttribute('data-jump')); });
          });
        });
      });

      /* ==========================================================
         PROFILE: CHANGE PHOTO, SHORT RECTANGLE INPUTS, DEDICATED SETTINGS
         ========================================================== */
      function syncProfileDOM() {
        document.querySelectorAll('.js-student-first').forEach((el) => { el.textContent = state.student.first; });
        document.querySelectorAll('.js-student-full').forEach((el) => { el.textContent = state.student.full; });
        document.querySelectorAll('.js-email-val').forEach((el) => { el.textContent = state.student.email; });
        document.querySelectorAll('.js-phone-val').forEach((el) => { el.textContent = state.student.phone; });
        document.querySelectorAll('.js-address-val').forEach((el) => { el.textContent = state.student.address; });
        document.querySelectorAll('.js-guardian-val').forEach((el) => { el.textContent = state.student.guardian; });
        document.querySelectorAll('.user-greet__avatar, .profile-hero-card__avatar').forEach((img) => { img.src = state.student.avatar; });
      }

      const PRESET_AVATARS = [
        { label: 'Default', src: ORIGINAL_AVATAR_SRC },
        { label: 'Blue', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#0c58d3"/><circle cx="50" cy="39" r="18" fill="#dbeafe"/><path d="M18 92c2-20 16-30 32-30s30 10 32 30" fill="#dbeafe"/></svg>') },
        { label: 'Gold', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#e6a800"/><circle cx="50" cy="39" r="18" fill="#fff8dc"/><path d="M18 92c2-20 16-30 32-30s30 10 32 30" fill="#fff8dc"/></svg>') },
        { label: 'Navy', src: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#0a1f44"/><circle cx="50" cy="39" r="18" fill="#c8f94b"/><path d="M18 92c2-20 16-30 32-30s30 10 32 30" fill="#c8f94b"/></svg>') }
      ];

      const photoInput = document.getElementById('profile-photo-input');
      photoInput.addEventListener('change', (e) => {
        const file = e.target.files && e.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          state.student.avatar = String(reader.result);
          syncProfileDOM();
          openOkConfirm('Photo Updated', 'Your new profile photo is now shown across all screens.', 'OK');
        };
        reader.readAsDataURL(file);
        e.target.value = '';
      });

      function openChangePhotoModal() {
        openPopup('Change Profile Photo', 'PHOTO', `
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
              state.student.avatar = p.src;
              syncProfileDOM();
              openOkConfirm('Photo Updated', `Profile avatar switched to <strong>${p.label}</strong>.`, 'OK');
            });
          });
        });
      }

      document.querySelectorAll('.js-change-photo').forEach((el) => el.addEventListener('click', openChangePhotoModal));

      document.getElementById('edit-profile-btn').addEventListener('click', () => {
        openPopup('Edit Student Profile', 'PROFILE', `
          <form id="edit-profile-form" style="display:flex;flex-direction:column;gap:0.5rem;">
            <label class="bento-field-label" for="ep-full">Full Name</label>
            <input class="bento-input" id="ep-full" name="full" value="${state.student.full}" placeholder="Full Name" />
            <label class="bento-field-label" for="ep-email">Email</label>
            <input class="bento-input" id="ep-email" name="email" value="${state.student.email}" placeholder="Email" />
            <label class="bento-field-label" for="ep-phone">Phone</label>
            <input class="bento-input" id="ep-phone" name="phone" value="${state.student.phone}" placeholder="Phone" />
            <label class="bento-field-label" for="ep-address">Address</label>
            <input class="bento-input" id="ep-address" name="address" value="${state.student.address}" placeholder="Address" />
            <label class="bento-field-label" for="ep-guardian">Guardian</label>
            <input class="bento-input" id="ep-guardian" name="guardian" value="${state.student.guardian}" placeholder="Guardian" />
            <div style="display:flex;gap:0.45rem;margin-block-start:0.2rem;">
              <button type="button" class="bento-action-btn" id="ep-change-photo-btn" style="flex:1;">Change photo</button>
              <button type="submit" class="bento-action-btn bento-action-btn--lime" style="flex:1;">Save</button>
            </div>
          </form>
        `, (root) => {
          root.querySelector('#ep-change-photo-btn').addEventListener('click', openChangePhotoModal);
          root.querySelector('#edit-profile-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const fd = new FormData(e.target);
            state.student.full = (fd.get('full') || state.student.full).trim();
            state.student.first = state.student.full.split(' ')[0] || 'Juan';
            state.student.email = (fd.get('email') || state.student.email).trim();
            state.student.phone = (fd.get('phone') || state.student.phone).trim();
            state.student.address = (fd.get('address') || state.student.address).trim();
            state.student.guardian = (fd.get('guardian') || state.student.guardian).trim();
            syncProfileDOM();
            openOkConfirm('Profile Saved', 'Your student profile details have been updated.', 'OK');
          });
        });
      });

      document.querySelectorAll('.js-edit-info').forEach((row) => {
        row.addEventListener('click', () => {
          const field = row.getAttribute('data-field');
          const label = row.getAttribute('data-label');
          openPopup(`Update ${label}`, 'INFO', `
            <form id="single-field-form" style="display:flex;flex-direction:column;gap:0.55rem;">
              <label class="bento-field-label" for="sf-val">${label}</label>
              <input class="bento-input" id="sf-val" name="val" value="${state.student[field] || ''}" />
              <button type="submit" class="bento-action-btn bento-action-btn--blue">Save ${label}</button>
            </form>
          `, (root) => {
            root.querySelector('#single-field-form').addEventListener('submit', (e) => {
              e.preventDefault();
              const v = new FormData(e.target).get('val');
              if (v && String(v).trim()) {
                state.student[field] = String(v).trim();
                syncProfileDOM();
              }
              openOkConfirm(`${label} Updated`, `Saved new ${label.toLowerCase()}: <strong>${state.student[field]}</strong>`, 'OK');
            });
          });
        });
      });

      /* Sign-In & admin1234 Teacher Simulation */
      document.getElementById('signin-menu-btn').addEventListener('click', () => {
        openPopup('ACLC Ormoc Campus Menu', 'PORTAL', `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">A</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">Teacher / Admin Demo Mode</div>
              <div class="bento-dark-strip__sub">Type <strong>admin1234</strong> in Sign In to manage Dues &amp; Grades</div>
            </div>
            <span class="bento-dark-strip__tag">TIP</span>
          </div>
          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--lime" id="quick-fill-admin">
              <span class="bento-tile__icon">⚡</span>
              <div class="bento-tile__title">Launch admin1234</div>
              <div class="bento-tile__sub">Open Teacher &amp; Dues Simulator</div>
            </button>
            <button type="button" class="bento-tile bento-tile--sky" id="quick-fill-juan">
              <span class="bento-tile__icon">🎓</span>
              <div class="bento-tile__title">Student Demo</div>
              <div class="bento-tile__sub">Continue as Juan Dela Cruz</div>
            </button>
          </div>
        `, (root) => {
          root.querySelector('#quick-fill-admin').addEventListener('click', () => { closePopup(); activateTeacherAdmin(); });
          root.querySelector('#quick-fill-juan').addEventListener('click', () => { closePopup(); showScreen('screen-home'); });
        });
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
            container.innerHTML = `
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Color Accent</strong>
                <div class="bento-grid">
                  ${['ACLC Blue', 'Campus Navy', 'Royal Sky', 'Gold Crest'].map((t) => `<button type="button" class="bento-tile ${t === state.prefs.accentMode ? 'bento-tile--lime' : 'bento-tile--sky'}" data-accent="${t}" style="padding:0.62rem;"><div class="bento-tile__title">${t}</div></button>`).join('')}
                </div>
              </div>
              <div class="bento-form-card">
                <strong style="font-size:0.84rem;">Layout Density</strong>
                <div class="toggle-row"><span>Compact Card Spacing</span><button type="button" class="pill-switch ${state.prefs.compactCards ? 'is-on' : ''}" id="compact-toggle"></button></div>
              </div>
              <button type="button" class="bento-action-btn" id="reset-appearance-btn">Reset to Default</button>
            `;
            container.querySelectorAll('[data-accent]').forEach((b) => b.addEventListener('click', () => {
              state.prefs.accentMode = b.getAttribute('data-accent');
              openOkConfirm('Accent Selected', `Selected theme accent: <strong>${state.prefs.accentMode}</strong>.`, 'OK');
            }));
            container.querySelector('#compact-toggle').addEventListener('click', (e) => {
              state.prefs.compactCards = !state.prefs.compactCards; e.currentTarget.classList.toggle('is-on', state.prefs.compactCards);
            });
            container.querySelector('#reset-appearance-btn').addEventListener('click', () => {
              state.prefs.accentMode = 'ACLC Blue'; state.prefs.compactCards = false;
              openOkConfirm('Appearance Reset', 'Display preferences restored to default ACLC styling.', 'OK');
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
            container.querySelector('#export-data-btn').addEventListener('click', () => openOkConfirm('Data Export Requested', 'A copy of your student portal summary is ready for download (demo).', 'OK'));
          });
        } else if (key === 'settings-help') {
          openSubpanel('Help and support', 'MIS DESK', `
            <div class="bento-tile bento-tile--sky" style="cursor:default;">
              <div class="bento-tile__title">ACLC Ormoc MIS Helpdesk</div>
              <div class="bento-tile__sub">Room 102 · mis.ormoc@aclc.edu.ph · Mon–Sat 8:00 AM – 5:00 PM</div>
            </div>
            <form class="bento-form-card" id="help-ticket-form">
              <strong style="font-size:0.84rem;">Send Support Message</strong>
              <label class="bento-field-label" for="help-subject">Topic</label>
              <input class="bento-input" id="help-subject" placeholder="e.g. Student ID QR or Enrollment" required />
              <button type="submit" class="bento-action-btn bento-action-btn--lime">Submit Support Request</button>
            </form>
          `, (container) => {
            container.querySelector('#help-ticket-form').addEventListener('submit', (e) => {
              e.preventDefault();
              const topic = (container.querySelector('#help-subject').value || 'Support').trim();
              openOkConfirm('Ticket Submitted', `MIS Helpdesk received your note about <strong>${topic}</strong>.`, 'OK');
            });
          });
        }
      }

      document.querySelectorAll('.js-open-subpanel').forEach((el) => {
        el.addEventListener('click', () => launchSubpanelByKey(el.getAttribute('data-subpanel')));
      });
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
    "%%NAV_HOME%%": bottom_nav("home"),
    "%%NAV_ACADEMICS%%": bottom_nav("academics"),
    "%%NAV_STUDENT_ID%%": bottom_nav("student-id"),
    "%%NAV_REQUIREMENTS%%": bottom_nav("requirements"),
    "%%NAV_DUES%%": bottom_nav("dues"),
    "%%NAV_PROFILE%%": bottom_nav("profile"),
    "%%IMG_LOGIN_HERO%%": b64["images"]["login_hero_hi"],
    "%%IMG_AVATAR%%": b64["images"]["student_avatar"],
    "%%IMG_MIDTERM%%": b64["images"]["midterm_full"],
    "%%IMG_BANNER_HMTM%%": b64["images"]["banner_hm_tm"],
    "%%IMG_BANNER_CRIM%%": b64["images"]["banner_crim"],
    "%%IMG_BANNER_ITCS%%": b64["images"]["banner_it_cs"],
    "%%IMG_LANYARD_HOOK_CLEAN%%": b64["images"]["lanyard_hook_clean"],
    "%%IMG_ID_FRONT%%": b64["images"]["id_card_front"],
    "%%IMG_GCASH%%": b64["images"]["gcash_logo"],
}

html = template
for token, val in replacements.items():
    assert token in html, f"Missing placeholder {token}"
    html = html.replace(token, val)

os.makedirs("/home/antigravity/aclc-portal", exist_ok=True)
out_path = "/home/antigravity/aclc-portal/index.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated {out_path} ({len(html):,} bytes)")
