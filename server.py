#!/usr/bin/env python3
"""ACLC Student Portal — Dual SQLite / Supabase PostgreSQL Backend & Static Server.

Runs with zero external dependencies on local SQLite (aclc_portal.db), and
automatically switches to Supabase PostgreSQL when DATABASE_URL is set (Render).
"""

import base64
import datetime
import hashlib
import hmac
import json
import os
import random
import re
import secrets
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

try:
    from zoneinfo import ZoneInfo
    PH_TZ = ZoneInfo("Asia/Manila")
except Exception:
    PH_TZ = datetime.timezone(datetime.timedelta(hours=8))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
SUPABASE_SCHEMA_PATH = os.path.join(BASE_DIR, "supabase_schema.sql")


def _load_dotenv_files():
    """Load key=value pairs from repo .env or ~/.env without overriding real env vars."""
    candidates = [
        os.path.join(BASE_DIR, ".env"),
        os.path.expanduser("~/.env"),
    ]
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as fh:
                for raw_line in fh:
                    line = raw_line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    if k and k not in os.environ:
                        os.environ[k] = v
        except Exception:
            pass


_load_dotenv_files()

DB_PATH = os.environ.get("ACLC_DB_PATH") or os.path.join(BASE_DIR, "aclc_portal.db")

_PSYCOPG2 = None
_PSYCOPG2_EXTRAS = None
INTEGRITY_ERRORS = (sqlite3.IntegrityError,)


def _ensure_psycopg2():
    global _PSYCOPG2, _PSYCOPG2_EXTRAS, INTEGRITY_ERRORS
    if _PSYCOPG2 is None:
        import psycopg2
        import psycopg2.extras
        _PSYCOPG2 = psycopg2
        _PSYCOPG2_EXTRAS = psycopg2.extras
        INTEGRITY_ERRORS = (sqlite3.IntegrityError, psycopg2.IntegrityError)
    return _PSYCOPG2, _PSYCOPG2_EXTRAS


def get_database_url():
    return (os.environ.get("DATABASE_URL") or "").strip()


def is_postgres():
    url = get_database_url()
    return url.startswith("postgres://") or url.startswith("postgresql://")


def now_ph():
    return datetime.datetime.now(PH_TZ)


def today_ymd_ph():
    return now_ph().strftime("%Y-%m-%d")


def today_label_ph():
    return now_ph().strftime("%b %d, %Y")


def now_time_label_ph():
    return now_ph().strftime("%I:%M %p").lstrip("0")


def course_to_short(course_name):
    c = (course_name or "").strip()
    short_map = {
        "BS Information Technology": "BSIT",
        "BS Computer Science": "BSCS",
        "BS Hospitality Management": "BSHM",
        "BS Tourism Management": "BSTM",
        "BS Criminology": "BSCRIM",
    }
    if c in short_map:
        return short_map[c]
    low = c.lower()
    if "computer science" in low:
        return "BSCS"
    if "hospitality" in low:
        return "BSHM"
    if "tourism" in low:
        return "BSTM"
    if "criminology" in low:
        return "BSCRIM"
    if "information technology" in low:
        return "BSIT"
    return "".join(w[0] for w in c.split() if w and w[0].isupper())[:6] or "BSIT"


def title_case_name(raw):
    cleaned = " ".join(str(raw or "").split())
    if not cleaned:
        return ""
    out = []
    for part in cleaned.split(" "):
        if not part:
            continue
        if part.islower() or part.isupper():
            out.append(part[0].upper() + part[1:].lower())
        else:
            out.append(part[0].upper() + part[1:])
    return " ".join(out)


def hash_password(plain):
    pw = str(plain or "")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt), 120_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_password(plain, stored):
    raw = str(stored or "").strip()
    if not raw or "$" not in raw:
        return False
    parts = raw.split("$")
    if len(parts) != 3 or parts[0] != "pbkdf2_sha256":
        return False
    try:
        salt_bytes = bytes.fromhex(parts[1])
        expected = parts[2]
    except Exception:
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", str(plain or "").encode("utf-8"), salt_bytes, 120_000).hex()
    return hmac.compare_digest(candidate, expected)


def _sanitize_student(row_dict):
    if not row_dict:
        return row_dict
    d = dict(row_dict)
    raw_hash = (d.pop("password_hash", "") or "").strip()
    d["has_password"] = bool(raw_hash)
    return d


def _row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for k, v in list(d.items()):
        if isinstance(v, (datetime.datetime, datetime.date)):
            d[k] = v.isoformat()
    return d


class DbWrapper:
    """Thin unified wrapper for SQLite and PostgreSQL (Supabase)."""

    def __init__(self, conn, mode):
        self.conn = conn
        self.mode = mode
        self._in_tx = False

    def _sql(self, sql):
        if self.mode == "postgres":
            return sql.replace("?", "%s")
        return sql

    def execute(self, sql, params=()):
        q = self._sql(sql)
        if self.mode == "postgres":
            cur = self.conn.cursor(cursor_factory=_PSYCOPG2_EXTRAS.RealDictCursor)
            cur.execute(q, params)
            return cur
        return self.conn.execute(q, params)

    def executemany(self, sql, seq_params):
        q = self._sql(sql)
        if self.mode == "postgres":
            cur = self.conn.cursor(cursor_factory=_PSYCOPG2_EXTRAS.RealDictCursor)
            cur.executemany(q, seq_params)
            return cur
        return self.conn.executemany(q, seq_params)

    def insert_get_id(self, sql, params=()):
        if self.mode == "postgres":
            q = self._sql(sql.rstrip().rstrip(";")) + " RETURNING id"
            cur = self.conn.cursor(cursor_factory=_PSYCOPG2_EXTRAS.RealDictCursor)
            cur.execute(q, params)
            row = cur.fetchone()
            return int(row["id"]) if row else 0
        cur = self.conn.execute(sql, params)
        return int(cur.lastrowid or 0)

    def begin(self):
        if self.mode == "sqlite":
            if not self.conn.in_transaction:
                self.conn.execute("BEGIN")
        self._in_tx = True

    def commit(self):
        self.conn.commit()
        self._in_tx = False

    def rollback(self):
        try:
            self.conn.rollback()
        except Exception:
            pass
        self._in_tx = False

    def close(self):
        self.conn.close()


def get_db():
    if is_postgres():
        psycopg2, _ = _ensure_psycopg2()
        url = get_database_url()
        if "sslmode=" not in url and "localhost" not in url and "127.0.0.1" not in url:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}sslmode=require"
        conn = psycopg2.connect(url)
        conn.autocommit = False
        return DbWrapper(conn, "postgres")
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return DbWrapper(conn, "sqlite")


def get_supabase_config():
    url = (
        os.environ.get("SUPABASE_URL")
        or os.environ.get("NEXT_PUBLIC_SUPABASE_URL")
        or os.environ.get("VITE_SUPABASE_URL")
        or ""
    ).strip().rstrip("/")
    key = (
        os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        or os.environ.get("SUPABASE_KEY")
        or os.environ.get("SUPABASE_ANON_KEY")
        or os.environ.get("NEXT_PUBLIC_SUPABASE_ANON_KEY")
        or os.environ.get("VITE_SUPABASE_ANON_KEY")
        or ""
    ).strip()
    return (url, key) if (url and key) else (None, None)


def _supabase_request(method, endpoint, body_bytes=None, content_type="application/json", extra_headers=None):
    url, key = get_supabase_config()
    if not url or not key:
        raise RuntimeError("Supabase not configured")
    req = urllib.request.Request(f"{url}{endpoint}", data=body_bytes, method=method)
    req.add_header("apikey", key)
    req.add_header("Authorization", f"Bearer {key}")
    if content_type:
        req.add_header("Content-Type", content_type)
    if extra_headers:
        for hk, hv in extra_headers.items():
            req.add_header(hk, hv)
    with urllib.request.urlopen(req, timeout=12) as resp:
        raw = resp.read()
        return json.loads(raw.decode("utf-8")) if raw else None


def supabase_upload_banner_image(data_url):
    """Upload a base64 data URL image to Supabase Storage bucket 'banners' and return its public URL."""
    url, _ = get_supabase_config()
    m = re.match(r"^data:(image/[a-zA-Z0-9.+-]+);base64,(.+)$", data_url, re.S)
    if not m:
        return data_url
    mime = m.group(1).lower()
    raw_bytes = base64.b64decode(m.group(2))
    ext_map = {"image/jpeg": "jpg", "image/jpg": "jpg", "image/png": "png", "image/webp": "webp", "image/gif": "gif"}
    ext = ext_map.get(mime, "png")
    filename = f"banner_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{ext}"
    _supabase_request(
        "POST",
        f"/storage/v1/object/banners/{filename}",
        body_bytes=raw_bytes,
        content_type=mime,
        extra_headers={"x-upsert": "true"},
    )
    return f"{url}/storage/v1/object/public/banners/{filename}"


def list_banners(conn):
    """Return banners from Supabase Storage/API when configured, else local DB table."""
    url, key = get_supabase_config()
    if url and key:
        try:
            rows = _supabase_request("GET", "/rest/v1/banners?select=*&order=sort_order.asc,id.asc")
            if isinstance(rows, list):
                return rows, True
        except Exception:
            pass
    local_rows = [_row_to_dict(r) for r in conn.execute("SELECT * FROM banners ORDER BY sort_order ASC, id ASC").fetchall()]
    return local_rows, False


REQUIRED_DOCS = (
    "Form 138",
    "Good Moral",
    "Birth Certificate",
    "2x2 Photo",
    "Medical Certificate",
)

DEFAULT_CONTACTS = [
    {"role": "Registrar & Enrollment", "name": "Ms. Elena Santos", "place": "Registrar Window 1 · Mon–Sat"},
    {"role": "MIS / Portal Support", "name": "Mr. Marco Villanueva", "place": "MIS Office, Rm 102"},
    {"role": "Cashier & Council Dues", "name": "Ms. Carla Mendoza", "place": "Finance Counter · Ground Floor"},
    {"role": "BSIT Student Council", "name": "Mr. Kevin Bautista", "place": "Student Lounge · 2nd Floor"},
]

TONE_CYCLE = ("blue", "yellow")

SAMPLE_GRADE_ITEMS = [
    ("Data Structures", "Written", "Quiz 1", 92),
    ("Data Structures", "Written", "Quiz 2", 89),
    ("Data Structures", "Projects", "Project 1", 95),
    ("Data Structures", "Practical", "Lab 1", 91),
    ("Data Structures", "Exams", "Prelim", 93),
    ("Programming", "Written", "Quiz 1", 86),
    ("Programming", "Projects", "Project 1", 90),
    ("Programming", "Practical", "Lab 1", 89),
    ("Programming", "Exams", "Prelim", 87),
    ("Discrete Math", "Written", "Quiz 1", 90),
    ("Discrete Math", "Projects", "Project 1", 92),
    ("Discrete Math", "Practical", "Lab 1", 88),
    ("Discrete Math", "Exams", "Prelim", 90),
    ("Web Systems", "Written", "Quiz 1", 94),
    ("Web Systems", "Projects", "Project 1", 96),
    ("Web Systems", "Practical", "Lab 1", 93),
    ("Web Systems", "Exams", "Prelim", 93),
    ("Database Management System 1", "Written", "Quiz 1", 88),
    ("Database Management System 1", "Projects", "Project 1", 91),
    ("Database Management System 1", "Practical", "Lab 1", 90),
    ("Database Management System 1", "Exams", "Prelim", 87),
    ("Networking 1", "Written", "Quiz 1", 90),
    ("Networking 1", "Projects", "Project 1", 92),
    ("Networking 1", "Practical", "Lab 1", 91),
    ("Networking 1", "Exams", "Prelim", 91),
]

SCHED_SEED = [
    (1, "Mon", "Data Comm & Networking 1 LEC", "8:00–9:00 AM", 480, 540, "B404", "Engr. R. Santos"),
    (1, "Mon", "Data Comm & Networking 1 LAB", "9:00–10:30 AM", 540, 630, "SLAB 2", "Engr. R. Santos"),
    (1, "Mon", "Human Computer Interaction LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. M. Reyes"),
    (1, "Mon", "Data Analysis", "1:00–2:30 PM", 780, 870, "C106", "Prof. L. Cruz"),
    (1, "Mon", "Database Management System 1", "4:00–5:30 PM", 960, 1050, "SLAB 1", "Prof. D. Mendoza"),
    (2, "Tue", "Data Structures & Algorithms", "9:00–10:30 AM", 540, 630, "SLAB 2", "Prof. K. Villanueva"),
    (2, "Tue", "Calculus-Based Physics 1", "1:00–2:30 PM", 780, 870, "C106", "Engr. J. Navarro"),
    (3, "Wed", "Human Computer Interaction LEC", "8:30–10:30 AM", 510, 630, "C106", "Prof. M. Reyes"),
    (3, "Wed", "Data Structures LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. K. Villanueva"),
    (3, "Wed", "Homeroom", "5:30–6:30 PM", 1050, 1110, "C106", "Prof. A. Flores"),
    (4, "Thu", "Data Comm & Networking 1 LEC", "8:00–9:00 AM", 480, 540, "B404", "Engr. R. Santos"),
    (4, "Thu", "Data Analysis", "1:00–2:30 PM", 780, 870, "C106", "Prof. L. Cruz"),
    (4, "Thu", "Calculus-Based Physics 1", "2:30–4:00 PM", 870, 960, "C106", "Engr. J. Navarro"),
    (4, "Thu", "Database Management System 1", "4:00–5:30 PM", 960, 1050, "SLAB 1", "Prof. D. Mendoza"),
    (5, "Fri", "Web Systems & Technologies", "9:00–11:00 AM", 540, 660, "SLAB 1", "Prof. C. Bautista"),
    (5, "Fri", "Software Engineering", "1:30–3:00 PM", 810, 900, "B402", "Prof. E. Lim"),
    (6, "Sat", "Data Structures LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. K. Villanueva"),
    (6, "Sat", "Individual / Dual Sports", "2:30–3:30 PM", 870, 930, "Gym", "Coach T. Ramos"),
]

MODULES_SEED = [
    ("Data Structures", "Module 1: Arrays, Linked Lists & Big-O", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures"),
    ("Data Structures", "Module 2: Stacks, Queues & Binary Trees", "https://visualgo.net/en/bst"),
    ("Database Management System 1", "Module 1: ERD & 3NF Normalization Guide", "https://dev.mysql.com/doc/workbench/en/"),
    ("Data Comm & Networking 1", "Module 1: OSI Model & TCP/IP Layers", "https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/"),
    ("Human Computer Interaction", "Module 1: Usability Heuristics & Prototyping", "https://www.nngroup.com/articles/ten-usability-heuristics/"),
]


def _migrate_sqlite(raw_conn):
    """Non-destructive migrations for existing local aclc_portal.db files."""
    stu_cols = {r[1] for r in raw_conn.execute("PRAGMA table_info(students)").fetchall()}
    if stu_cols:
        if "latitude" not in stu_cols:
            raw_conn.execute("ALTER TABLE students ADD COLUMN latitude REAL")
        if "longitude" not in stu_cols:
            raw_conn.execute("ALTER TABLE students ADD COLUMN longitude REAL")
        if "enrollment_status" not in stu_cols:
            raw_conn.execute("ALTER TABLE students ADD COLUMN enrollment_status TEXT NOT NULL DEFAULT 'enrolled'")
        if "password_hash" not in stu_cols:
            raw_conn.execute("ALTER TABLE students ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")

    dues_cols = {r[1] for r in raw_conn.execute("PRAGMA table_info(dues_months)").fetchall()}
    if dues_cols and ("category" not in dues_cols or "error_message" not in dues_cols):
        raw_conn.execute("PRAGMA foreign_keys = OFF")
        raw_conn.execute("""
            CREATE TABLE dues_months_new (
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
            )
        """)
        raw_conn.execute("""
            INSERT INTO dues_months_new (id, student_id, month_key, month_full, amount, status, category, error_message, ref_no, paid_at)
            SELECT id, student_id, month_key, month_full, amount, status, 'council', '', ref_no, paid_at
            FROM dues_months
        """)
        raw_conn.execute("DROP TABLE dues_months")
        raw_conn.execute("ALTER TABLE dues_months_new RENAME TO dues_months")
        raw_conn.execute("PRAGMA foreign_keys = ON")

    # Ensure grades has UNIQUE(student_id, subject)
    idx_list = raw_conn.execute("PRAGMA index_list(grades)").fetchall()
    has_uniq = False
    for idx in idx_list:
        if idx[2]:  # unique
            cols = [c[2] for c in raw_conn.execute(f"PRAGMA index_info({idx[1]})").fetchall()]
            if cols == ["student_id", "subject"]:
                has_uniq = True
                break
    if not has_uniq:
        raw_conn.execute("PRAGMA foreign_keys = OFF")
        raw_conn.execute("""
            CREATE TABLE grades_new (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id  INTEGER NOT NULL,
                subject     TEXT    NOT NULL,
                score       INTEGER NOT NULL CHECK (score BETWEEN 50 AND 100),
                tone        TEXT    NOT NULL DEFAULT 'blue' CHECK (tone IN ('blue', 'yellow', 'coral')),
                UNIQUE (student_id, subject),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE ON UPDATE CASCADE
            )
        """)
        raw_conn.execute("""
            INSERT OR REPLACE INTO grades_new (id, student_id, subject, score, tone)
            SELECT MAX(id), student_id, subject, ROUND(AVG(score)), MAX(tone)
            FROM grades GROUP BY student_id, subject
        """)
        raw_conn.execute("DROP TABLE grades")
        raw_conn.execute("ALTER TABLE grades_new RENAME TO grades")
        raw_conn.execute("PRAGMA foreign_keys = ON")


def recompute_student_grades(conn, student_id):
    """Recompute summary `grades` rows from `grade_items` using SQL AVG() GROUP BY."""
    agg_rows = conn.execute(
        """SELECT subject, ROUND(AVG((score / max_score) * 100.0)) AS avg_score
           FROM grade_items
           WHERE student_id = ?
           GROUP BY subject
           ORDER BY MIN(id) ASC""",
        (student_id,),
    ).fetchall()
    conn.execute("DELETE FROM grades WHERE student_id = ?", (student_id,))
    for idx, r in enumerate(agg_rows):
        avg_sc = max(50, min(100, int(round(float(r["avg_score"] or 75)))))
        tone = TONE_CYCLE[idx % len(TONE_CYCLE)]
        conn.execute(
            "INSERT INTO grades (student_id, subject, score, tone) VALUES (?, ?, ?, ?)",
            (student_id, r["subject"], avg_sc, tone),
        )


def upsert_grade_item(conn, student_id, section, subject, component, item_name, score, max_score=100.0, source="manual"):
    valid_components = {"Written", "Projects", "Practical", "Exams"}
    comp = component.strip().title() if component else "Written"
    if comp == "Written Works" or comp == "Written Work":
        comp = "Written"
    elif comp == "Project":
        comp = "Projects"
    elif comp == "Exam":
        comp = "Exams"
    if comp not in valid_components:
        comp = "Written"
    subj = (subject or "General").strip()
    it = (item_name or "Item 1").strip()
    sec = (section or "BSIT 2A").strip()
    sc = max(0.0, float(score))
    mx = max(1.0, float(max_score or 100.0))
    if conn.mode == "postgres":
        conn.execute(
            """INSERT INTO grade_items (student_id, section, subject, component, item_name, score, max_score, source, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, NOW())
               ON CONFLICT (student_id, subject, component, item_name)
               DO UPDATE SET section = EXCLUDED.section, score = EXCLUDED.score, max_score = EXCLUDED.max_score, source = EXCLUDED.source, updated_at = NOW()""",
            (student_id, sec, subj, comp, it, sc, mx, source),
        )
    else:
        conn.execute(
            """INSERT INTO grade_items (student_id, section, subject, component, item_name, score, max_score, source, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT (student_id, subject, component, item_name)
               DO UPDATE SET section = excluded.section, score = excluded.score, max_score = excluded.max_score, source = excluded.source, updated_at = CURRENT_TIMESTAMP""",
            (student_id, sec, subj, comp, it, sc, mx, source),
        )


def _seed_sample_grade_items(conn, sid, section="BSIT 2A"):
    for subj, comp, item, score in SAMPLE_GRADE_ITEMS:
        upsert_grade_item(conn, sid, section, subj, comp, item, score, 100.0, "seed")
    recompute_student_grades(conn, sid)


def _upsert_setting(conn, key, value):
    conn.execute(
        """INSERT INTO portal_settings (key, value) VALUES (?, ?)
           ON CONFLICT (key) DO UPDATE SET value = excluded.value"""
        if conn.mode == "sqlite"
        else """INSERT INTO portal_settings (key, value) VALUES (?, ?)
                ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value""",
        (key, value),
    )


def _seed_exams(conn):
    if conn.execute("SELECT COUNT(*) AS c FROM exams").fetchone()["c"] > 0:
        return
    exams_seed = [
        (
            "Data Structures",
            "Midterm Online Exam",
            "Jan 18",
            json.dumps([
                {
                    "q": "What is the average-case time complexity of searching in a balanced Binary Search Tree?",
                    "options": ["A. O(1)", "B. O(log n)", "C. O(n)", "D. O(n log n)"],
                    "answer": 1,
                },
                {
                    "q": "Which data structure follows the LIFO (Last-In, First-Out) principle?",
                    "options": ["A. Queue", "B. Linked List", "C. Stack", "D. Hash Table"],
                    "answer": 2,
                },
                {
                    "q": "Which traversal of a Binary Search Tree visits nodes in sorted ascending order?",
                    "options": ["A. Pre-order", "B. In-order", "C. Post-order", "D. Level-order"],
                    "answer": 1,
                },
                {
                    "q": "What is the worst-case time complexity of QuickSort when the pivot is always the smallest element?",
                    "options": ["A. O(n)", "B. O(n log n)", "C. O(n^2)", "D. O(log n)"],
                    "answer": 2,
                },
            ]),
        ),
        (
            "Database Management System 1",
            "Prefinal Online Exam — SQL & 3NF",
            "Jan 20",
            json.dumps([
                {
                    "q": "Which normal form eliminates transitive dependencies between non-key attributes?",
                    "options": ["A. 1NF", "B. 2NF", "C. 3NF", "D. Unnormalized"],
                    "answer": 2,
                },
                {
                    "q": "Which SQL clause is used to filter grouped aggregate results?",
                    "options": ["A. WHERE", "B. HAVING", "C. ORDER BY", "D. JOIN"],
                    "answer": 1,
                },
                {
                    "q": "Why should PreparedStatement / parameterized queries be used in database apps?",
                    "options": ["A. Faster CSS rendering", "B. Prevents SQL injection", "C. Replaces primary keys", "D. Removes foreign keys"],
                    "answer": 1,
                },
            ]),
        ),
    ]
    conn.executemany(
        "INSERT INTO exams (subject, title, due_label, questions_json) VALUES (?, ?, ?, ?)",
        exams_seed,
    )


def init_db():
    conn = get_db()
    try:
        if conn.mode == "postgres":
            with open(SUPABASE_SCHEMA_PATH, "r", encoding="utf-8") as f:
                ddl = f.read()
            # Execute DDL statements (ignoring storage policy errors if non-supabase Postgres)
            for chunk in ddl.split(";"):
                stmt = chunk.strip()
                if not stmt or stmt.startswith("--"):
                    continue
                if "storage." in stmt.lower():
                    try:
                        conn.execute(stmt)
                        conn.commit()
                    except Exception:
                        conn.rollback()
                    continue
                conn.execute(stmt)
            try:
                conn.execute("ALTER TABLE public.students ADD COLUMN IF NOT EXISTS password_hash TEXT NOT NULL DEFAULT ''")
            except Exception:
                conn.rollback()
            conn.commit()
        else:
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                conn.conn.executescript(f.read())
            _migrate_sqlite(conn.conn)
            conn.commit()

        _seed_exams(conn)

        # Safe migration: ensure existing students have all 5 restored REQUIRED_DOCS
        old_doc_names = ("Permit", "Receipt", "Promissory Note (Signed)")
        all_stu_rows = conn.execute("SELECT id FROM students").fetchall()
        for sr in all_stu_rows:
            s_id = sr["id"]
            existing_rows = conn.execute("SELECT id, name, status FROM requirements WHERE student_id = ?", (s_id,)).fetchall()
            existing_names = {r["name"] for r in existing_rows}
            has_any_new = any(n in existing_names for n in REQUIRED_DOCS)
            if not has_any_new:
                # Replace missing old-3 placeholder rows with the 5 restored docs; keep any already uploaded/approved old rows
                for r in existing_rows:
                    if r["name"] in old_doc_names and r["status"] == "missing":
                        conn.execute("DELETE FROM requirements WHERE id = ?", (r["id"],))
                existing_names = {
                    r["name"] for r in conn.execute("SELECT name FROM requirements WHERE student_id = ?", (s_id,)).fetchall()
                }
            for rname in REQUIRED_DOCS:
                if rname not in existing_names:
                    conn.execute(
                        "INSERT INTO requirements (student_id, name, status) VALUES (?, ?, 'missing')",
                        (s_id, rname),
                    )
        conn.commit()

        cur = conn.execute("SELECT COUNT(*) AS c FROM students")
        if int(cur.fetchone()["c"]) == 0:
            sid = conn.insert_get_id(
                """INSERT INTO students
                   (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, gate_enrolled, enrollment_status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 'enrolled')""",
                (
                    "2026-00123",
                    "Lawrence",
                    "Lawrence Cortes",
                    "BS Information Technology",
                    "BSIT",
                    "2nd Year",
                    "lawrence.cortes@aclc.edu.ph",
                    "+63 912 345 6789",
                    "Ormoc City",
                    "Maria Cortes",
                ),
            )

            _seed_sample_grade_items(conn, sid, "BSIT 2A")
            conn.executemany(
                """INSERT INTO schedules (day_of_week, day_label, subject, time_range, start_min, end_min, room, teacher)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                SCHED_SEED,
            )
            conn.executemany(
                "INSERT INTO modules (subject, title, url) VALUES (?, ?, ?)",
                MODULES_SEED,
            )
            conn.executemany(
                "INSERT INTO requirements (student_id, name, status) VALUES (?, ?, 'missing')",
                [(sid, r) for r in REQUIRED_DOCS],
            )
            dues_seed = [
                ("Oct", "OCTOBER 2026", 50.0, "paid", "council", "", "#019412", "Oct 15, 2026"),
                ("Nov", "NOVEMBER 2026", 50.0, "paid", "council", "", "#021044", "Nov 14, 2026"),
                ("Dec", "DECEMBER 2026", 50.0, "paid", "council", "", "#022871", "Dec 12, 2026"),
                ("Jan", "JANUARY 2027", 50.0, "due", "council", "", "", ""),
                ("Feb", "FEBRUARY 2027", 50.0, "upcoming", "council", "", "", ""),
            ]
            conn.executemany(
                """INSERT INTO dues_months (student_id, month_key, month_full, amount, status, category, error_message, ref_no, paid_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [(sid, k, f, a, st, cat, err, r, p) for k, f, a, st, cat, err, r, p in dues_seed],
            )
            notif_seed = [
                ("2h", "Midterm permit cleared", "Exams start January 18.", 1),
                ("1d", "January dues, ₱50.00", "GCash or cash to your officer.", 1),
                ("2d", "Requirements needed", "Upload Permit, Receipt, and Promissory Note (Signed).", 0),
            ]
            conn.executemany(
                "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, ?, ?, ?, ?)",
                [(sid, t, ti, de, u) for t, ti, de, u in notif_seed],
            )
            conn.commit()
        else:
            # Backfill grade_items for existing SQLite databases that only had summary grades
            gi_count = int(conn.execute("SELECT COUNT(*) AS c FROM grade_items").fetchone()["c"])
            if gi_count == 0:
                first_stu = conn.execute("SELECT id FROM students ORDER BY id ASC LIMIT 1").fetchone()
                if first_stu:
                    _seed_sample_grade_items(conn, first_stu["id"], "BSIT 2A")
                    conn.commit()
    finally:
        conn.close()


def resolve_student(conn, identifier=None):
    """Resolve active student by student_id_no or email; fallback to first student if omitted."""
    ident = (identifier or "").strip()
    if ident:
        row = conn.execute(
            "SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?) OR LOWER(email) = LOWER(?)",
            (ident, ident),
        ).fetchone()
        if row:
            return row
    return conn.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1").fetchone()


def _seed_council_dues_for_student(conn, sid):
    existing_council = int(
        conn.execute(
            "SELECT COUNT(*) AS c FROM dues_months WHERE student_id = ? AND category = 'council'",
            (sid,),
        ).fetchone()["c"]
    )
    if existing_council > 0:
        return
    for m_key, m_full, st_val in [
        ("Oct", "OCTOBER 2026", "paid"),
        ("Nov", "NOVEMBER 2026", "paid"),
        ("Dec", "DECEMBER 2026", "paid"),
        ("Jan", "JANUARY 2027", "due"),
        ("Feb", "FEBRUARY 2027", "upcoming"),
    ]:
        conn.execute(
            """INSERT INTO dues_months (student_id, month_key, month_full, amount, status, category, error_message, ref_no, paid_at)
               VALUES (?, ?, ?, 50.0, ?, 'council', '', ?, ?)""",
            (sid, m_key, m_full, st_val, "#019412" if st_val == "paid" else "", today_label_ph() if st_val == "paid" else ""),
        )


def _fetch_tickets_with_messages(conn, student_id=None):
    if student_id is not None:
        t_rows = conn.execute(
            """SELECT ht.*, s.full_name, s.student_id_no, s.email, s.course_short
               FROM help_tickets ht
               JOIN students s ON s.id = ht.student_id
               WHERE ht.student_id = ?
               ORDER BY ht.id DESC""",
            (student_id,),
        ).fetchall()
    else:
        t_rows = conn.execute(
            """SELECT ht.*, s.full_name, s.student_id_no, s.email, s.course_short
               FROM help_tickets ht
               JOIN students s ON s.id = ht.student_id
               ORDER BY ht.updated_at DESC, ht.id DESC"""
        ).fetchall()
    tickets = []
    for tr in t_rows:
        td = _row_to_dict(tr)
        msgs = [
            _row_to_dict(m)
            for m in conn.execute(
                "SELECT * FROM help_messages WHERE ticket_id = ? ORDER BY id ASC",
                (td["id"],),
            ).fetchall()
        ]
        td["messages"] = msgs
        td["last_message"] = msgs[-1]["body"] if msgs else ""
        td["last_sender"] = msgs[-1]["sender_role"] if msgs else "student"
        td["student_unread"] = bool(td.get("student_unread"))
        td["admin_unread"] = bool(td.get("admin_unread"))
        tickets.append(td)
    return tickets


def _build_attendance_summary(conn, sid, today_ymd):
    logs = [
        _row_to_dict(r)
        for r in conn.execute(
            "SELECT * FROM attendance_logs WHERE student_id = ? ORDER BY date_ymd DESC, id DESC LIMIT 60",
            (sid,),
        ).fetchall()
    ]
    today_row = next((l for l in logs if l["date_ymd"] == today_ymd), None)
    present_count = sum(1 for l in logs if l["status"] in ("present", "late"))
    excused_count = sum(1 for l in logs if l["status"] == "excused")
    distinct_days_row = conn.execute("SELECT COUNT(DISTINCT date_ymd) AS d FROM attendance_logs").fetchone()
    campus_days = int(distinct_days_row["d"] or 0) if distinct_days_row else 0
    total_days = max(campus_days, present_count + excused_count)
    pct = round((present_count / total_days) * 100) if total_days > 0 else 0
    return {
        "todayPresent": today_row is not None and today_row["status"] in ("present", "late"),
        "todayTime": today_row["scanned_at"] if today_row else "",
        "todayStatus": today_row["status"] if today_row else "absent",
        "totalPresent": present_count,
        "totalExcused": excused_count,
        "totalDays": total_days,
        "pct": pct,
        "logs": logs,
    }


def _issue_enrolled_student_id(conn, student_row):
    sid_no = student_row["student_id_no"]
    if not str(sid_no).upper().startswith("APP-"):
        return sid_no
    year = now_ph().year
    for _ in range(25):
        candidate = f"{year}-{random.randint(10000, 99999)}"
        exists = conn.execute("SELECT id FROM students WHERE LOWER(student_id_no) = LOWER(?)", (candidate,)).fetchone()
        if not exists:
            return candidate
    return f"{year}-{student_row['id']:05d}"


def _upgrade_if_admission_paid(conn, student_row, paid_targets):
    """If an applicant pays an admission fee, upgrade them to fully enrolled."""
    has_adm = any((t["category"] == "admission") for t in paid_targets)
    if not has_adm or student_row["enrollment_status"] == "enrolled":
        return False, student_row["student_id_no"]
    new_sid_no = _issue_enrolled_student_id(conn, student_row)
    conn.execute(
        "UPDATE students SET enrollment_status = 'enrolled', student_id_no = ? WHERE id = ?",
        (new_sid_no, student_row["id"]),
    )
    _seed_council_dues_for_student(conn, student_row["id"])
    has_gi = int(conn.execute("SELECT COUNT(*) AS c FROM grade_items WHERE student_id = ?", (student_row["id"],)).fetchone()["c"])
    if has_gi == 0:
        _seed_sample_grade_items(conn, student_row["id"], f"{student_row['course_short']} 1A")
    conn.execute(
        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
        (
            student_row["id"],
            "Welcome to ACLC College Ormoc!",
            f"Admission complete! Your official Student ID is {new_sid_no}. Full portal unlocked.",
        ),
    )
    return True, new_sid_no


def build_portal_state(conn, student_id_no=None):
    row = resolve_student(conn, student_id_no)
    if not row:
        return {"student": None, "students": [], "dbMode": conn.mode}
    sid = row["id"]
    today_ymd = today_ymd_ph()

    pending_req = conn.execute(
        "SELECT * FROM course_change_requests WHERE student_id = ? AND status = 'pending' ORDER BY id DESC LIMIT 1",
        (sid,),
    ).fetchone()

    all_course_reqs = [
        _row_to_dict(r)
        for r in conn.execute(
            """SELECT c.*, s.full_name, s.student_id_no, s.course AS current_course, s.year_level AS current_year
               FROM course_change_requests c
               JOIN students s ON s.id = c.student_id
               ORDER BY c.id DESC"""
        ).fetchall()
    ]

    grades = [_row_to_dict(r) for r in conn.execute("SELECT * FROM grades WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()]
    grade_items = [
        _row_to_dict(r)
        for r in conn.execute(
            "SELECT * FROM grade_items WHERE student_id = ? ORDER BY subject ASC, component ASC, id ASC",
            (sid,),
        ).fetchall()
    ]
    schedules = [_row_to_dict(r) for r in conn.execute("SELECT * FROM schedules ORDER BY day_of_week ASC, start_min ASC").fetchall()]
    modules = [_row_to_dict(r) for r in conn.execute("SELECT * FROM modules ORDER BY id DESC").fetchall()]

    exams_raw = conn.execute("SELECT * FROM exams ORDER BY id ASC").fetchall()
    subs_map = {
        r["exam_id"]: _row_to_dict(r)
        for r in conn.execute("SELECT * FROM exam_submissions WHERE student_id = ?", (sid,)).fetchall()
    }
    exams = []
    for ex in exams_raw:
        sub = subs_map.get(ex["id"])
        qs = json.loads(ex["questions_json"])
        clean_title = ex["title"].replace(" — Trees & Complexity", "").strip()
        sub_obj = None
        if sub:
            ans = json.loads(sub["answers_json"])
            real_score = sum(
                1 for i, q in enumerate(qs)
                if i < len(ans) and ans[i] == q.get("answer")
            )
            sub_obj = {
                "answers": ans,
                "score": real_score,
                "total": len(qs),
                "submitted_at": sub["submitted_at"],
            }
        exams.append({
            "id": ex["id"],
            "subject": ex["subject"],
            "title": clean_title,
            "due": ex["due_label"],
            "questions": qs,
            "submitted": sub is not None,
            "submission": sub_obj,
        })

    admin_exam_subs = [
        {
            "id": r["id"],
            "student_id_no": r["student_id_no"],
            "full_name": r["full_name"],
            "subject": r["subject"],
            "title": r["title"],
            "score": r["score"],
            "total": r["total"],
            "pct": round((float(r["score"]) / max(1, float(r["total"]))) * 100),
            "submitted_at": str(r["submitted_at"]),
        }
        for r in conn.execute(
            """SELECT es.id, s.student_id_no, s.full_name, e.subject, e.title, es.score, es.total, es.submitted_at
               FROM exam_submissions es
               JOIN students s ON s.id = es.student_id
               JOIN exams e ON e.id = es.exam_id
               ORDER BY es.id DESC"""
        ).fetchall()
    ]

    requirements = [
        _row_to_dict(r)
        for r in conn.execute("SELECT * FROM requirements WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()
    ]
    all_requirements = [
        _row_to_dict(r)
        for r in conn.execute(
            """SELECT r.*, s.full_name, s.student_id_no, s.course, s.enrollment_status
               FROM requirements r
               JOIN students s ON s.id = r.student_id
               ORDER BY CASE WHEN r.status = 'submitted' THEN 0 ELSE 1 END, r.student_id DESC, r.id ASC"""
        ).fetchall()
    ]

    dues_months = [
        _row_to_dict(r)
        for r in conn.execute("SELECT * FROM dues_months WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()
    ]
    receipts = [
        _row_to_dict(r)
        for r in conn.execute("SELECT * FROM receipts WHERE student_id = ? ORDER BY id DESC", (sid,)).fetchall()
    ]
    notifications = [
        {
            "id": r["id"],
            "time": r["time_label"],
            "title": r["title"],
            "detail": r["detail"],
            "unread": bool(r["unread"]),
        }
        for r in conn.execute("SELECT * FROM notifications WHERE student_id = ? ORDER BY id DESC", (sid,)).fetchall()
    ]
    active_cash_tokens = [
        _row_to_dict(r)
        for r in conn.execute("SELECT * FROM cash_qr_tokens WHERE used = 0 ORDER BY id DESC LIMIT 10").fetchall()
    ]

    # Multi-table LEFT JOIN: all students with today's attendance status
    all_students = [
        _sanitize_student(_row_to_dict(r))
        for r in conn.execute(
            """SELECT s.*, a.scanned_at AS today_scanned_at, a.status AS today_attendance_status
               FROM students s
               LEFT JOIN attendance_logs a ON a.student_id = s.id AND a.date_ymd = ?
               ORDER BY s.id ASC""",
            (today_ymd,),
        ).fetchall()
    ]

    today_roster = [
        _row_to_dict(r)
        for r in conn.execute(
            """SELECT a.id, a.date_ymd, a.scanned_at, a.status, a.scanned_by,
                      s.student_id_no, s.full_name, s.course_short, s.year_level, s.address
               FROM attendance_logs a
               JOIN students s ON s.id = a.student_id
               WHERE a.date_ymd = ?
               ORDER BY a.id DESC""",
            (today_ymd,),
        ).fetchall()
    ]

    attendance = _build_attendance_summary(conn, sid, today_ymd)
    student_tickets = _fetch_tickets_with_messages(conn, student_id=sid)
    all_tickets = _fetch_tickets_with_messages(conn, student_id=None)

    banners_list, sb_ok = list_banners(conn)
    mt_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'is_midterm'").fetchone()
    is_midterm = True if (mt_row is None) else (mt_row["value"] == "1")
    contacts_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'campus_contacts'").fetchone()
    campus_contacts = DEFAULT_CONTACTS
    if contacts_row and contacts_row["value"]:
        try:
            parsed_c = json.loads(contacts_row["value"])
            if isinstance(parsed_c, list) and len(parsed_c) > 0:
                campus_contacts = parsed_c
        except Exception:
            pass

    return {
        "student": _sanitize_student(_row_to_dict(row)),
        "students": all_students,
        "pendingCourseRequest": _row_to_dict(pending_req) if pending_req else None,
        "courseRequests": all_course_reqs,
        "grades": grades,
        "gradeItems": grade_items,
        "schedules": schedules,
        "modules": modules,
        "exams": exams,
        "examSubmissions": admin_exam_subs,
        "requirements": requirements,
        "allRequirements": all_requirements,
        "duesMonths": dues_months,
        "receipts": receipts,
        "notifications": notifications,
        "cashTokens": active_cash_tokens,
        "attendance": attendance,
        "todayAttendanceRoster": today_roster,
        "helpTickets": student_tickets,
        "allHelpTickets": all_tickets,
        "banners": banners_list,
        "supabaseConnected": sb_ok or conn.mode == "postgres",
        "dbMode": conn.mode,
        "isMidterm": is_midterm,
        "campusContacts": campus_contacts,
        "todayYmd": today_ymd,
    }


class PortalHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".csv": "text/csv; charset=utf-8",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        first = str(args[0]) if args else ""
        if "/api/state" in first or "/healthz" in first:
            return
        super().log_message(format, *args)

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        path = getattr(self, "path", "") or ""
        clean = path.split("?", 1)[0].lower()
        if clean.endswith((".css", ".js")):
            headers_buf = getattr(self, "_headers_buffer", None) or []
            has_cc = any(h.lower().startswith(b"cache-control:") for h in headers_buf)
            if not has_cc:
                self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _send_file(self, rel_path, content_type="text/html; charset=utf-8"):
        full_path = os.path.join(BASE_DIR, rel_path)
        with open(full_path, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        clean_path = parsed.path

        if clean_path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        if clean_path == "/healthz":
            self._send_json({"ok": True, "db": "postgres" if is_postgres() else "sqlite"})
            return

        if clean_path.endswith(".html"):
            if clean_path in ("/index.html", "/login.html"):
                target = "/"
            elif clean_path in ("/admin/index.html", "/admin.html"):
                target = "/admin"
            else:
                target = clean_path[:-5] or "/"
            if parsed.query:
                target = f"{target}?{parsed.query}"
            self.send_response(301)
            self.send_header("Location", target)
            self.end_headers()
            return

        if clean_path == "/notifications":
            qs = urllib.parse.parse_qs(parsed.query)
            sid_no = qs.get("student_id_no", [None])[0]
            conn = get_db()
            try:
                student = resolve_student(conn, sid_no or None)
                row = None
                if student:
                    row = conn.execute(
                        "SELECT id, time_label, title, detail, unread FROM notifications WHERE student_id = ? AND unread = 1 ORDER BY id DESC LIMIT 1",
                        (student["id"],),
                    ).fetchone()
                def _esc(val):
                    return (
                        str(val or "")
                        .replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                        .replace('"', "&quot;")
                    )
                if row:
                    nid = int(row["id"])
                    title = _esc(row["title"])
                    detail = _esc(row["detail"])
                    tlabel = _esc(row["time_label"])
                    html_body = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body>
  <div id="aclc-notif" data-sp-notif="auto" data-notif-id="{nid}" data-style="message">
    <img data-slot="logo" src="/favicon.ico" alt="ACLC" />
    <h4 data-slot="title">{title}</h4>
    <p data-slot="body">{detail}</p>
    <button data-action="mark_read">Mark as Read</button>
  </div>
</body></html>"""
                else:
                    html_body = '<!DOCTYPE html><html><body></body></html>'
                payload = html_body.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            finally:
                conn.close()
            return

        if clean_path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            sid_no = qs.get("student_id_no", [None])[0]
            conn = get_db()
            try:
                self._send_json(build_portal_state(conn, sid_no))
            finally:
                conn.close()
            return

        if clean_path in ("/admin", "/admin/"):
            self._send_file("admin/index.html")
            return

        if clean_path in ("/", "/login", "/dashboard", "/grades", "/student-id", "/requirements", "/dues", "/profile"):
            self._send_file("index.html")
            return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        data = self._read_json()
        conn = get_db()
        try:
            req_sid_no = (data.get("student_id_no") or data.get("active_student_id_no") or "").strip()
            student = resolve_student(conn, req_sid_no or None)
            sid = student["id"] if student else 0
            today_str = today_label_ph()
            today_ymd = today_ymd_ph()

            if path == "/api/signin":
                id_in = (data.get("student_id_no") or "").strip()
                pw_in = (data.get("password") or "").strip()
                if id_in.lower() == "admin" and pw_in == "ICT*UN1T":
                    self._send_json({"ok": True, "role": "admin", "state": build_portal_state(conn)})
                    return
                if not id_in:
                    first = conn.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1").fetchone()
                    self._send_json({"ok": True, "role": "student", "state": build_portal_state(conn, first["student_id_no"] if first else None)})
                    return
                match = conn.execute(
                    "SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?) OR LOWER(email) = LOWER(?)",
                    (id_in, id_in),
                ).fetchone()
                if match:
                    stored_hash = (match["password_hash"] or "").strip() if "password_hash" in match.keys() else ""
                    if stored_hash:
                        if not pw_in or not verify_password(pw_in, stored_hash):
                            self._send_json({"ok": False, "error": "Incorrect password. Please try again."}, 401)
                            return
                    elif pw_in:
                        conn.execute("UPDATE students SET password_hash = ? WHERE id = ?", (hash_password(pw_in), match["id"]))
                        conn.commit()
                    self._send_json({"ok": True, "role": "student", "state": build_portal_state(conn, match["student_id_no"])})
                    return
                self._send_json({"ok": False, "error": f"Account '{id_in}' not found."}, 404)
                return

            if path == "/api/guest/apply":
                full_name = title_case_name(data.get("full_name") or "")
                email = (data.get("email") or "").strip().lower()
                course = (data.get("course") or "BS Information Technology").strip()
                name_parts = [p for p in full_name.split(" ") if any(ch.isalpha() for ch in p)]
                if len(name_parts) < 2 or len(name_parts[0]) < 2 or len(name_parts[-1]) < 2:
                    self._send_json({"ok": False, "error": "Please enter both your First Name and Last Name (middle initial/name is optional)."}, 400)
                    return
                if not email or "@" not in email:
                    self._send_json({"ok": False, "error": "Please enter a valid email address."}, 400)
                    return
                existing = conn.execute("SELECT * FROM students WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
                if existing:
                    self._send_json({"ok": True, "existing": True, "persisted": True, "state": build_portal_state(conn, existing["student_id_no"])})
                    return
                # Ephemeral guest session: do NOT save to SQLite until requirements are submitted
                first_name = name_parts[0]
                c_short = course_to_short(course)
                draft_reqs = [
                    {
                        "id": idx + 1,
                        "name": rname,
                        "status": "missing",
                        "submitted": False,
                        "image_data": "",
                        "note": "Required for admission",
                    }
                    for idx, rname in enumerate(REQUIRED_DOCS)
                ]
                self._send_json({
                    "ok": True,
                    "persisted": False,
                    "guest_draft": {
                        "student_id_no": "",
                        "first_name": first_name,
                        "full_name": full_name,
                        "course": course,
                        "course_short": c_short,
                        "year_level": "1st Year",
                        "email": email,
                        "phone": "+63 900 000 0000",
                        "address": "Ormoc City",
                        "guardian": "Parent / Guardian",
                        "avatar": "",
                        "enrollment_status": "applicant",
                        "requirements": draft_reqs,
                    },
                })
                return

            if path == "/api/guest/submit-requirements":
                full_name = title_case_name(data.get("full_name") or "")
                email = (data.get("email") or "").strip().lower()
                course = (data.get("course") or "BS Information Technology").strip()
                address = (data.get("address") or "Ormoc City").strip() or "Ormoc City"
                req_items = data.get("requirements") if isinstance(data.get("requirements"), list) else []
                name_parts = [p for p in full_name.split(" ") if any(ch.isalpha() for ch in p)]
                if len(name_parts) < 2 or len(name_parts[0]) < 2 or len(name_parts[-1]) < 2:
                    self._send_json({"ok": False, "error": "Please enter both your First Name and Last Name."}, 400)
                    return
                if not email or "@" not in email:
                    self._send_json({"ok": False, "error": "Please enter a valid email address."}, 400)
                    return
                img_by_name = {
                    str(item.get("name") or "").strip(): str(item.get("image_data") or "")
                    for item in req_items
                    if isinstance(item, dict)
                }
                existing = conn.execute("SELECT * FROM students WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
                conn.begin()
                if existing:
                    target_sid = existing["id"]
                    app_no = existing["student_id_no"]
                    for rname in REQUIRED_DOCS:
                        img = img_by_name.get(rname, "")
                        existing_req = conn.execute(
                            "SELECT id FROM requirements WHERE student_id = ? AND name = ?",
                            (target_sid, rname),
                        ).fetchone()
                        if existing_req:
                            conn.execute(
                                "UPDATE requirements SET status = 'submitted', image_data = CASE WHEN ? != '' THEN ? ELSE image_data END, note = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
                                if conn.mode == "sqlite"
                                else "UPDATE requirements SET status = 'submitted', image_data = CASE WHEN ? != '' THEN ? ELSE image_data END, note = ?, updated_at = NOW() WHERE id = ?",
                                (img, img, f"Submitted · {today_str}", existing_req["id"]),
                            )
                        else:
                            conn.execute(
                                "INSERT INTO requirements (student_id, name, status, image_data, note) VALUES (?, ?, 'submitted', ?, ?)",
                                (target_sid, rname, img, f"Submitted · {today_str}"),
                            )
                else:
                    app_no = f"APP-{now_ph().year}-{random.randint(100, 999)}"
                    while conn.execute("SELECT id FROM students WHERE student_id_no = ?", (app_no,)).fetchone():
                        app_no = f"APP-{now_ph().year}-{random.randint(100, 999)}"
                    first_name = name_parts[0]
                    c_short = course_to_short(course)
                    target_sid = conn.insert_get_id(
                        """INSERT INTO students
                           (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, gate_enrolled, enrollment_status)
                           VALUES (?, ?, ?, ?, ?, '1st Year', ?, '+63 900 000 0000', ?, 'Parent / Guardian', 0, 'applicant')""",
                        (app_no, first_name, full_name, course, c_short, email, address),
                    )
                    for rname in REQUIRED_DOCS:
                        img = img_by_name.get(rname, "")
                        conn.execute(
                            "INSERT INTO requirements (student_id, name, status, image_data, note) VALUES (?, ?, 'submitted', ?, ?)",
                            (target_sid, rname, img, f"Submitted · {today_str}"),
                        )
                    conn.execute(
                        """INSERT INTO dues_months (student_id, month_key, month_full, amount, status, category, error_message)
                           VALUES (?, 'ADM', 'ADMISSION FEE', 500.0, 'locked', 'admission', '')""",
                        (target_sid,),
                    )
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                    (target_sid, "Requirements Submitted", "Your documents were sent to Admin for review."),
                )
                conn.commit()
                self._send_json({"ok": True, "persisted": True, "student_id_no": app_no, "state": build_portal_state(conn, app_no)})
                return

            if path == "/api/profile/update":
                fields = []
                vals = []
                for col in ("full_name", "first_name", "email", "phone", "address", "guardian", "avatar"):
                    if col in data and data[col] is not None:
                        v = str(data[col]).strip()
                        if col in ("full_name", "first_name") and v:
                            v = title_case_name(v)
                        if col == "full_name" and v and "first_name" not in data:
                            fields.append("first_name = ?")
                            vals.append(v.split()[0])
                        fields.append(f"{col} = ?")
                        vals.append(v)
                for coord_col in ("latitude", "longitude"):
                    if coord_col in data and data[coord_col] is not None and data[coord_col] != "":
                        fields.append(f"{coord_col} = ?")
                        vals.append(float(data[coord_col]))
                if "password" in data and str(data["password"] or "").strip():
                    fields.append("password_hash = ?")
                    vals.append(hash_password(str(data["password"]).strip()))
                if fields and sid:
                    vals.append(sid)
                    conn.execute(f"UPDATE students SET {', '.join(fields)} WHERE id = ?", tuple(vals))
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"] if student else None)})
                return

            if path == "/api/course-requests/create":
                req_course = (data.get("requested_course") or "").strip()
                req_year = (data.get("requested_year") or student["year_level"] or "1st Year").strip()
                if not req_course or not req_year:
                    self._send_json({"ok": False, "error": "Course and year are required."}, 400)
                    return
                conn.begin()
                if student["enrollment_status"] == "applicant":
                    # Applicants can directly switch their desired program before enrollment
                    c_short = course_to_short(req_course)
                    conn.execute(
                        "UPDATE students SET course = ?, course_short = ?, year_level = ? WHERE id = ?",
                        (req_course, c_short, req_year, sid),
                    )
                conn.execute("UPDATE course_change_requests SET status = 'rejected' WHERE student_id = ? AND status = 'pending'", (sid,))
                conn.execute(
                    "INSERT INTO course_change_requests (student_id, requested_course, requested_year, status) VALUES (?, ?, ?, 'pending')",
                    (sid, req_course, req_year),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/admin/course-requests/decide":
                req_id = int(data.get("id", 0))
                decision = data.get("decision", "rejected")
                if decision not in ("approved", "rejected"):
                    self._send_json({"ok": False, "error": "Invalid decision"}, 400)
                    return
                req = conn.execute("SELECT * FROM course_change_requests WHERE id = ?", (req_id,)).fetchone()
                if req:
                    conn.begin()
                    conn.execute(
                        "UPDATE course_change_requests SET status = ?, decided_at = CURRENT_TIMESTAMP WHERE id = ?"
                        if conn.mode == "sqlite"
                        else "UPDATE course_change_requests SET status = ?, decided_at = NOW() WHERE id = ?",
                        (decision, req_id),
                    )
                    if decision == "approved":
                        c_short = course_to_short(req["requested_course"])
                        conn.execute(
                            "UPDATE students SET course = ?, course_short = ?, year_level = ? WHERE id = ?",
                            (req["requested_course"], c_short, req["requested_year"], req["student_id"]),
                        )
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (req["student_id"], "Course & Year Approved", f"Updated to {req['requested_course']} ({req['requested_year']})."),
                        )
                    else:
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (req["student_id"], "Course & Year Request Declined", f"Your request for {req['requested_course']} ({req['requested_year']}) was declined."),
                        )
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/exams/submit":
                exam_id = int(data.get("exam_id", 0))
                answers = data.get("answers", [])
                ex = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
                if not ex:
                    self._send_json({"ok": False, "error": "Exam not found"}, 404)
                    return
                existing = conn.execute(
                    "SELECT id FROM exam_submissions WHERE student_id = ? AND exam_id = ?", (sid, exam_id)
                ).fetchone()
                if existing:
                    self._send_json({"ok": False, "error": "Exam already submitted and locked until Admin enables retake."}, 409)
                    return
                qs = json.loads(ex["questions_json"])
                score = sum(1 for idx, q in enumerate(qs) if idx < len(answers) and answers[idx] == q["answer"])
                pct = round((score / max(1, len(qs))) * 100)
                conn.begin()
                conn.execute(
                    "INSERT INTO exam_submissions (student_id, exam_id, answers_json, score, total) VALUES (?, ?, ?, ?, ?)",
                    (sid, exam_id, json.dumps(answers), score, len(qs)),
                )
                # Connect exam score directly to Grades -> Written component + recompute aggregate average
                upsert_grade_item(
                    conn,
                    sid,
                    f"{student['course_short']} {student['year_level']}",
                    ex["subject"],
                    "Written",
                    ex["title"].replace(" — Trees & Complexity", "").strip(),
                    pct,
                    100.0,
                    "exam",
                )
                recompute_student_grades(conn, sid)
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                    (sid, f"{ex['subject']} Exam Recorded", f"Score {score}/{len(qs)} ({pct}%) added to Written grades."),
                )
                conn.commit()
                self._send_json({"ok": True, "score": score, "total": len(qs), "pct": pct, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path in ("/api/admin/exams/retake", "/api/admin/exams/decide"):
                sub_id = int(data.get("id", 0))
                sub = conn.execute("SELECT * FROM exam_submissions WHERE id = ?", (sub_id,)).fetchone()
                if sub:
                    ex = conn.execute("SELECT * FROM exams WHERE id = ?", (sub["exam_id"],)).fetchone()
                    conn.begin()
                    conn.execute("DELETE FROM exam_submissions WHERE id = ?", (sub_id,))
                    subj = ex["subject"] if ex else "Exam"
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (sub["student_id"], "Exam Retake Enabled", f"Admin unlocked {subj} so you can retake it."),
                    )
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/requirements/upload":
                req_id = int(data.get("id", 0))
                img_data = data.get("image_data", "")
                conn.execute(
                    "UPDATE requirements SET status = 'submitted', image_data = ?, note = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND student_id = ?"
                    if conn.mode == "sqlite"
                    else "UPDATE requirements SET status = 'submitted', image_data = ?, note = ?, updated_at = NOW() WHERE id = ? AND student_id = ?",
                    (img_data, f"Uploaded · {today_str}", req_id, sid),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/requirements/submit-all":
                conn.begin()
                conn.execute(
                    "UPDATE requirements SET status = 'submitted', note = ?, updated_at = CURRENT_TIMESTAMP WHERE student_id = ? AND status IN ('missing', 'declined')"
                    if conn.mode == "sqlite"
                    else "UPDATE requirements SET status = 'submitted', note = ?, updated_at = NOW() WHERE student_id = ? AND status IN ('missing', 'declined')",
                    (f"Submitted · {today_str}", sid),
                )
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 0)",
                    (sid, "Requirements Submitted", "Your documents were sent to Admin for review."),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/admin/requirements/decide":
                req_id = int(data.get("id", 0))
                status = data.get("status", "approved")
                if status not in ("approved", "declined", "missing", "submitted"):
                    self._send_json({"ok": False, "error": "Invalid status"}, 400)
                    return
                req = conn.execute("SELECT * FROM requirements WHERE id = ?", (req_id,)).fetchone()
                if req:
                    conn.begin()
                    conn.execute(
                        "UPDATE requirements SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
                        if conn.mode == "sqlite"
                        else "UPDATE requirements SET status = ?, updated_at = NOW() WHERE id = ?",
                        (status, req_id),
                    )
                    target_stu = conn.execute("SELECT * FROM students WHERE id = ?", (req["student_id"],)).fetchone()
                    if status == "declined":
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (req["student_id"], "Requirement Declined", f"Your {req['name']} upload was declined. Please re-upload."),
                        )
                    elif status == "approved":
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (req["student_id"], "Requirement Approved", f"Your {req['name']} has been verified."),
                        )
                        # Check if ALL requirements for an applicant are now approved
                        rem_row = conn.execute(
                            "SELECT COUNT(*) AS c FROM requirements WHERE student_id = ? AND status != 'approved'",
                            (req["student_id"],),
                        ).fetchone()
                        if target_stu and target_stu["enrollment_status"] == "applicant" and int(rem_row["c"]) == 0:
                            conn.execute("UPDATE students SET enrollment_status = 'requirements_approved' WHERE id = ?", (req["student_id"],))
                            conn.execute(
                                "UPDATE dues_months SET status = 'due' WHERE student_id = ? AND category = 'admission' AND status = 'locked'",
                                (req["student_id"],),
                            )
                            conn.execute(
                                "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                                (req["student_id"], "Requirements Accepted!", "Pay your Admission Fee in Dues (GCash or Cash QR) to unlock your student portal."),
                            )
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/requirements/approve-all":
                target_id_no = (data.get("target_student_id_no") or "").strip()
                t_stu = resolve_student(conn, target_id_no or None)
                if t_stu:
                    conn.begin()
                    conn.execute(
                        "UPDATE requirements SET status = 'approved', note = ?, updated_at = CURRENT_TIMESTAMP WHERE student_id = ?"
                        if conn.mode == "sqlite"
                        else "UPDATE requirements SET status = 'approved', note = ?, updated_at = NOW() WHERE student_id = ?",
                        (f"Approved · {today_str}", t_stu["id"]),
                    )
                    if t_stu["enrollment_status"] == "applicant":
                        conn.execute("UPDATE students SET enrollment_status = 'requirements_approved' WHERE id = ?", (t_stu["id"],))
                        conn.execute(
                            "UPDATE dues_months SET status = 'due' WHERE student_id = ? AND category = 'admission' AND status = 'locked'",
                            (t_stu["id"],),
                        )
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (
                            t_stu["id"],
                            "Requirements Accepted!",
                            "All requirements approved! Pay your Admission Fee in Dues to unlock the full portal."
                            if t_stu["enrollment_status"] == "applicant"
                            else "All requirements have been verified by Admin.",
                        ),
                    )
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/dues/pay":
                month_id = data.get("month_id")
                mobile_no = (data.get("mobile_no") or "").strip()
                channel = (data.get("channel") or "GCash").strip()
                ref = f"#0{random.randint(25000, 98999)}"

                conn.begin()
                if month_id:
                    m = conn.execute("SELECT * FROM dues_months WHERE id = ? AND student_id = ?", (int(month_id), sid)).fetchone()
                    targets = [m] if m and m["status"] != "paid" else []
                else:
                    targets = conn.execute("SELECT * FROM dues_months WHERE student_id = ? AND status IN ('due', 'error')", (sid,)).fetchall()
                if not targets:
                    conn.rollback()
                    self._send_json({"ok": False, "error": "No balance due"}, 400)
                    return

                # Check for simulated/active payment failure (e.g. Socials Night)
                err_target = next((t for t in targets if (t["error_message"] or "").strip()), None)
                if err_target:
                    err_msg = err_target["error_message"].strip()
                    fee_label = err_target["month_full"]
                    conn.execute(
                        "UPDATE dues_months SET status = 'error' WHERE id = ?",
                        (err_target["id"],),
                    )
                    conn.commit()
                    self._send_json({
                        "ok": False,
                        "code": "PAYMENT_ERROR",
                        "error": err_msg,
                        "fee_label": fee_label,
                        "state": build_portal_state(conn, student["student_id_no"]),
                    }, 402)
                    return

                total_amt = sum(float(t["amount"]) for t in targets)
                label = ", ".join(t["month_full"] for t in targets)
                for t in targets:
                    conn.execute(
                        "UPDATE dues_months SET status = 'paid', ref_no = ?, paid_at = ?, error_message = '' WHERE id = ?",
                        (ref, today_str, t["id"]),
                    )
                next_up = conn.execute(
                    "SELECT id FROM dues_months WHERE student_id = ? AND status = 'upcoming' AND category = 'council' ORDER BY id ASC LIMIT 1",
                    (sid,),
                ).fetchone()
                has_due_council = conn.execute(
                    "SELECT id FROM dues_months WHERE student_id = ? AND status = 'due' AND category = 'council' LIMIT 1",
                    (sid,),
                ).fetchone()
                if next_up and not has_due_council:
                    conn.execute("UPDATE dues_months SET status = 'due' WHERE id = ?", (next_up["id"],))
                conn.execute(
                    "INSERT INTO receipts (student_id, ref_no, label, amount, channel, mobile_no, paid_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (sid, ref, label, total_amt, f"{channel} · {mobile_no}" if mobile_no else channel, mobile_no, today_str),
                )
                upgraded, active_id_no = _upgrade_if_admission_paid(conn, student, targets)
                conn.commit()
                self._send_json({
                    "ok": True,
                    "ref": ref,
                    "amount": total_amt,
                    "upgraded": upgraded,
                    "student_id_no": active_id_no,
                    "state": build_portal_state(conn, active_id_no),
                })
                return

            if path == "/api/admin/cash-qr/generate":
                target_id_no = (data.get("target_student_id_no") or data.get("student_id_no") or "").strip()
                t_stu = resolve_student(conn, target_id_no or None)
                t_sid = t_stu["id"] if t_stu else sid
                due_m = conn.execute(
                    "SELECT * FROM dues_months WHERE student_id = ? AND status IN ('due', 'upcoming', 'error') ORDER BY CASE WHEN status='due' THEN 0 ELSE 1 END, id ASC LIMIT 1",
                    (t_sid,),
                ).fetchone()
                m_key = (data.get("label") or (due_m["month_key"] if due_m else "DUE")).strip()[:16]
                amt = float(data.get("amount") or (due_m["amount"] if due_m else 50.0))
                token = f"ACLC-CASH-{re.sub(r'[^A-Z0-9]', '', m_key.upper())[:6]}-{random.randint(1000, 9999)}"
                conn.execute("INSERT INTO cash_qr_tokens (token, month_key, amount, used) VALUES (?, ?, ?, 0)", (token, m_key, amt))
                conn.commit()
                self._send_json({"ok": True, "token": token, "qr_payload": token, "amount": amt, "month_key": m_key, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/dues/cash-scan":
                raw_token = (data.get("token") or "").strip()
                token = raw_token.replace("ACLC-CASH:", "").strip() if not raw_token.startswith("ACLC-CASH-") else raw_token
                tok_row = conn.execute("SELECT * FROM cash_qr_tokens WHERE token = ? AND used = 0", (token,)).fetchone()
                if not tok_row:
                    self._send_json({"ok": False, "error": "Invalid or already used Admin Cash QR code."}, 400)
                    return
                due_m = conn.execute(
                    "SELECT * FROM dues_months WHERE student_id = ? AND status IN ('due', 'error', 'upcoming') ORDER BY CASE WHEN category='admission' THEN 0 WHEN status='due' THEN 1 ELSE 2 END, id ASC LIMIT 1",
                    (sid,),
                ).fetchone()
                if due_m and (due_m["error_message"] or "").strip():
                    self._send_json({
                        "ok": False,
                        "code": "PAYMENT_ERROR",
                        "error": due_m["error_message"].strip(),
                        "fee_label": due_m["month_full"],
                        "state": build_portal_state(conn, student["student_id_no"]),
                    }, 402)
                    return
                ref = f"#C{random.randint(25000, 98999)}"
                conn.begin()
                conn.execute("UPDATE cash_qr_tokens SET used = 1 WHERE id = ?", (tok_row["id"],))
                paid_targets = []
                if due_m:
                    paid_targets.append(due_m)
                    conn.execute(
                        "UPDATE dues_months SET status = 'paid', ref_no = ?, paid_at = ? WHERE id = ?",
                        (ref, today_str, due_m["id"]),
                    )
                    next_up = conn.execute(
                        "SELECT id FROM dues_months WHERE student_id = ? AND status = 'upcoming' AND category = 'council' ORDER BY id ASC LIMIT 1",
                        (sid,),
                    ).fetchone()
                    if next_up:
                        conn.execute("UPDATE dues_months SET status = 'due' WHERE id = ?", (next_up["id"],))
                conn.execute(
                    "INSERT INTO receipts (student_id, ref_no, label, amount, channel, mobile_no, paid_at) VALUES (?, ?, ?, ?, ?, '', ?)",
                    (sid, ref, due_m["month_full"] if due_m else "COUNCIL DUES", float(tok_row["amount"]), "Cash · Council QR", today_str),
                )
                upgraded, active_id_no = _upgrade_if_admission_paid(conn, student, paid_targets)
                conn.commit()
                self._send_json({
                    "ok": True,
                    "ref": ref,
                    "amount": float(tok_row["amount"]),
                    "upgraded": upgraded,
                    "student_id_no": active_id_no,
                    "state": build_portal_state(conn, active_id_no),
                })
                return

            if path == "/api/admin/dues/post-event":
                preset = (data.get("preset") or "").strip()
                target_id_no = (data.get("target_student_id_no") or "").strip()
                targets = []
                if target_id_no == "ALL":
                    targets = conn.execute("SELECT * FROM students WHERE enrollment_status = 'enrolled'").fetchall()
                elif target_id_no:
                    ts = resolve_student(conn, target_id_no)
                    if ts:
                        targets = [ts]
                else:
                    targets = conn.execute("SELECT * FROM students").fetchall()
                conn.begin()
                count = 0
                for stu in targets:
                    if preset == "midterm_socials":
                        fees = [
                            ("MID", "MIDTERM EXAM FEE", 250.0, "midterm", ""),
                            ("SOC", "SOCIALS NIGHT", 150.0, "event", "Your payment did not come through"),
                        ]
                        notif_title = "Midterm & Socials Night Dues"
                        notif_detail = "Midterm Fee (₱250) and Socials Night (₱150) are now due in Dues."
                    else:
                        label = (data.get("label") or "EVENT FEE").strip().upper()
                        amt = max(1.0, float(data.get("amount") or 100.0))
                        cat = (data.get("category") or "event").strip()
                        if cat not in ("admission", "council", "midterm", "event"):
                            cat = "event"
                        err = (data.get("error_message") or "").strip()
                        fees = [(label[:4], label, amt, cat, err)]
                        notif_title = f"New Due: {label.title()}"
                        notif_detail = f"Amount ₱{amt:.2f} posted to your Dues."
                    for m_key, m_full, amt, cat, err in fees:
                        conn.execute(
                            """INSERT INTO dues_months (student_id, month_key, month_full, amount, status, category, error_message)
                               VALUES (?, ?, ?, ?, 'due', ?, ?)""",
                            (stu["id"], m_key, m_full, amt, cat, err),
                        )
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (stu["id"], notif_title, notif_detail),
                    )
                    count += 1
                conn.commit()
                self._send_json({"ok": True, "count": count, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/dues/fix-error":
                due_id = int(data.get("id", 0))
                target_id_no = (data.get("target_student_id_no") or "").strip()
                conn.begin()
                if due_id:
                    due = conn.execute("SELECT * FROM dues_months WHERE id = ?", (due_id,)).fetchone()
                    if due:
                        conn.execute("UPDATE dues_months SET status = 'due', error_message = '' WHERE id = ?", (due_id,))
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (due["student_id"], "Billing Issue Fixed", f"{due['month_full']} is now ready to pay in Dues."),
                        )
                elif target_id_no:
                    ts = resolve_student(conn, target_id_no)
                    if ts:
                        conn.execute(
                            "UPDATE dues_months SET status = 'due', error_message = '' WHERE student_id = ? AND error_message != ''",
                            (ts["id"],),
                        )
                        conn.execute(
                            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                            (ts["id"], "Billing Issue Fixed", "Your Socials Night payment error has been cleared. You can retry now."),
                        )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/gate/scan":
                qr_val = (data.get("qr_value") or "").strip()
                clean_id = qr_val.replace("ACLC-GATE:", "").strip()
                st = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?) OR LOWER(email) = LOWER(?)", (clean_id, clean_id)).fetchone()
                if not st:
                    self._send_json({"ok": False, "error": f"No student matches QR '{qr_val}'."}, 404)
                    return
                scan_time = now_time_label_ph()
                conn.begin()
                conn.execute("UPDATE students SET gate_enrolled = 1 WHERE id = ?", (st["id"],))
                if conn.mode == "postgres":
                    conn.execute(
                        """INSERT INTO attendance_logs (student_id, date_ymd, scanned_at, status, scanned_by)
                           VALUES (?, ?, ?, 'present', 'Campus Guard')
                           ON CONFLICT (student_id, date_ymd)
                           DO UPDATE SET scanned_at = EXCLUDED.scanned_at, status = 'present'""",
                        (st["id"], today_ymd, scan_time),
                    )
                else:
                    conn.execute(
                        """INSERT INTO attendance_logs (student_id, date_ymd, scanned_at, status, scanned_by)
                           VALUES (?, ?, ?, 'present', 'Campus Guard')
                           ON CONFLICT (student_id, date_ymd)
                           DO UPDATE SET scanned_at = excluded.scanned_at, status = 'present'""",
                        (st["id"], today_ymd, scan_time),
                    )
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                    (st["id"], "Gate Attendance Recorded", f"Marked Present today at {scan_time} ({st['student_id_no']})."),
                )
                conn.commit()
                self._send_json({"ok": True, "student": _row_to_dict(st), "scanned_at": scan_time, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/grades/import":
                rows = data.get("rows") or []
                target_id_no = (data.get("target_student_id_no") or "").strip()
                if not isinstance(rows, list) or not rows:
                    self._send_json({"ok": False, "error": "No rows provided in Excel file."}, 400)
                    return
                conn.begin()
                touched_sids = set()
                imported = 0
                for r in rows:
                    if not isinstance(r, dict):
                        continue
                    r_sid = str(r.get("StudentID") or r.get("student_id_no") or r.get("ID") or "").strip()
                    r_name = str(r.get("Name") or r.get("name") or "").strip()
                    t_stu = None
                    if r_sid:
                        t_stu = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?)", (r_sid,)).fetchone()
                    if not t_stu and r_name:
                        t_stu = conn.execute("SELECT * FROM students WHERE LOWER(full_name) = LOWER(?)", (r_name,)).fetchone()
                    if not t_stu and target_id_no:
                        t_stu = resolve_student(conn, target_id_no)
                    if not t_stu:
                        t_stu = student
                    if not t_stu:
                        continue
                    subj = str(r.get("Subject") or r.get("subject") or "General").strip()
                    comp = str(r.get("Component") or r.get("component") or "Written").strip()
                    item = str(r.get("Item") or r.get("item") or "Score 1").strip()
                    sec = str(r.get("Section") or r.get("section") or f"{t_stu['course_short']} {t_stu['year_level']}").strip()
                    try:
                        sc = float(r.get("Score") if r.get("Score") is not None else r.get("score", 0))
                        mx = float(r.get("Max") if r.get("Max") is not None else r.get("max", 100))
                    except Exception:
                        continue
                    upsert_grade_item(conn, t_stu["id"], sec, subj, comp, item, sc, mx, "excel")
                    touched_sids.add(t_stu["id"])
                    imported += 1
                for t_id in touched_sids:
                    recompute_student_grades(conn, t_id)
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (t_id, "Grades Updated", "New Written Works, Projects, or Exam scores are now available."),
                    )
                conn.commit()
                self._send_json({"ok": True, "imported": imported, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/grades/reset":
                conn.begin()
                if sid:
                    conn.execute("DELETE FROM grade_items WHERE student_id = ?", (sid,))
                    _seed_sample_grade_items(conn, sid, f"{student['course_short']} {student['year_level']}")
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"] if student else None)})
                return

            if path == "/api/help/tickets/create":
                topic = (data.get("topic") or "Other").strip()
                body = (data.get("message") or data.get("body") or "").strip()
                if not body:
                    self._send_json({"ok": False, "error": "Please enter a message."}, 400)
                    return
                conn.begin()
                tid = conn.insert_get_id(
                    "INSERT INTO help_tickets (student_id, topic, status, student_unread, admin_unread) VALUES (?, ?, 'open', 0, 1)",
                    (sid, topic),
                )
                conn.execute(
                    "INSERT INTO help_messages (ticket_id, sender_role, body) VALUES (?, 'student', ?)",
                    (tid, body),
                )
                conn.commit()
                self._send_json({"ok": True, "ticket_id": tid, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/help/messages/send":
                ticket_id = int(data.get("ticket_id", 0))
                sender = (data.get("sender_role") or "student").strip().lower()
                if sender not in ("student", "admin"):
                    self._send_json({"ok": False, "error": "Invalid sender"}, 400)
                    return
                body = (data.get("body") or data.get("message") or "").strip()
                if not ticket_id or not body:
                    self._send_json({"ok": False, "error": "Ticket and message are required."}, 400)
                    return
                ticket = conn.execute("SELECT * FROM help_tickets WHERE id = ?", (ticket_id,)).fetchone()
                if not ticket:
                    self._send_json({"ok": False, "error": "Ticket not found."}, 404)
                    return
                conn.begin()
                conn.execute(
                    "INSERT INTO help_messages (ticket_id, sender_role, body) VALUES (?, ?, ?)",
                    (ticket_id, sender, body),
                )
                if sender == "admin":
                    conn.execute(
                        "UPDATE help_tickets SET status = 'responded', student_unread = 1, admin_unread = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
                        if conn.mode == "sqlite"
                        else "UPDATE help_tickets SET status = 'responded', student_unread = 1, admin_unread = 0, updated_at = NOW() WHERE id = ?",
                        (ticket_id,),
                    )
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (ticket["student_id"], "Admin responded to Help Desk", f"{ticket['topic']}: {body[:72]}"),
                    )
                else:
                    conn.execute(
                        "UPDATE help_tickets SET admin_unread = 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
                        if conn.mode == "sqlite"
                        else "UPDATE help_tickets SET admin_unread = 1, updated_at = NOW() WHERE id = ?",
                        (ticket_id,),
                    )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/help/tickets/read":
                ticket_id = int(data.get("ticket_id", 0))
                role = (data.get("role") or "student").strip().lower()
                if ticket_id:
                    if role == "admin":
                        conn.execute("UPDATE help_tickets SET admin_unread = 0 WHERE id = ?", (ticket_id,))
                    else:
                        conn.execute("UPDATE help_tickets SET student_unread = 0 WHERE id = ?", (ticket_id,))
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/student/issue":
                target_id_no = (data.get("target_student_id_no") or req_sid_no or "").strip()
                target = resolve_student(conn, target_id_no or None)
                if not target:
                    self._send_json({"ok": False, "error": "Student not found."}, 404)
                    return
                new_id = (data.get("student_id_no") or "").strip()
                new_name = title_case_name(data.get("full_name") or "")
                new_email = (data.get("email") or "").strip().lower()
                new_course = (data.get("course") or "").strip()
                new_year = (data.get("year_level") or "").strip()
                new_addr = (data.get("address") or "").strip()
                new_guardian = (data.get("guardian") or "").strip()
                new_password = (data.get("password") or "").strip()
                if new_id and new_id.lower() != str(target["student_id_no"] or "").lower():
                    dup_id = conn.execute(
                        "SELECT id FROM students WHERE LOWER(student_id_no) = LOWER(?) AND id != ?",
                        (new_id, target["id"]),
                    ).fetchone()
                    if dup_id:
                        self._send_json({"ok": False, "error": f"Student ID '{new_id}' is already in use."}, 409)
                        return
                if new_email and new_email != str(target["email"] or "").lower():
                    dup_em = conn.execute(
                        "SELECT id FROM students WHERE LOWER(email) = LOWER(?) AND id != ?",
                        (new_email, target["id"]),
                    ).fetchone()
                    if dup_em:
                        self._send_json({"ok": False, "error": f"Email '{new_email}' is already registered."}, 409)
                        return
                if new_id:
                    conn.execute("UPDATE students SET student_id_no = ? WHERE id = ?", (new_id, target["id"]))
                if new_name:
                    conn.execute("UPDATE students SET full_name = ?, first_name = ? WHERE id = ?", (new_name, new_name.split()[0], target["id"]))
                if new_email:
                    conn.execute("UPDATE students SET email = ? WHERE id = ?", (new_email, target["id"]))
                if new_course:
                    conn.execute("UPDATE students SET course = ?, course_short = ? WHERE id = ?", (new_course, course_to_short(new_course), target["id"]))
                if new_year:
                    conn.execute("UPDATE students SET year_level = ? WHERE id = ?", (new_year, target["id"]))
                if new_addr:
                    conn.execute("UPDATE students SET address = ? WHERE id = ?", (new_addr, target["id"]))
                if new_guardian:
                    conn.execute("UPDATE students SET guardian = ? WHERE id = ?", (new_guardian, target["id"]))
                if new_password:
                    conn.execute("UPDATE students SET password_hash = ? WHERE id = ?", (hash_password(new_password), target["id"]))
                conn.commit()
                self._send_json({"ok": True, "student_id_no": new_id or target["student_id_no"], "state": build_portal_state(conn, new_id or target["student_id_no"])})
                return

            if path == "/api/admin/student/add":
                new_id = (data.get("student_id_no") or "").strip()
                full_name = title_case_name(data.get("full_name") or "")
                email = (data.get("email") or "").strip().lower()
                course = (data.get("course") or "BS Information Technology").strip()
                year_level = (data.get("year_level") or "1st Year").strip()
                address = (data.get("address") or "Ormoc City").strip()
                guardian = (data.get("guardian") or "Parent / Guardian").strip() or "Parent / Guardian"
                raw_pw = (data.get("password") or "").strip()
                pw_hash = hash_password(raw_pw) if raw_pw else ""
                status_val = (data.get("enrollment_status") or "enrolled").strip()
                if status_val not in ("applicant", "requirements_approved", "enrolled"):
                    status_val = "enrolled"
                if not new_id:
                    new_id = f"{now_ph().year}-{random.randint(10000, 99999)}"
                if not full_name or not email or "@" not in email:
                    self._send_json({"ok": False, "error": "Full Name and valid Email are required."}, 400)
                    return
                if conn.execute("SELECT id FROM students WHERE LOWER(student_id_no) = LOWER(?)", (new_id,)).fetchone():
                    self._send_json({"ok": False, "error": f"Student ID '{new_id}' already exists."}, 409)
                    return
                if conn.execute("SELECT id FROM students WHERE LOWER(email) = LOWER(?)", (email,)).fetchone():
                    self._send_json({"ok": False, "error": f"Email '{email}' is already registered."}, 409)
                    return
                first_name = full_name.split()[0]
                c_short = course_to_short(course)
                conn.begin()
                new_sid = conn.insert_get_id(
                    """INSERT INTO students
                       (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, password_hash, gate_enrolled, enrollment_status)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)""",
                    (new_id, first_name, full_name, course, c_short, year_level, email, "+63 912 000 0000", address, guardian, pw_hash, status_val),
                )
                for rname in REQUIRED_DOCS:
                    conn.execute("INSERT INTO requirements (student_id, name, status) VALUES (?, ?, 'missing')", (new_sid, rname))
                if status_val == "enrolled":
                    _seed_council_dues_for_student(conn, new_sid)
                else:
                    conn.execute(
                        "INSERT INTO dues_months (student_id, month_key, month_full, amount, status, category, error_message) VALUES (?, 'ADM', 'ADMISSION FEE', 500.0, ?, 'admission', '')",
                        (new_sid, "due" if status_val == "requirements_approved" else "locked"),
                    )
                conn.commit()
                self._send_json({"ok": True, "student_id_no": new_id, "state": build_portal_state(conn, new_id)})
                return

            if path == "/api/admin/student/delete":
                target_id_no = (data.get("target_student_id_no") or "").strip()
                if not target_id_no:
                    self._send_json({"ok": False, "error": "Student ID is required."}, 400)
                    return
                total_cnt = int(conn.execute("SELECT COUNT(*) AS c FROM students").fetchone()["c"])
                if total_cnt <= 1:
                    self._send_json({"ok": False, "error": "Cannot delete the last remaining student record."}, 400)
                    return
                target = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?)", (target_id_no,)).fetchone()
                if not target:
                    self._send_json({"ok": False, "error": f"Student '{target_id_no}' not found."}, 404)
                    return
                conn.begin()
                conn.execute("DELETE FROM students WHERE id = ?", (target["id"],))
                conn.commit()
                fallback = conn.execute("SELECT student_id_no FROM students ORDER BY id ASC LIMIT 1").fetchone()
                next_sid = fallback["student_id_no"] if fallback else None
                self._send_json({"ok": True, "deleted": target["student_id_no"], "next_student_id_no": next_sid, "state": build_portal_state(conn, next_sid)})
                return

            if path == "/api/admin/attendance/import":
                rows = data.get("rows")
                if not isinstance(rows, list) or not rows:
                    self._send_json({"ok": False, "error": "No attendance rows provided."}, 400)
                    return
                stu_map = {
                    str(r["student_id_no"]).strip().lower(): r
                    for r in conn.execute("SELECT id, student_id_no, full_name FROM students").fetchall()
                }
                imported = 0
                failed = []
                conn.begin()
                for idx, r in enumerate(rows, start=2):
                    if not isinstance(r, dict):
                        failed.append({"row": idx, "student_id": "", "reason": "Invalid row format"})
                        continue
                    sid_raw = str(r.get("Student ID") or r.get("student_id") or r.get("student_id_no") or r.get("ID") or "").strip()
                    if not sid_raw:
                        failed.append({"row": idx, "student_id": "", "reason": "Missing Student ID"})
                        continue
                    stu = stu_map.get(sid_raw.lower())
                    if not stu:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Student ID '{sid_raw}' not found"})
                        continue
                    date_val = str(r.get("Date") or r.get("date") or r.get("date_ymd") or today_ymd).strip()
                    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_val):
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Invalid Date '{date_val}' (use YYYY-MM-DD)"})
                        continue
                    status_val = str(r.get("Status") or r.get("status") or "present").strip().lower()
                    if status_val not in ("present", "late", "excused"):
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Invalid Status '{status_val}' (use present, late, or excused)"})
                        continue
                    time_val = str(r.get("Time") or r.get("time") or r.get("scanned_at") or now_time_label_ph()).strip()
                    by_val = str(r.get("Scanned By") or r.get("scanned_by") or "Excel Import").strip() or "Excel Import"
                    existing_att = conn.execute(
                        "SELECT id FROM attendance_logs WHERE student_id = ? AND date_ymd = ?",
                        (stu["id"], date_val),
                    ).fetchone()
                    if existing_att:
                        conn.execute(
                            "UPDATE attendance_logs SET scanned_at = ?, status = ?, scanned_by = ? WHERE id = ?",
                            (time_val, status_val, by_val, existing_att["id"]),
                        )
                    else:
                        conn.execute(
                            "INSERT INTO attendance_logs (student_id, date_ymd, scanned_at, status, scanned_by) VALUES (?, ?, ?, ?, ?)",
                            (stu["id"], date_val, time_val, status_val, by_val),
                        )
                    imported += 1
                conn.commit()
                self._send_json({"ok": True, "imported": imported, "failed": failed, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/records/import":
                rows = data.get("rows")
                default_comp = str(data.get("default_component") or "Projects").strip()
                if default_comp not in ("Written", "Projects", "Practical", "Exams"):
                    default_comp = "Projects"
                if not isinstance(rows, list) or not rows:
                    self._send_json({"ok": False, "error": "No class record rows provided."}, 400)
                    return
                stu_map = {
                    str(r["student_id_no"]).strip().lower(): r
                    for r in conn.execute("SELECT id, student_id_no, full_name, course_short, year_level FROM students").fetchall()
                }
                comp_aliases = {
                    "written": "Written", "quiz": "Written", "quizzes": "Written", "seatwork": "Written", "assignment": "Written",
                    "project": "Projects", "projects": "Projects",
                    "practical": "Practical", "lab": "Practical", "laboratory": "Practical", "activity": "Practical",
                    "exam": "Exams", "exams": "Exams", "midterm": "Exams", "final": "Exams",
                }
                imported = 0
                failed = []
                touched_sids = set()
                conn.begin()
                for idx, r in enumerate(rows, start=2):
                    if not isinstance(r, dict):
                        failed.append({"row": idx, "student_id": "", "reason": "Invalid row format"})
                        continue
                    sid_raw = str(r.get("Student ID") or r.get("student_id") or r.get("student_id_no") or r.get("ID") or "").strip()
                    if not sid_raw:
                        failed.append({"row": idx, "student_id": "", "reason": "Missing Student ID"})
                        continue
                    stu = stu_map.get(sid_raw.lower())
                    if not stu:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Student ID '{sid_raw}' not found"})
                        continue
                    subj = str(r.get("Subject") or r.get("subject") or "").strip()
                    if not subj:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": "Missing Subject"})
                        continue
                    raw_comp = str(r.get("Component") or r.get("component") or default_comp).strip().lower()
                    comp = comp_aliases.get(raw_comp, "")
                    if not comp:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Unknown Component '{raw_comp}' (use Written, Projects, Practical, or Exams)"})
                        continue
                    item_name = str(r.get("Project") or r.get("Item") or r.get("item") or r.get("Title") or r.get("title") or "").strip()
                    if not item_name:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": "Missing Item / Project name"})
                        continue
                    try:
                        score_val = float(r.get("Score") if r.get("Score") is not None else r.get("score"))
                        max_val = float(r.get("Max") if r.get("Max") is not None else (r.get("max") if r.get("max") is not None else 100))
                    except Exception:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": "Score and Max must be numeric"})
                        continue
                    if max_val <= 0 or score_val < 0 or score_val > max_val:
                        failed.append({"row": idx, "student_id": sid_raw, "reason": f"Invalid Score {score_val}/{max_val}"})
                        continue
                    sec = str(r.get("Section") or r.get("section") or f"{stu['course_short']} {stu['year_level']}").strip()
                    upsert_grade_item(conn, stu["id"], sec, subj, comp, item_name, score_val, max_val, "excel")
                    touched_sids.add(stu["id"])
                    imported += 1
                for t_sid in touched_sids:
                    recompute_student_grades(conn, t_sid)
                conn.commit()
                self._send_json({"ok": True, "imported": imported, "failed": failed, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/schedule/add":
                day_of_week = int(data.get("day_of_week", 1))
                day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
                conn.execute(
                    """INSERT INTO schedules (day_of_week, day_label, subject, time_range, start_min, end_min, room, teacher)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        day_of_week,
                        day_names[day_of_week % 7],
                        (data.get("subject") or "New Subject").strip(),
                        (data.get("time_range") or "1:00–2:00 PM").strip(),
                        int(data.get("start_min", 780)),
                        int(data.get("end_min", 840)),
                        (data.get("room") or "C106").strip(),
                        (data.get("teacher") or "Prof. TBA").strip(),
                    ),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/schedule/delete":
                conn.execute("DELETE FROM schedules WHERE id = ?", (int(data.get("id", 0)),))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/modules/add":
                conn.execute(
                    "INSERT INTO modules (subject, title, url) VALUES (?, ?, ?)",
                    (
                        (data.get("subject") or "General").strip(),
                        (data.get("title") or "Learning Module").strip(),
                        (data.get("url") or "https://aclc.edu.ph").strip(),
                    ),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/modules/delete":
                conn.execute("DELETE FROM modules WHERE id = ?", (int(data.get("id", 0)),))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/notifications/read":
                nid = int(data.get("id", 0))
                conn.execute("UPDATE notifications SET unread = 0 WHERE id = ? AND student_id = ?", (nid, sid))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/notifications/clear":
                conn.execute("DELETE FROM notifications WHERE student_id = ?", (sid,))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, student["student_id_no"])})
                return

            if path == "/api/admin/banners/add":
                title = (data.get("title") or "").strip()
                subtitle = (data.get("subtitle") or "").strip()
                image_src = (data.get("image_data") or data.get("image_url") or "").strip()
                if not image_src:
                    self._send_json({"ok": False, "error": "Please upload a banner image or provide an image URL."}, 400)
                    return
                sb_url, sb_key = get_supabase_config()
                stored_in_supabase = False
                if sb_url and sb_key:
                    try:
                        final_url = image_src
                        if final_url.startswith("data:image/"):
                            final_url = supabase_upload_banner_image(final_url)
                        payload = json.dumps({
                            "title": title,
                            "subtitle": subtitle,
                            "image_url": final_url,
                        }).encode("utf-8")
                        _supabase_request(
                            "POST",
                            "/rest/v1/banners",
                            body_bytes=payload,
                            extra_headers={"Prefer": "return=representation"},
                        )
                        stored_in_supabase = True
                    except Exception:
                        stored_in_supabase = False
                if not stored_in_supabase:
                    conn.execute(
                        "INSERT INTO banners (title, subtitle, image_url) VALUES (?, ?, ?)",
                        (title, subtitle, image_src),
                    )
                    conn.commit()
                self._send_json({"ok": True, "supabase": stored_in_supabase, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/banners/delete":
                bid = int(data.get("id", 0))
                sb_url, sb_key = get_supabase_config()
                if sb_url and sb_key:
                    try:
                        _supabase_request("DELETE", f"/rest/v1/banners?id=eq.{bid}")
                    except Exception:
                        pass
                conn.execute("DELETE FROM banners WHERE id = ?", (bid,))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/contacts/save":
                contacts = data.get("contacts")
                if not isinstance(contacts, list):
                    self._send_json({"ok": False, "error": "Invalid contacts list."}, 400)
                    return
                cleaned = [
                    {
                        "role": str(c.get("role") or "").strip(),
                        "name": str(c.get("name") or "").strip(),
                        "place": str(c.get("place") or "").strip(),
                    }
                    for c in contacts
                    if str(c.get("name") or "").strip() or str(c.get("role") or "").strip()
                ]
                _upsert_setting(conn, "campus_contacts", json.dumps(cleaned))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/forgot-password":
                contact_val = (data.get("contact") or "").strip()
                if not contact_val:
                    self._send_json({"ok": False, "error": "Enter your email or Student ID."}, 400)
                    return
                self._send_json({"ok": True, "status": "waiting_response"})
                return

            if path == "/api/admin/midterm/toggle":
                if "is_midterm" in data:
                    next_val = "1" if bool(data.get("is_midterm")) else "0"
                else:
                    cur_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'is_midterm'").fetchone()
                    cur_on = True if (cur_row is None) else (cur_row["value"] == "1")
                    next_val = "0" if cur_on else "1"
                _upsert_setting(conn, "is_midterm", next_val)
                conn.commit()
                self._send_json({"ok": True, "isMidterm": next_val == "1", "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/simulation/blank":
                conn.begin()
                for tbl in (
                    "grades", "grade_items", "schedules", "modules", "exam_submissions",
                    "course_change_requests", "receipts", "notifications",
                    "cash_qr_tokens", "banners", "attendance_logs", "help_messages", "help_tickets",
                ):
                    conn.execute(f"DELETE FROM {tbl}")
                conn.execute("UPDATE requirements SET status = 'missing', image_data = '', note = 'Required for exam permit'")
                conn.execute("UPDATE dues_months SET status = CASE WHEN category = 'admission' THEN 'locked' WHEN month_key = 'Oct' THEN 'due' ELSE 'upcoming' END, ref_no = '', paid_at = '', error_message = ''")
                _upsert_setting(conn, "is_midterm", "0")
                conn.commit()
                self._send_json({"ok": True, "mode": "blank", "state": build_portal_state(conn, req_sid_no or None)})
                return

            if path == "/api/admin/simulation/load":
                conn.begin()
                for tbl in (
                    "grades", "grade_items", "schedules", "modules", "exam_submissions",
                    "course_change_requests", "receipts", "notifications",
                    "cash_qr_tokens", "attendance_logs", "help_messages", "help_tickets",
                ):
                    conn.execute(f"DELETE FROM {tbl}")
                _seed_sample_grade_items(conn, sid, f"{student['course_short']} {student['year_level']}")
                conn.executemany(
                    "INSERT INTO schedules (day_of_week, day_label, subject, time_range, start_min, end_min, room, teacher) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    SCHED_SEED,
                )
                conn.executemany("INSERT INTO modules (subject, title, url) VALUES (?, ?, ?)", MODULES_SEED)
                conn.execute(
                    "INSERT INTO course_change_requests (student_id, requested_course, requested_year, status) VALUES (?, 'BS Computer Science', '3rd Year', 'pending')",
                    (sid,),
                )
                first_exam = conn.execute("SELECT id, title, subject, questions_json FROM exams ORDER BY id ASC LIMIT 1").fetchone()
                if first_exam:
                    qs = json.loads(first_exam["questions_json"] or "[]")
                    sample_ans = [(0 if i == 1 else q.get("answer", 0)) for i, q in enumerate(qs)]
                    sample_score = sum(1 for i, q in enumerate(qs) if sample_ans[i] == q.get("answer"))
                    conn.execute(
                        "INSERT INTO exam_submissions (exam_id, student_id, answers_json, score, total) VALUES (?, ?, ?, ?, ?)",
                        (first_exam["id"], sid, json.dumps(sample_ans), sample_score, len(qs)),
                    )
                    pct = round((sample_score / max(1, len(qs))) * 100)
                    upsert_grade_item(conn, sid, f"{student['course_short']} {student['year_level']}", first_exam["subject"], "Written", first_exam["title"], pct, 100.0, "exam")
                    recompute_student_grades(conn, sid)
                conn.execute("UPDATE requirements SET status = 'submitted', note = 'Uploaded for Admin review' WHERE student_id = ?", (sid,))
                conn.execute(
                    "UPDATE dues_months SET status = CASE WHEN month_key IN ('Oct', 'Nov', 'Dec') THEN 'paid' WHEN month_key = 'Jan' THEN 'due' ELSE 'upcoming' END, error_message = '' WHERE student_id = ? AND category = 'council'",
                    (sid,),
                )
                conn.execute(
                    "INSERT INTO receipts (student_id, label, amount, channel, ref_no, paid_at) VALUES (?, 'December Council Due', 50.0, 'GCash', 'GC-2026-99412', ?)",
                    (sid, today_str),
                )
                conn.executemany(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, ?, ?, ?, ?)",
                    [
                        (sid, "2h", "Midterm permit cleared", "Exams start January 18.", 1),
                        (sid, "1d", "January dues, ₱50.00", "GCash or cash to your officer.", 1),
                        (sid, "2d", "Requirements needed", "Upload your required documents to complete enrollment.", 0),
                    ],
                )
                _upsert_setting(conn, "is_midterm", "1")
                conn.commit()
                self._send_json({"ok": True, "mode": "sample", "state": build_portal_state(conn, student["student_id_no"])})
                return

            self._send_json({"ok": False, "error": f"Unknown endpoint: {path}"}, 404)
        except INTEGRITY_ERRORS as exc:
            conn.rollback()
            self._send_json({"ok": False, "error": f"Database constraint error: {exc}"}, 400)
        except Exception as exc:
            conn.rollback()
            self._send_json({"ok": False, "error": str(exc)}, 500)
        finally:
            conn.close()


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "8080"))
    host = "0.0.0.0"
    db_mode = "Supabase PostgreSQL" if is_postgres() else f"SQLite ({DB_PATH})"
    srv = ThreadingHTTPServer((host, port), PortalHandler)
    print(f"ACLC Student Portal Server running on http://{host}:{port} [DB: {db_mode}]")
    srv.serve_forever()
