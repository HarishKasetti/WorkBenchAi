import sqlite3
import json
from datetime import datetime, timezone
import os

DB_FILE = "benchai.db"

# Fix #12: Whitelist of allowed column names for update_query — prevents SQL injection
ALLOWED_QUERY_COLUMNS = {
    "status", "assigned_to", "ai_analysis", "log_signature",
    "resolution", "escalated_at", "attachments", "similarity_score",
    "resolved_by", "sender_id", "bench_ai_analysis", "resolved_at",
    "sla_deadline", "rating", "rated_at", "escalation_owner"
}

ALLOWED_USER_COLUMNS = {
    "name", "reputation", "workload", "max_workload", "password_hash",
    "assigned_project", "locked_by"
}


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Fix #17: Users table includes password_hash from the start
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        role TEXT,
        skills TEXT,
        reputation REAL,
        workload INTEGER,
        max_workload INTEGER,
        password_hash TEXT,
        assigned_project TEXT,
        bench_since TEXT,
        daily_rate REAL DEFAULT 3500,
        locked_by TEXT DEFAULT NULL
    )''')

    # Fix #17: Queries table includes sender_id, similarity_score, resolved_by from start
    c.execute('''CREATE TABLE IF NOT EXISTS queries (
        id TEXT PRIMARY KEY,
        title TEXT,
        description TEXT,
        type TEXT,
        priority TEXT,
        anonymous BOOLEAN,
        status TEXT,
        created_at TEXT,
        resolved_at TEXT,
        assigned_to TEXT,
        ai_analysis TEXT,
        bench_ai_analysis TEXT,
        log_signature TEXT,
        resolution TEXT,
        escalated_at TEXT,
        attachments TEXT,
        similarity_score REAL,
        resolved_by TEXT,
        sender_id TEXT,
        rating INTEGER,
        rated_at TEXT,
        escalation_owner TEXT,
        sla_deadline TEXT
    )''')

    # Chat Messages Table
    c.execute('''CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query_id TEXT,
        sender_id TEXT,
        sender_role TEXT,
        message TEXT,
        created_at TEXT,
        FOREIGN KEY (query_id) REFERENCES queries(id)
    )''')

    # Expert Status Table
    c.execute('''CREATE TABLE IF NOT EXISTS expert_status (
        user_id TEXT PRIMARY KEY,
        is_online BOOLEAN DEFAULT 0,
        last_active TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')

    # Projects table
    c.execute('''CREATE TABLE IF NOT EXISTS projects (
        id TEXT PRIMARY KEY,
        name TEXT,
        client TEXT,
        start_date TEXT,
        end_date TEXT,
        skills_required TEXT,
        status TEXT DEFAULT 'upcoming',
        assigned_expert TEXT,
        created_at TEXT
    )''')

    conn.commit()

    # Migrations — add columns to existing databases
    _run_migration(c, "ALTER TABLE queries ADD COLUMN escalated_at TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN attachments TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN similarity_score REAL")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN resolved_by TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN sender_id TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN resolved_at TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN rating INTEGER")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN rated_at TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN escalation_owner TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN sla_deadline TEXT")
    _run_migration(c, "ALTER TABLE queries ADD COLUMN bench_ai_analysis TEXT")
    _run_migration(c, "ALTER TABLE users ADD COLUMN password_hash TEXT")
    _run_migration(c, "ALTER TABLE users ADD COLUMN assigned_project TEXT")
    _run_migration(c, "ALTER TABLE users ADD COLUMN bench_since TEXT")
    _run_migration(c, "ALTER TABLE users ADD COLUMN daily_rate REAL")
    _run_migration(c, "ALTER TABLE users ADD COLUMN locked_by TEXT DEFAULT NULL")
    conn.commit()

    # Seed users if empty
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        import crypto  # imported here to avoid circular import at module level
        default_hash = crypto.hash_password("password123")
        users = [
            ("EMP-001", "Alex Chen",    "alex@techcorp.com",   "employee", "[]",                                 0,   0, 0, default_hash),
            ("EMP-007", "Priya Sharma", "priya@techcorp.com",  "bench",    '["Java", "Spring", "APIs"]',         4.9, 2, 5, default_hash),
            ("EMP-012", "Ravi Kumar",   "ravi@techcorp.com",   "bench",    '["AWS", "DevOps", "K8s"]',           4.7, 4, 5, default_hash),
            ("EMP-021", "Anita Mehta",  "anita@techcorp.com",  "bench",    '["Python", "ML", "Data"]',           4.8, 1, 5, default_hash),
            ("EMP-034", "Sanjay Kapoor","sanjay@techcorp.com", "bench",    '["Wellness", "HR", "Coach"]',        5.0, 1, 5, default_hash),
            ("HR-001",  "Divya Rao",    "divya@techcorp.com",  "hr",       "[]",                                 0,   0, 0, default_hash),
            ("ADMIN-001","Kiran Bose",  "kiran@techcorp.com",  "admin",    "[]",                                 0,   0, 0, default_hash),
        ]
        c.executemany(
            "INSERT INTO users (id, name, email, role, skills, reputation, workload, max_workload, password_hash) VALUES (?,?,?,?,?,?,?,?,?)",
            users
        )
        conn.commit()
    else:
        # Patch existing users that have no password_hash set
        import crypto
        default_hash = crypto.hash_password("password123")
        c.execute(
            "UPDATE users SET password_hash = ? WHERE password_hash IS NULL OR password_hash = ''",
            (default_hash,)
        )
        conn.commit()

    conn.close()


def _run_migration(cursor, sql: str):
    """Safely run an ALTER TABLE — ignore if column already exists."""
    try:
        cursor.execute(sql)
    except Exception:
        pass


init_db()


# ── User helpers ──────────────────────────────────────────────

def get_user_by_email(email: str):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    conn.close()
    if user:
        return dict(user)
    return None


def get_user_by_id(user_id: str):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    if user:
        d = dict(user)
        d['skills'] = json.loads(d.get('skills') or '[]')
        d.pop('password_hash', None)   # Never leak the hash to callers
        return d
    return None


def create_user(data: dict) -> dict:
    """Create a new user (employee, bench, or hr). Returns the created user."""
    conn = get_db()
    c = conn.cursor()

    role = data.get('role', 'employee')
    # Generate unique ID based on role prefix
    if role == 'bench':
        prefix = 'EMP'
    elif role == 'hr':
        prefix = 'HR'
    elif role == 'admin':
        prefix = 'ADMIN'
    else:
        prefix = 'EMP'

    c.execute("SELECT COUNT(*) FROM users WHERE id LIKE ?||\'-%\'", (prefix,))
    count = c.fetchone()[0]
    new_id = f"{prefix}-{count + 100:03d}"
    # Ensure uniqueness
    while conn.execute("SELECT 1 FROM users WHERE id=?", (new_id,)).fetchone():
        count += 1
        new_id = f"{prefix}-{count + 100:03d}"

    skills = json.dumps(data.get('skills', []))
    now = datetime.now(timezone.utc).isoformat()
    bench_since = now if role == 'bench' else None
    max_workload = 5 if role in ('bench', 'employee') else 10

    import crypto as _crypto
    pwd_hash = _crypto.hash_password(data.get('password', 'demo123'))

    c.execute(
        "INSERT INTO users (id, name, email, role, skills, reputation, workload, max_workload, password_hash, bench_since, daily_rate) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (new_id, data['name'], data['email'], role, skills,
         0.0, 0, max_workload, pwd_hash, bench_since, 3500.0)
    )
    # Insert default status for bench users
    if role == 'bench':
        c.execute(
            "INSERT OR IGNORE INTO expert_status (user_id, is_online, last_active) VALUES (?,?,?)",
            (new_id, 0, now)
        )
    conn.commit()
    user = conn.execute("SELECT * FROM users WHERE id=?", (new_id,)).fetchone()
    conn.close()
    d = dict(user)
    d['skills'] = json.loads(d.get('skills') or '[]')
    d.pop('password_hash', None)
    return d


def get_all_users():
    """Return all users with their online status."""
    conn = get_db()
    users = conn.execute(
        """
        SELECT u.*, COALESCE(es.is_online, 0) AS is_online
        FROM users u
        LEFT JOIN expert_status es ON es.user_id = u.id
        ORDER BY u.id
        """
    ).fetchall()
    conn.close()
    
    results = []
    for u in users:
        d = dict(u)
        d['skills'] = json.loads(d.get('skills') or '[]')
        d.pop('password_hash', None)
        results.append(d)
    return results


def get_bench_experts(online_only: bool = False):
    """
    Return bench experts.
    - online_only=True  → only experts who are online AND not on a project (used by AI routing).
    - online_only=False → all bench experts regardless of status (used by HR BenchPool view).
    """
    conn = get_db()
    if online_only:
        experts = conn.execute(
            """
            SELECT u.*, COALESCE(es.is_online, 0) AS is_online
            FROM users u
            LEFT JOIN expert_status es ON es.user_id = u.id
            WHERE u.role = 'bench'
              AND (u.assigned_project IS NULL OR u.assigned_project = '')
              AND COALESCE(es.is_online, 0) = 1
            """
        ).fetchall()
    else:
        experts = conn.execute(
            """
            SELECT u.*, COALESCE(es.is_online, 0) AS is_online
            FROM users u
            LEFT JOIN expert_status es ON es.user_id = u.id
            WHERE u.role = 'bench'
            """
        ).fetchall()
    conn.close()
    results = []
    for e in experts:
        d = dict(e)
        d['skills'] = json.loads(d.get('skills') or '[]')
        d.pop('password_hash', None)
        results.append(d)
    return results


# ── Query helpers ─────────────────────────────────────────────

def add_query(query_data: dict):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM queries")
    q_id = f"Q-{c.fetchone()[0] + 1000}"
    created_at = datetime.now(timezone.utc).isoformat()

    c.execute(
        '''INSERT INTO queries
           (id, title, description, type, priority, anonymous, status, created_at, sender_id)
           VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?, ?)''',
        (
            q_id,
            query_data['title'],
            query_data['description'],
            query_data['type'],
            query_data['priority'],
            query_data['anonymous'],
            created_at,
            query_data.get('sender_id'),   # Fix #10: store actual sender (hashed if anon)
        )
    )
    conn.commit()
    res = conn.execute("SELECT * FROM queries WHERE id=?", (q_id,)).fetchone()
    conn.close()
    return dict(res)


def update_query(q_id: str, updates: dict):
    # Fix #12: Only allow whitelisted column names
    safe_updates = {k: v for k, v in updates.items() if k in ALLOWED_QUERY_COLUMNS}
    if not safe_updates:
        # Nothing valid to update — just return the current record
        conn = get_db()
        res = conn.execute("SELECT * FROM queries WHERE id=?", (q_id,)).fetchone()
        conn.close()
        return dict(res) if res else {}

    conn = get_db()
    c = conn.cursor()
    set_clause = ", ".join([f"{k} = ?" for k in safe_updates.keys()])
    values = []
    for k, v in safe_updates.items():
        if isinstance(v, (dict, list)):
            values.append(json.dumps(v))
        else:
            values.append(v)
    values.append(q_id)

    c.execute(f"UPDATE queries SET {set_clause} WHERE id=?", values)
    conn.commit()
    res = conn.execute("SELECT * FROM queries WHERE id=?", (q_id,)).fetchone()
    conn.close()
    return _parse_query(dict(res))


def get_query_by_id(query_id: str):
    """Return a single query by ID."""
    conn = get_db()
    row = conn.execute("SELECT * FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    return _parse_query(dict(row)) if row else None


def get_queries():
    """Return all queries (HR/Admin view)."""
    conn = get_db()
    queries = conn.execute("SELECT * FROM queries ORDER BY created_at DESC").fetchall()
    conn.close()
    return [_parse_query(dict(q)) for q in queries]


def get_queries_masked_for_hr(queries: list) -> list:
    """
    For HR/Admin: mask sensitive fields on anonymous/mental queries.
    They can see status, type, assigned_to, created_at — but NOT sender, title, or description.
    """
    masked = []
    for q in queries:
        is_sensitive = q.get('anonymous') or q.get('type') == 'mental'
        if is_sensitive:
            q = dict(q)  # copy
            q['sender_id'] = 'PROTECTED'
            q['title'] = '🔐 Confidential Query'
            q['description'] = 'This query is anonymous. Content is confidential.'
            q['_chat_restricted'] = True
        masked.append(q)
    return masked


def get_queries_for_employee(emp_id: str):
    """Fix #6: Return only queries submitted by the given employee (by sender_id)."""
    hashed = __import__('crypto').hash_identity(emp_id)
    conn = get_db()
    # Match either the plain emp_id (non-anon queries) or its hash (anon queries)
    queries = conn.execute(
        "SELECT * FROM queries WHERE sender_id = ? OR sender_id = ? ORDER BY created_at DESC",
        (emp_id, hashed)
    ).fetchall()
    conn.close()
    return [_parse_query(dict(q)) for q in queries]


def get_queries_for_bench(expert_id: str):
    conn = get_db()
    queries = conn.execute(
        "SELECT * FROM queries WHERE assigned_to = ? ORDER BY created_at DESC",
        (expert_id,)
    ).fetchall()
    conn.close()
    results = []
    for q in queries:
        d = _parse_query(dict(q))
        # Parse bench_ai_analysis if present
        if d.get('bench_ai_analysis') and isinstance(d['bench_ai_analysis'], str):
            try:
                d['bench_ai_analysis'] = json.loads(d['bench_ai_analysis'])
            except Exception:
                pass
        results.append(d)
    return results


def _parse_query(d: dict) -> dict:
    if d.get('ai_analysis'):
        try:
            d['ai_analysis'] = json.loads(d['ai_analysis'])
        except Exception:
            pass
    if d.get('attachments'):
        try:
            d['attachments'] = json.loads(d['attachments'])
        except Exception:
            pass
    return d


# Fix #15: Calculate real average response time from resolved queries
def get_avg_response_time() -> str:
    conn = get_db()
    rows = conn.execute(
        "SELECT created_at, resolved_at FROM queries WHERE resolved_at IS NOT NULL"
    ).fetchall()
    conn.close()
    if not rows:
        return "N/A"
    total_seconds = 0
    count = 0
    for row in rows:
        try:
            created = datetime.fromisoformat(row[0])
            resolved = datetime.fromisoformat(row[1])
            diff = (resolved - created).total_seconds()
            if diff > 0:
                total_seconds += diff
                count += 1
        except Exception:
            pass
    if count == 0:
        return "N/A"
    avg_hours = total_seconds / count / 3600
    if avg_hours < 1:
        return f"{int(avg_hours * 60)}m"
    return f"{avg_hours:.1f}h"


# ── Chat helpers ──────────────────────────────────────────────

def add_chat_message(query_id: str, sender_id: str, sender_role: str, message: str):
    conn = get_db()
    c = conn.cursor()
    created_at = datetime.now(timezone.utc).isoformat()
    c.execute(
        '''INSERT INTO chat_messages (query_id, sender_id, sender_role, message, created_at)
           VALUES (?, ?, ?, ?, ?)''',
        (query_id, sender_id, sender_role, message, created_at)
    )
    conn.commit()
    message_id = c.lastrowid
    res = conn.execute("SELECT * FROM chat_messages WHERE id=?", (message_id,)).fetchone()
    conn.close()
    return dict(res)


def get_chat_messages(query_id: str):
    conn = get_db()
    messages = conn.execute(
        "SELECT * FROM chat_messages WHERE query_id=? ORDER BY created_at ASC",
        (query_id,)
    ).fetchall()
    conn.close()
    return [dict(m) for m in messages]


# ── Expert Status helpers ─────────────────────────────────────

def update_expert_status(user_id: str, is_online: bool):
    conn = get_db()
    c = conn.cursor()
    last_active = datetime.now(timezone.utc).isoformat()
    c.execute(
        '''INSERT OR REPLACE INTO expert_status (user_id, is_online, last_active)
           VALUES (?, ?, ?)''',
        (user_id, is_online, last_active)
    )
    conn.commit()
    conn.close()


def get_expert_status(user_id: str):
    conn = get_db()
    status = conn.execute(
        "SELECT * FROM expert_status WHERE user_id=?", (user_id,)
    ).fetchone()
    conn.close()
    if status:
        return dict(status)
    return {"user_id": user_id, "is_online": False, "last_active": None}


def get_all_expert_status():
    conn = get_db()
    statuses = conn.execute("SELECT * FROM expert_status").fetchall()
    conn.close()
    return [dict(s) for s in statuses]


# ── Auto-escalation helpers ───────────────────────────────────

def get_stale_queries(hours: int = 24):
    from datetime import timedelta
    conn = get_db()
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
    queries = conn.execute(
        '''SELECT * FROM queries
           WHERE status = 'ASSIGNED'
           AND created_at < ?
           AND (escalated_at IS NULL OR escalated_at = '')''',
        (cutoff,)
    ).fetchall()
    conn.close()
    return [_parse_query(dict(q)) for q in queries]


def auto_escalate_query(query_id: str):
    conn = get_db()
    c = conn.cursor()
    escalated_at = datetime.now(timezone.utc).isoformat()
    c.execute(
        "UPDATE queries SET status = 'ESCALATED', escalated_at = ? WHERE id = ?",
        (escalated_at, query_id)
    )
    conn.commit()
    res = conn.execute("SELECT * FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    return dict(res)


# ── Attachment helpers ────────────────────────────────────────

def add_attachment(query_id: str, filename: str, file_path: str):
    conn = get_db()
    c = conn.cursor()
    res = conn.execute("SELECT attachments FROM queries WHERE id=?", (query_id,)).fetchone()
    attachments = []
    if res and res[0]:
        try:
            attachments = json.loads(res[0])
        except Exception:
            pass
    attachments.append({
        "filename": filename,
        "path": file_path,
        "uploaded_at": datetime.now(timezone.utc).isoformat()
    })
    c.execute(
        "UPDATE queries SET attachments = ? WHERE id=?",
        (json.dumps(attachments), query_id)
    )
    conn.commit()
    conn.close()
    return attachments


def get_attachments(query_id: str):
    conn = get_db()
    res = conn.execute("SELECT attachments FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    if res and res[0]:
        try:
            return json.loads(res[0])
        except Exception:
            return []
    return []


# ── Cost & Utilization helpers ────────────────────────────────

def get_bench_cost_report():
    """Returns daily bench burn rate and per-expert cost breakdown."""
    conn = get_db()
    experts = conn.execute(
        "SELECT id, name, daily_rate, bench_since, assigned_project, workload FROM users WHERE role='bench'"
    ).fetchall()
    conn.close()

    report = []
    total_daily_burn = 0
    for e in experts:
        e = dict(e)
        rate = e.get('daily_rate') or 3500
        on_bench = not e.get('assigned_project')
        if on_bench:
            total_daily_burn += rate
        bench_days = 0
        if on_bench and e.get('bench_since'):
            try:
                since = datetime.fromisoformat(e['bench_since'])
                if since.tzinfo is None:
                    since = since.replace(tzinfo=timezone.utc)
                bench_days = (datetime.now(timezone.utc) - since).days
            except Exception:
                pass
        report.append({
            'id': e['id'],
            'name': e['name'],
            'daily_rate': rate,
            'monthly_cost': rate * 22,
            'on_bench': on_bench,
            'bench_days': bench_days,
            'cost_so_far': rate * bench_days,
            'workload': e.get('workload', 0),
        })

    return {
        'experts': report,
        'total_daily_burn': total_daily_burn,
        'total_monthly_projected': total_daily_burn * 22,
    }


def get_sla_breaches():
    """Return queries that have passed their SLA deadline and are still unresolved."""
    conn = get_db()
    queries = conn.execute(
        """SELECT * FROM queries
           WHERE sla_deadline IS NOT NULL
             AND sla_deadline != ''
             AND status NOT LIKE '%RESOLV%'
             AND status NOT LIKE '%ESCALAT%'
           ORDER BY sla_deadline ASC"""
    ).fetchall()
    conn.close()
    now = datetime.now(timezone.utc).isoformat()
    breached = []
    for q in queries:
        d = _parse_query(dict(q))
        if d.get('sla_deadline', '') < now:
            breached.append(d)
    return breached


def get_utilization_report():
    """Returns per-expert utilization %. Utilization = days on project / total bench days."""
    conn = get_db()
    experts = conn.execute(
        "SELECT id, name, workload, max_workload, bench_since, assigned_project, reputation FROM users WHERE role='bench'"
    ).fetchall()
    queries = conn.execute("SELECT assigned_to, status FROM queries").fetchall()
    conn.close()

    query_counts = {}
    resolved_counts = {}
    for q in queries:
        q = dict(q)
        eid = q.get('assigned_to')
        if eid:
            query_counts[eid] = query_counts.get(eid, 0) + 1
            if (q.get('status', '').upper().startswith('RESOLV')):
                resolved_counts[eid] = resolved_counts.get(eid, 0) + 1

    result = []
    for e in experts:
        e = dict(e)
        total_assigned = query_counts.get(e['id'], 0)
        total_resolved = resolved_counts.get(e['id'], 0)
        # Utilization: if on project = 100%, else based on workload ratio
        if e.get('assigned_project'):
            util_pct = 100
        elif e.get('max_workload', 0) > 0:
            util_pct = round((e.get('workload', 0) / e['max_workload']) * 100)
        else:
            util_pct = 0
        status = 'green' if util_pct >= 75 else ('yellow' if util_pct >= 40 else 'red')
        result.append({
            'id': e['id'],
            'name': e['name'],
            'utilization_pct': util_pct,
            'status': status,
            'total_queries': total_assigned,
            'resolved': total_resolved,
            'reputation': e.get('reputation', 0),
            'on_project': bool(e.get('assigned_project')),
        })
    return result


def rate_query(query_id: str, rating: int, expert_id: str):
    """Record a rating (1-5) for a resolved query and update the expert's reputation."""
    now = datetime.now(timezone.utc).isoformat()
    conn = get_db()
    conn.execute(
        "UPDATE queries SET rating = ?, rated_at = ? WHERE id = ?",
        (rating, now, query_id)
    )
    # Recalculate expert reputation as average of all rated queries
    rows = conn.execute(
        "SELECT rating FROM queries WHERE assigned_to = ? AND rating IS NOT NULL",
        (expert_id,)
    ).fetchall()
    if rows:
        avg = round(sum(r[0] for r in rows) / len(rows), 2)
        conn.execute("UPDATE users SET reputation = ? WHERE id = ?", (avg, expert_id))
    conn.commit()
    conn.close()
    return {"query_id": query_id, "rating": rating}


def assign_escalation_owner(query_id: str, owner_id: str):
    conn = get_db()
    conn.execute("UPDATE queries SET escalation_owner = ? WHERE id = ?", (owner_id, query_id))
    conn.commit()
    res = conn.execute("SELECT * FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    return _parse_query(dict(res)) if res else {}


# ── Project CRUD helpers ──────────────────────────────────────

def get_projects():
    conn = get_db()
    rows = conn.execute("SELECT * FROM projects ORDER BY start_date ASC").fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        if d.get('skills_required'):
            try:
                d['skills_required'] = json.loads(d['skills_required'])
            except Exception:
                pass
        result.append(d)
    return result


def add_project(data: dict):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM projects")
    pid = f"PRJ-{c.fetchone()[0] + 1:03d}"
    now = datetime.now(timezone.utc).isoformat()
    skills = json.dumps(data.get('skills_required', []))
    c.execute(
        "INSERT INTO projects (id, name, client, start_date, end_date, skills_required, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
        (pid, data['name'], data.get('client', ''), data.get('start_date', ''),
         data.get('end_date', ''), skills, data.get('status', 'upcoming'), now)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
    conn.close()
    return dict(row)


def assign_expert_to_project(project_id: str, expert_id: str):
    conn = get_db()
    conn.execute("UPDATE projects SET assigned_expert = ?, status = 'active' WHERE id = ?", (expert_id, project_id))
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("UPDATE users SET assigned_project = ?, bench_since = NULL WHERE id = ?", (project_id, expert_id))
    conn.commit()
    row = conn.execute("SELECT * FROM projects WHERE id=?", (project_id,)).fetchone()
    conn.close()
    return dict(row) if row else {}
