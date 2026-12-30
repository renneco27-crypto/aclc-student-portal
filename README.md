# ACLC College Ormoc — Student Portal

Responsive, standalone 6-tab student portal built with normal-flow Flexbox/CSS Grid, container-query `clamp()` typography, offline Base64 `Plus Jakarta Sans` WOFF2 fonts, and direct WebP artwork crops.

## Screens & Features

- **Sign In:** Full-resolution campus hero photo (`768×899`) with black top notch housing the unaltered red diamond emblem + white SVG `ACLC COLLEGE ORMOC` wordmark.
  - **Teacher / Council Simulator:** Enter **`admin1234`** as Student ID or Password to open the live simulation panel (add Council Dues, push subjects to the Progress queue, toggle Requirements clearance, post Quizzes).
- **Home (`Your Day at ACLC`):** `48px` brand lockup, quick actions, full-resolution Midterm Examinations banner (`1024×576`), interactive announcement dots, `24px+` spaced week calendar strip, and summary cards.
- **Academics (`Your Grades This Sem`):** KPI cards (`Average`, `Attendance`), **animated Progress chart** showing 3 bars at a time (starting with *Data Structures 92*, *Programming 88*, *Discrete Math 90*) with 9 queued subjects in the editable `PROGRESS_SUBJECT_QUEUE` array in `index.html` / `build_html.py`. Every 5 seconds it alternates between adding 1 bar from the right (4 total, newest 3 visible, oldest reachable by swiping) and removing the oldest (`500ms` transitions).
- **Student ID:** Hanging ACLC blue lanyard and metal clasp above a tilted 3D-flippable ID card (`Tap card to flip`) and a full-screen QR pass modal.
- **Requirements:** Wide, tall 3-ring semicircular dot arc with generous clearance (`45px` at `390px` wide) around *4 of 5 / Requirements Submitted / Almost there! 1 remaining.*, interactive document checklist, and upload pop-up.
- **Council Dues:** Royal-blue dues balance card with `Pay with GCash` checkout pop-up, 5-month stepper (`Oct`–`Feb`), receipts list, and `Paid in cash?` SSC officer pass sub-panel.
- **Profile:** `48px` brand lockup, editable student info rows, settings sub-panels, and logout action.
- **6-Button Bottom Navigation:** `Home`, `Academics`, `Student ID`, `Requirements`, `Dues`, and `Profile` with an animated sliding curved arch and raised blue circle on the active/pressed tab.
- **Vibrant Pop-Ups & Sub-Panels:** Pure light blur backdrop (`rgba(255, 255, 255, 0.24)` + `blur(16px)`, no dark overlay) with vibrant bento action tiles and drill-down sub-panels.

## Usage & Rebuild

- **Open directly:** Open `index.html` in any browser (works offline — all fonts and images are embedded as data URIs).
- **Serve locally:**
  ```bash
  python3 -m http.server 8080
  ```
- **Rebuild from source:**
  ```bash
  python3 build_html.py
  ```
- **Customize queued subjects:** Edit `PROGRESS_SUBJECT_QUEUE` in `build_html.py` (then rebuild) or directly in `index.html`.

## Deploy

Works as a zero-build static site (e.g., Render Static Site or GitHub Pages) with Publish Directory `.` and no build command.
