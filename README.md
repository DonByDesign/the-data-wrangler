# The Data Wrangler: SA-SAMS Data Cleaning Engine

[![Security Audit](https://github.com/DonByDesign/the-data-wrangler/actions/workflows/devsecops.yml/badge.svg)](https://github.com/DonByDesign/the-data-wrangler/actions/workflows/devsecops.yml)

A zero-dependency, high-performance data ingestion engine designed to validate, sanitize, and sync South African school data (SA-SAMS). Built with a DevSecOps-first architecture, this project demonstrates how to achieve enterprise-grade security and cloud scalability without relying on third-party frameworks.

Since v3 it also helps a school understand and act on its data: **Upload → Validate → Diagnose → Understand → Intervene → Report**.

- Web app: https://data-wrangler-preflight.onrender.com
- API: https://the-data-wrangler.onrender.com/api/v1

## The Real-World Problem

In South Africa, schools use SA-SAMS (School Administration & Management System) to manage learner data. However, before this data can be uploaded to the Department of Basic Education's **DDD (Data Driven Districts)** dashboard, it must be manually validated using a desktop tool called Valistractor.

This process is manual, highly error-prone, and purely focused on compliance: it offers zero analytics or intervention strategies for the school itself. Furthermore, third-party Python dependencies (like Pydantic) often fail to compile on low-resource edge devices (like Android/Termux) due to missing Rust/C++ build tools.

## The Solution

**The Data Wrangler** is a headless, zero-dependency API (with a lightweight web front end) that automates the SA-SAMS extraction, validation, and sanitization process.

1. **Automated Validation:** Replaces manual Valistractor red-flag hunting with automated regex validation (13-digit IDs, missing fields).
2. **Security First:** Strips XSS and SQL injection payloads before data ever touches a database.
3. **Actionable Analytics:** Syncs clean data to Supabase and turns it into in-app charts, risk levels and interventions for principals to monitor attendance anomalies and academic progress term by term. (Looker Studio can still be pointed at the same tables.)
4. **Edge-Ready:** By relying entirely on the Python Standard Library, the engine runs flawlessly on Render, edge servers, or Android devices (Termux) without compilation errors.

## The Engineering Pivot (v1 → v2)

**The Initial Build (v1):** The prototype utilized FastAPI and Pydantic for rapid development. While effective, the combined RAM footprint of the IDE and the framework's dependencies caused severe system lag on resource-constrained hardware.

**The Refactor (v2):** To eliminate the resource bottleneck and drastically shrink the supply-chain attack surface, the architecture was entirely refactored to a **zero-dependency native Python** approach (`ThreadingHTTPServer`, `re`, `json`, `urllib`).

**The Result:**

- **Zero Dependencies:** No `requirements.txt`. No CVEs from third-party packages.
- **Minimal Memory Footprint:** Runs flawlessly on low-spec hardware and scales down to zero on serverless hosting.
- **Pure Stdlib Validation:** All Pydantic models were replaced with standard Python dictionaries and regex validation, preserving all security controls.

## What's New in v3 (Phases 3 and 4)

| Area | Features |
|---|---|
| Accounts | Register a school, log in with a school token, have the token emailed (Brevo). The logged-in school's name is shown. |
| AI Diagnosis | Explains what is wrong in an upload and what to fix first (Google Gemini). Falls back to built-in rules if the AI is unavailable. |
| Term history | Every upload is saved as a snapshot for a term and year, so trends can be shown. Re-uploading a term replaces it. |
| Insights | Charts for marks, attendance, grades and trend; risk levels per learner; learners needing attention; recommendations. |
| Interventions | Record support for a learner and see whether marks move afterwards (movement, not proof of cause). |
| School Report | One printable report per term (about 3 pages, A4), with optional learner anonymisation. Building it never calls the AI. |

The backend is still a single stdlib-only file (`app/main.py`), and the front end is a single static file (`frontend/index.html`, no libraries; charts are inline SVG).

## Security & DevSecOps Features

- **Input Sanitization:** Custom regex rules block SQL injection, XSS, and HTML payloads.
- **SA ID Validation:** Strict 13-digit South African ID validation (birth date and Luhn checksum).
- **Database Security:** Supabase PostgreSQL utilizing Row Level Security (RLS) to ensure data isolation. The Phase 3 tables have RLS on with no public policies; only the server's `service_role` key can use them.
- **Tenant Isolation:** Every query is filtered by the logged-in school, and update/delete also check ownership. Tests confirm one school cannot touch another's data.
- **Abuse Protection:** Rate limits on registration, login, token emails and AI calls protect the keys and the bill. Uploads are capped at 5 MB (the page and the server use the same limit). Database errors are logged, never shown to the user.
- **Automated CI/CD Pipeline:** Every push triggers GitHub Actions workflows that run:
  - **Gitleaks:** Scans for accidentally committed API keys or secrets.
  - **CodeQL:** GitHub's advanced static analysis engine for Python.
  - **Zero-Dependency Guard:** A custom AST (Abstract Syntax Tree) script that fails the build if *any* third-party package is imported, enforcing the architectural contract.
  - **Tests and image scan** (`ci.yml`): the test suites, plus a Docker image vulnerability scan.

## Tech Stack & Architecture

- **Backend:** Python 3.11+ (Standard Library only: `http.server`, `urllib`, `json`, `re`)
- **Database:** Supabase (PostgreSQL + REST API)
- **Hosting:** Render (API as a Docker web service, front end as a static site). The same container also runs on Google Cloud Run.
- **AI:** Google Gemini (`gemini-4-hydrogen` by default), called with the standard library. Only anonymised counts are sent. An OpenAI-compatible self-hosted model can be used instead (see `llm/Dockerfile`).
- **Email:** Brevo
- **CI/CD:** GitHub Actions

```
app/main.py            backend (API)
frontend/              web app (index.html, sw.js, manifest.webmanifest)
SQL/                   phase3_setup.sql, students_unique_key.sql (run once in Supabase)
tests/                 fake Supabase/Gemini/Brevo servers + test suites
llm/Dockerfile         optional self-hosted model
.github/workflows/     CI (devsecops.yml, ci.yml)
Dockerfile             builds the API for Render
```

## Configuration

Set these on the API service (Render → Environment). Never commit keys.

| Variable | Notes |
|---|---|
| `SUPABASE_URL` | your project URL (required) |
| `SUPABASE_KEY` | the **service_role** key, long and starting `eyJ` (required) |
| `GEMINI_API_KEY` | use a paid-tier key (see Privacy). Without it, rule-based advice is used |
| `BREVO_API_KEY`, `MAIL_FROM` | for emailing tokens; the sender must be verified in Brevo |
| `ALLOWED_ORIGINS` | optional, set last: `https://data-wrangler-preflight.onrender.com` |
| `MAX_UPLOAD_MB` | optional, default 5. Keep equal to `MAX_UPLOAD_MB` in `frontend/index.html` |
| `LOGIN_PER_IP_PER_HOUR`, `LOGIN_GLOBAL_PER_HOUR` | optional, default 60 / 1200 |
| `GEMINI_MODEL`, `GEMINI_RETRIES`, `GEMINI_FALLBACK_MODEL` | optional. Defaults: `gemini-4-hydrogen`, 2 retries on 503/429, no fallback model |
| `GEMINI_PER_SCHOOL_PER_HOUR`, `GEMINI_GLOBAL_PER_HOUR` | optional, default 20 / 300 |
| `REGISTER_PER_IP_PER_HOUR`, `REGISTER_GLOBAL_PER_HOUR` | optional, default 10 / 60 |

**Database setup** (Supabase → SQL Editor → paste → Run; both files are safe to run again):
1. `SQL/phase3_setup.sql`: term history, interventions and term-report tables.
2. `SQL/students_unique_key.sql`: adds the missing `school_id` column to the learner table, removes duplicate learner rows and adds the unique key that makes re-uploads update instead of duplicate. **Run it before deploying a version of `main.py` that uses it.**

## Local Development

Because this project is entirely zero-dependency, running it locally takes seconds:

```powershell
# 1. Clone the repo
git clone https://github.com/DonByDesign/the-data-wrangler.git

# 2. Set environment variables (Supabase URL & Key)
$env:SUPABASE_URL="your-url"
$env:SUPABASE_KEY="your-key"

# 3. Run the engine
python app/main.py
```

To use the front end locally, open `frontend/index.html` and point `API_URL` at your local server. Point it back at the Render API before you push.

## Tests

```powershell
python tests/test_phase3.py
python tests/test_gemini.py
python tests/test_report.py
```

They run against fake Supabase, Gemini and Brevo servers, so no keys are needed.

## Troubleshooting

| What you see | Meaning and fix |
|---|---|
| "The Phase 3 tables are missing" | A database call returned 404. Run `SQL/phase3_setup.sql` in Supabase, check the tables in Table Editor, and look for the `Database error` line in the Render logs. |
| Logs: `Diagnosis save failed ... 401` | The API is using the anon key. Set `SUPABASE_KEY` to the **service_role** key. |
| Logs: `Gemini HTTP 503` | Google is busy. The server retries automatically, then falls back to rule-based advice. |
| Logs: `Gemini HTTP 403` | Bad key or billing problem on the Gemini key. |
| Logs: `Email provider rejected ...` | Check the Brevo API key and that `MAIL_FROM` is a verified sender. |
| Upload fails with "Could not save the records" | The database is missing the unique key. Run `SQL/students_unique_key.sql`. |
| "Could not connect to the server" | The free Render server may be waking up. Wait about a minute and retry. |

## Privacy: What Is Sent to Google

Only counts: total, valid and invalid rows, how many errors of each type, and school-level averages. Never names, ID numbers, rows or the school's name. Use a paid-tier Gemini key: content sent on the free tier may be used by Google to improve its products.

## Status

Validation, accounts, history, Insights, interventions, AI diagnosis and the School Report are built. Not yet done: a district-level view (needs a separate login type), translations of the new screens (English only for now), and tightening the CI image scan.
