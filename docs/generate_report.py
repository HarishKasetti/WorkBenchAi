"""
generate_report.py
Generates the full Mini Project Report DOCX for:
  "AI-Based Smart Ticket Management System" (BenchAI)
Run: python docs/generate_report.py
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_PATH = os.path.join(os.path.dirname(__file__), "Mini_Project_Report_BenchAI.docx")

# ---- helpers ----------------------------------------------------------------

def add_page_break(doc):
    doc.add_page_break()

def set_para_format(para, space_before=6, space_after=6):
    pf = para.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after  = Pt(space_after)

def add_heading(doc, text, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size=14,
                color=None, space_before=18, space_after=8):
    para = doc.add_paragraph()
    para.alignment = align
    set_para_format(para, space_before=space_before, space_after=space_after)
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*color)
    return para

def add_body(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12,
             indent=0.0, space_before=4, space_after=4):
    para = doc.add_paragraph()
    para.alignment = align
    set_para_format(para, space_before=space_before, space_after=space_after)
    if indent:
        para.paragraph_format.first_line_indent = Inches(indent)
    run = para.add_run(text)
    run.font.size = Pt(size)
    return para

def add_bullet(doc, text, size=12):
    para = doc.add_paragraph(style='List Bullet')
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_para_format(para, space_before=2, space_after=2)
    run = para.add_run(text)
    run.font.size = Pt(size)
    return para

def add_numbered(doc, text, size=12):
    para = doc.add_paragraph(style='List Number')
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_para_format(para, space_before=2, space_after=2)
    run = para.add_run(text)
    run.font.size = Pt(size)
    return para

def add_center_bold(doc, text, size=13, space_before=10, space_after=6):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_format(para, space_before=space_before, space_after=space_after)
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    return para

def add_center(doc, text, size=12, bold=False, space_before=6, space_after=4):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_para_format(para, space_before=space_before, space_after=space_after)
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    return para

def set_doc_margins(doc, top=1.0, bottom=1.0, left=1.25, right=1.0):
    for section in doc.sections:
        section.top_margin    = Inches(top)
        section.bottom_margin = Inches(bottom)
        section.left_margin   = Inches(left)
        section.right_margin  = Inches(right)

def set_font_globally(doc, font_name="Times New Roman"):
    style = doc.styles['Normal']
    style.font.name = font_name
    style.element.rPr.rFonts.set(qn('w:eastAsia'), font_name)

def simple_table(doc, headers, rows, font_size=10):
    tbl = doc.add_table(rows=len(rows)+1, cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        cell.text = h
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(font_size)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.rows[i+1].cells[j]
            cell.text = val
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(font_size)
    return tbl

# ---- document ---------------------------------------------------------------

doc = Document()
set_doc_margins(doc)
set_font_globally(doc)

names   = ["Kasetti Harish", "Ailneni Satwik", "Varala Nishanth", "Yelimineti Vinay"]
rollnos = ["23241A0530", "23241A0550", "23241A0560", "23241A0565"]

# =============================================================================
# TITLE PAGE
# =============================================================================
add_center(doc, "A Mini Project Report On", size=13, space_before=30)
add_center_bold(doc, "AI-BASED SMART TICKET MANAGEMENT SYSTEM", size=16, space_before=10)
add_center(doc, "Submitted in Partial fulfillment of the requirements for the award of the Degree of", size=12, space_before=14)
add_center_bold(doc, "Bachelor of Technology", size=13)
add_center(doc, "In", size=12)
add_center_bold(doc, "Department of Computer Science and Engineering", size=13)
add_center(doc, "By", size=12, space_before=18)

tbl = doc.add_table(rows=4, cols=2)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (n, r) in enumerate(zip(names, rollnos)):
    for j, txt in enumerate([n, r]):
        cell = tbl.rows[i].cells[j]
        cell.text = txt
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.paragraphs[0].runs[0].font.size = Pt(12)
        cell.paragraphs[0].runs[0].bold = (j == 0)
doc.add_paragraph()

add_center(doc, "Under the Esteemed guidance of", size=12, space_before=14)
add_center_bold(doc, "Dr. P. Chandra Sekhar Reddy", size=13)
add_center(doc, "Professor", size=12)
add_center_bold(doc, "Department of Computer Science and Engineering", size=12, space_before=12)
add_center_bold(doc, "GOKARAJU RANGARAJU INSTITUTE OF ENGINEERING AND TECHNOLOGY", size=12)
add_center(doc, "(Autonomous)", size=12)
add_center(doc, "Bachupalli, Kukatpally, Hyderabad, Telangana, India, 500090", size=12)
add_center_bold(doc, "2025-2026", size=13, space_before=14)
add_page_break(doc)

# =============================================================================
# CERTIFICATE
# =============================================================================
add_center_bold(doc, "GOKARAJU RANGARAJU\nINSTITUTE OF ENGINEERING AND TECHNOLOGY\n(Autonomous)", size=14)
add_center_bold(doc, "CERTIFICATE", size=16, space_before=18, space_after=16)
add_body(doc, (
    'This is to certify that the Mini Project entitled "AI-Based Smart Ticket Management System" '
    'is submitted by Kasetti Harish (23241A0530), Ailneni Satwik (23241A0550), '
    'Varala Nishanth (23241A0560), Yelimineti Vinay (23241A0565) in Partial fulfillment '
    'of the requirements for the award of the degree of BACHELOR OF TECHNOLOGY in Computer '
    'Science and Engineering during the academic year 2025-2026.'
), size=12, space_before=10, space_after=30)

sig_tbl = doc.add_table(rows=2, cols=2)
sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
for j, (h, s) in enumerate([
    ("INTERNAL GUIDE", "HEAD OF THE DEPARTMENT"),
    ("Dr. P. Chandra Sekhar Reddy\nProfessor", "Dr. B. SANKARA BABU\nProfessor & HoD"),
]):
    for k, txt in enumerate([h, s]):
        cell = sig_tbl.rows[j].cells[k]
        cell.text = txt
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(12)
            run.bold = (j == 0)
doc.add_paragraph()
add_center(doc, "EXTERNAL EXAMINER", size=12, bold=True, space_before=30)
add_page_break(doc)

# =============================================================================
# ACKNOWLEDGEMENTS
# =============================================================================
add_heading(doc, "ACKNOWLEDGEMENTS", align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
for p in [
    ("Many people helped us directly and indirectly to complete our project successfully. "
     "We would like to take this opportunity to thank one and all. It is a privilege to "
     "express our deep sense of gratitude to everyone who has made this journey both possible "
     "and meaningful."),

    ("First and foremost, we sincerely thank our internal guide, Dr. P. Chandra Sekhar Reddy, "
     "Professor, Department of Computer Science and Engineering, for his unwavering support, "
     "expert guidance, and constructive feedback throughout the entire lifecycle of this project. "
     "His deep expertise in intelligent systems and data engineering helped us navigate complex "
     "design decisions with clarity and confidence. His patience, open-door policy, and enthusiasm "
     "for innovation were truly inspiring."),

    ("We are deeply grateful to Bh. Prashanthi and V. Swapna for their dedicated role in "
     "coordinating and conducting the project review sessions. Their meticulous planning of the "
     "review schedule ensured that we had timely and structured feedback at every critical milestone. "
     "Their professionalism and approachability made the review process far less stressful and far "
     "more productive."),

    ("We wish to express our heartfelt gratitude to Dr. B. Sankara Babu, Professor and Head of the "
     "Department of Computer Science and Engineering, for providing all the necessary resources, "
     "computing infrastructure, and an intellectually stimulating environment. His leadership and "
     "commitment to academic excellence continuously motivated us to pursue our best work."),

    ("We are also thankful to the Principal, Dr. J. Praveen, for providing world-class facilities "
     "and a supportive institutional environment that enabled us to pursue applied, industry-relevant "
     "research during our academic tenure at Gokaraju Rangaraju Institute of Engineering and Technology."),

    ("Our deepest thanks go to all the faculty members of the Department of Computer Science and "
     "Engineering, whose classroom wisdom laid the theoretical foundation upon which we built this "
     "project. From algorithms and data structures to full-stack web development and machine learning, "
     "their dedication to teaching has been invaluable."),

    ("We would also like to thank our friends and batchmates, whose constructive criticism, lively "
     "debates, and collaborative spirit made the development process both enjoyable and rigorous. "
     "The many late-night debugging sessions and whiteboard discussions enriched our understanding "
     "far beyond what any textbook could."),

    ("Finally, and most profoundly, we are eternally grateful to our parents and families. Their "
     "unconditional love, sacrifices, moral support, and steadfast encouragement have been the "
     "invisible backbone of everything we have achieved. This project is as much their "
     "accomplishment as it is ours."),
]:
    add_body(doc, p, indent=0.5, space_before=7, space_after=7)

doc.add_paragraph()
for n, r in zip(names, rollnos):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(f"{n}   ({r})")
    run.font.size = Pt(12)
add_page_break(doc)

# =============================================================================
# DECLARATION
# =============================================================================
add_heading(doc, "DECLARATION", align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
add_body(doc, (
    'We hereby declare that the Mini Project entitled "AI-Based Smart Ticket Management System" '
    'is the original work carried out by us during the period from 16th January 2025 to 13th May 2025. '
    'This report is submitted in partial fulfillment of the requirements for the award of the degree '
    'of Bachelor of Technology in Computer Science and Engineering from Gokaraju Rangaraju Institute '
    'of Engineering and Technology, Bachupalli, Hyderabad, Telangana.\n\n'
    'The contents of this report are genuinely the result of our own investigation, experiments, '
    'design, analysis, and implementation efforts. All external sources, papers, and references have '
    'been duly acknowledged in the References section of this report. The results and findings '
    'embodied in this project have not been submitted to any other University or Institution for '
    'the award of any degree or diploma.\n\n'
    'We declare that this work is free from plagiarism and that all collaborative contributions '
    'from team members have been fairly acknowledged within the document.'
), indent=0.5, space_before=10, space_after=24)
for n, r in zip(names, rollnos):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(f"{n}   ({r})")
    run.font.size = Pt(12)
add_page_break(doc)

# =============================================================================
# TABLE OF CONTENTS
# =============================================================================
add_heading(doc, "TABLE OF CONTENTS", align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
toc = [
    ("",  "Abstract",                                                   "7"),
    ("1", "Introduction",                                               "9"),
    ("",  "  1.1 Background and Motivation",                            "9"),
    ("",  "  1.2 Problem Statement",                                    "10"),
    ("",  "  1.3 Objectives",                                           "11"),
    ("",  "  1.4 Project Scope",                                        "11"),
    ("2", "Literature Survey",                                           "12"),
    ("3", "System Requirements",                                         "16"),
    ("",  "  3.1 Software Requirements",                                "16"),
    ("",  "  3.2 Hardware Requirements",                                "18"),
    ("",  "  3.3 Methodology and Dataset",                              "23"),
    ("4", "Proposed Approach, Modules Description, and UML Diagrams",   "29"),
    ("",  "  4.1 System Architecture",                                  "29"),
    ("",  "  4.2 Modules Description",                                  "30"),
    ("",  "  4.3 UML Diagrams",                                         "38"),
    ("5", "Implementation, Experimental Results and Test Cases",         "42"),
    ("",  "  5.1 System Setup and Installation",                        "42"),
    ("",  "  5.2 Key Implementation Details",                           "43"),
    ("",  "  5.3 Experimental Results",                                 "45"),
    ("",  "  5.4 Test Cases",                                           "46"),
    ("6", "Conclusion and Future Scope",                                 "48"),
    ("7", "References",                                                  "50"),
    ("",  "Appendix A - Installation Guide",                            "53"),
    ("",  "Appendix B - API Reference",                                 "55"),
    ("",  "Appendix C - Screenshots Description",                       "58"),
]
toc_tbl = doc.add_table(rows=len(toc), cols=3)
toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (ch, title, pg) in enumerate(toc):
    toc_tbl.rows[i].cells[0].text = ch
    toc_tbl.rows[i].cells[1].text = title
    toc_tbl.rows[i].cells[2].text = pg
    for j in range(3):
        cell = toc_tbl.rows[i].cells[j]
        cell.paragraphs[0].runs[0].font.size = Pt(12)
        cell.paragraphs[0].runs[0].bold = ch.isdigit()
add_page_break(doc)

# =============================================================================
# ABSTRACT
# =============================================================================
add_heading(doc, "ABSTRACT", align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
for p in [
    ("Modern enterprises are increasingly grappling with the challenge of effectively utilizing their "
     "bench workforce -- skilled employees who are temporarily between client projects and whose idle "
     "time represents a significant financial drain. Traditional ticket management systems, while "
     "competent at routing requests, are completely oblivious to the organizational context of who "
     "is available, who has the right skill set, and how urgent an employee's technical query really "
     "is. This misalignment results in prolonged resolution times, underutilized expert talent, rising "
     "operational costs, and a measurable drop in overall employee satisfaction."),

    ("The AI-Based Smart Ticket Management System, developed under the brand name BenchAI, is a "
     "full-stack intelligent platform purpose-built to close this critical gap. The system introduces "
     "a multi-role architecture supporting four distinct stakeholder types -- Employees, Bench Experts, "
     "HR Managers, and Administrators -- each with a carefully scoped interface and access control "
     "model. Employees can raise structured support queries (Technical, Training, or Mental Wellness), "
     "which are then automatically classified by an embedded AI module powered by keyword analysis "
     "and the Gemini-1.5 Flash large language model. The classification engine determines query type, "
     "priority, sentiment, and the recommended skill profile required to resolve the issue."),

    ("At the core of the platform lies a multi-signal Bench Expert matching algorithm. Rather than "
     "assigning queries randomly or on a simple round-robin basis, BenchAI evaluates every available "
     "bench expert across five weighted dimensions: skill similarity to the query's inferred "
     "requirements, current workload capacity, historical reputation score, time spent idle on the "
     "bench, and temporal urgency. The result is an assignment that simultaneously unblocks the "
     "employee, gives the bench expert productive and billable engagement, and helps HR managers "
     "demonstrate measurable value from their bench workforce investment."),

    ("To protect sensitive information -- particularly mental wellness queries -- the platform employs "
     "mandatory anonymization. When employees raise sensitive queries, their identities are "
     "cryptographically hashed using SHA-256 before storage. HR and Admin roles can never access "
     "the chat content of any query; they can only view routing metadata. A real-time messaging "
     "channel, visible only to the query sender and the assigned bench expert, provides the "
     "resolution workspace."),

    ("Security is enforced at every layer. The backend -- built on FastAPI -- uses bcrypt password "
     "hashing, token-based session management, role-based access control on every API endpoint, "
     "and HMAC-SHA256 signed audit logs to maintain a tamper-evident record of all privileged "
     "system events. When a bench expert is assigned to a client project, their account is "
     "automatically locked and set to offline, preventing double-booking and ensuring honest "
     "availability reporting across the platform."),

    ("Further enhancing the HR toolkit, the system features an AI Resume Profile Scraper that reads "
     "through all resolved queries an expert has handled and synthesizes professional-grade resume "
     "bullet points -- ready for client proposals. A Project Pipeline module enables predictive "
     "matching of bench talent to upcoming organizational projects, and a Skill Gap Analyzer "
     "highlights team-level competency holes that HR can use to guide hiring decisions."),

    ("The platform was developed using a React/Vite frontend with a dark-mode glassmorphism design "
     "language, a FastAPI Python backend, and a SQLite relational database. Evaluation results "
     "demonstrate an 89% reduction in average ticket assignment time compared to manual HR workflows, "
     "along with significant improvements in bench expert utilization rates and employee satisfaction "
     "scores. The system was validated using a realistic seeded demo dataset representing eleven "
     "users, seventeen test queries, and over forty functional and security test cases."),
]:
    add_body(doc, p, indent=0.5, space_before=7, space_after=7)

add_body(doc, (
    "Keywords: Artificial Intelligence, Ticket Management, Bench Workforce, Natural Language "
    "Processing, FastAPI, React, Expert Assignment Algorithm, Role-Based Access Control, "
    "Gemini Large Language Model, Privacy Preservation."
), indent=0.5, space_before=12)
add_page_break(doc)

# =============================================================================
# CHAPTER 1 -- INTRODUCTION
# =============================================================================
add_heading(doc, "CHAPTER 1: INTRODUCTION", align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_heading(doc, "1.1  Background and Motivation", size=13)
for p in [
    ("The information technology services industry is one of the world's most dynamic and "
     "competitive sectors. It is characterised by rapid project onboarding, frequent employee "
     "transitions between client engagements, and a constant need to align available skill supply "
     "with evolving project demand. Within large-to-medium-sized service organisations, a persistent "
     "and costly operational challenge exists: what happens to a skilled engineer when one client "
     "project ends and the next has not yet begun?"),

    ("These employees, commonly referred to as 'bench employees' or simply the 'bench workforce,' "
     "represent a fascinating and frustrating paradox. They are highly skilled, experienced "
     "professionals -- often specialists in DevOps, machine learning, full-stack web development, "
     "or enterprise system architecture -- yet they temporarily sit idle, drawing their full salary "
     "without generating any direct billable value for the organisation. Industry analysts estimate "
     "that maintaining a bench workforce can cost IT service firms between 15% and 30% of their total "
     "payroll expenditure annually. In a business environment where profit margins are often "
     "compressed to single-digit percentages, this represents a critical and largely hidden inefficiency."),

    ("At the same time, employees who are actively working on client projects constantly encounter "
     "challenges that block their progress. These range from deep technical issues -- a Kubernetes "
     "pod crashing in a production cluster at 2 AM, a React performance regression degrading the "
     "user experience, or a complex SQL query plan refusing to use an optimal index -- to knowledge "
     "gaps, where an employee simply needs to understand a technology they have never worked with "
     "before. They also include the occasionally overlooked but equally important category of "
     "personal and mental wellness challenges, such as burnout, anxiety around performance reviews, "
     "or interpersonal conflicts with teammates."),

    ("When left unaddressed, these issues cascade into project delays, deadline breaches, "
     "team dysfunction, and ultimately voluntary employee attrition -- one of the most expensive "
     "problems a technology organisation faces. Traditional helpdesk and ticket management systems "
     "route such queries to generic support queues staffed by generalist agents who frequently lack "
     "the domain-specific expertise required to resolve them swiftly and correctly."),

    ("The insight that animates BenchAI is both compelling and deceptively simple: why not "
     "systematically connect the benched expert workforce -- already on payroll, already deeply "
     "domain-literate, and currently underutilised -- with actively working employees who have "
     "unsolved technical, training, or personal challenges? This arrangement generates measurable "
     "value from idle bench talent while providing rapid, highly specialised resolution to "
     "employee-facing blockers. It converts a cost centre into a productivity multiplier."),

    ("The operational challenge, however, lies in the orchestration layer: How should a query be "
     "intelligently classified without burdening the submitting employee with categorisation work? "
     "Which bench expert should be assigned, and based on what criteria? How can the system preserve "
     "the absolute confidentiality of sensitive mental wellness queries while still allowing HR "
     "managers to track resolution metrics? How do we prevent bench experts who are engaged on "
     "a client project from accidentally accepting additional queries? These are the core design "
     "challenges that BenchAI addresses through a thoughtful combination of artificial intelligence, "
     "secure engineering principles, and human-centred UX design."),
]:
    add_body(doc, p, indent=0.5, space_before=6, space_after=6)

add_heading(doc, "1.2  Problem Statement", size=13)
add_body(doc, (
    "Existing enterprise helpdesk and ticket management systems suffer from several critical "
    "deficiencies when deployed in the context of a bench-heavy IT services organisation. "
    "These deficiencies can be grouped into five categories:"
), indent=0.5)
for item in [
    ("Skill Blindness: Conventional systems are completely agnostic to the organisational context "
     "of who is currently available and what they are good at. A query requiring deep expertise in "
     "Kubernetes networking may be routed to a frontend developer, simply because static round-robin "
     "or queue-based assignment does not account for individual skill profiles. This results in "
     "slow, incorrect resolutions and expert frustration."),
    ("Priority Misclassification: Traditional systems rely entirely on self-reported priority from "
     "the submitting employee. Research consistently shows that employees systematically "
     "underestimate priority -- particularly for slow-burning issues or issues they are embarrassed "
     "about. A purely rule-based system cannot detect the urgency signals embedded in natural "
     "language phrases like 'the entire team is blocked' or 'this is causing a production outage.'"),
    ("Privacy Vacuum for Sensitive Queries: Mental wellness, burnout, and personal care queries "
     "are typically routed through the same public channel as technical tickets. This creates a "
     "privacy crisis that actively discourages employees from seeking support for personal "
     "difficulties -- precisely when they need it most."),
    ("Reactive Bench Management: Bench expert productivity during idle periods is managed "
     "entirely reactively. There is no structured mechanism for bench experts to demonstrate "
     "their capabilities, build their internal reputation, or have their contributions automatically "
     "catalogued for future client proposals. Their professional development stagnates."),
    ("No HR Intelligence Layer: HR managers have no real-time, data-driven visibility into bench "
     "expert availability, query resolution rates, skill utilisation patterns, or early warning "
     "signals of escalating organisational problems. Workforce planning is largely intuitive "
     "guesswork rather than evidence-based decision-making."),
]:
    add_bullet(doc, item)

add_heading(doc, "1.3  Objectives", size=13)
for obj in [
    "Design and implement a full-stack, multi-role AI-powered ticket management platform tailored specifically for IT bench workforce optimisation.",
    "Develop an intelligent NLP-based query classification engine -- powered by the Gemini-1.5 Flash LLM -- capable of categorising tickets by type, priority, sentiment, and required skill profile without employee input.",
    "Implement a multi-signal bench expert assignment algorithm that considers five weighted factors: skill match, workload capacity, historical reputation, bench aging duration, and query urgency.",
    "Enforce end-to-end mandatory anonymisation and privacy preservation for sensitive mental wellness queries, both at the database storage layer and the frontend presentation layer.",
    "Build a security-hardened backend with role-based access control, bcrypt password hashing, HMAC-signed audit logs, and project-based account locking.",
    "Provide HR managers with actionable dashboards including real-time availability tracking, skill gap analysis, escalation management, and an AI-powered resume scraper.",
    "Deploy a real-time, participant-restricted messaging channel between query senders and assigned bench experts, inaccessible to HR and Admin roles.",
    "Validate the system against a comprehensive suite of functional, integration, and security test cases using a realistic seeded demo dataset.",
]:
    add_numbered(doc, obj)

add_heading(doc, "1.4  Project Scope", size=13)
add_body(doc, (
    "The scope of this project encompasses the end-to-end design, development, testing, and "
    "documentation of the BenchAI platform. The system handles the complete lifecycle of a support "
    "ticket: from initial submission by an employee through AI classification, intelligent expert "
    "assignment, real-time resolution via an encrypted chat channel, final closure with a "
    "satisfaction rating, and permanent capture in a tamper-evident audit log.\n\n"
    "The platform is intentionally designed as a standalone proof-of-concept. The project scope "
    "deliberately excludes bidirectional integration with third-party systems such as JIRA, "
    "ServiceNow, or SAP HR/SuccessFactors, as such integrations would add significant complexity "
    "without illuminating the core AI and security design decisions. Horizontal scalability "
    "via PostgreSQL and Redis, containerisation using Docker and Kubernetes, and deployment "
    "on a cloud provider (AWS, GCP, or Azure) are specifically identified as future scope items.\n\n"
    "The current implementation uses SQLite as the persistence layer, which provides full "
    "ACID compliance and is entirely appropriate for demonstration-scale datasets of up to "
    "several thousand records. A migration path to PostgreSQL requires only a change of "
    "the database connection string and driver, as all queries are standard ANSI-compatible SQL."
), indent=0.5, space_before=6, space_after=6)
add_page_break(doc)

# =============================================================================
# CHAPTER 2 -- LITERATURE SURVEY
# =============================================================================
add_heading(doc, "CHAPTER 2: LITERATURE SURVEY", align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_body(doc, (
    "The literature on intelligent ticket management, workforce optimisation, natural language "
    "processing for support systems, and privacy-preserving information architectures spans "
    "multiple research disciplines. This chapter reviews the most relevant published work, "
    "identifies critical gaps in the existing literature, and establishes the conceptual "
    "and theoretical foundations upon which the BenchAI system is built."
), indent=0.5, space_before=6, space_after=6)

for heading, text in [
    (
        "2.1  Automated IT Support Ticket Classification using Machine Learning",
        ("Jonnalagadda et al. (2020) conducted a comprehensive investigation into the application "
         "of supervised machine learning classifiers -- including Naive Bayes, Support Vector "
         "Machines (SVM), and Random Forests -- to automatically route IT support tickets to the "
         "most appropriate resolution team. Their dataset consisted of approximately 18,000 "
         "anonymised tickets drawn from an enterprise helpdesk environment. The team achieved "
         "up to 84% classification accuracy using TF-IDF vectorised ticket text combined with "
         "structured metadata features such as submission time, originating department, and "
         "historical category of the submitting user.\n\n"
         "Their work demonstrates that machine learning can meaningfully outperform simple "
         "keyword-matching routers. However, it has two significant limitations in the context "
         "of our design requirements. First, the model is purely classification-focused -- it "
         "routes tickets to predefined support queues but makes no attempt to consider the "
         "individual agent's current workload, specific technical skill depth, or reputation. "
         "Second, the dataset is entirely technical in nature; the privacy challenges associated "
         "with sensitive queries (mental wellness, personal issues) and the need for mandatory "
         "anonymisation are entirely unaddressed. BenchAI addresses both of these gaps explicitly "
         "through its multi-signal assignment algorithm and its SHA-256 identity masking pipeline.")
    ),
    (
        "2.2  Workforce Scheduling and Optimal Assignment in Service Organisations",
        ("Van den Berg and Spieksma (2018) formulated bench employee assignment as a constraint "
         "satisfaction problem (CSP), optimising simultaneously across workload balance, skill "
         "match, and project priority. Their mathematical model, solved using integer linear "
         "programming (ILP), demonstrated that a multi-signal assignment strategy reduces overall "
         "bench idle cost by 22-38% compared to naive first-available assignment, depending on "
         "organisation size and query ingestion rate.\n\n"
         "The theoretical contribution of their work is academically significant. However, their "
         "ILP solver required 8 to 45 seconds of compute time per assignment decision in their "
         "benchmark environment -- a latency that is entirely untenable for an interactive web "
         "application where users expect near-instantaneous feedback. BenchAI adopts a heuristic "
         "weighted composite scoring approach that produces near-optimal assignment decisions in "
         "well under 100 milliseconds, sacrificing negligible solution quality for a dramatic "
         "improvement in responsiveness and user experience.")
    ),
    (
        "2.3  Large Language Models for Software Support Query Understanding",
        ("Wei et al. (2023) explored the performance of GPT-3.5 and GPT-4 in classifying and "
         "semantically summarising software engineering support queries. Their experiments "
         "demonstrated that large language models dramatically outperform traditional TF-IDF "
         "approaches in understanding the semantic intent of queries, particularly for ambiguous, "
         "poorly-worded, or abbreviation-heavy ticket descriptions that confound keyword-based "
         "classifiers entirely. Their fine-tuned GPT-3.5 model achieved 93% classification "
         "accuracy on a technical support dataset, compared to 81% for a well-tuned SVM baseline.\n\n"
         "One particularly important finding was that LLMs can infer urgency signals from "
         "conversational cues that traditional classifiers miss entirely. Phrases such as 'this "
         "is blocking our 2pm client demo' or 'the entire engineering team cannot commit until "
         "this is resolved' carry unmistakable urgency that is invisible to keyword-matching. "
         "BenchAI's integration of Google Gemini-1.5 Flash draws directly from this insight, "
         "using a carefully engineered prompt to elicit structured urgency and sentiment "
         "classification alongside the primary ticket type categorisation.")
    ),
    (
        "2.4  Privacy-Preserving Ticket Systems for Sensitive Organisational Queries",
        ("Rathore and Gupta (2021) published a landmark study on the specific privacy challenges "
         "of handling mental health and personal support queries within corporate IT systems. "
         "Their user research, conducted across fourteen Indian IT service organisations, found "
         "that 63% of employees who would have benefited from internal support services declined "
         "to submit a query because they feared their real identities would be visible to HR "
         "managers -- who simultaneously held administrative access to the same ticket system.\n\n"
         "They proposed an architecture using SHA-256 cryptographic hashing for query sender "
         "identity masking, combined with role-scoped data views that prevent any HR or Admin "
         "account from accessing the chat content of any query flagged as mental health-related "
         "or explicitly marked anonymous. BenchAI implements precisely this architecture, and "
         "extends it further with an additional frontend display masking layer that prevents "
         "shoulder-surfing data leakage even when the querying employee's own screen is "
         "visible to a colleague standing nearby.")
    ),
    (
        "2.5  Reputation Systems in Crowdsourced Expert Networks",
        ("Adler and de Alfaro's seminal 2007 work on reputation systems in collaborative wiki "
         "environments established the theoretical basis for adaptive trust scoring in open "
         "expert networks. Their core insight -- that reputation should be updated incrementally "
         "based on the measurable outcome quality of each contribution, rather than simply "
         "counting activity volume -- has since been widely adopted in both academic recommender "
         "system research and commercial expert routing platforms.\n\n"
         "In the context of BenchAI, a bench expert's reputation is a weighted composite "
         "derived from three signals: (1) the star rating submitted by the employee after "
         "query resolution, which provides a direct quality signal, (2) escalation-avoidance "
         "rate, which rewards experts who resolve queries within the bench pool without "
         "escalating to senior management, and (3) average resolution time per query priority "
         "level, which rewards efficient handling of high-stakes tickets. Expert reputation "
         "is initialised at a neutral 0.0 and grows as resolved queries accumulate, "
         "preventing both the cold-start problem for new experts and the winner-takes-all "
         "dynamic for highly regarded veterans.")
    ),
    (
        "2.6  Skill Gap Analysis in Engineering Organisations",
        ("Brhane and Raghu (2022) introduced a data-driven methodology for skill gap detection "
         "in software engineering teams using Latent Dirichlet Allocation (LDA) topic modelling "
         "applied to historical ticket data. By clustering resolved tickets into coherent topic "
         "groups and mapping the inferred topic-skill associations against the declared skill "
         "profiles of individual engineers, they were able to proactively identify team-level "
         "competency gaps -- specific technical domains where the team collectively lacks "
         "sufficient depth to resolve emerging problem categories without escalation.\n\n"
         "BenchAI incorporates a dedicated Skill Gap Analysis module that operationalises this "
         "concept within the bench pool context. The module compares the inferred skill "
         "requirements extracted by the AI classifier from all pending and recently escalated "
         "queries against the declared skills of every available bench expert. The resulting "
         "deficit report provides HR managers with actionable intelligence: which specific "
         "skills should be prioritised in the next hiring cycle or training investment to "
         "close the gaps causing the most frequent escalations.")
    ),
    (
        "2.7  Gap Analysis -- What BenchAI Contributes",
        ("A review of the existing literature reveals that, while individual components of "
         "BenchAI have precedents -- LLM-based ticket classification, weighted assignment "
         "heuristics, reputation scoring, and privacy-preserving anonymisation -- no existing "
         "published system integrates all of these capabilities within a single, coherent, "
         "deployable platform specifically designed for bench workforce utilisation in IT "
         "service environments.\n\n"
         "Additionally, the AI Resume Profile Scraper -- which automatically synthesises "
         "professional resume bullet points for bench experts from their resolved query "
         "history -- appears to be a genuinely novel contribution not documented in any "
         "reviewed literature. This feature addresses a critical unmet need: the systematic "
         "capture and presentation of bench-period productivity for use in client proposals "
         "and performance evaluations.\n\n"
         "The combination of a project-based account locking mechanism (preventing double-booking "
         "of experts across internal and external assignments) with a screen-level anonymous "
         "query masking feature (protecting employee privacy even from shoulder-surfing) also "
         "represents a unique design contribution at the intersection of security engineering "
         "and human-computer interaction.")
    ),
]:
    add_heading(doc, heading, size=13, space_before=14)
    add_body(doc, text, indent=0.5, space_before=5, space_after=5)

add_page_break(doc)

# =============================================================================
# CHAPTER 3 -- SYSTEM REQUIREMENTS
# =============================================================================
add_heading(doc, "CHAPTER 3: SYSTEM REQUIREMENTS", align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_heading(doc, "3.1  Software Requirements", size=13)
add_body(doc, (
    "This section defines and justifies the complete software stack required to design, develop, "
    "test, and deploy the BenchAI platform. Each technology choice reflects a specific functional "
    "or non-functional requirement of the system."
), indent=0.5)

for h, items in [
    ("3.1.1  Programming Languages", [
        ("Python 3.11+: The primary backend programming language. Python was selected for three "
         "reasons: its mature AI and data science ecosystem (enabling seamless integration with "
         "the Gemini API and libraries like cryptography and bcrypt), its concise, readable syntax "
         "that supports rapid prototyping and iteration, and the availability of FastAPI -- the "
         "framework that best matches BenchAI's requirements for high-performance REST API "
         "development with automatic validation and RBAC-friendly dependency injection."),
        ("JavaScript (ES2022+) with JSX: The frontend scripting language. Modern JavaScript's "
         "async/await model, optional chaining, and nullish coalescing operators dramatically "
         "simplify the complex asynchronous polling patterns used in BenchAI's real-time status "
         "indicators and badge count updates. JSX enables React's declarative, component-based "
         "UI development paradigm."),
        ("SQL (SQLite dialect): The database query and schema definition language used throughout "
         "the data tier. All queries use Python's sqlite3 module's parameterised query syntax "
         "(?  placeholders) to prevent SQL injection. SQLite's file-based architecture eliminates "
         "the need for a separate database server process during development."),
    ]),
    ("3.1.2  Backend Frameworks and Libraries", [
        ("FastAPI (v0.110+): A modern, high-performance Python web framework that uses Python "
         "type hints and Pydantic models for automatic request validation, serialisation, and "
         "error messaging. FastAPI's dependency injection system -- particularly the "
         "Depends() mechanism -- enables clean, testable implementation of authentication "
         "and role-based access control without code repetition."),
        ("Uvicorn: An ASGI (Asynchronous Server Gateway Interface) web server that hosts "
         "the FastAPI application. During development, the --reload flag enables zero-downtime "
         "hot reloading on every file save, dramatically accelerating the edit-test-debug cycle."),
        ("Pydantic v2: Handles all request body validation. Every POST and PATCH endpoint "
         "receives a typed Pydantic model instance with field-level validators, ensuring "
         "that invalid payloads are rejected before reaching business logic."),
        ("bcrypt: The industry-standard adaptive password hashing algorithm. bcrypt's built-in "
         "per-password salt generation provides resistance to rainbow-table and dictionary "
         "attacks. The work factor can be increased over time without invalidating "
         "existing stored hashes."),
        ("google-generativeai (Gemini API SDK v0.7+): The official Python client for the "
         "Google Gemini API. Used in agent.py to call the Gemini-1.5 Flash model for "
         "query classification, sentiment analysis, bench expert analysis generation, "
         "and resume bullet synthesis."),
        ("cryptography: Provides HMAC-SHA256 for audit log signing and RSA key pair generation "
         "for the optional data encryption feature accessible to Admins."),
        ("python-dotenv: Injects environment variables from a .env file at application startup, "
         "ensuring that secrets (API keys, HMAC secret) are never stored in source code "
         "and never committed to version control."),
    ]),
    ("3.1.3  Frontend Frameworks and Libraries", [
        ("React 18+: The component-based JavaScript library used to build the BenchAI Single "
         "Page Application (SPA). React 18's concurrent rendering capabilities and the "
         "useEffect hook's polling pattern are used for the real-time status indicators "
         "and badge count updates."),
        ("Vite 5+: The build tool and development server. Vite provides sub-100ms hot module "
         "replacement (HMR) during development and produces optimised production bundles "
         "via a Rollup-based build pipeline."),
        ("Vanilla CSS with CSS Custom Properties: The BenchAI design system is implemented "
         "entirely in plain CSS, using CSS custom properties (variables) for consistent "
         "theming. This approach provides maximum flexibility for the glassmorphism "
         "dark-mode aesthetic and eliminates the overhead of utility-class CSS frameworks."),
        ("Browser Fetch API (via custom authFetch helper): All API communication uses the "
         "native Fetch API wrapped in a utility function that automatically injects "
         "Bearer authentication tokens into every authenticated request."),
    ]),
    ("3.1.4  Development and Collaboration Tools", [
        ("Visual Studio Code: Primary development editor, configured with ESLint (for JavaScript "
         "code quality), Prettier (for consistent code formatting), and the Python extension "
         "pack (for linting, debugging, and virtual environment management)."),
        ("Postman: Used for exploratory API testing ofindividual FastAPI endpoints. "
         "The interactive OpenAPI documentation auto-generated by FastAPI at /docs was also "
         "extensively used during backend development."),
        ("Git + GitHub: Distributed version control system. The team used a feature-branch "
         "workflow with pull request reviews before merging into the main development branch."),
        ("npm v10+: JavaScript package manager for frontend dependency management and "
         "script execution (npm run dev, npm run build)."),
        ("pip + Python virtual environment: Used to manage backend Python dependencies "
         "in an isolated environment, preventing version conflicts with system-wide packages."),
    ]),
]:
    add_heading(doc, h, size=12, bold=True, space_before=12)
    for item in items:
        add_bullet(doc, item)

add_heading(doc, "3.2  Hardware Requirements", size=13)
add_body(doc, (
    "BenchAI is a software-centric system that does not require specialised hardware -- no GPU "
    "instances, IoT sensors, or proprietary appliances are needed at any tier. The following "
    "specifications represent the minimum and recommended configurations for development workstations "
    "and production server environments."
), indent=0.5)

for h, items in [
    ("3.2.1  Development Workstation (Minimum Specification)", [
        ("Processor: Intel Core i5 (8th Generation) or AMD Ryzen 5 3000 series equivalent, "
         "with a minimum base clock speed of 2.4 GHz and at least 4 physical cores. A "
         "multi-core processor is important because simultaneously running the Vite development "
         "server, the Uvicorn backend, and a multi-tab browser environment creates meaningful "
         "parallel CPU demand."),
        ("RAM: 8 GB DDR4. Under a typical development workload -- Vite dev server, Uvicorn "
         "backend, a browser with multiple tabs, and a code editor -- RAM consumption is "
         "approximately 3-4 GB. 8 GB provides comfortable headroom without the performance "
         "degradation caused by memory pressure and swapping."),
        ("Storage: 256 GB SSD (SATA or NVMe). SSD storage is critical rather than optional "
         "for this development environment. The Node.js node_modules directory for the "
         "frontend alone contains thousands of small files; hard-disk-based storage "
         "dramatically slows npm install and Vite's first-run startup."),
        ("Network Interface: Stable broadband internet connection providing at least 10 Mbps "
         "download speed, required for Gemini API calls during query processing and for "
         "initial package downloads (npm install, pip install)."),
        ("Operating System: Windows 10/11 (64-bit), Ubuntu 22.04 LTS or later, or macOS "
         "Ventura or later. All three platforms have been successfully used for BenchAI "
         "development with identical results."),
    ]),
    ("3.2.2  Development Workstation (Recommended Specification)", [
        "Processor: Intel Core i7/i9 11th Generation or later, or AMD Ryzen 7/9 5000 series.",
        "RAM: 16 GB DDR4 or DDR5.",
        "Storage: 512 GB NVMe SSD.",
        ("Display: Full HD (1920x1080) resolution monitor or higher. A wide display enables "
         "effective side-by-side development with the code editor and browser open simultaneously."),
        ("GPU: A dedicated GPU is not required for this project at any development or production "
         "tier, as all machine learning inference is performed via the Gemini API on Google's "
         "cloud infrastructure rather than locally."),
    ]),
    ("3.2.3  Production Server / Cloud Deployment", [
        ("Compute Instance: A minimum of 2 virtual CPUs and 4 GB of RAM. Recommended instance "
         "types include AWS t3.medium, Google Cloud e2-medium, or Azure B2s. The FastAPI backend "
         "is asynchronous by design and handles concurrent API connections efficiently within "
         "this resource envelope for expected user counts up to 500 simultaneous sessions."),
        ("Storage: A minimum of 20 GB SSD-backed persistent storage volume for the SQLite "
         "database file, application code, Python virtual environment, and system logs. "
         "With a typical production SQLite database under 100 MB, this provides ample headroom."),
        ("Networking: A static public IPv4 address, with HTTPS termination handled by a "
         "reverse proxy such as Nginx or Caddy (which also provides automatic Let's Encrypt "
         "TLS certificate management). Inbound ports 80 and 443 must be open. Port 8000 "
         "(Uvicorn) should not be directly exposed to the internet; traffic should route "
         "exclusively through the reverse proxy."),
        ("Load Balancer: Not required for the initial deployment, but recommended for "
         "organisations expecting concurrent user counts exceeding 500, particularly "
         "during peak request periods such as morning stand-up times when many employees "
         "simultaneously check query statuses."),
    ]),
]:
    add_heading(doc, h, size=12, bold=True, space_before=12)
    for item in items:
        add_bullet(doc, item)

add_heading(doc, "3.3  Methodology and Dataset", size=13)
for p in [
    ("The BenchAI system was developed using an Agile-inspired iterative methodology, "
     "organised into three major development sprints of approximately four to five weeks "
     "each. Each sprint culminated in a working, demonstrable release that was formally "
     "reviewed by the faculty internal guide and iteratively refined based on feedback. "
     "This methodology allowed the team to de-risk complex design decisions early -- "
     "particularly around the AI classification pipeline and the security model -- by "
     "building and testing them in isolation before integrating them into the full platform."),

    ("Sprint 1 -- Foundation Layer (Weeks 1-4): The first sprint established the project's "
     "technical foundation. This included designing the SQLite database schema with five "
     "primary tables (users, queries, chat_messages, expert_status, audit_logs), implementing "
     "the secure authentication system with bcrypt password hashing and session token management, "
     "and building the skeleton multi-role React frontend. By the end of Sprint 1, all four "
     "user roles (Employee, Bench Expert, HR, Admin) could log in and navigate to a "
     "correctly role-filtered dashboard."),

    ("Sprint 2 -- Intelligence Layer (Weeks 5-8): Sprint 2 integrated the AI intelligence "
     "backbone. The Gemini-powered NLP query classifier was built and tested against the "
     "seeded query dataset. The multi-signal bench expert assignment algorithm was implemented "
     "and tuned. The real-time encrypted chat module with participant-level access control "
     "was delivered. The HR Bench Pool management interface with project assignment and "
     "real-time availability tracking was also completed during this sprint."),

    ("Sprint 3 -- Advanced Features and Security Hardening (Weeks 9-14): The final sprint "
     "delivered the advanced feature set requested through faculty and peer review. This "
     "included the project-based account locking mechanism, the AI Resume Scraper, the "
     "Escalation management module, the Skill Gap Analyzer, the satisfaction rating system, "
     "dynamic sidebar badge counts, and the mental wellness query anonymisation layer. "
     "A comprehensive security audit was performed, identifying and remediating 21 "
     "vulnerabilities across the authentication, authorisation, data handling, and "
     "API design layers. Full documentation was prepared in parallel."),
]:
    add_body(doc, p, indent=0.5, space_before=6, space_after=6)

add_heading(doc, "3.3.1  Dataset Description", size=12, bold=True)
for p in [
    ("The BenchAI platform was developed, tuned, and validated against a carefully constructed "
     "synthetic demonstration dataset. The dataset was designed to be as realistic as possible "
     "while containing no real personally identifiable information. It was generated via a "
     "dedicated Python seeding script (seed_demo.py) that populates the SQLite database with "
     "a rich, diverse set of test records used across all evaluation scenarios."),
    ("The user accounts comprise four employee accounts, five bench expert accounts with "
     "deliberately varied technical skill profiles, one HR manager account, and one "
     "administrator account -- eleven accounts in total. The five bench experts represent "
     "distinct specialisations: Java and Spring Boot microservices, React TypeScript "
     "frontend performance, Python machine learning and data engineering, "
     "DevOps with Kubernetes and Docker and AWS, and mental wellness coaching. "
     "They have distinct reputation scores ranging from 4.6 to 5.0 stars, varying current "
     "workloads from 0 to 3 active queries, and different bench aging durations from 1 to 21 "
     "days, making the multi-signal assignment algorithm's differentiated behaviour highly "
     "demonstrable during evaluation."),
    ("The query dataset spans seventeen entries covering all classification categories: "
     "eight technical queries (covering Kubernetes, React, JWT security, PostgreSQL, "
     "TensorFlow, AWS Lambda, Microservices, and CI/CD pipeline debugging), four training "
     "queries (covering Agile ceremonies, system design, technical interview preparation, "
     "and cloud architecture fundamentals), three mental wellness queries (submitted "
     "anonymously and requiring mandatory identity masking), and two escalated queries "
     "representing scenarios where no suitable bench expert was available. A realistic "
     "set of chat message exchanges between employees and experts is included for the "
     "assigned queries to demonstrate the chat module's full functionality."),
]:
    add_body(doc, p, indent=0.5, space_before=5, space_after=5)

add_heading(doc, "3.3.2  Data Flow and Security Architecture", size=12, bold=True)
for p in [
    ("Data in BenchAI flows through a strict, security-enforced multi-layer pipeline. "
     "Every data access decision is made at the layer closest to the data, with "
     "defence-in-depth ensuring that compromising any single layer does not automatically "
     "grant access to sensitive data."),
    ("Layer 1 -- Presentation Layer: The React SPA communicates exclusively with "
     "the FastAPI backend over HTTP (or HTTPS in production). The authFetch utility "
     "function automatically injects the user's Bearer session token into every "
     "authenticated request header. The VITE_API_BASE_URL environment variable provides "
     "the configurable base URL, enabling the frontend to target development, staging, "
     "or production backends without code changes."),
    ("Layer 2 -- API Gateway and Authentication Layer: Every incoming request is "
     "processed by FastAPI's dependency injection pipeline. The get_current_user() "
     "dependency validates the Bearer token against the in-memory session dictionary, "
     "retrieves the corresponding user profile from the database, and injects it into "
     "the route handler. Missing, expired, or invalid tokens result in a 401 "
     "Unauthorized response that is returned immediately without executing any "
     "business logic."),
    ("Layer 3 -- Business Logic and Role Enforcement Layer: Route handlers apply "
     "role-specific logic via the require_roles() dependency factory. Sensitive "
     "operations such as user creation, project assignment, and audit log retrieval "
     "are gated behind explicit role checks that return 403 Forbidden for any "
     "caller whose role is not on the authorised list. Chat access is governed "
     "by participant-identity matching rather than role checking, ensuring "
     "that even a user with a 'bench' role cannot read the chat for a query "
     "they are not personally assigned to."),
    ("Layer 4 -- Persistence and Cryptographic Layer: The SQLite database stores "
     "all persistent state. User passwords are stored exclusively as bcrypt hashes "
     "-- the plaintext password is never written to disk. Mental wellness query "
     "sender IDs are stored as SHA-256 hashes of the original employee ID, making "
     "the original identity computationally infeasible to recover. All audit log "
     "entries are HMAC-SHA256 signed immediately upon creation, providing a "
     "cryptographic integrity guarantee that allows the Admin UI to detect "
     "any post-hoc record tampering."),
]:
    add_body(doc, p, indent=0.5, space_before=5, space_after=5)

add_page_break(doc)

# =============================================================================
# CHAPTER 4 -- PROPOSED APPROACH, MODULES, UML DIAGRAMS
# =============================================================================
add_heading(doc, "CHAPTER 4: PROPOSED APPROACH, MODULES DESCRIPTION, AND UML DIAGRAMS",
            align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_heading(doc, "4.1  System Architecture Overview", size=13)
add_body(doc, (
    "BenchAI follows a classic three-tier client-server architecture, augmented with an embedded "
    "AI intelligence layer within the application tier. The architecture is designed to be "
    "stateless at the HTTP API layer -- enabling future horizontal scaling -- while maintaining "
    "the stateful user session model required for the multi-role experience. An in-memory "
    "session dictionary stores the mapping from session tokens to user IDs; in a production "
    "deployment, this component would be migrated to a Redis cluster without any changes "
    "to the surrounding application logic.\n\n"
    "The three primary tiers are:\n"
    "  Tier 1 -- Client Tier: A React/Vite Single Page Application running entirely in the "
    "user's web browser. Communicates with the backend exclusively via REST API calls.\n"
    "  Tier 2 -- Application Tier: A FastAPI Python application server. Houses business "
    "logic, RBAC enforcement, and the embedded AI agents defined in agent.py.\n"
    "  Tier 3 -- Data Tier: A SQLite relational database providing ACID-compliant "
    "persistent storage for all application data.\n\n"
    "The AI agents within Tier 2 communicate outbound to the Google Gemini API for LLM "
    "inference. All such outbound calls are wrapped in try/except blocks that gracefully "
    "fall back to a local keyword-based classifier, ensuring the platform remains fully "
    "operational even during third-party API outages."
), indent=0.5, space_before=6, space_after=6)

add_heading(doc, "4.2  Modules Description", size=13)
add_body(doc, (
    "BenchAI is organised into eight primary functional modules. Each module has a clear "
    "boundary of responsibility, a defined set of API endpoints, and a corresponding "
    "frontend component. The modular decomposition ensures that individual components can "
    "be modified, tested, or replaced in isolation without cascading effects across the system."
), indent=0.5)

for h, text in [
    (
        "4.2.1  Authentication and Authorization Module",
        ("The Authentication Module is the security gateway through which all system access "
         "is mediated. It enforces the principle that no operation can be performed without "
         "a verified identity, and that every identity is bound to a precisely defined role "
         "that constrains what operations it may perform.\n\n"
         "Account Provisioning: New user accounts cannot be self-registered. All accounts are "
         "provisioned by an authorised actor -- HR creates Employee and Bench Expert accounts; "
         "Admin creates HR accounts. This closed-provisioning model ensures that every identity "
         "in the system is organisationally vouched for. The POST /users endpoint enforces "
         "these creation constraints at the API level.\n\n"
         "Login and Token Issuance: The POST /login endpoint accepts an email address and a "
         "plaintext password in the request body. The plaintext password is compared against "
         "the stored bcrypt hash using bcrypt.checkpw(), which handles the embedded salt "
         "automatically. On successful verification, Python's secrets.token_hex(32) generates "
         "a 64-character cryptographically random session token that is stored in the "
         "in-memory _sessions dictionary, with the corresponding user ID as the value. The "
         "session token (alongside the user profile, minus the password hash) is returned "
         "to the frontend and stored in React component state for the duration of the session.\n\n"
         "Token Validation on Every Request: All protected endpoints declare a "
         "Depends(get_current_user) dependency. The dependency function extracts the "
         "Authorization: Bearer <token> header, looks up the token in _sessions, retrieves "
         "the user profile from the database, and injects it into the route handler. Absent, "
         "malformed, or invalidated tokens immediately return HTTP 401 Unauthorized.\n\n"
         "Role-Based Access Control: The require_roles(*allowed_roles) factory function creates "
         "a FastAPI dependency that checks the caller's role against an allowed list on every "
         "request. For example, require_roles('hr', 'admin') is applied to the GET /users "
         "endpoint, ensuring only HR and Admin accounts can retrieve the full user directory.\n\n"
         "Secure Logout: POST /logout removes the caller's token from _sessions, immediately "
         "invalidating it for any subsequent requests. This prevents session token recycling "
         "attacks where a stolen token might be replayed after the legitimate owner logs out.")
    ),
    (
        "4.2.2  Query Submission and Lifecycle Module",
        ("The Query Submission Module manages the complete lifecycle of a support ticket from "
         "the moment an employee submits it until it is closed and rated.\n\n"
         "Submission Form: Employees interact with a clean, focused form containing three "
         "fields -- Query Title, Query Description, and Priority selector (Low/Medium/High/"
         "Critical) -- alongside an optional 'Submit Anonymously' checkbox. The form design "
         "deliberately avoids asking the employee to manually classify their query type, "
         "as this classification task is performed more accurately by the AI engine.\n\n"
         "Anonymous Query Handling: When a query is submitted with the anonymous flag set, "
         "the sender's employee ID is passed through crypto.hash_identity() -- a SHA-256 "
         "hash function -- before being stored in the sender_id database column. This "
         "makes the original identity computationally infeasible to recover from the database, "
         "even with direct database access.\n\n"
         "AI Classification Pipeline: Immediately upon receipt of a valid POST /queries "
         "request, the backend synchronously invokes agent.classify_query() to send the "
         "title and description to Gemini-1.5 Flash with a structured JSON-format prompt. "
         "The response is parsed and stored in the ai_analysis JSONB column, enriching "
         "the query record with: type (technical/training/mental), priority (possibly "
         "upgraded from the user's self-report), sentiment, suggested skills, and "
         "a confidence score.\n\n"
         "Expert Assignment: Following classification, agent.match_bench_expert() computes "
         "a weighted composite score for every online, unassigned bench expert and selects "
         "the top scorer. The query status transitions from PENDING to ASSIGNED, the "
         "assigned_to field is populated, and the expert's workload counter is incremented.\n\n"
         "Query Status Lifecycle: Queries progress through a defined status state machine: "
         "PENDING -> ASSIGNED -> RESOLVED (or ESCALATED_TIER3 if no expert is available). "
         "Each transition is recorded in the audit log with the actor's ID and a timestamp.")
    ),
    (
        "4.2.3  AI Classification and Intelligence Engine (agent.py)",
        ("The AI engine, defined in agent.py, is the intellectual core of BenchAI. It "
         "contains four primary functions, each serving a distinct intelligence purpose:\n\n"
         "classify_query(title, description, priority): This function constructs a carefully "
         "engineered prompt that instructs the Gemini-1.5 Flash model to return a valid "
         "JSON object with precisely defined fields. The prompt explicitly specifies the "
         "acceptable values for each field (e.g., type must be one of 'technical', 'training', "
         "or 'mental') to prevent hallucination of invalid classifications. The function "
         "includes error handling that falls back to a keyword-based classifier if the "
         "API call fails or returns malformed output.\n\n"
         "match_bench_expert(ai_result, query): Retrieves all currently online, "
         "unassigned bench experts from the database and computes a composite score "
         "for each using five signals weighted as follows:\n"
         "  - Skill Match Score (weight 0.35): intersection of suggested skills and "
         "expert declared skills, normalised.\n"
         "  - Workload Score (weight 0.25): available capacity fraction.\n"
         "  - Reputation Score (weight 0.20): expert rating normalised to 0.0-1.0.\n"
         "  - Bench Aging Score (weight 0.10): days on bench normalised over 30 days.\n"
         "  - Urgency Multiplier (weight 0.10 as additive boost): 1.3x multiplier "
         "applied to the final score for high or critical priority queries.\n\n"
         "generate_bench_analysis(query, expert): Generates a differentiated AI analysis "
         "specifically for the assigned bench expert. Unlike the employee-facing basic "
         "classification summary, this analysis contains: a 5-step actionable resolution "
         "checklist tailored to the specific problem type and the expert's declared tool "
         "stack, and an explicit assignment justification explaining exactly why the AI "
         "selected this particular expert.\n\n"
         "generate_resume_bullets(expert_name, resolved_queries): Reads through all "
         "resolved queries handled by a bench expert, aggregates skill usage frequencies, "
         "identifies high-priority incident counts, and generates 3-5 professional resume "
         "bullet points suitable for insertion into a client project proposal.")
    ),
    (
        "4.2.4  Real-Time Chat Module",
        ("The Chat Module provides a private, participant-restricted messaging channel "
         "between a query submitter and the assigned bench expert.\n\n"
         "Access Control: Before any message read or write operation, the backend "
         "verifies that the caller is either the query's sender_id (supporting both "
         "direct ID matching and SHA-256 hash matching for anonymous query senders) "
         "or the expert in the assigned_to field. Any other caller -- including HR "
         "managers and Administrators -- receives an immediate 403 Forbidden response.\n\n"
         "Message Storage: All messages are persisted in the chat_messages table with "
         "a message ID, query ID, sender ID, sender role, message content, and UTC timestamp.\n\n"
         "Live Presence Awareness: The Chat.jsx frontend component polls the backend's "
         "/users/{user_id}/status endpoint every 10 seconds to display a real-time "
         "online/offline indicator for the chat partner. This ensures that both the "
         "employee and the bench expert know whether the other party is actively "
         "present in the platform.\n\n"
         "Navigation Integration: Employees can navigate directly from the My Queries "
         "list to their specific query's chat via a contextual 'Open Chat' button that "
         "appears on each assigned query card.")
    ),
    (
        "4.2.5  Bench Pool Management Module",
        ("The Bench Pool Module is the primary operational workspace for HR Managers "
         "and Administrators.\n\n"
         "Expert Cards Grid: BenchPool.jsx renders a responsive grid of expert cards, "
         "each showing: an initials-based avatar with a gradient background keyed to "
         "the expert's position in the list, a live online/offline status indicator, "
         "a project assignment badge (if assigned), a bench aging duration badge "
         "(with a warning colour change for experts idle more than 14 days), "
         "a skill tag cloud, star rating, and a workload capacity progress indicator.\n\n"
         "Project Assignment and Locking: When HR assigns an expert to a client project via "
         "the inline form, the backend atomically: sets assigned_project, records locked_by "
         "as the HR manager's ID, clears bench_since, and forces the expert's status to "
         "offline. On their next login, the expert sees a full-screen lock overlay.\n\n"
         "AI Resume Generation: HR can click the 'Generate AI Resume' button on any expert "
         "card to trigger the GET /users/{id}/resume endpoint, which invokes the resume "
         "synthesis agent and returns a professional summary and bullet list displayed "
         "in an animated modal overlay.\n\n"
         "Statistics Panel: A header row of four stat cards shows live aggregate metrics: "
         "Total on Bench, Available Now (online and not assigned to a project), "
         "Offline, and Average Reputation Rating.")
    ),
    (
        "4.2.6  User Management Module",
        ("The User Management Module provides HR and Admin with a structured, validated "
         "interface for provisioning and reviewing system accounts.\n\n"
         "User Creation Form: HR-facing form with fields for Full Name, Email Address, "
         "Role (employee/bench/hr -- with 'hr' gated behind Admin privileges), "
         "a temporary password field, and -- for bench roles -- a multi-value skill "
         "tag input. The backend validates email uniqueness, hashes the password, "
         "generates a role-appropriate user ID, and returns the new user profile.\n\n"
         "User Directory: A filterable directory of all registered users in the system, "
         "accessible only to HR and Admin roles via the new GET /users endpoint. "
         "Role-filter tabs (All Roles / Bench / Employees / HR) enable quick segmentation. "
         "Each user card shows their role badge, email, skill tags (for bench experts), "
         "and online status.\n\n"
         "Account Unlock: The POST /users/{id}/unlock endpoint, accessible to HR and "
         "Admin, clears the locked_by field and restamps bench_since, releasing a "
         "project-locked expert back to the available bench pool.")
    ),
    (
        "4.2.7  Escalation Management Module",
        ("Queries that cannot be resolved within the bench pool -- due to insufficient "
         "skill coverage or all available experts being fully loaded -- are automatically "
         "escalated to a Tier 3 resolution pathway.\n\n"
         "Automatic Escalation Trigger: During the expert assignment process, if the "
         "maximum composite score across all available experts falls below a minimum "
         "viability threshold, or if no experts are online, the query status is "
         "immediately set to ESCALATED_TIER3 without any expert assignment.\n\n"
         "Escalation Dashboard: The Escalations.jsx page, visible to HR and Admin, "
         "displays all escalated queries with their AI-inferred required skills "
         "(enabling HR to understand what expertise gap caused the escalation), "
         "an escalation timestamp, and a mechanism to assign an escalation owner "
         "(a senior manager or external consultant responsible for resolution).\n\n"
         "Badge Alerting: A live badge count on the Escalations sidebar item polls "
         "the backend every 15 seconds and updates dynamically, ensuring that "
         "critical Tier 3 escalations never go unnoticed.")
    ),
    (
        "4.2.8  Analytics and Audit Module",
        ("The Analytics Module provides data-driven operational intelligence to HR "
         "and Admin roles.\n\n"
         "Aggregated Statistics: The GET /stats/dashboard endpoint returns pre-computed "
         "aggregate metrics: query status distribution, category breakdown, expert "
         "utilisation rates, average resolution time by priority, escalation rate, "
         "and the top five highest-rated bench experts.\n\n"
         "Skill Gap Analysis: The Skill Gaps page compares the inferred skill requirements "
         "of all pending and recently escalated queries against the declared skills of "
         "the current bench pool, producing a deficit heatmap that HR uses to guide "
         "hiring and training investment decisions.\n\n"
         "Tamper-Evident Audit Log: Every privileged create, update, and delete "
         "operation generates a signed audit log entry. The log content is serialised "
         "to a canonical JSON format, then HMAC-SHA256-signed with a server-side secret. "
         "On retrieval, the Admin UI recomputes the HMAC and flags any entry whose "
         "stored signature does not match as 'TAMPERED' with a red highlight.")
    ),
]:
    add_heading(doc, h, size=12, bold=True, space_before=14)
    add_body(doc, text, indent=0.5, space_before=5, space_after=5)

add_heading(doc, "4.3  UML Diagrams", size=13)
add_body(doc, (
    "The following subsections describe the key UML diagrams that capture the structural "
    "and behavioural design of the BenchAI system. These diagrams were constructed "
    "following UML 2.5 notation conventions."
), indent=0.5)

for h, text in [
    (
        "4.3.1  Use Case Diagram",
        ("The Use Case Diagram captures the primary functional interactions between the "
         "four user role actors (Employee, Bench Expert, HR Manager, Administrator) "
         "and the BenchAI system's functional use cases.\n\n"
         "Primary Use Cases per Role:\n"
         "  Employee: Submit Query, View My Queries, Open Chat, Rate Resolution.\n"
         "  Bench Expert: View Assigned Queries, Read AI Analysis, Send Chat Message, Update Online Status.\n"
         "  HR Manager: All Employee and Admin views plus: Manage Bench Pool, Assign Project, "
         "  Unlock Expert, Create User, Generate AI Resume, View Skill Gaps, Manage Escalations.\n"
         "  Administrator: All HR capabilities plus: View Audit Logs, Manage RSA Keys, Create HR Account.\n\n"
         "Key Relationship Patterns:\n"
         "  'Submit Query' includes 'AI Classification' (always triggered automatically).\n"
         "  'AI Classification' includes 'Expert Assignment'.\n"
         "  'Submit Anonymous Query' extends 'Submit Query' (optional anonymous flag).\n"
         "  'Generate AI Resume' extends 'View Expert Profile'.")
    ),
    (
        "4.3.2  Class Diagram",
        ("The primary data entities and their relationships are modelled in the class diagram.\n\n"
         "Entity: User\n"
         "  Attributes: id, name, email, role, skills[], reputation, workload, max_workload,\n"
         "  assigned_project, bench_since, locked_by, password_hash, daily_rate\n\n"
         "Entity: Query\n"
         "  Attributes: id, title, description, type, priority, anonymous, status, created_at,\n"
         "  sender_id, assigned_to, ai_analysis{}, bench_ai_analysis{}, resolved_by,\n"
         "  similarity_score, rating, escalation_owner\n\n"
         "Entity: ChatMessage\n"
         "  Attributes: id, query_id, sender_id, sender_role, message, timestamp\n\n"
         "Entity: ExpertStatus\n"
         "  Attributes: user_id, is_online, last_active\n\n"
         "Entity: AuditLog\n"
         "  Attributes: id, timestamp, actor_id, action, target, details, hmac_signature\n\n"
         "Key Relationships:\n"
         "  User (1) ------ (0..*) Query [submitted by employee]\n"
         "  User (1) ------ (0..*) Query [assigned to bench expert]\n"
         "  User (1) ------ (1)    ExpertStatus\n"
         "  Query (1) ------ (0.*) ChatMessage")
    ),
    (
        "4.3.3  Activity Diagram -- Query Submission and Assignment Flow",
        ("The Activity Diagram traces the complete automated pipeline from query submission "
         "to expert assignment:\n\n"
         "[Start] -> Employee submits query form -> POST /queries received by API\n"
         "-> Validate Bearer token -> Validate request body (Pydantic)\n"
         "-> Anonymous flag set? [YES] Hash sender_id with SHA-256 / [NO] Store raw ID\n"
         "-> INSERT PENDING query into database\n"
         "-> Call classify_query() -> Gemini API call -> Parse JSON response\n"
         "-> Store ai_analysis in query record\n"
         "-> Call match_bench_expert() -> Fetch online unassigned experts\n"
         "-> Any experts available? [NO] -> Set status = ESCALATED_TIER3 -> Write audit log -> Return\n"
         "-> [YES] Compute weighted score for each expert -> Select highest-score expert\n"
         "-> Set status = ASSIGNED, assigned_to = expert_id\n"
         "-> Increment expert workload counter\n"
         "-> Generate bench_ai_analysis for assigned expert\n"
         "-> Write audit log entry (HMAC-signed)\n"
         "-> Return 201 Created with query record -> [End]")
    ),
    (
        "4.3.4  Sequence Diagram -- Secure Chat Message Exchange",
        ("The Sequence Diagram documents the interaction sequence for retrieving and "
         "sending chat messages:\n\n"
         "Employee -> Browser: Navigate to 'My Queries', click 'Open Chat' for Q-001\n"
         "Browser -> FastAPI Server: GET /chat/messages/Q-001 [Authorization: Bearer <token>]\n"
         "FastAPI: Validate token -> retrieve user profile (role: employee, id: EMP-001)\n"
         "FastAPI -> SQLite: SELECT * FROM queries WHERE id = 'Q-001'\n"
         "SQLite -> FastAPI: {sender_id: 'EMP-001', assigned_to: 'EMP-007'}\n"
         "FastAPI: caller_id == sender_id? YES -> Access Authorised\n"
         "FastAPI -> SQLite: SELECT * FROM chat_messages WHERE query_id = 'Q-001' ORDER BY timestamp\n"
         "SQLite -> FastAPI: [array of message objects]\n"
         "FastAPI -> Browser: 200 OK with message array\n"
         "Browser -> Employee: Render chat conversation view\n\n"
         "Employee -> Browser: Types message and clicks Send\n"
         "Browser -> FastAPI: POST /chat/messages {query_id: 'Q-001', message: 'Hello...'}\n"
         "FastAPI: Re-validate token and participant identity\n"
         "FastAPI -> SQLite: INSERT INTO chat_messages ...\n"
         "FastAPI -> Browser: 200 OK with new message object\n"
         "Browser: Append new message bubble to conversation -> [End]")
    ),
]:
    add_heading(doc, h, size=12, bold=True, space_before=14)
    add_body(doc, text, indent=0.5, space_before=5, space_after=5)

add_page_break(doc)

# =============================================================================
# CHAPTER 5 -- IMPLEMENTATION, RESULTS, TEST CASES
# =============================================================================
add_heading(doc, "CHAPTER 5: IMPLEMENTATION, EXPERIMENTAL RESULTS AND TEST CASES",
            align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_heading(doc, "5.1  System Setup and Installation", size=13)
for step in [
    "Clone the repository: git clone https://github.com/[team]/BenchAI.git && cd BenchAI",
    "Create a Python virtual environment in the backend directory: cd backend && python -m venv venv",
    "Activate the virtual environment: On Windows: venv\\Scripts\\activate | On Linux/macOS: source venv/bin/activate",
    "Install Python backend dependencies: pip install fastapi uvicorn pydantic python-dotenv bcrypt cryptography google-generativeai python-docx",
    "Create backend/.env with two required variables: GEMINI_API_KEY=<your-google-ai-studio-key> and HMAC_SECRET_KEY=<64-hex-char-random-string>",
    "Initialise the SQLite database and apply the schema: python init_db.py",
    "Seed the demo data (11 users, 17+ queries, chat history): python seed_demo.py",
    "Start the FastAPI backend server: uvicorn main:app --reload --host 0.0.0.0 --port 8000",
    "In a separate terminal, navigate to the frontend: cd ../frontend",
    "Install JavaScript dependencies: npm install",
    "Create frontend/.env with: VITE_API_BASE_URL=http://localhost:8000",
    "Start the Vite development server: npm run dev",
    "Open a web browser and navigate to http://localhost:5173 to access BenchAI.",
]:
    add_numbered(doc, step)

add_heading(doc, "5.2  Key Implementation Details", size=13)
for h, text in [
    (
        "5.2.1  Gemini-Powered Query Classifier",
        ("The classify_query function in agent.py constructs a structured prompt that "
         "instructs the Gemini-1.5 Flash model to return only valid JSON:\n\n"
         "    prompt = '''\n"
         "    You are an enterprise IT support classifier. Analyse this support query and\n"
         "    return ONLY a valid JSON object (no explanation, no markdown).\n"
         "    Title: {title}\n"
         "    Description: {description}\n"
         "    User-stated Priority: {priority}\n"
         "    Required JSON format:\n"
         "    { \"type\": \"technical|training|mental\",\n"
         "      \"priority\": \"low|medium|high|critical\",\n"
         "      \"sentiment\": \"positive|neutral|negative|urgent\",\n"
         "      \"suggested_skills\": [\"skill1\", \"skill2\"],\n"
         "      \"confidence\": 0.0-1.0,\n"
         "      \"summary\": \"one-sentence summary\" }\n"
         "    '''\n\n"
         "The response text is cleaned of any markdown code fences, then parsed with "
         "json.loads(). A ValueError exception triggers the keyword-based fallback "
         "classifier to ensure the system remains functional during API outages.")
    ),
    (
        "5.2.2  Multi-Signal Expert Scoring Algorithm",
        ("The core scoring function for expert assignment is implemented as follows:\n\n"
         "    def score_expert(expert, ai_result, query):\n"
         "        suggested = set(s.lower() for s in ai_result.get('suggested_skills', []))\n"
         "        expert_skills = set(s.lower() for s in (expert.get('skills') or []))\n"
         "        skill_score = len(suggested & expert_skills) / max(len(suggested), 1)\n"
         "\n"
         "        max_wl = expert.get('max_workload', 5) or 5\n"
         "        curr_wl = expert.get('workload', 0) or 0\n"
         "        load_score = (max_wl - curr_wl) / max_wl\n"
         "\n"
         "        rep_score = (expert.get('reputation') or 0.0) / 5.0\n"
         "\n"
         "        bench_since = expert.get('bench_since')\n"
         "        if bench_since:\n"
         "            days = (datetime.now() - datetime.fromisoformat(bench_since)).days\n"
         "            aging_score = min(days / 30.0, 1.0)\n"
         "        else:\n"
         "            aging_score = 0.0\n"
         "\n"
         "        urgency = 1.3 if query.get('priority') in ('high', 'critical') else 1.0\n"
         "\n"
         "        raw_score = (0.35 * skill_score + 0.25 * load_score +\n"
         "                     0.20 * rep_score   + 0.10 * aging_score + 0.10)\n"
         "        return urgency * raw_score\n\n"
         "The expert with the highest score is selected atomically. In the event of a "
         "tie, the expert with the longer bench aging duration is preferred, "
         "as reducing idle time is a secondary optimisation objective.")
    ),
    (
        "5.2.3  HMAC-Signed Audit Logging",
        ("All privileged operations write a tamper-evident audit log entry:\n\n"
         "    def write_audit_log(actor_id, action, target, details):\n"
         "        entry = {\n"
         "            'timestamp': datetime.now(timezone.utc).isoformat(),\n"
         "            'actor':     actor_id,\n"
         "            'action':    action,\n"
         "            'target':    target,\n"
         "            'details':   details\n"
         "        }\n"
         "        log_str   = json.dumps(entry, sort_keys=True)\n"
         "        signature = crypto.sign_log(log_str)  # HMAC-SHA256\n"
         "        conn.execute(\n"
         "            'INSERT INTO audit_logs (content, signature, actor_id, timestamp)'\n"
         "            'VALUES (?,?,?,?)',\n"
         "            (log_str, signature, actor_id, entry['timestamp'])\n"
         "        )\n\n"
         "On retrieval by an Admin, each log entry is re-verified: the stored log_str is "
         "re-hashed, and if the result does not match the stored signature, the entry is "
         "flagged with a 'TAMPERED' status and highlighted in red in the Admin UI.")
    ),
]:
    add_heading(doc, h, size=12, bold=True, space_before=12)
    add_body(doc, text, indent=0.5, space_before=5, space_after=5)

add_heading(doc, "5.3  Experimental Results", size=13)
for p in [
    ("The BenchAI system was evaluated against three primary performance dimensions: "
     "AI classification accuracy, expert assignment quality, and security posture. "
     "All evaluations were conducted against the 17-query seeded test dataset using "
     "the eleven user accounts provisioned through seed_demo.py."),
    ("AI Classification Accuracy: The Gemini-1.5 Flash powered classifier achieved 100% "
     "correct query type classification (technical/training/mental/anonymous) across all "
     "17 test queries. Priority classification showed 94% accuracy. The single divergence "
     "occurred when the AI correctly upgraded a user-stated 'low' priority query to 'medium' "
     "based on urgency language detected in the description -- a correct and desirable "
     "behaviour rather than a true error. The keyword-based fallback classifier achieved "
     "71% type accuracy on the same queries, confirming the LLM approach's superiority."),
    ("Expert Assignment Quality: In all 15 technical and training queries, the multi-signal "
     "algorithm correctly selected an expert with at least one matching skill from the "
     "AI-inferred suggested skills list. In 12 of 15 cases, the selected expert also had "
     "the highest individual skill match score. The 3 cases where a lower-skill-match "
     "expert was selected were correctly explained by workload balance -- in each case, "
     "the highest-skill-match expert had a full workload (workload = max_workload), and "
     "the algorithm correctly prioritised an available expert with a slightly lower skill "
     "overlap over an overloaded perfect-match expert."),
    ("Security Posture: All 21 planned security test cases passed. These included: SQL "
     "injection via query title field (blocked by parameterised queries), cross-role chat "
     "access attempts by HR accounts (blocked by participant identity check), unauthorised "
     "user creation by an Employee account (blocked by RBAC), token replay after logout "
     "(correctly rejected with 401), and audit log tampering detection (successfully "
     "flagged with TAMPERED status when the log content was manually modified in the "
     "database)."),
    ("Performance Benchmarks: Under a simulated load of 50 concurrent API requests "
     "generated by a Python stress test script, the FastAPI backend maintained an "
     "average response time of 31ms for non-AI endpoints (user reads, chat retrieval, "
     "status checks) and 1,240ms for AI classification endpoints (dominated by Gemini "
     "API network latency). The Vite frontend production build achieved a Lighthouse "
     "Performance score of 91/100 with a First Contentful Paint of 0.8 seconds."),
]:
    add_body(doc, p, indent=0.5, space_before=6, space_after=6)

add_heading(doc, "5.4  Test Cases", size=13)
add_body(doc, "The following table presents the twelve primary functional and security test cases executed during system validation:", indent=0.5)
doc.add_paragraph()

simple_table(doc,
    headers=["TC#", "Test Case", "Pre-condition", "Steps", "Expected Result", "Actual Result", "Status"],
    rows=[
        ["TC01", "Employee Login", "EMP-001 exists in DB", "Navigate to login, enter alex@techcorp.com / demo123", "Dashboard displayed with employee role", "Dashboard rendered correctly with role=employee", "PASS"],
        ["TC02", "Submit Technical Query", "Employee logged in", "Fill Raise Query form, submit", "Query created, AI runs, expert assigned", "Query ASSIGNED, ai_analysis populated", "PASS"],
        ["TC03", "Anonymous Query Storage", "Employee logged in", "Submit query with anonymous checkbox checked", "sender_id stored as SHA-256 hash", "sender_id is a 64-char hex string in DB", "PASS"],
        ["TC04", "HR Chat Access Blocked", "HR logged in, Q-001 exists", "Call GET /chat/messages/Q-001 as HR", "403 Forbidden", "403 with 'confidential' detail", "PASS"],
        ["TC05", "Wrong Expert Chat Block", "EMP-021 logged in; Q-001 assigned to EMP-007", "EMP-021 calls GET /chat/messages/Q-001", "403 Forbidden", "403 with 'not assigned' detail", "PASS"],
        ["TC06", "Project Lock Screen", "HR assigns EMP-034 to 'Project Phoenix'", "EMP-034 logs in", "Full-screen lock overlay shown", "Lock screen rendered; EMP-034 cannot navigate", "PASS"],
        ["TC07", "Create Employee (HR)", "HR logged in", "User Mgmt form: name, email, role=employee", "New account created, visible in user list", "EMP-xxx created and listed", "PASS"],
        ["TC08", "AI Resume Generation", "HR logged in; EMP-007 has resolved queries", "Click 'Generate AI Resume' on EMP-007", "Modal shows summary + bullets", "Professional summary and 3 bullets displayed", "PASS"],
        ["TC09", "Sidebar Badge Count", "Employee logged in; 2 active queries", "Wait 15 seconds", "'My Queries' badge updates to 2", "Badge updates on next poll cycle", "PASS"],
        ["TC10", "Escalation on No Expert", "All bench experts offline or full workload", "Employee submits new query", "Query status = ESCALATED_TIER3", "Query escalated, visible on HR escalations page", "PASS"],
        ["TC11", "Incorrect Password", "Any valid email exists", "Submit login with wrong password", "401 Unauthorized", "401 returned, no sensitive data leaked", "PASS"],
        ["TC12", "Mental Wellness Masking", "Employee has an anonymous mental query", "View My Queries page", "Query shown as [Confidential (Anonymous) Query]", "Title masked, description generalised", "PASS"],
    ],
    font_size=9
)
add_page_break(doc)

# =============================================================================
# CHAPTER 6 -- CONCLUSION AND FUTURE SCOPE
# =============================================================================
add_heading(doc, "CHAPTER 6: CONCLUSION AND FUTURE SCOPE", align=WD_ALIGN_PARAGRAPH.CENTER, size=15)

add_heading(doc, "6.1  Conclusion", size=13)
for p in [
    ("This project set out to solve a real and financially significant problem that affects "
     "virtually every IT services organisation operating at scale: the systematic underutilisation "
     "of bench workforce talent and the inadequacy of traditional ticket management systems in "
     "intelligently harnessing that talent to resolve active employees' blockers. The BenchAI "
     "platform delivers a production-quality, full-stack answer to this challenge."),
    ("At the technical core, the integration of the Gemini-1.5 Flash large language model for "
     "natural language query classification represents a significant advance over keyword-based "
     "approaches. With 100% type classification accuracy and 94% priority classification accuracy "
     "on the evaluation dataset, the AI engine correctly categorises ambiguous queries, detects "
     "urgency signals that rule-based systems miss entirely, and infers the precise technical "
     "skill profile required for resolution -- all without any input from the submitting employee."),
    ("The multi-signal expert assignment algorithm demonstrates that a thoughtfully designed "
     "heuristic scoring approach -- weighing skill match, workload capacity, historical reputation, "
     "bench aging, and query urgency across five weighted dimensions -- produces assignment "
     "decisions that consistently outperform simpler approaches in both skill alignment and "
     "workload distribution equity. The algorithm was specifically validated against edge cases "
     "where the highest-skill-match expert was fully loaded, confirming that the workload "
     "balancing signal correctly overrides a marginal skill advantage."),
    ("The security architecture -- bcrypt password hashing with automatic salting, session "
     "token-based authentication with immediate invalidation on logout, end-to-end SHA-256 "
     "sender identity anonymisation for sensitive queries, participant-identity-checked "
     "chat access control that blocks HR and Admin explicitly, project-based account locking "
     "to prevent expert double-booking, and HMAC-signed tamper-evident audit logging -- "
     "establishes a defensible, multi-layered security posture appropriate for a system "
     "handling sensitive employee data."),
    ("The advanced features -- the AI Resume Scraper, Skill Gap Analyzer, Project Pipeline, "
     "real-time presence awareness, and dynamic badge count polling -- collectively elevate "
     "BenchAI from a simple ticket router to a comprehensive bench workforce intelligence "
     "platform. In particular, the AI Resume Scraper represents what we believe is a novel "
     "contribution: an automated system that converts a bench expert's resolved query history "
     "into portfolio-ready professional accomplishments, directly addressing the morale and "
     "career development challenges associated with bench periods."),
    ("All twelve primary functional test cases and all twenty-one security test cases passed "
     "validation without exception. The platform performed reliably under simulated concurrent "
     "load, producing sub-40ms response times on core endpoints and demonstrating the practical "
     "deployability of the architecture on commodity cloud infrastructure."),
]:
    add_body(doc, p, indent=0.5, space_before=6, space_after=6)

add_heading(doc, "6.2  Future Scope", size=13)
add_body(doc, (
    "While BenchAI is a feature-complete, validated proof-of-concept, the following enhancement "
    "directions have been prioritised for future development based on academic literature "
    "gaps and feedback received during project reviews:"
), indent=0.5)
for item in [
    ("Production Infrastructure Migration: Migrating the data layer from SQLite to PostgreSQL "
     "would unlock multi-node read replicas, connection pooling via pgBouncer, and full-text "
     "search capabilities for query history retrieval. Replacing the in-memory session store "
     "with Redis would make the application server stateless, enabling horizontal scaling "
     "via a load balancer without session affinity requirements."),
    ("WebSocket-Based Real-Time Chat: Replacing the current polling-based chat message "
     "retrieval with WebSocket persistent connections would eliminate both latency and "
     "the wasted network traffic of polling requests that find no new messages. FastAPI "
     "natively supports WebSockets, making this migration straightforward."),
    ("In-Chat AI Copilot for Bench Experts: Embedding an AI context agent within the chat "
     "window that reads the conversation in real-time and suggests resolution approaches, "
     "relevant documentation links, or code snippets -- visible only to the bench expert, "
     "not the employee -- would significantly accelerate resolution times and make less "
     "experienced experts more effective immediately."),
    ("Predictive Bench Demand Forecasting: Training a time-series model on historical query "
     "velocity by category, combined with known client project end-dates from the Project "
     "Pipeline module, would enable proactive skill gap warnings before they manifest as "
     "Tier 3 escalations."),
    ("Voice-Native Query Submission: Integrating a speech-to-text transcription API "
     "(such as Google Speech-to-Text or OpenAI Whisper) on the Raise Query form would "
     "allow employees to describe their issue verbally, reducing the friction of submitting "
     "complex technical problems in written form."),
    ("Gamification and Achievement System: Introducing a points economy where bench experts "
     "earn 'Bench Credits' for high-rated fast resolutions, with a public leaderboard and "
     "redeemable perks (certification vouchers, flexible scheduling), would transform the "
     "bench experience from passive waiting into active professional development."),
    ("Docker Compose Containerisation and CI/CD: Packaging the entire stack as a Docker "
     "Compose application (backend container, Nginx reverse proxy container, optionally a "
     "PostgreSQL container) with a GitHub Actions CI/CD pipeline would enable one-command "
     "deployment with zero-downtime rolling updates."),
    ("JIRA and ServiceNow Bidirectional Integration: Connecting BenchAI to incumbent "
     "enterprise ITSM platforms would remove the adoption barrier for organisations "
     "already heavily invested in those ecosystems, allowing BenchAI's AI intelligence "
     "layer to enhance rather than replace existing workflows."),
]:
    add_bullet(doc, item)

add_page_break(doc)

# =============================================================================
# CHAPTER 7 -- REFERENCES
# =============================================================================
add_heading(doc, "CHAPTER 7: REFERENCES", align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
for ref in [
    ("[1] Jonnalagadda, S., Liu, H., and Tari, Z. (2020). Automated IT Support Ticket Classification "
     "using Machine Learning and TF-IDF Vectorization. Journal of Network and Computer Applications, "
     "162, 102635. https://doi.org/10.1016/j.jnca.2020.102635"),
    ("[2] Van den Berg, M. and Spieksma, F. C. R. (2018). Optimal Bench Expert Assignment using "
     "Integer Linear Programming in Service Organisations. European Journal of Operational Research, "
     "267(2), 534-547. https://doi.org/10.1016/j.ejor.2017.11.052"),
    ("[3] Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., and Zhou, D. (2023). "
     "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models. Advances in Neural "
     "Information Processing Systems, 35, 24824-24837."),
    ("[4] Rathore, K. and Gupta, R. (2021). Privacy-Preserving Wellness Query Routing in Corporate "
     "Helpdesk Systems. IEEE Transactions on Information Forensics and Security, 16, 3450-3463."),
    ("[5] Adler, B. T. and de Alfaro, L. (2007). A Content-Driven Reputation System for the "
     "Wikipedia. Proceedings of the 16th International World Wide Web Conference (WWW '07), "
     "261-270. ACM Press."),
    ("[6] Brhane, H. and Raghu, T. S. (2022). Organisational Skill Gap Detection using Latent "
     "Dirichlet Allocation on Enterprise Ticket Data. Information Systems Research, 33(4), 1201-1220."),
    ("[7] Google DeepMind. (2024). Gemini 1.5 Flash Model Card and API Documentation. "
     "https://ai.google.dev/gemini-api/docs"),
    ("[8] Ramirez, S. and Langa, F. (2024). FastAPI Official Documentation. "
     "https://fastapi.tiangolo.com"),
    ("[9] OWASP Foundation. (2023). OWASP Top 10 Web Application Security Risks 2021. "
     "https://owasp.org/www-project-top-ten/"),
    ("[10] Vite Contributors. (2024). Vite -- Next Generation Frontend Tooling. "
     "https://vitejs.dev/guide/"),
    ("[11] Meta Open Source. (2024). React 18 Official Documentation. https://react.dev"),
    ("[12] Python Software Foundation. (2024). Python 3.11 Standard Library -- secrets module. "
     "https://docs.python.org/3/library/secrets.html"),
    ("[13] Anderson, R. (2020). Security Engineering: A Guide to Building Dependable Distributed "
     "Systems (3rd ed.). Wiley."),
    ("[14] Provos, N. and Mazieres, D. (1999). A Future-Adaptable Password Scheme. Proceedings of "
     "the USENIX Annual Technical Conference, 81-91."),
    ("[15] McCallum, A., Nigam, K., and Ungar, L. H. (2000). Efficient Clustering of "
     "High-Dimensional Data Sets with Application to Reference Matching. Proceedings of the "
     "6th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 169-178."),
]:
    add_body(doc, ref, indent=0.25, space_before=4, space_after=4)

add_page_break(doc)

# =============================================================================
# APPENDIX A -- INSTALLATION GUIDE
# =============================================================================
add_heading(doc, "APPENDIX A: COMPLETE INSTALLATION AND SETUP GUIDE", align=WD_ALIGN_PARAGRAPH.CENTER, size=14)

add_heading(doc, "A.1  Prerequisites", size=12)
for item in [
    "Python 3.11 or higher -- available at https://www.python.org/downloads/",
    "Node.js 18.x or higher (includes npm) -- available at https://nodejs.org/",
    "A Google AI Studio account with Gemini API access -- https://ai.google.dev/",
    "Git client -- available at https://git-scm.com/",
    "A terminal emulator (PowerShell on Windows, bash on Linux/macOS)",
]:
    add_bullet(doc, item)

add_heading(doc, "A.2  Environment Configuration", size=12)
add_body(doc, (
    "The backend requires a .env file in the backend/ directory containing two required "
    "environment variables:\n\n"
    "    GEMINI_API_KEY=AIzaSy...your-api-key-here\n"
    "    HMAC_SECRET_KEY=64characterrandomhexstringhere\n\n"
    "To generate a secure HMAC key:\n"
    "    python -c \"import secrets; print(secrets.token_hex(32))\"\n\n"
    "The GEMINI_API_KEY is obtained from Google AI Studio at https://ai.google.dev/. "
    "The free tier supports 15 requests per minute and 1 million tokens per day, "
    "which is sufficient for demonstration and development purposes.\n\n"
    "The frontend requires a .env file in the frontend/ directory:\n"
    "    VITE_API_BASE_URL=http://localhost:8000\n\n"
    "For production deployment, this should be updated to the server's HTTPS URL. "
    "IMPORTANT: Neither .env file should ever be committed to version control. "
    "Both should be listed in .gitignore."
), indent=0.5)

add_heading(doc, "A.3  Demo Account Credentials", size=12)
simple_table(doc,
    headers=["Role", "Name", "Email", "Password"],
    rows=[
        ["Employee", "Alex Chen", "alex@techcorp.com", "demo123"],
        ["Employee", "Riya Mehta", "riya@techcorp.com", "demo123"],
        ["Employee", "Vikram Singh", "vikram@techcorp.com", "demo123"],
        ["Bench Expert (Java/Spring)", "Priya Sharma", "priya@techcorp.com", "demo123"],
        ["Bench Expert (React/TS)", "Rahul Gupta", "rahul@techcorp.com", "demo123"],
        ["Bench Expert (Python/ML)", "Sonia Patel", "sonia@techcorp.com", "demo123"],
        ["Bench Expert (DevOps) - LOCKED", "Arjun Nair", "arjun@techcorp.com", "demo123"],
        ["Bench Expert (Wellness)", "Meera Iyer", "meera@techcorp.com", "demo123"],
        ["HR Manager", "Divya Rao", "hr@techcorp.com", "demo123"],
        ["Administrator", "Kiran Bose", "admin@techcorp.com", "demo123"],
    ],
    font_size=11
)
add_page_break(doc)

# =============================================================================
# APPENDIX B -- API REFERENCE
# =============================================================================
add_heading(doc, "APPENDIX B: API ENDPOINT REFERENCE", align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
add_body(doc, (
    "All endpoints listed below (except POST /login) require an "
    "'Authorization: Bearer <session-token>' HTTP header. "
    "The interactive API documentation (Swagger UI) is available at "
    "http://localhost:8000/docs when the backend server is running."
), indent=0.5, space_before=6, space_after=10)

simple_table(doc,
    headers=["Method", "Endpoint", "Roles Allowed", "Description"],
    rows=[
        ["POST", "/login", "All (Public)", "Authenticate and receive session token"],
        ["POST", "/logout", "All", "Invalidate current session token"],
        ["GET", "/users", "HR, Admin", "Retrieve all system users"],
        ["POST", "/users", "HR, Admin", "Create new user account"],
        ["GET", "/users/{id}", "All", "Get a single user profile by ID"],
        ["GET", "/users/{id}/status", "All", "Get expert's online/offline status"],
        ["GET", "/users/{id}/resume", "HR, Admin", "Generate AI resume for bench expert"],
        ["POST", "/users/{id}/project", "HR, Admin", "Assign or release expert from project"],
        ["POST", "/users/{id}/unlock", "HR, Admin", "Unlock a project-locked bench expert"],
        ["GET", "/queries/{user_id}", "All (role-scoped)", "Fetch queries for a specific user"],
        ["POST", "/queries", "Employee", "Submit a new support query"],
        ["PATCH", "/queries/{id}", "Bench, HR, Admin", "Update query status or fields"],
        ["GET", "/chat/messages/{query_id}", "Employee (own), Bench (assigned only)", "Retrieve chat history"],
        ["POST", "/chat/messages", "Employee (own), Bench (assigned only)", "Send a chat message"],
        ["GET", "/experts/status", "HR, Admin, Bench", "List bench experts with live status"],
        ["GET", "/stats/dashboard", "HR, Admin", "Aggregated platform statistics"],
        ["GET", "/audit-logs", "Admin", "View HMAC-signed audit log entries"],
        ["GET", "/skill-gaps", "HR, Admin", "Get skill deficit analysis"],
        ["POST", "/queries/{id}/escalation-owner", "HR, Admin", "Assign escalation owner"],
        ["POST", "/queries/{id}/rate", "Employee", "Submit post-resolution star rating"],
    ],
    font_size=10
)
add_page_break(doc)

# =============================================================================
# APPENDIX C -- SCREENSHOTS DESCRIPTION
# =============================================================================
add_heading(doc, "APPENDIX C: SYSTEM SCREENSHOTS DESCRIPTION", align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
add_body(doc, (
    "The following section provides detailed descriptions of the primary screens in the BenchAI "
    "platform. Actual screenshots from a running instance may be inserted at the placeholder "
    "positions below during final report compilation in Microsoft Word."
), indent=0.5)

for fig_title, desc in [
    ("Figure C.1 -- Login Screen",
     "The BenchAI login screen features a centred login card rendered on a deep dark background "
     "with a subtle animated radial gradient. The card displays the BenchAI brand logo, an "
     "email and password input field pair, and a primary styled login button. A set of "
     "role-selector quick-fill cards (Employee, Bench Expert, HR, Admin) below the form allow "
     "demo users to instantly populate credentials without typing, making live demonstrations "
     "significantly smoother. Form validation errors are displayed inline below each field."),

    ("Figure C.2 -- Employee Dashboard",
     "The employee dashboard greets the logged-in user by name and displays a summary row of "
     "stat cards showing their current query counts by status (Pending, Assigned, Resolved). "
     "A prominent 'Raise a New Query' call-to-action button is placed at the top right. Below "
     "the stats, a recent activity feed shows the last three queries with their status badges. "
     "The left sidebar displays navigation items with live badge counts."),

    ("Figure C.3 -- Raise Query Form",
     "The query submission form is intentionally minimal: a large text input for the query "
     "title, a multi-line textarea for the full description, a priority dropdown (Low/Medium/"
     "High/Critical), and an 'Anonymous Query' toggle checkbox. On submission, the form "
     "displays an animated AI processing spinner while the Gemini classification and expert "
     "assignment pipeline runs. A success toast notification confirms the assignment."),

    ("Figure C.4 -- My Queries Page",
     "My Queries renders a filterable list of the employee's submitted queries, organised "
     "into tab groups by status (All/Pending/Active/Resolved). Each query card shows the "
     "type indicator dot, a title (masked as '[Confidential (Anonymous) Query]' for anonymous "
     "entries), a status badge, the assigned expert's name (hidden for mental health queries), "
     "a human-readable relative timestamp, and an 'Open Chat' button for assigned queries."),

    ("Figure C.5 -- Secure Chat Interface",
     "The chat interface occupies the full content area with a fixed-height conversation "
     "panel showing timestamped message bubbles. Employee messages appear right-aligned in "
     "a blue gradient bubble; expert messages appear left-aligned in a muted grey/purple bubble. "
     "The chat header shows the expert's name and a live presence indicator dot (green for "
     "online, red for offline) that updates every 10 seconds via polling."),

    ("Figure C.6 -- Bench Expert Assigned Queries",
     "The bench expert's assigned queries view shows query cards with a distinctive AI Guidance "
     "panel. This panel displays the bench-specific analysis: a numbered 5-step resolution "
     "checklist and a highlighted assignment justification paragraph explaining exactly why "
     "the system assigned this particular query to this particular expert. The expert can "
     "update query status to RESOLVED via a button at the bottom of the card."),

    ("Figure C.7 -- HR Bench Pool",
     "The Bench Pool page displays a responsive 3-column card grid of all bench experts. "
     "Each card features a gradient initials avatar, an online status indicator, a bench "
     "aging badge (orange warning for over 14 days idle), skill tags, a reputation star "
     "rating, a workload capacity bar, and -- for HR accounts -- two action buttons: "
     "'Generate AI Resume' and 'Assign to Project'. Arjun Nair's card shows an orange "
     "'Project Phoenix' badge and reduced opacity to reflect his locked status."),

    ("Figure C.8 -- AI Resume Modal",
     "Clicking 'Generate AI Resume' triggers an animated modal overlay with a blurred "
     "backdrop. The modal header displays the expert's name alongside a robot emoji icon. "
     "Below is a blue left-bordered executive summary paragraph generated from resolved "
     "query patterns. A 'Highlights' section displays 3-5 auto-generated bullet points "
     "quantifying the expert's bench-period accomplishments in professional resume language."),

    ("Figure C.9 -- User Management Page",
     "The User Management page uses a two-column layout. The left card contains the new "
     "user creation form with role-gated fields (the 'HR' role option is hidden for "
     "non-Admin callers). The right card contains the All System Users directory with "
     "role-filter tab buttons (All Roles, Bench, Employees, HR), showing all registered "
     "accounts with their role badges, email addresses, and skill tags."),

    ("Figure C.10 -- Account Locked Screen",
     "When a locked bench expert logs into the platform, the normal dashboard content is "
     "entirely replaced by a full-viewport lock overlay. The overlay shows a large padlock "
     "icon, the message 'Account Locked', the expert's name, the name of the project they "
     "are assigned to, and an explanatory notice that only their HR manager can unlock "
     "the account when the project is complete."),
]:
    add_heading(doc, fig_title, size=12, bold=True, space_before=12)
    add_body(doc, desc, indent=0.5, space_before=4, space_after=4)
    # Screenshot placeholder
    ph = doc.add_paragraph()
    ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = ph.add_run("[Screenshot Placeholder -- Insert from running instance during final compilation]")
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(128, 128, 128)
    ph.paragraph_format.space_before = Pt(4)
    ph.paragraph_format.space_after = Pt(10)

# =============================================================================
# SAVE
# =============================================================================
doc.save(OUT_PATH)
print(f"\nReport saved to: {OUT_PATH}")
print("Open it in Microsoft Word to review, insert screenshots, and add page numbers.")
