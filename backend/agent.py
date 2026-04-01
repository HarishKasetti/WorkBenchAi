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

# Initialize ChromaDB for Tier 1 RAG
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection(name="resolved_queries")

# Pre-populate some knowledge for Tier 1 RAG
try:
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
    """Tier 1: Check past resolved queries in Vector DB."""
    results = collection.query(
        query_texts=[query_text],
        n_results=1
    )
    if results and results['distances'] and results['distances'][0]:
        # Simple distance threshold check
        if results['distances'][0][0] < 1.0: # Depending on embedding model, tune threshold
            return results['documents'][0][0]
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
            continue # Skip overloaded experts
            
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
