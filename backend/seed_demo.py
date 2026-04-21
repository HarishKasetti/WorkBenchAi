#!/usr/bin/env python3
"""
seed_demo.py  —  Populates benchai.db with rich, realistic demo data.

Run from the backend directory (with venv active):
    python seed_demo.py

All accounts use password:  demo123
"""

import sqlite3
import json
import os
import sys
import datetime

import bcrypt  # only dependency needed — pip install bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "benchai.db")
DEMO_PWD = "demo123"


def hash_password(plain: str) -> str:
    """Hash a password with bcrypt (same algorithm used by crypto.py)."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def ts(hours_ago: float = 0, minutes_ago: float = 0) -> str:
    """Return an ISO-8601 UTC timestamp, optionally offset into the past."""
    t = datetime.datetime.utcnow() - datetime.timedelta(
        hours=hours_ago, minutes=minutes_ago
    )
    return t.isoformat()


# ── open DB ───────────────────────────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
c = conn.cursor()

print("🌱  Seeding demo data into", DB_PATH)
print("    Clearing existing data…")

c.executescript("""
DELETE FROM chat_messages;
DELETE FROM queries;
DELETE FROM expert_status;
DELETE FROM users;
""")

# ─────────────────────────────────────────────────────────────────────────────
# USERS
# (id, name, email, role, skills_json, reputation, workload, max_workload, pwd_hash)
# ─────────────────────────────────────────────────────────────────────────────
pwd = hash_password(DEMO_PWD)

USERS = [
    # ── Employees ──────────────────────────────────────────────────────────
    ("EMP-001", "Alex Chen",       "alex@techcorp.com",   "employee",
     '["Python", "React", "SQL"]',                           0, 0, 5),
    ("EMP-002", "Riya Mehta",      "riya@techcorp.com",   "employee",
     '["Java", "Angular"]',                                  0, 0, 5),
    ("EMP-003", "Vikram Singh",    "vikram@techcorp.com",  "employee",
     '["Node.js", "MongoDB"]',                               0, 0, 5),
    ("EMP-004", "Nisha Agarwal",   "nisha@techcorp.com",   "employee",
     '["Mobile", "Flutter"]',                                0, 0, 5),

    # ── Bench Experts ──────────────────────────────────────────────────────
    ("EMP-007", "Priya Sharma",    "priya@techcorp.com",  "bench",
     '["Java", "Spring Boot", "Microservices", "PostgreSQL"]', 4.9, 2, 5),
    ("EMP-012", "Rahul Gupta",     "rahul@techcorp.com",  "bench",
     '["React", "TypeScript", "Node.js", "Performance"]',     4.7, 1, 5),
    ("EMP-021", "Sonia Patel",     "sonia@techcorp.com",  "bench",
     '["Python", "Machine Learning", "Django", "Data"]',      4.8, 3, 5),
    ("EMP-034", "Arjun Nair",      "arjun@techcorp.com",  "bench",
     '["DevOps", "Kubernetes", "Docker", "AWS", "CI/CD"]',    4.6, 0, 5),
    ("EMP-042", "Meera Iyer",      "meera@techcorp.com",  "bench",
     '["Wellness", "Coaching", "HR", "Mental Health"]',       5.0, 1, 5),

    # ── HR ─────────────────────────────────────────────────────────────────
    ("HR-001",   "Divya Rao",      "hr@techcorp.com",     "hr",
     '[]',                                                    0, 0, 10),

    # ── Admin ──────────────────────────────────────────────────────────────
    ("ADMIN-001","Kiran Bose",     "admin@techcorp.com",  "admin",
     '[]',                                                    0, 0, 10),
]

c.executemany(
    "INSERT INTO users (id, name, email, role, skills, reputation, workload, max_workload, password_hash, assigned_project, bench_since) "
    "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
    [
        (u[0], u[1], u[2], u[3], u[4], u[5], u[6], u[7], pwd,
         'Project Phoenix' if u[0] == 'EMP-034' else None,
         # bench_since: simulate how long each expert has been on bench
         None if u[0] == 'EMP-034' else  # on project, no bench_since
         ts(hours_ago=24*3)  if u[0] == 'EMP-007' else   # 3 days on bench
         ts(hours_ago=24*7)  if u[0] == 'EMP-012' else   # 7 days on bench
         ts(hours_ago=24*21) if u[0] == 'EMP-021' else   # 21 days (critical ⚠️)
         ts(hours_ago=24*1)  if u[0] == 'EMP-042' else   # 1 day on bench
         None  # non-bench users
        )
        for u in USERS
    ]
)

# ── Expert online/offline status ──────────────────────────────────────────────
STATUSES = [
    ("EMP-007", 1),   # Priya  — online
    ("EMP-012", 1),   # Rahul  — online
    ("EMP-021", 1),   # Sonia  — online
    ("EMP-034", 0),   # Arjun  — offline
    ("EMP-042", 1),   # Meera  — online
]
c.executemany(
    "INSERT INTO expert_status (user_id, is_online, last_active) VALUES (?,?,?)",
    [(uid, online, ts()) for uid, online in STATUSES]
)

# ─────────────────────────────────────────────────────────────────────────────
# QUERIES
# ─────────────────────────────────────────────────────────────────────────────
QUERIES = [
    # ── Q-001  HIGH  Tech  IN CHAT SESSION ────────────────────────────────
    {
        "id": "Q-001",
        "title": "Spring Boot service not connecting to PostgreSQL in staging",
        "description": (
            "My Spring Boot application fails to connect to PostgreSQL in the staging environment. "
            "I get HikariCP timeout errors after about 30 seconds. This is blocking our release "
            "scheduled for tomorrow. The logs show 'HikariPool-1 - Connection is not available, "
            "request timed out after 30001ms'. Strangely, the same config works perfectly in dev."
        ),
        "type": "tech", "priority": "high",
        "status": "IN CHAT SESSION",
        "sender_id": "EMP-001", "assigned_to": "EMP-007", "anonymous": 0,
        "ai_analysis": json.dumps({
            "type": "tech", "priority": "high", "sentiment": "frustrated",
            "suggested_skills": ["Java", "Spring Boot", "PostgreSQL"],
            "confidence": 0.94
        }),
        "sla_deadline": ts(hours_ago=-4), "rating": None, "rated_at": None, "escalation_owner": None
    },

    {
        "id": "Q-002",
        "title": "React component causes infinite re-renders and page freeze",
        "description": (
            "My dashboard component is causing severe performance issues. The useEffect hook "
            "triggers infinite re-renders when I update state from inside it. The page becomes "
            "completely unresponsive after 30–60 seconds of use. I have tried adding a dependency "
            "array but it still happens. Using React 18 with Redux Toolkit."
        ),
        "type": "tech", "priority": "medium",
        "status": "ASSIGNED TO BENCH",
        "sender_id": "EMP-002", "assigned_to": "EMP-012", "anonymous": 0,
        "ai_analysis": json.dumps({
            "type": "tech", "priority": "medium", "sentiment": "neutral",
            "suggested_skills": ["React", "Performance Profiling"],
            "confidence": 0.88
        }),
        "sla_deadline": ts(hours_ago=-8), "rating": None, "rated_at": None, "escalation_owner": None
    },

    {
        "id": "Q-003",
        "title": "Experiencing mounting workplace stress and burnout",
        "description": (
            "I have been feeling completely overwhelmed by project deadlines and team dynamics. "
            "The constant pressure is affecting my sleep — I am getting only 4–5 hours a night. "
            "I find it hard to focus during the day and I dread opening my laptop on weekends. "
            "I would appreciate guidance on managing this before it gets worse."
        ),
        "type": "mental", "priority": "high",
        "status": "IN CHAT SESSION",
        "sender_id": "EMP-003", "assigned_to": "EMP-042", "anonymous": 1,
        "ai_analysis": json.dumps({
            "type": "mental", "priority": "high", "sentiment": "anxious",
            "suggested_skills": ["Wellness", "Stress Management"],
            "confidence": 0.95
        }),
        "sla_deadline": ts(hours_ago=2), "rating": None, "rated_at": None, "escalation_owner": None
    },

    {
        "id": "Q-004",
        "title": "Training needed on Kubernetes and CI/CD pipelines",
        "description": (
            "Our team is migrating to Kubernetes but none of us have real hands-on experience. "
            "I need structured guidance on setting up CI/CD pipelines, Helm charts, rolling updates, "
            "and best practices for container orchestration. Ideally looking for a 2–3 session walkthrough."
        ),
        "type": "training", "priority": "low",
        "status": "RESOLVED",
        "sender_id": "EMP-001", "assigned_to": "EMP-034", "anonymous": 0,
        "resolution": "Check the internal wiki under /kubernetes-onboarding. There is a 3-part video series. Start with part 1 on Pods vs Deployments.",
        "resolved_at": ts(hours_ago=2),
        "ai_analysis": json.dumps({
            "type": "training", "priority": "low", "sentiment": "neutral",
            "suggested_skills": ["Kubernetes", "DevOps"],
            "confidence": 0.91
        }),
        "sla_deadline": ts(hours_ago=-24), "rating": 5, "rated_at": ts(hours_ago=1), "escalation_owner": None
    },

    {
        "id": "Q-005",
        "title": "ML model accuracy dropped from 87% to 62% post pipeline change",
        "description": (
            "After updating our ETL pipeline last week, our recommendation model's accuracy "
            "dropped drastically from 87% to 62%. I suspect feature drift or silent data schema "
            "changes but I am unsure where to start debugging. The model is a gradient boosting "
            "classifier trained on 6 months of click-stream data. Re-training on new data did "
            "not help. The pipeline runs on Apache Spark on AWS EMR."
        ),
        "type": "tech", "priority": "high",
        "status": "ESCALATED TIER 3",
        "sender_id": "EMP-002", "assigned_to": "EMP-021", "anonymous": 0,
        "escalated_at": ts(hours_ago=2),
        "escalation_owner": "ADMIN-001",
        "ai_analysis": json.dumps({
            "type": "tech", "priority": "high", "sentiment": "urgent",
            "suggested_skills": ["Machine Learning", "Python", "Data Engineering", "Apache Spark"],
            "confidence": 0.95
        }),
        "sla_deadline": ts(hours_ago=-2), "rating": None, "rated_at": None
    },

    {
        "id": "Q-006",
        "title": "AWS bill up 40% — need help identifying cost drivers",
        "description": (
            "Our AWS bill increased by 40% this quarter without any significant traffic growth. "
            "Main suspects are S3 bucket lifecycle rules and a runaway Lambda function that was "
            "accidentally set to unlimited concurrency. Need help using Cost Explorer and Trusted "
            "Advisor to identify root causes and set up billing alerts."
        ),
        "type": "tech", "priority": "medium",
        "status": "PENDING AI REVIEW",
        "sender_id": "EMP-003", "assigned_to": None, "anonymous": 0,
        "ai_analysis": None,
        "sla_deadline": ts(hours_ago=-8), "rating": None, "rated_at": None, "escalation_owner": None
    },

    {
        "id": "Q-007",
        "title": "Dealing with imposter syndrome after promotion to senior engineer",
        "description": (
            "I was recently promoted to senior engineer but I constantly feel like I do not "
            "deserve it. I second-guess every technical decision, avoid sharing ideas in meetings "
            "because I fear being exposed, and spend hours over-engineering simple tasks to hide "
            "perceived inadequacy. I would appreciate advice on overcoming this."
        ),
        "type": "mental", "priority": "medium",
        "status": "RESOLVED",
        "sender_id": "EMP-004", "assigned_to": "EMP-042", "anonymous": 1,
        "resolution": "Provided strategies for managing imposter syndrome and overcoming feeling inadequate as a new senior engineer.",
        "resolved_at": ts(hours_ago=24),
        "ai_analysis": json.dumps({
            "type": "mental", "priority": "medium", "sentiment": "insecure",
            "suggested_skills": ["Wellness", "Coaching"],
            "confidence": 0.90
        }),
        "sla_deadline": ts(hours_ago=-8), "rating": 4, "rated_at": ts(hours_ago=23), "escalation_owner": None
    },

    {
        "id": "Q-008",
        "title": "Looking for guidance on writing effective unit tests in Python",
        "description": (
            "I have been writing code for 2 years but my test coverage is very low because "
            "I do not know how to structure unit tests properly. I need help understanding "
            "pytest fixtures, mocking with unittest.mock, and how to test async functions. "
            "Our codebase uses FastAPI and SQLAlchemy."
        ),
        "type": "training", "priority": "low",
        "status": "ASSIGNED TO BENCH",
        "sender_id": "EMP-004", "assigned_to": "EMP-021", "anonymous": 0,
        "ai_analysis": json.dumps({
            "type": "training", "priority": "low", "sentiment": "curious",
            "suggested_skills": ["Python", "pytest", "Testing"],
            "confidence": 0.85
        }),
        "sla_deadline": ts(hours_ago=-24), "rating": None, "rated_at": None, "escalation_owner": None
    },
]

c.executemany(
    "INSERT INTO queries (id, title, description, type, priority, status, created_at, sender_id, assigned_to, anonymous, ai_analysis, resolution, resolved_at, escalated_at, sla_deadline, rating, rated_at, escalation_owner) "
    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
    [(
        q["id"], q["title"], q["description"], q["type"], q["priority"], q["status"],
        ts(hours_ago=index * 1.5 + 4),
        q["sender_id"], q["assigned_to"], q.get("anonymous", 0),
        q.get("ai_analysis"), q.get("resolution"), q.get("resolved_at"), q.get("escalated_at"), q.get("sla_deadline"), q.get("rating"), q.get("rated_at"), q.get("escalation_owner")
    ) for index, q in enumerate(QUERIES)]
)

c.executescript("""
DELETE FROM projects;
""")
c.executemany(
    "INSERT INTO projects (id, name, client, start_date, end_date, skills_required, status, assigned_expert, created_at) "
    "VALUES (?,?,?,?,?,?,?,?,?)",
    [
        ("PRJ-001", "Project Phoenix", "TechCorp Internal", "2026-05-01", "2026-11-01", '["DevOps", "AWS", "Kubernetes"]', "active", "EMP-034", ts(hours_ago=240)),
        ("PRJ-002", "Mobile App Redesign", "Acme Retail", "2026-05-15", "2026-08-30", '["React Native", "UX/UI"]', "upcoming", None, ts(hours_ago=72)),
        ("PRJ-003", "Legacy Migration", "Global Bank", "2026-06-01", "2027-01-15", '["Java", "Spring Boot", "Oracle"]', "upcoming", None, ts(hours_ago=48)),
    ]
)

# ─────────────────────────────────────────────────────────────────────────────
# CHAT MESSAGES
# (query_id, sender_id, sender_role, message, created_at)
# ─────────────────────────────────────────────────────────────────────────────

def insert_chat(query_id, messages):
    """messages = list of (sender_id, sender_role, message_text, hours_ago, minutes_ago)"""
    for sender_id, sender_role, message, ha, ma in messages:
        c.execute(
            "INSERT INTO chat_messages (query_id, sender_id, sender_role, message, created_at) "
            "VALUES (?,?,?,?,?)",
            (query_id, sender_id, sender_role, message, ts(ha, ma))
        )


# ── Q-001  Alex ↔ Priya  (Spring Boot / PostgreSQL) ─────────────────────────
insert_chat("Q-001", [
    ("EMP-001", "employee",
     "Hi Priya! I have been getting HikariCP connection timeout errors in our staging environment. "
     "The logs say 'Connection is not available, request timed out after 30001ms'. This is blocking "
     "our release tomorrow 😬",
     3, 0),
    ("EMP-007", "bench",
     "Hello Alex! I can see this is urgent — let us get this sorted quickly. "
     "Can you share your HikariCP config from application.properties? "
     "Specifically the spring.datasource.hikari.* settings.",
     2, 55),
    ("EMP-001", "employee",
     "Sure! Here is what I have:\n"
     "  spring.datasource.hikari.connectionTimeout=30000\n"
     "  spring.datasource.hikari.maximumPoolSize=10\n"
     "  spring.datasource.hikari.idleTimeout=600000\n"
     "  spring.datasource.url=jdbc:postgresql://staging-db:5432/appdb",
     2, 52),
    ("EMP-007", "bench",
     "Found it! Your connectionTimeout is 30000 ms which exactly matches the error timing. "
     "Your staging PostgreSQL likely has a statement_timeout or network firewall rule set at 30s. "
     "Two fixes:\n"
     "  1) Increase connectionTimeout to 60000\n"
     "  2) Add spring.datasource.hikari.connection-test-query=SELECT 1\n"
     "Also check if your staging DB security group allows persistent TCP connections from your app.",
     2, 48),
    ("EMP-001", "employee",
     "That totally makes sense! Should I also increase maximumPoolSize? We have ~50 concurrent users.",
     2, 44),
    ("EMP-007", "bench",
     "Good question. The formula is: pool_size = (num_CPU_cores × 2) + num_effective_spindles. "
     "For a 4-core staging DB, that is about 9 — so 10 is already optimal. "
     "Increasing it further would actually hurt performance due to context-switching overhead.",
     2, 40),
    ("EMP-001", "employee",
     "Our DB is 4-core so 4×2+1=9 — we are already right at the sweet spot! "
     "Updating the config and restarting the service now…",
     1, 30),
    ("EMP-007", "bench",
     "Also add this to your application-staging.properties to get better visibility:\n"
     "  spring.datasource.hikari.leak-detection-threshold=20000\n"
     "  logging.level.com.zaxxer.hikari=DEBUG\n"
     "This will log connection lifecycle events and catch future leaks.",
     1, 28),
    ("EMP-001", "employee",
     "🎉 It works! No more timeouts after the config change. You literally saved our release! "
     "That leak detection tip is gold — adding it now. Thank you so much Priya!",
     1, 15),
    ("EMP-007", "bench",
     "Wonderful! Really glad we caught it in time. For your next deployment, consider adding "
     "PgBouncer as a connection pooler in front of PostgreSQL — it handles thundering herd "
     "scenarios much better at scale. Good luck with the release! 🚀",
     1, 12),
])

# ── Q-003  Anonymous ↔ Meera  (Burnout / Wellness) ──────────────────────────
insert_chat("Q-003", [
    ("EMP-003", "employee",
     "I am reaching out anonymously because I do not feel comfortable talking about this "
     "with my manager. I have been extremely overwhelmed for about 2 months now. "
     "Deadlines keep shifting, team dynamics are tense after the restructuring, "
     "and I cannot stop thinking about work even on weekends.",
     2, 0),
    ("EMP-042", "bench",
     "Thank you so much for trusting this channel — it takes real courage to ask for help. "
     "Everything you share here stays completely confidential. "
     "What you are describing sounds like early-to-mid stage burnout. "
     "Can I ask — is the overwhelm mainly coming from the workload itself, "
     "the uncertainty around direction, or the team dynamics?",
     1, 56),
    ("EMP-003", "employee",
     "Honestly all three, but the uncertainty is the worst. I do not know what success "
     "looks like for my role anymore since the restructuring. I keep working more "
     "to compensate but I never feel like it is enough.",
     1, 52),
    ("EMP-042", "bench",
     "That is a very classic burnout driver — unclear expectations create an open-ended "
     "anxiety loop that rest cannot fix, because the brain stays in 'unresolved problem' mode. "
     "Here are three things that often help immediately:\n\n"
     "  1️⃣  Write down 3 questions for your manager about what 'success' looks like — "
     "just framing the questions reduces anxiety\n"
     "  2️⃣  'Shutdown ritual' — end each day by writing tomorrow's top 3 tasks, "
     "then physically close your laptop. This signals to your brain the workday is done\n"
     "  3️⃣  One protected hour per day with no meetings and no Slack — non-negotiable",
     1, 47),
    ("EMP-003", "employee",
     "The shutdown ritual sounds really powerful. I always feel guilty closing my laptop "
     "because there is always more to do. I did not realise that was feeding the anxiety.",
     1, 43),
    ("EMP-042", "bench",
     "Exactly — that guilt loop is the burnout speaking, not reality. "
     "Sustainable performance requires intentional recovery. "
     "A few more things: our company has an Employee Assistance Programme (EAP) with "
     "6 free confidential counselling sessions. I can pass the link through this anonymous channel. "
     "Would that be helpful?",
     1, 39),
    ("EMP-003", "employee",
     "Yes, that would be really helpful. I did not know we had that. "
     "This conversation has already made me feel less alone. Thank you.",
     1, 35),
    ("EMP-042", "bench",
     "Of course — I am sending the EAP link now. Please use it, you deserve that support. "
     "Remember: seeking help is a professional skill, not a weakness. "
     "I would like to do a check-in next week if you're open to it? "
     "Take care of yourself this weekend 💙",
     1, 32),
])

# ── Q-007  Anonymous ↔ Meera  (Imposter Syndrome — RESOLVED) ────────────────
insert_chat("Q-007", [
    ("EMP-004", "employee",
     "I was promoted to Senior Engineer 3 months ago but I feel like a fraud every day. "
     "I avoid sharing ideas in meetings because I am convinced I will be exposed. "
     "I spend 3× longer on tasks than I should just to hide my 'inadequacy'. "
     "Is this normal?",
     73, 0),
    ("EMP-042", "bench",
     "What you are describing is imposter syndrome — and yes, it is extremely common, "
     "especially after promotions. Studies show over 70% of high achievers experience it. "
     "The fact that you care this much actually suggests you ARE qualified — "
     "people who are truly incompetent usually do not worry about it.",
     72, 50),
    ("EMP-004", "employee",
     "That is reassuring but it does not feel that way in the moment. "
     "How do I stop the voice that says everyone else is smarter?",
     72, 45),
    ("EMP-042", "bench",
     "The key is treating it like cognitive distortion therapy. Practical steps:\n\n"
     "  • Keep a 'wins journal' — write 1 thing you did well each day, however small\n"
     "  • When the voice says 'I am a fraud', answer with evidence: list 3 times you solved a real problem\n"
     "  • Share one idea in the next meeting even if your voice shakes — feedback will surprise you\n\n"
     "Senior engineer means 'you handle ambiguity' — not 'you know everything'.",
     72, 40),
    ("EMP-004", "employee",
     "I tried the wins journal this week. I was surprised — I actually solved 4 meaningful "
     "problems I had not given myself credit for. And I spoke up in a design discussion "
     "and my idea was adopted. Maybe I AM learning to belong here.",
     0, 30),
    ("EMP-042", "bench",
     "That is HUGE progress in one week! You did the hard part — you acted despite the fear. "
     "That is exactly what Senior Engineers do. Keep going. "
     "I am marking this resolved but the EAP sessions remain available if you ever need a deeper conversation. "
     "Proud of you 🌟",
     0, 25),
])

conn.commit()
conn.close()

# ─────────────────────────────────────────────────────────────────────────────
print()
print("✅  Demo data seeded successfully!")
print()
print("━" * 52)
print("  Demo Login Credentials  (password:  demo123)")
print("━" * 52)
rows = [
    ("Employee",  "alex@techcorp.com",   "Alex Chen"),
    ("Employee",  "riya@techcorp.com",   "Riya Mehta"),
    ("Employee",  "vikram@techcorp.com", "Vikram Singh"),
    ("Employee",  "nisha@techcorp.com",  "Nisha Agarwal"),
    ("Bench",     "priya@techcorp.com",  "Priya Sharma  (Java / Spring Boot)"),
    ("Bench",     "rahul@techcorp.com",  "Rahul Gupta   (React / Node.js)"),
    ("Bench",     "sonia@techcorp.com",  "Sonia Patel   (Python / ML)"),
    ("Bench",     "arjun@techcorp.com",  "Arjun Nair    (DevOps / K8s)   ⚫ offline"),
    ("Bench",     "meera@techcorp.com",  "Meera Iyer    (Wellness Coach)"),
    ("HR",        "hr@techcorp.com",     "Divya Rao"),
    ("Admin",     "admin@techcorp.com",  "Kiran Bose"),
]
for role, email, name in rows:
    print(f"  {role:<10}  {email:<28}  {name}")
print("━" * 52)
print()
print("Demo queries seeded:")
print("  Q-001  High  Tech      IN CHAT SESSION    (Alex ↔ Priya, full conversation)")
print("  Q-002  Med   Tech      ASSIGNED TO BENCH  (Riya → Rahul)")
print("  Q-003  High  Wellness  IN CHAT SESSION    (Anonymous ↔ Meera, full convo)")
print("  Q-004  Low   Training  RESOLVED           (Alex → Arjun)")
print("  Q-005  High  Tech      ESCALATED TIER 3   (Riya → Sonia → escalated)")
print("  Q-006  Med   Tech      PENDING AI REVIEW  (Vikram, just submitted)")
print("  Q-007  Med   Wellness  RESOLVED           (Anonymous ↔ Meera, full convo)")
print("  Q-008  Low   Training  ASSIGNED TO BENCH  (Nisha → Sonia)")
print()
print("⚠️   The GEMINI_API_KEY in .env was reset to a placeholder.")
print("    New queries will use mock AI until you add a real key.")
print("    Get a free key at: https://aistudio.google.com")
print()
