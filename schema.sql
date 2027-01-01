-- ============================================================================
-- ACLC College Ormoc — Student Portal & SMS Management System
-- Normalized 3NF Relational Database Schema (SQLite & MySQL Workbench Ready)
-- ============================================================================
-- Normalization Notes (3NF):
--   1NF: All columns are atomic; repeating groups (grade items, schedules,
--        modules, requirements, dues, receipts, notifications, exam submissions,
--        attendance logs, help desk tickets & messages) live in dedicated child tables.
--   2NF: Every non-key attribute depends on the full primary key.
--   3NF: No transitive dependencies; student profile data is stored ONCE in
--        `students` and referenced via foreign keys (`student_id`).
--        Summary `grades` stores computed per-subject averages refreshed
--        transactionally from `grade_items` (intentional read-optimization).
-- ============================================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id_no     TEXT    NOT NULL UNIQUE,
    first_name        TEXT    NOT NULL,
    full_name         TEXT    NOT NULL,
    course            TEXT    NOT NULL DEFAULT 'BS Information Technology',
    course_short      TEXT    NOT NULL DEFAULT 'BSIT',
    year_level        TEXT    NOT NULL DEFAULT '2nd Year',
    email             TEXT    NOT NULL UNIQUE,
    phone             TEXT    NOT NULL,
    address           TEXT    NOT NULL DEFAULT 'Ormoc City',
    latitude          REAL,
    longitude         REAL,
    guardian          TEXT    NOT NULL,
    avatar            TEXT    NOT NULL DEFAULT '',
    password_hash     TEXT    NOT NULL DEFAULT '',
    gate_enrolled     INTEGER NOT NULL DEFAULT 0 CHECK (gate_enrolled IN (0, 1)),
    enrollment_status TEXT    NOT NULL DEFAULT 'enrolled' CHECK (enrollment_status IN ('applicant', 'requirements_approved', 'enrolled')),
    created_at        TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS course_change_requests (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id        INTEGER NOT NULL,
    requested_course  TEXT    NOT NULL,
    requested_year    TEXT    NOT NULL,
    status            TEXT    NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    created_at        TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    decided_at        TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS grades (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    subject     TEXT    NOT NULL,
    score       INTEGER NOT NULL CHECK (score BETWEEN 50 AND 100),
    tone        TEXT    NOT NULL DEFAULT 'blue' CHECK (tone IN ('blue', 'yellow', 'coral')),
    UNIQUE (student_id, subject),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS grade_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    section     TEXT    NOT NULL DEFAULT 'BSIT 2A',
    subject     TEXT    NOT NULL,
    component   TEXT    NOT NULL CHECK (component IN ('Written', 'Projects', 'Practical', 'Exams')),
    item_name   TEXT    NOT NULL,
    score       REAL    NOT NULL CHECK (score >= 0),
    max_score   REAL    NOT NULL DEFAULT 100 CHECK (max_score > 0),
    source      TEXT    NOT NULL DEFAULT 'manual' CHECK (source IN ('excel', 'exam', 'manual', 'seed')),
    updated_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, subject, component, item_name),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS schedules (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    day_of_week INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6), -- 0=Sun..6=Sat
    day_label   TEXT    NOT NULL,
    subject     TEXT    NOT NULL,
    time_range  TEXT    NOT NULL,
    start_min   INTEGER NOT NULL CHECK (start_min >= 0 AND start_min < 1440),
    end_min     INTEGER NOT NULL CHECK (end_min > start_min AND end_min <= 1440),
    room        TEXT    NOT NULL,
    teacher     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS modules (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    subject     TEXT    NOT NULL,
    title       TEXT    NOT NULL,
    url         TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS exams (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    subject        TEXT    NOT NULL,
    title          TEXT    NOT NULL,
    due_label      TEXT    NOT NULL,
    questions_json TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS exam_submissions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id   INTEGER NOT NULL,
    exam_id      INTEGER NOT NULL,
    answers_json TEXT    NOT NULL,
    score        INTEGER NOT NULL CHECK (score >= 0),
    total        INTEGER NOT NULL CHECK (total > 0),
    submitted_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (student_id, exam_id),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (exam_id)    REFERENCES exams(id)    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS requirements (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    name        TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'missing' CHECK (status IN ('missing', 'submitted', 'approved', 'declined')),
    image_data  TEXT    NOT NULL DEFAULT '',
    note        TEXT    NOT NULL DEFAULT '',
    updated_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS dues_months (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    month_key     TEXT    NOT NULL,
    month_full    TEXT    NOT NULL,
    amount        REAL    NOT NULL CHECK (amount >= 0),
    status        TEXT    NOT NULL DEFAULT 'upcoming' CHECK (status IN ('paid', 'due', 'upcoming', 'locked', 'error')),
    category      TEXT    NOT NULL DEFAULT 'council' CHECK (category IN ('admission', 'council', 'midterm', 'event')),
    error_message TEXT    NOT NULL DEFAULT '',
    ref_no        TEXT    NOT NULL DEFAULT '',
    paid_at       TEXT    NOT NULL DEFAULT '',
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS receipts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    ref_no      TEXT    NOT NULL UNIQUE,
    label       TEXT    NOT NULL,
    amount      REAL    NOT NULL CHECK (amount > 0),
    channel     TEXT    NOT NULL,
    mobile_no   TEXT    NOT NULL DEFAULT '',
    paid_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS cash_qr_tokens (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    token       TEXT    NOT NULL UNIQUE,
    month_key   TEXT    NOT NULL,
    amount      REAL    NOT NULL CHECK (amount > 0),
    used        INTEGER NOT NULL DEFAULT 0 CHECK (used IN (0, 1)),
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attendance_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    date_ymd    TEXT    NOT NULL,
    scanned_at  TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'present' CHECK (status IN ('present', 'late', 'excused')),
    scanned_by  TEXT    NOT NULL DEFAULT 'Campus Guard',
    UNIQUE (student_id, date_ymd),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS help_tickets (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id     INTEGER NOT NULL,
    topic          TEXT    NOT NULL,
    status         TEXT    NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'responded', 'resolved')),
    student_unread INTEGER NOT NULL DEFAULT 0 CHECK (student_unread IN (0, 1)),
    admin_unread   INTEGER NOT NULL DEFAULT 1 CHECK (admin_unread IN (0, 1)),
    created_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS help_messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id   INTEGER NOT NULL,
    sender_role TEXT    NOT NULL CHECK (sender_role IN ('student', 'admin')),
    body        TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ticket_id) REFERENCES help_tickets(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS notifications (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL,
    time_label  TEXT    NOT NULL DEFAULT 'Just now',
    title       TEXT    NOT NULL,
    detail      TEXT    NOT NULL DEFAULT '',
    unread      INTEGER NOT NULL DEFAULT 1 CHECK (unread IN (0, 1)),
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS banners (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL DEFAULT '',
    subtitle    TEXT    NOT NULL DEFAULT '',
    image_url   TEXT    NOT NULL,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS portal_settings (
    key         TEXT    PRIMARY KEY,
    value       TEXT    NOT NULL DEFAULT ''
);
