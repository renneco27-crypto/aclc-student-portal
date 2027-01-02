# Project Notes & GitHub Repositories (All 3 Systems)

These notes summarize the three applications we built and organized, including their architecture, key files, core concepts to defend/study, and direct GitHub repository links.

---

## GitHub Repositories

| Project | Instructor | GitHub Repository |
| --- | --- | --- |
| **Ticketing System (`ticketsystem`)** | Ma'am Bon | https://github.com/renneco27-crypto/maambon (mirror remote: https://github.com/renneco27-crypto/ticketDesk) |
| **ACLC Student Portal (Web + Java Swing + MySQL SMIS)** | Sir Holasca (Web) & Sir Leal (SQL + Java Desktop) | https://github.com/renneco27-crypto/aclc-student-portal |

---

## 1. Ma'am Bon — Ticketing System (`01_Maam_Bon_Ticketing_System`)

- **Tech Stack:** HTML5, CSS3, Vanilla JavaScript (`index.html`, `styles.css`, `src/`, `dashboard/`), Node.js backend (`server.js`).
- **What It Does:** Queueing / ticket desk management system with ticket creation, status tracking, dashboard views, and server persistence.
- **Key Files:**
  - `server.js` — Node HTTP/API server handling ticket endpoints and static assets.
  - `index.html` & `styles.css` — Main ticketing UI and layout styling.
  - `src/` & `dashboard/` — Modular frontend scripts and dashboard views.
  - `JS_RULES_AND_RUBRIC_AUDIT.md` — Audit notes on JavaScript rules and rubric alignment.
- **What to Learn From It (JS Practice):**
  - Event listeners, DOM state rendering, `fetch()` API calls (`GET`/`POST`/`PATCH`), and Node.js request/response handling.

---

## 2. Sir Holasca — ACLC College Ormoc Student Portal (`02_Sir_Holasca_ACLC_Student_Portal`)

- **Tech Stack:** Python (`server.py` HTTP server + SQLite / Supabase PostgreSQL via `psycopg2`), HTML/CSS/JS modular templates (`templates/`, `panels/`, `css/portal.css`, `js/portal.js`, `admin/`), built into `index.html` via `build_html.py`.
- **Key Features Implemented:**
  - **Authentication & Guest Flow:** Enrolled login (ID/email + salted PBKDF2-SHA256 `password_hash`) and ephemeral Guest application (`APP-YYYY-XXX`) with First + Last Name validation and 5-document Requirements submission (`Form 138`, `Good Moral`, `Birth Certificate`, `2x2 Photo`, `Medical Certificate`).
  - **Interactive Student ID:** Physical-style draggable card with transparent metal lanyard clip (`assets/lanyard_hook_clean.png`), full-card pointer capture hitbox, Messenger-style initials / stock avatar templates, and QR code (`js/qrcode.min.js`).
  - **Grades, Schedule, Council Dues & Calendar:** Subject breakdown, radar/progress bars, GCash/Cash dues tracking with receipts, and interactive calendar.
  - **Admin Console (`admin/`):** Full Student CRUD (create, edit, 2-tap delete, duplicate ID blocking), Excel `.xlsx` import with downloadable templates (`samples/`) and row preview, Guest Requirements approval/rejection, and QR Attendance scanner.
  - **Responsive Desktop & Mobile UI:** Mobile bottom nav + Tablet/Desktop sidebar rail and right summary panel without breaking phone layouts, plus SHA-256 cache-busting (`?v=`) in `build_html.py`.
- **Database Schemas:**
  - `schema.sql` (SQLite local dev)
  - `supabase_schema.sql` & `supabase_banners.sql` (Supabase Postgres with Row Level Security enabled)

---

## 3. Sir Leal — ACLC SMIS Java Swing + JDBC + MySQL 8.4 (`03_Sir_Leal_SQL_Java_Desktop`)

- **Tech Stack:** Java 17+, Java Swing (no `null` absolute layouts — uses `BorderLayout`, `GridBagLayout`, `CardLayout`, `JTable`, `DefaultTableModel`, `SwingWorker`), JDBC (`lib/mysql-connector-j-8.4.0.jar`), MySQL Server 8.4 + MySQL Workbench.
- **Database Design (`sql/aclc_smis_mysql.sql`):**
  - **7 InnoDB Tables in 3NF:** `students`, `grade_items`, `grades` (intentionally denormalized summary cache updated inside a transaction), `requirements`, `dues_months`, `receipts`, `attendance_logs`.
  - **Constraints:** `AUTO_INCREMENT` PKs, `UNIQUE` keys (`student_id_no`, `ref_no`), `FOREIGN KEY` with `ON DELETE CASCADE` / `ON UPDATE CASCADE` / `ON DELETE SET NULL`, `NOT NULL`, `ENUM`, and `CHECK` constraints.
- **Java Architecture (`src/aclc/`):**
  - `Main.java` & `ui/MainFrame.java` — Launches LookAndFeel and main shell with background `SwingWorker` DB connection pill (`Connecting...` / `Connected` / `Reconnect`).
  - `db/Database.java` — Reads external `config/db.properties` (ignored by `.gitignore`, never hardcoded) and provides `Connection` instances.
  - `dao/` (`StudentDAO`, `DashboardDAO`, `GradesDAO`, `RequirementsDAO`, `DuesDAO`) — 100% `PreparedStatement` queries, multi-table `JOIN`s, `COUNT`/`SUM`/`AVG`/`GROUP BY` aggregates, and explicit `setAutoCommit(false)` / `commit()` / `rollback()` transactions (e.g., recording a dues payment + receipt atomically).
  - `ui/` (`DashboardPanel`, `StudentsPanel`, `GradesPanel`, `RequirementsPanel`, `DuesPanel`, `Theme.java`) — HCI-matched ACLC color palette (`#0A1F44`, `#0C58D3`, `#F4F7FC`), input validation, and `JOptionPane` delete confirmations.
- **Guides Included:**
  - `HOW_TO_BOOT_AND_RUN.md` — Web download links, booting `MySQL84`, Workbench ERD reverse-engineering, `javac`/`java` commands, and Apache NetBeans setup.
  - `STUDY_GUIDE_AND_DEFENSE.md` — Complete SQL tutorial + line-by-line Java walkthrough for oral defense.
