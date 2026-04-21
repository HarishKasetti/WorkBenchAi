import os
import json
import google.generativeai as genai
import chromadb
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Gemini (Requires GEMINI_API_KEY environment variable)
api_key = os.environ.get("GEMINI_API_KEY", "")
print(f"DEBUG: Loaded GEMINI_API_KEY: {'Set (length: ' + str(len(api_key)) + ')' if api_key else 'Not set'}")

if not api_key or api_key == "your_gemini_api_key_here":
    api_key = "mock-key"
    print("DEBUG: Using MOCK mode - no valid API key found")
else:
    print("DEBUG: Using REAL Gemini API")
    
genai.configure(api_key=api_key)
# Use the stable model name
model = genai.GenerativeModel('gemini-2.0-flash')

# Fix #8 — Use PersistentClient so the knowledge base survives server restarts
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="resolved_queries")

# Pre-populate some knowledge for Tier 1 RAG (skipped if docs already exist)
try:
    existing = collection.get(ids=["doc1", "doc2"])
    if len(existing.get("ids", [])) < 2:
        collection.add(
            documents=[
                "Docker compose networking issue where Container A cannot reach Container B. Solution: Ensure both are on the same custom bridge network and reference each other by service name.",
                "JWT token expiry not working. Solution: Check the ClockSkew configuration. Spring Security has a default clock skew that extends validity. Use the 'exp' claim."
            ],
            metadatas=[{"type": "tech"}, {"type": "tech"}],
            ids=["doc1", "doc2"]
        )
except Exception:
    pass

def classify_query(query_text: str):
    """Uses Gemini to classify the query, or falls back to keyword matching."""
    query_lower = query_text.lower()
    
    # Mental health keywords
    mental_keywords = ["burnout", "overwhelmed", "stress", "anxiety", "depression", "mental", "wellness", "health", "tired", "exhausted", "sad", "lonely", "worried"]
    # Tech keywords with specific skills mapping
    tech_keywords_map = {
        "java": "Java", "spring": "Spring", "docker": "Docker", "kubernetes": "Kubernetes", "k8s": "Kubernetes",
        "aws": "AWS", "azure": "Azure", "gcp": "GCP", "python": "Python", "javascript": "JavaScript",
        "react": "React", "angular": "Angular", "node": "Node.js", "sql": "SQL", "database": "Database",
        "api": "APIs", "git": "Git", "github": "GitHub", "ci/cd": "CI/CD", "jenkins": "Jenkins",
        "ml": "Machine Learning", "ai": "AI", "data": "Data Science", "cloud": "Cloud", "devops": "DevOps"
    }
    # Training keywords
    training_keywords = ["learn", "training", "course", "certification", "skill", "upskill", "study", "tutorial", "documentation", "guide", "how to"]
    
    detected_type = "tech"
    detected_priority = "low"
    detected_sentiment = "neutral"
    detected_skills = []
    
    # Check for mental health related content
    if any(kw in query_lower for kw in mental_keywords):
        detected_type = "mental"
        detected_priority = "high"
        detected_sentiment = "distressed"
        detected_skills = ["Wellness", "HR Support"]
    # Check for training content
    elif any(kw in query_lower for kw in training_keywords):
        detected_type = "training"
        detected_priority = "med"
        detected_skills = ["Learning & Development", "Training"]
    # Check for tech content - extract specific skills
    else:
        detected_type = "tech"
        detected_skills = []
        
        # Extract specific tech skills from query
        for keyword, skill_name in tech_keywords_map.items():
            if keyword in query_lower:
                if skill_name not in detected_skills:
                    detected_skills.append(skill_name)
        
        # If no specific skills found, add generic one
        if not detected_skills:
            detected_skills = ["Technical Support"]
        
        # Higher priority for urgent words
        urgent_words = ["urgent", "critical", "down", "broken", "fail", "error", "crash", "production"]
        if any(uw in query_lower for uw in urgent_words):
            detected_priority = "high"
            detected_sentiment = "frustrated"
    
    print(f"DEBUG classify_query: type={detected_type}, priority={detected_priority}, skills={detected_skills}")
    
    # Try Gemini API only if key is valid and not rate-limited
    if api_key != "mock-key":
        try:
            prompt = f"""
            You are an AI HR routing agent. Analyze the following employee query:
            "{query_text}"
            
            Output a valid JSON object with EXACTLY these keys:
            - type: one of "tech", "training", "mental"
            - priority: one of "low", "med", "high"
            - sentiment: e.g., "neutral", "frustrated", "distressed"
            - suggested_skills: a list of 1-3 short skill tags needed to resolve this
            
            Return ONLY the JSON. No markdown formatting or backticks.
            """
            response = model.generate_content(prompt)
            text = response.text.strip()
            
            import re
            json_match = re.search(r'\{[\s\S]*\}', text)
            if json_match:
                parsed = json.loads(json_match.group(0))
                normalized = {k.lower(): v for k, v in parsed.items()}
                return {
                    "type": normalized.get("type", detected_type).lower(),
                    "priority": normalized.get("priority", detected_priority).lower(),
                    "sentiment": normalized.get("sentiment", detected_sentiment).lower(),
                    "suggested_skills": normalized.get("suggested_skills", detected_skills)
                }
        except Exception:
            # Fall back to keyword-based detection on any API error
            pass
    
    return {
        "type": detected_type,
        "priority": detected_priority,
        "sentiment": detected_sentiment,
        "suggested_skills": detected_skills
    }

def rag_lookup(query_text: str):
    """Tier 1: Check past resolved queries in Vector DB.
    
    Returns a dict with 'document', 'similarity_score', and 'resolved_by' if the 
    best-match distance is < 1.0, proving the response came from the RAG knowledge base.
    Returns None if no sufficiently close match is found.
    """
    results = collection.query(
        query_texts=[query_text],
        n_results=1
    )
    if results and results['distances'] and results['distances'][0]:
        distance = results['distances'][0][0]
        print(f"DEBUG rag_lookup: best distance={distance:.4f} (threshold=1.0)")
        if distance < 1.0:  # Depending on embedding model, tune threshold
            print(f"DEBUG rag_lookup: RAG HIT — resolving via knowledge base")
            return {
                "document": results['documents'][0][0],
                "similarity_score": round(distance, 4),
                "resolved_by": "RAG"
            }
        else:
            print(f"DEBUG rag_lookup: RAG MISS — distance {distance:.4f} >= 1.0, escalating to bench")
    return None

def match_bench_expert(suggested_skills, bench_experts):
    """Tier 2: Match with best bench expert based on skills and workload."""
    print(f"DEBUG match_bench_expert: Looking for skills={suggested_skills}")
    print(f"DEBUG Available experts: {[(e['id'], e['skills'], e['workload'], e['max_workload']) for e in bench_experts]}")
    
    best_match = None
    highest_score = -1
    
    for expert in bench_experts:
        if expert['workload'] >= expert['max_workload']:
            print(f"DEBUG Expert {expert['id']} skipped - overloaded ({expert['workload']}/{expert['max_workload']})")
            continue  # Skip overloaded experts

        if not expert.get('is_online', True):  # Fix: skip offline experts
            print(f"DEBUG Expert {expert['id']} skipped - offline")
            continue
            
        # Skill intersection
        expert_skills = set(expert['skills'])
        query_skills = set(suggested_skills)
        skill_match_count = len(query_skills.intersection(expert_skills))
        
        # Calculate reputation-weighted score
        score = (skill_match_count * 10) + expert['reputation'] - expert['workload']
        
        print(f"DEBUG Expert {expert['id']}: skills={expert['skills']}, match_count={skill_match_count}, score={score}")
        
        if score > highest_score and skill_match_count > 0:
            highest_score = score
            best_match = expert
            
    # Fallback to highest reputation if no skill match but has capacity
    if not best_match:
        print(f"DEBUG No skill match found, trying fallback...")
        available = [e for e in bench_experts if e['workload'] < e['max_workload']]
        if available:
            best_match = max(available, key=lambda x: x['reputation'])
            print(f"DEBUG Fallback matched: {best_match['id']}")
        else:
            print(f"DEBUG No available experts!")
    else:
        print(f"DEBUG Best match: {best_match['id']} with score {highest_score}")
            
    return best_match


def generate_bench_analysis(query_text: str, expert: dict, base_analysis: dict) -> dict:
    """
    Generate bench-expert-specific AI analysis using keyword-based approach.
    Returns resolution_steps (actionable checklist) + assignment_reason (why this expert).
    Same fallback-first pattern as classify_query — no mandatory API call.
    """
    query_lower = query_text.lower()
    query_type  = base_analysis.get("type", "tech")
    skills      = base_analysis.get("suggested_skills", [])
    priority    = base_analysis.get("priority", "low")
    sentiment   = base_analysis.get("sentiment", "neutral")

    expert_name   = expert.get("name", "You")
    expert_skills = expert.get("skills", [])

    # ── Resolution Steps (keyword/type based) ──────────────────────────────────
    resolution_steps_map = {
        "mental": [
            "Acknowledge the employee's feelings without judgment and thank them for reaching out.",
            "Ask open-ended questions to understand the root cause (workload, team dynamics, or personal).",
            "Provide 2-3 immediate coping strategies (shutdown ritual, protected focus time, wins journal).",
            "Share your company's Employee Assistance Programme (EAP) link and encourage its use.",
            "Schedule a follow-up check-in for next week to monitor progress.",
        ],
        "training": [
            "Clarify the employee's current skill level and what they have already tried.",
            "Point them to the most relevant internal documentation, wiki, or recorded sessions first.",
            "Walk them through one hands-on example or demo to build foundational understanding.",
            "Share a curated list of external resources (official docs, courses, tutorials) for self-study.",
            "Offer to review their first attempt and provide constructive feedback.",
        ],
    }

    tech_steps_by_keyword = {
        "docker":      ["Check container networking — ensure both services share the same bridge network.",
                        "Verify service names are used as hostnames in Docker Compose, not localhost.",
                        "Inspect logs: `docker logs <container>` for the exact error.",
                        "Test connectivity: `docker exec -it <container> ping <service_name>`.",
                        "Add `depends_on` and healthchecks to prevent startup race conditions."],
        "kubernetes":  ["Run `kubectl describe pod <name>` to identify the failure reason.",
                        "Check resource limits — pods may be OOMKilled or CPU-throttled.",
                        "Verify the correct namespace: `-n <namespace>`.",
                        "Review Helm values.yaml for misconfigured environment variables.",
                        "Check `kubectl get events --sort-by=.lastTimestamp` for recent cluster events."],
        "aws":         ["Open AWS Cost Explorer, filter by Service, sort by highest cost MoM.",
                        "Check CloudWatch for Lambda functions with runaway invocations.",
                        "Review S3 lifecycle rules — ensure objects transition to cheaper tiers.",
                        "Enable AWS Budgets alerts to prevent surprise bills.",
                        "Use Trusted Advisor to flag idle resources (unattached EBS, unused EIPs)."],
        "react":       ["Open React DevTools Profiler and record a 30s interaction.",
                        "Check useEffect deps array — missing deps cause stale state and infinite loops.",
                        "Use React.memo or useMemo to prevent unnecessary re-renders.",
                        "Verify Redux state updates are not mutating references directly.",
                        "Run a production build and analyze bundle size for heavy imports."],
        "python":      ["Run `python -m pytest -v` and read the full traceback.",
                        "Use `pdb` or `breakpoint()` to step through the failing function.",
                        "Confirm the virtual environment is activated and deps are installed.",
                        "Check Python version compatibility for all third-party libraries used.",
                        "Add type hints and run `mypy` to catch type bugs statically."],
        "java":        ["Share the full stack trace — the root cause is always at the bottom.",
                        "Check HikariCP / connection pool config in application.properties.",
                        "Use `jstack <PID>` to detect thread deadlocks in the running JVM.",
                        "Verify staging DB security group allows persistent TCP connections.",
                        "Enable DEBUG: `logging.level.com.zaxxer.hikari=DEBUG` to trace pool events."],
        "spring":      ["Check for profile mismatches between staging and production properties.",
                        "Enable DEBUG: `logging.level.org.springframework=DEBUG`.",
                        "Use Actuator `/actuator/health` and `/actuator/env` to inspect runtime config.",
                        "Check for circular bean dependencies — they throw BeanCurrentlyInCreationException.",
                        "Verify Hikari pool settings: connectionTimeout, maximumPoolSize, idleTimeout."],
        "machine learning": [
                        "Compare feature schema between old and new ETL output — look for silent drops.",
                        "Run `df.describe()` and `df.isna().sum()` on new training data to spot drift.",
                        "Re-train on a rolling 30-day window to separate pre vs post-pipeline data.",
                        "Use SHAP values to identify which features changed contribution most.",
                        "Add data validation checks before each pipeline run (assert row counts, schema)."],
        "sql":         ["Run EXPLAIN ANALYZE on the slow query to identify full table scans.",
                        "Check for missing indexes on JOIN and WHERE columns.",
                        "Look for N+1 patterns — batch with IN() or JOIN instead.",
                        "Ensure transactions are committed/rolled back to prevent table locks.",
                        "Check vacuum/analyze schedule to keep query planner statistics fresh."],
        "devops":      ["Review the CI/CD pipeline logs for the first failed step.",
                        "Check environment variables and secrets — missing ones silently break deployments.",
                        "Verify Docker image tags — latest may point to an older broken build.",
                        "Test the deployment on a staging branch before merging to main.",
                        "Add rollback triggers in your pipeline for immediate recovery."],
    }

    if query_type == "mental":
        steps = resolution_steps_map["mental"]
    elif query_type == "training":
        steps = resolution_steps_map["training"]
    else:
        steps = None
        for kw, kw_steps in tech_steps_by_keyword.items():
            if kw in query_lower:
                steps = kw_steps
                break
        if not steps:
            steps = [
                "Reproduce the issue in a minimal isolated environment to confirm the root cause.",
                "Check recent code changes or dependency updates that may have introduced the regression.",
                "Review error logs carefully — the first occurrence is more informative than the latest.",
                "Search internal wiki and past resolved queries for similar issues.",
                "If unresolved after 2 hours, escalate with a detailed incident report.",
            ]

    # ── Assignment Reason ───────────────────────────────────────────────────────
    matched_skills = [s for s in skills if s in expert_skills]
    if matched_skills:
        skill_str = ", ".join(matched_skills[:2])
        reason = (
            f"Your profile includes {skill_str}, which directly matches the required skills for this query. "
            f"The AI routing engine scored you highest among available bench experts based on skill overlap "
            f"and your current workload capacity."
        )
    elif expert_skills:
        primary_skill = expert_skills[0]
        reason = (
            f"No exact skill match was found among online experts, so the AI selected you based on "
            f"your high reputation score and available capacity. Your expertise in {primary_skill} is "
            f"the closest match. Please do your best or escalate via the Escalations panel if needed."
        )
    else:
        reason = (
            "You have been assigned this query based on your availability and overall reputation. "
            "Please review the query carefully and reach out to Admin if you need additional support."
        )

    urgency_note = ""
    if priority == "high":
        urgency_note = (
            f" ⚠️ HIGH priority — the employee's sentiment is '{sentiment}'. "
            f"Please respond within 2 hours to stay within SLA."
        )
    elif priority == "med":
        urgency_note = " Please respond within 24 hours to stay within SLA."

    return {
        "type": query_type,
        "priority": priority,
        "sentiment": sentiment,
        "suggested_skills": skills,
        "resolution_steps": steps,
        "assignment_reason": reason + urgency_note,
    }


def generate_resume_bullets(expert_name: str, resolved_queries: list) -> dict:
    """
    Generate professional resume bullet points showcasing the expert's
    recent resolved queries and demonstrated skills. This acts as an AI
    Scraper to auto-build profiles for HR to pitch to clients.
    """
    if not resolved_queries:
        return {
            "summary": f"{expert_name} is a highly capable engineer, currently preparing for their next client engagement.",
            "bullets": ["Actively upskilling and awaiting complex technical assignments."]
        }

    # Aggregate stats and skills
    tech_queries = [q for q in resolved_queries if q.get('type') != 'mental' and not q.get('anonymous')]
    total_resolved = len(tech_queries)
    
    if total_resolved == 0:
        return {
            "summary": f"{expert_name} contributes to internal support and wellness initiatives.",
            "bullets": ["Provided confidential support and guidance to internal team members."]
        }

    all_skills = []
    for q in tech_queries:
        ai = q.get("ai_analysis", {})
        skills = ai.get("suggested_skills", [])
        all_skills.extend(skills)

    from collections import Counter
    skill_counts = Counter(all_skills)
    top_skills = [s for s, c in skill_counts.most_common(3)]
    
    bullets = []
    
    # Generate bullet about volume and top skills
    if top_skills:
        skill_str = ", ".join(top_skills)
        bullets.append(f"Successfully debugged and resolved {total_resolved} critical production and development issues, demonstrating deep expertise in {skill_str}.")
    else:
        bullets.append(f"Successfully resolved {total_resolved} technical incidents across various domains within the internal support platform.")

    # High priority incidents
    high_priority = [q for q in tech_queries if q.get("priority") == "high"]
    if high_priority:
        bullets.append(f"Acted as primary escalation point for {len(high_priority)} high-priority (SEV-1/SEV-2) engineering blockers, restoring service within tight SLAs.")

    # Specific examples based on recent queries
    recent = tech_queries[-2:] if len(tech_queries) >= 2 else tech_queries
    for q in recent:
        title = q.get('title', 'System Issue')
        skills_used = q.get('ai_analysis', {}).get('suggested_skills', [])
        tool = skills_used[0] if skills_used else "backend systems"
        bullets.append(f"Root-caused and resolved a complex '{title}' incident involving {tool}, preventing further team velocity degradation.")

    summary = (
        f"{expert_name} is a proven problem-solver with a track record of resolving critical technical blockers rapidly. "
        f"During their bench tenure, they operated as a Tier 3 expert, directly unblocking internal engineering teams."
    )

    return {
        "summary": summary,
        "bullets": bullets
    }
