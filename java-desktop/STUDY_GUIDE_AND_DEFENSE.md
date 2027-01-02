# ACLC College Ormoc — Java Swing + JDBC + MySQL 8.4
## Complete Setup, SQL From Scratch & Line-by-Line Defense Study Guide

This project (`java-desktop/`) implements your **HCI ACLC Student Portal & SMIS** design directly in **Java 17 + Java Swing + JDBC (MySQL Connector/J 8.4.0) + MySQL Server 8.4** so it satisfies every requirement of the Prefinal & Final Exam Project rubric (zero WebView/browser wrapping, zero hardcoded credentials in UI classes, zero `null` absolute positioning).

---

## Part 1 — Setting Up & Booting MySQL 8.4 From Scratch

### 1.1 Start the MySQL Server Service (`MySQL84`)
Your PC already has **MySQL Server 8.4** installed as the Windows service `MySQL84`.
- **Check / start via PowerShell (Admin if stopped):**
  ```powershell
  Get-Service MySQL84
  Start-Service MySQL84
  ```
- **Or via Windows GUI:** Press `Win + R` → type `services.msc` → find **`MySQL84`** → right-click → **Start** (set Startup Type to *Automatic*).

### 1.2 Where Is the MySQL Password?
The `root` password is the one you chose during the **MySQL Installer / Configurator** setup.
- **Test logging in from PowerShell / Command Prompt:**
  ```powershell
  & "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p
  ```
  Type your `root` password (nothing appears while typing — press Enter). If you see `mysql>`, you are connected.
- **Best practice (create a dedicated app user instead of using `root`):**
  ```sql
  CREATE USER 'aclc_app'@'localhost' IDENTIFIED BY 'YourStrongPassword123!';
  GRANT ALL PRIVILEGES ON aclc_smis.* TO 'aclc_app'@'localhost';
  FLUSH PRIVILEGES;
  ```
  *(If you forgot the `root` password, open **MySQL Installer** → Reconfigure → Accounts and Roles, or reset it with `--init-file` in MySQL 8.4 docs.)*

### 1.3 Import the 3NF Schema & Seed Data
- **Option A — MySQL Workbench (recommended for class demo):**
  1. Open **MySQL Workbench** → click your **Local instance MySQL84** tile → enter password.
  2. Click **File → Open SQL Script…** → select `java-desktop/sql/aclc_smis_mysql.sql`.
  3. Click the **⚡ Execute** (lightning bolt) icon.
  4. In the left **Schemas** panel, click the Refresh icon — you will see **`aclc_smis`** with all 7 tables.
- **Option B — Command Line:**
  ```powershell
  Get-Content "C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\sql\aclc_smis_mysql.sql" | & "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p
  ```

### 1.4 Generate the ERD in MySQL Workbench
1. Top menu: **Database → Reverse Engineer…**
2. Select your Local instance connection → click **Next**.
3. Check **`aclc_smis`** → click **Next** → **Execute** → **Next** → **Finish**.
4. MySQL Workbench automatically draws all 7 tables (`students`, `grade_items`, `grades`, `requirements`, `dues_months`, `receipts`, `attendance_logs`) and every foreign key line. Save it as `.mwb` for your submission!

### 1.5 Configure External Credentials (`config/db.properties`)
1. Copy `java-desktop/config/db.properties.example` to `java-desktop/config/db.properties`.
2. Edit `db.user` and `db.password` to match your MySQL credentials:
   ```properties
   db.url=jdbc:mysql://localhost:3306/aclc_smis?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Manila
   db.user=root
   db.password=YOUR_ACTUAL_MYSQL_PASSWORD
   ```
   `config/db.properties` is listed in `java-desktop/.gitignore`, so your password is **never committed to Git**.

### 1.6 Boot Up the Java Swing Desktop App
Compile and run manually with `javac`/`java` in PowerShell (or open the project in **Apache NetBeans** — see [`../HOW_TO_BOOT_AND_RUN.md`](../HOW_TO_BOOT_AND_RUN.md) for download links and step-by-step IDE setup):
```powershell
cd C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop
New-Item -ItemType Directory -Force -Path out | Out-Null
$sources = Get-ChildItem -Path src -Recurse -Filter *.java | ForEach-Object { $_.FullName }
javac -encoding UTF-8 -d out -cp "lib\*" $sources
java -cp "out;lib\*" aclc.Main
```
Watch the top-right status pill:
- Amber: `Connecting to MySQL...` (background `SwingWorker`, never freezes the UI)
- Green: `MySQL 8.4 Connected (aclc_smis)` (auto-loads all 5 views)
- Red: Clear human-readable error message (e.g., wrong password `1045`, stopped service `08S01`) + **Reconnect** button.

---

## Part 2 — SQL From Scratch (Workbench Query Box & Command Line)

Paste any of these queries into the **MySQL Workbench SQL Query Editor** (press `Ctrl+Enter` to run one statement) or into the `mysql>` command line (always end with `;`).

### 2.1 What Every Schema Keyword Means
| SQL Keyword | Plain-English Meaning |
| :--- | :--- |
| `CREATE DATABASE IF NOT EXISTS aclc_smis` | Creates the database once without crashing if it already exists. |
| `BIGINT NOT NULL AUTO_INCREMENT` | Whole-number ID generated automatically (`1, 2, 3…`), never empty. |
| `PRIMARY KEY (id)` | Unique row identifier inside that table. |
| `VARCHAR(120)` | Variable-length text up to 120 characters. |
| `DECIMAL(10, 2)` | Exact money/score decimal (up to 10 digits, 2 after decimal — no floating-point rounding bugs). |
| `ENUM('missing','submitted','approved','declined')` | Allows **only** those exact values at the database level. |
| `UNIQUE KEY uq_students_id_no (student_id_no)` | Blocks duplicate Student IDs (MySQL error `1062`). |
| `CHECK (score >= 0)` | Rejects negative scores even if someone bypasses Java UI (MySQL error `3819`). |
| `FOREIGN KEY (student_id) REFERENCES students(id)` | Links child row to a real parent row in `students`. |
| `ON DELETE CASCADE` | Deleting a student automatically deletes their child grades/requirements/dues/receipts. |
| `ON UPDATE CASCADE` | If a parent `id` ever changes, all child foreign keys update automatically. |
| `ON DELETE SET NULL` | In `receipts`, keeps the immutable payment receipt even if a linked `dues_months` row is removed. |
| `ENGINE=InnoDB` | Required MySQL storage engine supporting **foreign keys** and **transactions**. |

### 2.2 Third Normal Form (3NF) & Intentional Denormalization
- **1NF (Atomic Values):** Every cell holds ONE single value. Requirements aren't stored as `"Form 138, Good Moral"` in a column; each document is its own row in `requirements`.
- **2NF (Full Key Dependency):** Every non-key column depends on the whole primary key (all tables use a single surrogate `id` PK plus `UNIQUE` natural keys).
- **3NF (No Transitive Dependencies):** Student info (`full_name`, `course`, `email`, `guardian`) is stored **once** in `students`. `grade_items`, `requirements`, `dues_months`, `receipts`, and `attendance_logs` store only `student_id` (FK).
- **Intentional Denormalization (`grades`):** `grades` stores each student's rounded per-subject average computed from `grade_items` inside an explicit transaction. This speeds up Dashboard `AVG()` queries while `grade_items` stays the atomic source of truth.

### 2.3 CRUD Operations Directly in SQL
Always select the database first:
```sql
USE aclc_smis;
```

**C — CREATE (`INSERT`)**
```sql
INSERT INTO students
  (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, enrollment_status)
VALUES
  ('2026-00200', 'Juan', 'Juan Dela Cruz', 'BS Information Technology', 'BSIT', '1st Year', 'juan.dc@aclc.edu.ph', '+63 912 111 2222', 'Ormoc City', 'Maria Dela Cruz', 'enrolled');
```

**R — READ (`SELECT ... WHERE ... ORDER BY`)**
```sql
-- View all students sorted A-Z
SELECT student_id_no, full_name, course_short, year_level, email
FROM students
ORDER BY full_name ASC;

-- Search / filter by course and name
SELECT student_id_no, full_name, email
FROM students
WHERE course_short = 'BSIT' AND full_name LIKE '%Cortes%';
```

**U — UPDATE (`UPDATE ... SET ... WHERE`)**
```sql
-- ALWAYS include WHERE or every row in the table gets updated!
UPDATE students
SET year_level = '3rd Year', guardian = 'Elena Cortes'
WHERE student_id_no = '2026-00123';
```

**D — DELETE (`DELETE FROM ... WHERE`)**
```sql
-- Deletes the student AND cascades to their child rows (ON DELETE CASCADE)
DELETE FROM students
WHERE student_id_no = '2026-00200';
```

### 2.4 Multi-Table `JOIN` Queries
```sql
-- Combines students + requirements using their shared key (s.id = r.student_id)
SELECT s.student_id_no, s.full_name, r.name AS document, r.status
FROM requirements r
JOIN students s ON s.id = r.student_id
ORDER BY s.student_id_no ASC, r.id ASC;
```

### 2.5 Aggregate Queries (`COUNT`, `SUM`, `AVG`, `GROUP BY`)
```sql
-- Dashboard KPIs
SELECT COUNT(*) AS total_students FROM students;
SELECT ROUND(AVG(score), 1) AS overall_avg FROM grades;
SELECT SUM(amount) AS total_dues_collected FROM receipts;

-- Combined multi-table JOIN + GROUP BY per student
SELECT s.student_id_no, s.full_name,
       ROUND(AVG(g.score), 1) AS avg_grade,
       COUNT(DISTINCT CASE WHEN r.status = 'missing' THEN r.id END) AS missing_reqs
FROM students s
LEFT JOIN grades g ON g.student_id = s.id
LEFT JOIN requirements r ON r.student_id = s.id
GROUP BY s.id, s.student_id_no, s.full_name;
```

### 2.6 Transactions (`START TRANSACTION`, `COMMIT`, `ROLLBACK`)
A transaction makes multiple SQL steps **all-or-nothing**:
```sql
START TRANSACTION;

UPDATE dues_months
SET status = 'paid', ref_no = 'CSH-2027-DEMO01', paid_at = '2027-01-02'
WHERE student_id = (SELECT id FROM students WHERE student_id_no = '2026-00123')
  AND month_key = 'Dec';

INSERT INTO receipts (student_id, ref_no, label, amount, channel)
VALUES ((SELECT id FROM students WHERE student_id_no = '2026-00123'), 'CSH-2027-DEMO01', 'DECEMBER 2026 Council Due', 50.00, 'Cash');

-- Both succeed -> make permanent:
COMMIT;
-- If anything went wrong -> undo both instead:
-- ROLLBACK;
```

---

## Part 3 — File-by-File, Line-by-Line Java Code Walkthrough (`graphify explain`)

### Architecture Overview (Graphify Call Graph Summary)
- **`Main.java`** → launches **`MainFrame`** (Degree: 18).
- **`MainFrame`** (`extends JFrame`, `CardLayout`) → owns **`DashboardPanel`**, **`StudentsPanel`** (Degree: 20), **`GradesPanel`**, **`RequirementsPanel`**, **`DuesPanel`**.
- **UI Panels** → call **DAO classes** (`StudentDAO` Degree: 10, `DashboardDAO` Degree: 6, `GradesDAO` Degree: 5, `RequirementsDAO`, `DuesDAO` Degree: 6) on background **`SwingWorker`** threads where loading data.
- **All 5 DAOs + 5 UI Panels** → depend on **`Database`** (Degree: 19) for JDBC connections and friendly error translation.

> **Why HCI Design Still Works in Java Swing:** Instead of wrapping HTML/JS (which violates the rubric), `Theme.java` ports the exact ACLC color palette (`#0A1F44` navy sidebar, `#0C58D3` ACLC blue buttons, `#F4F7FC` soft canvas, crisp white bordered cards) into pure Swing `JPanel`, `JButton`, `JTable`, `BorderLayout`, `CardLayout`, and `GridBagLayout` components.

---

### 1. `src/aclc/Main.java` (23 lines)
- **What it does:** Launches the desktop window safely on the Swing Event Dispatch Thread (EDT).
- **L1–L6:** Package declaration (`aclc`) and Swing imports (`SwingUtilities`, `UIManager`).
- **L11–L22:** `SwingUtilities.invokeLater(...)` schedules GUI creation on the EDT (mandatory Swing thread-safety rule). Sets `getCrossPlatformLookAndFeelClassName()` so our custom HCI button colors render cleanly on Windows instead of being overridden by Windows native button painting, then creates and displays `MainFrame`.

### 2. `src/aclc/db/Database.java` (135 lines)
- **Graphify role:** Architectural hub (**Degree 19**) — imported by all 5 DAOs and 5 UI classes (`getConnection()`, `testConnection()`, `friendlySqlError()`, `loadConfig()`, `ConnectionResult`).
- **L20–L31:** Constants (`DEFAULT_URL`, `CONFIG_PATH = "config/db.properties"`), private static credential fields, and private constructor (`final class` utility pattern — cannot be instantiated).
- **L33–L60 (`loadConfig`):** Reads `config/db.properties` via `Files.newInputStream` inside **try-with-resources** (auto-closes file). Environment variables (`ACLC_DB_URL`, `ACLC_DB_USER`, `ACLC_DB_PASSWORD`) override the file.
- **L62–L72 (`getConnection`):** Loads `com.mysql.cj.jdbc.Driver` from `lib/mysql-connector-j-8.4.0.jar` via `Class.forName(...)` and returns `DriverManager.getConnection(url, user, password)`.
- **L78–L90 (`testConnection`):** Opens a test connection inside try-with-resources, checks `conn.isValid(3)` (3-second timeout), and returns a Java 17 `record ConnectionResult(boolean connected, String message)` without crashing startup.
- **L95–L120 (`friendlySqlError`):** Maps MySQL vendor error codes (`1062` duplicate, `1451`/`1452` FK violation, `3819` CHECK violation, `1045` bad password, `1049` missing database, `08*` server offline) to plain-English messages for `JOptionPane`.
- **L122–L135:** Null-safe helpers (`firstNonBlank`, `firstNonNull`) and `public record ConnectionResult`.

### 3. `src/aclc/model/Student.java` (41 lines)
- **What it does:** Java 17 immutable `record` representing one row in `students`.
- **L6–L19:** Declares all 12 atomic fields (`id`, `studentIdNo`, `firstName`, `fullName`, `course`, `courseShort`, `yearLevel`, `email`, `phone`, `address`, `guardian`, `enrollmentStatus`).
- **L20–L35:** Static helpers `toCourseShort()` (maps `"BS Information Technology"` → `"BSIT"`) and `extractFirstName()`.
- **L37–L40 (`toString`):** Formats dropdown items inside `GradesPanel`'s `JComboBox<Student>` as `"2026-00123 - Lawrence Cortes"`.

### 4. `src/aclc/dao/StudentDAO.java` (197 lines)
- **Graphify role:** Core entity DAO (**Degree 10**) — referenced by `StudentsPanel` and `GradesPanel` (`findAll`, `create`, `update`, `delete`, `mapRow`).
- **L21–L34:** Constants for the **5 standard requirements** (`Form 138`, `Good Moral`, `Birth Certificate`, `2x2 Photo`, `Medical Certificate`) and 4 default monthly dues rows.
- **L36–L79 (`findAll`):** Dynamic `StringBuilder` SQL with **`PreparedStatement` placeholders (`?`)** for search (`LIKE ?`) and course filter (`course_short = ?`). Sorting uses a Java 17 **`switch` expression allow-list** (never concatenating raw user input into `ORDER BY` — blocks SQL injection!).
- **L87–L148 (`create` — Explicit Transaction):**
  - **L94:** `conn.setAutoCommit(false)` starts an atomic transaction.
  - **L95–L117:** Inserts the student row with `Statement.RETURN_GENERATED_KEYS` to read back MySQL's `AUTO_INCREMENT` `id`.
  - **L119–L126:** Uses `addBatch()` + `executeBatch()` to insert all 5 requirements linked to `newId`.
  - **L128–L138:** Batch-inserts 4 `dues_months` rows linked to `newId`.
  - **L140–L146:** Calls `conn.commit()`; any `SQLException` triggers `conn.rollback()` so no half-created student is ever saved. `finally` restores `setAutoCommit(true)`.
- **L150–L170 (`update`):** Parameterized `UPDATE students SET ... WHERE id = ?`.
- **L172–L179 (`delete`):** Parameterized `DELETE FROM students WHERE id = ?` (MySQL `ON DELETE CASCADE` removes child records).
- **L181–L196 (`mapRow`):** Converts one `ResultSet` row into a `Student` record.

### 5. `src/aclc/dao/DashboardDAO.java` (81 lines)
- **Graphify role:** Aggregate reporting DAO (**Degree 6**) — called by `DashboardPanel`.
- **L19–L45 (`getMetrics`):** Runs 4 SQL aggregate queries (`COUNT(*)` students, `COALESCE(AVG(score), 0)` average grade, `COALESCE(SUM(amount), 0)` dues collected, `COUNT(*)` missing requirements) and returns `Metrics` record.
- **L50–L78 (`findStudentSummaryJoined`):** Multi-table **`LEFT JOIN`** across `students`, `grades`, and `requirements` with `GROUP BY` and `COUNT(DISTINCT CASE WHEN r.status = 'missing' THEN r.id END)` plus a correlated `SUM()` subquery for receipts.
- **L80:** `public record Metrics(...)`.

### 6. `src/aclc/dao/GradesDAO.java` (128 lines)
- **Graphify role:** Grades DAO (**Degree 5**) — called by `GradesPanel`.
- **L19–L60 (`findGradeItemsJoined`):** Joins `grade_items` + `students` (`INNER JOIN`) + `grades` (`LEFT JOIN`) with parameterized `LIKE ?` search.
- **L70–L127 (`upsertGradeItemAndRecompute` — Explicit Transaction):**
  - `setAutoCommit(false)` → `INSERT ... ON DUPLICATE KEY UPDATE` into `grade_items` → recomputes `ROUND(AVG((score / max_score) * 100))` with `GROUP BY student_id, subject` → upserts into denormalized `grades` → `conn.commit()` (or `conn.rollback()` on error).

### 7. `src/aclc/dao/RequirementsDAO.java` (67 lines)
- **L17–L56 (`findRequirementsJoined`):** Joins `requirements r JOIN students s ON s.id = r.student_id` with parameterized `LIKE ?` filtering.
- **L58–L66 (`updateStatus`):** Parameterized `UPDATE requirements SET status = ?, note = ? WHERE id = ?`.

### 8. `src/aclc/dao/DuesDAO.java` (152 lines)
- **Graphify role:** Billing transaction DAO (**Degree 6**) — called by `DuesPanel`.
- **L22–L61 (`findDuesJoined`):** Joins `dues_months` + `students` with search filter.
- **L63–L84 (`findReceiptsJoined`):** Joins `receipts` + `students` ordered newest-first.
- **L91–L151 (`payDueTransaction` — Explicit Atomic Payment Transaction):**
  - **L98:** `conn.setAutoCommit(false)`.
  - **L105–L122:** Executes **`SELECT ... FROM dues_months WHERE id = ? FOR UPDATE`** to lock the row and prevent double-payment. Throws `SQLException` if already `'paid'`.
  - **L124–L126:** Generates unique reference number (`GC-2027-XXXXXX` or `CSH-2027-XXXXXX`).
  - **L128–L143:** Updates `dues_months` to `'paid'` AND inserts an immutable row into `receipts`.
  - **L145–L150:** Commits both atomically, or rolls back both on any failure.

### 9. `src/aclc/ui/Theme.java` (116 lines)
- **What it does:** Shared ACLC HCI design tokens (palette colors `NAVY`, `BLUE`, `CANVAS`, `GREEN`, `RED`, `AMBER`, fonts, `cardBorder`, `cardPanel`, `primaryButton`, `secondaryButton`, `dangerButton`, and `styleTable` with navy headers and clean row height).

### 10. `src/aclc/ui/MainFrame.java` (201 lines)
- **Graphify role:** Top-level shell (**Degree 18**) — inherits `JFrame`, owns all 5 panels and `CardLayout`.
- **L27–L71:** Configures `BorderLayout`, instantiates all 5 panels sharing `Runnable refreshAll = this::refreshAllPanels` (so adding a student or paying a due refreshes Dashboard KPIs automatically), adds sidebar (`WEST`), topbar + `CardLayout` center, and calls `checkDatabaseAsync()`.
- **L73–L118 (`buildSidebar`):** Navy `BoxLayout(Y_AXIS)` sidebar with ACLC branding and 5 navigation buttons.
- **L120–L148 (`buildTopBar`):** White header displaying page title (`WEST`), live MySQL status badge, and **Reconnect** button (`EAST`).
- **L150–L159 (`switchView`):** Switches `CardLayout` card and highlights the active sidebar button in ACLC Blue.
- **L161–L192 (`checkDatabaseAsync`):** Runs `Database.testConnection()` inside a background **`SwingWorker`** so the UI thread never freezes if MySQL is offline.
- **L194–L200 (`refreshAllPanels`):** Triggers async refresh across all 5 panels.

### 11. `src/aclc/ui/DashboardPanel.java` (125 lines)
- **L22–L74:** `BorderLayout` with `GridLayout(1, 4, 14, 0)` KPI row (`Total Students`, `Overall Average`, `Dues Collected`, `Missing Reqs`) at `NORTH` and multi-table `JOIN` summary `JTable` (`DefaultTableModel`, read-only `isCellEditable` returns `false`) at `CENTER`.
- **L76–L89 (`buildKpiCard`):** Reusable styled card helper.
- **L91–L122 (`refreshData`):** Background `SwingWorker` fetches `DashboardDAO.getMetrics()` + `findStudentSummaryJoined()` and safely updates Swing labels/table on `done()` (EDT).

### 12. `src/aclc/ui/StudentsPanel.java` (356 lines)
- **Graphify role:** Highest-connectivity UI panel (**Degree 20**) — combines `StudentDAO`, `Student`, `JTable`/`DefaultTableModel`, `GridBagLayout` form, validation, and `JOptionPane`.
- **L33–L77:** Declares toolbar controls (search, course filter, sort dropdown), `DefaultTableModel`, and 9 form inputs.
- **L79–L168 (Constructor):** `BorderLayout` with `FlowLayout` toolbar (`NORTH`), `JTable` card (`CENTER`) with row-selection listener calling `loadSelectedRowIntoForm()`, and `GridBagLayout` form card (`EAST`).
- **L184–L216 (`refreshData`):** Runs `dao.findAll(search, course, sort)` on `SwingWorker`; unpacks `ExecutionException.getCause()` so `Database.friendlySqlError()` shows clear MySQL messages.
- **L218–L232 (`loadSelectedRowIntoForm`):** Populates form fields from the selected `Student` record.
- **L234–L268 (`validateAndBuild`):** Client-side Swing validation (required fields, minimum 3-char name, email `@` and `.` check).
- **L270–L334 (`handleCreate`, `handleUpdate`, `handleDelete`):** Calls `StudentDAO`; `handleDelete` uses **`JOptionPane.showConfirmDialog(..., YES_NO_OPTION, WARNING_MESSAGE)`** before cascading delete.
- **L336–L353:** `clearForm()` and `showError()`.

### 13. `src/aclc/ui/GradesPanel.java` (201 lines)
- **L32–L113:** `BorderLayout` with filter bar (`NORTH`), joined `grade_items` `JTable` (`CENTER`), and `GridBagLayout` score-entry card (`EAST`).
- **L127–L151 (`refreshData`):** Loads both student dropdown and joined grade rows in background `SwingWorker`.
- **L153–L198 (`handleSaveScore`):** Validates numeric format via `new BigDecimal(...)` and bounds (`0 <= score <= max`, `max > 0`), then executes transactional `gradesDao.upsertGradeItemAndRecompute(...)`.

### 14. `src/aclc/ui/RequirementsPanel.java` (121 lines)
- **L24–L82:** `BorderLayout` with search toolbar (`NORTH`), joined 5-requirement `JTable` (`CENTER`), and 4 status action buttons (`Approve Selected`, `Mark Submitted`, `Mark Missing`, `Decline`) at `SOUTH`.
- **L84–L120:** Async `refreshData()` and `applyStatus()` calling `RequirementsDAO.updateStatus(...)`.

### 15. `src/aclc/ui/DuesPanel.java` (159 lines)
- **L28–L88:** `BorderLayout` with search + payment channel (`GCash` / `Cash`) + `"Pay Selected Due (Transaction)"` button (`NORTH`), and **`JTabbedPane`** (`CENTER`) switching between **Monthly Dues Obligations** and **Official Receipts Audit Trail**.
- **L90–L111 (`refreshData`):** Async `SwingWorker` loads both joined tables simultaneously.
- **L113–L156 (`handlePaySelected`):** Guards already-paid rows, asks `JOptionPane.showConfirmDialog(...)`, runs `DuesDAO.payDueTransaction(...)`, shows the committed Receipt Reference number, or clearly reports a **Transaction Rolled Back** error.
