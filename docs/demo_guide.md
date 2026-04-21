# 🚀 BenchAI Platform - Complete Demonstration Guide

This guide will walk you through a comprehensive, step-by-step demonstration of the **BenchAI Smart Workforce Platform**. It covers every role, feature, and workflow seeded into the system.

> **Tip:** Start your backend and frontend servers before presenting. 
> To reset the database to a fresh demo state at any time, run: `python seed_demo.py` in your backend folder.

## 🔐 Universal Demo Login Information
**All accounts use the same password:** `demo123`

| Role | Email | Name | Profile & Focus |
| :--- | :--- | :--- | :--- |
| **Employee** | `alex@techcorp.com` | Alex Chen | Standard Developer, looking for help |
| **Employee** | `riya@techcorp.com` | Riya Mehta | Standard Developer, faces performance issues |
| **Employee** | `vikram@techcorp.com` | Vikram Singh | Faces AWS billing issues |
| **Bench** | `priya@techcorp.com` | Priya Sharma | Tech Expert (Java, Spring Boot) |
| **Bench** | `meera@techcorp.com` | Meera Iyer | Wellness Coach (Burnout, Imposter Syndrome) |
| **Bench** | `arjun@techcorp.com` | Arjun Nair | DevOps Expert (Offline currently, assigned to project) |
| **Bench** | `sonia@techcorp.com` | Sonia Patel | ML / Python Expert |
| **HR** | `hr@techcorp.com` | Divya Rao | HR Manager (Pipeline & Cost analytics) |
| **Admin** | `admin@techcorp.com` | Kiran Bose | Admin (Security, Logs, Escalations) |

---

## 🎬 Step-by-Step Demo Script

### Phase 1: The Core Problem & Employee Experience
*Start at the Login Screen*

1. **Feature to Highlight:** The Login Screen. Mention the encrypted sessions (RSA-2048) and the Role Selectors.
2. **Action:** Click "Employee" and log in as `alex@techcorp.com`.
3. **Dashboard:** Show the Employee Dashboard. Explain that employees can see their active metrics and options to seek help.
4. **Raise a Query:** Navigate to **"Raise Query"**. 
   - Show how an employee can quickly submit a problem.
   - Mention that in the background, an AI engine classifies the query as Tech, Training, or Mental Wellness, and categorizes priority and sentiment.
5. **My Queries / Chat:** Navigate to **"My Queries"** and open **"Q-001"** (Spring Boot service not connecting).
   - This takes you to the chat interface.
   - Show the active chat thread between Alex and Priya. Explain that they are currently collaborating to resolve a blocker.

### Phase 2: Bench Utilization & Expert View
*Log out and log back in.*

1. **Action:** Click "Bench Expert" and log in as `priya@techcorp.com`.
2. **Feature to Highlight:** The Bench concept. Explain that Priya is highly skilled but currently between projects. Instead of sitting idle and costing the company money, she is being utilized to unblock active developers.
3. **Bench Dashboard:** Show her reputation score and assigned workload.
4. **Assigned Queries:** Navigate here and open **Q-001** again. Show how she sees the interaction from the expert side, allowing her to offer immediate solutions.

### Phase 3: Wellness and Anonymous Queries (Unique Selling Point)
*Log out and log back in.*

1. **Action:** Log in as `meera@techcorp.com` (Bench Expert).
2. **Context:** Explain that BenchAI isn't just for coding problems. It also connects employees experiencing burnout or imposter syndrome with HR or coaching experts on the bench.
3. **Action:** Open query **Q-003** (Experiencing mounting workplace stress) or **Q-007**.
4. **Feature to Highlight:** Notice that the sender identity is completely **Anonymous**. Emphasize the privacy features. Show the detailed, empathetic chat history in Q-003 that helped a stressed employee navigate a difficult phase.

### Phase 4: HR & Administrative Control
*Log out and log back in.*

1. **Action:** Log in as `hr@techcorp.com`.
2. **Analytics Dashboard:**
   - Show the high-level overviews: Bench burn rate, query resolutions, system ROI.
   - Explain that HR can finally see exactly what bench employees are working on.
3. **Bench Pool & Project Pipeline:** 
   - Navigate to **"Bench Pool"**. Show how HR can filter experts by skills and bench tenure (e.g., Sonia has been on bench for 21 days—flagged as a risk ⚠️).
   - Navigate to **"Project Pipeline"**. Show how the platform suggests assigning bench experts to upcoming projects (e.g., Arjun deployed to Project Phoenix).
4. **Skill Gaps:**
   - Navigate to **"Skill Gaps"**. Explain that because AI analyzes all employee queries across the company, HR gets an automatic, data-driven report of where the company lacks knowledge (e.g., if suddenly 40 queries are about Kubernetes, HR knows they need training or hiring).

### Phase 5: Security, Escalations, and Audits
*Log out and log back in.*

1. **Action:** Log in as `admin@techcorp.com`.
2. **Escalations:**
   - Navigate to **"Escalations"**. Show that Q-005 (ML model accuracy issue) was escalated to Tier 3 because it surpassed SLA deadlines or was too complex.
   - Show how the Admin can step in and assign external consultants or higher-level internal managers.
3. **Security (RSA Manager & Audit Logs):**
   - Navigate to **"RSA Manager"**. Briefly show the key rotation functions—proving this is enterprise-ready.
   - Navigate to **"Audit Logs"**. Show the immutable tracing of all system actions, fulfilling compliance standards.

---

## 🛠️ Typical Objections to Address During the Demo
- *"Is the chat data secure?"* -> Yes, highlight the E2E encryption and RSA Manager shown in the Admin tier.
- *"Will employees admit they need wellness help?"* -> Yes, point out the Anonymous query toggle and strict confidential design shown in Meera's account.
- *"How does the system know who to send a query to?"* -> Explain that the Python backend uses an NLP/LLM agent to process the query, determine the required skills (e.g., Postgres, React), and matches it via Vector/DB search to the most available Bench expert that possesses those skills.
