# OOPsVerse – Interactive Java Object-Oriented Programming Learning Platform

**OOPsVerse** is a complete, database-connected, role-based Java OOP learning management platform built with **Python, Flask, SQLAlchemy, PostgreSQL (Supabase), Bootstrap 5, and Chart.js**.

---

## Key Features

- **Three Dedicated Role Portals**
  - **Student Portal:** Personalized dashboard, 43-topic interactive Java OOP curriculum, topic quizzes, integrated Java compiler, active learning time tracker, personal analytics charts, and **strictly isolated personal background image customization**.
  - **Faculty Portal:** Registration with Main Admin approval workflow, scoped cohort analytics, searchable & filterable student table, individual student drill-down dashboards, weak/strong topic reports, and **CSV / Excel (`.xlsx`) exports**.
  - **Main Admin Portal:** Environment-provisioned Main Admin account, faculty approval/rejection/suspension, cohort scope assignment, student activation/deactivation, authorized student enrollment roster management, and security audit logs.
- **43-Topic Java OOP Curriculum (5 Modules, 10 Units)**
  - Module 1: Introduction to Object-Oriented Programming (Topics 1–8)
  - Module 2: Classes and Objects (Topics 9–18)
  - Module 3: Inheritance (Topics 19–27)
  - Module 4: Polymorphism (Topics 28–35)
  - Module 5: Abstraction and Encapsulation (Topics 36–43)
  - Every lesson includes: **(A)** Real-World Story, **(B)** Introduction, **(C)** Detailed Explanation, **(D)** Topic-Specific SVG Diagram, **(E)** Complete Java Practical Example + Breakdown + Output, **(F)** Beginner/Intermediate/Advanced Practice, **(G)** Integrated Java Compiler, and **(H)** Navigation & Completion controls.
- **Assessment & Question Bank**
  - 215+ topic-linked questions across **MCQ, True/False, Output Prediction, Code Correction, Concept, and Practical Coding** at Beginner, Intermediate, and Advanced levels.
  - Randomized question/option ordering, automatic server-side grading, instant answer explanations, and isolated attempt history.
- **Security Built-In**
  - Argon2id password hashing, CSRF protection on all forms and JSON calls, rate-limiting & account lockout on logins, SHA-256 hashed single-use verification & 15-minute password reset tokens, `session_version` invalidation across all devices on password reset, Pillow image sanitization, and immutable audit logging.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask 3, Blueprints, Flask-Login, Flask-WTF, Flask-Limiter |
| ORM & Migrations | Flask-SQLAlchemy, SQLAlchemy 2, Flask-Migrate (Alembic) |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript (ES6), Chart.js, Inline SVGs |
| Database | SQLite (local dev/tests) & **Supabase PostgreSQL** (production) |
| File Storage | **Supabase Storage** private buckets (`local` fallback for dev/tests) |
| Email | **Resend** REST API (`console` / `memory` fallback for dev/tests) |
| Java Execution | Server-side proxy (`OnlineCompiler.io` Piston-compatible API, `Judge0`, or `Wandbox`) |
| Hosting | GitHub + **Render** (`gunicorn run:app`) |

---

## Project Folder Structure

```text
OOPsVerse/
├── app/
│   ├── __init__.py          # App factory, CLI commands, security headers
│   ├── config.py            # Environment configs (dev, prod, test)
│   ├── extensions.py        # db, migrate, login_manager, csrf, limiter
│   ├── models/              # 20 normalized SQLAlchemy tables
│   ├── services/            # security, email, storage, compiler, analytics, 43-topic seed
│   ├── auth/                # Student/Faculty registration, verification, login, resets
│   ├── main/                # Homepage, health check, role redirect
│   ├── students/            # Student dashboard, analytics, profile & background upload
│   ├── faculty/             # Scoped cohort dashboard, student drill-down, CSV/XLSX export
│   ├── admin/               # Approvals, enrollment roster, account status, audit logs
│   ├── learning/            # Syllabus, 43 lesson pages, active heartbeat, completion
│   ├── quizzes/             # Randomized quizzes & server-side grading
│   ├── compiler/            # Server-side Java execution proxy
│   ├── storage/             # Ownership-enforced private image serving
│   ├── templates/           # Responsive Bootstrap 5 templates
│   └── static/              # oopsverse.css & oopsverse.js
├── migrations/              # Alembic database migrations
├── tests/                   # Automated pytest suite
├── scripts/                 # Beginner local setup helper (init_local.py)
├── docs/diagrams.md         # ER, Architecture, Auth, Learning, Approval & Deploy diagrams
├── requirements.txt
├── .env.example
├── render.yaml
└── run.py
```

---

## Local Development Setup (Step-by-Step for Beginners)

### 1. Open Terminal in the Project Folder
```powershell
cd C:\Users\rahul\.gemini\antigravity\scratch\OOPsVerse
```

### 2. Activate Virtual Environment & Install Dependencies
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
*(On macOS/Linux use `source .venv/bin/activate`.)*

### 3. Configure `.env`
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```
Edit `.env` and set at least:
- `SECRET_KEY` (any 64-character random string)
- `ADMIN_EMAIL` (e.g. `admin@oopsverse.local`)
- `ADMIN_PASSWORD` (strong password: 8+ chars, upper, lower, number, symbol — e.g. `AdminPass!2026`)
- Keep `MAIL_BACKEND=console` and `STORAGE_BACKEND=local` for instant offline local testing! (Verification and password-reset links print directly to your terminal.)

### 4. Initialize Database, Curriculum (43 Topics), Roster & Main Admin
```powershell
flask db upgrade
python scripts/init_local.py
```
Or via Flask CLI commands individually:
```powershell
flask db upgrade
flask seed-curriculum
flask seed-roster
flask init-admin
```

### 5. Run the Application Locally
```powershell
python run.py
```
Open your browser at `http://127.0.0.1:5000`.
- **Sample Authorized Student Reg Nos** (for testing Student Registration): `24CS101`, `24CS102`, `24CS103`, `24CS104`, `24IT201`, `24IT202`, `24AI301`.
- Watch your terminal output when `MAIL_BACKEND=console` to click the email verification or password reset links!

---

## Running Automated Tests

```powershell
.venv\Scripts\pytest -v
```
Tests run against an isolated in-memory SQLite database and temporary local storage directory.

---

## Free-Tier Cloud Deployment Guide (GitHub + Supabase + Resend + Render)

> **Important Third-Party API Update (2026):**
> - The public Piston endpoint at `https://emkc.org/api/v2/piston/execute` became **whitelist-only (HTTP 401 without approval)** in February 2026. OOPsVerse therefore uses a configurable `COMPILER_PROVIDER` proxy supporting **OnlineCompiler.io** (100,000 free runs/month Piston-compatible API), **self-hosted Piston**, **Judge0 CE**, or **Wandbox**.
> - **Render Free PostgreSQL** expires after 30 days, so use **Supabase Free PostgreSQL** instead (persistent 500 MB database + 1 GB storage).

### Step 1: GitHub Setup
1. Create a free account at [github.com](https://github.com) and create a new repository named `OOPsVerse`.
2. Ensure `.env` and `*.db` are ignored by `.gitignore` (already configured — **never** push real secrets).
3. Push your code:
   ```bash
   git init
   git add .
   git commit -m "Initial OOPsVerse platform"
   git branch -M main
   git remote add origin https://github.com/<your-username>/OOPsVerse.git
   git push -u origin main
   ```

### Step 2: Supabase PostgreSQL & Private Storage Setup
1. Sign in to [supabase.com](https://supabase.com) and create a new free-tier project.
2. **PostgreSQL URL:** Go to **Project Settings -> Database -> Connection String (URI)** (Transaction/Session Pooler recommended for Render, port `6543` or `5432`). Copy the URI and append `?sslmode=require`.
3. **Storage Buckets:** Go to **Storage -> New Bucket**:
   - Create `oopsverse-avatars` (**Private** — uncheck "Public bucket").
   - Create `oopsverse-backgrounds` (**Private** — uncheck "Public bucket").
4. **Storage Security Policies:** Because buckets are private and OOPsVerse accesses them server-side using `SUPABASE_SERVICE_ROLE_KEY` after checking user ownership in Flask (`app/storage/routes.py`), keep **Public access disabled** and do not add anonymous `SELECT` policies.
5. Copy **Project URL** (`SUPABASE_URL`) and **service_role secret** (`SUPABASE_SERVICE_ROLE_KEY`) from **Project Settings -> API**.

### Step 3: Email Setup (Resend Free Tier)
1. Sign up at [resend.com](https://resend.com) (free tier: 3,000 emails/month, 100/day).
2. Create an API key -> copy as `RESEND_API_KEY`.
3. For initial testing without a custom domain, Resend lets you send from `onboarding@resend.dev` to your own verified Resend account email; to email arbitrary students/faculty in production, verify a domain in Resend's dashboard and set `RESEND_FROM_EMAIL=OOPsVerse <noreply@yourdomain.com>`.

### Step 4: Java Compiler API Setup
1. Sign up for a free API key at [onlinecompiler.io](https://onlinecompiler.io) (or deploy your own Docker Piston / Judge0 CE instance).
2. Set in Render:
   - `COMPILER_PROVIDER=piston_compatible`
   - `COMPILER_API_URL=https://api.onlinecompiler.io/api/v2/execute`
   - `COMPILER_API_KEY=<your-api-key>`
   - `COMPILER_JAVA_VERSION=17`

### Step 5: Render Hosting Setup
1. Sign up at [render.com](https://render.com) and click **New + -> Web Service**.
2. Connect your GitHub `OOPsVerse` repository.
3. Configure:
   - **Runtime:** Python 3
   - **Plan:** Free
   - **Build Command:** `pip install -r requirements.txt && flask db upgrade && flask seed-curriculum`
   - **Start Command:** `gunicorn run:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
4. Add Environment Variables under **Environment**:
   - `FLASK_ENV=production`
   - `SECRET_KEY=<generate a 64-char random secret>`
   - `APP_BASE_URL=https://<your-render-service>.onrender.com`
   - `DATABASE_URL=<your-supabase-postgresql-uri>`
   - `ADMIN_EMAIL=<your-admin-email>`
   - `ADMIN_PASSWORD=<your-strong-admin-password>`
   - `MAIL_BACKEND=resend`
   - `RESEND_API_KEY=<your-resend-key>`
   - `RESEND_FROM_EMAIL=<your-verified-sender>`
   - `STORAGE_BACKEND=supabase`
   - `SUPABASE_URL=<your-supabase-url>`
   - `SUPABASE_SERVICE_ROLE_KEY=<your-supabase-service-role-key>`
   - `SUPABASE_AVATAR_BUCKET=oopsverse-avatars`
   - `SUPABASE_BACKGROUND_BUCKET=oopsverse-backgrounds`
   - `COMPILER_PROVIDER=piston_compatible`
   - `COMPILER_API_URL=https://api.onlinecompiler.io/api/v2/execute`
   - `COMPILER_API_KEY=<your-compiler-key>`
5. Deploy! Once live, open Render **Shell** (or run locally pointing to `DATABASE_URL` once) to provision your Main Admin and optional sample roster:
   ```bash
   flask init-admin
   flask seed-roster
   ```
6. Visit `https://<your-render-service>.onrender.com/health` (`{"status": "ok"}`) and test end-to-end!

---

## Free-Tier Limitations to Know
- **Render Free Web Service:** Spins down after 15 minutes of inactivity; the first request after sleep takes ~30 seconds to wake up.
- **Supabase Free Tier:** 500 MB PostgreSQL storage, 1 GB file storage, 5 GB egress/month; free projects auto-pause after 7 days of zero database activity (unpause in Supabase dashboard; no data is lost).
- **Resend Free Tier:** 100 emails/day, 3,000 emails/month; sending to external users requires verifying a domain.
- **OnlineCompiler.io / Compiler APIs:** Subject to provider rate limits and monthly quotas.

---

## Troubleshooting Guide
- **`flask db upgrade` fails on Supabase:** Ensure `?sslmode=require` is at the end of `DATABASE_URL` and any special characters in the DB password are URL-encoded.
- **Verification emails don't arrive locally:** Locally `MAIL_BACKEND=console` prints verification/reset links directly in the terminal window where `python run.py` is running.
- **Java compiler returns 401 or unreachable:** Verify `COMPILER_API_URL` and `COMPILER_API_KEY` in `.env` / Render environment variables. Never put API keys in JS files.
- **Background image doesn't appear on Render:** Make sure `STORAGE_BACKEND=supabase` (not `local`, as Render's local disk resets on restarts/redeploys).

See [docs/diagrams.md](docs/diagrams.md) for all system architecture, ER, and workflow diagrams.
