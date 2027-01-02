-- ============================================================================
-- ACLC College Ormoc — Student Portal & SMIS (MySQL 8.4 3NF Schema)
-- Ready to import into MySQL Server 8.4 and reverse-engineer in MySQL Workbench
-- (Database -> Reverse Engineer -> select aclc_smis -> draw ERD)
-- ============================================================================
-- Normalization Notes (3NF):
--   1NF: Every column stores one atomic value. Repeating items (grade items,
--        requirements, monthly dues, receipts, attendance logs) live in child
--        tables instead of comma-separated strings.
--   2NF: Every non-key column depends on the full primary key.
--   3NF: No transitive dependencies; student profile fields live ONLY in
--        `students` and child tables reference `students(id)` via FOREIGN KEY.
--
-- Intentional Denormalization Justification:
--   `grades` caches each student's rounded average score per subject computed
--   from `grade_items` inside an explicit JDBC transaction. This speeds up
--   Dashboard AVG() and per-subject reporting without losing source-of-truth
--   data in `grade_items`.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS aclc_smis
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE aclc_smis;

-- 1. STUDENTS (Master table)
CREATE TABLE IF NOT EXISTS students (
    id                BIGINT       NOT NULL AUTO_INCREMENT,
    student_id_no     VARCHAR(32)  NOT NULL,
    first_name        VARCHAR(60)  NOT NULL,
    full_name         VARCHAR(120) NOT NULL,
    course            VARCHAR(100) NOT NULL DEFAULT 'BS Information Technology',
    course_short      VARCHAR(16)  NOT NULL DEFAULT 'BSIT',
    year_level        VARCHAR(20)  NOT NULL DEFAULT '1st Year',
    email             VARCHAR(120) NOT NULL,
    phone             VARCHAR(32)  NOT NULL DEFAULT '+63 912 000 0000',
    address           VARCHAR(160) NOT NULL DEFAULT 'Ormoc City',
    guardian          VARCHAR(120) NOT NULL DEFAULT 'Parent / Guardian',
    enrollment_status ENUM('applicant', 'requirements_approved', 'enrolled') NOT NULL DEFAULT 'enrolled',
    created_at        TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_students_id_no (student_id_no),
    UNIQUE KEY uq_students_email (email),
    CONSTRAINT chk_students_name_len CHECK (CHAR_LENGTH(TRIM(full_name)) >= 3),
    CONSTRAINT chk_students_email_at CHECK (email LIKE '%@%')
) ENGINE=InnoDB;

-- 2. GRADE_ITEMS (Atomic source-of-truth scores per student/subject/component)
CREATE TABLE IF NOT EXISTS grade_items (
    id          BIGINT        NOT NULL AUTO_INCREMENT,
    student_id  BIGINT        NOT NULL,
    section     VARCHAR(32)   NOT NULL DEFAULT 'BSIT 2A',
    subject     VARCHAR(100)  NOT NULL,
    component   ENUM('Written', 'Projects', 'Practical', 'Exams') NOT NULL,
    item_name   VARCHAR(100)  NOT NULL,
    score       DECIMAL(6, 2) NOT NULL,
    max_score   DECIMAL(6, 2) NOT NULL DEFAULT 100.00,
    updated_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_grade_item (student_id, subject, component, item_name),
    CONSTRAINT chk_grade_score_nonneg CHECK (score >= 0),
    CONSTRAINT chk_grade_max_pos CHECK (max_score > 0),
    CONSTRAINT fk_grade_items_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 3. GRADES (Intentional denormalized per-subject summary, synced from grade_items)
CREATE TABLE IF NOT EXISTS grades (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    student_id  BIGINT       NOT NULL,
    subject     VARCHAR(100) NOT NULL,
    score       INT          NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_grades_student_subject (student_id, subject),
    CONSTRAINT chk_grades_range CHECK (score BETWEEN 50 AND 100),
    CONSTRAINT fk_grades_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 4. REQUIREMENTS (5 standard admission/enrollment documents per student)
CREATE TABLE IF NOT EXISTS requirements (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    student_id  BIGINT       NOT NULL,
    name        VARCHAR(80)  NOT NULL,
    status      ENUM('missing', 'submitted', 'approved', 'declined') NOT NULL DEFAULT 'missing',
    note        VARCHAR(200) NOT NULL DEFAULT 'Required for enrollment',
    updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_requirements_student_name (student_id, name),
    CONSTRAINT fk_requirements_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 5. DUES_MONTHS (Council / semester monthly dues obligations)
CREATE TABLE IF NOT EXISTS dues_months (
    id          BIGINT        NOT NULL AUTO_INCREMENT,
    student_id  BIGINT        NOT NULL,
    month_key   VARCHAR(16)   NOT NULL,
    month_full  VARCHAR(40)   NOT NULL,
    amount      DECIMAL(10,2) NOT NULL DEFAULT 50.00,
    status      ENUM('paid', 'due', 'upcoming', 'locked') NOT NULL DEFAULT 'upcoming',
    ref_no      VARCHAR(40)   NOT NULL DEFAULT '',
    paid_at     VARCHAR(40)   NOT NULL DEFAULT '',
    PRIMARY KEY (id),
    UNIQUE KEY uq_dues_student_month (student_id, month_key),
    CONSTRAINT chk_dues_amount CHECK (amount >= 0),
    CONSTRAINT fk_dues_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 6. RECEIPTS (Immutable payment audit trail linked to dues_months & students)
CREATE TABLE IF NOT EXISTS receipts (
    id             BIGINT        NOT NULL AUTO_INCREMENT,
    student_id     BIGINT        NOT NULL,
    dues_month_id  BIGINT        NULL,
    ref_no         VARCHAR(40)   NOT NULL,
    label          VARCHAR(100)  NOT NULL,
    amount         DECIMAL(10,2) NOT NULL,
    channel        VARCHAR(32)   NOT NULL DEFAULT 'Cash',
    paid_at        TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_receipts_ref_no (ref_no),
    CONSTRAINT chk_receipts_amount CHECK (amount > 0),
    CONSTRAINT fk_receipts_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_receipts_dues
        FOREIGN KEY (dues_month_id) REFERENCES dues_months(id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 7. ATTENDANCE_LOGS (Daily gate scan records)
CREATE TABLE IF NOT EXISTS attendance_logs (
    id          BIGINT      NOT NULL AUTO_INCREMENT,
    student_id  BIGINT      NOT NULL,
    date_ymd    DATE        NOT NULL,
    scanned_at  VARCHAR(24) NOT NULL DEFAULT '08:00 AM',
    status      ENUM('present', 'late', 'excused') NOT NULL DEFAULT 'present',
    scanned_by  VARCHAR(60) NOT NULL DEFAULT 'Campus Guard',
    PRIMARY KEY (id),
    UNIQUE KEY uq_attendance_student_date (student_id, date_ymd),
    CONSTRAINT fk_attendance_student
        FOREIGN KEY (student_id) REFERENCES students(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- IDEMPOTENT SEED DATA (Safe to run multiple times using INSERT IGNORE)
-- ============================================================================
INSERT IGNORE INTO students
    (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, enrollment_status)
VALUES
    ('2026-00123', 'Lawrence', 'Lawrence Cortes', 'BS Information Technology', 'BSIT', '2nd Year', 'lawrence.cortes@aclc.edu.ph', '+63 912 345 6789', 'Ormoc City', 'Maria Cortes', 'enrolled'),
    ('2026-00124', 'Ana', 'Ana Reyes', 'BS Computer Science', 'BSCS', '1st Year', 'ana.reyes@aclc.edu.ph', '+63 917 555 0192', 'Ormoc City', 'Elena Reyes', 'enrolled');

SET @sid1 := (SELECT id FROM students WHERE student_id_no = '2026-00123' LIMIT 1);
SET @sid2 := (SELECT id FROM students WHERE student_id_no = '2026-00124' LIMIT 1);

-- All 5 standard requirements per student
INSERT IGNORE INTO requirements (student_id, name, status, note) VALUES
    (@sid1, 'Form 138', 'approved', 'Verified by Registrar'),
    (@sid1, 'Good Moral', 'approved', 'Verified by Registrar'),
    (@sid1, 'Birth Certificate', 'submitted', 'PSA copy uploaded'),
    (@sid1, '2x2 Photo', 'missing', 'White background (2 pcs)'),
    (@sid1, 'Medical Certificate', 'missing', 'Campus clinic clearance'),
    (@sid2, 'Form 138', 'submitted', 'Pending Registrar check'),
    (@sid2, 'Good Moral', 'missing', 'Signed certificate needed'),
    (@sid2, 'Birth Certificate', 'missing', 'PSA copy required'),
    (@sid2, '2x2 Photo', 'missing', 'White background (2 pcs)'),
    (@sid2, 'Medical Certificate', 'missing', 'Campus clinic clearance');

-- Sample grade_items
INSERT IGNORE INTO grade_items (student_id, section, subject, component, item_name, score, max_score) VALUES
    (@sid1, 'BSIT 2A', 'Data Structures', 'Written', 'Quiz 1: Arrays', 92.00, 100.00),
    (@sid1, 'BSIT 2A', 'Data Structures', 'Projects', 'Project 1: Linked List', 95.00, 100.00),
    (@sid1, 'BSIT 2A', 'Database Systems', 'Practical', 'Lab 1: 3NF ERD', 90.00, 100.00),
    (@sid1, 'BSIT 2A', 'Database Systems', 'Exams', 'Midterm Exam', 88.00, 100.00),
    (@sid2, 'BSCS 1A', 'Programming 1', 'Written', 'Quiz 1: Loops', 89.00, 100.00),
    (@sid2, 'BSCS 1A', 'Programming 1', 'Practical', 'Lab 1: Arrays', 94.00, 100.00);

-- Sync denormalized `grades` summary table from `grade_items`
INSERT INTO grades (student_id, subject, score)
SELECT student_id, subject, LEAST(100, GREATEST(50, ROUND(AVG((score / max_score) * 100))))
FROM grade_items
GROUP BY student_id, subject
ON DUPLICATE KEY UPDATE score = VALUES(score);

-- Sample dues_months
INSERT IGNORE INTO dues_months (student_id, month_key, month_full, amount, status, ref_no, paid_at) VALUES
    (@sid1, 'Oct', 'OCTOBER 2026', 50.00, 'paid', 'GC-2026-01472', '2026-10-15'),
    (@sid1, 'Nov', 'NOVEMBER 2026', 50.00, 'paid', 'GC-2026-01948', '2026-11-14'),
    (@sid1, 'Dec', 'DECEMBER 2026', 50.00, 'due', '', ''),
    (@sid1, 'Jan', 'JANUARY 2027', 50.00, 'upcoming', '', ''),
    (@sid2, 'Oct', 'OCTOBER 2026', 50.00, 'paid', 'CSH-2026-02101', '2026-10-18'),
    (@sid2, 'Nov', 'NOVEMBER 2026', 50.00, 'due', '', '');

-- Sample receipts linked to paid dues_months
INSERT IGNORE INTO receipts (student_id, dues_month_id, ref_no, label, amount, channel)
SELECT d.student_id, d.id, d.ref_no, CONCAT(d.month_full, ' Council Due'), d.amount,
       CASE WHEN d.ref_no LIKE 'GC-%' THEN 'GCash' ELSE 'Cash' END
FROM dues_months d
WHERE d.status = 'paid' AND d.ref_no <> '';

-- Sample attendance logs
INSERT IGNORE INTO attendance_logs (student_id, date_ymd, scanned_at, status, scanned_by) VALUES
    (@sid1, '2027-01-02', '07:55 AM', 'present', 'Gate 1'),
    (@sid2, '2027-01-02', '08:12 AM', 'late', 'Gate 1');
