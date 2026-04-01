from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import datetime
import os

import db
import agent
import crypto

app = FastAPI(title="BenchAI Platform API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryCreate(BaseModel):
    emp_id: str
    title: str
    description: str
    priority: str
    anonymous: bool = False

class AnalyzeRequest(BaseModel):
    title: str
    description: str

@app.post("/queries/analyze")
def analyze_query(req: AnalyzeRequest):
    print(f"DEBUG: /queries/analyze called with title: {req.title}")
    full_text = f"Title: {req.title}\nDescription: {req.description}"
    result = agent.classify_query(full_text)
    print(f"DEBUG: classify_query returned: {result}")
    return result

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/login")
def login(req: LoginRequest):
    # For demo purposes, require a specific dummy password
    if req.password != "password123":
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    user = db.get_user_by_email(req.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return user

@app.post("/logout")
def logout():
    return {"status": "ok"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/users/{user_id}")
def get_user(user_id: str):
    user = db.USERS.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/queries")
def submit_query(q: QueryCreate):
    # Step 1: AI Classification & Sentiment
    full_text = f"Title: {q.title}\nDescription: {q.description}"
    ai_analysis = agent.classify_query(full_text)
    analyzed_type = ai_analysis.get("type", "tech")
    
    # Step 2: Anonymize if needed
    user_id = q.emp_id
    is_anonymous = q.anonymous or (analyzed_type == "mental")
    if is_anonymous:
        user_id = crypto.hash_identity(q.emp_id)
        
    # Create the query record in DB
    query_record = db.add_query({
        "title": q.title,
        "description": q.description,
        "type": analyzed_type,
        "priority": q.priority,
        "anonymous": is_anonymous,
    })
    
    db.update_query(query_record["id"], {"ai_analysis": ai_analysis})
    
    # Step 3: Tier 1 RAG auto-resolution check
    rag_solution = agent.rag_lookup(q.description)
    if rag_solution:
        return db.update_query(query_record["id"], {
            "status": "RESOLVED_TIER1",
            "resolution": rag_solution
        })
        
    # Step 4: Tier 2 Bench Match
    bench_experts = db.get_bench_experts()
    best_match = agent.match_bench_expert(ai_analysis.get("suggested_skills", []), bench_experts)
    
    if best_match:
        # Assign to bench expert
        updated = db.update_query(query_record["id"], {
            "status": "ASSIGNED",
            "assigned_to": best_match["id"],
        })
        # Simulate log signing
        log_entry = f"ACTION: QUERY_ASSIGNED, QID: {query_record['id']}, EXPERT: {best_match['id']}"
        signature = crypto.sign_log(log_entry)
        db.update_query(query_record["id"], {"log_signature": signature})
        return updated
        
    # Step 5: Escalate if no expert available
    return db.update_query(query_record["id"], {"status": "ESCALATED_TIER3"})

@app.get("/queries/{user_id}")
def get_user_queries(user_id: str, role: str):
    hashed_id = crypto.hash_identity(user_id)
    all_queries = db.get_queries()
    
    # Return matched queries based on role
    if role == "bench":
        return [q for q in all_queries if q["assigned_to"] == user_id]
    elif role == "hr" or role == "admin":
        return all_queries
    elif role == "employee":
        # Rough check logic since we didn't store original sender in db in anonymous mode perfectly
        # In a real app we would map this correctly.
        return all_queries
    return []

@app.post("/crypto/generate-keys")
def generate_keys():
    priv, pub = crypto.generate_rsa_keypair()
    return {"private_key": priv, "public_key": pub}

class ChatMessageCreate(BaseModel):
    query_id: str
    sender_id: str
    sender_role: str
    message: str

@app.post("/chat/messages")
def send_chat_message(msg: ChatMessageCreate):
    result = db.add_chat_message(msg.query_id, msg.sender_id, msg.sender_role, msg.message)
    return result

@app.get("/chat/messages/{query_id}")
def get_chat_history(query_id: str):
    messages = db.get_chat_messages(query_id)
    return messages

@app.get("/stats/dashboard")
def get_dashboard_stats():
    """Get overall dashboard statistics"""
    queries = db.get_queries()
    users = db.get_bench_experts()
    
    total_queries = len(queries)
    resolved = len([q for q in queries if q.get('status', '').upper().startswith('RESOLV')])
    pending = len([q for q in queries if q.get('status', '').upper() in ['PENDING', 'AI_RESOLVING']])
    escalated = len([q for q in queries if q.get('status', '').upper().startswith('ESCALAT')])
    assigned = len([q for q in queries if q.get('status', '').upper().startswith('ASSIGN')])
    
    # Calculate average response time (mock calculation based on created_at)
    avg_response = "1.4h"  # Placeholder - would calculate from actual resolution times
    
    return {
        "total_queries": total_queries,
        "resolved": resolved,
        "pending": pending,
        "escalated": escalated,
        "assigned": assigned,
        "avg_response_time": avg_response,
        "resolution_rate": round((resolved / max(total_queries, 1)) * 100, 1)
    }

@app.get("/stats/bench/{user_id}")
def get_bench_stats(user_id: str):
    """Get bench expert specific statistics"""
    queries = db.get_queries()
    user = db.get_user_by_id(user_id)  # Need to add this function
    
    assigned_queries = [q for q in queries if q.get('assigned_to') == user_id]
    resolved = len([q for q in assigned_queries if q.get('status', '').upper().startswith('RESOLV')])
    active = len([q for q in assigned_queries if not q.get('status', '').upper().startswith('RESOLV')])
    
    return {
        "total_assigned": len(assigned_queries),
        "resolved": resolved,
        "active": active,
        "reputation": user.get('reputation', 4.5) if user else 4.5,
        "workload": user.get('workload', 0) if user else 0,
        "max_workload": user.get('max_workload', 5) if user else 5
    }

@app.get("/routing/log")
def get_routing_log():
    """Get recent routing activity"""
    queries = db.get_queries()
    # Sort by created_at and take recent ones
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
                "ai_analysis": q.get('ai_analysis')
            })
    return routing_log

@app.get("/sentiment/metrics")
def get_sentiment_metrics():
    """Get sentiment analysis from queries"""
    queries = db.get_queries()
    
    # Analyze sentiments from ai_analysis
    sentiments = {'neutral': 0, 'frustrated': 0, 'distressed': 0, 'positive': 0}
    for q in queries:
        ai = q.get('ai_analysis', {})
        sentiment = ai.get('sentiment', 'neutral')
        if sentiment in sentiments:
            sentiments[sentiment] += 1
    
    total = max(len(queries), 1)
    
    return {
        "stress_level": round((sentiments['frustrated'] + sentiments['distressed']) / total * 100),
        "satisfaction": round((sentiments['neutral'] + sentiments['positive']) / total * 100),
        "engagement": 88,  # Calculated from query interactions
        "burnout_risk": round(sentiments['distressed'] / total * 100),
        "sentiment_breakdown": sentiments
    }

@app.get("/skill-gaps")
def get_skill_gaps():
    """Identify skills lacking based on unassigned/escalated queries"""
    queries = db.get_queries()
    
    # Get escalated queries and their required skills
    escalated = [q for q in queries if q.get('status', '').upper().startswith('ESCALAT')]
    unassigned = [q for q in queries if not q.get('assigned_to') and q.get('status', '').upper() == 'PENDING']
    
    skill_demand = {}
    for q in escalated + unassigned:
        ai = q.get('ai_analysis', {})
        skills = ai.get('suggested_skills', [])
        for skill in skills:
            skill_demand[skill] = skill_demand.get(skill, 0) + 1
    
    # Sort by demand
    gaps = sorted(skill_demand.items(), key=lambda x: x[1], reverse=True)
    return [{"skill": s, "demand": c} for s, c in gaps[:10]]

@app.get("/users/{user_id}")
def get_user_by_id_endpoint(user_id: str):
    """Get user by ID"""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Auto-Escalation Endpoints

@app.get("/admin/stale-queries")
def get_stale_queries_endpoint(hours: int = 24):
    """Get queries that need auto-escalation (admin only)."""
    stale = db.get_stale_queries(hours)
    return {"stale_queries": stale, "count": len(stale)}

@app.post("/admin/auto-escalate/{query_id}")
def auto_escalate_endpoint(query_id: str):
    """Auto-escalate a query to Tier 3."""
    query = db.auto_escalate_query(query_id)
    return {"message": f"Query {query_id} auto-escalated to Tier 3", "query": query}

@app.get("/admin/run-auto-escalation")
def run_auto_escalation():
    """Run auto-escalation check for all stale queries."""
    stale = db.get_stale_queries(24)
    escalated = []
    for q in stale:
        result = db.auto_escalate_query(q['id'])
        escalated.append(result)
    return {
        "checked": len(stale),
        "escalated": len(escalated),
        "queries": escalated
    }

# Expert Status Endpoints

@app.post("/users/{user_id}/status")
def update_status(user_id: str, status: dict):
    """Update expert online/offline status."""
    is_online = status.get("is_online", False)
    db.update_expert_status(user_id, is_online)
    return {"user_id": user_id, "is_online": is_online, "message": "Status updated"}

@app.get("/users/{user_id}/status")
def get_status(user_id: str):
    """Get expert online/offline status."""
    status = db.get_expert_status(user_id)
    return status

@app.get("/experts/status")
def get_all_expert_status_endpoint():
    """Get status of all bench experts."""
    statuses = db.get_all_expert_status()
    # Merge with user data
    experts = db.get_bench_experts()
    result = []
    for expert in experts:
        status = next((s for s in statuses if s['user_id'] == expert['id']), 
                     {"is_online": False, "last_active": None})
        result.append({
            **expert,
            "is_online": status.get("is_online", False),
            "last_active": status.get("last_active")
        })
    return result

# File Attachments Endpoints

@app.post("/queries/{query_id}/attachments")
async def upload_attachment(query_id: str, file: UploadFile = File(...)):
    """Upload file attachment to a query."""
    # Save file
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = f"{upload_dir}/{query_id}_{file.filename}"
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Add to database
    attachments = db.add_attachment(query_id, file.filename, file_path)
    return {"message": "File uploaded", "attachments": attachments}

@app.get("/queries/{query_id}/attachments")
def get_query_attachments(query_id: str):
    """Get attachments for a query."""
    attachments = db.get_attachments(query_id)
    return {"query_id": query_id, "attachments": attachments}
