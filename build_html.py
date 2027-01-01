#!/usr/bin/env python3
"""Modular builder for ACLC Student Portal.

Assembles index.html from separate panel HTML files (panels/*.html),
emits css/fonts.css and js/assets.js from assets_b64.json, and links
css/portal.css and js/portal.js cleanly as external files.
"""

import json
import math
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "assets_b64.json"), encoding="utf-8") as f:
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


def bottom_nav(active_tab="home"):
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

PANEL_ORDER = [
    "signin.html",
    "home.html",
    "grades.html",
    "student-id.html",
    "requirements.html",
    "dues.html",
    "profile.html",
]


def build():
    os.makedirs(os.path.join(BASE_DIR, "css"), exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, "js"), exist_ok=True)

    # 1. Emit css/fonts.css
    fonts_out = os.path.join(BASE_DIR, "css", "fonts.css")
    with open(fonts_out, "w", encoding="utf-8") as f:
        f.write(fonts_css)

    # 2. Emit js/assets.js (tiny asset map used by js/portal.js)
    assets_out = os.path.join(BASE_DIR, "js", "assets.js")
    assets_payload = json.dumps({
        "QR_SVG": qr_svg,
        "IMG_GCASH": b64["images"]["gcash_logo"],
        "MODULE_COVERS": {
            "ds1": b64["images"]["mod_ds1"],
            "ds2": b64["images"]["mod_ds2"],
            "dbms": b64["images"]["mod_dbms"],
            "networking": b64["images"]["mod_networking"],
            "hci": b64["images"]["mod_hci"],
        },
    })
    with open(assets_out, "w", encoding="utf-8") as f:
        f.write(f"window.__ACLC_ASSETS__ = {assets_payload};\n")

    # 3. Assemble HTML from templates/shell.html + panels/*.html
    shell_path = os.path.join(BASE_DIR, "templates", "shell.html")
    with open(shell_path, encoding="utf-8") as f:
        html = f.read()

    panels_html = []
    for fname in PANEL_ORDER:
        with open(os.path.join(BASE_DIR, "panels", fname), encoding="utf-8") as f:
            panels_html.append(f.read().strip())

    with open(os.path.join(BASE_DIR, "panels", "overlays.html"), encoding="utf-8") as f:
        overlays_html = f.read().strip()

    html = html.replace("%%PANELS%%", "\n\n".join(panels_html))
    html = html.replace("%%OVERLAYS%%", overlays_html)

    replacements = {
        "%%LOGO_SIGNIN%%": aclc_logo_html("signin"),
        "%%LOGO_HOME%%": aclc_logo_html("home"),
        "%%LOGO_PROFILE%%": aclc_logo_html("nav"),
        "%%BELL_BTN%%": bell_btn,
        "%%GAUGE_SVG%%": make_wide_gauge_svg(0, 5),
        "%%QR_SVG%%": qr_svg,
        "%%SHARED_BOTTOM_NAV%%": bottom_nav("home"),
        "%%IMG_LOGIN_HERO%%": b64["images"]["login_hero_hi"],
        "%%IMG_AVATAR%%": b64["images"]["student_avatar"],
        "%%IMG_ACLC_DIAMOND%%": b64["images"]["aclc_diamond"],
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
    for token, val in replacements.items():
        html = html.replace(token, val)

    out_path = os.path.join(BASE_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Built modular portal -> index.html ({len(html):,} bytes), css/fonts.css, js/assets.js")


if __name__ == "__main__":
    build()
