# -*- coding: utf-8 -*-
"""data_srs_en.py - Academic English prose & translations for docs/10. SRS: SmartOJT System.docx (DOC-07).

All IDs, table/column names, routes, error codes, BR codes, and config keys trace directly to:
  - master_spec/catalog.py (42 UCs, 91 FNs, 32 SCRs, 11 modules, 4 flows)
  - master_spec/errors.py
  - generate_01_business_rules.py (78 BRs)
  - appendix_data_01.py (APPX_A, APPX_B, APPX_C)
  - plan/4. Data Modeling/2. Logical ERD/model_data.py (28 tables, 273 columns)
"""

# ------------------------------------------------------------------ Metadata
PROJECT_NAME = "SmartOJT System"
DOC_TITLE = "Software Requirement Specification"
COVER_METADATA = [
    "Nhóm 2 · VETERAN | AI Modern — Fall 2026",
    "Prepared by Nguyễn Văn Minh Tâm (Tech Lead & Business Analyst)",
    "Review Board: Nguyễn Văn Minh Tâm, Nguyễn Lê Kỳ Thư, Nguyễn Ngọc Anh, Quách Thế Dương",
    "Version 1.0 | Date: 02/12/2026",
]

# ------------------------------------------------------------------ Section I.1: Introduction
INTRO_OVERVIEW = (
    "The SmartOJT System (FPT University HCMC On-the-Job Training Application & Placement Management Platform) "
    "is a centralized web platform engineered to streamline the 14-week compulsory OJT semester (Semester 6). "
    "Under the legacy manual workflow—relying on roughly 50 separate company PDF files (~143 positions, 885 quotas), "
    "Google Forms, scattered emails, Zalo groups, and manual FAP exports—students lacked structured position filtering "
    "and live remaining-quota visibility (P1, P2), experienced opaque application tracking (P3), faced inconsistent "
    "timelines (P4, P5), recruiters lacked applicant management and conflict-free interview scheduling tools (P9), "
    "and the OJT Office (P. QHDN) lacked real-time placement analytics (P12). SmartOJT unifies the end-to-end "
    "lifecycle across three primary actors (Student, Recruiter, and Admin / OJT Office) while enforcing single-placement "
    "integrity (BR-01), two-way interview conflict detection (BR-05), and human-in-the-loop AI assistance (BR-08)."
)

OPERATING_ENV = [
    (
        "Client Environment (Frontend Web): Single Page Application (SPA) built with React 18, TypeScript, Vite, "
        "Tailwind CSS, React Router (role-based route guards), TanStack Query (API caching and server state synchronization), "
        "and the SignalR client for real-time in-app notifications across desktop and tablet/mobile viewports."
    ),
    (
        "Server & Data Infrastructure (Backend): RESTful Web API engineered with ASP.NET Core 8 (.NET 8, C#) following a "
        "3-layer architecture (API, Business Logic, Data Access) plus Background HostedServices (ExpirePostingsJob, "
        "ExpireOffersJob, ReminderJob, NoResponseEscalationJob, NotificationDispatchJob), backed by Microsoft SQL Server "
        "(relational transactional store, 28 tables) and Redis (refresh token revocation, AI response caching, rate-limit counters)."
    ),
    (
        "AI Microservice & Vector Store: Decoupled Python service (FastAPI, Pydantic) communicating exclusively with the "
        "ASP.NET Core Backend over HTTP authenticated via X-Internal-Api-Key (BR-AUTH-006). It integrates Qdrant (vector "
        "database for CV/JD embeddings and OJT RAG knowledge documents), PII masking (pii_masking.py) prior to external "
        "LLM calls, and Google Gemini 3.8 Flash."
    ),
]

USER_CLASSES_INTRO = (
    "SmartOJT enforces Role-Based Access Control (RBAC) across unauthenticated public visitors and three authenticated "
    "primary user roles (Student, Recruiter, and Admin / OJT Office), supported by background system automation:"
)

USER_CLASSES_ROWS = [
    (
        "Unauthenticated / Public Visitor",
        "PUBLIC",
        "Accesses the Login screen (SCR-01: Google OAuth 2.0 and FEID login) and the first-time Organization "
        "Registration flow (SCR-14) when a verified Google email has no existing Account.",
    ),
    (
        "Student",
        "STUDENT",
        "FPTU HCMC students enrolled in an OJT term (Account_Role = 'STUDENT'). Manages personal profile and PDF CVs "
        "(SCR-04, SCR-05), searches published positions (SCR-06, SCR-07), runs Pre-Apply CV Coach (FN-AI-01), submits "
        "and tracks applications (SCR-08, SCR-09), confirms or reschedules interviews with AI NL suggestions (SCR-10), "
        "accepts/declines offers locking a single placement (SCR-11), consults the OJT RAG chatbot (SCR-12), and reads notifications (SCR-13).",
    ),
    (
        "Recruiter (Host Organization)",
        "RECRUITER",
        "Representatives and interviewers of approved host organizations (Account_Role = 'RECRUITER'). Registers and manages "
        "organization profiles and members (SCR-14, SCR-15), drafts/publishes/closes job postings with AI JD review "
        "(SCR-16, SCR-17), screens applicants with evidence-grounded AI matching (SCR-18, SCR-19), schedules two-way "
        "conflict-free interviews and records results with AI question/rubric/email drafts (SCR-20), and issues offers "
        "while tracking confirmed students (SCR-21).",
    ),
    (
        "Administrator (OJT Office / P. QHDN)",
        "ADMIN",
        "OJT Office staff (Account_Role = 'ADMIN'). Approves/rejects/suspends organizations and moderates job postings "
        "(SCR-23, SCR-24), manages user accounts and resets FEID passwords (SCR-25), maintains Major/Skill catalogs, "
        "OjtTerm milestones, TermSetting, and SystemConfig (SCR-26..SCR-28), imports eligible students from simulated FAP "
        "and issues FEID credentials (SCR-29), manages RAG knowledge and escalated questions (SCR-30), and monitors "
        "overview/skill-gap analytics and FAP result exports (SCR-22, SCR-31, SCR-32).",
    ),
]

ASSUMPTIONS_CONSTRAINTS = [
    (
        "Assumptions: No public self-registration exists (DOC-03); student accounts are provisioned by the Admin from "
        "simulated FAP eligibility lists (FEID username = Student_Code, BCrypt password with mandatory first-login change) "
        "or matched against allowed student Google Workspace domains (ALLOWED_STUDENT_EMAIL_DOMAINS). Standard OJT duration "
        "is 14 weeks / 560 hours (minimum 12 weeks upon university approval). External OJT (IC-PDP), early strategic partner "
        "tracks, and student-proposed MOU companies are outside mass-portal applications (BR-POL-TRK-001)."
    ),
    (
        "Technical Dependencies: Google OAuth 2.0 (ID token verification), Cloudinary (private PDF CV & knowledge storage "
        "with short-lived Signed URLs), Gmail SMTP (interview, offer, reminder, and FEID initial-password emails), FAP "
        "simulated gateway (Excel/CSV eligibility import and placement export), Google Gemini 3.8 Flash LLM & embeddings, "
        "SQL Server, Redis, and Qdrant."
    ),
    (
        "Architectural Constraints: All client traffic passes exclusively through the ASP.NET Core 8 Web API (/api/v1) and "
        "SignalR hub (/hubs/notifications); Frontend never calls AI-Service directly (BR-AUTH-006). Every CV sent to external "
        "LLMs passes through PII masking (BR-AI-PII-001). Quantitative thresholds, deadlines, and feature toggles reside in "
        "SystemConfig and TermSetting (BR-ADM-CFG-001). Deployment targets a single VPS orchestrated via Docker Compose and "
        "Caddy automatic HTTPS (DOC-04)."
    ),
]

CONTEXT_DESC = (
    "The System Context Diagram (DFD Level 0) establishes the boundary of the SmartOJT Core Platform and its eight "
    "external entities (Student, Recruiter, OJT Office, Google OAuth 2.0, AI Service, Cloudinary, simulated FAP shown "
    "with a dashed border, and Gmail SMTP). In accordance with DOC-02 and DOC-03, FEID authentication is internal to "
    "SmartOJT (not an external entity) and real-time in-app notifications are delivered internally via SignalR."
)

EXTERNAL_ENTITIES_ROWS = [
    ("EE-01", "Student", "CV PDFs, applications, schedule confirmations/reschedules, offer replies, chat queries",
     "Published positions, remaining quotas, application timeline, interview slots, offers, AI coaching, notifications"),
    ("EE-02", "Recruiter", "Organization profile, job postings & deadlines, screening decisions, interview slots/results, offers",
     "Applicant lists, signed CV URLs, AI evidence matching, conflict alerts, confirmed student lists"),
    ("EE-03", "OJT Office (Admin)", "Organization/posting approvals, user lock/unlock, catalogs, terms/settings, RAG knowledge, FAP import/export triggers",
     "Overview statistics, skill-gap analytics, escalated chatbot questions, FAP export files"),
    ("EE-04", "Google OAuth 2.0", "Authentication request / Google Sign-In flow",
     "Verified Google ID token and user email/sub claims"),
    ("EE-05", "AI Service (FastAPI + Gemini 3.8 Flash)", "PII-masked CV text, JD text, availability text, RAG query, GitHub URL (Phase 2)",
     "CV Coach feedback, evidence-grounded match scores & citations, NL reschedule slots, RAG answers, interview Q&A/rubric/email drafts"),
    ("EE-06", "Cloudinary", "Private PDF CV uploads and knowledge document files",
     "Storage_Path metadata and short-lived Signed URLs (SIGNED_URL_TTL_SECONDS)"),
    ("EE-07", "FAP (Simulated, dashed)", "OJT placement result export file (XLSX/CSV)",
     "Eligible student list (Student_Code, Major, orientation & credit eligibility)"),
    ("EE-08", "Gmail SMTP", "Interview reminders, offer reminders, organization decisions, FEID initial/reset passwords",
     "SMTP delivery status / bounce feedback"),
]

# ------------------------------------------------------------------ Section I.2: Business Main Flows
MAIN_FLOWS_INTRO = (
    "The core end-to-end operational workflows of SmartOJT are modeled as four UML 2.0 / 2.5 Cross-Functional Swimlane "
    "Activity Diagrams covering 100% of business requirements (SV, DN, AD, SYS, AI) across four standardized lanes: "
    "(1) Actor (Student, Recruiter, Admin), (2) Web Client (React SPA), (3) Backend ASP.NET Core (.NET C# & HostedServices), "
    "and (4) Databases & Third-Party Services (SQL Server, Vector DB Qdrant, Google OAuth 2.0, Cloudinary, Gmail SMTP, Gemini AI, FAP)."
)

MAIN_FLOWS = [
    {
        "id": "FLOW-01",
        "title": "2.1. Main-flow 01: Term Setup, Login, CV Submission & Organization Registration (FLOW-01)",
        "image": "flow_01.png",
        "caption": "Figure 1.3: Swimlane Activity Diagram — FLOW-01: Term Setup, Login, CV Submission & Organization Registration",
        "objective": (
            "Admin configures OJT terms, milestones, catalogs, and SystemConfig, imports eligible students from simulated "
            "FAP, and issues FEID accounts. Students log in (Google OAuth or FEID with mandatory first-login password change), "
            "complete their profile, and upload compliant PDF CVs. Recruiters register organizations via Google OAuth and await Admin approval."
        ),
        "lanes": (
            "Lane 1 - Actor (Admin / Recruiter / Student); Lane 2 - Web Client (React SPA); "
            "Lane 3 - Backend ASP.NET Core 8; Lane 4 - SQL Server, Cloudinary, Google OAuth 2.0, FAP (simulated), Gmail SMTP."
        ),
        "steps": (
            "(1) Admin configures OjtTerm, TermMilestone, Major/Skill catalogs, and TermSetting/SystemConfig (cached in parallel); "
            "(2) Admin imports eligible students from FAP into TermEnrollment and issues FEID accounts (BCrypt hash, email sent via Gmail SMTP); "
            "(3) Admin manages user status (ACTIVE/LOCKED); (4) Recruiter authenticates via Google OAuth, receives registrationRequired = true, "
            "and submits organization registration (Organization PENDING); (5) Admin approves/rejects organization (emails sent); "
            "(6) Student authenticates via Google OAuth or FEID (changing initial password if required), updates StudentProfile, and uploads "
            "a PDF CV (<= MAX_CV_FILE_SIZE_MB, matching CV_FILENAME_PATTERN) stored privately in Cloudinary and indexed in Qdrant."
        ),
        "rules": "BR-ADM-CFG-001, BR-ADM-TRM-001/002, BR-ADM-ORG-001/002, BR-AUTH-001/009..014, BR-STU-CV-001..003, BR-SYS-FAP-001.",
        "exceptions": (
            "Ineligible students, invalid CV format/filename, or rejected organizations terminate in a Flow Final node while "
            "preserving the user session for corrective action."
        ),
    },
    {
        "id": "FLOW-02",
        "title": "2.2. Main-flow 02: Job Posting, Position Search, RAG Chatbot, CV Coach & Application (FLOW-02)",
        "image": "flow_02.png",
        "caption": "Figure 1.4: Swimlane Activity Diagram — FLOW-02: Job Posting, Position Search, RAG Chatbot, CV Coach & Application",
        "objective": (
            "Approved organizations create and publish job postings with quotas and deadlines (moderated by Admin when "
            "POSTING_REQUIRES_ADMIN_APPROVAL is enabled, auto-closed upon expiry). Students search/filter positions, consult "
            "the OJT RAG chatbot, evaluate CV-JD fit via Pre-Apply CV Coach, and submit valid applications."
        ),
        "lanes": (
            "Lane 1 - Actor (Recruiter / Student / Admin); Lane 2 - Web Client (React SPA); "
            "Lane 3 - Backend ASP.NET Core 8 & ExpirePostingsJob; Lane 4 - SQL Server, Vector DB (Qdrant), Gemini 3.8 Flash."
        ),
        "steps": (
            "(1) Recruiter drafts JobPosting and optionally invokes AI JD Review (FN-AI-10); (2) Upon publish, posting enters "
            "PENDING_APPROVAL (if POSTING_REQUIRES_ADMIN_APPROVAL = true) for Admin approval to PUBLISHED; (3) ExpirePostingsJob "
            "periodically closes postings past Deadline_At; (4) Student searches/filters published postings and inspects live "
            "remainingQuota; (5) Student queries OJT RAG Chatbot (FN-AI-05), escalating risky/ambiguous questions to Admin; "
            "(6) Student optionally runs Pre-Apply CV Coach (FN-AI-01, PII-masked); (7) Student submits application (FN-APP-01) "
            "inside a transaction checking eligibility, duplicate posting, MAX_CONCURRENT_APPLICATIONS, deadline, and quota, "
            "recording SUBMITTED in ApplicationStatusHistory."
        ),
        "rules": "BR-ADM-POS-001, BR-REC-POS-001..004, BR-STU-ELG-001, BR-STU-SRC-001/002, BR-STU-APP-001..004, BR-AI-PII-001, BR-AI-RAG-001/002, BR-SYS-JOB-001.",
        "exceptions": (
            "Invalid posting quota/deadline, ineligible student, duplicate application, exhausted concurrent quota, or closed "
            "posting are rejected with explicit error codes without partial writes."
        ),
    },
    {
        "id": "FLOW-03",
        "title": "2.3. Main-flow 03: Applicant Screening & Two-Way Conflict-Free Interview Scheduling (FLOW-03)",
        "image": "flow_03.png",
        "caption": "Figure 1.5: Swimlane Activity Diagram — FLOW-03: Applicant Screening & Interview Scheduling",
        "objective": (
            "Recruiters review applicants exclusively within their organization, optionally consult AI Evidence-Grounded "
            "Matching and Interview Assistant, shortlist/reject candidates, and schedule interviews with two-way conflict "
            "prevention while students confirm or request natural-language AI rescheduling."
        ),
        "lanes": (
            "Lane 1 - Actor (Recruiter / Student); Lane 2 - Web Client (React SPA); "
            "Lane 3 - Backend ASP.NET Core 8 & ReminderJob; Lane 4 - SQL Server, Vector DB (Qdrant), Gemini 3.8 Flash, Gmail SMTP."
        ),
        "steps": (
            "(1) Opening a SUBMITTED application transitions it to UNDER_REVIEW (FN-APP-06); (2) Recruiter runs Evidence-Grounded "
            "Matching (FN-AI-02) displaying cited snippets on the original PDF CV; (3) Recruiter transitions application to "
            "SHORTLISTED or REJECTED (FN-APP-07), optionally using AI-drafted reply emails (human-approved); (4) Recruiter "
            "optionally generates AI interview questions (FN-AI-08) and proposes an interview slot (FN-INT-01) guarded by "
            "two-way conflict checking (FN-INT-02); (5) Student confirms slot (FN-INT-03 -> CONFIRMED and INTERVIEW_SCHEDULED) "
            "or requests reschedule (FN-INT-04) aided by AI NL Reschedule (FN-AI-03); (6) ReminderJob dispatches 24h and 1h "
            "reminders idempotently; (7) Recruiter records interview result PASSED or FAILED (FN-INT-06)."
        ),
        "rules": "BR-AUTH-004, BR-REC-SCR-001, BR-REC-INT-001..004, BR-STU-INT-001/002, BR-AI-HUM-001, BR-AI-EVD-001, BR-AI-NLR-001, BR-SYS-NOT-001/003.",
        "exceptions": (
            "Two-way schedule conflicts (409), late reschedule requests, or AI service timeouts (fallback to manual screening/slots) "
            "preserve core recruitment continuity."
        ),
    },
    {
        "id": "FLOW-04",
        "title": "2.4. Main-flow 04: Offer Management, Single-Placement Lock, Monitoring & FAP Export (FLOW-04)",
        "image": "flow_04.png",
        "caption": "Figure 1.6: Swimlane Activity Diagram — FLOW-04: Offer Management, Single-Placement Lock & FAP Export",
        "objective": (
            "Recruiters issue time-bounded offers to passed candidates, students accept or decline (enforcing one placement per "
            "term), background jobs expire overdue offers restoring quotas, and Admins monitor analytics and export OJT results to FAP."
        ),
        "lanes": (
            "Lane 1 - Actor (Recruiter / Student / Admin); Lane 2 - Web Client (React SPA); "
            "Lane 3 - Backend ASP.NET Core 8 & ExpireOffersJob/ReminderJob; Lane 4 - SQL Server, Vector DB, Gemini AI, Gmail SMTP, FAP."
        ),
        "steps": (
            "(1) Recruiter sends an Offer with Expires_At >= OFFER_MIN_TTL_HOURS to an INTERVIEWED_PASSED application (FN-OFR-01), "
            "immediately reserving 1 quota slot; (2) ReminderJob dispatches 24h and 1h offer deadline reminders; (3) Student "
            "views live TTL countdown (FN-OFR-04) and chooses Accept (FN-OFR-05) or Decline (FN-OFR-06); (4) Accepting executes "
            "an atomic ACID transaction: Offer -> ACCEPTED, Application -> ACCEPTED, TermEnrollment -> PLACED, all other active "
            "applications -> VOIDED, and other pending offers -> WITHDRAWN; (5) Declined or expired offers (ExpireOffersJob) "
            "release reserved quota; (6) Recruiter views confirmed students (FN-OFR-07); (7) Admin reviews dynamic overview & "
            "skill-gap analytics (FN-ADM-19/20) and exports results to simulated FAP (FN-ADM-26)."
        ),
        "rules": "BR-REC-OFR-001..004, BR-STU-OFR-001..003, BR-SYS-JOB-002, BR-SYS-NOT-002/003, BR-ADM-REP-001/002, BR-SYS-FAP-001.",
        "exceptions": (
            "Expired offers (410 Gone), already-placed students (409 Conflict), or temporary FAP unavailability (502) are "
            "explicitly handled without corrupting quota or placement invariants."
        ),
    },
]

# ------------------------------------------------------------------ Section I.3: Business Rules (6 Subsystems, 78 BRs)
BR_SUBSYSTEMS_EN = [
    "SUBSYSTEM 1: SYSTEM ADMINISTRATION & DYNAMIC CONFIGURATION (ADMIN / OJT OFFICE & SYSTEMCONFIG)",
    "SUBSYSTEM 2: STUDENT — PROFILE, SEARCH & APPLICATION LIFECYCLE (STUDENT)",
    "SUBSYSTEM 3: AUTHENTICATION, AUTHORIZATION & SESSION SECURITY (AUTH & SECURITY)",
    "SUBSYSTEM 4: HOST ORGANIZATION — JOB POSTINGS, INTERVIEWS & OFFERS (RECRUITER)",
    "SUBSYSTEM 5: BACKGROUND SERVICES, NOTIFICATIONS & FAP INTEGRATION (SCHEDULER, NOTIFICATIONS & FAP)",
    "SUBSYSTEM 6: FPTU HCMC OJT POLICY & AI ASSISTANT GUARDRAILS (OJT POLICY & AI GOVERNANCE)",
]

BR_DESCRIPTIONS_EN = {
    "BR-ADM-CFG-001": "[MUST] All system metrics, quantitative thresholds, deadlines, and business-flow toggles must not be hardcoded in source code; they must be stored centrally in two configuration tables: SystemConfig (global parameters) and TermSetting (per-term parameters) so Administrators can adjust them without recompiling. [Constraint | Static]",
    "BR-ADM-CFG-002": "[MUST] Any update to SystemConfig or TermSetting takes effect only for new transactions created after the update timestamp; existing applications, interviews, or offers retain the parameter snapshot captured at creation time. [Constraint | Static]",
    "BR-ADM-TRM-001": "[MUST] At any point in time, at most one OjtTerm record may be marked as the current term (Is_Current = 1); the term end timestamp must strictly follow the start timestamp (Ends_At > Starts_At). [Constraint | Static]",
    "BR-ADM-TRM-002": "[MUST] All official OJT term milestones (Orientation, Registration Open/Close, Interview Period, Offer Deadline, OJT Start/End) must be read exclusively from TermMilestone rather than entered ad-hoc in notifications or AI prompts. [Constraint | Static]",
    "BR-ADM-ORG-001": "[MUST] Newly registered host organizations always start in PENDING status and are permitted to publish job postings only after an Administrator approves them to APPROVED. [Constraint | Dynamic]",
    "BR-ADM-ORG-002": "[MUST] When an Administrator rejects (REJECTED) or suspends (SUSPENDED) an organization, the system must record an explicit Rejection_Reason and automatically hide or close all active job postings belonging to that organization. [Action Enabler | Static]",
    "BR-ADM-POS-001": "[MUST] When the POSTING_REQUIRES_ADMIN_APPROVAL flag is enabled, every newly created or materially edited job posting must pass through PENDING_APPROVAL and becomes visible to students only after Admin approval to PUBLISHED. [Constraint | Dynamic]",
    "BR-ADM-USR-001": "[MUST] The system must always maintain at least MIN_ACTIVE_ADMIN_ACCOUNTS active ADMIN accounts; any attempt to self-lock or demote the last active Administrator must be rejected. [Constraint | Dynamic]",
    "BR-ADM-USR-002": "[MUST] User accounts exist solely in PENDING, ACTIVE, or LOCKED status; transitioning an account to LOCKED requires entering a Lock_Reason and immediately revoking all active refresh sessions for that account. [Action Enabler | Static]",
    "BR-ADM-CAT-001": "[MUST] The Major and Skill master catalogs shared across student profiles, CVs, and job postings must enforce unique normalized codes/names to support search filtering and skill-gap analytics. [Fact | Static]",
    "BR-ADM-ELG-001": "[MUST] Eligible student rosters are synchronized per term into TermEnrollment (with Eligibility_Synced_At timestamp); students marked INELIGIBLE must include a specific Eligibility_Note reason. [Constraint | Static]",
    "BR-ADM-REP-001": "[MUST] Overview statistics (total applications, placement rate, unfilled quotas, unplaced students) and remaining quotas must be computed dynamically from live transactional tables, never stored in static counter columns. [Computation | Static]",
    "BR-ADM-REP-002": "[SHOULD] System-wide skill-gap analytics are computed by comparing skill demand frequency across open JobPosting_Skill records against extracted CV_Skill sets of eligible students in the same OjtTerm. [Computation | Dynamic]",
    "BR-STU-ELG-001": "[MUST] Only students holding a TermEnrollment record in the current OJT term with Enrollment_Status IN ('ELIGIBLE', 'ACTIVE') may submit applications; students marked INELIGIBLE or PLACED cannot create new applications. [Constraint | Static]",
    "BR-STU-CV-001": "[MUST] Uploaded CV files must have MIME type application/pdf, size > 0 bytes, and size <= MAX_CV_FILE_SIZE_MB (default 10 MB) configured by the Administrator. [Constraint | Dynamic]",
    "BR-STU-CV-002": "[MUST] Uploaded CV filenames must conform to CV_FILENAME_PATTERN (default STUDENTCODE_FULLNAME in uppercase letters, underscores, and spaces only) to prevent misfiling when forwarding CVs to host companies. [Constraint | Dynamic]",
    "BR-STU-CV-003": "[MUST] A CV attached to an existing application remains immutable and linked even if the student edits or deletes their personal CV; deletion is soft-delete (Deleted_At) and editing creates a new CV version. [Constraint | Static]",
    "BR-STU-SRC-001": "[MUST] Students may search and view details only for job postings in the current OJT term whose Posting_Status = 'PUBLISHED' and whose Deadline_At has not elapsed. [Constraint | Static]",
    "BR-STU-SRC-002": "[MUST] Remaining quota displayed on a posting detail is calculated as Quota_Count - COUNT(Offer WHERE Offer_Status IN ('OFFERED', 'ACCEPTED')); when 0, the UI displays quota exhausted and blocks new applications. [Computation | Static]",
    "BR-STU-APP-001": "[MUST] Each student may submit at most one application per job posting within an OJT term (UQ_Application_Enrollment_Posting). [Constraint | Static]",
    "BR-STU-APP-002": "[MUST] The number of concurrent active applications (SUBMITTED, UNDER_REVIEW, SHORTLISTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, OFFERED) for a student in one term must not exceed MAX_CONCURRENT_APPLICATIONS (default 1 per OJT Office policy, Admin-configurable). [Constraint | Dynamic]",
    "BR-STU-APP-003": "[MUST] An application is accepted only when server time <= JobPosting.Deadline_At, Posting_Status = 'PUBLISHED', remaining quota > 0, and Organization.Approval_Status = 'APPROVED', enforced at both Backend and Database layers. [Constraint | Static]",
    "BR-STU-APP-004": "[MUST] Every application status transition across the valid state machine (Appendix B) must append an immutable row to ApplicationStatusHistory (old status, new status, actor or NULL for system, reason, timestamp) within the same transaction. [Constraint | Static]",
    "BR-STU-APP-005": "[MUST] Students may withdraw an application (WITHDRAWN) only before it reaches a confirmed (ACCEPTED) or terminal state (REJECTED, INTERVIEWED_FAILED, DECLINED, EXPIRED, CANCELLED, VOIDED). [Constraint | Static]",
    "BR-STU-INT-001": "[MUST] Upon receiving a PROPOSED interview slot, a student may request a reschedule (RESCHEDULE_REQUESTED) only when remaining time before Starts_At >= RESCHEDULE_MIN_HOURS_BEFORE and application reschedule count < MAX_RESCHEDULE_PER_APPLICATION. [Constraint | Dynamic]",
    "BR-STU-INT-002": "[MUST] Confirming an interview slot (CONFIRMED) locks [Starts_At, Ends_At) on both the student's and the interview panel's schedules; confirmation is blocked if the student already has an overlapping CONFIRMED interview. [Constraint | Static]",
    "BR-STU-OFR-001": "[MUST] Students may respond (Accept or Decline) only to offers in OFFERED status where current server time <= Offer.Expires_At; any late Accept request is rejected even if the background expiry job has not yet run. [Constraint | Static]",
    "BR-STU-OFR-002": "[MUST] Each student may lock at most one OJT placement per term (TermEnrollment.Enrollment_Status = 'PLACED' and unique Placed_Application_ID). Accepting an offer executes a single ACID transaction: Offer -> ACCEPTED, Application -> ACCEPTED, TermEnrollment -> PLACED, all other active applications -> VOIDED, and all other pending offers -> WITHDRAWN. [Action Enabler | Static]",
    "BR-STU-OFR-003": "[SHOULD] When a student's cumulative rejected or interview-failed applications reach AUTO_AWAITING_ASSIGNMENT_REJECTION_COUNT, the system flags or transitions TermEnrollment.Enrollment_Status to AWAITING_ASSIGNMENT for direct OJT Office placement. [Inference | Dynamic]",
    "BR-AUTH-001": "[MUST] Student Google OAuth 2.0 logins must verify the ID token signature against Google Public Keys on the Backend and enforce email membership in ALLOWED_STUDENT_EMAIL_DOMAINS (default @fpt.edu.vn, configurable). [Constraint | Dynamic]",
    "BR-AUTH-002": "[MUST] Every protected business request must carry a valid JWT with configured lifetime (JWT_ACCESS_EXPIRY_MINUTES) and pass RBAC authorization (STUDENT, RECRUITER, ADMIN); LOCKED or PENDING accounts are denied access. [Constraint | Dynamic]",
    "BR-AUTH-003": "[MUST] Students may read or mutate only their own profile, CVs, applications, interviews, offers, and AI chat history; any cross-tenant Student_Profile_ID access returns 403 Forbidden. [Constraint | Static]",
    "BR-AUTH-004": "[MUST] Recruiter members (OrganizationMember with linked Account) may access only postings, applicants, interviews, offers, and AI analyses belonging to their own Organization_ID. [Constraint | Static]",
    "BR-AUTH-005": "[MUST] PDF CV files stored in Cloudinary must remain in private mode and be served to authorized viewers exclusively via short-lived Signed URLs (SIGNED_URL_TTL_SECONDS). [Constraint | Dynamic]",
    "BR-AUTH-006": "[MUST] Communication between the ASP.NET Core Backend and FastAPI AI-Service accepts only internal requests carrying a valid X-Internal-Api-Key header; the Frontend must never call AI-Service directly. [Constraint | Static]",
    "BR-AUTH-007": "[MUST] The simulated dev-login endpoint may be enabled solely in the Development environment and must be completely disabled in Staging and Production. [Constraint | Static]",
    "BR-AUTH-008": "[MUST] API request rates and sensitive AI endpoints must be rate-limited per user/IP using dynamic thresholds RATE_LIMIT_API_PER_MINUTE and RATE_LIMIT_AI_PER_DAY stored in SystemConfig and tracked in Redis. [Constraint | Dynamic]",
    "BR-AUTH-009": "[MUST] SmartOJT supports two authentication providers: Google OAuth 2.0 (STUDENT, RECRUITER, ADMIN) and internal FEID credentials (STUDENT only, Account.Login_Provider = 'FEID', unique Feid_Username). Public self-registration is prohibited; Recruiters/Admins use Google OAuth (initial Admin is seeded). Each person holds one Account (unique Email). [Constraint | Static]",
    "BR-AUTH-010": "[MUST] Administrators issue FEID accounts exclusively to students present in TermEnrollment with Enrollment_Status = 'ELIGIBLE' imported from simulated FAP (BR-SYS-FAP-001); Feid_Username equals Student_Code, a random initial password is sent to the student's university email via Gmail SMTP, and Is_Password_Change_Required is set to 1. [Action Enabler | Static]",
    "BR-AUTH-011": "[MUST] FEID passwords must be at least FEID_PASSWORD_MIN_LENGTH characters (default 8) containing both letters and digits; only BCrypt hashes are persisted in Password_Hash, and plaintext passwords are never stored or logged. [Constraint | Dynamic]",
    "BR-AUTH-012": "[MUST] Whenever Is_Password_Change_Required = 1 (first login or post-Admin reset), the user must change their password before accessing any business API; the new password must satisfy BR-AUTH-011 and differ from the current password, resetting the flag to 0 upon success. [Constraint | Static]",
    "BR-AUTH-013": "[MUST] After LOGIN_MAX_FAILED_ATTEMPTS consecutive failed FEID logins (default 5), the system sets Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES (default 15) and rejects login attempts until expiry; Failed_Login_Count resets to 0 on success. Temporary lockout does not alter Account_Status (LOCKED is reserved for manual Admin locks per BR-ADM-USR-002). [Constraint | Dynamic]",
    "BR-AUTH-014": "[MUST] When an Administrator resets a student's FEID password, the system generates a new random password, emails it to the student via Gmail SMTP, stores its BCrypt hash, sets Is_Password_Change_Required = 1, clears Failed_Login_Count and Lockout_Ends_At, and revokes all active refresh tokens. [Action Enabler | Static]",
    "BR-REC-POS-001": "[MUST] Recruiters may create or publish job postings only when Organization.Approval_Status = 'APPROVED' and the acting user is an active OrganizationMember with Member_Role IN ('OWNER', 'RECRUITER'). [Constraint | Static]",
    "BR-REC-POS-002": "[MUST] A published job posting must have positive quota (Quota_Count > 0), a future deadline (Deadline_At > Now()) not exceeding the OJT term's intake end date, and at least one associated Major (JobPosting_Major). [Constraint | Static]",
    "BR-REC-POS-003": "[MUST] If JobPosting.Has_Allowance = 0, Allowance_Amount must be NULL; if Has_Allowance = 1, Allowance_Amount must be positive or NULL when negotiable. [Constraint | Static]",
    "BR-REC-POS-004": "[MUST] Recruiters may manually close a job posting (CLOSED, setting Closed_At) at any time; closing blocks new applications while allowing previously submitted applications to proceed normally. [Constraint | Static]",
    "BR-REC-SCR-001": "[MUST] Recruiters may transition applications strictly from SUBMITTED to UNDER_REVIEW, and from UNDER_REVIEW to SHORTLISTED or REJECTED; invalid state-machine jumps are rejected. [Constraint | Static]",
    "BR-REC-INT-001": "[MUST] Interviews may be proposed only for applications currently in SHORTLISTED status (or undergoing reschedule/subsequent interview rounds). [Constraint | Static]",
    "BR-REC-INT-002": "[MUST] When proposing or confirming an interview slot [Starts_At, Ends_At), the system must perform two-way conflict detection inside a locked transaction: (1) zero overlap with any PROPOSED/CONFIRMED interview of the same Student_Profile_ID; and (2) zero overlap with any PROPOSED/CONFIRMED interview of any assigned OrganizationMember interviewer. [Constraint | Static]",
    "BR-REC-INT-003": "[MUST] When a student requests a reschedule (RESCHEDULE_REQUESTED) and the recruiter proposes a replacement slot, the system inserts a new Interview row for that round and marks the prior slot CANCELLED to preserve negotiation history. [Action Enabler | Static]",
    "BR-REC-INT-004": "[MUST] Interview results (PASSED or FAILED) may be recorded only for CONFIRMED or COMPLETED slots, transitioning the slot to COMPLETED and Application.Application_Status to INTERVIEWED_PASSED or INTERVIEWED_FAILED. [Constraint | Static]",
    "BR-REC-OFR-001": "[MUST] Recruiters may send an Offer only to applications in INTERVIEWED_PASSED status where the posting has remaining quota (Remaining_Quota > 0). [Constraint | Static]",
    "BR-REC-OFR-002": "[MUST] Each offer must specify an Expires_At deadline such that (Expires_At - Sent_At) >= OFFER_MIN_TTL_HOURS, defaulting to OFFER_DEFAULT_TTL_HOURS from TermSetting. [Constraint | Dynamic]",
    "BR-REC-OFR-003": "[MUST] Each application may have at most one active offer (Offer_Status IN ('OFFERED', 'ACCEPTED') enforced by UQ_Offer_Active); a new offer may be sent only after a prior offer becomes EXPIRED, DECLINED, or WITHDRAWN. [Constraint | Static]",
    "BR-REC-OFR-004": "[MUST] Creating an Offer in OFFERED status immediately reserves one quota slot on the posting; if the Offer becomes DECLINED, EXPIRED, or WITHDRAWN, that quota slot is automatically released. [Action Enabler | Static]",
    "BR-SYS-JOB-001": "[MUST] The ExpirePostingsJob background service runs every JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (default 5 min), transitioning all PUBLISHED JobPostings with Deadline_At < Now() to CLOSED. [Action Enabler | Dynamic]",
    "BR-SYS-JOB-002": "[MUST] The ExpireOffersJob background service runs every JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (default 5 min), transitioning all OFFERED Offers with Expires_At < Now() to EXPIRED, updating Applications to EXPIRED, recording ApplicationStatusHistory (Changed_By_Account_ID = NULL), and releasing reserved quota. [Action Enabler | Dynamic]",
    "BR-SYS-NOT-001": "[SHOULD] The system schedules automated interview reminders ahead of Interview.Starts_At at REMINDER_FIRST_HOURS (default 24h) and REMINDER_SECOND_HOURS (default 1h) for both the student and panel members with accounts. [Action Enabler | Dynamic]",
    "BR-SYS-NOT-002": "[SHOULD] The system schedules automated offer-deadline reminders ahead of Offer.Expires_At at REMINDER_FIRST_HOURS and REMINDER_SECOND_HOURS for pending offers. [Action Enabler | Dynamic]",
    "BR-SYS-NOT-003": "[SHOULD] All notifications generated by background jobs or domain events must include a Deduplication_Key unique per (Account_ID, Notification_Channel, Deduplication_Key) to guarantee idempotency across retries. [Constraint | Static]",
    "BR-SYS-NOT-004": "[SHOULD] Temporarily failed Email notifications are retried up to NOTIFICATION_MAX_RETRY_COUNT times before transitioning to FAILED status. [Action Enabler | Dynamic]",
    "BR-SYS-ESC-001": "[SHOULD] If a completed interview receives no recruiter decision within NO_RESPONSE_ESCALATION_DAYS (default 7 days per FAQ 16), the system sends a reminder to the organization and notifies the student to contact the OJT Office. [Action Enabler | Dynamic]",
    "BR-SYS-FAP-001": "[MUST] Integration with FAP operates in simulated structured file-exchange mode (Excel/CSV): importing eligible student rosters into TermEnrollment and exporting OJT placement results (PLACED / AWAITING_ASSIGNMENT) back to FAP for the OJT Office. [Fact | Static]",
    "BR-POL-DUR-001": "[MUST] Standard OJT duration at FPTU HCMC is STANDARD_OJT_WEEKS weeks (STANDARD_OJT_HOURS hours, default 14 weeks / 560 hours) and no shorter than MIN_OJT_WEEKS weeks (default 12) when formally approved by the university. [Fact | Dynamic]",
    "BR-POL-ELG-001": "[MUST] OJT participation eligibility requires completing at least MIN_CREDIT_PERCENTAGE of specialized curriculum credits prior to the OJT term (excluding Physical Education, default 90%), fulfilling tuition obligations, and attending Orientation. [Constraint | Dynamic]",
    "BR-POL-COM-001": "[MUST] Japanese Combo students (COMBO_JS_REQUIRED_COURSE, default JPD133) and JSV Combo students are prioritized for default allocation at the designated strategic partner (FPT Software HCM) unless otherwise approved by the OJT Office. [Constraint | Dynamic]",
    "BR-POL-TRK-001": "[MUST] Each student participates in exactly one OJT track per term: domestic OJT via SmartOJT, overseas OJT (IC-PDP), early strategic partner intake, or student-proposed MOU organization; off-portal placements do not apply on the mass portal. [Constraint | Static]",
    "BR-POL-EVL-001": "[SHOULD] University OJT passing criteria (stored as authoritative RAG chatbot knowledge): average company evaluation score across soft skills, technical skills, and attitude >= OJT_PASS_MIN_AVG_SCORE (default 5/10), no individual criterion < OJT_PASS_MIN_CRITERION_SCORE (default 4/10), plus completed final survey. [Inference | Dynamic]",
    "BR-AI-PII-001": "[MUST] All CV or student profile texts must pass through the PII masking layer (pii_masking.py: stripping full name, phone, personal email, national ID/address, photo, emergency contacts) before transmission to external LLMs (Gemini). [Constraint | Static]",
    "BR-AI-HUM-001": "[MUST] AI assistants serve strictly in an advisory Human-in-the-Loop capacity; AI must never autonomously mutate application status, reject applicants (REJECTED), or send emails without explicit human approval (AiAnalysis.Review_Status = 'APPROVED'). [Constraint | Static]",
    "BR-AI-EVD-001": "[MUST] Every CV-JD match score from Pre-Apply CV Coach (SV-AI1) and Evidence-Grounded Matching (DN-AI1) must include verbatim CV citations (AiAnalysisItem with Source_Page_Number, Source_Start_Offset, Source_End_Offset) and explicit missing skills without fabricating unstated skills. [Constraint | Static]",
    "BR-AI-RAG-001": "[SHOULD] The OJT RAG Chatbot (SV-AI3) answers strictly from approved active knowledge documents (KnowledgeDocument.Is_Active = 1) meeting RAG_MIN_SIMILARITY_SCORE with mandatory source citations (ChatMessage_KnowledgeDocument); dates and credit thresholds must be queried from TermMilestone and TermSetting, never hallucinated. [Constraint | Dynamic]",
    "BR-AI-RAG-002": "[SHOULD] When the RAG Chatbot detects conflicting dates across knowledge sources or encounters high-risk out-of-scope requests (credit waivers, OJT deferral, post-acceptance company switches, stipend disputes), it states the conflicting sources with a verification warning and triggers escalation to the OJT Office (Is_Escalated = 1). [Action Enabler | Static]",
    "BR-AI-NLR-001": "[MUST] Natural-language interview rescheduling (SV-AI2) proposes at most NL_RESCHEDULE_TOP_K (default 3) alternative free slots pre-validated by the Backend against two-way conflict detection (BR-05) before display to the student. [Constraint | Dynamic]",
    "BR-AI-INT-001": "[SHOULD] Interview probing questions, scoring rubrics (DN-AI4, DN-AI5), and JD reviews (DN-AI2) are persisted as 1NF rows in AiAnalysisItem; drafted feedback emails may be sent only after recruiter review and edit. [Constraint | Static]",
    "BR-AI-GIT-001": "[COULD] The GitHub Verification Agent (DN-AI3, Phase 2) inspects only public repositories explicitly linked by the student on their CV/profile as supplemental technical evidence, bounded by GITHUB_VERIFY_TIMEOUT_SECONDS. [Constraint | Dynamic]",
    "BR-AI-FLB-001": "[MUST] When the external AI service (Gemini API) times out beyond AI_CALL_TIMEOUT_SECONDS, hits rate limits, or fails, the system activates safe fallbacks and never blocks core transactional flows (applying, scheduling, or sending/accepting offers). [Constraint | Dynamic]",
}

# ------------------------------------------------------------------ Section I.5: Screen Details, Authorization & Non-Screen
SCREEN_DESC_EN = {
    "SCR-01": "Route: /login (PUBLIC). Dual-tab sign-in supporting Google OAuth 2.0 (all roles; redirects unknown emails to SCR-14) and internal FEID student credentials (Student_Code + password). Calls FN-AUTH-01, FN-AUTH-02, FN-AUTH-06.",
    "SCR-02": "Route: /change-password (AUTHENTICATED). Mandatory first-login or post-reset password update for FEID student accounts (Is_Password_Change_Required = true). Calls FN-AUTH-05.",
    "SCR-03": "Route: /student (STUDENT). Student overview dashboard displaying OJT term eligibility status, active applications summary, upcoming interviews, pending offers, and quick navigation. Calls FN-APP-02, FN-INT-07, FN-OFR-03, FN-PROF-01.",
    "SCR-04": "Route: /student/profile (STUDENT). Manage personal OJT profile (major, GPA, language proficiency, phone, bio) and inspect FAP-synced TermEnrollment eligibility. Calls FN-PROF-01, FN-PROF-02, FN-ADM-08.",
    "SCR-05": "Route: /student/cvs (STUDENT). Upload PDF CVs (<= 10 MB, STUDENTCODE_FULLNAME pattern), list versions with AI indexing status, preview via Signed URL, and soft-delete unused CVs. Calls FN-PROF-03..06.",
    "SCR-06": "Route: /student/jobs (STUDENT). Search and filter published job postings by keyword, major, skill, work mode, allowance, and remaining quota > 0. Calls FN-POST-01, FN-ADM-08.",
    "SCR-07": "Route: /student/jobs/:postingId (STUDENT). View full position description, live remaining quota, deadline countdown, run Pre-Apply CV Coach AI analysis, and submit an application. Calls FN-POST-02, FN-APP-01, FN-PROF-04, FN-AI-01.",
    "SCR-08": "Route: /student/applications (STUDENT). Paginated list of the student's submitted applications with status filter and OJT term selector. Calls FN-APP-02.",
    "SCR-09": "Route: /student/applications/:applicationId (STUDENT). Inspect application detail, immutable status timeline, interview/offer summaries, and withdraw active applications. Calls FN-APP-03, FN-APP-06, FN-APP-04.",
    "SCR-10": "Route: /student/interviews (STUDENT). View proposed/confirmed interview schedule, confirm slots, request reschedules, and invoke AI Natural-Language Reschedule suggestions. Calls FN-INT-07, FN-INT-03, FN-INT-04, FN-AI-03.",
    "SCR-11": "Route: /student/offers (STUDENT). Inspect active offers with live TTL countdown timer, review terms, and Accept (locking single placement) or Decline. Calls FN-OFR-03..06.",
    "SCR-12": "Route: /student/chatbot (STUDENT). Conversational OJT policy & process RAG chatbot with source citations, feedback rating, and automatic OJT Office escalation banner. Calls FN-AI-04..07.",
    "SCR-13": "Route: /student/notifications (STUDENT). View in-app notifications pushed via SignalR, filter unread items, and mark notifications as read. Calls FN-NOTI-01..03.",
    "SCR-14": "Route: /register-organization (PUBLIC). Post-Google-OAuth onboarding form for unregistered host organizations to submit company details and create a PENDING account. Calls FN-ORG-01.",
    "SCR-15": "Route: /recruiter/organization (RECRUITER). View and edit organization profile and manage organization members/interviewers (add, update role, deactivate). Calls FN-ORG-02..06.",
    "SCR-16": "Route: /recruiter/postings (RECRUITER). Manage the organization's job postings across DRAFT, PENDING_APPROVAL, PUBLISHED, and CLOSED states; submit/publish or close postings. Calls FN-POST-07, FN-POST-05, FN-POST-06.",
    "SCR-17": "Route: /recruiter/postings/new & /recruiter/postings/:postingId/edit (RECRUITER). Create/edit job posting details, required majors/skills, quota, deadline, and run AI JD Review against the student pool. Calls FN-POST-02..04, FN-ADM-08, FN-AI-10.",
    "SCR-18": "Route: /recruiter/postings/:postingId/applicants (RECRUITER). View applicants for a specific posting, filter by status, and trigger AI Evidence-Grounded Matching scores. Calls FN-APP-05, FN-AI-02.",
    "SCR-19": "Route: /recruiter/applications/:applicationId (RECRUITER). Inspect applicant profile, original PDF CV viewer with AI evidence highlights, shortlist/reject controls, AI interview questions, AI rubric/email drafts, and Phase 2 GitHub verification placeholder. Calls FN-APP-06, FN-APP-07, FN-PROF-06, FN-AI-08, FN-AI-09 (FN-AI-11 Phase 2).",
    "SCR-20": "Route: /recruiter/interviews (RECRUITER). Manage organization interview calendar, check two-way conflicts, propose/cancel interview slots, and record PASSED/FAILED outcomes. Calls FN-INT-07, FN-INT-01, FN-INT-02, FN-INT-05, FN-INT-06, FN-ORG-04.",
    "SCR-21": "Route: /recruiter/offers (RECRUITER). Send/withdraw offers for passed candidates, monitor TTL expirations, and inspect placed/confirmed students. Calls FN-OFR-01, FN-OFR-02, FN-OFR-04, FN-OFR-07.",
    "SCR-22": "Route: /admin (ADMIN). OJT Office executive dashboard displaying dynamic placement metrics, open quotas, application funnel distribution, and unplaced students. Calls FN-ADM-19.",
    "SCR-23": "Route: /admin/organizations (ADMIN). Review registered host organizations and approve, reject, or suspend accounts with recorded reasons. Calls FN-ADM-01, FN-ADM-02.",
    "SCR-24": "Route: /admin/postings (ADMIN). Moderate job postings in PENDING_APPROVAL status, inspect full posting details, and approve to PUBLISHED or return to DRAFT. Calls FN-ADM-03, FN-ADM-04, FN-POST-02.",
    "SCR-25": "Route: /admin/users (ADMIN). Search accounts across roles/providers, lock or unlock accounts with Lock_Reason, update roles, and reset student FEID passwords. Calls FN-ADM-05..07.",
    "SCR-26": "Route: /admin/catalogs (ADMIN). Create, update, and soft-deactivate Major and Skill master catalog entries. Calls FN-ADM-08..10.",
    "SCR-27": "Route: /admin/terms (ADMIN). Create and manage OjtTerm records, TermMilestone dates, current-term flag, and per-term TermSetting parameters. Calls FN-ADM-11..14.",
    "SCR-28": "Route: /admin/system-config (ADMIN). Inspect and update global SystemConfig parameters (approvals, file limits, lockouts, rate limits, timeouts). Calls FN-ADM-15, FN-ADM-16.",
    "SCR-29": "Route: /admin/terms/:termId/eligible-students (ADMIN). Import eligible student rosters from simulated FAP (Excel/CSV or gateway), auto-issue FEID accounts, inspect TermEnrollment statuses, and reset FEID passwords. Calls FN-ADM-17, FN-ADM-18, FN-ADM-07, FN-ADM-11.",
    "SCR-30": "Route: /admin/knowledge-base (ADMIN). Upload/ingest and deactivate RAG KnowledgeDocuments and answer escalated student chatbot questions (optionally saving answers as FAQ documents). Calls FN-ADM-21..25.",
    "SCR-31": "Route: /admin/skill-gap (ADMIN). Analyze curriculum skill demand vs. student CV supply across the selected OJT term with optional AI summary and SQL fallback. Calls FN-ADM-20.",
    "SCR-32": "Route: /admin/terms/:termId/fap-export (ADMIN). Export term OJT placement outcomes (PLACED and AWAITING_ASSIGNMENT) as XLSX/CSV or push to simulated FAP. Calls FN-ADM-26, FN-ADM-11.",
}

ROLE_SCOPE_EN = {
    "intro": (
        "SmartOJT enforces Role-Based Access Control (RBAC) via ASP.NET Core [Authorize(Roles = ...)] policies combined "
        "with claim-level tenant ownership checks (BR-AUTH-002, BR-AUTH-003, BR-AUTH-004). Access tokens carry sub "
        "(Account_ID), role, and organizationId claims and are validated on every REST and SignalR request."
    ),
    "roles": [
        "Role 1 - Public / Unauthenticated (PUBLIC): Restricted strictly to Google OAuth sign-in (SCR-01), FEID login (SCR-01), refresh token rotation (FN-AUTH-03), and initial organization registration (SCR-14).",
        "Role 2 - Student (STUDENT): Authenticated via Google OAuth (ALLOWED_STUDENT_EMAIL_DOMAINS) or Admin-provisioned FEID credentials (mandatory password change on SCR-02 when Is_Password_Change_Required = true). Scoped exclusively to own StudentProfile, CVs, TermEnrollment, Applications, Interviews, Offers, and ChatSessions.",
        "Role 3 - Recruiter (RECRUITER): Authenticated via Google OAuth and linked to an active OrganizationMember record. Scoped strictly to their own Organization_ID; posting and offer operations require Organization.Approval_Status = 'APPROVED'.",
        "Role 4 - Administrator / OJT Office (ADMIN): Authenticated via Google OAuth (initial Admin seeded). Holds platform-wide governance over organization approvals, posting moderation, user locking/FEID resets, catalogs, terms, SystemConfig, FAP import/export, and RAG knowledge management.",
    ],
    "security_note": (
        "Session Security & Immediate Refresh Revocation: Access JWTs expire after JWT_ACCESS_EXPIRY_MINUTES (default 30 min). "
        "Refresh tokens are hashed and stored in Redis under auth:refresh:{accountId}:{tokenId} with TTL = JWT_REFRESH_EXPIRY_DAYS "
        "(default 7 days). Whenever an account is locked (BR-ADM-USR-002), its role changes, or an Admin resets a FEID password "
        "(BR-AUTH-014), all auth:refresh:{accountId}:* keys are immediately purged from Redis to terminate active sessions."
    ),
}

NON_SCREEN_ROWS_EN = [
    ("1", "Background Jobs", "FN-SYS-01: ExpirePostingsJob",
     "HostedService executing every JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (default 5 min) to close PUBLISHED JobPostings past Deadline_At (BR-SYS-JOB-001)."),
    ("2", "Background Jobs", "FN-SYS-02: ExpireOffersJob",
     "HostedService executing every JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (default 5 min) to mark overdue OFFERED Offers and Applications as EXPIRED, append ApplicationStatusHistory, and release quota (BR-SYS-JOB-002)."),
    ("3", "Background Jobs", "FN-SYS-03: ReminderJob",
     "HostedService scheduling idempotent IN_APP and EMAIL reminders at REMINDER_FIRST_HOURS (24h) and REMINDER_SECOND_HOURS (1h) before Interview.Starts_At and Offer.Expires_At using Deduplication_Key (BR-SYS-NOT-001..003)."),
    ("4", "Background Jobs", "FN-SYS-04: NoResponseEscalationJob",
     "HostedService checking completed interviews with no recruiter decision after NO_RESPONSE_ESCALATION_DAYS (default 7 days) and issuing escalation reminders to the organization and student (BR-SYS-ESC-001)."),
    ("5", "Background Jobs", "FN-SYS-05: NotificationDispatchJob",
     "HostedService delivering pending IN_APP notifications via SignalR and EMAIL notifications via Gmail SMTP with up to NOTIFICATION_MAX_RETRY_COUNT retries (BR-SYS-NOT-004)."),
    ("6", "Realtime Hub", "FN-NOTI-03: NotificationHub (/hubs/notifications)",
     "SignalR WebSocket hub authenticating JWTs on handshake and binding connections to group user:{accountId} for real-time ReceiveNotification events."),
    ("7", "App Shell Auth", "FN-AUTH-03: Refresh Token & FN-AUTH-04: Logout",
     "Axios interceptor / shell session lifecycle endpoints rotating Redis-backed refresh tokens and revoking single or all user sessions."),
    ("8", "App Shell Identity", "FN-AUTH-06: Get Current User (/api/v1/auth/me)",
     "Bootstrap identity query invoked by the SPA shell on load to resolve role, account status, studentProfile, organization membership, and password-change requirement."),
]

# ------------------------------------------------------------------ Section II: High Level Design (28 Tables)
DESIGN_PROSE = {
    "conceptual_intro": (
        "The Conceptual Entity-Relationship Diagram (Conceptual ERD) captures 23 core domain entities of SmartOJT using "
        "Pure Crow's Foot Notation without intermediate diamond symbols. Many-to-many (M:N) associations—such as "
        "JobPosting-Skill, JobPosting-Major, CV-Skill, Interview-OrganizationMember, and ChatMessage-KnowledgeDocument—are "
        "intentionally preserved at the conceptual level before decomposition into junction tables."
    ),
    "logical_intro": (
        "The Logical Entity-Relationship Diagram (Logical ERD) normalizes the domain into 28 relational tables (273 columns) "
        "in Third Normal Form (3NF), resolving all five M:N associations into explicit composite-key junction tables, clustering "
        "foreign keys at the top of each entity block, and enforcing single-truth state ownership (D1-D12)."
    ),
    "schema_intro": (
        "The physical relational schema targets Microsoft SQL Server 2022 managed through Entity Framework Core 8 migrations. "
        "Key database-level invariants include filtered unique indexes for TermEnrollment.Placed_Application_ID (BR-01), "
        "Account.Feid_Username (DOC-03), Offer active status (OFFERED/ACCEPTED per application), OjtTerm.Is_Current = 1, "
        "and the CHECK constraint CK_AiAnalysis_OneTarget enforcing exactly one target foreign key per AiAnalysis record (D7)."
    ),
    "tables_intro": (
        "Table 2.1 documents all 28 physical tables in the SmartOJT logical/physical model, specifying storage purpose, "
        "primary/foreign keys, and key domain invariants."
    ),
}

TABLE_DESC_EN = {
    "Account": "Core identity and authentication table (PK: Account_ID). Supports Google OAuth (External_Subject_ID) and internal FEID credentials (Feid_Username, Password_Hash, Is_Password_Change_Required, Failed_Login_Count, Lockout_Ends_At). Enforces unique Email and Account_Role (STUDENT | RECRUITER | ADMIN).",
    "StudentProfile": "Persistent student master data (PK: Student_Profile_ID; FK: Account_ID, Major_ID). Stores Student_Code (MSSV), Full_Name, Gpa_Value, Language_Proficiency_Text, and Phone_Number; term-scoped eligibility lives in TermEnrollment.",
    "Organization": "Host internship organization profile (PK: Organization_ID; FK: Approved_By_Account_ID -> Account). Tracks Organization_Name, Approval_Status (PENDING | APPROVED | REJECTED | SUSPENDED), and Rejection_Reason; nullable descriptive fields accommodate legacy PDF data.",
    "OrganizationMember": "Personnel belonging to a host organization (PK: Organization_Member_ID; FK: Organization_ID, Account_ID nullable). Distinguishes OWNER, RECRUITER, and INTERVIEWER roles; Account_ID may be NULL for interviewers without system login (D4/D5).",
    "Major": "Master academic major catalog (PK: Major_ID; unique Major_Code, Major_Name, Is_Active) shared across StudentProfile and JobPosting_Major (BR-ADM-CAT-001).",
    "Skill": "Master technical and soft skill catalog (PK: Skill_ID; unique Skill_Name, Skill_Category, Is_Active) shared across CV_Skill and JobPosting_Skill for search and skill-gap analytics.",
    "OjtTerm": "Academic OJT term definition (PK: Ojt_Term_ID; unique Term_Code, Starts_At, Ends_At, Is_Current). Filtered unique index UQ_OjtTerm_Current ensures at most one active current term (BR-ADM-TRM-001).",
    "TermMilestone": "Official schedule milestones per term (PK: Term_Milestone_ID; FK: Ojt_Term_ID). Single source of truth for Orientation, Registration Open/Close, Interview Period, Offer Deadline, and OJT Start/End dates (BR-ADM-TRM-002).",
    "TermSetting": "Key-value per-term configuration rows (PK: Term_Setting_ID; FK: Ojt_Term_ID; unique (Ojt_Term_ID, Setting_Code)). Stores MAX_CONCURRENT_APPLICATIONS, OFFER_MIN_TTL_HOURS, OFFER_DEFAULT_TTL_HOURS, REMINDER_FIRST_HOURS, etc. (D3).",
    "SystemConfig": "Global key-value configuration rows (PK: Config_Code; FK: Updated_By_Account_ID -> Account). Stores term-independent settings (POSTING_REQUIRES_ADMIN_APPROVAL, FEID_PASSWORD_MIN_LENGTH, LOGIN_MAX_FAILED_ATTEMPTS, timeouts, rate limits) (C-09).",
    "TermEnrollment": "Student-by-Term junction & placement anchor (PK: Term_Enrollment_ID; FK: Student_Profile_ID, Ojt_Term_ID, Placed_Application_ID -> Application). Tracks Enrollment_Status (ELIGIBLE | ACTIVE | PLACED | AWAITING_ASSIGNMENT | INELIGIBLE), Eligibility_Synced_At, and enforces single placement per term via filtered unique Placed_Application_ID (D2).",
    "JobPosting": "Internship position published by an organization for a term (PK: Job_Posting_ID; FK: Organization_ID, Ojt_Term_ID, Created_By_Account_ID). Tracks Quota_Count, Deadline_At, Work_Mode, Has_Allowance, and Posting_Status (DRAFT | PENDING_APPROVAL | PUBLISHED | CLOSED). Remaining quota is derived dynamically from Offer (D1).",
    "CV": "Student PDF resume metadata (PK: CV_ID; FK: Student_Profile_ID). Stores Storage_Path (Cloudinary private), File_Size_Byte, Original_File_Name, Vector_Point_ID (Qdrant), and Deleted_At for soft-delete so submitted Applications retain exact CV versions (D6).",
    "Application": "Student job application (PK: Application_ID; FK: Term_Enrollment_ID, Job_Posting_ID, CV_ID). Unique on (Term_Enrollment_ID, Job_Posting_ID). Application_Status is the sole authoritative owner of the 14-state application lifecycle.",
    "ApplicationStatusHistory": "Immutable audit trail of application transitions (PK: Status_History_ID; FK: Application_ID, Changed_By_Account_ID nullable). NULL Changed_By_Account_ID denotes automated background-job transitions (D11).",
    "Interview": "Scheduled interview round for an application (PK: Interview_ID; FK: Application_ID, Created_By_Account_ID). Tracks Round_Number, Starts_At, Ends_At, Interview_Format (ONLINE | ONSITE), Interview_Status (PROPOSED | CONFIRMED | RESCHEDULE_REQUESTED | COMPLETED | CANCELLED), and Interview_Result (PASSED | FAILED).",
    "Offer": "Formal internship offer tied to an application (PK: Offer_ID; FK: Application_ID, Sent_By_Account_ID). Tracks Offer_Status (OFFERED | ACCEPTED | DECLINED | EXPIRED | WITHDRAWN) and Expires_At. Filtered unique index allows one active OFFERED/ACCEPTED offer per application while permitting re-offers after expiry (D1).",
    "AiAnalysis": "Unified AI output header table (PK: Ai_Analysis_ID; FK: Application_ID, Job_Posting_ID, CV_ID nullable, Reviewed_By_Account_ID). Enforces CK_AiAnalysis_OneTarget (exactly one target FK non-NULL) and Review_Status (DRAFT | APPROVED | REJECTED) for Human-in-the-Loop governance (D7).",
    "AiAnalysisItem": "First-normal-form child rows of AiAnalysis (PK: Ai_Analysis_Item_ID; FK: Ai_Analysis_ID). Stores Item_Type (EVIDENCE_HIGHLIGHT | MISSING_SKILL | REWRITE_TIP | QUESTION | RUBRIC_CRITERION | SUGGESTED_SLOT), Content_Text, Source_Page_Number, Source_Start_Offset, and Source_End_Offset (D7).",
    "KnowledgeDocument": "Approved OJT policy/FAQ source document for RAG chatbot (PK: Knowledge_Document_ID; FK: Uploaded_By_Account_ID). Stores Document_Type, Applicable_Term_Code, Effective_From_At/To_At, Confidence_Level, Vector_Point_ID, and Is_Active.",
    "ChatSession": "Student conversational session with the OJT RAG chatbot (PK: Chat_Session_ID; FK: Student_Profile_ID). Tracks Context_Term_Code and Is_Closed.",
    "ChatMessage": "Individual chat turn (PK: Chat_Message_ID; FK: Chat_Session_ID, Escalation_Assigned_To_Account_ID). Stores Sender_Role (STUDENT | BOT | ADMIN), Feedback_Rating, Is_Escalated, and Handling_Status (PENDING | ANSWERED | CLOSED) so Admin replies reside in the same conversation thread (D8).",
    "Notification": "Unified multi-channel notification entity (PK: Notification_ID; FK: Account_ID). Tracks Notification_Channel (IN_APP | EMAIL), Notification_Status (PENDING | SENT | FAILED), Retry_Count, Read_At, and unique (Account_ID, Notification_Channel, Deduplication_Key) for idempotency (D9).",
    "JobPosting_Skill": "Junction table resolving M:N between JobPosting and Skill (PK: (Job_Posting_ID, Skill_ID)) with Is_Required flag.",
    "JobPosting_Major": "Junction table resolving M:N between JobPosting and Major (PK: (Job_Posting_ID, Major_ID)).",
    "CV_Skill": "Junction table resolving M:N between CV and Skill (PK: (CV_ID, Skill_ID)) storing Extraction_Method (AI_EXTRACTED | MANUAL) for skill-gap reporting.",
    "Interview_OrganizationMember": "Junction table resolving M:N between Interview and OrganizationMember (PK: (Interview_ID, Organization_Member_ID)) representing the interview panel used in two-way conflict detection (BR-REC-INT-002).",
    "ChatMessage_KnowledgeDocument": "Junction table resolving M:N between ChatMessage and KnowledgeDocument (PK: (Chat_Message_ID, Knowledge_Document_ID)) recording Citation_Order and Relevance_Score for RAG source attribution.",
}

# ------------------------------------------------------------------ Section III: Module Metadata & SCR Assignment (All 32 SCRs covered once)
MODULE_META_EN = [
    {
        "id": "AUTH",
        "title": "3.1. Authentication & Session Management (AUTH)",
        "intro": "Covers Google OAuth 2.0 authentication, Admin-provisioned FEID student login with lockout protection, mandatory initial password change, JWT/Redis refresh rotation, logout, and current-user identity resolution.",
        "screens": ["SCR-01", "SCR-02"],
    },
    {
        "id": "PROF",
        "title": "3.2. Student Profile & CV Management (PROF)",
        "intro": "Covers student dashboard overview, personal profile editing, TermEnrollment eligibility inspection, PDF CV upload/AI vector indexing, CV listing, soft deletion, and private Signed URL generation.",
        "screens": ["SCR-03", "SCR-04", "SCR-05"],
    },
    {
        "id": "ORG",
        "title": "3.3. Host Organization Onboarding & Member Management (ORG)",
        "intro": "Covers post-OAuth host organization registration, organization profile retrieval and editing, and recruiter/interviewer member lifecycle management.",
        "screens": ["SCR-14", "SCR-15"],
    },
    {
        "id": "POST",
        "title": "3.4. Job Posting Discovery & Lifecycle Management (POST)",
        "intro": "Covers student job search and live remaining-quota detail views, alongside recruiter posting creation, editing, Admin-moderated publishing, and manual closure.",
        "screens": ["SCR-06", "SCR-07", "SCR-16", "SCR-17"],
    },
    {
        "id": "APP",
        "title": "3.5. Application Submission, Tracking & Screening (APP)",
        "intro": "Covers transactional application submission, student application lists and status timelines, withdrawal, recruiter applicant lists, automatic UNDER_REVIEW transitions, and shortlist/reject decisions.",
        "screens": ["SCR-08", "SCR-09", "SCR-18", "SCR-19"],
    },
    {
        "id": "INT",
        "title": "3.6. Interview Scheduling & Conflict Resolution (INT)",
        "intro": "Covers two-way conflict checking, interview slot proposals, student confirmation or reschedule requests, slot cancellation, interview outcome recording (PASSED/FAILED), and role-scoped schedules.",
        "screens": ["SCR-10", "SCR-20"],
    },
    {
        "id": "OFR",
        "title": "3.7. Offer Management & Single-Placement Lock (OFR)",
        "intro": "Covers sending time-bounded offers, offer withdrawal, student offer listing and TTL countdown inspection, atomic single-placement acceptance (voiding competing applications), decline handling, and confirmed student rosters.",
        "screens": ["SCR-11", "SCR-21"],
    },
    {
        "id": "AI",
        "title": "3.8. AI Assistants & RAG Policy Consultation (AI — MVP)",
        "intro": "Covers MVP Human-in-the-Loop AI features backed by FastAPI, Qdrant, PII masking, and Gemini 3.8 Flash: Pre-Apply CV Coach (FN-AI-01), Evidence-Grounded Matching (FN-AI-02), NL Reschedule Suggestions (FN-AI-03), OJT RAG Chatbot (FN-AI-04..07), Interview Question Generator (FN-AI-08), Rubric & Reply Email Drafts (FN-AI-09), and JD Review (FN-AI-10). Note: AI widgets also embed into SCR-07, SCR-10, SCR-17, SCR-18, and SCR-19; FN-AI-11 (GitHub Verification) is deferred to Section 3.12 Phase 2.",
        "screens": ["SCR-12"],
    },
    {
        "id": "NOTI",
        "title": "3.9. Real-Time & In-App Notifications (NOTI)",
        "intro": "Covers paginated notification retrieval, read-state updates, and the authenticated SignalR WebSocket hub (/hubs/notifications) for real-time event delivery.",
        "screens": ["SCR-13"],
    },
    {
        "id": "ADM",
        "title": "3.10. OJT Office Administration, Catalogs & FAP Integration (ADM)",
        "intro": "Covers organization and posting approvals, user management and FEID password resets, Major/Skill catalogs, OjtTerm/TermMilestone/TermSetting management, SystemConfig, FAP eligible-student import and FEID issuance, overview and skill-gap analytics, RAG knowledge base & escalation resolution, and FAP result exports.",
        "screens": ["SCR-22", "SCR-23", "SCR-24", "SCR-25", "SCR-26", "SCR-27", "SCR-28", "SCR-29", "SCR-30", "SCR-31", "SCR-32"],
    },
    {
        "id": "SYS",
        "title": "3.11. Background Jobs & Automated Scheduling (SYS)",
        "intro": "Covers ASP.NET Core HostedService background workers executing periodic posting expiry, offer revocation with quota restoration, 24h/1h interview and offer reminders, 7-day no-response escalations, and idempotent notification dispatch. No standalone UI screens exist; outputs surface via SCR-13 and SCR-22.",
        "screens": [],
    },
]

PHASE2_META_EN = {
    "title": "3.12. Phase 2 Extensions (Out of MVP Scope — Could Priority)",
    "intro": (
        "In accordance with Decision Log DOC-01, Could-priority scope is excluded from MVP delivery and documented here "
        "for future extension: Use Case UC-26 (Verify GitHub evidence with AI, extending UC-19) and Backend Function "
        "FN-AI-11 (POST /api/v1/ai/github-verifications). On SCR-19 (recruiter/ApplicantDetail), the GitHub verification "
        "trigger remains hidden in MVP builds."
    ),
}

# ------------------------------------------------------------------ Section III: English FN Overrides (All 91 FNs)
FN_EN = {
    "FN-AUTH-01": {
        "preconditions": [
            "PRE-1. The user has obtained a Google ID Token from Google Sign-In on the Frontend.",
            "PRE-2. For students: an Account has already been provisioned via simulated FAP import or exists in Account (public self-registration is disabled).",
            "PRE-3. Google Public Keys endpoint is reachable from the Backend.",
        ],
        "postconditions": [
            "POST-1. On successful login: Account.Last_Login_At and Last_Login_IP are updated; External_Subject_ID is bound on first Google login.",
            "POST-2. The refresh token hash is stored in Redis under auth:refresh:{accountId}:{tokenId} with TTL = JWT_REFRESH_EXPIRY_DAYS days.",
            "POST-3. For an unregistered non-student email: no database rows are created; response returns registrationRequired = true.",
        ],
        "body": {"idToken": ("Non-empty JWT issued by Google", "Google ID Token to verify.")},
        "res_fields": {
            "accessToken": "Access JWT expiring after JWT_ACCESS_EXPIRY_MINUTES minutes.",
            "refreshToken": "Refresh token expiring after JWT_REFRESH_EXPIRY_DAYS days; stored in Redis.",
            "expiresInSeconds": "Remaining lifetime of accessToken in seconds.",
            "user": "User summary: accountId, email, displayName, role, status, organizationId (nullable), isPasswordChangeRequired.",
            "registrationRequired": "true when the email has no Account and must complete organization registration (FN-ORG-01); tokens and user are null.",
        },
        "db": [
            "SELECT Account (Account_ID, Email, Account_Role, Account_Status, External_Subject_ID, Login_Provider, Deleted_At) WHERE Email = @email",
            "SELECT OrganizationMember (Organization_ID, Member_Role, Is_Active) WHERE Account_ID = @accountId AND Deleted_At IS NULL",
            "UPDATE Account SET External_Subject_ID, Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At, Last_Login_IP",
            "Redis SET auth:refresh:{accountId}:{tokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS days)",
        ],
    },
    "FN-AUTH-02": {
        "preconditions": [
            "PRE-1. Administrator has issued a FEID account for an ELIGIBLE student (BR-AUTH-010).",
            "PRE-2. Target account has Login_Provider = 'FEID' and Account_Role = 'STUDENT'.",
        ],
        "postconditions": [
            "POST-1. On valid credentials: Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At updated; refresh token saved in Redis.",
            "POST-2. On invalid password: Failed_Login_Count increments; reaching LOGIN_MAX_FAILED_ATTEMPTS sets Lockout_Ends_At = Now() + LOGIN_LOCKOUT_MINUTES without altering Account_Status.",
        ],
        "body": {
            "username": ("Non-empty, max 50 chars; equals Student_Code", "FEID username (Feid_Username = student code)."),
            "password": ("Non-empty string", "Internal FEID password."),
        },
        "res_fields": {
            "accessToken": "Access JWT expiring after JWT_ACCESS_EXPIRY_MINUTES minutes.",
            "refreshToken": "Refresh token expiring after JWT_REFRESH_EXPIRY_DAYS days; stored in Redis.",
            "expiresInSeconds": "Remaining lifetime of accessToken in seconds.",
            "user": "User summary: accountId, email, displayName, role, status, organizationId (nullable), isPasswordChangeRequired.",
        },
        "db": [
            "SELECT Account (Account_ID, Email, Display_Name, Password_Hash, Account_Role, Account_Status, Login_Provider, Is_Password_Change_Required, Failed_Login_Count, Lockout_Ends_At) WHERE Feid_Username = @username AND Deleted_At IS NULL",
            "UPDATE Account SET Failed_Login_Count, Lockout_Ends_At (on failed login)",
            "UPDATE Account SET Failed_Login_Count = 0, Lockout_Ends_At = NULL, Last_Login_At, Last_Login_IP (on success)",
            "Redis SET auth:refresh:{accountId}:{tokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS days)",
        ],
    },
    "FN-AUTH-03": {
        "preconditions": [
            "PRE-1. Client holds an unexpired refresh token issued by FN-AUTH-01 or FN-AUTH-02.",
            "PRE-2. Redis key auth:refresh:{accountId}:{tokenId} exists (not revoked).",
        ],
        "postconditions": [
            "POST-1. Old refresh token Redis key is deleted; new key auth:refresh:{accountId}:{newTokenId} is created with TTL = JWT_REFRESH_EXPIRY_DAYS days.",
            "POST-2. Client receives a fresh access JWT valid for JWT_ACCESS_EXPIRY_MINUTES minutes.",
        ],
        "body": {"refreshToken": ("Non-empty string formatted {accountId}.{tokenId}.{secret}", "Active refresh token.")},
        "res_fields": {
            "accessToken": "Newly issued access JWT.",
            "refreshToken": "Rotated refresh token (prior token invalidated).",
            "expiresInSeconds": "Access token lifetime in seconds.",
        },
        "db": [
            "SELECT Account (Account_ID, Account_Role, Account_Status, Deleted_At) WHERE Account_ID = @accountId",
            "SELECT OrganizationMember (Organization_ID) WHERE Account_ID = @accountId AND Is_Active = 1 AND Deleted_At IS NULL",
            "Redis DEL auth:refresh:{accountId}:{tokenId}; Redis SET auth:refresh:{accountId}:{newTokenId} (TTL = JWT_REFRESH_EXPIRY_DAYS days)",
        ],
    },
    "FN-AUTH-04": {
        "preconditions": [
            "PRE-1. Request carries a valid Bearer access token.",
            "PRE-2. Caller role is STUDENT, RECRUITER, or ADMIN.",
        ],
        "postconditions": [
            "POST-1. Redis key auth:refresh:{accountId}:{tokenId} is removed so the refresh token cannot be reused.",
            "POST-2. When allSessions = true: all auth:refresh:{accountId}:* keys are purged.",
        ],
        "params": {"Authorization": ("Bearer <accessToken>", "Valid access token.")},
        "body": {
            "refreshToken": ("Non-empty string", "Refresh token of the session to revoke."),
            "allSessions": ("Default false", "true revokes every active session of the account."),
        },
    },
    "FN-AUTH-05": {
        "preconditions": [
            "PRE-1. Account uses Login_Provider = 'FEID' and Account_Role = 'STUDENT'.",
            "PRE-2. Valid access token (allowed even while Is_Password_Change_Required = 1).",
        ],
        "postconditions": [
            "POST-1. Account.Password_Hash stores the BCrypt hash of the new password; Is_Password_Change_Required = 0.",
            "POST-2. All prior refresh tokens are revoked; current session receives a new token pair.",
        ],
        "body": {
            "currentPassword": ("Non-empty string", "Current password."),
            "newPassword": (">= FEID_PASSWORD_MIN_LENGTH chars (default 8), letters + digits, distinct from current", "New FEID password."),
        },
        "res_fields": {
            "accessToken": "New access JWT (pwdChangeRequired = false).",
            "refreshToken": "New refresh token.",
            "expiresInSeconds": "Access token lifetime in seconds.",
        },
    },
    "FN-AUTH-06": {
        "preconditions": [
            "PRE-1. Valid Bearer access token.",
            "PRE-2. Account exists and is not soft-deleted.",
        ],
        "postconditions": ["POST-1. Read-only operation; no state mutation."],
        "params": {"Authorization": ("Bearer <accessToken>", "Valid access token.")},
        "res_fields": {
            "role": "STUDENT, RECRUITER, or ADMIN.",
            "status": "ACTIVE, LOCKED, or PENDING.",
            "loginProvider": "GOOGLE or FEID.",
            "isPasswordChangeRequired": "Flag forcing initial password change.",
            "studentProfile": "Populated for STUDENT: studentProfileId, studentCode, fullName, majorId.",
            "organization": "Populated for RECRUITER: organizationId, memberId, memberRole.",
        },
    },
    "FN-PROF-01": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT who has completed mandatory password change (if FEID).",
            "PRE-2. StudentProfile record exists for the caller's Account.",
        ],
        "postconditions": ["POST-1. Read-only operation; no database changes."],
        "params": {"Authorization": ("Bearer <accessToken>", "Valid student access token.")},
        "res_fields": {
            "studentCode": "Read-only Student_Code.",
            "fullName": "Read-only Full_Name.",
            "email": "Account email (Account.Email).",
            "gpaValue": "4.0-scale GPA (nullable).",
            "languageProficiencyText": "Language proficiency summary.",
            "phoneNumber": "Student phone number.",
            "summaryText": "Personal introduction summary.",
            "enrollment": "Current term TermEnrollment eligibility (ojtTermId, termName, enrollmentStatus, hasAttendedOrientation, eligibilityNote, eligibilitySyncedAt, canApply) or null.",
        },
        "res_example": {
            "studentProfileId": 5, "studentCode": "SE170001", "fullName": "Nguyễn Văn Minh Tâm",
            "email": "tamnvm@fpt.edu.vn", "major": {"majorId": 3, "majorCode": "SE", "majorName": "Software Engineering"},
            "gpaValue": 3.2, "languageProficiencyText": "TOEIC 750", "phoneNumber": "0901234567",
            "summaryText": "Interested in .NET backend engineering.",
            "enrollment": {"ojtTermId": 2, "termName": "Fall 2026", "enrollmentStatus": "ELIGIBLE", "hasAttendedOrientation": True, "eligibilityNote": None, "canApply": True},
        },
    },
    "FN-PROF-02": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT with an existing StudentProfile.",
            "PRE-2. Selected Major exists and Is_Active = 1.",
        ],
        "postconditions": ["POST-1. StudentProfile is updated and Updated_At is set to current UTC/server time."],
        "params": {"Authorization": ("Bearer <accessToken>", "Valid student access token.")},
        "body": {
            "majorId": ("> 0, Major.Is_Active = 1", "Academic major ID."),
            "gpaValue": ("0 <= value <= 4, max 2 decimals", "4.0-scale GPA."),
            "languageProficiencyText": ("Max 200 chars", "Language proficiency."),
            "phoneNumber": ("Max 20 chars, digits, +, spaces", "Contact phone number."),
            "summaryText": ("Max 1000 chars", "Personal summary."),
        },
        "req_example": {"majorId": 3, "gpaValue": 3.2, "languageProficiencyText": "TOEIC 750", "phoneNumber": "0901234567", "summaryText": "Interested in .NET backend engineering."},
        "res_fields": {
            "studentCode": "Read-only Student_Code.",
            "fullName": "Read-only Full_Name.",
            "email": "Account email.",
            "gpaValue": "4.0-scale GPA (nullable).",
            "languageProficiencyText": "Language proficiency summary.",
            "phoneNumber": "Student phone number.",
            "summaryText": "Personal summary.",
        },
        "res_example": {
            "studentProfileId": 5, "studentCode": "SE170001", "fullName": "Nguyễn Văn Minh Tâm",
            "email": "tamnvm@fpt.edu.vn", "major": {"majorId": 3, "majorCode": "SE", "majorName": "Software Engineering"},
            "gpaValue": 3.2, "languageProficiencyText": "TOEIC 750", "phoneNumber": "0901234567",
            "summaryText": "Interested in .NET backend engineering.",
        },
    },
    "FN-PROF-03": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT with StudentProfile (Student_Code used to validate filename).",
            "PRE-2. Cloudinary storage (IFileStorage) is reachable.",
        ],
        "postconditions": [
            "POST-1. PDF is stored privately in Cloudinary; CV records Storage_Path, File_Size_Byte, and Content_Type = application/pdf.",
            "POST-2. On timely AI-Service response: CV.Vector_Point_ID is saved and CV_Skill rows are inserted (Extraction_Method = AI_EXTRACTED).",
            "POST-3. On AI-Service failure/timeout: CV remains saved with Vector_Point_ID = NULL and indexStatus = PENDING (BR-AI-FLB-001).",
        ],
        "params": {"Authorization": ("Bearer <accessToken>", "Valid student access token.")},
        "body": {"file": ("application/pdf in ALLOWED_CV_MIME_TYPES; 0 < size <= MAX_CV_FILE_SIZE_MB (10 MB); matches CV_FILENAME_PATTERN", "PDF CV file named STUDENTCODE_FULLNAME.pdf.")},
        "res_fields": {
            "contentType": "Always application/pdf.",
            "indexStatus": "INDEXED when Vector_Point_ID is set, PENDING on AI-Service fallback.",
            "skills": "Extracted skills: skillId, skillName, extractionMethod.",
            "createdAt": "Creation timestamp (ISO 8601 UTC).",
        },
        "db": [
            "INSERT CV (Student_Profile_ID, Original_File_Name, Storage_Path, File_Size_Byte, Content_Type)",
            "UPDATE CV SET Vector_Point_ID, Updated_At (when AI-Service indexing succeeds)",
            "INSERT CV_Skill (CV_ID, Skill_ID, Extraction_Method = 'AI_EXTRACTED')",
        ],
        "ai_fallback": "Keep CV saved with Vector_Point_ID = NULL and return indexStatus = PENDING; student may still attach the CV to applications manually while indexing retries later.",
        "steps_en_override": [
            "1. Verify caller has STUDENT role and a StudentProfile (BR-AUTH-003).",
            "2. Check multipart file is present, non-empty and <= MAX_CV_FILE_SIZE_MB MB (default 10) (BR-STU-CV-001).",
            "3. Inspect Content-Type and PDF magic bytes (%PDF-); reject non-PDF with ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-001).",
            "4. Check filename (without .pdf) matches CV_FILENAME_PATTERN (STUDENTCODE_FULLNAME uppercase letters, underscores and spaces only) and code prefix equals Student_Code; violation returns ERR_CV_INVALID_FILE_OR_NAME (BR-STU-CV-002).",
            "5. Upload file to Cloudinary private bucket via IFileStorage; on storage failure return ERR_FILE_STORAGE_UNAVAILABLE (BR-AUTH-005).",
            "6. Insert CV row with Original_File_Name, Storage_Path, File_Size_Byte, Content_Type, Vector_Point_ID = NULL.",
            "7. Send PII-masked CV text (BR-AI-PII-001) to AI-Service POST /internal/cv-index (timeout AI_CALL_TIMEOUT_SECONDS).",
            "8. If AI-Service succeeds: update CV.Vector_Point_ID and insert matched Skill rows into CV_Skill (Extraction_Method = AI_EXTRACTED).",
            "9. If AI-Service fails or times out: keep CV saved with Vector_Point_ID = NULL and indexStatus = PENDING (BR-AI-FLB-001).",
            "10. Return 201 with cvId, fileName, indexStatus and extracted skills.",
        ],
    },
    "FN-PROF-04": {
        "preconditions": ["PRE-1. Authenticated STUDENT with StudentProfile."],
        "postconditions": ["POST-1. Read-only operation; returns non-deleted CVs of the student."],
        "params": {
            "Authorization": ("Bearer <accessToken>", "Valid student access token."),
            "page": (">= 1, default 1", "Page number."),
            "pageSize": ("1..50, default 20", "Items per page."),
        },
        "res_fields": {"page": "Current page.", "pageSize": "Items per page.", "totalItems": "Total non-deleted CVs.", "totalPages": "Total pages."},
    },
    "FN-PROF-05": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT.",
            "PRE-2. CV exists, belongs to caller, and Deleted_At IS NULL.",
        ],
        "postconditions": [
            "POST-1. CV.Deleted_At is set; CV is hidden from FN-PROF-04 and blocked for new applications.",
            "POST-2. Existing Application rows referencing CV_ID and the Cloudinary object remain intact (BR-STU-CV-003).",
        ],
        "params": {
            "Authorization": ("Bearer <accessToken>", "Valid student access token."),
            "cvId": ("> 0", "CV ID to soft-delete."),
        },
        "res_fields": {"cvId": "Soft-deleted CV ID.", "referencedByApplications": "Count of existing applications referencing this CV."},
    },
    "FN-PROF-06": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT or RECRUITER.",
            "PRE-2. For RECRUITER: active member of the organization owning a posting applied to with this CV.",
        ],
        "postconditions": ["POST-1. Read-only; generated Signed URL expires after SIGNED_URL_TTL_SECONDS seconds."],
        "params": {
            "Authorization": ("Bearer <accessToken>", "Valid caller access token."),
            "cvId": ("> 0", "CV ID to preview."),
        },
        "res_fields": {
            "cvId": "Target CV ID.",
            "url": "Temporary Signed URL.",
            "expiresInSeconds": "Equals SIGNED_URL_TTL_SECONDS.",
            "expiresAt": "Expiration timestamp (ISO 8601 UTC).",
        },
    },
    "FN-ORG-01": {
        "preconditions": [
            "PRE-1. Organization representative signed in with Google on Frontend and received registrationRequired = true from FN-AUTH-01.",
            "PRE-2. Email in Google ID token does not yet exist in Account.",
        ],
        "postconditions": [
            "POST-1. Creates Account (Account_Role = 'RECRUITER', Login_Provider = 'GOOGLE', Account_Status = 'PENDING').",
            "POST-2. Creates Organization (Approval_Status = 'PENDING') and OrganizationMember (Member_Role = 'OWNER', Is_Active = 1).",
        ],
        "body": {
            "idToken": ("Valid Google ID token", "Identity token of the registering representative."),
            "organizationName": ("2..200 chars", "Host organization name."),
            "industryField": ("2..100 chars", "Industry sector."),
            "addressText": ("5..300 chars", "Headquarters / office address."),
            "websiteUrl": ("Valid http/https URL, max 255 chars", "Organization website."),
            "introductionText": ("Max 2000 chars", "Short organization introduction."),
            "contactName": ("2..100 chars", "Representative full name."),
            "jobTitle": ("Max 100 chars", "Representative job title."),
        },
        "req_example": {
            "idToken": "eyJhbGciOiJSUzI1NiIs...", "organizationName": "FPT Software HCM",
            "industryField": "Software Engineering", "addressText": "Lot E2a-7, D1 Street, Saigon Hi-Tech Park, Thu Duc City",
            "websiteUrl": "https://fptsoftware.com", "introductionText": "Global software engineering partner.",
            "contactName": "Tran Minh Quan", "jobTitle": "HR Manager",
        },
        "res_fields": {
            "organizationId": "Created Organization_ID.",
            "accountId": "Created Account_ID.",
            "approvalStatus": "Organization approval status (PENDING or APPROVED).",
        },
    },
    "FN-ORG-02": {
        "preconditions": [
            "PRE-1. Valid JWT with RECRUITER role (BR-AUTH-002).",
            "PRE-2. Account is linked to an active OrganizationMember (Is_Active = 1, Deleted_At IS NULL).",
        ],
        "postconditions": ["POST-1. Read-only; no database mutations."],
        "res_fields": {
            "organizationId": "Organization ID.", "organizationName": "Organization name.",
            "industryField": "Industry field.", "addressText": "Office address.",
            "introductionText": "Organization introduction.", "approvedAt": "Approval timestamp (nullable).",
        },
        "res_example": {
            "organizationId": 14, "organizationName": "FPT Software HCM", "industryField": "Software Engineering",
            "addressText": "Saigon Hi-Tech Park, Thu Duc City", "websiteUrl": "https://fptsoftware.com",
            "introductionText": "Global software engineering partner.", "approvalStatus": "APPROVED", "approvedAt": "2026-12-01T10:00:00Z",
        },
    },
    "FN-ORG-03": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER role, active member of the organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. Organization record updated with refreshed Updated_At timestamp."],
        "body": {
            "organizationName": ("2..200 chars", "Organization name."),
            "industryField": ("2..100 chars", "Industry sector."),
            "addressText": ("5..300 chars", "Office address."),
            "websiteUrl": ("Valid URL, max 255 chars", "Website URL."),
            "introductionText": ("Max 2000 chars", "Introduction summary."),
        },
        "req_example": {
            "organizationName": "FPT Software HCM", "industryField": "Software & AI",
            "addressText": "Lot E2a-7, D1 Street, Saigon Hi-Tech Park, Thu Duc City",
            "websiteUrl": "https://fptsoftware.com", "introductionText": "Strategic FPTU OJT partner.",
        },
        "res_fields": {"organizationId": "Organization ID.", "organizationName": "Updated organization name.", "updatedAt": "Update timestamp."},
    },
    "FN-ORG-04": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER role belonging to the organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. Returns non-deleted OrganizationMember rows of the organization."],
        "params": {"isActive": ("true | false", "Filter by active flag.")},
        "res_fields": {"fullName": "Member full name.", "email": "Contact email.", "jobTitle": "Job title.", "isActive": "Active status."},
        "res_example": [{"memberId": 31, "fullName": "Tran Minh Quan", "email": "quantm@fpt.com", "jobTitle": "Tech Lead", "memberRole": "OWNER", "isActive": True}],
    },
    "FN-ORG-05": {
        "preconditions": [
            "PRE-1. Valid JWT, active OWNER or RECRUITER member of the organization (BR-AUTH-004).",
            "PRE-2. Organization is approved or active (BR-REC-POS-001).",
        ],
        "postconditions": ["POST-1. Inserts a new OrganizationMember record with Is_Active = 1."],
        "body": {
            "fullName": ("2..100 chars", "Member full name."),
            "email": ("Valid email", "Member email."),
            "jobTitle": ("Max 100 chars", "Job title."),
            "memberRole": ("RECRUITER | INTERVIEWER", "Organization member role."),
        },
        "req_example": {"fullName": "Le Hoang Nam", "email": "namlh@fpt.com", "jobTitle": "Senior Backend Engineer", "memberRole": "INTERVIEWER"},
        "res_fields": {"memberId": "Created member ID.", "fullName": "Member full name.", "memberRole": "Member role.", "isActive": "Active status."},
        "res_example": {"memberId": 32, "fullName": "Le Hoang Nam", "email": "namlh@fpt.com", "memberRole": "INTERVIEWER", "isActive": True},
    },
    "FN-ORG-06": {
        "preconditions": ["PRE-1. Valid JWT, active OWNER or RECRUITER member of the organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. OrganizationMember updated; cannot deactivate the sole OWNER."],
        "body": {
            "fullName": ("2..100 chars", "Member full name."),
            "jobTitle": ("Max 100 chars", "Job title."),
            "memberRole": ("OWNER | RECRUITER | INTERVIEWER", "Member role."),
            "isActive": ("true | false", "Active status."),
        },
        "req_example": {"fullName": "Le Hoang Nam", "jobTitle": "Principal Engineer", "memberRole": "INTERVIEWER", "isActive": False},
        "res_fields": {"memberId": "Member ID.", "fullName": "Member full name.", "memberRole": "Member role.", "isActive": "Active status."},
        "res_example": {"memberId": 32, "fullName": "Le Hoang Nam", "memberRole": "INTERVIEWER", "isActive": False},
    },
    "FN-POST-01": {
        "preconditions": ["PRE-1. Valid JWT with STUDENT role (BR-AUTH-002)."],
        "postconditions": ["POST-1. Returns only PUBLISHED postings in current/specified OjtTerm with Deadline_At >= SYSDATETIME() and Organization.Approval_Status = 'APPROVED' (BR-STU-SRC-001)."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "keyword": ("Max 100 chars", "Search by posting title or organization name."),
            "majorId": ("> 0", "Filter by Major_ID."), "skillId": ("> 0", "Filter by Skill_ID."),
            "workMode": ("ONSITE | HYBRID | ONLINE", "Work mode filter."),
            "hasAllowance": ("true | false", "Filter postings offering allowance."),
            "onlyRemainingQuota": ("true | false", "Return only postings with remainingQuota > 0."),
        },
        "res_fields": {"items": "Job postings with computed remainingQuota.", "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages."},
    },
    "FN-POST-02": {
        "preconditions": ["PRE-1. Valid JWT (STUDENT, owning RECRUITER, or ADMIN) (BR-AUTH-002)."],
        "postconditions": ["POST-1. Returns full posting details with live remainingQuota (BR-STU-SRC-002)."],
        "res_fields": {
            "postingId": "Posting ID.", "postingTitle": "Position title.", "postingStatus": "Posting status.",
            "quotaCount": "Total quota.", "remainingQuota": "Computed remaining quota.", "deadlineAt": "Application deadline.",
            "skills": "Required/preferred skills.", "majors": "Eligible majors.", "hasApplied": "Whether caller student already applied.",
        },
    },
    "FN-POST-03": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER role (BR-AUTH-004).",
            "PRE-2. Organization.Approval_Status = 'APPROVED' (BR-REC-POS-001).",
        ],
        "postconditions": ["POST-1. Creates JobPosting with Posting_Status = 'DRAFT' plus JobPosting_Major and JobPosting_Skill rows."],
        "body": {
            "ojtTermId": ("> 0; active/open OJT term", "OjtTerm.Ojt_Term_ID."),
            "postingTitle": ("5..200 chars", "Position title."),
            "jobDescriptionText": ("20..5000 chars", "Job description."),
            "requirementText": ("10..3000 chars", "Candidate requirements."),
            "benefitText": ("Max 2000 chars", "Benefits summary."),
            "workMode": ("ONSITE | HYBRID | ONLINE", "Work mode."),
            "workLocationText": ("5..300 chars", "Work location."),
            "weeklyHourCount": ("20..48", "Weekly working hours."),
            "quotaCount": (">= 1", "Hiring quota."),
            "deadlineAt": ("Future timestamp", "Application deadline."),
            "hasAllowance": ("true | false", "Whether allowance is provided."),
            "allowanceAmount": (">= 0", "Monthly allowance (VND)."),
            "minimumGpa": ("0.0..4.0", "Minimum GPA."),
            "englishRequirementText": ("Max 200 chars", "English requirement."),
            "contactName": ("2..100 chars", "Contact person."),
            "contactEmail": ("Valid email", "Contact email."),
            "contactPhone": ("9..20 chars", "Contact phone."),
            "majorIds": ("At least 1 active Major_ID", "Eligible major IDs."),
            "skills": ("Items {skillId, isRequired}", "Required/preferred skills."),
        },
        "req_example": {
            "ojtTermId": 3, "postingTitle": ".NET Backend Intern",
            "jobDescriptionText": "Build REST APIs with ASP.NET Core 8...", "requirementText": "Solid C# and SQL Server fundamentals...",
            "workMode": "ONSITE", "workLocationText": "Thu Duc City", "weeklyHourCount": 40, "quotaCount": 5,
            "deadlineAt": "2026-12-20T23:59:59Z", "hasAllowance": True, "allowanceAmount": 3000000,
            "contactName": "Tran Minh Quan", "contactEmail": "quantm@fpt.com", "majorIds": [1], "skills": [{"skillId": 1, "isRequired": True}],
        },
        "res_fields": {"postingId": "Created posting ID.", "postingStatus": "Always DRAFT."},
    },
    "FN-POST-04": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the owning organization (BR-AUTH-004).",
            "PRE-2. Organization.Approval_Status = 'APPROVED'.",
        ],
        "postconditions": ["POST-1. Updates JobPosting and synchronizes JobPosting_Major and JobPosting_Skill."],
        "body": {
            "postingTitle": ("5..200 chars", "Position title."), "jobDescriptionText": ("20..5000 chars", "Job description."),
            "requirementText": ("10..3000 chars", "Requirements."), "benefitText": ("Max 2000 chars", "Benefits."),
            "workMode": ("ONSITE | HYBRID | ONLINE", "Work mode."), "workLocationText": ("5..300 chars", "Work location."),
            "weeklyHourCount": ("20..48", "Weekly hours."), "quotaCount": (">= currently reserved Offers", "Hiring quota."),
            "deadlineAt": ("Valid timestamp", "Deadline."), "majorIds": ("At least 1 Major_ID", "Eligible majors."),
            "skills": ("{skillId, isRequired}", "Skill list."),
        },
        "res_fields": {"postingId": "Posting ID.", "postingStatus": "Status after update.", "updatedAt": "Update timestamp."},
    },
    "FN-POST-05": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the owning organization (BR-AUTH-004).",
            "PRE-2. Organization.Approval_Status = 'APPROVED' (BR-ADM-ORG-001).",
            "PRE-3. Posting is in DRAFT with Deadline_At > Now() and Quota_Count >= 1.",
        ],
        "postconditions": ["POST-1. Posting_Status transitions to PENDING_APPROVAL (if flag enabled) or PUBLISHED (setting Published_At)."],
        "res_fields": {"postingId": "Posting ID.", "postingStatus": "PENDING_APPROVAL or PUBLISHED."},
    },
    "FN-POST-06": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the owning organization (BR-AUTH-004).",
            "PRE-2. Posting is PUBLISHED or PENDING_APPROVAL.",
        ],
        "postconditions": ["POST-1. Posting_Status becomes CLOSED, Closed_At = SYSDATETIME(); existing applications continue uninterrupted (BR-REC-POS-004)."],
        "res_fields": {"postingId": "Posting ID.", "closedAt": "Closure timestamp."},
    },
    "FN-POST-07": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER belonging to the organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. Returns paginated job postings owned by the caller's organization."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("DRAFT | PENDING_APPROVAL | PUBLISHED | CLOSED", "Filter by status."),
        },
        "res_fields": {"items": "Organization job postings.", "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages."},
    },
    "FN-APP-01": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. STUDENT role with TermEnrollment in the posting's OjtTerm in ELIGIBLE or ACTIVE status (BR-STU-ELG-001).",
            "PRE-3. Posting is PUBLISHED, Deadline_At not passed, remaining quota > 0, Organization APPROVED (BR-STU-APP-003).",
            "PRE-4. Selected CV belongs to the student and Deleted_At IS NULL.",
        ],
        "postconditions": [
            "POST-1. Inserts Application (Application_Status = 'SUBMITTED') linking Term_Enrollment_ID, Job_Posting_ID, CV_ID.",
            "POST-2. Inserts ApplicationStatusHistory (From_Status = NULL, To_Status = 'SUBMITTED') in the same transaction (BR-STU-APP-004).",
            "POST-3. Transitions TermEnrollment from ELIGIBLE to ACTIVE if applicable (C-08).",
            "POST-4. Rolls back all writes on any error.",
        ],
        "params": {"postingId": ("> 0", "Target JobPosting.Job_Posting_ID.")},
        "body": {"cvId": ("> 0; student's own non-deleted CV", "CV.CV_ID attached to the application.")},
        "res_fields": {
            "applicationId": "Created Application_ID.", "postingId": "Target posting ID.", "cvId": "Attached CV ID.",
            "applicationStatus": "Always SUBMITTED.", "submittedAt": "Submission timestamp (UTC).", "enrollmentStatus": "Updated TermEnrollment status (ACTIVE).",
        },
    },
    "FN-APP-02": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. STUDENT role with StudentProfile.",
        ],
        "postconditions": [
            "POST-1. Read-only; no mutations.",
            "POST-2. Scoped strictly to caller's TermEnrollment records (BR-AUTH-003).",
        ],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("Valid Application_Status", "Filter by status (e.g., OFFERED)."),
            "termId": ("> 0; defaults to current term", "Filter by TermEnrollment.Ojt_Term_ID."),
        },
        "res_fields": {
            "items[].applicationId": "Application ID.", "items[].postingId": "Posting ID.",
            "items[].applicationStatus": "Current Application_Status.", "page": "Current page.",
            "pageSize": "Page size.", "totalItems": "Total matching applications.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"applicationId": 5012, "postingId": 301, "postingTitle": ".NET Backend Intern", "organizationName": "ABC Tech Co.", "applicationStatus": "OFFERED", "submittedAt": "2026-12-02T09:15:30Z", "updatedAt": "2026-12-09T03:00:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-APP-03": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. Application owner STUDENT or owning-organization RECRUITER (BR-AUTH-003, BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Read-only; no mutations.",
            "POST-2. Returns complete chronological ApplicationStatusHistory events (BR-STU-APP-004).",
        ],
        "params": {"applicationId": ("> 0", "Application.Application_ID.")},
        "res_fields": {
            "applicationId": "Application ID.", "applicationStatus": "Current status.",
            "events[].fromStatus": "ApplicationStatusHistory.From_Status (NULL at creation).",
            "events[].actorType": "SYSTEM when Changed_By_Account_ID is NULL, else USER.",
            "interviews[]": "Associated interview rounds: interviewId, roundNumber, interviewStatus, startsAt, endsAt, interviewResult.",
            "offer": "Latest offer: offerId, offerStatus, sentAt, expiresAt.",
        },
        "res_example": {
            "applicationId": 5012, "applicationStatus": "INTERVIEW_SCHEDULED",
            "events": [
                {"fromStatus": None, "toStatus": "SUBMITTED", "changedAt": "2026-12-02T09:15:30Z", "actorType": "USER", "changeReason": "Student submitted application"},
                {"fromStatus": "SHORTLISTED", "toStatus": "INTERVIEW_SCHEDULED", "changedAt": "2026-12-05T02:00:00Z", "actorType": "SYSTEM", "changeReason": "Student confirmed interview slot"},
            ],
            "interviews": [{"interviewId": 77, "roundNumber": 1, "interviewStatus": "CONFIRMED", "startsAt": "2026-12-08T03:00:00Z", "endsAt": "2026-12-08T04:00:00Z", "interviewResult": None}],
            "offer": None,
        },
        "db": [
            "SELECT Application JOIN JobPosting JOIN TermEnrollment WHERE Application_ID = @applicationId",
            "SELECT OrganizationMember (Account_ID, Organization_ID, Is_Active, Deleted_At) when role = RECRUITER",
            "SELECT ApplicationStatusHistory, Interview, Offer WHERE Application_ID = @applicationId",
        ],
    },
    "FN-APP-04": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. STUDENT role owning the application.",
            "PRE-3. Application_Status in active set: SUBMITTED, UNDER_REVIEW, SHORTLISTED, INTERVIEW_SCHEDULED, INTERVIEWED_PASSED, OFFERED (BR-STU-APP-005).",
        ],
        "postconditions": [
            "POST-1. Application_Status = WITHDRAWN and ApplicationStatusHistory row inserted atomically (BR-STU-APP-004).",
            "POST-2. Active Interviews move to CANCELLED; any OFFERED Offer moves to WITHDRAWN releasing quota (BR-REC-OFR-004).",
            "POST-3. TermEnrollment reverts from ACTIVE to ELIGIBLE if no active applications remain (C-08).",
        ],
        "params": {"applicationId": ("> 0", "Application.Application_ID.")},
        "body": {"reason": ("Max 500 chars", "Withdrawal reason recorded in ApplicationStatusHistory.Change_Reason.")},
        "req_example": {"reason": "Accepted another suitable opportunity"},
        "res_fields": {"applicationId": "Application ID.", "applicationStatus": "Always WITHDRAWN.", "enrollmentStatus": "Updated TermEnrollment status (ELIGIBLE or ACTIVE)."},
        "db": [
            "UPDATE Application SET Application_Status = 'WITHDRAWN'; INSERT ApplicationStatusHistory",
            "UPDATE Interview SET Interview_Status = 'CANCELLED'; UPDATE Offer SET Offer_Status = 'WITHDRAWN'",
            "SELECT COUNT(Application) WHERE Term_Enrollment_ID AND Application_Status IN (active set)",
            "UPDATE TermEnrollment SET Enrollment_Status = 'ELIGIBLE' WHERE Enrollment_Status = 'ACTIVE' AND active count = 0",
        ],
    },
    "FN-APP-05": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. Active OrganizationMember of the organization owning the posting (BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. Read-only; viewing the list does not change SUBMITTED status.",
            "POST-2. Student personal phone and personal email are omitted from the list payload.",
        ],
        "params": {
            "postingId": ("> 0", "Job posting ID owned by caller's organization."),
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("Valid Application_Status", "Filter by status (e.g., SHORTLISTED)."),
        },
        "res_fields": {
            "items[].applicationId": "Application ID.", "items[].cvId": "Submitted CV ID.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"applicationId": 5012, "studentProfileId": 901, "fullName": "Nguyen Van A", "studentCode": "SE123456", "gpaValue": 3.4, "applicationStatus": "SUBMITTED", "submittedAt": "2026-12-02T09:15:30Z", "cvId": 128}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-APP-06": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. Application owner STUDENT or owning-organization RECRUITER (BR-AUTH-003, BR-AUTH-004).",
        ],
        "postconditions": [
            "POST-1. For STUDENT: read-only.",
            "POST-2. For RECRUITER opening a SUBMITTED application: transitions to UNDER_REVIEW and logs ApplicationStatusHistory atomically (BR-REC-SCR-001, BR-STU-APP-004).",
            "POST-3. Returns CV Signed URL expiring in SIGNED_URL_TTL_SECONDS (BR-AUTH-005).",
        ],
        "params": {"applicationId": ("> 0", "Application.Application_ID.")},
        "res_fields": {
            "applicationId": "Application ID.",
            "applicationStatus": "Status after inspection (UNDER_REVIEW if recruiter opened SUBMITTED).",
            "skills[]": "CV skills (Skill.Skill_Name).",
            "aiAnalyses[]": "RECRUITER only: advisory aiAnalysisId, analysisType, reviewStatus, scoreValue, summaryText.",
        },
        "res_example": {
            "applicationId": 5012, "applicationStatus": "UNDER_REVIEW", "submittedAt": "2026-12-02T09:15:30Z",
            "posting": {"postingId": 301, "postingTitle": ".NET Backend Intern"},
            "student": {"studentProfileId": 901, "fullName": "Nguyen Van A", "studentCode": "SE123456", "gpaValue": 3.4, "summaryText": "Focused on backend engineering", "languageProficiencyText": "IELTS 6.5"},
            "cv": {"cvId": 128, "originalFileName": "SE123456_NGUYEN VAN A.pdf", "signedUrl": "https://res.cloudinary.com/.../signed", "signedUrlExpiresInSeconds": 300},
            "skills": ["C#", "SQL Server"],
            "aiAnalyses": [{"aiAnalysisId": 41, "analysisType": "EVIDENCE_MATCH", "reviewStatus": "DRAFT", "scoreValue": 78.5, "summaryText": "78.5% match, advisory only"}],
            "history": [{"fromStatus": None, "toStatus": "SUBMITTED", "changedAt": "2026-12-02T09:15:30Z"}],
        },
        "db": [
            "SELECT Application JOIN StudentProfile, CV, CV_Skill, Skill, JobPosting, ApplicationStatusHistory, AiAnalysis",
            "UPDATE Application SET Application_Status = 'UNDER_REVIEW' WHERE Application_Status = 'SUBMITTED' (RECRUITER only)",
            "INSERT ApplicationStatusHistory (when transitioned to UNDER_REVIEW)",
        ],
    },
    "FN-APP-07": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT, Account_Status = 'ACTIVE' (BR-AUTH-002).",
            "PRE-2. Active OrganizationMember of the posting's organization (BR-AUTH-004).",
            "PRE-3. Current Application_Status = 'UNDER_REVIEW' (BR-REC-SCR-001).",
        ],
        "postconditions": [
            "POST-1. Application_Status becomes SHORTLISTED or REJECTED with an atomic ApplicationStatusHistory row (BR-STU-APP-004).",
            "POST-2. Student receives an IN_APP STATUS_CHANGED notification.",
            "POST-3. On REJECTED: TermEnrollment reverts to ELIGIBLE if no active applications remain (C-08), or flags AWAITING_ASSIGNMENT when rejection threshold is reached (BR-STU-OFR-003).",
        ],
        "params": {"applicationId": ("> 0", "Application.Application_ID.")},
        "body": {
            "status": ("SHORTLISTED or REJECTED", "Target application status."),
            "reason": ("Max 500 chars; recommended when REJECTED", "Reason persisted in ApplicationStatusHistory.Change_Reason."),
        },
        "req_example": {"status": "SHORTLISTED", "reason": "Meets technical stack requirements"},
        "res_fields": {"applicationId": "Application ID.", "fromStatus": "Always UNDER_REVIEW.", "applicationStatus": "SHORTLISTED or REJECTED.", "changedAt": "Transition timestamp."},
        "db": [
            "UPDATE Application SET Application_Status = @status; INSERT ApplicationStatusHistory; INSERT Notification",
            "SELECT COUNT(Application) WHERE Term_Enrollment_ID (active / rejected+failed counts)",
            "UPDATE TermEnrollment SET Enrollment_Status = 'ELIGIBLE' or 'AWAITING_ASSIGNMENT' (per policy)",
        ],
    },
    "FN-INT-01": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the posting's organization (BR-AUTH-004).",
            "PRE-2. Application is in SHORTLISTED status (BR-REC-INT-001).",
        ],
        "postconditions": ["POST-1. Creates Interview (PROPOSED) and Interview_OrganizationMember panel rows after two-way conflict check."],
        "body": {
            "startsAt": ("Future timestamp", "Interview start time."), "endsAt": ("Strictly after startsAt", "Interview end time."),
            "interviewFormat": ("ONLINE | ONSITE", "Interview format."),
            "locationText": ("Required when ONSITE", "Physical venue."), "meetingUrl": ("Required when ONLINE", "Online meeting URL."),
            "interviewerMemberIds": ("At least 1 active OrganizationMember", "Panel member IDs."),
        },
        "res_fields": {"interviewId": "Created interview ID.", "applicationId": "Application ID.", "roundNumber": "Interview round."},
    },
    "FN-INT-02": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER role (BR-AUTH-004)."],
        "postconditions": ["POST-1. Read-only; returns student and interviewer schedule overlaps if any."],
        "body": {
            "applicationId": ("> 0", "Application ID."), "startsAt": ("Valid timestamp", "Proposed start time."),
            "endsAt": ("After startsAt", "Proposed end time."), "interviewerMemberIds": ("Non-empty array", "Panel member IDs."),
        },
        "res_fields": {"hasConflict": "true if any conflict exists.", "studentConflicts": "Conflicting student intervals.", "interviewerConflicts": "Conflicting interviewer intervals."},
    },
    "FN-INT-03": {
        "preconditions": [
            "PRE-1. Valid JWT, STUDENT owning the application (BR-AUTH-003).",
            "PRE-2. Interview_Status = 'PROPOSED'.",
        ],
        "postconditions": ["POST-1. Interview_Status = CONFIRMED; Application moves SHORTLISTED -> INTERVIEW_SCHEDULED with ApplicationStatusHistory (C-07)."],
        "res_fields": {"interviewId": "Confirmed interview ID."},
    },
    "FN-INT-04": {
        "preconditions": [
            "PRE-1. Valid JWT, STUDENT owning the application (BR-AUTH-003).",
            "PRE-2. Interview_Status is PROPOSED or CONFIRMED.",
        ],
        "postconditions": ["POST-1. Interview moves to RESCHEDULE_REQUESTED with Reschedule_Reason; recruiter is notified to propose a new slot."],
        "body": {"reason": ("5..500 chars", "Reschedule reason and preferred availability.")},
        "req_example": {"reason": "I have an academic exam from 08:30 to 10:00; requesting an afternoon slot on the same day."},
        "res_fields": {"interviewId": "Interview ID."},
    },
    "FN-INT-05": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER belonging to the posting's organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. Interview_Status = CANCELLED; if application was INTERVIEW_SCHEDULED, reverts to SHORTLISTED with ApplicationStatusHistory."],
        "body": {"reason": ("Max 500 chars", "Cancellation reason.")},
        "req_example": {"reason": "Panel interviewer unavailable due to urgent conflict; a new slot will be proposed."},
        "res_fields": {"interviewId": "Cancelled interview ID.", "applicationStatus": "Application status post-cancellation."},
    },
    "FN-INT-06": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the organization (BR-AUTH-004).",
            "PRE-2. Interview_Status = 'CONFIRMED'.",
        ],
        "postconditions": ["POST-1. Interview_Status = COMPLETED, Interview_Result = PASSED/FAILED; Application moves to INTERVIEWED_PASSED or INTERVIEWED_FAILED with ApplicationStatusHistory (BR-REC-INT-004)."],
        "body": {
            "result": ("PASSED | FAILED", "Interview outcome."),
            "scoreValue": ("0..10", "Composite interview score."),
            "resultNote": ("5..2000 chars", "Detailed evaluation feedback."),
        },
        "req_example": {"result": "PASSED", "scoreValue": 8.5, "resultNote": "Strong ASP.NET Core and SQL skills with clear communication."},
        "res_fields": {"interviewId": "Completed interview ID."},
    },
    "FN-INT-07": {
        "preconditions": ["PRE-1. Valid JWT with STUDENT or RECRUITER role (BR-AUTH-003, BR-AUTH-004)."],
        "postconditions": ["POST-1. Returns scoped interviews with panel members and slot statuses."],
        "params": {
            "status": ("PROPOSED | CONFIRMED | RESCHEDULE_REQUESTED | COMPLETED | CANCELLED", "Filter by interview status."),
            "from": ("Valid ISO timestamp", "Start date filter."), "to": ("Valid ISO timestamp", "End date filter."),
        },
        "res_fields": {
            "interviewId": "Interview ID.", "applicationId": "Application ID.", "postingTitle": "Position title.",
            "startsAt": "Start timestamp.", "endsAt": "End timestamp.", "interviewStatus": "Slot status.",
        },
    },
    "FN-OFR-01": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the posting's organization (BR-AUTH-004).",
            "PRE-2. Application is INTERVIEWED_PASSED with no active OFFERED Offer and remaining quota > 0 (BR-REC-OFR-001, BR-REC-OFR-003).",
        ],
        "postconditions": ["POST-1. Creates Offer (OFFERED) reserving 1 quota slot; transitions Application to OFFERED with ApplicationStatusHistory."],
        "body": {
            "expiresInHours": (">= OFFER_MIN_TTL_HOURS, default OFFER_DEFAULT_TTL_HOURS", "Offer validity TTL in hours."),
            "offerConditionText": ("10..2000 chars", "Internship terms, allowance, and tentative start date."),
        },
        "req_example": {"expiresInHours": 72, "offerConditionText": "14-week internship (560h), 3,000,000 VND/month allowance, starting 05/01/2027."},
        "res_fields": {"offerId": "Created offer ID.", "applicationId": "Application ID.", "expiresAt": "Response deadline."},
    },
    "FN-OFR-02": {
        "preconditions": [
            "PRE-1. Valid JWT, RECRUITER belonging to the posting's organization (BR-AUTH-004).",
            "PRE-2. Offer is in OFFERED status.",
        ],
        "postconditions": ["POST-1. Offer_Status = WITHDRAWN; Application reverts to INTERVIEWED_PASSED (or WITHDRAWN) and 1 quota slot is released."],
        "body": {"reason": ("Max 500 chars", "Offer withdrawal reason.")},
        "req_example": {"reason": "Headcount plan adjusted for this role."},
        "res_fields": {"offerId": "Offer ID.", "applicationStatus": "Application status post-withdrawal."},
    },
    "FN-OFR-03": {
        "preconditions": ["PRE-1. Valid JWT, STUDENT role (BR-AUTH-003)."],
        "postconditions": ["POST-1. Returns offers belonging solely to the authenticated student."],
        "res_fields": {
            "offerId": "Offer ID.", "applicationId": "Application ID.", "postingTitle": "Position title.",
            "organizationName": "Organization name.", "expiresAt": "Response deadline.", "remainingSeconds": "Seconds remaining until expiry.",
        },
    },
    "FN-OFR-04": {
        "preconditions": ["PRE-1. Valid JWT; caller is recipient STUDENT or sender RECRUITER (BR-AUTH-003, BR-AUTH-004)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "res_fields": {
            "offerId": "Offer ID.", "applicationId": "Application ID.", "offerStatus": "Offer status.",
            "offerConditionText": "Internship terms.", "sentAt": "Sent timestamp.", "expiresAt": "Response deadline.", "remainingSeconds": "Seconds remaining.",
        },
        "res_example": {
            "offerId": 901, "applicationId": 5012, "offerStatus": "OFFERED",
            "offerConditionText": "14-week internship (560h), 3,000,000 VND/month allowance.",
            "sentAt": "2026-12-02T14:00:00Z", "expiresAt": "2026-12-05T14:00:00Z", "remainingSeconds": 259200,
        },
    },
    "FN-OFR-05": {
        "preconditions": [
            "PRE-1. Valid JWT, STUDENT owning the Offer (BR-AUTH-003).",
            "PRE-2. TermEnrollment is not already PLACED (BR-STU-OFR-002).",
            "PRE-3. Offer_Status = 'OFFERED' and Expires_At >= SYSDATETIME() (BR-STU-OFR-001).",
        ],
        "postconditions": [
            "POST-1. Offer_Status = ACCEPTED; Application_Status = ACCEPTED.",
            "POST-2. TermEnrollment.Enrollment_Status = PLACED, Placed_Application_ID = Application_ID, Placed_At = SYSDATETIME().",
            "POST-3. All other active Applications of the same Term_Enrollment_ID become VOIDED; other OFFERED Offers become WITHDRAWN.",
        ],
        "res_fields": {"offerId": "Accepted offer ID."},
    },
    "FN-OFR-06": {
        "preconditions": [
            "PRE-1. Valid JWT, STUDENT owning the Offer (BR-AUTH-003).",
            "PRE-2. Offer_Status = 'OFFERED' and unexpired.",
        ],
        "postconditions": ["POST-1. Offer_Status = DECLINED, Application_Status = DECLINED with ApplicationStatusHistory; releases 1 quota slot."],
        "body": {"reason": ("Max 500 chars", "Decline reason.")},
        "req_example": {"reason": "Selected another specialization track."},
        "res_fields": {"offerId": "Declined offer ID."},
    },
    "FN-OFR-07": {
        "preconditions": ["PRE-1. Valid JWT, RECRUITER belonging to the organization (BR-AUTH-004)."],
        "postconditions": ["POST-1. Returns students with ACCEPTED offers for the organization."],
        "params": {"termId": ("> 0", "Filter by Ojt_Term_ID.")},
        "res_fields": {"fullName": "Student full name.", "postingTitle": "Confirmed role.", "placedAt": "Placement timestamp.", "offerId": "Accepted offer ID."},
        "res_example": [{"studentCode": "SE170001", "fullName": "Nguyen Van A", "postingTitle": ".NET Backend Intern", "placedAt": "2026-12-03T08:00:00Z", "offerId": 901}],
    },
    "FN-AI-01": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT who completed mandatory password change (if FEID).",
            "PRE-2. TermEnrollment in current term is ELIGIBLE or ACTIVE (BR-STU-ELG-001).",
            "PRE-3. Selected CV belongs to student and Deleted_At IS NULL.",
            "PRE-4. JobPosting.Posting_Status = 'PUBLISHED'.",
        ],
        "postconditions": [
            "POST-1. Persists AiAnalysis (CV_COACH, CV_ID = cvId, Job_Posting_ID = NULL, Review_Status = DRAFT) and AiAnalysisItem rows; cached in Redis.",
            "POST-2. No changes to Application, CV, or JobPosting (BR-AI-HUM-001).",
        ],
        "body": {
            "cvId": ("> 0; student's non-deleted CV", "CV ID to review."),
            "postingId": ("> 0; PUBLISHED posting", "Target posting ID."),
            "refresh": ("Default false", "true bypasses cache (consumes RATE_LIMIT_AI_PER_DAY)."),
        },
        "res_fields": {
            "score": "Match score 0-100 (AiAnalysis.Score_Value).", "summary": "Advisory summary (Summary_Text).",
            "evidences[]": "EVIDENCE_HIGHLIGHT rows: quote, page, startOffset, endOffset.",
            "missingSkills[]": "MISSING_SKILL rows.", "rewriteTips[]": "REWRITE_TIP rows (STAR suggestions).",
            "modelVersion / promptVersion": "Traceability versions.", "reviewStatus": "Always DRAFT; advisory only.", "fromCache": "true if served from Redis.",
        },
        "res_example": {
            "analysisId": 9021, "cvId": 118, "postingId": 45, "score": 72.5,
            "summary": "CV covers core Java requirements; lacks Docker evidence.",
            "evidences": [{"itemOrder": 1, "quote": "Built REST APIs using Spring Boot", "page": 1, "startOffset": 312, "endOffset": 349}],
            "missingSkills": [{"skillName": "Docker"}],
            "rewriteTips": [{"itemOrder": 1, "text": "Add quantitative metrics for capstone project outcomes."}],
            "modelVersion": "gemini-3.8-flash", "promptVersion": "cv-coach-v1", "reviewStatus": "DRAFT", "fromCache": False,
        },
        "db": [
            "SELECT CV, JobPosting, JobPosting_Skill",
            "SELECT CV_Skill (CV_ID, Skill_ID) -- fallback SQL diff",
            "INSERT AiAnalysis, AiAnalysisItem",
        ],
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE; display SQL-computed missing required skills (JobPosting_Skill minus CV_Skill) and allow manual application submission.",
    },
    "FN-AI-02": {
        "preconditions": [
            "PRE-1. Authenticated RECRUITER, active member of an APPROVED organization owning the posting.",
            "PRE-2. Application exists under the caller's organization posting.",
        ],
        "postconditions": [
            "POST-1. Persists AiAnalysis (EVIDENCE_MATCH, Application_ID, Review_Status = DRAFT) and AiAnalysisItem rows; cached in Redis.",
            "POST-2. Application_Status remains unchanged (BR-AI-HUM-001, BR-REC-SCR-001).",
        ],
        "body": {"applicationId": ("> 0; belongs to caller organization", "Application ID."), "refresh": ("Default false", "true bypasses cache.")},
        "res_fields": {"score": "Advisory score 0-100.", "evidences[]": "quote, page, startOffset, endOffset for PDF highlight.", "missingSkills[]": "Unmatched required skills.", "fromCache": "true if served from Redis."},
        "res_example": {
            "analysisId": 9044, "applicationId": 3307, "score": 81.0,
            "summary": "Candidate demonstrates Spring Boot experience aligned with Backend Intern.",
            "evidences": [{"itemOrder": 1, "quote": "Deployed Spring Boot services on Docker", "page": 2, "startOffset": 120, "endOffset": 163}],
            "missingSkills": [{"skillName": "Kafka"}],
            "modelVersion": "gemini-3.8-flash", "promptVersion": "matching-v1", "reviewStatus": "DRAFT", "fromCache": False,
        },
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE; recruiters inspect the original CV and screen manually via FN-APP-06/FN-APP-07.",
    },
    "FN-AI-03": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT owning the interview's application.",
            "PRE-2. Interview_Status is PROPOSED or CONFIRMED.",
            "PRE-3. Remaining lead time >= RESCHEDULE_MIN_HOURS_BEFORE and reschedules < MAX_RESCHEDULE_PER_APPLICATION.",
        ],
        "postconditions": [
            "POST-1. Persists AiAnalysis (RESCHEDULE_SUGGEST, Application_ID, Review_Status = DRAFT) and SUGGESTED_SLOT items.",
            "POST-2. Interview remains unchanged until student explicitly submits reschedule (BR-AI-HUM-001).",
        ],
        "body": {
            "interviewId": ("> 0; student's interview", "Target interview ID."),
            "availabilityText": ("1-500 chars", "Free-form natural language description of busy/free windows."),
        },
        "req_example": {"interviewId": 712, "availabilityText": "Next Wednesday afternoon I have an exam; Thursday morning and all day Friday are free."},
        "res_fields": {"suggestions[]": "Up to NL_RESCHEDULE_TOP_K slots: itemOrder, startsAt, endsAt, reason.", "topK": "Applied NL_RESCHEDULE_TOP_K."},
        "res_example": {
            "analysisId": 9102, "interviewId": 712,
            "suggestions": [
                {"itemOrder": 1, "startsAt": "2026-12-10T09:00:00+07:00", "endsAt": "2026-12-10T10:00:00+07:00", "reason": "Thursday morning matches stated availability."},
                {"itemOrder": 2, "startsAt": "2026-12-11T14:00:00+07:00", "endsAt": "2026-12-11T15:00:00+07:00", "reason": "Friday afternoon is free."},
            ],
            "topK": 3, "modelVersion": "gemini-3.8-flash", "promptVersion": "nl-reschedule-v1", "reviewStatus": "DRAFT",
        },
        "db": [
            "SELECT Interview WHERE Interview_ID = @interviewId",
            "SELECT Interview_OrganizationMember JOIN Interview (Starts_At, Ends_At, Interview_Status) -- panel busy slots",
            "INSERT AiAnalysis, AiAnalysisItem",
        ],
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE with Backend-computed conflict-free slots for manual selection via FN-INT-04.",
    },
    "FN-AI-04": {
        "preconditions": ["PRE-1. Authenticated STUDENT with StudentProfile."],
        "postconditions": ["POST-1. Creates a new open ChatSession (Is_Closed = 0) with 0 messages."],
    },
    "FN-AI-05": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT owning the chat session.",
            "PRE-2. ChatSession.Is_Closed = 0.",
        ],
        "postconditions": [
            "POST-1. Persists STUDENT ChatMessage and BOT ChatMessage with ChatMessage_KnowledgeDocument citations when not escalated.",
            "POST-2. When escalated: sets Is_Escalated = 1, Handling_Status = PENDING, Escalated_At for OJT Office queue (FN-ADM-24).",
        ],
        "params": {"sessionId": ("> 0", "Chat session ID.")},
        "body": {"message": ("1-1000 chars, non-whitespace", "Student question text.")},
        "req_example": {"message": "What minimum credit percentage is required to register for OJT this term?"},
        "res_fields": {
            "questionMessageId / answerMessageId": "ChatMessage_IDs for question and reply.",
            "answer": "BOT Message_Text.", "citations[]": "Source attributions: citationOrder, knowledgeDocumentId, documentTitle, sourceName, relevanceScore.",
            "isEscalated": "true when escalated to OJT Office.", "handlingStatus": "PENDING when escalated, else null.",
        },
        "res_example": {
            "questionMessageId": 80011, "answerMessageId": 80012,
            "answer": "Students must accumulate at least 90% of specialized curriculum credits (see cited regulation).",
            "citations": [{"citationOrder": 1, "knowledgeDocumentId": 12, "documentTitle": "OJT Policy Fall 2026", "sourceName": "Academic Affairs", "relevanceScore": 0.8123}],
            "isEscalated": False, "handlingStatus": None, "fromCache": False,
        },
        "db": [
            "INSERT ChatMessage (STUDENT), ChatMessage (BOT), ChatMessage_KnowledgeDocument",
            "UPDATE ChatMessage SET Is_Escalated = 1, Handling_Status = 'PENDING', Escalated_At = SYSDATETIME() -- on escalation",
        ],
        "ai_fallback": "Question is saved; return ERR_AI_SERVICE_FALLBACK_ACTIVE prompting the student to check static FAQs or contact the OJT Office.",
    },
    "FN-AI-06": {
        "preconditions": ["PRE-1. Authenticated STUDENT owning the chat session."],
        "postconditions": ["POST-1. Read-only; returns paginated conversation turns and citations."],
        "params": {
            "sessionId": ("> 0", "Chat session ID."),
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1-100, default 50", "Messages per page."),
        },
        "res_fields": {
            "items[].senderRole": "STUDENT, BOT, or ADMIN.", "items[].citations[]": "Source citations for BOT replies.",
            "items[].feedbackRating": "HELPFUL, NOT_CORRECT, or null.", "items[].isEscalated / handlingStatus": "Escalation status (PENDING, ANSWERED, CLOSED).",
        },
        "res_example": {
            "items": [
                {"messageId": 80011, "senderRole": "STUDENT", "messageText": "What credit percentage is required?", "sentAt": "2026-12-02T08:31:00+07:00", "citations": [], "feedbackRating": None, "isEscalated": False, "handlingStatus": None},
                {"messageId": 80012, "senderRole": "BOT", "messageText": "Minimum 90% of curriculum credits.", "sentAt": "2026-12-02T08:31:04+07:00", "citations": [{"citationOrder": 1, "knowledgeDocumentId": 12, "documentTitle": "OJT Policy Fall 2026", "sourceName": "Academic Affairs", "relevanceScore": 0.8123}], "feedbackRating": "HELPFUL", "isEscalated": False, "handlingStatus": None},
            ],
            "page": 1, "pageSize": 50, "totalItems": 2, "totalPages": 1,
        },
    },
    "FN-AI-07": {
        "preconditions": [
            "PRE-1. Authenticated STUDENT owning the session.",
            "PRE-2. Target message has Sender_Role IN ('BOT', 'ADMIN').",
        ],
        "postconditions": ["POST-1. ChatMessage.Feedback_Rating is set or cleared (NULL) idempotently."],
        "params": {"messageId": ("> 0", "Target message ID.")},
        "body": {"rating": ("HELPFUL | NOT_CORRECT | null", "Feedback rating or null to clear.")},
        "res_fields": {"feedbackRating": "Updated rating value."},
    },
    "FN-AI-08": {
        "preconditions": [
            "PRE-1. Authenticated RECRUITER belonging to the posting's organization.",
            "PRE-2. Application exists with a non-deleted CV.",
        ],
        "postconditions": ["POST-1. Persists AiAnalysis (INTERVIEW_GUIDE, Review_Status = DRAFT) and QUESTION items; Application/Interview unchanged."],
        "body": {"applicationId": ("> 0; belongs to caller organization", "Application ID."), "refresh": ("Default false", "true bypasses cache.")},
        "res_fields": {"questions[]": "QUESTION rows: itemOrder, question, page, startOffset, endOffset (nullable).", "reviewStatus": "Always DRAFT."},
        "res_example": {
            "analysisId": 9150, "applicationId": 3307,
            "questions": [{"itemOrder": 1, "question": "How did you optimize database queries in your warehouse project? Please share before/after metrics.", "page": 1, "startOffset": 410, "endOffset": 470}],
            "modelVersion": "gemini-3.8-flash", "promptVersion": "interview-questions-v1", "reviewStatus": "DRAFT", "fromCache": False,
        },
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE; recruiters author interview questions manually without blocking scheduling (FN-INT-01).",
    },
    "FN-AI-09": {
        "preconditions": [
            "PRE-1. Authenticated RECRUITER belonging to the interview's organization.",
            "PRE-2. Interview exists with Interview_Status <> 'CANCELLED'.",
        ],
        "postconditions": [
            "POST-1. Saves two DRAFT AiAnalysis records: INTERVIEW_GUIDE (RUBRIC_CRITERION rows) and FEEDBACK_EMAIL (Summary_Text draft).",
            "POST-2. No email or Notification is sent autonomously (BR-AI-HUM-001).",
        ],
        "body": {
            "interviewId": ("> 0; belongs to caller organization", "Interview ID."),
            "replyIntent": ("NEXT_STEP | NOT_SELECTED | REQUEST_MORE_INFO", "Recruiter-selected email intent."),
            "locale": ("vi | en, default vi", "Draft language."),
        },
        "res_fields": {
            "rubricAnalysisId / emailAnalysisId": "Created Ai_Analysis_IDs.",
            "rubric[]": "RUBRIC_CRITERION items: itemOrder, criterion, maxScore.",
            "emailSubject / emailBody": "Editable email draft awaiting human approval.", "reviewStatus": "Always DRAFT.",
        },
        "res_example": {
            "rubricAnalysisId": 9201, "emailAnalysisId": 9202,
            "rubric": [{"itemOrder": 1, "criterion": "Core Java & OOP Fundamentals", "maxScore": 10}],
            "emailSubject": "Internship Interview Outcome", "emailBody": "Dear Candidate, thank you for interviewing with us...",
            "reviewStatus": "DRAFT", "modelVersion": "gemini-3.8-flash", "promptVersion": "rubric-email-v1",
        },
        "db": [
            "SELECT Interview, Application, CV, JobPosting",
            "INSERT AiAnalysis, AiAnalysisItem",
            "REDIS INCR ratelimit:ai:{accountId}:{yyyyMMdd} (uncached fresh draft per request)",
        ],
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE; recruiters author rubric and feedback email manually. Never auto-send.",
    },
    "FN-AI-10": {
        "preconditions": [
            "PRE-1. Authenticated RECRUITER belonging to the posting's organization.",
            "PRE-2. JobPosting is not soft-deleted.",
        ],
        "postconditions": ["POST-1. Saves AiAnalysis (JD_REVIEW, Job_Posting_ID, Review_Status = DRAFT) and MISSING_SKILL/REWRITE_TIP items; posting unchanged."],
        "body": {"postingId": ("> 0; belongs to caller organization", "Job posting ID."), "refresh": ("Default false", "true bypasses cache.")},
        "res_fields": {"poolStats": "Aggregated student pool metrics without PII.", "scarceSkills[]": "MISSING_SKILL rows.", "rewriteTips[]": "REWRITE_TIP rows."},
        "res_example": {
            "analysisId": 9260, "postingId": 45, "score": 64.0,
            "summary": "Kubernetes requirement has low student supply; consider marking it preferred.",
            "poolStats": {"totalStudents": 420, "gpaQualifiedCount": 310, "skills": [{"skillName": "Java", "studentCount": 190}, {"skillName": "Kubernetes", "studentCount": 12}]},
            "scarceSkills": [{"skillName": "Kubernetes"}],
            "rewriteTips": [{"itemOrder": 1, "text": "Separate mandatory prerequisites from nice-to-have skills."}],
            "modelVersion": "gemini-3.8-flash", "promptVersion": "jd-review-v1", "reviewStatus": "DRAFT", "fromCache": False,
        },
        "db": [
            "SELECT JobPosting, JobPosting_Skill",
            "SELECT COUNT TermEnrollment (Enrollment_Status, Ojt_Term_ID) JOIN StudentProfile (Gpa_Value) -- aggregated pool",
            "SELECT COUNT CV_Skill (Skill_ID) JOIN CV (Deleted_At) JOIN TermEnrollment -- skill supply",
            "INSERT AiAnalysis, AiAnalysisItem",
        ],
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE alongside SQL-computed pool statistics; organization may still publish normally.",
    },
    "FN-AI-11": {
        "preconditions": [
            "PRE-1. Authenticated RECRUITER belonging to the posting's organization.",
            "PRE-2. Application CV or profile contains a student-provided public GitHub repository URL (BR-AI-GIT-001).",
        ],
        "postconditions": ["POST-1. Saves AiAnalysis (GITHUB_VERIFY, Application_ID, Review_Status = DRAFT) with EVIDENCE_HIGHLIGHT items; application unchanged."],
        "body": {"applicationId": ("> 0; belongs to caller organization", "Application ID.")},
        "res_fields": {"findings[]": "EVIDENCE_HIGHLIGHT rows."},
        "res_example": {"analysisId": 9300, "applicationId": 3307, "findings": [{"itemOrder": 1, "text": "Spring Boot: verified in public repo demo-shop."}], "reviewStatus": "DRAFT"},
        "ai_fallback": "Return ERR_AI_SERVICE_FALLBACK_ACTIVE; recruiters inspect public GitHub repositories manually.",
    },
    "FN-NOTI-01": {
        "preconditions": ["PRE-1. Valid JWT (STUDENT, RECRUITER, or ADMIN) (BR-AUTH-002)."],
        "postconditions": ["POST-1. Returns Notification rows scoped to caller's Account_ID."],
        "params": {
            "unreadOnly": ("true | false", "Filter unread notifications only."),
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
        },
        "res_fields": {
            "unreadCount": "Total unread notifications.", "items": "Notification items.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "unreadCount": 2,
            "items": [{"notificationId": 1201, "notificationType": "INTERVIEW_PROPOSED", "titleText": "New Interview Proposal", "bodyText": "FPT Software HCM proposed slot 09:00 on Dec 08", "readAt": None, "createdAt": "2026-12-02T10:00:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-NOTI-02": {
        "preconditions": ["PRE-1. Valid JWT (BR-AUTH-002)."],
        "postconditions": ["POST-1. Notification.Read_At is set to SYSDATETIME() (idempotent if already read)."],
        "res_fields": {"notificationId": "Notification ID.", "readAt": "Read timestamp."},
    },
    "FN-NOTI-03": {
        "preconditions": ["PRE-1. Client passes valid access JWT via access_token query param or Authorization header on SignalR handshake (BR-AUTH-002)."],
        "postconditions": ["POST-1. Connection joins group user:{accountId} and receives ReceiveNotification pushes from NotificationDispatchJob."],
        "params": {"access_token": ("Valid access JWT", "WebSocket authentication token.")},
        "res_fields": {"notificationId": "Notification ID.", "titleText": "Notification title.", "notificationType": "Notification type."},
        "res_example": {"event": "ReceiveNotification", "payload": {"notificationId": 1201, "titleText": "New Interview Proposal", "notificationType": "INTERVIEW_PROPOSED"}},
    },
    "FN-ADM-01": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("PENDING | APPROVED | REJECTED | SUSPENDED", "Filter by Organization.Approval_Status."),
            "keyword": ("Max 100 chars", "Search by Organization_Name or Industry_Field."),
        },
        "res_fields": {
            "items[].approvalStatus": "PENDING, APPROVED, REJECTED, or SUSPENDED.",
            "items[].ownerEmail": "Email of OWNER OrganizationMember.", "items[].activeMemberCount": "Active members count.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"organizationId": 14, "organizationName": "ABC Tech Co., Ltd.", "industryField": "Software Engineering", "approvalStatus": "PENDING", "ownerEmail": "hr@abc-tech.vn", "activeMemberCount": 1, "createdAt": "2026-12-01T08:00:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-02": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Organization exists and Deleted_At IS NULL.",
        ],
        "postconditions": [
            "POST-1. Updates Organization.Approval_Status, Approved_By_Account_ID, Approved_At, and Rejection_Reason (BR-ADM-ORG-001, BR-ADM-ORG-002).",
            "POST-2. On APPROVED: transitions linked PENDING/LOCKED recruiter Account to ACTIVE.",
            "POST-3. On REJECTED/SUSPENDED: closes PENDING_APPROVAL/PUBLISHED postings, locks linked Account, revokes Redis sessions, and sends email via IEmailSender.",
        ],
        "params": {"organizationId": ("> 0", "Target Organization.Organization_ID.")},
        "body": {
            "status": ("APPROVED | REJECTED | SUSPENDED", "Target approval status."),
            "reason": ("Required (1..500 chars) when REJECTED or SUSPENDED", "Organization.Rejection_Reason."),
        },
        "res_fields": {"approvalStatus": "Updated approval status.", "closedPostingCount": "Count of postings auto-closed upon rejection/suspension."},
    },
    "FN-ADM-03": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("DRAFT | PENDING_APPROVAL | PUBLISHED | CLOSED; default PENDING_APPROVAL", "Filter by Posting_Status."),
            "organizationId": ("> 0", "Filter by Organization_ID."), "termId": ("> 0", "Filter by Ojt_Term_ID."),
            "keyword": ("Max 100 chars", "Search by Posting_Title or Organization_Name."),
        },
        "res_fields": {
            "requiresAdminApproval": "Current SystemConfig POSTING_REQUIRES_ADMIN_APPROVAL value.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "requiresAdminApproval": True,
            "items": [{"postingId": 305, "postingTitle": ".NET Backend Intern", "organizationId": 14, "organizationName": "ABC Tech Co., Ltd.", "organizationApprovalStatus": "APPROVED", "ojtTermId": 3, "quotaCount": 5, "deadlineAt": "2026-12-20T23:59:59Z", "postingStatus": "PENDING_APPROVAL", "updatedAt": "2026-12-02T08:10:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-04": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. JobPosting exists (Deleted_At IS NULL) in PENDING_APPROVAL status (BR-ADM-POS-001).",
        ],
        "postconditions": [
            "POST-1. On APPROVE: Posting_Status = PUBLISHED, Published_At = SYSDATETIME().",
            "POST-2. On REJECT: Posting_Status = DRAFT so recruiter can revise and resubmit.",
        ],
        "params": {"postingId": ("> 0", "JobPosting.Job_Posting_ID.")},
        "body": {
            "decision": ("APPROVE | REJECT", "Admin moderation decision."),
            "reason": ("Required (1..500 chars) when REJECT", "Rejection feedback."),
        },
        "res_fields": {"postingStatus": "PUBLISHED if approved, DRAFT if rejected."},
    },
    "FN-ADM-05": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; never exposes Account.Password_Hash."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "role": ("STUDENT | RECRUITER | ADMIN", "Filter by Account_Role."),
            "status": ("PENDING | ACTIVE | LOCKED", "Filter by Account_Status."),
            "loginProvider": ("GOOGLE | FEID", "Filter by Login_Provider."),
            "keyword": ("Max 100 chars", "Search by Email, Display_Name, Feid_Username, or Student_Code."),
        },
        "res_fields": {
            "items[].loginProvider": "GOOGLE or FEID.", "items[].lockReason": "Account.Lock_Reason when manually locked.",
            "items[].lockoutEndsAt": "Temporary FEID lockout timestamp.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"accountId": 105, "email": "anvnse180001@fpt.edu.vn", "displayName": "Nguyen Van An", "loginProvider": "FEID", "feidUsername": "SE180001", "role": "STUDENT", "status": "ACTIVE", "lockReason": None, "isPasswordChangeRequired": True, "failedLoginCount": 0, "lockoutEndsAt": None, "studentCode": "SE180001", "organizationId": None, "lastLoginAt": "2026-12-02T08:15:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-06": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target Account exists and Deleted_At IS NULL.",
        ],
        "postconditions": [
            "POST-1. Updates Account_Status, Account_Role, and Lock_Reason (BR-ADM-USR-001, BR-ADM-USR-002).",
            "POST-2. On LOCKED or role change: purges all auth:refresh:{accountId}:* keys from Redis immediately.",
        ],
        "params": {"accountId": ("> 0", "Target Account.Account_ID.")},
        "body": {
            "status": ("ACTIVE | LOCKED", "Target status."),
            "role": ("STUDENT | RECRUITER | ADMIN", "New role (cannot change FEID away from STUDENT)."),
            "lockReason": ("Required (1..300 chars) when status = LOCKED", "Account.Lock_Reason."),
        },
        "req_example": {"status": "LOCKED", "lockReason": "Violated job posting compliance policy"},
        "res_example": {"accountId": 88, "email": "recruiter@abc.vn", "role": "RECRUITER", "status": "LOCKED", "lockReason": "Violated job posting compliance policy", "updatedAt": "2026-12-02T10:00:00Z"},
        "db": [
            "SELECT COUNT(Account) WHERE Account_Role = 'ADMIN' AND Account_Status = 'ACTIVE' AND Deleted_At IS NULL",
            "UPDATE Account SET Account_Status, Account_Role, Lock_Reason, Updated_At",
            "Redis DEL auth:refresh:{accountId}:* (when LOCKED or role changed)",
        ],
    },
    "FN-ADM-07": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target Account exists (Deleted_At IS NULL) with Login_Provider = 'FEID' and Account_Role = 'STUDENT'.",
        ],
        "postconditions": [
            "POST-1. Password_Hash set to new BCrypt hash, Is_Password_Change_Required = 1, Failed_Login_Count = 0, Lockout_Ends_At = NULL (BR-AUTH-014).",
            "POST-2. All Redis keys auth:refresh:{accountId}:* deleted.",
            "POST-3. New random password emailed via Gmail SMTP (IEmailSender) and Notification logged; plaintext password never stored or returned (BR-AUTH-011).",
        ],
        "params": {"accountId": ("> 0", "Student FEID Account.Account_ID.")},
        "res_fields": {"sentToEmail": "University email receiving the reset password.", "isPasswordChangeRequired": "Always true.", "resetAt": "Reset timestamp."},
    },
    "FN-ADM-08": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE account (STUDENT, RECRUITER, or ADMIN) (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "catalogType": ("majors | skills", "Catalog type."),
            "includeInactive": ("Default false; ADMIN only for true", "Include deactivated rows (Is_Active = 0)."),
            "category": ("Max 30 chars (skills only)", "Filter by Skill_Category."),
            "keyword": ("Max 100 chars", "Search by code or name."),
        },
        "res_fields": {
            "catalogType": "majors or skills.", "items[].itemId": "Major_ID or Skill_ID.",
            "items[].code": "Major_Code (null for skills).", "items[].name": "Major_Name or Skill_Name.",
            "items[].category": "Skill_Category (null for majors).", "items[].isActive": "Active flag.",
        },
    },
    "FN-ADM-09": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Inserts a new Major or Skill row with Is_Active = 1 (BR-ADM-CAT-001)."],
        "params": {"catalogType": ("majors | skills", "Catalog type.")},
        "body": {
            "code": ("Required (2..20 uppercase chars) for majors", "Major.Major_Code."),
            "name": ("2..150 chars (majors) or 1..100 chars (skills)", "Major_Name or Skill_Name."),
            "category": ("Max 30 chars (skills only)", "Skill.Skill_Category."),
            "isActive": ("Default true", "Active flag."),
        },
        "req_example": {"code": "SE", "name": "Software Engineering", "isActive": True},
        "res_fields": {"catalogType": "majors or skills.", "itemId": "Created ID.", "name": "Item name."},
        "res_example": {"catalogType": "majors", "itemId": 1, "code": "SE", "name": "Software Engineering", "category": None, "isActive": True},
    },
    "FN-ADM-10": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target catalog item exists.",
        ],
        "postconditions": ["POST-1. Updates Major or Skill without breaking historical FK references (BR-ADM-CAT-001)."],
        "params": {"catalogType": ("majors | skills", "Catalog type."), "itemId": ("> 0", "Major_ID or Skill_ID.")},
        "body": {
            "code": ("2..20 chars (majors only)", "Updated Major_Code."),
            "name": ("2..150 chars (majors) or 1..100 chars (skills)", "Updated name."),
            "category": ("Max 30 chars (skills only)", "Updated Skill_Category."),
            "isActive": ("true | false", "Active status (false soft-deactivates)."),
        },
        "req_example": {"name": "Software Engineering (SE)", "code": "SE", "isActive": True},
        "res_fields": {"catalogType": "majors or skills.", "itemId": "Item ID.", "name": "Updated name."},
        "res_example": {"catalogType": "majors", "itemId": 1, "code": "SE", "name": "Software Engineering (SE)", "category": None, "isActive": True},
    },
    "FN-ADM-11": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "isCurrent": ("true | false", "Filter by OjtTerm.Is_Current."),
        },
        "res_fields": {
            "items[].startsAt / endsAt": "Term date range.", "items[].milestones[]": "TermMilestone list.",
            "items[].settings[]": "TermSetting list.", "page": "Current page.", "pageSize": "Page size.",
            "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{
                "termId": 3, "termCode": "SP2027", "termName": "Spring 2027",
                "startsAt": "2027-01-04T00:00:00Z", "endsAt": "2027-04-18T23:59:59Z", "isCurrent": True,
                "milestones": [{"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-23T23:59:59Z", "descriptionText": "Open general OJT registration"}],
                "settings": [{"settingCode": "MAX_CONCURRENT_APPLICATIONS", "settingValue": "1", "valueType": "INT"}],
            }],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-12": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": [
            "POST-1. Atomically creates OjtTerm, TermMilestone rows, and default TermSetting rows (BR-ADM-TRM-001, BR-ADM-TRM-002, BR-ADM-CFG-001).",
            "POST-2. Enforces at most one current term via UQ_OjtTerm_Current.",
        ],
        "body": {
            "termCode": ("2..20 unique chars", "OjtTerm.Term_Code."), "termName": ("2..100 chars", "Display name."),
            "startsAt": ("Valid timestamp", "Term start date."), "endsAt": ("Ends_At > Starts_At", "Term end date."),
            "isCurrent": ("Default false", "Mark as current term."),
            "milestones": ("List of {milestoneType, startsAt, endsAt?, descriptionText}", "Term milestones."),
            "settings": ("Optional; defaults seeded from APPX_A", "Initial TermSetting overrides."),
        },
        "req_example": {
            "termCode": "SP2027", "termName": "Spring 2027", "startsAt": "2027-01-04T00:00:00Z",
            "endsAt": "2027-04-18T23:59:59Z", "isCurrent": False,
            "milestones": [{"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-23T23:59:59Z", "descriptionText": "Open registration"}],
        },
        "res_fields": {"termId": "Created OjtTerm.Ojt_Term_ID."},
    },
    "FN-ADM-13": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target OjtTerm exists.",
        ],
        "postconditions": [
            "POST-1. Updates OjtTerm and TermMilestone rows consistently (BR-ADM-TRM-001, BR-ADM-TRM-002).",
            "POST-2. Purges Redis ai:chat:* keys so RAG chatbot reads updated milestones.",
        ],
        "body": {
            "termName": ("2..100 chars", "Display name."), "startsAt": ("Valid timestamp", "Start date."),
            "endsAt": ("Ends_At > Starts_At", "End date."), "isCurrent": ("true | false", "Current term flag."),
            "milestones": ("List of {milestoneType, startsAt, endsAt, descriptionText}", "Synchronized milestones."),
        },
        "req_example": {
            "termName": "Spring 2027 (Updated)", "startsAt": "2027-01-04T00:00:00Z",
            "endsAt": "2027-04-18T23:59:59Z", "isCurrent": True,
            "milestones": [{"milestoneType": "REGISTRATION_OPEN", "startsAt": "2026-11-20T00:00:00Z", "endsAt": "2026-11-25T23:59:59Z", "descriptionText": "Extended registration window"}],
        },
        "res_fields": {"milestoneCount": "Total milestones on the term."},
    },
    "FN-ADM-14": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target OjtTerm exists.",
        ],
        "postconditions": [
            "POST-1. TermSetting rows validated against Value_Type and updated (BR-ADM-CFG-001).",
            "POST-2. Prior applications, interviews, and offers retain their creation-time snapshots (BR-ADM-CFG-002).",
        ],
        "body": {"settings": (">= 1 item {settingCode, settingValue, descriptionText}", "TermSetting items to update.")},
        "req_example": {
            "settings": [
                {"settingCode": "MAX_CONCURRENT_APPLICATIONS", "settingValue": "1", "descriptionText": "Max concurrent applications"},
                {"settingCode": "OFFER_DEFAULT_TTL_HOURS", "settingValue": "72", "descriptionText": "Default offer TTL (hours)"},
                {"settingCode": "REMINDER_FIRST_HOURS", "settingValue": "24", "descriptionText": "First reminder lead time (hours)"},
            ]
        },
        "res_fields": {"updatedSettings[]": "Saved TermSetting rows (settingCode, settingValue, valueType)."},
    },
    "FN-ADM-15": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {"keyword": ("Max 60 chars", "Search by Config_Code or Description_Text.")},
        "res_fields": {"items[].valueType": "INT, DECIMAL, TEXT, or BOOL.", "items[].updatedByDisplayName": "Display_Name of last updating Admin."},
        "res_example": {
            "items": [{"configCode": "POSTING_REQUIRES_ADMIN_APPROVAL", "configValue": "true", "valueType": "BOOL", "descriptionText": "Require Admin approval before postings become PUBLISHED", "updatedByDisplayName": "Nguyễn Văn Minh Tâm", "updatedAt": "2026-12-02T08:00:00Z"}]
        },
    },
    "FN-ADM-16": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target configCode exists in SystemConfig.",
        ],
        "postconditions": [
            "POST-1. Updates SystemConfig.Config_Value and Updated_By_Account_ID (BR-ADM-CFG-001).",
            "POST-2. Applies solely to new transactions created after update (BR-ADM-CFG-002).",
        ],
        "params": {"configCode": ("1..60 chars, existing SystemConfig.Config_Code", "Global config key.")},
        "body": {
            "configValue": ("1..200 chars matching Value_Type", "New value."),
            "descriptionText": ("Max 300 chars", "Optional updated description."),
        },
        "req_example": {"configValue": "15", "descriptionText": "Temporary FEID lockout duration after 5 failed attempts (minutes)"},
        "res_fields": {"configValue": "Updated SystemConfig.Config_Value."},
    },
    "FN-ADM-17": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target OjtTerm exists; Major catalog contains referenced major codes.",
            "PRE-3. Gmail SMTP (IEmailSender) and IFapGateway are available.",
        ],
        "postconditions": [
            "POST-1. Creates/updates TermEnrollment (Eligibility_Synced_At, Eligibility_Note) and StudentProfile rows from FAP data (BR-ADM-ELG-001, BR-SYS-FAP-001, BR-POL-ELG-001).",
            "POST-2. Issues FEID Account (Feid_Username = Student_Code, BCrypt hash, Is_Password_Change_Required = 1) for new ELIGIBLE students; emails initial password via Gmail SMTP without returning it in API responses (BR-AUTH-009..011).",
            "POST-3. Students transitioning to INELIGIBLE have active Applications cancelled (ApplicationStatusHistory recorded) (BR-STU-ELG-001).",
        ],
        "body": {
            "file": (".xlsx or .csv exported from FAP (required if source = FILE)", "Roster columns: Student_Code, Full_Name, Email, Major_Code, Eligibility_Status, Eligibility_Note, Has_Attended_Orientation."),
            "source": ("FILE | FAP_GATEWAY, default FILE", "Import source."),
            "issueFeidAccounts": ("Default true", "Auto-provision FEID accounts for new ELIGIBLE students."),
        },
        "res_fields": {
            "importedCount": "Created/updated TermEnrollment count.",
            "issuedFeidCount": "Newly issued FEID accounts emailed to students.",
            "ineligibleCount": "Students marked INELIGIBLE.",
            "skippedCount": "Skipped rows due to conflicts or format issues.",
            "skippedItems[]": "Skipped row details: rowNumber, studentCode, reason (no passwords).",
        },
        "res_example": {
            "termId": 3, "importedCount": 120, "issuedFeidCount": 115, "ineligibleCount": 3, "skippedCount": 2,
            "skippedItems": [{"rowNumber": 44, "studentCode": "SE180099", "reason": "Email already linked to another account"}],
        },
        "db": [
            "MERGE StudentProfile, TermEnrollment (Enrollment_Status, Eligibility_Synced_At, Eligibility_Note)",
            "INSERT Account (Login_Provider = 'FEID', Feid_Username, Password_Hash, Is_Password_Change_Required = 1)",
            "UPDATE Application SET Application_Status = 'CANCELLED'; INSERT ApplicationStatusHistory (when transitioned to INELIGIBLE)",
        ],
    },
    "FN-ADM-18": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target OjtTerm exists.",
        ],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "status": ("ELIGIBLE | ACTIVE | PLACED | AWAITING_ASSIGNMENT | INELIGIBLE", "Filter by Enrollment_Status."),
            "majorId": ("> 0", "Filter by StudentProfile.Major_ID."),
            "keyword": ("Max 100 chars", "Search by Student_Code, Full_Name, or Email."),
        },
        "res_fields": {
            "items[].placedOrganizationName": "Confirmed organization name (if PLACED).",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"termEnrollmentId": 401, "studentProfileId": 901, "studentCode": "SE180001", "fullName": "Nguyen Van An", "email": "anvnse180001@fpt.edu.vn", "majorCode": "SE", "enrollmentStatus": "ELIGIBLE", "hasAttendedOrientation": True, "eligibilityNote": None, "eligibilitySyncedAt": "2026-12-01T09:00:00Z", "placedOrganizationName": None, "placedAt": None}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-19": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; aggregates all metrics dynamically from live tables (BR-ADM-REP-001)."],
        "params": {"termId": ("> 0; defaults to Is_Current = 1 term", "Target OjtTerm.Ojt_Term_ID.")},
        "res_fields": {
            "termId / termCode": "Evaluated OJT term.",
            "enrollments": "Student counts by Enrollment_Status and placement rate.",
            "postings": "PUBLISHED postings, total Quota_Count, active reserved offers, and remaining quota.",
            "applications": "Application counts grouped by Application_Status.",
        },
    },
    "FN-ADM-20": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; AI summary is advisory only (BR-AI-HUM-001)."],
        "params": {
            "termId": ("> 0; defaults to current term", "OjtTerm.Ojt_Term_ID."),
            "majorId": ("> 0", "Optional Major_ID filter."),
            "includeAiSummary": ("Default true", "Whether to invoke AI-Service for narrative synthesis."),
        },
        "res_fields": {
            "minSampleSize": "Applied SKILL_GAP_MIN_SAMPLE_SIZE threshold.",
            "skills[]": "Skills list: skillId, skillName, skillCategory, demandPostingsCount, supplyStudentsCount, gapCount.",
            "aiSummary": "AI advisory narrative (null on fallback).",
            "fallbackActive": "true if AI-Service was unavailable and SQL figures only are returned.",
        },
        "res_example": {
            "termId": 3, "minSampleSize": 5,
            "skills": [{"skillId": 12, "skillName": "Docker", "skillCategory": "TOOL", "demandPostingsCount": 24, "supplyStudentsCount": 9, "gapCount": 15}],
            "aiSummary": "Docker and Kubernetes show the highest supply-demand gap in SP2027 (advisory only).",
            "fallbackActive": False,
        },
        "ai_fallback": "On AI-Service failure or timeout beyond AI_CALL_TIMEOUT_SECONDS, return complete SQL-computed skill-gap figures from JobPosting_Skill and CV_Skill with aiSummary = null and fallbackActive = true (BR-AI-FLB-001).",
    },
    "FN-ADM-21": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "documentType": ("REGULATION | FAQ | ANNOUNCEMENT | ORGANIZATION", "Filter by Document_Type."),
            "isActive": ("true | false", "Filter by Is_Active."),
            "applicableTermCode": ("Max 20 chars", "Filter by Applicable_Term_Code."),
            "keyword": ("Max 100 chars", "Search by Document_Title or Source_Name."),
        },
        "res_fields": {
            "items[].documentType": "REGULATION, FAQ, ANNOUNCEMENT, or ORGANIZATION.",
            "items[].effectiveFromAt / effectiveToAt": "Validity window.",
            "items[].confidenceLevel": "HIGH, MEDIUM, or LOW.",
            "items[].isIndexed": "true when Vector_Point_ID is non-NULL.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"documentId": 12, "documentTitle": "OJT Policy Spring 2027", "sourceName": "FPTU HCMC Academic Affairs", "documentType": "REGULATION", "applicableTermCode": "SP2027", "effectiveFromAt": "2026-11-01T00:00:00Z", "effectiveToAt": None, "confidenceLevel": "HIGH", "isIndexed": True, "isActive": True}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-22": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Cloudinary (IFileStorage) and AI-Service / Qdrant are available.",
        ],
        "postconditions": [
            "POST-1. Creates KnowledgeDocument with Storage_Path, Vector_Point_ID, and Is_Active = 1 (BR-AI-RAG-001).",
            "POST-2. Purges Redis ai:chat:* cache so chatbot uses updated knowledge.",
        ],
        "body": {
            "file": ("PDF, DOCX, TXT, or MD (max 20 MB)", "Source knowledge document file."),
            "documentTitle": ("2..300 chars", "Citation display title."),
            "sourceName": ("2..200 chars", "Issuing authority (e.g., Academic Affairs, OJT Office)."),
            "documentType": ("REGULATION | FAQ | ANNOUNCEMENT | ORGANIZATION", "Document category."),
            "applicableTermCode": ("Max 20 chars matching OjtTerm.Term_Code if scoped", "Applicable term code (null if global)."),
            "effectiveFromAt": ("Valid timestamp", "Effective start date."),
            "effectiveToAt": ("If set, > effectiveFromAt", "Effective end date."),
            "confidenceLevel": ("HIGH | MEDIUM | LOW, default MEDIUM", "Source reliability level."),
        },
        "req_example": {"documentTitle": "OJT Handbook Spring 2027", "sourceName": "OJT Office", "documentType": "REGULATION", "applicableTermCode": "SP2027", "effectiveFromAt": "2026-11-01T00:00:00Z", "confidenceLevel": "HIGH"},
        "res_example": {"documentId": 15, "documentTitle": "OJT Handbook Spring 2027", "vectorPointId": "kb-doc-15", "isActive": True},
        "ai_fallback": "If AI-Service fails to index into Qdrant, persist KnowledgeDocument with Is_Active = 0 so unindexed documents are excluded from RAG and return ERR_AI_UNAVAILABLE.",
    },
    "FN-ADM-23": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. KnowledgeDocument exists (Deleted_At IS NULL).",
        ],
        "postconditions": [
            "POST-1. Sets KnowledgeDocument.Is_Active = 0 while preserving ChatMessage_KnowledgeDocument audit history (BR-AI-RAG-001).",
            "POST-2. Removes document vectors from Qdrant and clears Redis ai:chat:* cache.",
        ],
        "res_fields": {"isActive": "Always false.", "vectorRemoved": "true if Qdrant synchronously removed vectors."},
        "ai_fallback": "If AI-Service/Qdrant times out, Is_Active = 0 in SQL already excludes the document from RAG while logging asynchronous vector cleanup.",
    },
    "FN-ADM-24": {
        "preconditions": ["PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002)."],
        "postconditions": ["POST-1. Read-only; no mutations."],
        "params": {
            "page": (">= 1, default 1", "Page number."), "pageSize": ("1..100, default 20", "Page size."),
            "handlingStatus": ("PENDING | ANSWERED | CLOSED; default PENDING", "Filter by ChatMessage.Handling_Status."),
            "termCode": ("Max 20 chars", "Filter by ChatSession.Context_Term_Code."),
        },
        "res_fields": {
            "items[].studentCode / studentName": "Student_Code and Full_Name.",
            "items[].handlingStatus": "PENDING, ANSWERED, or CLOSED.",
            "page": "Current page.", "pageSize": "Page size.", "totalItems": "Total records.", "totalPages": "Total pages.",
        },
        "res_example": {
            "items": [{"messageId": 80045, "sessionId": 5008, "studentCode": "SE180012", "studentName": "Tran Thi B", "contextTermCode": "SP2027", "questionText": "Can I switch host organizations after accepting an offer?", "handlingStatus": "PENDING", "escalatedAt": "2026-12-02T09:10:00Z"}],
            "page": 1, "pageSize": 20, "totalItems": 1, "totalPages": 1,
        },
    },
    "FN-ADM-25": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target message exists with Is_Escalated = 1.",
        ],
        "postconditions": [
            "POST-1. Inserts an ADMIN ChatMessage in the same ChatSession and updates the escalated question's Handling_Status to ANSWERED or CLOSED (BR-AI-RAG-002).",
            "POST-2. Dispatches an IN_APP Notification to the student.",
            "POST-3. If saveAsKnowledge = true: creates a draft KnowledgeDocument (Is_Active = 0 pending indexing via FN-ADM-22).",
        ],
        "params": {"messageId": ("> 0", "Escalated ChatMessage.Chat_Message_ID.")},
        "body": {
            "answerText": ("1..4000 chars", "Official OJT Office reply text."),
            "handlingStatus": ("ANSWERED | CLOSED, default ANSWERED", "Handling status post-reply."),
            "saveAsKnowledge": ("Default false", "Save Q&A pair as a new KnowledgeDocument."),
            "knowledgeTitle": ("Required (2..300 chars) when saveAsKnowledge = true", "Title of the new KnowledgeDocument."),
        },
        "req_example": {
            "answerText": "Students who have accepted an offer may not switch organizations unilaterally; submit a formal petition at the OJT Office for exceptional cases.",
            "handlingStatus": "ANSWERED", "saveAsKnowledge": True, "knowledgeTitle": "FAQ - Switching Companies After Offer Acceptance",
        },
        "res_fields": {
            "answerMessageId": "Created ADMIN ChatMessage_ID.", "escalatedMessageId": "Original escalated ChatMessage_ID.",
            "handlingStatus": "ANSWERED or CLOSED.", "createdKnowledgeDocumentId": "New Knowledge_Document_ID when saveAsKnowledge = true.",
        },
        "steps_en_override": [
            "1. Verify caller has ADMIN role and ACTIVE account status (BR-AUTH-002).",
            "2. Validate answerText (1..4000 chars) and handlingStatus IN ('ANSWERED', 'CLOSED'); if saveAsKnowledge = true, require knowledgeTitle.",
            "3. Load target ChatMessage and verify Is_Escalated = 1; if missing return ERR_NOT_FOUND.",
            "4. Insert new ChatMessage (Chat_Session_ID, Sender_Role = 'ADMIN', Message_Text = answerText, Handling_Status = NULL) (D8).",
            "5. Update escalated ChatMessage Handling_Status = handlingStatus and Escalation_Assigned_To_Account_ID = currentAdminId (BR-AI-RAG-002).",
            "6. Insert IN_APP Notification for the session's student.",
            "7. If saveAsKnowledge = true: insert KnowledgeDocument (Document_Type = 'FAQ', Source_Name = 'OJT Office (P. QHDN)', Confidence_Level = 'HIGH', Is_Active = 0) ready for indexing via FN-ADM-22.",
            "8. Return 201 with answerMessageId, escalatedMessageId, handlingStatus and createdKnowledgeDocumentId.",
        ],
    },
    "FN-ADM-26": {
        "preconditions": [
            "PRE-1. Valid Bearer JWT with ACTIVE Account_Role = 'ADMIN' (BR-AUTH-002).",
            "PRE-2. Target OjtTerm exists.",
        ],
        "postconditions": ["POST-1. Read-only on transactional tables; generates export file or pushes results to simulated FAP (BR-SYS-FAP-001, BR-ADM-REP-001)."],
        "body": {
            "mode": ("DOWNLOAD_FILE | PUSH_FAP, default DOWNLOAD_FILE", "Export as downloadable file or push via simulated FAP."),
            "format": ("XLSX | CSV, default XLSX", "Output file format."),
            "includeAwaitingAssignment": ("Default true", "Include AWAITING_ASSIGNMENT students for OJT Office follow-up."),
        },
        "res_fields": {
            "termId / termCode": "Exported OJT term.", "mode / format": "Applied mode and file format.",
            "totalRecords": "Total exported student records.", "placedCount": "PLACED students count.",
            "awaitingAssignmentCount": "AWAITING_ASSIGNMENT students count.", "fileName": "FAP-standard export filename.",
        },
    },
    "FN-SYS-01": {
        "preconditions": ["PRE-1. BackgroundService ExpirePostingsJob runs every JOB_EXPIRE_POSTINGS_INTERVAL_MINUTES (default 5 min)."],
        "postconditions": ["POST-1. Eligible PUBLISHED JobPostings past Deadline_At transition to CLOSED with Closed_At = SYSDATETIME() (BR-SYS-JOB-001, BR-REC-POS-004)."],
        "res_fields": {"closedPostingCount": "Number of postings auto-closed."},
    },
    "FN-SYS-02": {
        "preconditions": ["PRE-1. BackgroundService ExpireOffersJob runs every JOB_EXPIRE_OFFERS_INTERVAL_MINUTES (default 5 min)."],
        "postconditions": ["POST-1. Overdue OFFERED Offers and Applications transition to EXPIRED, recording ApplicationStatusHistory (Changed_By_Account_ID = NULL), releasing quota, and notifying both parties (BR-SYS-JOB-002)."],
        "res_fields": {"expiredOfferCount": "Number of expired offers revoked."},
    },
    "FN-SYS-03": {
        "preconditions": ["PRE-1. REMINDER_FIRST_HOURS (24) and REMINDER_SECOND_HOURS (1) are configured in TermSetting."],
        "postconditions": ["POST-1. Creates IN_APP and EMAIL Notifications with unique Deduplication_Key ensuring one-time delivery per milestone (BR-SYS-NOT-001..003)."],
        "res_fields": {"createdNotificationCount": "Count of newly queued reminder notifications."},
    },
    "FN-SYS-04": {
        "preconditions": ["PRE-1. NO_RESPONSE_ESCALATION_DAYS (default 7) is configured in TermSetting."],
        "postconditions": ["POST-1. Creates deduplicated escalation Notifications for the recruiter and student (BR-SYS-ESC-001)."],
        "res_fields": {"escalatedInterviewCount": "Count of overdue interviews escalated."},
    },
    "FN-SYS-05": {
        "preconditions": ["PRE-1. Gmail SMTP and SignalR hub are configured and reachable."],
        "postconditions": ["POST-1. Delivered notifications transition to SENT (Sent_At = SYSDATETIME()); transient failures increment Retry_Count up to NOTIFICATION_MAX_RETRY_COUNT before marking FAILED (BR-SYS-NOT-004)."],
        "res_fields": {"sentCount": "Successfully delivered notifications.", "failedCount": "Notifications marked FAILED."},
    },
}

# ------------------------------------------------------------------ Appendix A: Open Issues & Missing Artifacts
APPENDIX_A_OPEN_ISSUES = [
    ("OI-01 (C-03)", "Multiple concurrent applications policy: whether OJT Office allows multi-wish registration beyond MAX_CONCURRENT_APPLICATIONS = 1 (up to 3 via TermSetting).", "plan/8. Docs Generators/README.md §8; appendix_data_01.py C-03"),
    ("OI-02 (C-11)", "No-response escalation: confirm with OJT Office whether automated system reminders to host organizations after NO_RESPONSE_ESCALATION_DAYS = 7 days are accepted in place of manual student follow-up.", "plan/8. Docs Generators/README.md §8; appendix_data_01.py C-11"),
    ("OI-03 (C-12)", "Student Google Workspace domain: confirm whether student accounts use @fpt.edu.vn or @fe.edu.vn in ALLOWED_STUDENT_EMAIL_DOMAINS.", "plan/8. Docs Generators/README.md §8; appendix_data_01.py C-12"),
    ("OI-04", "Gemini runtime endpoint: confirm whether AI-Service invokes Google Gemini via Gemini Developer API or Google Cloud Vertex AI.", "plan/5. System Architecture/README.md §4; plan/8 §8"),
    ("OI-05", "Background job scheduler: confirm whether periodic jobs use pure ASP.NET Core HostedService or Hangfire.", "plan/6. Sourcecode Structure/README.md §9; plan/8 §8"),
    ("OI-06", "CV_COACH single-target constraint: CV_COACH requires both CV_ID and Job_Posting_ID, whereas CK_AiAnalysis_OneTarget permits exactly one non-NULL target FK on AiAnalysis (currently bound to CV_ID with postingId referenced in summary/metadata).", "plan/4. Data Modeling/2. Logical ERD/README.md §7; plan/8 §8"),
]

APPENDIX_A_MISSING_ARTIFACTS = [
    ("Section I.5.1", "Screen Flow Diagram", "Placeholder inserted; diagram to be added after React Frontend route implementation."),
    ("Section II.3.a", "Physical DDL Database Schema Diagram", "Logical ERD embedded as structural reference; physical DDL diagram to be generated directly from EF Core 8 migrations."),
    ("Section III.1–III.10", "UI Screen Mockups (SCR-01 through SCR-32)", "32 standardized italic placeholders inserted across Sections 3.1–3.10; to be replaced with implemented UI screenshots."),
]
