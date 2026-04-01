import sqlite3
import json
from datetime import datetime
import os

DB_FILE = "benchai.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    # Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        role TEXT,
        skills TEXT,
        reputation REAL,
        workload INTEGER,
        max_workload INTEGER
    )''')
    
    # Queries Table - add escalated_at for auto-escalation tracking
    c.execute('''CREATE TABLE IF NOT EXISTS queries (
        id TEXT PRIMARY KEY,
        title TEXT,
        description TEXT,
        type TEXT,
        priority TEXT,
        anonymous BOOLEAN,
        status TEXT,
        created_at TEXT,
        assigned_to TEXT,
        ai_analysis TEXT,
        log_signature TEXT,
        resolution TEXT,
        escalated_at TEXT,
        attachments TEXT
    )''')
    
    # Add new columns if table exists (for migration)
    try:
        c.execute("ALTER TABLE queries ADD COLUMN escalated_at TEXT")
    except:
        pass
    try:
        c.execute("ALTER TABLE queries ADD COLUMN attachments TEXT")
    except:
        pass
    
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
    
    # Expert Status Table - for online/offline tracking
    c.execute('''CREATE TABLE IF NOT EXISTS expert_status (
        user_id TEXT PRIMARY KEY,
        is_online BOOLEAN DEFAULT 0,
        last_active TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    
    # Seed Data
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        users = [
            ("EMP-001", "Alex Chen", "alex@techcorp.com", "employee", "[]", 0, 0, 0),
            ("EMP-007", "Priya Sharma", "priya@techcorp.com", "bench", '["Java", "Spring", "APIs"]', 4.9, 2, 5),
            ("EMP-012", "Ravi Kumar", "ravi@techcorp.com", "bench", '["AWS", "DevOps", "K8s"]', 4.7, 4, 5),
            ("EMP-021", "Anita Mehta", "anita@techcorp.com", "bench", '["Python", "ML", "Data"]', 4.8, 1, 5),
            ("EMP-034", "Sanjay Kapoor", "sanjay@techcorp.com", "bench", '["Wellness", "HR", "Coach"]', 5.0, 1, 5),
            ("HR-001", "Divya Rao", "divya@techcorp.com", "hr", "[]", 0, 0, 0),
            ("ADMIN-001", "Kiran Bose", "kiran@techcorp.com", "admin", "[]", 0, 0, 0)
        ]
        c.executemany("INSERT INTO users VALUES (?,?,?,?,?,?,?,?)", users)
        conn.commit()
    conn.close()

init_db()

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
        d['skills'] = json.loads(d['skills'])
        return d
    return None

def get_bench_experts():
    conn = get_db()
    experts = conn.execute("SELECT * FROM users WHERE role='bench'").fetchall()
    conn.close()
    
    results = []
    for e in experts:
        d = dict(e)
        d['skills'] = json.loads(d['skills'])
        results.append(d)
    return results

def add_query(query_data: dict):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM queries")
    q_id = f"Q-{c.fetchone()[0] + 1000}"
    
    created_at = datetime.utcnow().isoformat()
    c.execute('''INSERT INTO queries (id, title, description, type, priority, anonymous, status, created_at)
                 VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)''', 
              (q_id, query_data['title'], query_data['description'], query_data['type'], 
               query_data['priority'], query_data['anonymous'], created_at))
    conn.commit()
    
    res = conn.execute("SELECT * FROM queries WHERE id=?", (q_id,)).fetchone()
    conn.close()
    return dict(res)

def update_query(q_id: str, updates: dict):
    conn = get_db()
    c = conn.cursor()
    
    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
    values = []
    for k, v in updates.items():
        if isinstance(v, dict):
            values.append(json.dumps(v))
        else:
            values.append(v)
            
    values.append(q_id)
    
    c.execute(f"UPDATE queries SET {set_clause} WHERE id=?", values)
    conn.commit()
    
    res = conn.execute("SELECT * FROM queries WHERE id=?", (q_id,)).fetchone()
    conn.close()
    return dict(res)

def get_queries():
    conn = get_db()
    queries = conn.execute("SELECT * FROM queries ORDER BY created_at DESC").fetchall()
    conn.close()
    
    results = []
    for q in queries:
        d = dict(q)
        if d.get('ai_analysis'):
            try:
                d['ai_analysis'] = json.loads(d['ai_analysis'])
            except:
                pass
        results.append(d)
    return results

def add_chat_message(query_id: str, sender_id: str, sender_role: str, message: str):
    conn = get_db()
    c = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    c.execute('''INSERT INTO chat_messages (query_id, sender_id, sender_role, message, created_at)
                 VALUES (?, ?, ?, ?, ?)''',
              (query_id, sender_id, sender_role, message, created_at))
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

# Expert Status Functions

def update_expert_status(user_id: str, is_online: bool):
    conn = get_db()
    c = conn.cursor()
    last_active = datetime.utcnow().isoformat()
    c.execute('''INSERT OR REPLACE INTO expert_status (user_id, is_online, last_active)
                 VALUES (?, ?, ?)''', (user_id, is_online, last_active))
    conn.commit()
    conn.close()

def get_expert_status(user_id: str):
    conn = get_db()
    status = conn.execute("SELECT * FROM expert_status WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if status:
        return dict(status)
    return {"user_id": user_id, "is_online": False, "last_active": None}

def get_all_expert_status():
    conn = get_db()
    statuses = conn.execute("SELECT * FROM expert_status").fetchall()
    conn.close()
    return [dict(s) for s in statuses]

def get_stale_queries(hours: int = 24):
    """Get queries that have been assigned but not resolved for X hours."""
    conn = get_db()
    from datetime import timedelta
    cutoff = (datetime.utcnow() - timedelta(hours=hours)).isoformat()
    
    queries = conn.execute('''
        SELECT * FROM queries 
        WHERE status = 'ASSIGNED' 
        AND created_at < ?
        AND (escalated_at IS NULL OR escalated_at = '')
    ''', (cutoff,)).fetchall()
    conn.close()
    
    results = []
    for q in queries:
        d = dict(q)
        if d.get('ai_analysis'):
            try:
                d['ai_analysis'] = json.loads(d['ai_analysis'])
            except:
                pass
        if d.get('attachments'):
            try:
                d['attachments'] = json.loads(d['attachments'])
            except:
                pass
        results.append(d)
    return results

def auto_escalate_query(query_id: str):
    """Mark query as auto-escalated."""
    conn = get_db()
    c = conn.cursor()
    escalated_at = datetime.utcnow().isoformat()
    c.execute('''UPDATE queries SET status = 'ESCALATED', escalated_at = ? WHERE id = ?''',
              (escalated_at, query_id))
    conn.commit()
    
    # Fetch updated query
    res = conn.execute("SELECT * FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    return dict(res)

def add_attachment(query_id: str, filename: str, file_path: str):
    """Add file attachment to query."""
    conn = get_db()
    c = conn.cursor()
    
    # Get existing attachments
    res = conn.execute("SELECT attachments FROM queries WHERE id=?", (query_id,)).fetchone()
    attachments = []
    if res and res[0]:
        try:
            attachments = json.loads(res[0])
        except:
            pass
    
    # Add new attachment
    attachments.append({
        "filename": filename,
        "path": file_path,
        "uploaded_at": datetime.utcnow().isoformat()
    })
    
    c.execute("UPDATE queries SET attachments = ? WHERE id=?",
              (json.dumps(attachments), query_id))
    conn.commit()
    conn.close()
    return attachments

def get_attachments(query_id: str):
    """Get attachments for a query."""
    conn = get_db()
    res = conn.execute("SELECT attachments FROM queries WHERE id=?", (query_id,)).fetchone()
    conn.close()
    
    if res and res[0]:
        try:
            return json.loads(res[0])
        except:
            return []
    return []
