#!/usr/bin/env python3
import json
import math
import os

with open("/home/antigravity/aclc-portal/assets_b64.json") as f:
    b64 = json.load(f)

fonts_css = "\n".join(
    f"""@font-face {{
  font-family: 'Plus Jakarta Sans';
  font-style: normal;
  font-weight: {w};
  font-display: block;
  src: url('{b64["fonts"][w]}') format('woff2');
}}"""
    for w in ["400", "500", "600", "700", "800"]
)


def aclc_logo_html(variant="nav"):
    """
    1. LOGO (Sign In, Home, Profile):
       - Unaltered red diamond emblem from attached PNG
       - "ACLC COLLEGE ORMOC" as crisp SVG text matching font, weight, spacing & alignment
       - >= 48px tall on Home and Profile
       - White on Sign In's black tab, original navy (#0a1f44) elsewhere
    """
    cls = f"aclc-lockup aclc-lockup--{variant}"
    return f"""<div class="{cls}" role="img" aria-label="ACLC College Ormoc">
      <img class="aclc-lockup__emblem" src="{b64['images']['aclc_diamond']}" alt="" />
      <svg class="aclc-lockup__wordmark" viewBox="0 0 112 46" aria-hidden="true">
        <text x="0" y="28" font-family="'Plus Jakarta Sans', sans-serif" font-weight="800" font-size="31" letter-spacing="1.2" fill="currentColor">ACLC</text>
        <text x="0.8" y="41.5" font-family="'Plus Jakarta Sans', sans-serif" font-weight="700" font-size="8.8" letter-spacing="1.5" textLength="95.5" lengthAdjust="spacing" fill="currentColor">COLLEGE ORMOC</text>
      </svg>
    </div>"""


def make_wide_gauge_svg(submitted=4, total=5):
    """
    3. REQUIREMENTS ARC:
       Much wider and taller 3-ring dot arc (viewBox 0 0 340 202),
       inner ring radius = 132 so there is >= 30px (well above 24px!)
       between inner dots and '4 of 5', 'Requirements Submitted', and 'Almost there! 1 remaining.'
    """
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


gauge_svg = make_wide_gauge_svg(4, 5)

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
            f"""
        <button type="button" class="{cls}" data-nav-idx="{idx}" data-nav-key="{key}" data-goto="{target_screen}" aria-current="{'page' if is_act else 'false'}">
          <span class="bottom-nav__icon" aria-hidden="true">{svg}</span>
          <span class="bottom-nav__label">{label}</span>
        </button>"""
        )

    return f"""
      <nav class="bottom-nav" style="--active-idx: {active_idx};" aria-label="Bottom Navigation">
        <svg class="bottom-nav__arch" viewBox="0 0 120 28" preserveAspectRatio="none" aria-hidden="true">
          <path d="M0,28 C22,28 30,2 60,2 C90,2 98,28 120,28 Z" fill="#ffffff"/>
        </svg>
        {"".join(btns)}
      </nav>"""


bell_btn = """
        <button type="button" class="icon-circle-btn js-open-subpanel" data-subpanel="notifications" aria-label="Notifications">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8a6 6 0 1 0-12 0c0 7-3 8.5-3 8.5h18S18 15 18 8"/>
            <path d="M13.73 20a2 2 0 0 1-3.46 0"/>
          </svg>
        </button>"""

qr_svg = """<svg viewBox="0 0 120 120" fill="#0a1f44" aria-label="Student ID QR Code">
  <rect width="120" height="120" rx="8" fill="#ffffff"/>
  <path d="M10 10h30v30H10V10zm6 6v18h18V16H16zm6 6h6v6h-6v-6zm58-12h30v30H80V10zm6 6v18h18V16H86zm6 6h6v6h-6v-6zM10 80h30v30H10V80zm6 6v18h18V86H16zm6 6h6v6h-6v-6z"/>
  <path d="M48 12h6v12h-6zm12 0h12v6H60zm-6 18h12v6H54zm12 6h6v12h-6zM48 44h12v6H48zm-36 4h12v6H12zm18 0h12v6H30zm-18 12h6v12h-6zm12 6h12v6H24zm24-10h18v18H48V56zm6 6v6h6v-6h-6zm18-14h12v6H72zm18 0h18v6H90zm-12 12h12v12H78zm18 6h12v12H96zM48 80h12v6H48zm18 0h6v18h-6zm12 6h18v6H78zm-30 12h12v12H48zm24 6h12v6H72zm18-6h18v12H90z"/>
</svg>"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ACLC College Ormoc — Student Portal</title>
  <style>
{fonts_css}

    :root {{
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
      /* Vibrant Clipfold Bento Accents */
      --bento-lime: #c8f94b;
      --bento-peach: #ffc599;
      --bento-sky: #a7d8ff;
      --bento-lavender: #d2c8ff;
      --bento-sand: #ebe6d8;
      --bento-dark: #131722;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html {{
      -webkit-text-size-adjust: 100%;
      text-size-adjust: 100%;
    }}

    body {{
      margin: 0;
      font-family: var(--font-sans);
      background: #e3eaf5;
      color: var(--ink-navy);
      min-block-size: 100dvh;
    }}

    img, svg {{
      display: block;
      max-inline-size: 100%;
    }}

    button, input, select {{
      font: inherit;
    }}

    /* Top Mode Switcher + Teacher Admin Return Banner */
    .preview-toolbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 0.38rem;
      padding: 0.5rem 0.75rem;
      background: #081838;
      color: #ffffff;
    }}

    .preview-toolbar__btn {{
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
    }}

    .preview-toolbar__btn.is-selected {{
      background: #1666e8;
      border-color: #5492fa;
      color: #ffffff;
    }}

    .admin-floating-bar {{
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      padding: 0.45rem 0.85rem;
      background: var(--bento-dark);
      color: #ffffff;
      font-size: 0.74rem;
      font-weight: 700;
    }}

    body.is-admin-session .admin-floating-bar {{
      display: flex;
    }}

    .admin-floating-bar__badge {{
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }}

    .admin-floating-bar__pill {{
      background: var(--bento-lime);
      color: #132200;
      padding: 0.14rem 0.48rem;
      border-radius: 999px;
      font-size: 0.64rem;
      font-weight: 800;
    }}

    .admin-floating-bar__btn {{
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
    }}

    /* ==========================================================
       1. ACLC LOGO LOCKUP (Unaltered Red Diamond + SVG Text >= 48px)
       ========================================================== */
    .aclc-lockup {{
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      flex-shrink: 0;
      user-select: none;
    }}

    .aclc-lockup--nav {{
      block-size: 48px;
      min-block-size: 48px;
      color: var(--ink-navy);
    }}

    .aclc-lockup--nav .aclc-lockup__emblem {{
      block-size: 48px;
      inline-size: auto;
      object-fit: contain;
    }}

    .aclc-lockup--nav .aclc-lockup__wordmark {{
      block-size: 36px;
      inline-size: auto;
    }}

    .aclc-lockup--signin {{
      block-size: 42px;
      color: #ffffff;
    }}

    .aclc-lockup--signin .aclc-lockup__emblem {{
      block-size: 38px;
      inline-size: auto;
      object-fit: contain;
    }}

    .aclc-lockup--signin .aclc-lockup__wordmark {{
      block-size: 31px;
      inline-size: auto;
    }}

    /* ==========================================================
       STAGE & PHONE SCREEN CONTAINERS
       ========================================================== */
    .screens-stage {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(330px, 1fr));
      gap: 1.1rem;
      max-inline-size: 1960px;
      padding: 1rem;
      margin-inline: auto;
    }}

    body[data-view-mode="single"] .screens-stage {{
      display: block;
      max-inline-size: 420px;
      padding: 0;
      margin-block: 0.85rem;
      margin-inline: auto;
      border-radius: 1.55rem;
      overflow: clip;
      box-shadow: 0 18px 48px rgba(7, 22, 52, 0.16);
    }}

    body[data-view-mode="single"] .phone-screen {{
      display: none;
      min-block-size: min(844px, 92dvh);
      border-radius: 0;
    }}

    body[data-view-mode="single"] .phone-screen.is-current {{
      display: flex;
    }}

    @media (max-width: 640px) {{
      .preview-toolbar {{
        padding: 0.4rem 0.42rem;
        gap: 0.28rem;
      }}
      .preview-toolbar__btn {{
        padding: 0.3rem 0.56rem;
        font-size: 0.68rem;
      }}
      body[data-view-mode="single"] .screens-stage {{
        margin-block: 0;
        max-inline-size: 100%;
        border-radius: 0;
        box-shadow: none;
      }}
      body[data-view-mode="single"] .phone-screen {{
        min-block-size: calc(100dvh - 3rem);
      }}
      .screens-stage {{
        grid-template-columns: minmax(0, 1fr);
        padding: 0;
        gap: 0.85rem;
      }}
      .phone-screen {{
        border-radius: 0 !important;
      }}
    }}

    body.is-clean-audit .preview-toolbar {{
      display: none;
    }}
    body.is-clean-audit[data-view-mode="single"] .screens-stage {{
      margin-block: 0;
      max-inline-size: 100%;
      border-radius: 0;
      box-shadow: none;
    }}

    .phone-screen {{
      container: screen / inline-size;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      min-inline-size: 0;
      background: linear-gradient(180deg, #f6f9fd 0%, #edf2fa 100%);
      border-radius: 1.35rem;
      overflow-x: clip;
      box-shadow: 0 12px 30px rgba(9, 25, 58, 0.09);
      position: relative;
    }}

    .screen-body {{
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      gap: clamp(0.72rem, 3.5cqi, 0.92rem);
      padding: clamp(0.82rem, 3.8cqi, 1rem) clamp(0.88rem, 4.3cqi, 1.08rem) clamp(0.82rem, 3.6cqi, 0.98rem);
      min-inline-size: 0;
    }}

    /* ==========================================================
       SCREEN 1: SIGN IN (With Full-Res Hero Photo + Black Tab SVG Logo)
       ========================================================== */
    .phone-screen--signin {{
      background: #ffffff;
      justify-content: flex-start;
    }}

    .signin-topbar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      background: #050507;
      color: #ffffff;
      padding: 0.36rem 0.78rem;
      min-block-size: 2.2rem;
      z-index: 3;
    }}

    .signin-burger {{
      appearance: none;
      border: 0;
      background: transparent;
      color: #ffffff;
      padding: 0.2rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }}

    .signin-burger svg {{
      inline-size: 1.28rem;
      block-size: 1.28rem;
    }}

    .signin-sem {{
      text-align: end;
      line-height: 1.15;
    }}

    .signin-sem__title {{
      font-size: 0.7rem;
      font-weight: 700;
      color: #ffffff;
    }}

    .signin-sem__meta {{
      font-size: 0.54rem;
      color: rgba(255, 255, 255, 0.8);
    }}

    .signin-hero {{
      position: relative;
      inline-size: 100%;
      aspect-ratio: 768 / 899;
      background: #183a6c;
      overflow: clip;
    }}

    .signin-hero__img {{
      inline-size: 100%;
      block-size: 100%;
      object-fit: cover;
      object-position: center top;
    }}

    /* Subtle blue left atmospheric gradient + thin geometric lines matching mockup */
    .signin-hero__atmosphere {{
      position: absolute;
      inset: 0;
      background: linear-gradient(
        102deg,
        rgba(9, 43, 98, 0.64) 0%,
        rgba(15, 62, 132, 0.34) 44%,
        rgba(15, 62, 132, 0.0) 72%
      );
      pointer-events: none;
    }}

    .signin-hero__lines {{
      position: absolute;
      inset-block-start: 10%;
      inset-inline-start: -4%;
      inline-size: 56%;
      block-size: 72%;
      opacity: 0.28;
      pointer-events: none;
    }}

    /* Top center black notch tab holding crisp unaltered diamond + white SVG text */
    .signin-black-notch {{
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
    }}

    .signin-black-notch::before,
    .signin-black-notch::after {{
      content: "";
      position: absolute;
      inset-block-start: 0;
      inline-size: 0.85rem;
      block-size: 0.85rem;
      background: transparent;
    }}

    .signin-black-notch::before {{
      inset-inline-start: -0.84rem;
      border-start-end-radius: 0.85rem;
      box-shadow: 0.42rem -0.42rem 0 0.42rem #050507;
    }}

    .signin-black-notch::after {{
      inset-inline-end: -0.84rem;
      border-start-start-radius: 0.85rem;
      box-shadow: -0.42rem -0.42rem 0 0.42rem #050507;
    }}

    .signin-hero__slogan {{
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
    }}

    .signin-hero__slogan-gold {{
      color: #f6c215;
    }}

    .signin-card {{
      position: relative;
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
      background: #ffffff;
      border-start-start-radius: 1.45rem;
      border-start-end-radius: 1.45rem;
      margin-block-start: -0.85rem;
      padding: 0.95rem 1.05rem 0.7rem;
      z-index: 2;
    }}

    .signin-accent-bar {{
      display: flex;
      inline-size: 56%;
      block-size: 0.24rem;
      border-radius: 999px;
      overflow: clip;
      margin-block-start: -1.06rem;
      margin-block-end: 0.2rem;
    }}

    .signin-accent-bar__red {{ flex: 52; background: #e31c25; }}
    .signin-accent-bar__gold {{ flex: 28; background: #f4c414; }}
    .signin-accent-bar__blue {{ flex: 20; background: #0d5bd9; }}

    .signin-card__header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }}

    .signin-title {{
      margin: 0;
      font-size: clamp(1.34rem, 6.8cqi, 1.56rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      color: var(--ink-navy);
    }}

    .signin-header-icons {{
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      color: #6b7b96;
    }}

    .signin-mini-icon {{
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
    }}

    .signin-mini-icon svg {{
      inline-size: 1.15rem;
      block-size: 1.15rem;
    }}

    .notif-dot {{
      position: absolute;
      inset-block-start: 0.16rem;
      inset-inline-end: 0.18rem;
      inline-size: 0.38rem;
      block-size: 0.38rem;
      border-radius: 50%;
      background: #e1262d;
    }}

    .signin-form {{
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
      flex: 1 1 auto;
    }}

    .field-group {{
      display: flex;
      flex-direction: column;
      gap: 0.28rem;
      min-inline-size: 0;
    }}

    .field-label {{
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--ink-navy);
    }}

    .input-shell {{
      display: flex;
      align-items: center;
      gap: 0.4rem;
      background: #fbfcfe;
      border: 1px solid #dce4f0;
      border-radius: 0.62rem;
      padding: 0.54rem 0.78rem;
      min-block-size: 2.42rem;
    }}

    .input-shell:focus-within {{
      border-color: #266ee8;
      box-shadow: 0 0 0 3px rgba(22, 102, 232, 0.12);
    }}

    .input-shell input {{
      flex: 1 1 auto;
      min-inline-size: 0;
      border: 0;
      outline: none;
      background: transparent;
      font-size: 0.8rem;
      color: var(--ink-navy);
    }}

    .input-shell input::placeholder {{
      color: #a0adbf;
    }}

    .eye-btn {{
      appearance: none;
      border: 0;
      background: transparent;
      color: #8b99b0;
      padding: 0.1rem;
      display: inline-flex;
      cursor: pointer;
      flex-shrink: 0;
    }}

    .eye-btn svg {{
      inline-size: 1.05rem;
      block-size: 1.05rem;
    }}

    .forgot-row {{
      display: flex;
      justify-content: flex-end;
      margin-block-start: -0.15rem;
    }}

    .forgot-link {{
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.1rem 0;
      font-size: 0.7rem;
      font-weight: 600;
      color: #c23934;
      cursor: pointer;
    }}

    .primary-navy-btn {{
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
    }}

    .signin-corner-dots {{
      display: flex;
      justify-content: flex-end;
      padding-block-start: 0.1rem;
    }}

    .signin-corner-dots svg {{
      inline-size: 1.45rem;
      block-size: 1.05rem;
    }}

    /* ==========================================================
       SHARED TOP APP HEADER
       ========================================================== */
    .app-topbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.45rem;
      min-inline-size: 0;
    }}

    .user-greet {{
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
    }}

    .user-greet__avatar {{
      inline-size: 37px;
      block-size: 37px;
      border-radius: 50%;
      object-fit: cover;
      flex-shrink: 0;
      box-shadow: 0 3px 8px rgba(13, 35, 74, 0.1);
    }}

    .user-greet__text {{
      display: flex;
      flex-direction: column;
      line-height: 1.15;
      min-inline-size: 0;
    }}

    .user-greet__hello {{
      font-size: 0.72rem;
      font-weight: 500;
      color: var(--ink-muted);
    }}

    .user-greet__name {{
      font-size: 0.98rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .topbar-right {{
      display: flex;
      align-items: center;
      gap: 0.4rem;
      flex-shrink: 0;
      margin-inline-start: auto;
    }}

    .icon-circle-btn {{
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
    }}

    .icon-circle-btn svg {{
      inline-size: 1.08rem;
      block-size: 1.08rem;
    }}

    .page-heading {{
      margin: 0.2rem 0 0.05rem;
      font-size: clamp(1.52rem, 8.4cqi, 1.86rem);
      font-weight: 800;
      line-height: 1.12;
      letter-spacing: -0.025em;
      color: var(--ink-navy);
    }}

    .page-submeta {{
      display: flex;
      align-items: center;
      gap: 0.32rem;
      margin: -0.18rem 0 0.05rem;
      font-size: 0.74rem;
      font-weight: 500;
      color: var(--ink-muted);
    }}

    .page-submeta svg {{
      inline-size: 0.88rem;
      block-size: 0.88rem;
      flex-shrink: 0;
      color: #8c9bb3;
    }}

    /* ==========================================================
       SCREEN 2: HOME ("Your Day at ACLC")
       4. Full-res Midterm photo + 5. +24px Calendar Spacing
       ========================================================== */
    .search-pill {{
      display: flex;
      align-items: center;
      gap: 0.5rem;
      background: #ffffff;
      border-radius: 999px;
      padding: 0.58rem 0.92rem;
      min-block-size: 2.52rem;
      box-shadow: var(--shadow-card);
    }}

    .search-pill input {{
      flex: 1 1 auto;
      min-inline-size: 0;
      border: 0;
      outline: none;
      background: transparent;
      font-size: 0.79rem;
      color: var(--ink-navy);
    }}

    .search-pill input::placeholder {{
      color: #9ba8bc;
    }}

    .search-pill__btn {{
      appearance: none;
      border: 0;
      background: transparent;
      padding: 0.1rem;
      color: #7d8ca3;
      display: inline-flex;
      cursor: pointer;
      flex-shrink: 0;
    }}

    .search-pill__btn svg {{
      inline-size: 1rem;
      block-size: 1rem;
    }}

    .quick-actions {{
      display: flex;
      flex-wrap: wrap;
      flex-wrap: balance;
      justify-content: space-between;
      gap: 0.35rem 0.2rem;
      align-items: flex-start;
      padding-block: 0.15rem;
    }}

    .quick-action {{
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
    }}

    .quick-action__circle {{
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
    }}

    .quick-action__circle svg {{
      inline-size: 1.15rem;
      block-size: 1.15rem;
    }}

    .quick-action__badge {{
      position: absolute;
      inset-block-start: 0.08rem;
      inset-inline-end: 0.08rem;
      inline-size: 0.48rem;
      block-size: 0.48rem;
      border-radius: 50%;
      background: #e32b2b;
      border: 1.5px solid #ffffff;
    }}

    .quick-action__badge.is-hidden {{
      display: none;
    }}

    .quick-action__label {{
      font-size: clamp(0.55rem, 2.55cqi, 0.65rem);
      font-weight: 600;
      letter-spacing: -0.015em;
      color: var(--ink-body);
      text-align: center;
      line-height: 1.15;
      white-space: nowrap;
    }}

    /* 4. Full-Resolution Original Midterm Photo Banner (zero blur, zero upscaling!) */
    .promo-banner {{
      position: relative;
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      background: #ffffff;
      border-radius: 1rem;
      box-shadow: var(--shadow-card);
      overflow: clip;
      min-block-size: 10.2rem;
      cursor: pointer;
    }}

    .promo-banner__full-img {{
      grid-area: 1 / 1;
      inline-size: 100%;
      block-size: 100%;
      min-block-size: 10.2rem;
      object-fit: cover;
      object-position: right center;
    }}

    .promo-banner__copy {{
      grid-area: 1 / 1;
      max-inline-size: 55%;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 0.25rem;
      padding: 0.85rem 0.4rem 0.85rem 0.88rem;
      z-index: 1;
      min-inline-size: 0;
    }}

    .promo-banner__title-row {{
      display: flex;
      align-items: flex-start;
      gap: 0.4rem;
    }}

    .promo-banner__cal {{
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
    }}

    .promo-banner__cal svg {{
      inline-size: 0.92rem;
      block-size: 0.92rem;
    }}

    .promo-banner__heading {{
      margin: 0;
      font-size: clamp(0.76rem, 3.6cqi, 0.88rem);
      font-weight: 800;
      line-height: 1.2;
      color: var(--ink-navy);
    }}

    .promo-banner__date {{
      display: block;
      font-size: clamp(0.88rem, 4.1cqi, 1.02rem);
      font-weight: 800;
      color: #0f5ed7;
    }}

    .promo-banner__rule {{
      inline-size: 2.4rem;
      block-size: 0.14rem;
      border-radius: 99px;
      background: #efc229;
      margin-block: 0.12rem;
    }}

    .promo-banner__note {{
      margin: 0;
      font-size: 0.65rem;
      line-height: 1.3;
      color: #5d6e89;
    }}

    .promo-dots {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.32rem;
      margin-block-start: -0.15rem;
    }}

    .promo-dot-btn {{
      appearance: none;
      border: 0;
      padding: 0;
      block-size: 0.34rem;
      inline-size: 0.34rem;
      border-radius: 999px;
      background: #cbd6e8;
      cursor: pointer;
      transition: inline-size 0.22s ease, background-color 0.22s ease;
    }}

    .promo-dot-btn.is-active {{
      inline-size: 1.15rem;
      background: #0d5bd9;
    }}

    /* 5. CALENDAR SPACING: Add 24px below Midterm banner dots before week calendar */
    .week-strip {{
      margin-block-start: 24px;
      display: grid;
      grid-template-columns: repeat(7, minmax(0, 1fr));
      gap: 0.2rem;
      background: #ffffff;
      border-radius: 0.9rem;
      padding: 0.7rem 0.5rem;
      box-shadow: var(--shadow-card);
      text-align: center;
    }}

    .week-day {{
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
    }}

    .week-day__dow {{
      font-size: 0.62rem;
      font-weight: 600;
      color: var(--ink-muted);
    }}

    .week-day__num {{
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
    }}

    .week-day.is-today .week-day__num {{
      background: var(--navy-btn);
      color: #ffffff;
    }}

    .dual-mini-cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(8.2rem, 1fr));
      gap: 0.5rem;
      margin-block-start: auto;
    }}

    .mini-stat-card {{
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
    }}

    .mini-stat-card--blue {{ background: var(--blue-soft); }}
    .mini-stat-card--peach {{ background: var(--peach-soft); }}

    .mini-stat-card__icon {{
      inline-size: 1.82rem;
      block-size: 1.82rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      color: var(--ink-navy);
    }}

    .mini-stat-card__icon svg {{
      inline-size: 0.94rem;
      block-size: 0.94rem;
    }}

    .mini-stat-card__body {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .mini-stat-card__title {{
      font-size: clamp(0.66rem, 3.1cqi, 0.74rem);
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.15;
      overflow-wrap: anywhere;
    }}

    .mini-stat-card__sub {{
      font-size: 0.63rem;
      font-weight: 600;
      color: #5b6d8a;
      margin-block-start: 0.08rem;
    }}

    .mini-stat-card--peach .mini-stat-card__sub {{
      color: #c25532;
    }}

    .mini-stat-card__chev {{
      inline-size: 0.74rem;
      block-size: 0.74rem;
      color: #5a6c88;
      flex-shrink: 0;
    }}

    /* ==========================================================
       SCREEN 3: GRADES ("Your Grades This Sem")
       2. Animated 3-visible / 4-swipeable 5s Progress Chart (500ms)
       ========================================================== */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.65rem;
    }}

    .kpi-card {{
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
    }}

    .kpi-card--blue {{ background: #dcebfd; }}
    .kpi-card--yellow {{ background: var(--yellow-soft); }}

    .kpi-card__top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      inline-size: 100%;
    }}

    .kpi-card__badge {{
      inline-size: 1.95rem;
      block-size: 1.95rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
    }}

    .kpi-card__badge svg {{
      inline-size: 1rem;
      block-size: 1rem;
    }}

    .kpi-card__chev {{
      inline-size: 0.85rem;
      block-size: 0.85rem;
      color: #566885;
    }}

    .kpi-card__label {{
      font-size: 0.75rem;
      font-weight: 600;
      color: #495d7d;
    }}

    .kpi-card__value {{
      font-size: clamp(1.48rem, 7.6cqi, 1.78rem);
      font-weight: 800;
      line-height: 1.05;
      color: var(--ink-navy);
      margin-block-start: -0.22rem;
    }}

    .section-subtitle {{
      margin: 0.22rem 0 -0.15rem;
      font-size: 0.94rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .progress-card {{
      background: #ffffff;
      border-radius: 1rem;
      padding: 1.08rem 0.45rem 0.95rem;
      box-shadow: var(--shadow-card);
      overflow: hidden;
    }}

    .bars-viewport {{
      inline-size: 100%;
      overflow-x: auto;
      overscroll-behavior-x: contain;
      scrollbar-width: none;
      -webkit-overflow-scrolling: touch;
      cursor: grab;
    }}

    .bars-viewport::-webkit-scrollbar {{
      display: none;
    }}

    .bars-track {{
      display: flex;
      align-items: flex-end;
      inline-size: 100%;
    }}

    .bar-col {{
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
    }}

    .bar-Bubble {{
      position: relative;
      background: #171b24;
      color: #ffffff;
      font-size: 0.7rem;
      font-weight: 800;
      padding: 0.22rem 0.56rem;
      border-radius: 999px;
      line-height: 1.1;
      transition: opacity 500ms ease, transform 500ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .bar-Bubble::after {{
      content: "";
      position: absolute;
      inset-inline-start: 50%;
      inset-block-end: -0.22rem;
      transform: translateX(-50%);
      border-inline: 0.24rem solid transparent;
      border-block-start: 0.26rem solid #171b24;
    }}

    .bar-track {{
      inline-size: 2.8rem;
      max-inline-size: 100%;
      block-size: 9rem;
      border-radius: 999px;
      background: repeating-linear-gradient(
        -45deg,
        #f2f5fa,
        #f2f5fa 4px,
        #e9eef6 4px,
        #e9eef6 8px
      );
      display: flex;
      align-items: flex-end;
      padding: 0.16rem;
    }}

    .bar-fill {{
      inline-size: 100%;
      border-radius: 999px;
      transition: block-size 500ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .bar-fill--blue {{
      background: linear-gradient(180deg, #8ec0fb 0%, #98c7fc 100%);
    }}

    .bar-fill--yellow {{
      background: linear-gradient(180deg, #ffd16b 0%, #ffd87d 100%);
    }}

    .bar-fill--coral {{
      background: linear-gradient(180deg, #ff9b76 0%, #ffa887 100%);
    }}

    .bar-subject {{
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
    }}

    .action-banner-card {{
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
      margin-block-start: auto;
      min-inline-size: 0;
    }}

    .action-banner-card--yellow {{
      background: #fdf0c4;
    }}

    .action-banner-card__icon {{
      inline-size: 2.15rem;
      block-size: 2.15rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
      flex-shrink: 0;
    }}

    .action-banner-card__icon svg {{
      inline-size: 1.05rem;
      block-size: 1.05rem;
    }}

    .action-banner-card__body {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .action-banner-card__title {{
      font-size: 0.8rem;
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.2;
    }}

    .action-banner-card__sub {{
      font-size: 0.68rem;
      font-weight: 500;
      color: #5b6e8c;
      margin-block-start: 0.1rem;
    }}

    .action-banner-card--yellow .action-banner-card__sub {{
      color: #4f462c;
    }}

    .action-banner-card__go {{
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      background: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: var(--ink-navy);
      flex-shrink: 0;
    }}

    .action-banner-card__go svg {{
      inline-size: 0.9rem;
      block-size: 0.9rem;
    }}

    /* ==========================================================
       TAB 3: STUDENT ID LANYARD SCREEN
       ========================================================== */
    .phone-screen--student-id {{
      background: linear-gradient(180deg, #f6f8fc 0%, #f1f5fb 100%);
    }}

    .sid-body {{
      position: relative;
      flex: 1 1 auto;
      display: flex;
      flex-direction: column;
      padding: 0 1.05rem 0.95rem;
      min-inline-size: 0;
    }}

    .sid-top-stage {{
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      position: relative;
      padding-block-start: 1.15rem;
    }}

    .sid-back-btn {{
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
      z-index: 3;
    }}

    .sid-back-btn svg {{
      inline-size: 1.35rem;
      block-size: 1.35rem;
    }}

    .sid-heading {{
      margin: 0.8rem 0 0;
      font-size: clamp(1.48rem, 7.6cqi, 1.78rem);
      font-weight: 800;
      letter-spacing: -0.025em;
      color: var(--ink-navy);
      z-index: 3;
      inline-size: fit-content;
      max-inline-size: 46%;
    }}

    .sid-lanyard-rig {{
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      margin-block-start: -5.65rem;
      margin-block-end: 0.65rem;
      inline-size: 100%;
    }}

    .sid-lanyard-img {{
      inline-size: 30.5%;
      max-inline-size: 9.8rem;
      block-size: auto;
      margin-inline-start: 20%;
      z-index: 3;
      pointer-events: none;
      user-select: none;
    }}

    .sid-card-tilt-wrap {{
      inline-size: 55.5%;
      max-inline-size: 16.2rem;
      min-inline-size: 11.8rem;
      margin-block-start: -1.35rem;
      margin-inline-start: 4%;
      transform: rotate(5.75deg);
      transform-origin: 52% 4%;
      perspective: 1000px;
      z-index: 2;
      cursor: pointer;
    }}

    .sid-card-3d {{
      position: relative;
      inline-size: 100%;
      aspect-ratio: 252 / 420;
      transform-style: preserve-3d;
      transition: transform 0.58s cubic-bezier(0.22, 1, 0.36, 1);
      filter: drop-shadow(0 16px 24px rgba(14, 32, 68, 0.14));
    }}

    .sid-card-tilt-wrap.is-flipped .sid-card-3d {{
      transform: rotateY(180deg);
    }}

    .sid-card-face {{
      position: absolute;
      inset: 0;
      backface-visibility: hidden;
      -webkit-backface-visibility: hidden;
      border-radius: 0.95rem;
      overflow: clip;
    }}

    .sid-card-face--front img {{
      inline-size: 100%;
      block-size: 100%;
      object-fit: contain;
    }}

    .sid-card-face--back {{
      transform: rotateY(180deg);
      background: #ffffff;
      border: 1px solid #d9e3f2;
      padding: 1.5rem 0.9rem 0.9rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      text-align: center;
      color: var(--ink-navy);
    }}

    .sid-back-slot {{
      inline-size: 3.1rem;
      block-size: 0.72rem;
      border-radius: 999px;
      background: #eef3fa;
      border: 1px solid #d5e0f0;
      margin-inline: auto;
      margin-block-start: -0.65rem;
    }}

    .sid-back-title {{
      font-size: 0.66rem;
      font-weight: 800;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: #0e4fb8;
    }}

    .sid-back-box {{
      background: #f5f8fd;
      border-radius: 0.6rem;
      padding: 0.55rem;
      font-size: 0.62rem;
      line-height: 1.38;
      color: var(--ink-body);
    }}

    .sid-back-box strong {{
      display: block;
      color: var(--ink-navy);
      font-size: 0.66rem;
      margin-block-end: 0.12rem;
    }}

    .sid-back-note {{
      font-size: 0.55rem;
      line-height: 1.32;
      color: var(--ink-muted);
    }}

    .sid-footer-meta {{
      margin-block-start: auto;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.42rem;
      text-align: center;
    }}

    .sid-flip-hint {{
      margin: 0;
      font-size: 0.76rem;
      font-weight: 500;
      color: #8b96a8;
    }}

    .sid-enrolled-status {{
      margin: 0 0 0.45rem;
      font-size: 0.88rem;
      font-weight: 500;
      color: #2c3a52;
    }}

    .sid-qr-outline-btn {{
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
    }}

    /* ==========================================================
       TAB 4: REQUIREMENTS (3. Much Wider & Taller Arc, >= 24px Inner Gap!)
       ========================================================== */
    .gauge-card {{
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.85rem 0.5rem 1.05rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }}

    .req-gauge-wrap {{
      position: relative;
      inline-size: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}

    .req-gauge-svg {{
      inline-size: 100%;
      block-size: auto;
    }}

    /* Positioned inside the R=132 inner hollow so min distance to inner dots is ~34px (>= 24px!) */
    .req-gauge-caption {{
      margin-block-start: -4.45rem;
      max-inline-size: 11.2rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.16rem;
    }}

    .req-gauge-count {{
      font-size: 1.52rem;
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.05;
    }}

    .req-gauge-count span {{
      font-size: 0.72em;
      font-weight: 700;
    }}

    .req-gauge-title {{
      font-size: 0.68rem;
      font-weight: 700;
      color: var(--ink-body);
      line-height: 1.18;
    }}

    .req-gauge-sub {{
      font-size: 0.61rem;
      color: var(--ink-muted);
      line-height: 1.18;
    }}

    .checklist-card {{
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.35rem 0.82rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
    }}

    .checklist-row {{
      appearance: none;
      border: 0;
      background: transparent;
      inline-size: 100%;
      text-align: start;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.65rem;
      padding: 0.68rem 0;
      border-block-end: 1px solid #edf2f9;
      min-inline-size: 0;
    }}

    .checklist-row:last-child {{
      border-block-end: none;
    }}

    .checklist-row__icon {{
      inline-size: 1.85rem;
      block-size: 1.85rem;
      border-radius: 50%;
      background: #f4f7fc;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #364b70;
      flex-shrink: 0;
    }}

    .checklist-row__icon svg {{
      inline-size: 0.95rem;
      block-size: 0.95rem;
    }}

    .checklist-row__name {{
      flex: 1 1 auto;
      min-inline-size: 0;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--ink-navy);
    }}

    .checklist-row__status {{
      font-size: 0.68rem;
      font-weight: 700;
      flex-shrink: 0;
    }}

    .checklist-row__status--ok {{ color: var(--green-ok); }}
    .checklist-row__status--missing {{ color: var(--orange-miss); }}

    /* ==========================================================
       TAB 5: YOUR COUNCIL DUES ("JUICE" PANEL — photo-20261230-154331-8xlil5.jpg)
       ========================================================== */
    .council-card {{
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
    }}

    .council-card::after {{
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
    }}

    .council-card__month {{
      font-size: 0.68rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: rgba(226, 238, 255, 0.9);
      z-index: 1;
    }}

    .council-card__amount {{
      font-size: clamp(1.95rem, 9.8cqi, 2.35rem);
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 1.08;
      margin-block: 0.05rem 0.65rem;
      z-index: 1;
    }}

    .council-card__footer {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      z-index: 1;
    }}

    .council-card__student {{
      font-size: 0.8rem;
      font-weight: 700;
      color: #ffffff;
    }}

    .gcash-pay-btn {{
      appearance: none;
      border: 0;
      background: #ffffff;
      color: #0b51c9;
      border-radius: 999px;
      padding: 0.48rem 0.9rem;
      min-block-size: 2.15rem;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      font-size: 0.75rem;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 0 4px 12px rgba(0, 15, 60, 0.18);
      white-space: nowrap;
    }}

    .gcash-pay-btn svg {{
      inline-size: 1.1rem;
      block-size: 1.1rem;
      flex-shrink: 0;
    }}

    /* 5-Month Council Dues Stepper (Oct, Nov, Dec, Jan, Feb) */
    .dues-stepper-card {{
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.78rem 0.85rem 0.68rem;
      box-shadow: var(--shadow-card);
    }}

    .dues-stepper {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      position: relative;
    }}

    .dues-step {{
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
    }}

    .dues-step__seg {{
      flex: 1 1 0;
      block-size: 2px;
      background: #d7dfe9;
      margin-block-start: 0.64rem;
    }}

    .dues-step__seg.is-paid {{
      background: #0d2142;
    }}

    .dues-step__node {{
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
    }}

    .dues-step.is-paid .dues-step__node {{
      background: #0b1c38;
      border-color: #0b1c38;
      color: #ffffff;
    }}

    .dues-step.is-due .dues-step__node {{
      background: #ffffff;
      border-color: #d94a38;
    }}

    .dues-step__node svg {{
      inline-size: 0.76rem;
      block-size: 0.76rem;
    }}

    .dues-step__label {{
      font-size: 0.68rem;
      font-weight: 600;
      color: #7c899e;
    }}

    .dues-step.is-paid .dues-step__label {{
      color: var(--ink-navy);
      font-weight: 700;
    }}

    .dues-step.is-due .dues-step__label {{
      color: #d94a38;
      font-weight: 700;
    }}

    /* Receipts List */
    .receipt-row {{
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
    }}

    .receipt-row:last-child {{
      border-block-end: none;
    }}

    .receipt-row__icon {{
      inline-size: 2rem;
      block-size: 2rem;
      border-radius: 50%;
      background: #f1f6fd;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #1f3c6d;
      flex-shrink: 0;
    }}

    .receipt-row__icon svg {{
      inline-size: 1rem;
      block-size: 1rem;
    }}

    .receipt-row__body {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .receipt-row__date {{
      font-size: 0.8rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .receipt-row__ref {{
      font-size: 0.66rem;
      font-weight: 500;
      color: var(--ink-muted);
      margin-block-start: 0.08rem;
    }}

    .receipt-row__amt {{
      font-size: 0.82rem;
      font-weight: 800;
      color: var(--ink-navy);
      flex-shrink: 0;
    }}

    .receipt-row__chev {{
      inline-size: 0.82rem;
      block-size: 0.82rem;
      color: #4d5f7c;
      flex-shrink: 0;
    }}

    /* ==========================================================
       TAB 6: PROFILE ("Your Profile")
       ========================================================== */
    .profile-hero-card {{
      display: flex;
      align-items: center;
      gap: 0.72rem;
      background: #ffffff;
      border-radius: 1rem;
      padding: 0.88rem 0.85rem;
      box-shadow: var(--shadow-card);
      min-inline-size: 0;
    }}

    .profile-hero-card__avatar {{
      inline-size: 3.5rem;
      block-size: 3.5rem;
      border-radius: 50%;
      object-fit: cover;
      flex-shrink: 0;
    }}

    .profile-hero-card__info {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .profile-hero-card__name {{
      margin: 0;
      font-size: 0.92rem;
      font-weight: 800;
      color: var(--ink-navy);
      line-height: 1.2;
    }}

    .profile-hero-card__meta {{
      margin: 0.15rem 0 0;
      font-size: 0.66rem;
      font-weight: 500;
      color: var(--ink-muted);
    }}

    .edit-pill-btn {{
      appearance: none;
      border: 0;
      background: #e6f0fd;
      color: #1557c0;
      font-size: 0.7rem;
      font-weight: 700;
      padding: 0.36rem 0.78rem;
      min-block-size: 1.75rem;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      white-space: nowrap;
      cursor: pointer;
      flex-shrink: 0;
    }}

    .group-label {{
      margin: 0.15rem 0 -0.25rem;
      font-size: 0.76rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .list-group-card {{
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.22rem 0.75rem;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
    }}

    .list-item {{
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
    }}

    .list-item:last-child {{
      border-block-end: none;
    }}

    .list-item__icon {{
      inline-size: 1.65rem;
      block-size: 1.65rem;
      border-radius: 50%;
      background: #f4f7fc;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      color: #4a5e80;
      flex-shrink: 0;
    }}

    .list-item__icon svg {{
      inline-size: 0.86rem;
      block-size: 0.86rem;
    }}

    .list-item__content {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .list-item__kicker {{
      font-size: 0.58rem;
      font-weight: 500;
      color: var(--ink-muted);
      line-height: 1.1;
    }}

    .list-item__val {{
      font-size: 0.71rem;
      font-weight: 700;
      color: var(--ink-navy);
      line-height: 1.22;
      overflow-wrap: anywhere;
    }}

    .list-item__chev {{
      inline-size: 0.78rem;
      block-size: 0.78rem;
      color: #95a3b9;
      flex-shrink: 0;
    }}

    .logout-pill-btn {{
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
      margin-block-start: auto;
    }}

    .logout-pill-btn__circle {{
      inline-size: 1.65rem;
      block-size: 1.65rem;
      border-radius: 50%;
      background: #ffffff;
      color: var(--coral-text);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }}

    .logout-pill-btn__circle svg {{
      inline-size: 0.86rem;
      block-size: 0.86rem;
    }}

    /* ==========================================================
       6-BUTTON INTERACTIVE BOTTOM NAVBAR (BLUE CIRCLE ON PRESS)
       ========================================================== */
    .bottom-nav {{
      --active-idx: 0;
      position: relative;
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      align-items: end;
      background: #ffffff;
      padding: 0.42rem 0.12rem 0.48rem;
      margin-block-start: 0.5rem;
      box-shadow: 0 -4px 16px rgba(13, 35, 74, 0.055);
      z-index: 4;
    }}

    .bottom-nav__arch {{
      position: absolute;
      inset-block-start: -1.12rem;
      inset-inline-start: calc((var(--active-idx) + 0.5) * (100% / 6));
      transform: translateX(-50%);
      inline-size: 5rem;
      block-size: 1.18rem;
      pointer-events: none;
      filter: drop-shadow(0 -3px 5px rgba(13, 35, 74, 0.045));
      transition: inset-inline-start 0.3s cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .bottom-nav__item {{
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
    }}

    .bottom-nav__icon {{
      inline-size: 1.45rem;
      block-size: 1.45rem;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition:
        transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
        background-color 0.22s ease,
        box-shadow 0.22s ease,
        color 0.2s ease;
    }}

    .bottom-nav__icon svg {{
      inline-size: 1.2rem;
      block-size: 1.2rem;
    }}

    .bottom-nav__item.is-active .bottom-nav__icon {{
      inline-size: 2.58rem;
      block-size: 2.58rem;
      margin-block-start: -1.34rem;
      background: linear-gradient(180deg, #1364e2 0%, #094ec2 100%);
      color: #ffffff;
      box-shadow: 0 6px 14px rgba(11, 82, 205, 0.32);
    }}

    .bottom-nav__item.is-active .bottom-nav__icon svg {{
      inline-size: 1.26rem;
      block-size: 1.26rem;
    }}

    .bottom-nav__label {{
      font-size: clamp(7.5px, 2.2cqi, 10px);
      font-weight: 500;
      letter-spacing: -0.02em;
      line-height: 1.1;
      text-align: center;
      white-space: nowrap;
      color: #465775;
    }}

    .bottom-nav__item.is-active .bottom-nav__label {{
      color: var(--blue-brand);
      font-weight: 800;
    }}

    /* ==========================================================
       IN-APP SUB-PANELS (Full Drill-Down Views + admin1234 Teacher Sim)
       ========================================================== */
    .subpanel-overlay {{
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
    }}

    .subpanel-overlay.is-open {{
      display: flex;
    }}

    .subpanel-sheet {{
      inline-size: 100%;
      max-inline-size: 420px;
      block-size: 100dvh;
      max-block-size: 860px;
      background: #f6f8fc;
      display: flex;
      flex-direction: column;
      box-shadow: 0 22px 60px rgba(12, 28, 64, 0.16);
      overflow: hidden;
    }}

    @media (min-width: 641px) {{
      .subpanel-sheet {{
        block-size: 90dvh;
        border-radius: 1.45rem;
        border: 1px solid rgba(15, 35, 75, 0.08);
      }}
    }}

    .subpanel-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.6rem;
      padding: 0.85rem 1rem;
      background: #ffffff;
      border-block-end: 1px solid #e7edf7;
    }}

    .subpanel-back {{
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
    }}

    .subpanel-back svg {{
      inline-size: 0.95rem;
      block-size: 0.95rem;
    }}

    .subpanel-title {{
      margin: 0;
      font-size: 0.96rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .subpanel-tag {{
      background: var(--bento-dark);
      color: #ffffff;
      font-size: 0.62rem;
      font-weight: 800;
      padding: 0.2rem 0.52rem;
      border-radius: 999px;
      letter-spacing: 0.04em;
    }}

    .subpanel-content {{
      flex: 1 1 auto;
      overflow-y: auto;
      padding: 1rem;
      display: flex;
      flex-direction: column;
      gap: 0.85rem;
    }}

    /* ==========================================================
       VIBRANT CLIPFOLD-STYLE POP-UPS (PURE LIGHT BLUR — NO DARK BLUR!)
       ========================================================== */
    .vpopup-backdrop {{
      display: none;
      position: fixed;
      inset: 0;
      z-index: 90;
      /* PURE BLUR — NO DARK OVERLAY! */
      background: rgba(255, 255, 255, 0.24);
      backdrop-filter: blur(16px) saturate(1.12);
      -webkit-backdrop-filter: blur(16px) saturate(1.12);
      align-items: center;
      justify-content: center;
      padding: 1rem;
    }}

    .vpopup-backdrop.is-open {{
      display: flex;
    }}

    .vpopup-card {{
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
    }}

    @keyframes vpopIn {{
      from {{ opacity: 0; transform: scale(0.95) translateY(8px); }}
      to {{ opacity: 1; transform: scale(1) translateY(0); }}
    }}

    .vpopup-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }}

    .vpopup-brand {{
      display: flex;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.96rem;
      font-weight: 800;
      color: var(--ink-navy);
    }}

    .vpopup-pill-badge {{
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
    }}

    .vpopup-pill-badge span {{
      background: var(--bento-dark);
      color: #ffffff;
      border-radius: 999px;
      padding: 0.08rem 0.36rem;
      font-size: 0.58rem;
    }}

    .vpopup-close {{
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
    }}

    /* Clipfold Dark Banner Strip */
    .bento-dark-strip {{
      background: var(--bento-dark);
      color: #ffffff;
      border-radius: 0.95rem;
      padding: 0.72rem 0.82rem;
      display: flex;
      align-items: center;
      gap: 0.65rem;
    }}

    .bento-dark-strip__orb {{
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
    }}

    .bento-dark-strip__body {{
      flex: 1 1 auto;
      min-inline-size: 0;
    }}

    .bento-dark-strip__title {{
      font-size: 0.8rem;
      font-weight: 800;
    }}

    .bento-dark-strip__sub {{
      font-size: 0.64rem;
      color: rgba(255, 255, 255, 0.74);
      margin-block-start: 0.08rem;
    }}

    .bento-dark-strip__tag {{
      background: var(--bento-lime);
      color: #122000;
      font-size: 0.58rem;
      font-weight: 800;
      padding: 0.18rem 0.45rem;
      border-radius: 0.35rem;
      text-transform: uppercase;
      flex-shrink: 0;
    }}

    /* Clipfold Digit Counter Tiles */
    .bento-digits {{
      display: inline-flex;
      align-items: center;
      gap: 0.22rem;
    }}

    .bento-digit {{
      background: var(--bento-dark);
      color: var(--bento-lime);
      font-size: 0.92rem;
      font-weight: 800;
      padding: 0.18rem 0.42rem;
      border-radius: 0.35rem;
      font-variant-numeric: tabular-nums;
    }}

    /* Clipfold Vibrant 2-Column Bento Grid */
    .bento-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.58rem;
    }}

    .bento-tile {{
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
    }}

    .bento-tile:active {{
      transform: scale(0.98);
    }}

    .bento-tile--lime {{ background: var(--bento-lime); color: #162404; }}
    .bento-tile--peach {{ background: var(--bento-peach); color: #2f1606; }}
    .bento-tile--sky {{ background: var(--bento-sky); color: #082446; }}
    .bento-tile--lavender {{ background: var(--bento-lavender); color: #1c1447; }}
    .bento-tile--sand {{ background: var(--bento-sand); color: #26231c; }}

    .bento-tile__icon {{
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
    }}

    .bento-tile__title {{
      font-size: 0.8rem;
      font-weight: 800;
      line-height: 1.18;
    }}

    .bento-tile__sub {{
      font-size: 0.63rem;
      opacity: 0.82;
      line-height: 1.28;
    }}

    .bento-form-card {{
      background: #ffffff;
      border-radius: 0.95rem;
      padding: 0.85rem;
      border: 1px solid #e4ecf7;
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
    }}

    .bento-input-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
    }}

    .bento-input {{
      flex: 1 1 7rem;
      min-inline-size: 0;
      border: 1px solid #d5e0f0;
      border-radius: 0.58rem;
      padding: 0.48rem 0.68rem;
      font-size: 0.78rem;
      color: var(--ink-navy);
      background: #fbfcfe;
    }}

    .bento-action-btn {{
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
    }}

    .bento-action-btn--lime {{
      background: var(--bento-lime);
      color: #132200;
    }}

    .bento-action-btn--blue {{
      background: #0d5bd9;
      color: #ffffff;
    }}

    .toggle-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.6rem;
      padding-block: 0.45rem;
      border-block-end: 1px solid #eef2f9;
      font-size: 0.78rem;
      font-weight: 700;
    }}

    .toggle-row:last-child {{
      border-block-end: none;
    }}

    .pill-switch {{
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
    }}

    .pill-switch::after {{
      content: "";
      position: absolute;
      inset-block-start: 0.16rem;
      inset-inline-start: 0.18rem;
      inline-size: 1.1rem;
      block-size: 1.1rem;
      border-radius: 50%;
      background: #ffffff;
      transition: transform 0.18s ease;
    }}

    .pill-switch.is-on {{
      background: #1463e0;
    }}

    .pill-switch.is-on::after {{
      transform: translateX(1.1rem);
    }}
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
         SCREEN 1: SIGN IN (Type admin1234 for Teacher Simulation!)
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

      <div class="signin-hero">
        <img class="signin-hero__img" src="{b64['images']['login_hero_hi']}" alt="ACLC College Ormoc Campus Student" />
        <div class="signin-hero__atmosphere" aria-hidden="true"></div>
        <svg class="signin-hero__lines" viewBox="0 0 200 260" fill="none" stroke="#ffffff" stroke-width="1" aria-hidden="true">
          <path d="M24 18 L155 245 H-20 Z"/>
          <path d="M36 56 L138 245 H-10 Z"/>
        </svg>
        <div class="signin-black-notch">
          {aclc_logo_html("signin")}
        </div>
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
    </section>

    <!-- ========================================================
         TAB 1: HOME ("Your Day at ACLC")
         ======================================================== -->
    <section class="phone-screen is-current" id="screen-home" aria-label="Home screen">
      <div class="screen-body">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="{b64['images']['student_avatar']}" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Mabuhay,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          <div class="topbar-right">
            {aclc_logo_html("nav")}
            {bell_btn}
          </div>
        </div>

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

        <article class="promo-banner js-open-subpanel" data-subpanel="exams" role="button" tabindex="0" aria-label="Midterm Examinations, January 18 — View exam schedule">
          <img class="promo-banner__full-img" src="{b64['images']['midterm_full']}" alt="ACLC College students" />
          <div class="promo-banner__copy">
            <div class="promo-banner__title-row">
              <span class="promo-banner__cal" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3.5" y="4.5" width="17" height="16" rx="2.2"/>
                  <path d="M8 2.8v3.4M16 2.8v3.4M3.5 9.5h17"/>
                </svg>
              </span>
              <h3 class="promo-banner__heading">
                <span id="promo-banner-title">Midterm Examinations,</span>
                <span class="promo-banner__date" id="promo-banner-date">January 18</span>
              </h3>
            </div>
            <div class="promo-banner__rule" aria-hidden="true"></div>
            <p class="promo-banner__note" id="promo-banner-note">Don't forget to review<br/>your modules.</p>
          </div>
        </article>

        <div class="promo-dots" role="tablist" aria-label="Announcement slides">
          <button type="button" class="promo-dot-btn is-active" data-slide="0" aria-label="Slide 1"></button>
          <button type="button" class="promo-dot-btn" data-slide="1" aria-label="Slide 2"></button>
          <button type="button" class="promo-dot-btn" data-slide="2" aria-label="Slide 3"></button>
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
              <div class="mini-stat-card__sub" id="home-req-sub">1 missing</div>
            </div>
            <svg class="mini-stat-card__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
          </button>
        </div>
      </div>

      {bottom_nav('home')}
    </section>

    <!-- ========================================================
         TAB 2: ACADEMICS / GRADES ("Your Grades This Sem")
         ======================================================== -->
    <section class="phone-screen" id="screen-grades" aria-label="Grades screen">
      <div class="screen-body">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="{b64['images']['student_avatar']}" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          {bell_btn}
        </div>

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

        <button type="button" class="action-banner-card js-open-subpanel" data-subpanel="quizzes">
          <span class="action-banner-card__icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 6.5A2.5 2.5 0 0 1 5.5 4H12v15H5.5A2.5 2.5 0 0 0 3 21.5v-15Z"/>
              <path d="M21 6.5A2.5 2.5 0 0 0 18.5 4H12v15h6.5a2.5 2.5 0 0 1 2.5 2.5v-15Z"/>
            </svg>
          </span>
          <div class="action-banner-card__body">
            <div class="action-banner-card__title" id="upnext-quiz-title">Computer Programming</div>
            <div class="action-banner-card__sub" id="upnext-quiz-sub">Quiz 4 · Jan 8</div>
          </div>
          <span class="action-banner-card__go" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>
          </span>
        </button>
      </div>

      {bottom_nav('academics')}
    </section>

    <!-- ========================================================
         TAB 3: STUDENT ID LANYARD SCREEN
         ======================================================== -->
    <section class="phone-screen phone-screen--student-id" id="screen-student-id" aria-label="Student ID screen">
      <div class="sid-body">
        <div class="sid-top-stage">
          <button type="button" class="sid-back-btn" data-goto="screen-home" aria-label="Back to Home">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
              <path d="M19 12H5m6-6-6 6 6 6"/>
            </svg>
          </button>
          <h2 class="sid-heading">Student ID</h2>
        </div>

        <div class="sid-lanyard-rig">
          <img class="sid-lanyard-img" src="{b64['images']['lanyard_clasp']}" alt="ACLC blue lanyard and metal clasp" />
          <div class="sid-card-tilt-wrap" id="sid-card-flip" role="button" tabindex="0" aria-label="Student Identification Card — Tap card to flip">
            <div class="sid-card-3d">
              <div class="sid-card-face sid-card-face--front">
                <img src="{b64['images']['id_card_front']}" alt="ACLC College Student Identification Card — Juan Dela Cruz" />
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
          <p class="sid-flip-hint">Tap card to flip</p>
          <p class="sid-enrolled-status">2nd Sem 2026-2027, Enrolled</p>
          <button type="button" class="sid-qr-outline-btn" id="open-qr-popup">Show QR full screen</button>
        </div>
      </div>

      {bottom_nav('student-id')}
    </section>

    <!-- ========================================================
         TAB 4: REQUIREMENTS ("Your Requirements")
         ======================================================== -->
    <section class="phone-screen" id="screen-requirements" aria-label="Requirements screen">
      <div class="screen-body">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="{b64['images']['student_avatar']}" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          {bell_btn}
        </div>

        <h2 class="page-heading">Your<br/>Requirements</h2>

        <div class="gauge-card">
          <div class="req-gauge-wrap">
            {gauge_svg}
            <div class="req-gauge-caption" id="req-gauge-caption">
              <div class="req-gauge-count" id="req-gauge-count">4 <span>of</span> 5</div>
              <div class="req-gauge-title" id="req-gauge-title">Requirements Submitted</div>
              <div class="req-gauge-sub" id="req-gauge-sub">Almost there! 1 remaining.</div>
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
            <div class="action-banner-card__sub" id="req-upload-sub">Submit the remaining requirement</div>
          </div>
          <span class="action-banner-card__go" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>
          </span>
        </button>
      </div>

      {bottom_nav('requirements')}
    </section>

    <!-- ========================================================
         TAB 5: YOUR COUNCIL DUES ("JUICE" PANEL — photo-20261230-154331-8xlil5.jpg)
         ======================================================== -->
    <section class="phone-screen" id="screen-dues" aria-label="Council Dues screen">
      <div class="screen-body">
        <div class="app-topbar">
          <button type="button" class="user-greet" data-goto="screen-profile">
            <img class="user-greet__avatar" src="{b64['images']['student_avatar']}" alt="Juan Dela Cruz" />
            <div class="user-greet__text">
              <span class="user-greet__hello">Hello,</span>
              <span class="user-greet__name js-student-first">Juan</span>
            </div>
          </button>
          {bell_btn}
        </div>

        <h2 class="page-heading">Your Council<br/>Dues</h2>

        <article class="council-card">
          <div class="council-card__month" id="dues-active-month">JANUARY 2027</div>
          <div class="council-card__amount" id="dues-total-amount">₱50.00</div>
          <div class="council-card__footer">
            <span class="council-card__student js-student-full">Juan Dela Cruz</span>
            <button type="button" class="gcash-pay-btn" id="open-gcash-popup">
              <span>Pay with</span>
              <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <circle cx="11" cy="12" r="8" stroke="#0b51c9" stroke-width="2.1"/>
                <path d="M14.2 12H11v2.6h2.8a3.8 3.8 0 1 1-.9-4.5" stroke="#0b51c9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M19.8 8.8a6.2 6.2 0 0 1 0 6.4M22 7.4a8.8 8.8 0 0 1 0 9.2" stroke="#0b51c9" stroke-width="1.8" stroke-linecap="round"/>
              </svg>
              <span>GCash</span>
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

      {bottom_nav('dues')}
    </section>

    <!-- ========================================================
         TAB 6: PROFILE ("Your Profile")
         ======================================================== -->
    <section class="phone-screen" id="screen-profile" aria-label="Profile screen">
      <div class="screen-body">
        <div class="app-topbar">
          {aclc_logo_html("nav")}
          {bell_btn}
        </div>

        <h2 class="page-heading">Your Profile</h2>
        <p class="page-submeta"><span>BSIT · 2nd Year</span></p>

        <div class="profile-hero-card">
          <img class="profile-hero-card__avatar" src="{b64['images']['student_avatar']}" alt="Juan Dela Cruz" />
          <div class="profile-hero-card__info">
            <h3 class="profile-hero-card__name js-student-full">Juan Dela Cruz</h3>
            <p class="profile-hero-card__meta">2024-00123 · BSIT 2nd Year</p>
          </div>
          <button type="button" class="edit-pill-btn" id="edit-profile-btn">Edit</button>
        </div>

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

      {bottom_nav('profile')}
    </section>
  </main>

  <!-- ==========================================================
       DRILL-DOWN SUB-PANEL OVERLAY (Quizzes, Attendance, Teacher admin1234, etc.)
       ========================================================== -->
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

  <!-- ==========================================================
       VIBRANT CLIPFOLD-STYLE POP-UP (PURE LIGHT BLUR — NO DARK OVERLAY!)
       ========================================================== -->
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
    (function () {{
      /* ==========================================================
         2. EDITABLE PROGRESS CHART SUBJECT QUEUE
         Starts with 3 visible bars: Data Structures 92, Programming 88, Discrete Math 90.
         9 more sample subjects queued below. Every 5s alternates:
         ADD 1 (4 bars, newest 3 visible, oldest reachable by swiping, 500ms smooth)
         -> REMOVE OLDEST (back to 3 bars, 500ms smooth).
         ========================================================== */
      const INITIAL_PROGRESS_BARS = [
        {{ id: 's1', subject: 'Data Structures', score: 92, tone: 'blue' }},
        {{ id: 's2', subject: 'Programming', score: 88, tone: 'yellow' }},
        {{ id: 's3', subject: 'Discrete Math', score: 90, tone: 'coral' }}
      ];

      // Editable 9-subject queue
      const PROGRESS_SUBJECT_QUEUE = [
        {{ id: 'q1', subject: 'Web Systems', score: 94, tone: 'blue' }},
        {{ id: 'q2', subject: 'Database Mgmt', score: 89, tone: 'yellow' }},
        {{ id: 'q3', subject: 'Networking 1', score: 91, tone: 'coral' }},
        {{ id: 'q4', subject: 'OOP in Java', score: 87, tone: 'blue' }},
        {{ id: 'q5', subject: 'HCI Design', score: 95, tone: 'yellow' }},
        {{ id: 'q6', subject: 'OS Concepts', score: 90, tone: 'coral' }},
        {{ id: 'q7', subject: 'Info Assurance', score: 93, tone: 'blue' }},
        {{ id: 'q8', subject: 'System Analysis', score: 88, tone: 'yellow' }},
        {{ id: 'q9', subject: 'Capstone Prep', score: 96, tone: 'coral' }}
      ];

      /* ==========================================================
         SHARED REACTIVE PORTAL STATE (Mutated live by Student & admin1234 Teacher Sim!)
         ========================================================== */
      const state = {{
        isAdminSession: false,
        student: {{
          first: 'Juan',
          full: 'Juan Dela Cruz',
          email: 'juan.delacruz@aclc.edu.ph',
          phone: '+63 912 345 6789',
          address: 'Ormoc City',
          guardian: 'Maria Dela Cruz'
        }},
        attendancePct: 93,
        activeBars: INITIAL_PROGRESS_BARS.slice(),
        subjectQueue: PROGRESS_SUBJECT_QUEUE.slice(),
        nextPhaseIsAdd: true,
        isUserDraggingBars: false,
        requirements: [
          {{ id: 'form138', name: 'Form 138', submitted: true, note: 'Verified by Registrar · Aug 14, 2026' }},
          {{ id: 'goodmoral', name: 'Good Moral', submitted: true, note: 'Verified by SAO · Aug 14, 2026' }},
          {{ id: 'birthcert', name: 'Birth Certificate', submitted: true, note: 'PSA Copy on File · Aug 15, 2026' }},
          {{ id: 'photo2x2', name: '2x2 Photo', submitted: true, note: 'White background ID · Aug 15, 2026' }},
          {{ id: 'medcert', name: 'Medical Certificate', submitted: false, note: 'Campus Clinic clearance needed' }}
        ],
        duesMonths: [
          {{ key: 'Oct', full: 'OCTOBER 2026', amount: 50, status: 'paid', ref: '#014729', date: 'Oct 10, 2026' }},
          {{ key: 'Nov', full: 'NOVEMBER 2026', amount: 50, status: 'paid', ref: '#019482', date: 'Nov 12, 2026' }},
          {{ key: 'Dec', full: 'DECEMBER 2026', amount: 50, status: 'paid', ref: '#023812', date: 'Dec 15, 2026' }},
          {{ key: 'Jan', full: 'JANUARY 2027', amount: 50, status: 'due', ref: null, date: null }},
          {{ key: 'Feb', full: 'FEBRUARY 2027', amount: 50, status: 'upcoming', ref: null, date: null }}
        ],
        extraDuesItems: [],
        receipts: [
          {{ date: 'Dec 15, 2026', ref: '#023812', amount: 50, label: 'December Council Dues', channel: 'GCash' }},
          {{ date: 'Nov 12, 2026', ref: '#019482', amount: 50, label: 'November Council Dues', channel: 'GCash' }},
          {{ date: 'Oct 10, 2026', ref: '#014729', amount: 50, label: 'October Council Dues', channel: 'Cash · Council' }}
        ],
        quizzes: [
          {{ id: 'qz4', subject: 'Computer Programming', title: 'Quiz 4 · Arrays & Pointers', due: 'Jan 8', done: false }},
          {{ id: 'qz5', subject: 'Data Structures', title: 'Quiz 3 · Binary Trees', due: 'Jan 11', done: false }}
        ],
        promoSlides: [
          {{ title: 'Midterm Examinations,', date: 'January 18', note: "Don't forget to review<br/>your modules." }},
          {{ title: 'Council General Assembly,', date: 'January 12', note: 'Attendance is checked via<br/>your Student ID QR.' }},
          {{ title: 'IT Skills Olympics,', date: 'January 25', note: 'Register with the BSIT<br/>department coordinator.' }}
        ],
        daySchedules: {{
          'Mon, Dec 28': ['08:00 AM · Data Structures (Lab 2)', '10:30 AM · Discrete Math (Rm 204)'],
          'Tue, Dec 29': ['09:00 AM · Computer Programming (Lab 1)', '01:30 PM · GE Ethics (Rm 105)'],
          'Wed, Dec 30': ['08:30 AM · Data Structures Lecture', '01:00 PM · Student Council Clearance Hour', '03:00 PM · PE Rhythmic Activities'],
          'Thu, Dec 31': ['Holiday · Year-End Campus Break (Self-pace module review)'],
          'Fri, Jan 1': ["New Year's Day · No Classes"],
          'Sat, Jan 2': ['09:00 AM · Optional NSTP Community Immersion Log'],
          'Sun, Jan 3': ['Rest Day · Midterm Module Review']
        }},
        notifications: [
          {{ title: 'Midterm Permit Cleared', time: '2h ago', detail: 'You are cleared to take the January 18 Midterm Examinations.' }},
          {{ title: 'January Council Dues (₱50.00)', time: '1d ago', detail: 'Pay via GCash or present cash pass to your BSIT Council officer.' }},
          {{ title: '1 Requirement Remaining', time: '2d ago', detail: 'Upload your Medical Certificate before Finals clearance.' }}
        ],
        prefs: {{
          examAlerts: true,
          duesReminders: true,
          gradePosts: true,
          highContrastText: false,
          compactCards: false,
          twoFactorLogin: true,
          hideGradesPreview: false
        }}
      }};

      const params = new URLSearchParams(window.location.search);
      const toolbarBtns = document.querySelectorAll('.preview-toolbar__btn');
      const screens = document.querySelectorAll('.phone-screen');

      const SCREEN_TO_TAB = {{
        'screen-home': 0,
        'screen-grades': 1,
        'screen-student-id': 2,
        'screen-requirements': 3,
        'screen-dues': 4,
        'screen-profile': 5
      }};

      /* ==========================================================
         POP-UP & SUB-PANEL CONTROLLERS
         ========================================================== */
      const vpopupBackdrop = document.getElementById('vpopup-backdrop');
      const vpopupTitle = document.getElementById('vpopup-title');
      const vpopupChip = document.getElementById('vpopup-chip');
      const vpopupBody = document.getElementById('vpopup-body');
      const subpanelOverlay = document.getElementById('subpanel-overlay');
      const subpanelTitle = document.getElementById('subpanel-title');
      const subpanelTag = document.getElementById('subpanel-tag');
      const subpanelContent = document.getElementById('subpanel-content');

      function openPopup(title, chipText, htmlContent, onMount) {{
        vpopupTitle.textContent = title;
        vpopupChip.textContent = chipText || 'LIVE';
        vpopupBody.innerHTML = htmlContent;
        vpopupBackdrop.classList.add('is-open');
        if (typeof onMount === 'function') onMount(vpopupBody);
      }}

      function closePopup() {{
        vpopupBackdrop.classList.remove('is-open');
      }}

      document.getElementById('vpopup-close-btn').addEventListener('click', closePopup);
      vpopupBackdrop.addEventListener('click', (e) => {{
        if (e.target === vpopupBackdrop) closePopup();
      }});

      function openSubpanel(title, tag, htmlContent, onMount) {{
        subpanelTitle.textContent = title;
        subpanelTag.textContent = tag || 'ACLC';
        subpanelContent.innerHTML = htmlContent;
        subpanelOverlay.classList.add('is-open');
        if (typeof onMount === 'function') onMount(subpanelContent);
      }}

      function closeSubpanel() {{
        subpanelOverlay.classList.remove('is-open');
      }}

      document.getElementById('subpanel-close-btn').addEventListener('click', closeSubpanel);
      subpanelOverlay.addEventListener('click', (e) => {{
        if (e.target === subpanelOverlay) closeSubpanel();
      }});

      document.addEventListener('keydown', (e) => {{
        if (e.key === 'Escape') {{
          closePopup();
          closeSubpanel();
        }}
      }});

      /* ==========================================================
         6-BUTTON NAVIGATION & SCREEN SWITCHING
         ========================================================== */
      function syncNavHighlight(navEl, activeIdx) {{
        navEl.style.setProperty('--active-idx', String(activeIdx));
        navEl.querySelectorAll('.bottom-nav__item').forEach((item, idx) => {{
          const active = idx === activeIdx;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-current', active ? 'page' : 'false');
        }});
      }}

      function showScreen(screenId) {{
        document.body.setAttribute('data-view-mode', 'single');
        screens.forEach((s) => {{
          const match = s.id === screenId;
          s.classList.toggle('is-current', match);
          if (match && screenId in SCREEN_TO_TAB) {{
            const nav = s.querySelector('.bottom-nav');
            if (nav) syncNavHighlight(nav, SCREEN_TO_TAB[screenId]);
          }}
        }});
        toolbarBtns.forEach((b) => {{
          b.classList.toggle('is-selected', b.getAttribute('data-screen') === screenId);
        }});
      }}

      function showAll() {{
        document.body.setAttribute('data-view-mode', 'all');
        toolbarBtns.forEach((b) => {{
          b.classList.toggle('is-selected', b.getAttribute('data-mode') === 'all');
        }});
      }}

      if (params.get('audit') === '1') {{
        document.body.classList.add('is-clean-audit');
      }}
      if (params.get('mode') === 'all') {{
        showAll();
      }} else {{
        showScreen(params.get('screen') || 'screen-home');
      }}

      toolbarBtns.forEach((btn) => {{
        btn.addEventListener('click', () => {{
          if (btn.getAttribute('data-mode') === 'all') showAll();
          else showScreen(btn.getAttribute('data-screen'));
        }});
      }});

      document.querySelectorAll('.bottom-nav__item').forEach((btn) => {{
        btn.addEventListener('click', (e) => {{
          e.stopPropagation();
          const idx = Number(btn.getAttribute('data-nav-idx'));
          const target = btn.getAttribute('data-goto');
          const parentNav = btn.closest('.bottom-nav');
          if (parentNav) syncNavHighlight(parentNav, idx);
          if (document.body.getAttribute('data-view-mode') === 'single') {{
            showScreen(target);
          }} else {{
            const targetScreen = document.getElementById(target);
            if (targetScreen) targetScreen.scrollIntoView({{ behavior: 'smooth', inline: 'center', block: 'nearest' }});
          }}
        }});
      }});

      document.querySelectorAll('[data-goto]:not(.bottom-nav__item)').forEach((el) => {{
        el.addEventListener('click', () => {{
          showScreen(el.getAttribute('data-goto'));
        }});
      }});

      /* ==========================================================
         2. ANIMATED 5-SECOND PROGRESS BAR ENGINE (3 -> 4 SWIPEABLE -> 3)
         ========================================================== */
      const barsViewport = document.getElementById('bars-viewport');
      const barsTrack = document.getElementById('bars-track');

      function formatSubjectTwoLine(name) {{
        const parts = name.trim().split(/\\s+/);
        if (parts.length === 2) return `${{parts[0]}}<br/>${{parts[1]}}`;
        return name;
      }}

      function createBarNode(item, startZero) {{
        const col = document.createElement('div');
        col.className = 'bar-col';
        col.dataset.subject = item.subject;
        col.dataset.score = String(item.score);
        const initHeight = startZero ? '0%' : `${{Math.max(25, Math.min(100, item.score))}}%`;
        col.innerHTML = `
          <span class="bar-Bubble" style="${{startZero ? 'opacity:0;transform:translateY(8px);' : ''}}">${{item.score}}</span>
          <div class="bar-track">
            <div class="bar-fill bar-fill--${{item.tone}}" style="block-size:${{initHeight}};"></div>
          </div>
          <div class="bar-subject">${{formatSubjectTwoLine(item.subject)}}</div>
        `;
        col.addEventListener('click', () => {{
          openPopup(item.subject, `GRADE ${{item.score}}`, `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">${{item.score}}</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">${{item.subject}}</div>
                <div class="bento-dark-strip__sub">2nd Sem 2026–2027 · 3.0 Units · Standing: Passed</div>
              </div>
              <span class="bento-dark-strip__tag">TOP</span>
            </div>
            <div class="bento-grid">
              <div class="bento-tile bento-tile--lime" style="cursor:default;">
                <span class="bento-tile__icon">✓</span>
                <div class="bento-tile__title">Quizzes: ${{Math.min(100, item.score + 2)}}%</div>
                <div class="bento-tile__sub">All lab exercises submitted on time</div>
              </div>
              <div class="bento-tile bento-tile--sky" style="cursor:default;">
                <span class="bento-tile__icon">★</span>
                <div class="bento-tile__title">Labs: ${{Math.max(82, item.score - 1)}}%</div>
                <div class="bento-tile__sub">Hands-on coding &amp; Seatworks</div>
              </div>
            </div>
          `);
        }});
        return col;
      }}

      function animateScrollLeft(el, targetLeft, durationMs, onDone) {{
        const startLeft = el.scrollLeft;
        const delta = targetLeft - startLeft;
        if (Math.abs(delta) < 0.5) {{
          el.scrollLeft = targetLeft;
          if (onDone) onDone();
          return;
        }}
        const t0 = performance.now();
        function frame(now) {{
          const p = Math.min(1, (now - t0) / durationMs);
          const ease = 1 - Math.pow(1 - p, 3);
          el.scrollLeft = startLeft + delta * ease;
          if (p < 1) requestAnimationFrame(frame);
          else {{
            el.scrollLeft = targetLeft;
            if (onDone) onDone();
          }}
        }}
        requestAnimationFrame(frame);
      }}

      function renderInitialBars() {{
        barsTrack.innerHTML = '';
        state.activeBars.forEach((item) => {{
          barsTrack.appendChild(createBarNode(item, false));
        }});
        barsViewport.scrollLeft = 0;
        recalcAverage();
      }}

      function recalcAverage() {{
        const all = state.activeBars;
        if (!all.length) return;
        const avg = Math.round(all.reduce((acc, b) => acc + Number(b.score), 0) / all.length);
        const avgEl = document.getElementById('grades-avg-val');
        if (avgEl) avgEl.textContent = String(avg);
      }}

      function stepProgressCycle() {{
        if (state.isUserDraggingBars) return;
        const vpWidth = barsViewport.clientWidth;

        if (state.nextPhaseIsAdd) {{
          // Phase 1: Add 1 subject on the right -> 4 bars total (newest 3 visible, oldest swipeable on left)
          if (state.subjectQueue.length === 0) return;
          const nextItem = state.subjectQueue.shift();
          state.activeBars.push(nextItem);
          const newNode = createBarNode(nextItem, true);
          barsTrack.appendChild(newNode);
          recalcAverage();

          requestAnimationFrame(() => {{
            requestAnimationFrame(() => {{
              const fill = newNode.querySelector('.bar-fill');
              const bub = newNode.querySelector('.bar-Bubble');
              if (fill) fill.style.blockSize = `${{Math.max(25, Math.min(100, nextItem.score))}}%`;
              if (bub) {{
                bub.style.opacity = '1';
                bub.style.transform = 'translateY(0)';
              }}
              if (vpWidth > 0) {{
                const colW = vpWidth / 3;
                animateScrollLeft(barsViewport, colW, 500);
              }}
            }});
          }});
          state.nextPhaseIsAdd = false;
        }} else {{
          // Phase 2: Remove the oldest bar -> back to 3 bars smoothly (500ms)
          if (state.activeBars.length <= 3) {{
            state.nextPhaseIsAdd = true;
            return;
          }}
          const firstNode = barsTrack.firstElementChild;
          const removed = state.activeBars.shift();
          state.subjectQueue.push(removed);
          recalcAverage();

          if (!firstNode) {{
            state.nextPhaseIsAdd = true;
            return;
          }}

          const colW = vpWidth > 0 ? vpWidth / 3 : 0;
          firstNode.style.opacity = '0';
          if (vpWidth > 0 && barsViewport.scrollLeft < colW - 2) {{
            animateScrollLeft(barsViewport, colW, 500, () => {{
              firstNode.remove();
              barsViewport.scrollLeft = 0;
            }});
          }} else {{
            setTimeout(() => {{
              const prevScroll = barsViewport.scrollLeft;
              firstNode.remove();
              barsViewport.scrollLeft = Math.max(0, prevScroll - colW);
            }}, 500);
          }}
          state.nextPhaseIsAdd = true;
        }}
      }}

      // Pointer drag-to-swipe support for desktop & mobile touch
      let dragStartX = 0;
      let dragScrollStart = 0;
      barsViewport.addEventListener('pointerdown', (e) => {{
        if (e.pointerType === 'mouse' && e.button !== 0) return;
        state.isUserDraggingBars = true;
        dragStartX = e.clientX;
        dragScrollStart = barsViewport.scrollLeft;
      }});
      window.addEventListener('pointermove', (e) => {{
        if (!state.isUserDraggingBars) return;
        const dx = e.clientX - dragStartX;
        if (Math.abs(dx) > 4) barsViewport.scrollLeft = dragScrollStart - dx;
      }});
      window.addEventListener('pointerup', () => {{
        if (state.isUserDraggingBars) {{
          setTimeout(() => {{ state.isUserDraggingBars = false; }}, 800);
        }}
      }});

      renderInitialBars();
      setInterval(stepProgressCycle, 5000);

      /* ==========================================================
         3. REQUIREMENTS RENDERER (Updates Wide Dot Arc + Checklist Live!)
         ========================================================== */
      const REQ_ICONS = [
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5M9 14h6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="10" r="5"/><path d="m9.5 14.5-1 6 3.5-2 3.5 2-1-6"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3.5" width="14" height="17" rx="2"/><circle cx="12" cy="10" r="2.2"/><path d="M8.8 15.8c.7-1.4 1.8-2.1 3.2-2.1s2.5.7 3.2 2.1"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2.5"/><circle cx="9" cy="9" r="1.5"/><path d="m20 15-4.5-4.5L6 20"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M12 11v5m-2.5-2.5h5"/></svg>'
      ];

      function renderRequirements() {{
        const total = state.requirements.length;
        const subCount = state.requirements.filter((r) => r.submitted).length;
        const missing = total - subCount;
        const ratio = subCount / Math.max(1, total);

        document.getElementById('req-gauge-count').innerHTML = `${{subCount}} <span>of</span> ${{total}}`;
        document.getElementById('req-gauge-sub').textContent =
          missing === 0 ? 'All complete! Cleared for semester.' : `Almost there! ${{missing}} remaining.`;

        // Recolor wide arc SVG dots
        document.querySelectorAll('#req-gauge-svg .req-dot').forEach((dot) => {{
          const i = Number(dot.getAttribute('data-idx'));
          const cnt = Number(dot.getAttribute('data-total'));
          const t = i / Math.max(1, cnt - 1);
          const cutoff = Math.round(cnt * ratio);
          if (i < cutoff) {{
            dot.setAttribute('fill', t < 0.35 ? '#0d5bd9' : (t < 0.65 ? '#1a68e8' : '#2b76f0'));
          }} else {{
            dot.setAttribute('fill', '#d6dfec');
          }}
        }});

        // Home badges
        const badge = document.getElementById('home-req-badge');
        const homeSub = document.getElementById('home-req-sub');
        const uploadSub = document.getElementById('req-upload-sub');
        if (badge) badge.classList.toggle('is-hidden', missing === 0);
        if (homeSub) homeSub.textContent = missing === 0 ? 'All complete' : `${{missing}} missing`;
        if (uploadSub) uploadSub.textContent = missing === 0 ? 'All requirements submitted' : `Submit the remaining ${{missing === 1 ? 'requirement' : missing + ' requirements'}}`;

        const card = document.getElementById('req-checklist-card');
        card.innerHTML = '';
        state.requirements.forEach((req, idx) => {{
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'checklist-row';
          btn.innerHTML = `
            <span class="checklist-row__icon" aria-hidden="true">${{REQ_ICONS[idx % REQ_ICONS.length]}}</span>
            <span class="checklist-row__name">${{req.name}}</span>
            <span class="checklist-row__status ${{req.submitted ? 'checklist-row__status--ok' : 'checklist-row__status--missing'}}">${{req.submitted ? 'Submitted' : 'Missing'}}</span>
          `;
          btn.addEventListener('click', () => openRequirementPopup(req));
          card.appendChild(btn);
        }});
      }}

      function openRequirementPopup(req) {{
        openPopup(req.name, req.submitted ? 'VERIFIED' : 'ACTION', `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">${{req.submitted ? '✓' : '!'}}</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">${{req.name}}</div>
              <div class="bento-dark-strip__sub">${{req.note}}</div>
            </div>
            <span class="bento-dark-strip__tag">${{req.submitted ? 'OK' : 'DUE'}}</span>
          </div>
          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--lime" id="pop-req-submit">
              <span class="bento-tile__icon">↑</span>
              <div class="bento-tile__title">${{req.submitted ? 'Re-upload Copy' : 'Upload PDF / JPG'}}</div>
              <div class="bento-tile__sub">Instant registrar digital stamp</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lavender" id="pop-req-clinic">
              <span class="bento-tile__icon">?</span>
              <div class="bento-tile__title">Registrar Guide</div>
              <div class="bento-tile__sub">Window 2 · Mon–Fri 8AM–5PM</div>
            </button>
          </div>
        `, (root) => {{
          root.querySelector('#pop-req-submit').addEventListener('click', () => {{
            req.submitted = true;
            req.note = 'Uploaded via Student Portal · Dec 30, 2026';
            renderRequirements();
            closePopup();
          }});
          root.querySelector('#pop-req-clinic').addEventListener('click', () => {{
            closePopup();
            openSubpanel('Registrar & Clearance Guide', 'GUIDE', `
              <div class="bento-form-card">
                <strong>Original Copy Submission</strong>
                <p style="margin:0;font-size:0.76rem;color:var(--ink-muted);line-height:1.45;">
                  Digital uploads grant provisional clearance within 24 hours. Bring physical originals to ACLC Ormoc Registrar Window 2 before Finals week.
                </p>
              </div>
            `);
          }});
        }});
      }}

      document.getElementById('req-upload-btn').addEventListener('click', () => {{
        const missingReq = state.requirements.find((r) => !r.submitted) || state.requirements[state.requirements.length - 1];
        openRequirementPopup(missingReq);
      }});

      renderRequirements();

      /* ==========================================================
         YOUR COUNCIL DUES ("JUICE" PANEL) + GCASH VIBRANT POP-UP
         ========================================================== */
      function computePendingDues() {{
        const monthDue = state.duesMonths.filter((m) => m.status === 'due');
        const extraDue = state.extraDuesItems.filter((x) => !x.paid);
        const total = monthDue.reduce((s, m) => s + m.amount, 0) + extraDue.reduce((s, x) => s + x.amount, 0);
        const headline = extraDue.length
          ? `${{monthDue[0] ? monthDue[0].full : 'COUNCIL DUES'}} + ${{extraDue.length}} FEE`
          : (monthDue[0] ? monthDue[0].full : 'ALL COUNCIL DUES PAID');
        return {{ total, headline, monthDue, extraDue }};
      }}

      function renderDues() {{
        const info = computePendingDues();
        document.getElementById('dues-active-month').textContent = info.headline;
        document.getElementById('dues-total-amount').textContent = `₱${{info.total.toFixed(2)}}`;

        const stepper = document.getElementById('dues-stepper');
        stepper.innerHTML = '';
        state.duesMonths.forEach((m, idx) => {{
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = `dues-step ${{m.status === 'paid' ? 'is-paid' : (m.status === 'due' ? 'is-due' : '')}}`;
          btn.innerHTML = `
            <span class="dues-step__node">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5L20 7"/></svg>
            </span>
            <span class="dues-step__label">${{m.key}}</span>
          `;
          btn.addEventListener('click', () => {{
            openPopup(`${{m.full}} Council Due`, m.status.toUpperCase(), `
              <div class="bento-dark-strip">
                <span class="bento-dark-strip__orb">₱</span>
                <div class="bento-dark-strip__body">
                  <div class="bento-dark-strip__title">${{m.full}} · ₱${{m.amount.toFixed(2)}}</div>
                  <div class="bento-dark-strip__sub">${{m.status === 'paid' ? 'Paid on ' + m.date + ' (' + m.ref + ')' : (m.status === 'due' ? 'Currently due this month' : 'Upcoming monthly council fee')}}</div>
                </div>
                <span class="bento-dark-strip__tag">${{m.status}}</span>
              </div>
              ${{m.status !== 'paid' ? '<button type="button" class="bento-action-btn bento-action-btn--blue" id="pay-this-month-btn">Pay ₱' + m.amount.toFixed(2) + ' with GCash</button>' : ''}}
            `, (root) => {{
              const payBtn = root.querySelector('#pay-this-month-btn');
              if (payBtn) {{
                payBtn.addEventListener('click', () => {{
                  m.status = 'paid';
                  m.date = 'Dec 30, 2026';
                  m.ref = '#0' + Math.floor(24100 + Math.random() * 8900);
                  state.receipts.unshift({{
                    date: m.date,
                    ref: m.ref,
                    amount: m.amount,
                    label: `${{m.full}} Council Dues`,
                    channel: 'GCash'
                  }});
                  const nextUp = state.duesMonths.find((x) => x.status === 'upcoming');
                  if (nextUp && !state.duesMonths.some((x) => x.status === 'due')) {{
                    nextUp.status = 'due';
                  }}
                  renderDues();
                  closePopup();
                }});
              }}
            }});
          }});
          stepper.appendChild(btn);
          if (idx < state.duesMonths.length - 1) {{
            const seg = document.createElement('span');
            seg.className = `dues-step__seg ${{m.status === 'paid' ? 'is-paid' : ''}}`;
            seg.setAttribute('aria-hidden', 'true');
            stepper.appendChild(seg);
          }}
        }});

        const rList = document.getElementById('dues-receipts-list');
        rList.innerHTML = '';
        state.receipts.slice(0, 5).forEach((r) => {{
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
              <div class="receipt-row__date">${{r.date}}</div>
              <div class="receipt-row__ref">Ref: ${{r.ref}}</div>
            </div>
            <span class="receipt-row__amt">₱${{r.amount.toFixed(2)}}</span>
            <svg class="receipt-row__chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>
          `;
          row.addEventListener('click', () => {{
            openPopup('Official Council Receipt', 'PAID', `
              <div class="bento-dark-strip">
                <span class="bento-dark-strip__orb">✓</span>
                <div class="bento-dark-strip__body">
                  <div class="bento-dark-strip__title">₱${{r.amount.toFixed(2)}} · ${{r.channel || 'GCash'}}</div>
                  <div class="bento-dark-strip__sub">${{r.label || 'Student Council Dues'}}</div>
                </div>
                <span class="bento-dark-strip__tag">${{r.ref}}</span>
              </div>
              <div class="bento-grid">
                <div class="bento-tile bento-tile--sky" style="cursor:default;">
                  <span class="bento-tile__icon">📅</span>
                  <div class="bento-tile__title">${{r.date}}</div>
                  <div class="bento-tile__sub">Timestamp verified by SSC Treasurer</div>
                </div>
                <div class="bento-tile bento-tile--sand" style="cursor:default;">
                  <span class="bento-tile__icon">ID</span>
                  <div class="bento-tile__title">${{state.student.full}}</div>
                  <div class="bento-tile__sub">BSIT 2nd Year · Ormoc</div>
                </div>
              </div>
            `);
          }});
          rList.appendChild(row);
        }});
      }}

      document.getElementById('open-gcash-popup').addEventListener('click', () => {{
        const info = computePendingDues();
        const digits = String(Math.round(info.total)).padStart(3, '0').split('');
        openPopup('GCash Express Checkout', 'GCASH', `
          <div style="display:flex;align-items:center;justify-content:space-between;gap:0.5rem;">
            <div>
              <div style="font-size:0.65rem;font-weight:700;color:var(--ink-muted);text-transform:uppercase;">Amount Due (PHP)</div>
              <div class="bento-digits" style="margin-block-start:0.2rem;">
                ${{digits.map((d) => `<span class="bento-digit">${{d}}</span>`).join('')}}
                <span style="font-size:0.8rem;font-weight:800;margin-inline-start:0.2rem;">.00 PHP</span>
              </div>
            </div>
            <span style="font-size:0.68rem;font-weight:700;color:#0b51c9;background:#e8f1ff;padding:0.28rem 0.6rem;border-radius:999px;">0% Fee</span>
          </div>
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">G</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">ACLC Ormoc Student Council</div>
              <div class="bento-dark-strip__sub">${{info.headline}} · ${{state.student.phone}}</div>
            </div>
            <span class="bento-dark-strip__tag">INSTANT</span>
          </div>
          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--lime" id="confirm-gcash-now">
              <span class="bento-tile__icon">⚡</span>
              <div class="bento-tile__title">Pay ₱${{info.total.toFixed(2)}} Now</div>
              <div class="bento-tile__sub">Auto-post receipt &amp; tick stepper</div>
            </button>
            <button type="button" class="bento-tile bento-tile--peach" id="open-cash-instead">
              <span class="bento-tile__icon">₱</span>
              <div class="bento-tile__title">Pay Cash Instead</div>
              <div class="bento-tile__sub">Open Council officer pass</div>
            </button>
          </div>
        `, (root) => {{
          root.querySelector('#confirm-gcash-now').addEventListener('click', () => {{
            if (info.total <= 0) {{
              closePopup();
              return;
            }}
            const ref = '#0' + Math.floor(25000 + Math.random() * 7000);
            state.duesMonths.forEach((m) => {{
              if (m.status === 'due') {{
                m.status = 'paid';
                m.date = 'Dec 30, 2026';
                m.ref = ref;
              }}
            }});
            state.extraDuesItems.forEach((x) => {{ x.paid = true; }});
            state.receipts.unshift({{
              date: 'Dec 30, 2026',
              ref,
              amount: info.total,
              label: info.headline,
              channel: 'GCash'
            }});
            renderDues();
            closePopup();
          }});
          root.querySelector('#open-cash-instead').addEventListener('click', () => {{
            closePopup();
            launchSubpanelByKey('cash-council');
          }});
        }});
      }});

      renderDues();

      /* ==========================================================
         HOME INTERACTIONS (Promo Dots, Calendar Days, Search, Student ID QR)
         ========================================================== */
      document.querySelectorAll('.promo-dot-btn').forEach((dot) => {{
        dot.addEventListener('click', () => {{
          const idx = Number(dot.getAttribute('data-slide'));
          const slide = state.promoSlides[idx];
          if (!slide) return;
          document.querySelectorAll('.promo-dot-btn').forEach((d, i) => d.classList.toggle('is-active', i === idx));
          document.getElementById('promo-banner-title').textContent = slide.title;
          document.getElementById('promo-banner-date').textContent = slide.date;
          document.getElementById('promo-banner-note').innerHTML = slide.note;
        }});
      }});

      document.querySelectorAll('.week-day').forEach((dayBtn) => {{
        dayBtn.addEventListener('click', () => {{
          document.querySelectorAll('.week-day').forEach((b) => b.classList.remove('is-today'));
          dayBtn.classList.add('is-today');
          const dayKey = dayBtn.getAttribute('data-day');
          const items = state.daySchedules[dayKey] || ['No scheduled classes'];
          openPopup(dayKey, 'SCHEDULE', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">${{dayBtn.querySelector('.week-day__num').textContent}}</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">BSIT 2nd Year Schedule</div>
                <div class="bento-dark-strip__sub">${{items.length}} campus item(s)</div>
              </div>
              <span class="bento-dark-strip__tag">DAY</span>
            </div>
            <div style="display:flex;flex-direction:column;gap:0.45rem;">
              ${{items.map((it, i) => `
                <div class="bento-tile ${{i % 2 === 0 ? 'bento-tile--sky' : 'bento-tile--lavender'}}" style="cursor:default;padding:0.65rem 0.78rem;">
                  <div class="bento-tile__title">${{it}}</div>
                </div>
              `).join('')}}
            </div>
          `);
        }});
      }});

      document.getElementById('portal-search-form').addEventListener('submit', (e) => {{
        e.preventDefault();
        const q = (document.getElementById('portal-search-input').value || '').trim().toLowerCase();
        openPopup(q ? `Search: "${{q}}"` : 'Quick Portal Jump', 'FIND', `
          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--sky" data-jump="screen-grades">
              <span class="bento-tile__icon">90</span>
              <div class="bento-tile__title">Grades &amp; GWA</div>
              <div class="bento-tile__sub">Progress bars &amp; grade slip</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lime" data-jump="screen-dues">
              <span class="bento-tile__icon">₱</span>
              <div class="bento-tile__title">Council Dues</div>
              <div class="bento-tile__sub">GCash &amp; official receipts</div>
            </button>
            <button type="button" class="bento-tile bento-tile--peach" data-jump="screen-requirements">
              <span class="bento-tile__icon">4/5</span>
              <div class="bento-tile__title">Requirements</div>
              <div class="bento-tile__sub">Form 138 &amp; Medical Cert</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lavender" data-jump="screen-student-id">
              <span class="bento-tile__icon">ID</span>
              <div class="bento-tile__title">Student ID</div>
              <div class="bento-tile__sub">Digital lanyard &amp; gate QR</div>
            </button>
          </div>
        `, (root) => {{
          root.querySelectorAll('[data-jump]').forEach((b) => {{
            b.addEventListener('click', () => {{
              closePopup();
              showScreen(b.getAttribute('data-jump'));
            }});
          }});
        }});
      }});

      // Student ID 3D Flip + Vibrant Light-Blur Full-Screen QR Pop-up
      const flipCard = document.getElementById('sid-card-flip');
      if (flipCard) {{
        const toggleFlip = () => flipCard.classList.toggle('is-flipped');
        flipCard.addEventListener('click', toggleFlip);
        flipCard.addEventListener('keydown', (e) => {{
          if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); toggleFlip(); }}
        }});
      }}

      document.getElementById('open-qr-popup').addEventListener('click', () => {{
        openPopup('Campus Gate QR Pass', 'ACTIVE', `
          <div class="bento-dark-strip">
            <span class="bento-dark-strip__orb">QR</span>
            <div class="bento-dark-strip__body">
              <div class="bento-dark-strip__title">${{state.student.full}}</div>
              <div class="bento-dark-strip__sub">ID No. 2026-00123 · 2nd Sem Enrolled</div>
            </div>
            <span class="bento-dark-strip__tag">VALID</span>
          </div>
          <div style="inline-size:11.8rem;block-size:11.8rem;margin:0.25rem auto;padding:0.6rem;border-radius:1rem;border:1.5px solid #dce5f4;background:#fff;">
            {qr_svg}
          </div>
          <div style="text-align:center;font-size:0.7rem;color:var(--ink-muted);">Present at ACLC Ormoc Main Gate or Library Turnstile</div>
        `);
      }});

      /* ==========================================================
         PROFILE EDITING & SIGN-IN / ADMIN1234 SIMULATION
         ========================================================== */
      function syncProfileDOM() {{
        document.querySelectorAll('.js-student-first').forEach((el) => {{ el.textContent = state.student.first; }});
        document.querySelectorAll('.js-student-full').forEach((el) => {{ el.textContent = state.student.full; }});
        document.querySelectorAll('.js-email-val').forEach((el) => {{ el.textContent = state.student.email; }});
        document.querySelectorAll('.js-phone-val').forEach((el) => {{ el.textContent = state.student.phone; }});
        document.querySelectorAll('.js-address-val').forEach((el) => {{ el.textContent = state.student.address; }});
        document.querySelectorAll('.js-guardian-val').forEach((el) => {{ el.textContent = state.student.guardian; }});
      }}

      document.getElementById('edit-profile-btn').addEventListener('click', () => {{
        openPopup('Edit Student Profile', 'PROFILE', `
          <form id="edit-profile-form" style="display:flex;flex-direction:column;gap:0.5rem;">
            <input class="bento-input" name="full" value="${{state.student.full}}" placeholder="Full Name" />
            <input class="bento-input" name="email" value="${{state.student.email}}" placeholder="Email" />
            <input class="bento-input" name="phone" value="${{state.student.phone}}" placeholder="Phone" />
            <input class="bento-input" name="address" value="${{state.student.address}}" placeholder="Address" />
            <input class="bento-input" name="guardian" value="${{state.student.guardian}}" placeholder="Guardian" />
            <button type="submit" class="bento-action-btn bento-action-btn--lime">Save Changes</button>
          </form>
        `, (root) => {{
          root.querySelector('#edit-profile-form').addEventListener('submit', (e) => {{
            e.preventDefault();
            const fd = new FormData(e.target);
            state.student.full = (fd.get('full') || state.student.full).trim();
            state.student.first = state.student.full.split(' ')[0] || 'Juan';
            state.student.email = (fd.get('email') || state.student.email).trim();
            state.student.phone = (fd.get('phone') || state.student.phone).trim();
            state.student.address = (fd.get('address') || state.student.address).trim();
            state.student.guardian = (fd.get('guardian') || state.student.guardian).trim();
            syncProfileDOM();
            closePopup();
          }});
        }});
      }});

      document.querySelectorAll('.js-edit-info').forEach((row) => {{
        row.addEventListener('click', () => {{
          const field = row.getAttribute('data-field');
          const label = row.getAttribute('data-label');
          openPopup(`Update ${{label}}`, 'INFO', `
            <form id="single-field-form" style="display:flex;flex-direction:column;gap:0.55rem;">
              <input class="bento-input" name="val" value="${{state.student[field] || ''}}" />
              <button type="submit" class="bento-action-btn bento-action-btn--blue">Save ${{label}}</button>
            </form>
          `, (root) => {{
            root.querySelector('#single-field-form').addEventListener('submit', (e) => {{
              e.preventDefault();
              const v = new FormData(e.target).get('val');
              if (v && String(v).trim()) {{
                state.student[field] = String(v).trim();
                syncProfileDOM();
              }}
              closePopup();
            }});
          }});
        }});
      }});

      document.getElementById('signin-menu-btn').addEventListener('click', () => {{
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
        `, (root) => {{
          root.querySelector('#quick-fill-admin').addEventListener('click', () => {{
            closePopup();
            activateTeacherAdmin();
          }});
          root.querySelector('#quick-fill-juan').addEventListener('click', () => {{
            closePopup();
            showScreen('screen-home');
          }});
        }});
      }});

      document.getElementById('forgot-pw-btn').addEventListener('click', () => {{
        openPopup('Reset Portal Password', 'RECOVERY', `
          <form id="reset-pw-form" style="display:flex;flex-direction:column;gap:0.55rem;">
            <p style="margin:0;font-size:0.74rem;color:var(--ink-muted);">Enter your Student ID or @aclc.edu.ph email to receive a one-time reset code.</p>
            <input class="bento-input" placeholder="2024-00123 or email" required />
            <button type="submit" class="bento-action-btn bento-action-btn--blue">Send Reset Link</button>
          </form>
        `, (root) => {{
          root.querySelector('#reset-pw-form').addEventListener('submit', (e) => {{
            e.preventDefault();
            vpopupBody.innerHTML = `<div class="bento-tile bento-tile--lime" style="cursor:default;"><div class="bento-tile__title">Reset link sent!</div><div class="bento-tile__sub">Check juan.delacruz@aclc.edu.ph or visit MIS Office Rm 102.</div></div>`;
          }});
        }});
      }});

      const pwBtn = document.getElementById('toggle-pw');
      const pwInput = document.getElementById('password-input');
      if (pwBtn && pwInput) {{
        pwBtn.addEventListener('click', () => {{
          pwInput.type = pwInput.type === 'password' ? 'text' : 'password';
        }});
      }}

      document.getElementById('signin-form').addEventListener('submit', (e) => {{
        e.preventDefault();
        const sidVal = (document.getElementById('student-id-input').value || '').trim().toLowerCase();
        const pwVal = (document.getElementById('password-input').value || '').trim().toLowerCase();
        if (sidVal === 'admin1234' || pwVal === 'admin1234') {{
          activateTeacherAdmin();
        }} else {{
          showScreen('screen-home');
        }}
      }});

      document.getElementById('logout-btn').addEventListener('click', () => {{
        state.isAdminSession = false;
        document.body.classList.remove('is-admin-session');
        showScreen('screen-signin');
      }});

      document.getElementById('reopen-teacher-panel').addEventListener('click', () => {{
        activateTeacherAdmin();
      }});

      /* ==========================================================
         SUB-PANELS & ADMIN1234 TEACHER / COUNCIL SIMULATOR
         ========================================================== */
      function activateTeacherAdmin() {{
        state.isAdminSession = true;
        document.body.classList.add('is-admin-session');
        openSubpanel('Teacher & Council Simulator', 'ADMIN1234', '', (container) => {{
          renderTeacherSimulator(container);
        }});
      }}

      function renderTeacherSimulator(container) {{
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
              <span class="bento-tile__icon">₱</span>
              <div class="bento-tile__title">Dues: ₱${{duesInfo.total.toFixed(0)}}</div>
              <div class="bento-tile__sub">${{duesInfo.monthDue.length + duesInfo.extraDue.length}} active unpaid item(s)</div>
            </div>
            <div class="bento-tile bento-tile--lime" style="cursor:default;">
              <span class="bento-tile__icon">★</span>
              <div class="bento-tile__title">${{state.activeBars.length + state.subjectQueue.length}} Subjects</div>
              <div class="bento-tile__sub">Reqs: ${{subReqs}}/${{state.requirements.length}} · Quizzes: ${{state.quizzes.filter(q=>!q.done).length}}</div>
            </div>
          </div>

          <!-- 1. Add Council Dues ("Juice") Simulator -->
          <div class="bento-form-card">
            <div style="display:flex;align-items:center;justify-content:space-between;">
              <strong style="font-size:0.84rem;">1. Council Dues ("Juice") Controls</strong>
              <span style="font-size:0.68rem;color:#0d5bd9;font-weight:700;">Total Due: ₱${{duesInfo.total.toFixed(2)}}</span>
            </div>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-dues-label" value="FEB 2027 COUNCIL FEE" placeholder="Fee Label" />
              <input class="bento-input" id="sim-dues-amt" type="number" min="10" step="5" value="50" style="max-inline-size:5.8rem;" />
              <input class="bento-input" id="sim-dues-qty" type="number" min="1" max="10" value="1" style="max-inline-size:4.4rem;" title="How many dues to add" />
            </div>
            <div class="bento-input-row">
              <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-add-dues-btn" style="flex:1;">+ Add Council Due(s)</button>
              <button type="button" class="bento-action-btn bento-action-btn--lime" id="sim-mark-cash-btn">Mark All Paid</button>
            </div>
          </div>

          <!-- 2. Add Subject Grade to Animated Progress Chart -->
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">2. Publish Grade to Progress Chart</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-sub-name" placeholder="e.g. Mobile Dev" value="Mobile Dev" />
              <input class="bento-input" id="sim-sub-score" type="number" min="65" max="100" value="95" style="max-inline-size:5.2rem;" />
            </div>
            <button type="button" class="bento-action-btn" id="sim-push-grade-btn">Push Subject to Progress Queue</button>
          </div>

          <!-- 3. Toggle Student Requirements Clearance -->
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">3. Toggle Requirement Clearance (${{subReqs}} of ${{state.requirements.length}})</strong>
            <div>
              ${{state.requirements.map((r, idx) => `
                <div class="toggle-row">
                  <span>${{r.name}}</span>
                  <button type="button" class="pill-switch ${{r.submitted ? 'is-on' : ''}}" data-req-toggle="${{idx}}" aria-label="Toggle ${{r.name}}"></button>
                </div>
              `).join('')}}
            </div>
          </div>

          <!-- 4. Post New Quiz -->
          <div class="bento-form-card">
            <strong style="font-size:0.84rem;">4. Post Quiz to Student Feed</strong>
            <div class="bento-input-row">
              <input class="bento-input" id="sim-quiz-subj" value="Discrete Math" placeholder="Subject" />
              <input class="bento-input" id="sim-quiz-title" value="Quiz 5 · Graph Theory" placeholder="Quiz Title" />
            </div>
            <button type="button" class="bento-action-btn bento-action-btn--blue" id="sim-add-quiz-btn">+ Post Quiz</button>
          </div>

          <div class="bento-grid">
            <button type="button" class="bento-tile bento-tile--peach" id="sim-preview-dues">
              <span class="bento-tile__icon">→</span>
              <div class="bento-tile__title">Preview Dues Tab</div>
              <div class="bento-tile__sub">See updated ₱ balance live</div>
            </button>
            <button type="button" class="bento-tile bento-tile--lavender" id="sim-preview-grades">
              <span class="bento-tile__icon">→</span>
              <div class="bento-tile__title">Preview Grades Tab</div>
              <div class="bento-tile__sub">Watch animated progress bars</div>
            </button>
          </div>
        `;

        container.querySelector('#sim-add-dues-btn').addEventListener('click', () => {{
          const lbl = (container.querySelector('#sim-dues-label').value || 'COUNCIL FEE').trim().toUpperCase();
          const amt = Math.max(5, Number(container.querySelector('#sim-dues-amt').value) || 50);
          const qty = Math.max(1, Math.min(12, Number(container.querySelector('#sim-dues-qty').value) || 1));
          for (let i = 0; i < qty; i++) {{
            const upMonth = state.duesMonths.find((m) => m.status === 'upcoming');
            if (upMonth) {{
              upMonth.status = 'due';
              upMonth.amount = amt;
            }} else {{
              state.extraDuesItems.push({{ label: qty > 1 ? `${{lbl}} #${{i + 1}}` : lbl, amount: amt, paid: false }});
            }}
          }}
          renderDues();
          renderTeacherSimulator(container);
        }});

        container.querySelector('#sim-mark-cash-btn').addEventListener('click', () => {{
          const info = computePendingDues();
          if (info.total > 0) {{
            const ref = '#0' + Math.floor(31000 + Math.random() * 8000);
            state.duesMonths.forEach((m) => {{ if (m.status === 'due') {{ m.status = 'paid'; m.date = 'Dec 30, 2026'; m.ref = ref; }} }});
            state.extraDuesItems.forEach((x) => {{ x.paid = true; }});
            state.receipts.unshift({{ date: 'Dec 30, 2026', ref, amount: info.total, label: 'Cash Cleared by Teacher/Council', channel: 'Cash · Council' }});
            renderDues();
            renderTeacherSimulator(container);
          }}
        }});

        container.querySelector('#sim-push-grade-btn').addEventListener('click', () => {{
          const name = (container.querySelector('#sim-sub-name').value || 'Elective').trim();
          const score = Math.max(60, Math.min(100, Number(container.querySelector('#sim-sub-score').value) || 92));
          const tones = ['blue', 'yellow', 'coral'];
          const tone = tones[(state.subjectQueue.length + state.activeBars.length) % 3];
          state.subjectQueue.unshift({{ id: 't' + Date.now(), subject: name, score, tone }});
          state.nextPhaseIsAdd = true;
          stepProgressCycle();
          renderTeacherSimulator(container);
        }});

        container.querySelectorAll('[data-req-toggle]').forEach((sw) => {{
          sw.addEventListener('click', () => {{
            const idx = Number(sw.getAttribute('data-req-toggle'));
            state.requirements[idx].submitted = !state.requirements[idx].submitted;
            renderRequirements();
            renderTeacherSimulator(container);
          }});
        }});

        container.querySelector('#sim-add-quiz-btn').addEventListener('click', () => {{
          const subj = (container.querySelector('#sim-quiz-subj').value || 'IT Subject').trim();
          const tit = (container.querySelector('#sim-quiz-title').value || 'New Quiz').trim();
          state.quizzes.unshift({{ id: 'q' + Date.now(), subject: subj, title: tit, due: 'Jan 14', done: false }});
          syncQuizCounters();
          renderTeacherSimulator(container);
        }});

        container.querySelector('#sim-preview-dues').addEventListener('click', () => {{
          closeSubpanel();
          showScreen('screen-dues');
        }});

        container.querySelector('#sim-preview-grades').addEventListener('click', () => {{
          closeSubpanel();
          showScreen('screen-grades');
        }});
      }}

      function syncQuizCounters() {{
        const pending = state.quizzes.filter((q) => !q.done);
        const subEl = document.getElementById('home-quizzes-sub');
        if (subEl) subEl.textContent = pending.length === 0 ? 'All done!' : `${{pending.length}} to take`;
        if (pending[0]) {{
          document.getElementById('upnext-quiz-title').textContent = pending[0].subject;
          document.getElementById('upnext-quiz-sub').textContent = `${{pending[0].title.split('·')[0].trim()}} · ${{pending[0].due}}`;
        }}
      }}

      function launchSubpanelByKey(key) {{
        if (key === 'notifications') {{
          openSubpanel('Notifications', `${{state.notifications.length}} NEW`, `
            ${{state.notifications.map((n, i) => `
              <div class="bento-tile ${{i === 0 ? 'bento-tile--lime' : (i === 1 ? 'bento-tile--sky' : 'bento-tile--peach')}}" style="cursor:default;">
                <div style="display:flex;justify-content:space-between;font-size:0.65rem;font-weight:700;">
                  <span>ACLC PORTAL</span><span>${{n.time}}</span>
                </div>
                <div class="bento-tile__title">${{n.title}}</div>
                <div class="bento-tile__sub">${{n.detail}}</div>
              </div>
            `).join('')}}
          `);
        }} else if (key === 'quizzes') {{
          openSubpanel('Quizzes & Practice', 'ACADEMICS', '', (container) => {{
            function drawQuizzes() {{
              container.innerHTML = `
                <div class="bento-dark-strip">
                  <span class="bento-dark-strip__orb">${{state.quizzes.filter(q=>!q.done).length}}</span>
                  <div class="bento-dark-strip__body">
                    <div class="bento-dark-strip__title">Active Semester Quizzes</div>
                    <div class="bento-dark-strip__sub">Tap any quiz below to take a quick check</div>
                  </div>
                  <span class="bento-dark-strip__tag">BSIT</span>
                </div>
                ${{state.quizzes.map((q, idx) => `
                  <div class="bento-form-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                      <strong style="font-size:0.84rem;">${{q.subject}}</strong>
                      <span style="font-size:0.68rem;font-weight:800;color:${{q.done ? 'var(--green-ok)' : '#0d5bd9'}};">${{q.done ? 'Completed ✓' : 'Due ' + q.due}}</span>
                    </div>
                    <div style="font-size:0.74rem;color:var(--ink-muted);">${{q.title}}</div>
                    <button type="button" class="bento-action-btn ${{q.done ? '' : 'bento-action-btn--lime'}}" data-take-quiz="${{idx}}">
                      ${{q.done ? 'Retake Practice Check' : 'Start Quiz Now'}}
                    </button>
                  </div>
                `).join('')}}
              `;
              container.querySelectorAll('[data-take-quiz]').forEach((b) => {{
                b.addEventListener('click', () => {{
                  const q = state.quizzes[Number(b.getAttribute('data-take-quiz'))];
                  q.done = true;
                  syncQuizCounters();
                  drawQuizzes();
                }});
              }});
            }}
            drawQuizzes();
          }});
        }} else if (key === 'attendance') {{
          openSubpanel('Attendance Record', `${{state.attendancePct}}%`, `
            <div class="bento-grid">
              <div class="bento-tile bento-tile--lime" style="cursor:default;">
                <span class="bento-tile__icon">✓</span>
                <div class="bento-tile__title">42 Present</div>
                <div class="bento-tile__sub">Gate QR &amp; Classroom scans</div>
              </div>
              <div class="bento-tile bento-tile--peach" style="cursor:default;">
                <span class="bento-tile__icon">!</span>
                <div class="bento-tile__title">3 Excused</div>
                <div class="bento-tile__sub">0 unexcused absences</div>
              </div>
            </div>
            <div class="bento-form-card">
              <div class="toggle-row"><span>Data Structures</span><span style="color:var(--green-ok);">96%</span></div>
              <div class="toggle-row"><span>Computer Programming</span><span style="color:var(--green-ok);">92%</span></div>
              <div class="toggle-row"><span>Discrete Math</span><span style="color:var(--green-ok);">91%</span></div>
              <div class="toggle-row"><span>Web Systems</span><span style="color:var(--green-ok);">94%</span></div>
            </div>
          `);
        }} else if (key === 'gradeslip') {{
          const allSubs = state.activeBars.concat(state.subjectQueue.slice(0, 4));
          openSubpanel('2nd Sem Grade Slip', 'GWA 90', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">90</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">${{state.student.full}} · BSIT 2</div>
                <div class="bento-dark-strip__sub">Dean's List Qualifier · Good Academic Standing</div>
              </div>
              <span class="bento-dark-strip__tag">2ND SEM</span>
            </div>
            <div class="bento-form-card">
              ${{allSubs.map((s) => `
                <div class="toggle-row">
                  <span>${{s.subject}}</span>
                  <span style="color:#0d5bd9;font-weight:800;">${{s.score}}</span>
                </div>
              `).join('')}}
            </div>
          `);
        }} else if (key === 'exams') {{
          openSubpanel('Midterm Examinations', 'JAN 18', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">18</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">Midterm Exam Week · Jan 18–21</div>
                <div class="bento-dark-strip__sub">Bring validated ACLC Student ID &amp; Exam Permit</div>
              </div>
              <span class="bento-dark-strip__tag">PERMIT OK</span>
            </div>
            <div class="bento-form-card">
              <div class="toggle-row"><span>Jan 18 · Data Structures</span><span>08:30 AM · Lab 2</span></div>
              <div class="toggle-row"><span>Jan 18 · Discrete Math</span><span>01:30 PM · Rm 204</span></div>
              <div class="toggle-row"><span>Jan 19 · Programming</span><span>09:00 AM · Lab 1</span></div>
              <div class="toggle-row"><span>Jan 20 · Web Systems</span><span>10:30 AM · Lab 3</span></div>
            </div>
          `);
        }} else if (key === 'cash-council') {{
          const info = computePendingDues();
          openSubpanel('Council Cash Verification', 'SSC PASS', `
            <div class="bento-dark-strip">
              <span class="bento-dark-strip__orb">₱</span>
              <div class="bento-dark-strip__body">
                <div class="bento-dark-strip__title">Show to SSC Treasurer</div>
                <div class="bento-dark-strip__sub">${{state.student.full}} · Amount: ₱${{info.total.toFixed(2)}}</div>
              </div>
              <span class="bento-dark-strip__tag">CASH</span>
            </div>
            <div style="inline-size:11.5rem;block-size:11.5rem;margin:0.2rem auto;padding:0.6rem;background:#fff;border-radius:1rem;border:1.5px solid #dce5f4;">
              {qr_svg}
            </div>
            <div class="bento-form-card">
              <strong style="font-size:0.82rem;">Officer Counter Confirmation</strong>
              <p style="margin:0;font-size:0.72rem;color:var(--ink-muted);">Student Council Office · Ground Floor beside AVR. Once the officer scans your pass, your digital receipt posts immediately.</p>
            </div>
          `);
        }} else if (key.startsWith('settings-')) {{
          openSubpanel('Portal Settings', 'PREFS', '', (container) => {{
            const rows = [
              ['examAlerts', 'Midterm & Quiz Push Alerts'],
              ['duesReminders', 'Monthly Council Dues Reminders'],
              ['gradePosts', 'New Grade Published Notifications'],
              ['twoFactorLogin', '2-Step Student Email Verification']
            ];
            container.innerHTML = `
              <div class="bento-form-card">
                ${{rows.map(([k, label]) => `
                  <div class="toggle-row">
                    <span>${{label}}</span>
                    <button type="button" class="pill-switch ${{state.prefs[k] ? 'is-on' : ''}}" data-pref="${{k}}"></button>
                  </div>
                `).join('')}}
              </div>
              <div class="bento-tile bento-tile--sky" style="cursor:default;">
                <div class="bento-tile__title">ACLC Ormoc MIS Helpdesk</div>
                <div class="bento-tile__sub">Room 102 · mis.ormoc@aclc.edu.ph · Mon–Sat 8:00 AM – 5:00 PM</div>
              </div>
            `;
            container.querySelectorAll('[data-pref]').forEach((sw) => {{
              sw.addEventListener('click', () => {{
                const k = sw.getAttribute('data-pref');
                state.prefs[k] = !state.prefs[k];
                sw.classList.toggle('is-on', state.prefs[k]);
              }});
            }});
          }});
        }}
      }}

      document.querySelectorAll('.js-open-subpanel').forEach((el) => {{
        el.addEventListener('click', () => {{
          launchSubpanelByKey(el.getAttribute('data-subpanel'));
        }});
      }});
    }})();
  </script>
</body>
</html>
"""

os.makedirs("/home/antigravity/aclc-portal", exist_ok=True)
out_path = "/home/antigravity/aclc-portal/index.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Generated {out_path} ({len(html):,} bytes)")
