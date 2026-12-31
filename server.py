#!/usr/bin/env python3
"""ACLC Student Portal — SQLite Backend & Static Server (Zero External Dependencies)."""

import base64
import datetime
import json
import os
import random
import re
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "aclc_portal.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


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
    """Return banners from Supabase when configured, else local SQLite fallback."""
    url, key = get_supabase_config()
    if url and key:
        try:
            rows = _supabase_request("GET", "/rest/v1/banners?select=*&order=sort_order.asc,id.asc")
            if isinstance(rows, list):
                return rows, True
        except Exception:
            pass
    local_rows = [dict(r) for r in conn.execute("SELECT * FROM banners ORDER BY sort_order ASC, id ASC").fetchall()]
    return local_rows, False


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    # Seed default student & portal data once
    cur = conn.execute("SELECT COUNT(*) AS c FROM students")
    if cur.fetchone()["c"] == 0:
        conn.execute(
            """INSERT INTO students
               (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, gate_enrolled)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)""",
            (
                "2026-00123",
                "Juan",
                "Juan Dela Cruz",
                "BS Information Technology",
                "BSIT",
                "2nd Year",
                "juan.delacruz@aclc.edu.ph",
                "+63 912 345 6789",
                "Ormoc City",
                "Maria Dela Cruz",
            ),
        )
        sid = conn.execute("SELECT id FROM students WHERE student_id_no = ?", ("2026-00123",)).fetchone()["id"]

        grades_seed = [
            ("Data Structures", 92, "blue"),
            ("Programming", 88, "yellow"),
            ("Discrete Math", 90, "coral"),
            ("Web Systems", 94, "blue"),
            ("Database Mgmt", 89, "yellow"),
            ("Networking 1", 91, "coral"),
        ]
        conn.executemany(
            "INSERT INTO grades (student_id, subject, score, tone) VALUES (?, ?, ?, ?)",
            [(sid, s, sc, t) for s, sc, t in grades_seed],
        )

        # Timetable (Mon=1 .. Sat=6) with Teacher, Room, Time
        sched_seed = [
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
        conn.executemany(
            """INSERT INTO schedules (day_of_week, day_label, subject, time_range, start_min, end_min, room, teacher)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            sched_seed,
        )

        modules_seed = [
            ("Data Structures", "Module 1: Arrays, Linked Lists & Big-O", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures"),
            ("Data Structures", "Module 2: Stacks, Queues & Binary Trees", "https://visualgo.net/en/bst"),
            ("Database Management System 1", "Module 1: ERD & 3NF Normalization Guide", "https://dev.mysql.com/doc/workbench/en/"),
            ("Data Comm & Networking 1", "Module 1: OSI Model & TCP/IP Layers", "https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/"),
            ("Human Computer Interaction", "Module 1: Usability Heuristics & Prototyping", "https://www.nngroup.com/articles/ten-usability-heuristics/"),
        ]
        conn.executemany(
            "INSERT INTO modules (subject, title, url) VALUES (?, ?, ?)",
            modules_seed,
        )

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

        # Requirements to take (Permit, Receipt, Promissory Note (Signed) + standard clearance)
        req_seed = [
            "Permit",
            "Receipt",
            "Promissory Note (Signed)",
            "2x2 ID Picture",
            "Form 137 / TOR",
        ]
        conn.executemany(
            "INSERT INTO requirements (student_id, name, status) VALUES (?, ?, 'missing')",
            [(sid, r) for r in req_seed],
        )

        dues_seed = [
            ("Oct", "OCTOBER 2026", 50.0, "paid", "#019412", "Oct 15, 2026"),
            ("Nov", "NOVEMBER 2026", 50.0, "paid", "#021044", "Nov 14, 2026"),
            ("Dec", "DECEMBER 2026", 50.0, "paid", "#022871", "Dec 12, 2026"),
            ("Jan", "JANUARY 2027", 50.0, "due", "", ""),
            ("Feb", "FEBRUARY 2027", 50.0, "upcoming", "", ""),
        ]
        conn.executemany(
            """INSERT INTO dues_months (student_id, month_key, month_full, amount, status, ref_no, paid_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [(sid, k, f, a, st, r, p) for k, f, a, st, r, p in dues_seed],
        )

        notif_seed = [
            ("2h", "Midterm permit cleared", "Exams start January 18.", 1),
            ("1d", "January dues, ₱50.00", "GCash or cash to your officer.", 1),
            ("2d", "Requirements needed", "Upload Permit, Receipt, and Promissory Note.", 0),
        ]
        conn.executemany(
            "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, ?, ?, ?, ?)",
            [(sid, t, ti, de, u) for t, ti, de, u in notif_seed],
        )

        conn.commit()
    conn.close()


def build_portal_state(conn, student_id_no=None):
    if student_id_no:
        row = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?)", (student_id_no,)).fetchone()
    else:
        row = conn.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1").fetchone()
    if not row:
        row = conn.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1").fetchone()
    sid = row["id"]

    pending_req = conn.execute(
        "SELECT * FROM course_change_requests WHERE student_id = ? AND status = 'pending' ORDER BY id DESC LIMIT 1",
        (sid,),
    ).fetchone()

    all_course_reqs = [
        dict(r)
        for r in conn.execute(
            """SELECT c.*, s.full_name, s.student_id_no, s.course AS current_course, s.year_level AS current_year
               FROM course_change_requests c
               JOIN students s ON s.id = c.student_id
               ORDER BY c.id DESC"""
        ).fetchall()
    ]

    grades = [dict(r) for r in conn.execute("SELECT * FROM grades WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()]
    schedules = [dict(r) for r in conn.execute("SELECT * FROM schedules ORDER BY day_of_week ASC, start_min ASC").fetchall()]
    modules = [dict(r) for r in conn.execute("SELECT * FROM modules ORDER BY id DESC").fetchall()]

    exams_raw = conn.execute("SELECT * FROM exams ORDER BY id ASC").fetchall()
    subs_map = {
        r["exam_id"]: dict(r)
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
            "submitted_at": r["submitted_at"],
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
        dict(r)
        for r in conn.execute("SELECT * FROM requirements WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()
    ]
    dues_months = [
        dict(r)
        for r in conn.execute("SELECT * FROM dues_months WHERE student_id = ? ORDER BY id ASC", (sid,)).fetchall()
    ]
    receipts = [
        dict(r)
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
        dict(r)
        for r in conn.execute("SELECT * FROM cash_qr_tokens WHERE used = 0 ORDER BY id DESC LIMIT 5").fetchall()
    ]

    banners_list, sb_ok = list_banners(conn)
    all_students = [dict(r) for r in conn.execute("SELECT * FROM students ORDER BY id ASC").fetchall()]
    conn.execute("CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '')")
    mt_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'is_midterm'").fetchone()
    is_midterm = True if (mt_row is None) else (mt_row["value"] == "1")
    default_contacts = [
        {"role": "Registrar & Enrollment", "name": "Ms. Elena Santos", "place": "Registrar Window 1 · Mon–Sat"},
        {"role": "MIS / Portal Support", "name": "Mr. Marco Villanueva", "place": "MIS Office, Rm 102"},
        {"role": "Cashier & Council Dues", "name": "Ms. Carla Mendoza", "place": "Finance Counter · Ground Floor"},
        {"role": "BSIT Student Council", "name": "Mr. Kevin Bautista", "place": "Student Lounge · 2nd Floor"},
    ]
    contacts_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'campus_contacts'").fetchone()
    campus_contacts = default_contacts
    if contacts_row and contacts_row["value"]:
        try:
            parsed_c = json.loads(contacts_row["value"])
            if isinstance(parsed_c, list) and len(parsed_c) > 0:
                campus_contacts = parsed_c
        except Exception:
            pass

    return {
        "student": dict(row),
        "students": all_students,
        "pendingCourseRequest": dict(pending_req) if pending_req else None,
        "courseRequests": all_course_reqs,
        "grades": grades,
        "schedules": schedules,
        "modules": modules,
        "exams": exams,
        "examSubmissions": admin_exam_subs,
        "requirements": requirements,
        "duesMonths": dues_months,
        "receipts": receipts,
        "notifications": notifications,
        "cashTokens": active_cash_tokens,
        "banners": banners_list,
        "supabaseConnected": sb_ok,
        "isMidterm": is_midterm,
        "campusContacts": campus_contacts,
    }


class PortalHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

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

        # Strip .html from any URL cleanly via redirect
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
            student = conn.execute("SELECT * FROM students ORDER BY id ASC LIMIT 1").fetchone()
            sid = student["id"]
            today_str = datetime.datetime.now().strftime("%b %d, %Y")

            if path == "/api/signin":
                id_in = (data.get("student_id_no") or "").strip()
                pw_in = (data.get("password") or "").strip()
                if id_in.lower() == "admin" and pw_in == "ICT*UN1T":
                    self._send_json({"ok": True, "role": "admin", "state": build_portal_state(conn)})
                    return
                match = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?)", (id_in,)).fetchone()
                if match or not id_in:
                    self._send_json({"ok": True, "role": "student", "state": build_portal_state(conn, match["student_id_no"] if match else None)})
                    return
                self._send_json({"ok": False, "error": f"Student ID '{id_in}' not found. Issued ID is {student['student_id_no']}."}, 404)
                return

            if path == "/api/profile/update":
                fields = []
                vals = []
                for col in ("full_name", "first_name", "email", "phone", "address", "guardian", "avatar"):
                    if col in data and data[col] is not None:
                        fields.append(f"{col} = ?")
                        vals.append(str(data[col]).strip())
                if fields:
                    vals.append(sid)
                    conn.execute(f"UPDATE students SET {', '.join(fields)} WHERE id = ?", vals)
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/course-requests/create":
                req_course = (data.get("requested_course") or "").strip()
                req_year = (data.get("requested_year") or "").strip()
                if not req_course or not req_year:
                    self._send_json({"ok": False, "error": "Course and year are required."}, 400)
                    return
                conn.execute("UPDATE course_change_requests SET status = 'rejected' WHERE student_id = ? AND status = 'pending'", (sid,))
                conn.execute(
                    "INSERT INTO course_change_requests (student_id, requested_course, requested_year, status) VALUES (?, ?, ?, 'pending')",
                    (sid, req_course, req_year),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/course-requests/decide":
                req_id = int(data.get("id", 0))
                decision = data.get("decision", "rejected")
                if decision not in ("approved", "rejected"):
                    self._send_json({"ok": False, "error": "Invalid decision"}, 400)
                    return
                req = conn.execute("SELECT * FROM course_change_requests WHERE id = ?", (req_id,)).fetchone()
                if req:
                    conn.execute("BEGIN")
                    conn.execute(
                        "UPDATE course_change_requests SET status = ?, decided_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (decision, req_id),
                    )
                    if decision == "approved":
                        c_short = "".join(w[0] for w in req["requested_course"].split() if w[0].isupper())[:5] or "BSIT"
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
                self._send_json({"ok": True, "state": build_portal_state(conn)})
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
                    self._send_json({"ok": False, "error": "Exam already submitted and cannot be retaken."}, 409)
                    return
                qs = json.loads(ex["questions_json"])
                score = sum(1 for idx, q in enumerate(qs) if idx < len(answers) and answers[idx] == q["answer"])
                conn.execute("BEGIN")
                conn.execute(
                    "INSERT INTO exam_submissions (student_id, exam_id, answers_json, score, total) VALUES (?, ?, ?, ?, ?)",
                    (sid, exam_id, json.dumps(answers), score, len(qs)),
                )
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                    (sid, f"{ex['subject']} Exam Submitted", f"Score: {score}/{len(qs)} sent to Admin."),
                )
                conn.commit()
                self._send_json({"ok": True, "score": score, "total": len(qs), "state": build_portal_state(conn)})
                return

            if path == "/api/requirements/upload":
                req_id = int(data.get("id", 0))
                img_data = data.get("image_data", "")
                conn.execute(
                    "UPDATE requirements SET status = 'submitted', image_data = ?, note = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND student_id = ?",
                    (img_data, f"Uploaded · {today_str}", req_id, sid),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/requirements/decide":
                req_id = int(data.get("id", 0))
                status = data.get("status", "approved")
                if status not in ("approved", "declined", "missing", "submitted"):
                    self._send_json({"ok": False, "error": "Invalid status"}, 400)
                    return
                req = conn.execute("SELECT * FROM requirements WHERE id = ?", (req_id,)).fetchone()
                if req:
                    conn.execute("BEGIN")
                    conn.execute("UPDATE requirements SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (status, req_id))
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
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/dues/pay":
                month_id = data.get("month_id")
                mobile_no = (data.get("mobile_no") or "").strip()
                channel = (data.get("channel") or "GCash").strip()
                ref = f"#0{random.randint(25000, 98999)}"

                conn.execute("BEGIN")
                if month_id:
                    m = conn.execute("SELECT * FROM dues_months WHERE id = ? AND student_id = ?", (int(month_id), sid)).fetchone()
                    targets = [m] if m and m["status"] != "paid" else []
                else:
                    targets = conn.execute("SELECT * FROM dues_months WHERE student_id = ? AND status = 'due'", (sid,)).fetchall()
                if not targets:
                    conn.rollback()
                    self._send_json({"ok": False, "error": "No balance due"}, 400)
                    return
                total_amt = sum(t["amount"] for t in targets)
                label = ", ".join(t["month_full"] for t in targets)
                for t in targets:
                    conn.execute(
                        "UPDATE dues_months SET status = 'paid', ref_no = ?, paid_at = ? WHERE id = ?",
                        (ref, today_str, t["id"]),
                    )
                next_up = conn.execute(
                    "SELECT id FROM dues_months WHERE student_id = ? AND status = 'upcoming' ORDER BY id ASC LIMIT 1", (sid,)
                ).fetchone()
                has_due = conn.execute(
                    "SELECT id FROM dues_months WHERE student_id = ? AND status = 'due' LIMIT 1", (sid,)
                ).fetchone()
                if next_up and not has_due:
                    conn.execute("UPDATE dues_months SET status = 'due' WHERE id = ?", (next_up["id"],))
                conn.execute(
                    "INSERT INTO receipts (student_id, ref_no, label, amount, channel, mobile_no, paid_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (sid, ref, label, total_amt, f"{channel} · {mobile_no}" if mobile_no else channel, mobile_no, today_str),
                )
                conn.commit()
                self._send_json({"ok": True, "ref": ref, "amount": total_amt, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/cash-qr/generate":
                due_m = conn.execute(
                    "SELECT * FROM dues_months WHERE student_id = ? AND status IN ('due', 'upcoming') ORDER BY id ASC LIMIT 1", (sid,)
                ).fetchone()
                m_key = due_m["month_key"] if due_m else "Jan"
                amt = float(data.get("amount") or (due_m["amount"] if due_m else 50.0))
                token = f"ACLC-CASH-{m_key.upper()}-{random.randint(1000, 9999)}"
                conn.execute("INSERT INTO cash_qr_tokens (token, month_key, amount, used) VALUES (?, ?, ?, 0)", (token, m_key, amt))
                conn.commit()
                self._send_json({"ok": True, "token": token, "amount": amt, "month_key": m_key, "state": build_portal_state(conn)})
                return

            if path == "/api/dues/cash-scan":
                token = (data.get("token") or "").strip()
                tok_row = conn.execute("SELECT * FROM cash_qr_tokens WHERE token = ? AND used = 0", (token,)).fetchone()
                if not tok_row:
                    self._send_json({"ok": False, "error": "Invalid or already used Admin Cash QR code."}, 400)
                    return
                ref = f"#C{random.randint(25000, 98999)}"
                conn.execute("BEGIN")
                conn.execute("UPDATE cash_qr_tokens SET used = 1 WHERE id = ?", (tok_row["id"],))
                due_m = conn.execute(
                    "SELECT * FROM dues_months WHERE student_id = ? AND status != 'paid' ORDER BY id ASC LIMIT 1", (sid,)
                ).fetchone()
                if due_m:
                    conn.execute(
                        "UPDATE dues_months SET status = 'paid', ref_no = ?, paid_at = ? WHERE id = ?",
                        (ref, today_str, due_m["id"]),
                    )
                    next_up = conn.execute(
                        "SELECT id FROM dues_months WHERE student_id = ? AND status = 'upcoming' ORDER BY id ASC LIMIT 1", (sid,)
                    ).fetchone()
                    if next_up:
                        conn.execute("UPDATE dues_months SET status = 'due' WHERE id = ?", (next_up["id"],))
                conn.execute(
                    "INSERT INTO receipts (student_id, ref_no, label, amount, channel, mobile_no, paid_at) VALUES (?, ?, ?, ?, ?, '', ?)",
                    (sid, ref, due_m["month_full"] if due_m else "COUNCIL DUES", tok_row["amount"], "Cash · Council QR", today_str),
                )
                conn.commit()
                self._send_json({"ok": True, "ref": ref, "amount": tok_row["amount"], "state": build_portal_state(conn)})
                return

            if path == "/api/admin/gate/scan":
                qr_val = (data.get("qr_value") or "").strip()
                # Accept either raw student_id_no or "ACLC-GATE:<student_id_no>"
                clean_id = qr_val.replace("ACLC-GATE:", "").strip()
                st = conn.execute("SELECT * FROM students WHERE LOWER(student_id_no) = LOWER(?)", (clean_id,)).fetchone()
                if not st:
                    self._send_json({"ok": False, "error": f"No student matches QR '{qr_val}'."}, 404)
                    return
                conn.execute("BEGIN")
                conn.execute("UPDATE students SET gate_enrolled = 1 WHERE id = ?", (st["id"],))
                conn.execute(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                    (st["id"], "Campus Gate QR Verified", f"ID {st['student_id_no']} enrolled & scanned at gate."),
                )
                conn.commit()
                self._send_json({"ok": True, "student": dict(st), "state": build_portal_state(conn)})
                return

            if path == "/api/admin/student/issue":
                new_id = (data.get("student_id_no") or "").strip()
                new_name = (data.get("full_name") or "").strip()
                new_addr = (data.get("address") or "").strip()
                if new_id:
                    conn.execute("UPDATE students SET student_id_no = ? WHERE id = ?", (new_id, sid))
                if new_name:
                    first = new_name.split()[0]
                    conn.execute("UPDATE students SET full_name = ?, first_name = ? WHERE id = ?", (new_name, first, sid))
                if new_addr:
                    conn.execute("UPDATE students SET address = ? WHERE id = ?", (new_addr, sid))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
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
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/schedule/delete":
                conn.execute("DELETE FROM schedules WHERE id = ?", (int(data.get("id", 0)),))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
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
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/modules/delete":
                conn.execute("DELETE FROM modules WHERE id = ?", (int(data.get("id", 0)),))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/notifications/read":
                nid = int(data.get("id", 0))
                conn.execute("UPDATE notifications SET unread = 0 WHERE id = ? AND student_id = ?", (nid, sid))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/notifications/clear":
                conn.execute("DELETE FROM notifications WHERE student_id = ?", (sid,))
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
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
                self._send_json({"ok": True, "supabase": stored_in_supabase, "state": build_portal_state(conn)})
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
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/student/add":
                new_id = (data.get("student_id_no") or "").strip()
                full_name = (data.get("full_name") or "").strip()
                email = (data.get("email") or "").strip()
                course = (data.get("course") or "BS Information Technology").strip()
                year_level = (data.get("year_level") or "1st Year").strip()
                address = (data.get("address") or "Ormoc City").strip()
                if not new_id or not full_name or not email:
                    self._send_json({"ok": False, "error": "Student ID, Full Name, and Email are required."}, 400)
                    return
                first_name = full_name.split()[0]
                short_map = {
                    "BS Information Technology": "BSIT",
                    "BS Computer Science": "BSCS",
                    "BS Hospitality Management": "BSHM",
                    "BS Tourism Management": "BSTM",
                    "BS Criminology": "BSCrim",
                }
                c_short = short_map.get(course, course[:6].upper())
                cur = conn.execute(
                    """INSERT INTO students
                       (student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, gate_enrolled)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)""",
                    (new_id, first_name, full_name, course, c_short, year_level, email, "+63 912 000 0000", address, "Parent / Guardian"),
                )
                new_sid = cur.lastrowid
                for rname in ("Permit", "Receipt", "Promissory Note (Signed)"):
                    conn.execute("INSERT INTO requirements (student_id, name, status) VALUES (?, ?, 'missing')", (new_sid, rname))
                for m_key, m_full, st_val in [
                    ("Oct", "October", "due"), ("Nov", "November", "upcoming"),
                    ("Dec", "December", "upcoming"), ("Jan", "January", "upcoming"), ("Feb", "February", "upcoming"),
                ]:
                    conn.execute(
                        "INSERT INTO dues_months (student_id, month_key, month_full, amount, status) VALUES (?, ?, ?, 50.0, ?)",
                        (new_sid, m_key, m_full, st_val),
                    )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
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
                conn.execute("CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '')")
                conn.execute(
                    "INSERT INTO portal_settings (key, value) VALUES ('campus_contacts', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (json.dumps(cleaned),),
                )
                conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/forgot-password":
                contact_val = (data.get("contact") or "").strip()
                if not contact_val:
                    self._send_json({"ok": False, "error": "Enter your email or Student ID."}, 400)
                    return
                self._send_json({"ok": True, "status": "waiting_response"})
                return

            if path == "/api/admin/exams/decide":
                sub_id = int(data.get("id", 0))
                decision = (data.get("decision") or "approved").strip().lower()
                sub = conn.execute("SELECT * FROM exam_submissions WHERE id = ?", (sub_id,)).fetchone()
                if sub:
                    conn.execute("DELETE FROM exam_submissions WHERE id = ?", (sub_id,))
                    msg = "Your exam submission has been verified by Admin." if decision == "approved" else "Your exam submission was returned for retake."
                    conn.execute(
                        "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, 'Just now', ?, ?, 1)",
                        (sub["student_id"], f"Exam {decision.title()}", msg),
                    )
                    conn.commit()
                self._send_json({"ok": True, "state": build_portal_state(conn)})
                return

            if path == "/api/admin/simulation/blank":
                # True blank slate synced to BOTH Admin and Student Dashboard
                for tbl in (
                    "grades", "schedules", "modules", "exam_submissions",
                    "course_change_requests", "receipts", "notifications",
                    "cash_qr_tokens", "banners",
                ):
                    conn.execute(f"DELETE FROM {tbl}")
                conn.execute("UPDATE requirements SET status = 'missing', image_data = '', note = 'Required for exam permit'")
                conn.execute("UPDATE dues_months SET status = CASE WHEN month_key = 'Oct' THEN 'due' ELSE 'upcoming' END, ref_no = '', paid_at = ''")
                conn.execute("CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '')")
                conn.execute("INSERT INTO portal_settings (key, value) VALUES ('is_midterm', '0') ON CONFLICT(key) DO UPDATE SET value = '0'")
                conn.commit()
                self._send_json({"ok": True, "mode": "blank", "state": build_portal_state(conn)})
                return

            if path == "/api/admin/midterm/toggle":
                conn.execute("CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '')")
                if "is_midterm" in data:
                    next_val = "1" if bool(data.get("is_midterm")) else "0"
                else:
                    cur_row = conn.execute("SELECT value FROM portal_settings WHERE key = 'is_midterm'").fetchone()
                    cur_on = True if (cur_row is None) else (cur_row["value"] == "1")
                    next_val = "0" if cur_on else "1"
                conn.execute(
                    "INSERT INTO portal_settings (key, value) VALUES ('is_midterm', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (next_val,),
                )
                conn.commit()
                self._send_json({"ok": True, "isMidterm": next_val == "1", "state": build_portal_state(conn)})
                return

            if path == "/api/admin/simulation/load":
                # Full sample data synced to BOTH Admin and Student Dashboard
                for tbl in (
                    "grades", "schedules", "modules", "exam_submissions",
                    "course_change_requests", "receipts", "notifications",
                    "cash_qr_tokens",
                ):
                    conn.execute(f"DELETE FROM {tbl}")

                grades_seed = [
                    ("Data Structures", 92, "blue"),
                    ("Programming", 88, "yellow"),
                    ("Discrete Math", 90, "coral"),
                    ("Web Systems", 94, "blue"),
                    ("Database Mgmt", 89, "yellow"),
                    ("Networking 1", 91, "coral"),
                ]
                conn.executemany(
                    "INSERT INTO grades (student_id, subject, score, tone) VALUES (?, ?, ?, ?)",
                    [(sid, s, sc, t) for s, sc, t in grades_seed],
                )

                sched_seed = [
                    (1, "Mon", "Data Comm & Networking 1 LEC", "8:00–9:00 AM", 480, 540, "B404", "Engr. R. Santos"),
                    (1, "Mon", "Data Comm & Networking 1 LAB", "9:00–10:30 AM", 540, 630, "SLAB 2", "Engr. R. Santos"),
                    (1, "Mon", "Human Computer Interaction LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. M. Reyes"),
                    (1, "Mon", "Data Analysis", "1:00–2:30 PM", 780, 870, "C106", "Prof. L. Cruz"),
                    (1, "Mon", "Database Management System 1", "4:00–5:30 PM", 960, 1050, "SLAB 1", "Prof. D. Mendoza"),
                    (2, "Tue", "Data Structures & Algorithms", "9:00–10:30 AM", 540, 630, "SLAB 2", "Prof. K. Villanueva"),
                    (2, "Tue", "Calculus-Based Physics 1", "1:00–2:30 PM", 780, 870, "C106", "Engr. J. Navarro"),
                    (3, "Wed", "Human Computer Interaction LEC", "8:30–10:30 AM", 510, 630, "C106", "Prof. M. Reyes"),
                    (3, "Wed", "Data Structures LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. K. Villanueva"),
                    (4, "Thu", "Data Comm & Networking 1 LEC", "8:00–9:00 AM", 480, 540, "B404", "Engr. R. Santos"),
                    (4, "Thu", "Database Management System 1", "4:00–5:30 PM", 960, 1050, "SLAB 1", "Prof. D. Mendoza"),
                    (5, "Fri", "Web Systems & Technologies", "9:00–11:00 AM", 540, 660, "SLAB 1", "Prof. C. Bautista"),
                    (6, "Sat", "Data Structures LAB", "10:30–12:00 PM", 630, 720, "SLAB 2", "Prof. K. Villanueva"),
                ]
                conn.executemany(
                    "INSERT INTO schedules (day_of_week, day_label, subject, time_range, start_min, end_min, room, teacher) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    sched_seed,
                )

                modules_seed = [
                    ("Data Structures", "Module 1: Arrays, Linked Lists & Big-O", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Data_structures"),
                    ("Data Structures", "Module 2: Stacks, Queues & Binary Trees", "https://visualgo.net/en/bst"),
                    ("Database Management System 1", "Module 1: ERD & 3NF Normalization Guide", "https://dev.mysql.com/doc/workbench/en/"),
                    ("Data Comm & Networking 1", "Module 1: OSI Model & TCP/IP Layers", "https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/"),
                    ("Human Computer Interaction", "Module 1: Usability Heuristics & Prototyping", "https://www.nngroup.com/articles/ten-usability-heuristics/"),
                ]
                conn.executemany("INSERT INTO modules (subject, title, url) VALUES (?, ?, ?)", modules_seed)

                # Seed pending items for Admin "Needs approval" + Dashboard notifications
                conn.execute(
                    "INSERT INTO course_change_requests (student_id, requested_course, requested_year, status) VALUES (?, 'BS Computer Science', '3rd Year', 'pending')",
                    (sid,),
                )
                first_exam = conn.execute("SELECT id, questions_json FROM exams ORDER BY id ASC LIMIT 1").fetchone()
                if first_exam:
                    qs = json.loads(first_exam["questions_json"] or "[]")
                    sample_ans = [
                        (0 if i == 1 else q.get("answer", 0))
                        for i, q in enumerate(qs)
                    ]
                    sample_score = sum(
                        1 for i, q in enumerate(qs) if sample_ans[i] == q.get("answer")
                    )
                    conn.execute(
                        "INSERT INTO exam_submissions (exam_id, student_id, answers_json, score, total) VALUES (?, ?, ?, ?, ?)",
                        (first_exam["id"], sid, json.dumps(sample_ans), sample_score, len(qs)),
                    )
                conn.execute("UPDATE requirements SET status = 'submitted', note = 'Uploaded for Admin review' WHERE student_id = ?", (sid,))
                conn.execute("UPDATE dues_months SET status = CASE WHEN month_key IN ('Oct', 'Nov', 'Dec') THEN 'paid' WHEN month_key = 'Jan' THEN 'due' ELSE 'upcoming' END WHERE student_id = ?", (sid,))
                conn.execute(
                    "INSERT INTO receipts (student_id, label, amount, channel, ref_no, paid_at) VALUES (?, 'December Council Due', 50.0, 'GCash', 'GC-2026-99412', ?)",
                    (sid, today_str),
                )
                conn.executemany(
                    "INSERT INTO notifications (student_id, time_label, title, detail, unread) VALUES (?, ?, ?, ?, ?)",
                    [
                        (sid, "2h", "Midterm permit cleared", "Exams start January 18.", 1),
                        (sid, "1d", "January dues, ₱50.00", "GCash or cash to your officer.", 1),
                        (sid, "2d", "Requirements needed", "Upload Permit, Receipt & Promissory Note.", 0),
                    ],
                )
                conn.execute("CREATE TABLE IF NOT EXISTS portal_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL DEFAULT '')")
                conn.execute("INSERT INTO portal_settings (key, value) VALUES ('is_midterm', '1') ON CONFLICT(key) DO UPDATE SET value = '1'")
                conn.commit()
                self._send_json({"ok": True, "mode": "sample", "state": build_portal_state(conn)})
                return

            self._send_json({"ok": False, "error": f"Unknown endpoint: {path}"}, 404)
        except sqlite3.IntegrityError as exc:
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
    srv = ThreadingHTTPServer(("127.0.0.1", port), PortalHandler)
    print(f"ACLC Student Portal SQLite Server running on http://127.0.0.1:{port} (DB: {DB_PATH})")
    srv.serve_forever()
