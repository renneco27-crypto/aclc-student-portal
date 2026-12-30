#!/usr/bin/env python3
"""
1. Runs offline 4-viewport + 135% Android large-text accessibility QA audit using Playwright Chromium:
   - 360x800 Mobile (100%, testing each of the 5 screens individually + full stacked)
   - 360x800 Mobile (135% root font scaling stress test across all 5 screens!)
   - 768x1024 Tablet
   - 1440x900 Desktop (5-column showcase)
2. Extracts normalized DOM bounding boxes (x0, y0, x1, y1 in [0..1] per screen)
   and plots them against the measured reference mockup coordinates using Python Pillow!
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HTML_URI = "file:///home/antigravity/aclc-portal/index.html"
REF_IMG = "/home/antigravity/upload/a7ea291e-cc38-476d-a038-76970444a3ea/photo-20261230-144638-0znwwm.png"
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/3e55c62c-a030-4440-8b3a-6152ea4e55af"
SCRATCH_DIR = os.path.join(ARTIFACT_DIR, "scratch")
os.makedirs(SCRATCH_DIR, exist_ok=True)

# Ground-truth landmark bounding boxes in the original 1024x441 mockup:
# Screen seams: [0, 199, 402, 609, 815, 1024], height=441
SEAMS = [0, 199, 402, 609, 815, 1024]
H_REF = 441.0

# Landmarks: (screen_idx, label, css_selector_inside_screen, ref_px_box_in_full_image (x0, y0, x1, y1))
LANDMARKS = [
    # Screen 1 (x: 0..199)
    (0, "S1 Topbar", ".signin-topbar", (0, 0, 199, 22)),
    (0, "S1 Hero Photo", ".signin-hero", (0, 22, 199, 255)),
    (0, "S1 Sign-in Heading", ".signin-title", (12, 268, 72, 289)),
    (0, "S1 Student ID Input", ".field-group:nth-of-type(1) .input-shell", (12, 311, 185, 333)),
    (0, "S1 Password Input", ".field-group:nth-of-type(2) .input-shell", (12, 353, 185, 375)),
    (0, "S1 Sign In CTA", ".primary-navy-btn", (12, 394, 185, 419)),

    # Screen 2 (x: 199..402)
    (1, "S2 Topbar", ".app-topbar", (208, 7, 394, 34)),
    (1, "S2 Heading", ".page-heading", (209, 44, 334, 92)),
    (1, "S2 Search Pill", ".search-pill", (207, 121, 395, 144)),
    (1, "S2 Quick Actions", ".quick-actions", (207, 154, 396, 193)),
    (1, "S2 Midterm Card", ".promo-banner", (207, 204, 398, 296)),
    (1, "S2 Week Strip", ".week-strip", (207, 311, 396, 354)),
    (1, "S2 Bottom Cards", ".dual-mini-cards", (207, 365, 396, 403)),
    (1, "S2 Bottom Nav", ".bottom-nav", (199, 408, 402, 441)),

    # Screen 3 (x: 402..609)
    (2, "S3 Topbar", ".app-topbar", (416, 8, 603, 34)),
    (2, "S3 Heading", ".page-heading", (418, 45, 552, 92)),
    (2, "S3 KPI Cards", ".kpi-grid", (418, 102, 604, 173)),
    (2, "S3 Progress Chart", ".progress-card", (418, 202, 604, 341)),
    (2, "S3 Up Next Card", ".action-banner-card", (418, 372, 604, 408)),
    (2, "S3 Bottom Nav", ".bottom-nav", (402, 408, 609, 441)),

    # Screen 4 (x: 609..815)
    (3, "S4 Topbar", ".app-topbar", (624, 8, 804, 34)),
    (3, "S4 Heading", ".page-heading", (626, 45, 765, 91)),
    (3, "S4 Radial Gauge", ".gauge-card", (626, 98, 804, 194)),
    (3, "S4 Checklist", ".checklist-card", (626, 202, 804, 362)),
    (3, "S4 Upload CTA", ".action-banner-card", (626, 374, 804, 409)),
    (3, "S4 Bottom Nav", ".bottom-nav", (609, 408, 815, 441)),

    # Screen 5 (x: 815..1024)
    (4, "S5 Topbar", ".app-topbar", (822, 6, 1016, 33)),
    (4, "S5 Heading", ".page-heading", (823, 43, 958, 66)),
    (4, "S5 Profile Card", ".profile-hero-card", (822, 86, 1016, 170)),
    (4, "S5 Student Info", ".app-topbar ~ .list-group-card", (822, 190, 1016, 281)),
    (4, "S5 Settings List", ".list-group-card ~ .list-group-card", (822, 297, 1016, 379)),
    (4, "S5 Log Out Pill", ".logout-pill-btn", (822, 384, 1016, 410)),
    (4, "S5 Bottom Nav", ".bottom-nav", (815, 408, 1024, 441)),
]


def audit_page(page, label, font_scale_pct=100):
    if font_scale_pct != 100:
        page.add_style_tag(content=f"html {{ font-size: {font_scale_pct}% !important; }}")
        page.wait_for_timeout(120)

    res = page.evaluate(
        """() => {
        const issues = [];
        const docEl = document.documentElement;
        if (docEl.scrollWidth > docEl.clientWidth + 1) {
          issues.push(`Horizontal overflow: scrollWidth=${docEl.scrollWidth} > clientWidth=${docEl.clientWidth}`);
        }
        const fontOk = document.fonts.check("700 16px 'Plus Jakarta Sans'");
        if (!fontOk) issues.push("Embedded WOFF2 font 'Plus Jakarta Sans' failed check");

        document.querySelectorAll('img').forEach((img, idx) => {
          const r = img.getBoundingClientRect();
          if (r.width > 0 && img.naturalWidth === 0) {
            issues.push(`Undecoded image #${idx}: alt=${img.alt}`);
          }
        });

        document.querySelectorAll('button').forEach((btn) => {
          const r = btn.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) return;
          if (btn.scrollWidth > btn.clientWidth + 2) {
            issues.push(`Button overflow (${btn.textContent.trim().slice(0,24)}): ${btn.scrollWidth} > ${btn.clientWidth}`);
          }
        });

        // Check visible text elements clipped off viewport left/right
        const vw = window.innerWidth;
        document.querySelectorAll('h1,h2,h3,p,span,label,a,button,.list-item__val,.checklist-row__name').forEach((el) => {
          const r = el.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) return;
          if (r.left < -1 || r.right > vw + 1) {
            issues.push(`Clipped element (${el.textContent.trim().slice(0,22)}): left=${r.left.toFixed(1)}, right=${r.right.toFixed(1)}, vw=${vw}`);
          }
        });
        return { issues, fontOk, scrollWidth: docEl.scrollWidth, clientWidth: docEl.clientWidth };
      }"""
    )
    print(f"[{label}] fontOk={res['fontOk']} width={res['scrollWidth']}/{res['clientWidth']} issues={len(res['issues'])}")
    for iss in res["issues"][:10]:
        print("   !", iss)
    return res


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # 1. Offline 4-Viewport + 135% Large-Text QA Audit
        ctx = browser.new_context(offline=True, viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(HTML_URI + "?capture=1", wait_until="load")
        page.evaluate("() => document.fonts.ready")
        audit_page(page, "1440x900 Desktop (5-screen showcase)")
        page.screenshot(path=os.path.join(SCRATCH_DIR, "render_1440_desktop.png"), full_page=True)

        # Measure DOM landmark coordinates on a proportional 5-screen viewport (1600x689 matches 1024x441 aspect ratio = 2.322)
        page.set_viewport_size({"width": 1600, "height": 689})
        page.wait_for_timeout(120)
        page.screenshot(path=os.path.join(SCRATCH_DIR, "render_1600_proportional.png"), full_page=True)

        screen_ids = ["screen-signin", "screen-home", "screen-grades", "screen-requirements", "screen-profile"]
        dom_measurements = []
        for s_idx, label, sel, ref_box in LANDMARKS:
            sid = screen_ids[s_idx]
            full_sel = f"#{sid} {sel}"
            coords = page.evaluate(
                """({sid, full_sel}) => {
                const scr = document.getElementById(sid);
                const el = document.querySelector(full_sel);
                if (!scr || !el) return null;
                const sr = scr.getBoundingClientRect();
                const er = el.getBoundingClientRect();
                return {
                  nx0: (er.left - sr.left) / sr.width,
                  ny0: (er.top - sr.top) / sr.height,
                  nx1: (er.right - sr.left) / sr.width,
                  ny1: (er.bottom - sr.top) / sr.height,
                  sw: sr.width,
                  sh: sr.height
                };
            }""",
                {"sid": sid, "full_sel": full_sel},
            )
            sx0, sx1 = SEAMS[s_idx], SEAMS[s_idx + 1]
            sw_ref = float(sx1 - sx0)
            rx0 = (ref_box[0] - sx0) / sw_ref
            ry0 = ref_box[1] / H_REF
            rx1 = (ref_box[2] - sx0) / sw_ref
            ry1 = ref_box[3] / H_REF
            dom_measurements.append(
                {
                    "screen": s_idx + 1,
                    "label": label,
                    "ref": (rx0, ry0, rx1, ry1),
                    "dom": (coords["nx0"], coords["ny0"], coords["nx1"], coords["ny1"]) if coords else None,
                }
            )

        # 2. Tablet 768x1024
        page.set_viewport_size({"width": 768, "height": 1024})
        page.goto(HTML_URI, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        audit_page(page, "768x1024 Tablet")
        page.screenshot(path=os.path.join(SCRATCH_DIR, "render_768_tablet.png"), full_page=True)

        # 3. Mobile 360x800 (100%) — audit every single screen!
        page.set_viewport_size({"width": 360, "height": 800})
        page.goto(HTML_URI, wait_until="load")
        page.evaluate("() => document.fonts.ready")
        for sid in screen_ids:
            page.click(f'.preview-toolbar__btn[data-screen="{sid}"]')
            page.wait_for_timeout(60)
            audit_page(page, f"360x800 Mobile 100% ({sid})")
        page.click('.preview-toolbar__btn[data-screen="screen-home"]')
        page.screenshot(path=os.path.join(SCRATCH_DIR, "render_360_mobile_100.png"), full_page=True)

        # 4. Mobile 360x800 (135% Android Large-Text Accessibility Stress Test) — audit every single screen!
        for sid in screen_ids:
            page.click(f'.preview-toolbar__btn[data-screen="{sid}"]')
            page.wait_for_timeout(60)
            audit_page(page, f"360x800 Mobile 135% Large-Text ({sid})", font_scale_pct=135)
        page.click('.preview-toolbar__btn[data-screen="screen-home"]')
        page.screenshot(path=os.path.join(SCRATCH_DIR, "render_360_mobile_135.png"), full_page=True)

        browser.close()

    # Save raw coordinate report & draw Python Coordinate Verification Plot!
    with open(os.path.join(SCRATCH_DIR, "coord_metrics.json"), "w") as f:
        json.dump(dom_measurements, f, indent=2)

    draw_coordinate_plot(dom_measurements)


def draw_coordinate_plot(metrics):
    """
    Creates a scientific Python coordinate plot (Pillow canvas):
    - Top Row: Reference Mockup (upscaled to 1600x689) with Green dashed Reference boxes
    - Middle Row: Live HTML Render (resized to 1600x689) with Cyan solid DOM boxes
    - Bottom Panel: Coordinate Parity Scatter & Error Vector Chart (Reference Y-center vs HTML Y-center + MAE summary)
    """
    W_PANEL = 1600
    H_PANEL = 689
    ref_im = Image.open(REF_IMG).convert("RGB").resize((W_PANEL, H_PANEL), Image.Resampling.LANCZOS)
    dom_im = Image.open(os.path.join(SCRATCH_DIR, "render_1600_proportional.png")).convert("RGB").resize(
        (W_PANEL, H_PANEL), Image.Resampling.LANCZOS
    )

    try:
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
        font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception:
        font_sm = font_md = font_lg = ImageFont.load_default()

    canvas_h = 64 + H_PANEL + 46 + H_PANEL + 340
    canvas = Image.new("RGB", (W_PANEL + 40, canvas_h), (13, 21, 38))
    draw = ImageDraw.Draw(canvas)

    # Title banner
    draw.text(
        (24, 18),
        "PYTHON COORDINATE VERIFICATION PLOT — Reference Mockup (Green) vs. Reconstructed Flexbox/Grid HTML DOM (Cyan)",
        fill=(235, 243, 255),
        font=font_lg,
    )

    # Paste Reference + HTML Render
    ref_y0 = 58
    dom_y0 = ref_y0 + H_PANEL + 44
    canvas.paste(ref_im, (20, ref_y0))
    draw.text((24, dom_y0 - 28), "LIVE HTML/CSS FLEXBOX+GRID RENDER — Measured DOM getBoundingClientRect() Coordinates", fill=(116, 224, 255), font=font_md)
    canvas.paste(dom_im, (20, dom_y0))

    scale_x = W_PANEL / 1024.0
    errs_x = []
    errs_y = []

    for idx, m in enumerate(metrics):
        s = m["screen"] - 1
        # Reference screen slice mapped to 1600px width:
        ref_sx0 = SEAMS[s] * scale_x
        ref_sw = (SEAMS[s + 1] - SEAMS[s]) * scale_x
        # DOM uses 5 equal 1fr columns (320px each in 1600px)
        dom_sx0 = s * (W_PANEL / 5.0)
        dom_sw = W_PANEL / 5.0

        rx0, ry0, rx1, ry1 = m["ref"]
        # Draw on Reference panel (Green)
        bx0 = 20 + ref_sx0 + rx0 * ref_sw
        by0 = ref_y0 + ry0 * H_PANEL
        bx1 = 20 + ref_sx0 + rx1 * ref_sw
        by1 = ref_y0 + ry1 * H_PANEL
        draw.rectangle([bx0, by0, bx1, by1], outline=(0, 235, 115), width=2)
        rcx, rcy = (bx0 + bx1) / 2, (by0 + by1) / 2
        draw.ellipse([rcx - 3, rcy - 3, rcx + 3, rcy + 3], fill=(0, 235, 115))

        if m["dom"]:
            dx0, dy0, dx1, dy1 = m["dom"]
            dbx0 = 20 + dom_sx0 + dx0 * dom_sw
            dby0 = dom_y0 + dy0 * H_PANEL
            dbx1 = 20 + dom_sx0 + dx1 * dom_sw
            dby1 = dom_y0 + dy1 * H_PANEL
            draw.rectangle([dbx0, dby0, dbx1, dby1], outline=(0, 215, 255), width=2)
            dcx, dcy = (dbx0 + dbx1) / 2, (dby0 + dby1) / 2
            draw.ellipse([dcx - 3, dcy - 3, dcx + 3, dcy + 3], fill=(0, 215, 255))

            # Normalized centroid error
            rc_nx, rc_ny = (rx0 + rx1) / 2, (ry0 + ry1) / 2
            dc_nx, dc_ny = (dx0 + dx1) / 2, (dy0 + dy1) / 2
            ex = abs(dc_nx - rc_nx)
            ey = abs(dc_ny - rc_ny)
            errs_x.append(ex)
            errs_y.append(ey)

    mae_x = sum(errs_x) / len(errs_x) * 100
    mae_y = sum(errs_y) / len(errs_y) * 100

    # Bottom Scientific Coordinate Scatter & Parity Plot Panel
    plot_top = dom_y0 + H_PANEL + 24
    plot_h = 290
    draw.rounded_rectangle([20, plot_top, W_PANEL + 20, plot_top + plot_h], radius=14, fill=(20, 31, 54), outline=(52, 75, 118), width=2)

    # Left half: Normalized Y-Centroid Parity Plot (Ref Y vs DOM Y across all 33 landmarks)
    px0, py0, pw, ph = 85, plot_top + 48, 480, 205
    draw.text((px0, plot_top + 16), "Y-Coordinate Parity Plot (Reference vs. DOM Normalized Y)", fill=(230, 240, 255), font=font_md)
    draw.rectangle([px0, py0, px0 + pw, py0 + ph], fill=(13, 21, 38), outline=(72, 96, 140), width=1)
    # Ideal y = x diagonal
    draw.line([px0, py0 + ph, px0 + pw, py0], fill=(90, 115, 160), width=2)
    for tick in [0.0, 0.25, 0.5, 0.75, 1.0]:
        tx = px0 + tick * pw
        ty = py0 + ph - tick * ph
        draw.line([tx, py0, tx, py0 + ph], fill=(28, 42, 68), width=1)
        draw.line([px0, ty, px0 + pw, ty], fill=(28, 42, 68), width=1)
        draw.text((tx - 12, py0 + ph + 6), f"{tick:.2f}", fill=(150, 170, 205), font=font_sm)

    palette = [(255, 99, 132), (54, 185, 255), (255, 206, 86), (75, 225, 150), (185, 130, 255)]
    for m in metrics:
        if not m["dom"]:
            continue
        rc_ny = (m["ref"][1] + m["ref"][3]) / 2
        dc_ny = (m["dom"][1] + m["dom"][3]) / 2
        sx = px0 + rc_ny * pw
        sy = py0 + ph - dc_ny * ph
        col = palette[m["screen"] - 1]
        draw.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=col, outline=(255, 255, 255))

    # Right half: Per-Screen Coordinate Offset Residual Plot + Summary Stats
    rx0_p = 640
    draw.text((rx0_p, plot_top + 16), f"Per-Landmark Vertical Residual (DOM Y - Ref Y)   |   Mean Error: ΔX = {mae_x:.2f}%, ΔY = {mae_y:.2f}%", fill=(130, 240, 180), font=font_md)
    rw, rh = 940, 205
    ry0_p = py0
    mid_y = ry0_p + rh / 2
    draw.rectangle([rx0_p, ry0_p, rx0_p + rw, ry0_p + rh], fill=(13, 21, 38), outline=(72, 96, 140), width=1)
    draw.line([rx0_p, mid_y, rx0_p + rw, mid_y], fill=(110, 140, 190), width=2)
    # +/- 5% tolerance band
    band_5 = (0.05 / 0.15) * (rh / 2)
    draw.line([rx0_p, mid_y - band_5, rx0_p + rw, mid_y - band_5], fill=(45, 95, 75), width=1)
    draw.line([rx0_p, mid_y + band_5, rx0_p + rw, mid_y + band_5], fill=(45, 95, 75), width=1)
    draw.text((rx0_p + 8, mid_y - band_5 - 15), "+5% band", fill=(95, 195, 145), font=font_sm)
    draw.text((rx0_p + 8, mid_y + band_5 + 3), "-5% band", fill=(95, 195, 145), font=font_sm)

    n = len(metrics)
    for i, m in enumerate(metrics):
        if not m["dom"]:
            continue
        rc_ny = (m["ref"][1] + m["ref"][3]) / 2
        dc_ny = (m["dom"][1] + m["dom"][3]) / 2
        diff = max(-0.14, min(0.14, dc_ny - rc_ny))
        x_pos = rx0_p + 24 + (i / max(1, n - 1)) * (rw - 48)
        y_pos = mid_y - (diff / 0.15) * (rh / 2)
        col = palette[m["screen"] - 1]
        draw.line([x_pos, mid_y, x_pos, y_pos], fill=col, width=2)
        draw.ellipse([x_pos - 4, y_pos - 4, x_pos + 4, y_pos + 4], fill=col)

    # Legend
    leg_y = plot_top + plot_h - 28
    names = ["S1 Sign In", "S2 Home", "S3 Grades", "S4 Requirements", "S5 Profile"]
    for s_i, s_name in enumerate(names):
        lx = rx0_p + s_i * 175
        draw.ellipse([lx, leg_y + 2, lx + 12, leg_y + 14], fill=palette[s_i])
        draw.text((lx + 18, leg_y), s_name, fill=(215, 226, 245), font=font_sm)

    out_plot = os.path.join(ARTIFACT_DIR, "coordinate_verification_plot.png")
    canvas.save(out_plot)
    print(f"Saved coordinate verification plot: {out_plot} (MAE_X={mae_x:.2f}%, MAE_Y={mae_y:.2f}%)")

    for i, m in enumerate(metrics):
        if m["dom"]:
            ry = (m["ref"][1] + m["ref"][3]) / 2
            dy = (m["dom"][1] + m["dom"][3]) / 2
            print(f"  {m['label']:22s} | RefY={ry:.3f} DOMY={dy:.3f} diff={((dy-ry)*100):+5.1f}%")


if __name__ == "__main__":
    main()
