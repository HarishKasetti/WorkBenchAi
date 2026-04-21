import os
import secrets
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, File, UploadFile, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

import db
import agent
import crypto

app = FastAPI(title="BenchAI Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────────────────────
# Fix #4 — Session-based auth (in-memory token store)
# ──────────────────────────────────────────────────────────────
_sessions: dict[str, str] = {}   # token → user_id

ALLOWED_FILE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".txt", ".py", ".js", ".java", ".cpp", ".c", ".md"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024   # 10 MB
MAX_FILES_PER_QUERY = 3


def get_current_user(authorization: str = Header(default=None)):
    """Dependency: validates Bearer token and returns the user dict."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization[7:]
    user_id = _sessions.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def require_roles(*roles: str):
    """Returns a FastAPI dependency that enforces role membership."""
    def _check(user: dict = Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required role(s): {', '.join(roles)}"
            )
        return user
    return _check


# ──────────────────────────────────────────────────────────────
# Pydantic models
# ──────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str


class QueryCreate(BaseModel):
    title: str
    description: str
    priority: str
    anonymous: bool = False

    # Fix #16 — server-side input validation
    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        if len(v) > 200:
            raise ValueError("Title cannot exceed 200 characters")
        return v

    @field_validator("description")
    @classmethod
    def description_not_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Description cannot be empty")
        if len(v) > 5000:
            raise ValueError("Description cannot exceed 5000 characters")
        return v

    @field_validator("priority")
    @classmethod
    def priority_valid(cls, v):
        if v not in ("low", "med", "high"):
            raise ValueError("Priority must be one of: low, med, high")
        return v


class AnalyzeRequest(BaseModel):
    title: str
    description: str


class ChatMessageCreate(BaseModel):
    query_id: str
    message: str


class CreateUserRequest(BaseModel):
    name: str
    email: str
    role: str          # employee | bench | hr (admin-only)
    password: str
    skills: list = []

    @field_validator("role")
    @classmethod
    def role_valid(cls, v):
        if v not in ("employee", "bench", "hr"):
            raise ValueError("Role must be one of: employee, bench, hr")
        return v

    @field_validator("email")
    @classmethod
    def email_not_empty(cls, v):
        v = v.strip()
        if not v or "@" not in v:
            raise ValueError("Valid email is required")
        return v

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty")
        return v


# ──────────────────────────────────────────────────────────────
# Auth endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/login")
def login(req: LoginRequest):
    # Fix #3 — verify bcrypt hash, not plain-text comparison
    user = db.get_user_by_email(req.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    stored_hash = user.get("password_hash")
    if not stored_hash or not crypto.check_password(req.password, stored_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Issue a session token
    token = secrets.token_hex(32)
    _sessions[token] = user["id"]

    # Strip sensitive fields before returning
    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    safe_user["token"] = token
    # Include locked_by so the frontend can show the lock screen
    safe_user["locked_by"] = user.get("locked_by", None)
    return safe_user


@app.post("/logout")
def logout(user: dict = Depends(get_current_user), authorization: str = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
        _sessions.pop(token, None)
    return {"status": "ok"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


# ──────────────────────────────────────────────────────────────
# Query endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/queries/analyze")
def analyze_query(req: AnalyzeRequest, _user: dict = Depends(get_current_user)):
    full_text = f"Title: {req.title}\nDescription: {req.description}"
    result = agent.classify_query(full_text)
    return result


@app.post("/queries")
def submit_query(q: QueryCreate, user: dict = Depends(get_current_user)):
    """Fix #5 — emp_id comes from the authenticated session, not client payload."""
    full_text = f"Title: {q.title}\nDescription: {q.description}"
    ai_analysis = agent.classify_query(full_text)
    analyzed_type = ai_analysis.get("type", "tech")

    # Fix #10 — properly store either plain or hashed sender_id
    is_anonymous = q.anonymous or (analyzed_type == "mental")
    if is_anonymous:
        sender_id = crypto.hash_identity(user["id"])
    else:
        sender_id = user["id"]

    query_record = db.add_query({
        "title": q.title,
        "description": q.description,
        "type": analyzed_type,
        "priority": q.priority,
        "anonymous": is_anonymous,
        "sender_id": sender_id,
    })
    db.update_query(query_record["id"], {"ai_analysis": ai_analysis})

    # Tier 1 — RAG auto-resolution
    rag_result = agent.rag_lookup(q.description)
    if rag_result:
        print(f"DEBUG: RAG resolved with similarity_score={rag_result['similarity_score']}")
        resolved_at = datetime.now(timezone.utc).isoformat()
        return db.update_query(query_record["id"], {
            "status": "RESOLVED_TIER1",
            "resolution": rag_result["document"],
            "similarity_score": rag_result["similarity_score"],
            "resolved_by": rag_result["resolved_by"],
            "resolved_at": resolved_at,
        })

    # Tier 2 — Bench expert match (online_only=True prevents routing to offline/on-project experts)
    bench_experts = db.get_bench_experts(online_only=True)
    best_match = agent.match_bench_expert(ai_analysis.get("suggested_skills", []), bench_experts)
    if best_match:
        # Issue 7: Generate bench-expert-specific AI analysis
        full_text_for_bench = f"Title: {q.title}\nDescription: {q.description}"
        bench_ai = agent.generate_bench_analysis(full_text_for_bench, best_match, ai_analysis)
        updated = db.update_query(query_record["id"], {
            "status": "ASSIGNED",
            "assigned_to": best_match["id"],
            "bench_ai_analysis": bench_ai,
        })
        log_entry = f"ACTION: QUERY_ASSIGNED, QID: {query_record['id']}, EXPERT: {best_match['id']}"
        signature = crypto.sign_log(log_entry)
        db.update_query(query_record["id"], {"log_signature": signature})
        return updated

    # Tier 3 — Escalate
    return db.update_query(query_record["id"], {"status": "ESCALATED_TIER3"})


@app.get("/queries/{user_id}")
def get_user_queries(
    user_id: str,
    role: str,
    current_user: dict = Depends(get_current_user),
    limit: Optional[int] = None,
    offset: int = 0,
):
    """Fix #6 — return only the queries the caller is authorized to see.
    Fix #14 — support server-side pagination via ?limit=N&offset=M."""
    caller_role = current_user.get("role")

    if caller_role in ("hr", "admin"):
        result = db.get_queries()
    elif caller_role == "bench":
        result = db.get_queries_for_bench(current_user["id"])
    elif caller_role == "employee":
        # Fix #6 — employees only see their own queries
        result = db.get_queries_for_employee(current_user["id"])
    else:
        result = []

    # Issue 6: For HR/Admin, mask anonymous and mental health queries
    if caller_role in ("hr", "admin"):
        result = db.get_queries_masked_for_hr(result)

    # Fix #14 — paginate server-side so callers never receive unnecessary data
    if limit is not None:
        result = result[offset: offset + limit]
    return result


# ──────────────────────────────────────────────────────────────
# User endpoints
# ──────────────────────────────────────────────────────────────

@app.get("/users")
def get_all_users_endpoint(current_user: dict = Depends(require_roles("hr", "admin"))):
    """Return all users for User Management page."""
    return db.get_all_users()


@app.get("/users/{user_id}/resume")
def get_user_resume_endpoint(user_id: str, current_user: dict = Depends(require_roles("hr", "admin"))):
    """Generate an AI resume profiling the expert's resolved tickets."""
    expert = db.get_user_by_id(user_id)
    if not expert:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all queries for this expert
    queries = db.get_queries_for_bench(user_id)
    resolved = [q for q in queries if q.get('status', '').upper().startswith('RESOLV')]
    
    # Generate the AI bullet points
    resume_data = agent.generate_resume_bullets(expert.get('name', 'Expert'), resolved)
    return resume_data

@app.get("/users/{user_id}")
def get_user_by_id_endpoint(user_id: str, _user: dict = Depends(get_current_user)):
    """Fix #21 — single, correct route using db.get_user_by_id (SQLite)."""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/users")
def create_user_endpoint(req: CreateUserRequest, current_user: dict = Depends(get_current_user)):
    """Issue 1 & 2: HR can add employees/bench experts. Admin can also add HR."""
    caller_role = current_user.get("role")
    # HR can only create employee or bench roles
    if caller_role == "hr" and req.role == "hr":
        raise HTTPException(status_code=403, detail="HR cannot create other HR accounts. Only Admin can.")
    # Only hr or admin can create any user
    if caller_role not in ("hr", "admin"):
        raise HTTPException(status_code=403, detail="Only HR or Admin can create user accounts.")
    # Check email uniqueness
    existing = db.get_user_by_email(req.email)
    if existing:
        raise HTTPException(status_code=409, detail=f"Email '{req.email}' is already registered.")
    new_user = db.create_user({
        "name": req.name,
        "email": req.email,
        "role": req.role,
        "password": req.password,
        "skills": req.skills,
    })
    return new_user


@app.post("/users/{user_id}/project")
def update_user_project(user_id: str, payload: dict, current_user: dict = Depends(get_current_user)):
    """
    Assign or release a bench expert from a project.
    Issue 4: When assigned, expert is locked (locked_by = caller's id) and set offline.
    When released, locked_by is cleared.
    """
    project = payload.get("assigned_project", "")
    now = datetime.now(timezone.utc).isoformat()
    caller_id = current_user.get("id")

    conn = db.get_db()
    if project:
        # Assign to project — lock the expert and set offline
        conn.execute(
            "UPDATE users SET assigned_project = ?, bench_since = NULL, locked_by = ? WHERE id = ?",
            (project, caller_id, user_id)
        )
        # Force offline status
        conn.execute(
            "INSERT OR REPLACE INTO expert_status (user_id, is_online, last_active) VALUES (?, 0, ?)",
            (user_id, now)
        )
    else:
        # Released from project — clear lock and stamp bench_since
        conn.execute(
            "UPDATE users SET assigned_project = NULL, bench_since = ?, locked_by = NULL WHERE id = ?",
            (now, user_id)
        )
    conn.commit()
    conn.close()

    reassigned = []
    if project:
        active_queries = db.get_queries_for_bench(user_id)
        active_unresolved = [
            q for q in active_queries
            if not (q.get('status', '').upper().startswith('RESOLV'))
        ]
        available_experts = db.get_bench_experts(online_only=True)

        for q in active_unresolved:
            pool = [e for e in available_experts if e['id'] != user_id]
            if not pool:
                db.update_query(q['id'], {'status': 'ESCALATED_TIER3', 'assigned_to': None})
                reassigned.append({'query_id': q['id'], 'action': 'escalated'})
            else:
                ai = q.get('ai_analysis') or {}
                suggested = ai.get('suggested_skills', [])
                new_expert = agent.match_bench_expert(suggested, pool)
                if new_expert:
                    db.update_query(q['id'], {'assigned_to': new_expert['id'], 'status': 'ASSIGNED'})
                    reassigned.append({'query_id': q['id'], 'new_expert': new_expert['id']})
                else:
                    db.update_query(q['id'], {'status': 'ESCALATED_TIER3', 'assigned_to': None})
                    reassigned.append({'query_id': q['id'], 'action': 'escalated'})

    return {"user_id": user_id, "assigned_project": project, "reallocation_summary": reassigned}


@app.post("/users/{user_id}/unlock")
def unlock_user(user_id: str, current_user: dict = Depends(require_roles("hr", "admin"))):
    """Issue 4: HR or Admin can unlock a bench expert's account and release from project."""
    now = datetime.now(timezone.utc).isoformat()
    conn = db.get_db()
    conn.execute(
        "UPDATE users SET locked_by = NULL, assigned_project = NULL, bench_since = ? WHERE id = ?",
        (now, user_id)
    )
    conn.commit()
    conn.close()
    return {"user_id": user_id, "locked": False, "message": "User unlocked and released from project."}


# ──────────────────────────────────────────────────────────────
# Chat endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/chat/messages")
def send_chat_message(msg: ChatMessageCreate, user: dict = Depends(get_current_user)):
    """Issue 3: Only the employee who raised the query and the assigned bench expert can chat."""
    query = db.get_query_by_id(msg.query_id)
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")

    caller_role = user.get("role")
    caller_id   = user.get("id")

    if caller_role == "bench":
        if query.get("assigned_to") != caller_id:
            raise HTTPException(status_code=403, detail="You are not assigned to this query.")
    elif caller_role == "employee":
        import crypto as _c
        hashed = _c.hash_identity(caller_id)
        if query.get("sender_id") not in (caller_id, hashed):
            raise HTTPException(status_code=403, detail="You did not raise this query.")
    else:
        raise HTTPException(status_code=403, detail="HR and Admin cannot send chat messages.")

    result = db.add_chat_message(msg.query_id, caller_id, caller_role, msg.message)
    return result


@app.get("/chat/messages/{query_id}")
def get_chat_history(query_id: str, current_user: dict = Depends(get_current_user)):
    """Issue 3 & 6: Strict access control — only participants can read a chat."""
    query = db.get_query_by_id(query_id)
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")

    caller_role = current_user.get("role")
    caller_id   = current_user.get("id")

    # HR/Admin cannot view chats at all
    if caller_role in ("hr", "admin"):
        raise HTTPException(
            status_code=403,
            detail="Chat history is confidential and only accessible to the query participants."
        )

    if caller_role == "bench":
        if query.get("assigned_to") != caller_id:
            raise HTTPException(status_code=403, detail="You are not assigned to this query.")
    elif caller_role == "employee":
        import crypto as _c
        hashed = _c.hash_identity(caller_id)
        if query.get("sender_id") not in (caller_id, hashed):
            raise HTTPException(status_code=403, detail="You did not raise this query.")

    return db.get_chat_messages(query_id)


# ──────────────────────────────────────────────────────────────
# Statistics endpoints (admin/HR only)
# ──────────────────────────────────────────────────────────────

@app.get("/stats/dashboard")
def get_dashboard_stats(_user: dict = Depends(require_roles("hr", "admin", "bench", "employee"))):
    queries = db.get_queries()
    total_queries = len(queries)
    resolved = len([q for q in queries if q.get('status', '').upper().startswith('RESOLV')])
    pending  = len([q for q in queries if q.get('status', '').upper() in ['PENDING', 'AI_RESOLVING']])
    escalated= len([q for q in queries if q.get('status', '').upper().startswith('ESCALAT')])
    assigned = len([q for q in queries if q.get('status', '').upper().startswith('ASSIGN')])
    # Fix #15 — real avg_response_time
    avg_response = db.get_avg_response_time()
    return {
        "total_queries": total_queries,
        "resolved": resolved,
        "pending": pending,
        "escalated": escalated,
        "assigned": assigned,
        "avg_response_time": avg_response,
        "resolution_rate": round((resolved / max(total_queries, 1)) * 100, 1),
    }


@app.get("/stats/bench/{user_id}")
def get_bench_stats(user_id: str, _user: dict = Depends(get_current_user)):
    queries = db.get_queries()
    user = db.get_user_by_id(user_id)
    assigned_queries = [q for q in queries if q.get('assigned_to') == user_id]
    resolved = len([q for q in assigned_queries if q.get('status', '').upper().startswith('RESOLV')])
    active   = len([q for q in assigned_queries if not q.get('status', '').upper().startswith('RESOLV')])

    # Feature: Bench Aging — how many days since the expert joined the bench
    bench_days = 0
    if user:
        raw_since = user.get('bench_since')
        if raw_since:
            try:
                since_dt = datetime.fromisoformat(raw_since)
                if since_dt.tzinfo is None:
                    since_dt = since_dt.replace(tzinfo=timezone.utc)
                bench_days = (datetime.now(timezone.utc) - since_dt).days
            except Exception:
                bench_days = 0

    return {
        "total_assigned": len(assigned_queries),
        "resolved": resolved,
        "active": active,
        "reputation": user.get('reputation', 4.5) if user else 4.5,
        "workload": user.get('workload', 0) if user else 0,
        "max_workload": user.get('max_workload', 5) if user else 5,
        "bench_days": bench_days,
    }


@app.get("/bench/training-recommendations/{user_id}")
def get_training_recommendations(user_id: str, _user: dict = Depends(get_current_user)):
    """
    Feature: Proactive Bench-to-Training Auto-Enrollment.
    For an idle bench expert (workload=0, no project), cross-references known skill gaps
    against the expert's current skills and returns top training suggestions.
    """
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Only recommend training for truly idle experts
    if user.get('assigned_project') or (user.get('workload', 0) or 0) > 0:
        return {"recommendations": [], "reason": "Expert is active — no training recommendations needed"}

    # Get internal skill gaps
    queries = db.get_queries()
    escalated  = [q for q in queries if q.get('status', '').upper().startswith('ESCALAT')]
    unassigned = [q for q in queries if not q.get('assigned_to') and q.get('status', '').upper() in ('PENDING', 'PENDING AI REVIEW')]
    skill_demand: dict[str, int] = {}
    for q in escalated + unassigned:
        ai = q.get('ai_analysis', {}) or {}
        for skill in ai.get('suggested_skills', []):
            skill_demand[skill] = skill_demand.get(skill, 0) + 1

    expert_skills = set(user.get('skills', []))
    # Gap = skills in demand that this expert doesn’t have
    gaps = sorted(
        [(s, c) for s, c in skill_demand.items() if s not in expert_skills],
        key=lambda x: x[1], reverse=True
    )[:3]

    # Map skills to training course suggestions
    course_map = {
        "Kubernetes": {"title": "Kubernetes for Developers", "provider": "CNCF", "duration": "8h"},
        "Machine Learning": {"title": "ML Engineering Fundamentals", "provider": "Google", "duration": "12h"},
        "Python": {"title": "Advanced Python for Engineers", "provider": "Coursera", "duration": "6h"},
        "React": {"title": "React 18 Deep Dive", "provider": "Frontend Masters", "duration": "10h"},
        "AWS": {"title": "AWS Solutions Architect", "provider": "AWS Training", "duration": "15h"},
        "Docker": {"title": "Docker & Containers Masterclass", "provider": "Udemy", "duration": "7h"},
        "CI/CD": {"title": "CI/CD Pipelines with GitHub Actions", "provider": "GitHub", "duration": "5h"},
        "Java": {"title": "Java 21 Concurrency & Performance", "provider": "Pluralsight", "duration": "9h"},
        "Wellness Coaching": {"title": "Certified Employee Assistance Professional", "provider": "EAPA", "duration": "20h"},
        "Data Engineering": {"title": "Data Engineering on AWS", "provider": "AWS", "duration": "14h"},
        "Apache Spark": {"title": "Apache Spark & Databricks", "provider": "Databricks", "duration": "11h"},
    }

    recommendations = []
    for skill, demand_count in gaps:
        course = course_map.get(skill, {
            "title": f"{skill} Fundamentals",
            "provider": "Internal L&D",
            "duration": "5h"
        })
        recommendations.append({
            "skill": skill,
            "demand_count": demand_count,
            "course": course,
        })

    return {"recommendations": recommendations, "expert_name": user.get('name')}


# ──────────────────────────────────────────────────────────────
# Analytics endpoints (HR/Admin)
# ──────────────────────────────────────────────────────────────

@app.get("/routing/log")
def get_routing_log(_user: dict = Depends(require_roles("hr", "admin"))):
    queries = db.get_queries()
    recent = sorted(queries, key=lambda x: x.get('created_at', ''), reverse=True)[:10]
    routing_log = []
    for q in recent:
        if q.get('assigned_to'):
            expert = db.get_user_by_id(q['assigned_to'])
            expert_name = expert.get('name', q['assigned_to']) if expert else q['assigned_to']
            routing_log.append({
                "time": q.get('created_at', ''),
                "query_id": q.get('id', ''),
                "title": q.get('title', ''),
                "expert_name": expert_name,
                "expert_id": q['assigned_to'],
                "type": q.get('type', 'tech'),
                "ai_analysis": q.get('ai_analysis'),
            })
    return routing_log


@app.get("/sentiment/metrics")
def get_sentiment_metrics(_user: dict = Depends(require_roles("hr", "admin"))):
    queries = db.get_queries()
    sentiments = {'neutral': 0, 'frustrated': 0, 'distressed': 0, 'positive': 0}
    for q in queries:
        ai = q.get('ai_analysis', {}) or {}
        sentiment = ai.get('sentiment', 'neutral')
        if sentiment in sentiments:
            sentiments[sentiment] += 1
    total = max(len(queries), 1)
    return {
        "stress_level": round((sentiments['frustrated'] + sentiments['distressed']) / total * 100),
        "satisfaction": round((sentiments['neutral'] + sentiments['positive']) / total * 100),
        "engagement": 88,
        "burnout_risk": round(sentiments['distressed'] / total * 100),
        "sentiment_breakdown": sentiments,
    }


@app.get("/skill-gaps")
def get_skill_gaps(_user: dict = Depends(require_roles("hr", "admin"))):
    queries = db.get_queries()
    escalated  = [q for q in queries if q.get('status', '').upper().startswith('ESCALAT')]
    unassigned = [q for q in queries if not q.get('assigned_to') and q.get('status', '').upper() == 'PENDING']
    skill_demand: dict[str, int] = {}
    for q in escalated + unassigned:
        ai = q.get('ai_analysis', {}) or {}
        for skill in ai.get('suggested_skills', []):
            skill_demand[skill] = skill_demand.get(skill, 0) + 1
    gaps = sorted(skill_demand.items(), key=lambda x: x[1], reverse=True)
    return [{"skill": s, "demand": c} for s, c in gaps[:10]]


# ──────────────────────────────────────────────────────────────
# Admin-only endpoints
# ──────────────────────────────────────────────────────────────

@app.get("/admin/stale-queries")
def get_stale_queries_endpoint(hours: int = 24, _user: dict = Depends(require_roles("admin"))):
    stale = db.get_stale_queries(hours)
    return {"stale_queries": stale, "count": len(stale)}


@app.post("/admin/auto-escalate/{query_id}")
def auto_escalate_endpoint(query_id: str, _user: dict = Depends(require_roles("admin"))):
    query = db.auto_escalate_query(query_id)
    return {"message": f"Query {query_id} auto-escalated to Tier 3", "query": query}


@app.get("/admin/run-auto-escalation")
def run_auto_escalation(_user: dict = Depends(require_roles("admin"))):
    stale = db.get_stale_queries(24)
    escalated = [db.auto_escalate_query(q['id']) for q in stale]
    return {"checked": len(stale), "escalated": len(escalated), "queries": escalated}


# ──────────────────────────────────────────────────────────────
# Expert status endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/users/{user_id}/status")
def update_status(user_id: str, status: dict, _user: dict = Depends(get_current_user)):
    is_online = status.get("is_online", False)
    db.update_expert_status(user_id, is_online)
    return {"user_id": user_id, "is_online": is_online, "message": "Status updated"}


@app.get("/users/{user_id}/status")
def get_status(user_id: str, _user: dict = Depends(get_current_user)):
    return db.get_expert_status(user_id)


@app.get("/experts/status")
def get_all_expert_status_endpoint(_user: dict = Depends(get_current_user)):
    statuses = db.get_all_expert_status()
    experts = db.get_bench_experts()
    result = []
    for expert in experts:
        status = next((s for s in statuses if s['user_id'] == expert['id']),
                      {"is_online": False, "last_active": None})
        result.append({
            **expert,
            "is_online": status.get("is_online", False),
            "last_active": status.get("last_active"),
        })
    return result


# ──────────────────────────────────────────────────────────────
# File attachment endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/queries/{query_id}/attachments")
async def upload_attachment(
    query_id: str,
    file: UploadFile = File(...),
    _user: dict = Depends(get_current_user),
):
    """Fix #7 — server-side file type, size, count, and path validation."""
    # Check number of existing attachments
    existing = db.get_attachments(query_id)
    if len(existing) >= MAX_FILES_PER_QUERY:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_FILES_PER_QUERY} attachments per query"
        )

    # Fix #7b — validate file extension server-side
    original_name = file.filename or ""
    _, ext = os.path.splitext(original_name)
    if ext.lower() not in ALLOWED_FILE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not allowed. Allowed: {', '.join(ALLOWED_FILE_EXTENSIONS)}"
        )

    # Fix #7c — sanitize filename to prevent path traversal
    safe_name = os.path.basename(original_name).replace("..", "").replace("/", "").replace("\\", "")
    if not safe_name:
        raise HTTPException(status_code=400, detail="Invalid filename")

    # Read content with size check
    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE_BYTES // (1024*1024)} MB"
        )

    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{query_id}_{safe_name}")
    with open(file_path, "wb") as f:
        f.write(content)

    attachments = db.add_attachment(query_id, safe_name, file_path)
    return {"message": "File uploaded", "attachments": attachments}


@app.get("/queries/{query_id}/attachments")
def get_query_attachments(query_id: str, _user: dict = Depends(get_current_user)):
    return {"query_id": query_id, "attachments": db.get_attachments(query_id)}


# ──────────────────────────────────────────────────────────────
# Crypto endpoints
# ──────────────────────────────────────────────────────────────

@app.post("/crypto/generate-keys")
def generate_keys(_user: dict = Depends(require_roles("admin"))):
    priv, pub = crypto.generate_rsa_keypair()
    return {"private_key": priv, "public_key": pub}


# Fix #20 — expose a log-verification endpoint that actually calls verify_log
@app.post("/audit/verify-log")
def verify_audit_log(payload: dict, _user: dict = Depends(require_roles("admin", "hr"))):
    log_string = payload.get("log_string", "")
    signature  = payload.get("signature", "")
    valid = crypto.verify_log(log_string, signature)
    return {"valid": valid, "log_string": log_string}


# ──────────────────────────────────────────────────────────────
# P0: Bench Cost Report
# ──────────────────────────────────────────────────────────────

@app.get("/bench/cost-report")
def get_bench_cost_report(_user: dict = Depends(require_roles("hr", "admin"))):
    """P0: Returns bench burn rate — daily cost of all idle bench employees."""
    return db.get_bench_cost_report()


# ──────────────────────────────────────────────────────────────
# P0: SLA Breach Detection
# ──────────────────────────────────────────────────────────────

@app.get("/bench/sla-breaches")
def get_sla_breaches(_user: dict = Depends(get_current_user)):
    """P0: Returns all queries that have breached their SLA deadline."""
    return db.get_sla_breaches()


# ──────────────────────────────────────────────────────────────
# P0: Post-Resolution Rating
# ──────────────────────────────────────────────────────────────

@app.post("/queries/{query_id}/rate")
def rate_resolved_query(query_id: str, payload: dict, user: dict = Depends(get_current_user)):
    """P0: Employee rates a resolved query (1-5 stars), updates expert reputation."""
    rating = payload.get("rating")
    if not rating or not (1 <= int(rating) <= 5):
        raise HTTPException(status_code=400, detail="Rating must be 1-5")
    # Find who resolved this
    q = db.get_query_by_id(query_id)
    if not q:
        raise HTTPException(status_code=404, detail="Query not found")
    expert_id = q.get("assigned_to") or q.get("resolved_by")
    if not expert_id:
        raise HTTPException(status_code=400, detail="No expert assigned to rate")
    return db.rate_query(query_id, int(rating), expert_id)


# ──────────────────────────────────────────────────────────────
# P1: Utilization Rate KPI
# ──────────────────────────────────────────────────────────────

@app.get("/bench/utilization")
def get_utilization_report(_user: dict = Depends(require_roles("hr", "admin"))):
    """P1: Returns per-expert utilization % — core KPI for bench management."""
    return db.get_utilization_report()


# ──────────────────────────────────────────────────────────────
# P1: Escalation Ownership Assignment
# ──────────────────────────────────────────────────────────────

@app.post("/queries/{query_id}/escalation-owner")
def set_escalation_owner(
    query_id: str, payload: dict,
    _user: dict = Depends(require_roles("hr", "admin"))
):
    """P1: HR/Admin assigns a human owner to an escalated query."""
    owner_id = payload.get("owner_id", "")
    return db.assign_escalation_owner(query_id, owner_id)


# ──────────────────────────────────────────────────────────────
# P1: Project Pipeline
# ──────────────────────────────────────────────────────────────

@app.get("/projects")
def list_projects(_user: dict = Depends(get_current_user)):
    """P1: Returns all projects in the pipeline."""
    return db.get_projects()


@app.post("/projects")
def create_project(payload: dict, _user: dict = Depends(require_roles("hr", "admin"))):
    """P1: Create a new project in the pipeline."""
    if not payload.get("name"):
        raise HTTPException(status_code=400, detail="Project name is required")
    return db.add_project(payload)


@app.post("/projects/{project_id}/assign")
def assign_expert_to_project(
    project_id: str, payload: dict,
    _user: dict = Depends(require_roles("hr", "admin"))
):
    """P1: Assign a bench expert to a project from the pipeline."""
    expert_id = payload.get("expert_id")
    if not expert_id:
        raise HTTPException(status_code=400, detail="expert_id is required")
    return db.assign_expert_to_project(project_id, expert_id)


@app.get("/projects/{project_id}/match")
def match_experts_for_project(
    project_id: str,
    _user: dict = Depends(require_roles("hr", "admin"))
):
    """P1: AI-ranks available bench experts for a project based on skill fit."""
    projects = db.get_projects()
    project = next((p for p in projects if p['id'] == project_id), None)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    skills = project.get('skills_required', [])
    if isinstance(skills, str):
        import json as _json
        try:
            skills = _json.loads(skills)
        except Exception:
            skills = []

    available = db.get_bench_experts(online_only=True)
    ranked = []
    for expert in available:
        expert_skills = set(expert.get('skills', []))
        match_count = len(set(skills).intersection(expert_skills))
        score = (match_count * 10) + expert.get('reputation', 0) - expert.get('workload', 0)
        ranked.append({**expert, 'match_score': score, 'skill_overlap': match_count})

    ranked.sort(key=lambda x: x['match_score'], reverse=True)
    return {"project": project, "ranked_experts": ranked}
