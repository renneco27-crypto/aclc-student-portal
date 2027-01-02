# JavaScript & SQL Programming — Syntax & From-Scratch Drill Curriculum

Use this sheet together with `GEMINI_WEB_TUTOR_PROMPT.md` and `PROJECT_NOTES_AND_REPOS.md`. Every topic follows the 4-step mastery ladder: **Trace → Fill-in-the-Blank → Build From Scratch**.

---

## Part 1 — JavaScript Programming (Syntax + From-Scratch Drills)

### 1.1 Variables, Types & Template Literals
```javascript
const campus = "ACLC Ormoc";      // cannot be reassigned
let count = 0;                    // can be reassigned
const isEnrolled = true;          // boolean
const msg = `${campus}: ${count} students`; // template literal
```
- **Rule of thumb:** Always default to `const`; use `let` only when a variable must change; avoid `var`.
- **Strict equality:** Always use `===` and `!==` (never `==` which coerces types).

### 1.2 Functions & Arrow Functions
```javascript
// Standard declaration
function computeAverage(a, b) {
  return (a + b) / 2;
}

// Arrow function
const formatPeso = (amount) => `₱${Number(amount).toFixed(2)}`;
```

### 1.3 Arrays & Essential Methods (`map`, `filter`, `find`, `reduce`)
```javascript
const students = [
  { id: "2026-00123", name: "Lawrence", avg: 91, status: "enrolled" },
  { id: "APP-2027-887", name: "Ana", avg: 88, status: "applicant" },
];

const enrolled = students.filter((s) => s.status === "enrolled");
const names = students.map((s) => s.name);
const lawrence = students.find((s) => s.id === "2026-00123");
const totalAvg = students.reduce((sum, s) => sum + s.avg, 0) / students.length;
```

### 1.4 DOM Manipulation & Events (Browser JS — ACLC Portal & Ticketing UI)
```javascript
const btn = document.querySelector("#save-btn");
const input = document.querySelector("#student-name");

btn.addEventListener("click", (event) => {
  event.preventDefault();
  const value = input.value.trim();
  if (!value) {
    alert("Name is required");
    return;
  }
  document.querySelector("#output").textContent = value;
});
```

### 1.5 `fetch()` + `async` / `await` + `try / catch`
```javascript
async function loadStudents() {
  try {
    const res = await fetch("/api/students");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    return data;
  } catch (err) {
    console.error("Failed to load:", err.message);
    return [];
  }
}
```

### 1.6 JavaScript From-Scratch Drills (Ask Gemini Web to Grade These)
1. **Drill 1 (Variables + Conditionals):** Write `titleCaseName(str)` from scratch that turns `"  ana   reyes "` into `"Ana Reyes"`.
2. **Drill 2 (Array Methods):** Given an array of ticket objects `{ id, status, priority }`, return only `"open"` tickets sorted by `priority` descending.
3. **Drill 3 (DOM + Validation):** Build a small HTML + JS form that blocks single-word names, shows an inline error message, and appends valid names to a `<ul>`.
4. **Drill 4 (`fetch` + `async/await`):** Write an `async` function `createTicket(payload)` that `POST`s JSON to `/api/tickets`, checks `res.ok`, and handles network errors cleanly.
5. **Drill 5 (Node/Express Route):** Write an Express `POST /api/tickets` route that validates `title` and `requester`, pushes to an array with status `201`, and returns `400` if missing.

---

## Part 2 — SQL Programming (MySQL 8.4 Syntax + From-Scratch Drills)

### 2.1 Database & Table Creation (DDL + Constraints)
```sql
CREATE DATABASE IF NOT EXISTS aclc_smis;
USE aclc_smis;

CREATE TABLE students (
  id BIGINT NOT NULL AUTO_INCREMENT,
  student_id_no VARCHAR(32) NOT NULL,
  full_name VARCHAR(120) NOT NULL,
  year_level ENUM('1st Year','2nd Year','3rd Year','4th Year') NOT NULL,
  gpa DECIMAL(4,2) CHECK (gpa >= 1.00 AND gpa <= 5.00),
  PRIMARY KEY (id),
  UNIQUE KEY uq_student_id_no (student_id_no)
) ENGINE=InnoDB;
```

### 2.2 Foreign Keys & Referential Integrity
```sql
CREATE TABLE receipts (
  id BIGINT NOT NULL AUTO_INCREMENT,
  student_id BIGINT NOT NULL,
  ref_no VARCHAR(64) NOT NULL,
  amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),
  paid_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_ref_no (ref_no),
  FOREIGN KEY (student_id) REFERENCES students(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB;
```

### 2.3 CRUD Operations (DML)
```sql
-- CREATE
INSERT INTO students (student_id_no, full_name, year_level, gpa)
VALUES ('2026-00123', 'Lawrence Cortes', '2nd Year', 1.50);

-- READ (filter + search + sort)
SELECT student_id_no, full_name, gpa
FROM students
WHERE year_level = '2nd Year' AND full_name LIKE '%Cortes%'
ORDER BY full_name ASC;

-- UPDATE (always include WHERE!)
UPDATE students
SET year_level = '3rd Year'
WHERE student_id_no = '2026-00123';

-- DELETE (always include WHERE!)
DELETE FROM students
WHERE student_id_no = '2026-00123';
```

### 2.4 `JOIN`s & Aggregates (`COUNT`, `SUM`, `AVG`, `GROUP BY`, `HAVING`)
```sql
SELECT s.student_id_no,
       s.full_name,
       COUNT(r.id) AS payment_count,
       COALESCE(SUM(r.amount), 0) AS total_paid
FROM students s
LEFT JOIN receipts r ON r.student_id = s.id
GROUP BY s.id, s.student_id_no, s.full_name
HAVING total_paid >= 50.00
ORDER BY total_paid DESC;
```

### 2.5 Transactions (`START TRANSACTION`, `COMMIT`, `ROLLBACK`)
```sql
START TRANSACTION;

UPDATE dues_months
SET status = 'paid', ref_no = 'GC-2027-9001', paid_at = CURDATE()
WHERE student_id = 1 AND month_key = 'Jan';

INSERT INTO receipts (student_id, ref_no, label, amount, channel)
VALUES (1, 'GC-2027-9001', 'JANUARY 2027 Council Due', 50.00, 'GCash');

COMMIT; -- Use ROLLBACK; if any step fails!
```

### 2.6 SQL From-Scratch Drills (Ask Gemini Web to Grade These)
1. **Drill 1 (Schema + 3NF):** Design two linked tables (`customers` and `tickets`) from scratch with `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE`, and `CHECK` constraints.
2. **Drill 2 (CRUD):** Write `INSERT`, `SELECT ... WHERE ... LIKE`, `UPDATE`, and `DELETE` queries on your `tickets` table without looking at notes.
3. **Drill 3 (JOIN + GROUP BY):** Write a query listing every customer's name and how many `"open"` tickets they have (including customers with `0` open tickets!).
4. **Drill 4 (Transaction):** Write a `START TRANSACTION ... COMMIT` block that marks an order `"paid"` AND deducts `qty` from `products` while ensuring `stock >= 0`.
5. **Drill 5 (SQL Injection Defense):** Explain why string concatenation `"SELECT * FROM users WHERE id = " + input` is dangerous, and rewrite it using a `PreparedStatement` (`?` placeholder).
