# OOPsVerse Architecture & Workflow Diagrams

## 1. Database Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    users ||--o| student_profiles : "has student profile"
    users ||--o| faculty_profiles : "has faculty profile"
    users ||--o| profile_images : "owns avatar"
    users ||--o{ email_verification_tokens : "issues"
    users ||--o{ password_reset_tokens : "issues"
    users ||--o{ audit_logs : "performs"
    users ||--o{ faculty_registration_requests : "submits / reviews"

    student_profiles ||--o| student_backgrounds : "owns private background"
    student_profiles ||--o{ topic_progress : "tracks"
    student_profiles ||--o{ topic_activity : "logs"
    student_profiles ||--o{ quiz_attempts : "submits"

    faculty_profiles ||--o{ faculty_student_assignments : "authorized for"
    student_profiles ||--o{ faculty_student_assignments : "assigned to"

    modules ||--o{ units : "contains"
    modules ||--o{ topics : "contains"
    units ||--o{ topics : "groups"

    topics ||--o{ topic_progress : "tracked in"
    topics ||--o{ topic_activity : "referenced by"
    topics ||--o{ questions : "assessed by"
    topics ||--o{ quiz_attempts : "tested in"

    questions ||--o{ question_options : "has choices"
    quiz_attempts ||--o{ quiz_answers : "contains"
    questions ||--o{ quiz_answers : "answered by"
```

### Key Relationships
- **1-to-1 Role Profiles:** Every row in `users` specializes cleanly into `student_profiles` or `faculty_profiles` (and optionally `admin` with no academic profile needed).
- **Scoped Faculty Authorization:** `faculty_student_assignments` binds each `faculty_profiles` row to a `department`, `academic_year`, `semester`, or specific `student_id` so faculty never see unauthorized cohorts.
- **Private Media Isolation:** `student_backgrounds` and `profile_images` store storage metadata (`storage_backend`, `storage_path`) rather than public URLs; Flask enforces ownership before streaming bytes.
- **Curriculum & Assessment Integrity:** `modules -> units -> topics` links to `topic_progress`, `topic_activity`, `questions -> question_options`, and `quiz_attempts -> quiz_answers` with cascading rules.

---

## 2. Application Architecture Diagram

```mermaid
flowchart TB
    Browser["Student / Faculty / Admin Browser (Bootstrap 5 + Chart.js)"]
    Flask["Flask App (Gunicorn WSGI on Render)"]
    Auth["Auth & RBAC Blueprint"]
    Learn["Learning & Quizzes Blueprints"]
    Portals["Student / Faculty / Admin Portals"]
    Compiler["Compiler Proxy (/compiler/run)"]
    StorageProxy["Private Storage Proxy (/storage/...)"]

    DB[("Supabase PostgreSQL")]
    SBStorage[("Supabase Private Storage Buckets")]
    Resend["Resend Email API"]
    JavaAPI["Remote Java Compiler API (OnlineCompiler.io / Judge0 / Piston)"]

    Browser -->|HTTPS + CSRF + Session Cookie| Flask
    Flask --> Auth
    Flask --> Learn
    Flask --> Portals
    Flask --> Compiler
    Flask --> StorageProxy

    Auth --> DB
    Auth --> Resend
    Learn --> DB
    Portals --> DB
    StorageProxy --> DB
    StorageProxy --> SBStorage
    Compiler --> JavaAPI
```

---

## 3. Student Authentication & Password Reset Workflow

```mermaid
sequenceDiagram
    actor Student
    participant App as OOPsVerse Flask
    participant DB as PostgreSQL
    participant Mail as Resend Email

    Student->>App: POST /auth/student/register (RegNo, Name, Email, Dept, Year, Sem)
    App->>DB: Check student_enrollments & duplicate users
    App->>DB: Create pending User + hashed EmailVerificationToken
    App->>Mail: Send single-use verification link
    Student->>App: GET /auth/verify-email/<token>
    App->>DB: Mark email_verified=true, issue single-use setup token
    Student->>App: POST /auth/create-password/<setup_token>
    App->>DB: Store Argon2id password_hash, status=active
    Student->>App: POST /auth/student/login (RegNo + Password)
    App-->>Student: Authenticated session cookie

    Note over Student,Mail: Forgot Password Flow (15-Min Single-Use)
    Student->>App: POST /auth/forgot-password (Email)
    App-->>Student: Generic non-enumerating confirmation
    App->>Mail: Send 15-min single-use reset link (never existing password)
    Student->>App: POST /auth/reset-password/<token>
    App->>DB: Update password_hash & increment session_version (logs out old sessions)
```

---

## 4. Student Learning & Assessment Workflow

```mermaid
flowchart LR
    A["Open 43-Topic Syllabus"] --> B["Click Topic Page"]
    B --> C["Record 'visited' in topic_progress"]
    C --> D["Study Story, Explanation, SVG Diagram & Java Example"]
    D --> E["Active Heartbeat Pings (/heartbeat) when tab active"]
    D --> F["Edit & Run Java Code via /compiler/run"]
    F --> G["Mark Topic Completed (/complete)"]
    G --> H["Take Randomized Topic Quiz (/quizzes/topic/slug)"]
    H --> I["Server Evaluates & Saves quiz_attempts + quiz_answers"]
    I --> J["Student & Authorized Faculty Dashboards Update Charts"]
```

---

## 5. Faculty Registration & Main Admin Approval Workflow

```mermaid
stateDiagram-v2
    [*] --> pending_email: Faculty submits registration request
    pending_email --> pending_approval: Faculty clicks email verification link
    pending_approval --> approved: Main Admin approves & assigns cohort scope
    pending_approval --> rejected: Main Admin rejects request
    approved --> active: Faculty uses activation link to set password
    active --> suspended: Main Admin suspends account
    suspended --> active: Main Admin reactivates account
```

---

## 6. Free-Tier Deployment Architecture Diagram

```mermaid
flowchart LR
    Dev["Developer Local Machine"] -->|git push| GH["GitHub Repository"]
    GH -->|Auto-Deploy Webhook| Render["Render Free Web Service (Python + Gunicorn)"]
    Render -->|DATABASE_URL (SSL)| SupaDB["Supabase Free PostgreSQL (500 MB)"]
    Render -->|Service Role REST API| SupaStore["Supabase Private Storage (1 GB)"]
    Render -->|HTTPS + API Key| Resend["Resend Free Tier (3,000 emails/mo)"]
    Render -->|HTTPS + API Key| Compiler["OnlineCompiler.io Free Tier / Judge0"]
```
