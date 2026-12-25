# The Data Wrangler: SA-SAMS Data Cleaning Engine

[![Security Audit](https://github.com/DonByDesign/the-data-wrangler/actions/workflows/devsecops.yml/badge.svg)](https://github.com/DonByDesign/the-data-wrangler/actions/workflows/devsecops.yml)

A zero-dependency data ingestion engine that validates, sanitises and syncs South African school data (SA-SAMS), then tells the school which learners need help and what to do about them. Built DevSecOps-first, to show that enterprise-grade security and cloud scalability do not need third-party frameworks.

**Upload → Validate → Diagnose → Understand → Intervene → Report**

- Web app: https://data-wrangler-preflight.onrender.com
- API: https://the-data-wrangler.onrender.com/api/v1

## Contents

1. [The problem and the solution](#the-problem-and-the-solution)
2. [What it does](#what-it-does)
3. [Architecture](#architecture)
4. [Deploying it](#deploying-it)
5. [Configuration](#configuration)
6. [Local development and tests](#local-development-and-tests)
7. [Security](#security)
8. [Privacy: what is sent to Google](#privacy-what-is-sent-to-google)
9. [Troubleshooting](#troubleshooting)
10. [Engineering history](#engineering-history)
11. [Status](#status)

## The problem and the solution

South African schools manage learner data in SA-SAMS. Before it can go to the Department of Basic Education's **DDD (Data Driven Districts)** dashboard, it must be checked by hand with a desktop tool called Valistractor. That process is manual, error-prone and only about compliance: it gives the school no analytics and no help with learners who are struggling.

**The Data Wrangler** is a zero-dependency API with a light web front end that:

1. **Validates automatically.** It replaces red-flag hunting with checks for 13-digit SA IDs (birth date and Luhn checksum), missing fields and column problems.
2. **Stays safe.** It strips XSS and SQL-injection payloads before anything reaches the database.
3. **Turns data into action.** Clean data is saved per term, so the school sees trends, learner status and a plan for the admin.
4. **Runs anywhere.** Only the Python standard library is used, so it runs on Render, Cloud Run or an Android phone (Termux) with nothing to compile.

## What it does

| Area | Features |
|---|---|
| Accounts | Register a school, log in with a school token, have the token emailed (Brevo). The registered school's name is shown after login. |
| Upload and validate | Preview table, issue list with suggested fixes, duplicate check by learner and subject, PDF of the issues, upload history, light and dark themes, four languages (English, Afrikaans, isiZulu, Setswana), installable as an app (PWA). Files with no header row are detected, and term and year are read from the file name (for example `term4_2026_marks.csv`). |
| AI Diagnosis | Explains what is wrong in an upload and what to fix first (Google Gemini). Falls back to built-in rules if the AI is unavailable. |
| Term history | Every upload is saved as a snapshot for a term and year. Re-uploading a term replaces it. |
| **Learner status** | Each learner is placed in one status: failing and absent, chronically failing, chronically absent, new concern, declining, watch, on track or improving. "Chronic" means failing (average under 50%, or under 50% in 3 or more subjects) or attendance under 80% in at least 2 of the last 3 terms. Every status comes with the evidence and next steps (who, what, when). |
| **Early warning** | Learners who are passing now but whose marks or attendance are falling are projected one term ahead with a plain straight-line trend over the last two or three terms (low confidence with two terms, medium with three). They get an "Early warning" tile, a note in their evidence and a first support step. It is a trend, not a prediction of certainty, and it is rule-based and explainable. |
| **Action plan** | Insights opens with a prioritised plan for the admin, built from the learner statuses. Each item jumps to the learners it is about. |
| Insights | Status tiles, filterable learner list, and charts for marks, attendance, grades and trend. |
| Interventions | Record support for a learner (one click from the learner list) and see whether marks move afterwards. This shows movement, not proof of cause. |
| School Report | One printable A4 report per term (about 3 pages), with optional learner anonymisation. Building it never calls the AI. |

### Screenshots

| Insights: status tiles and action plan | Learner detail: evidence and next steps |
|---|---|
| ![Insights overview](docs/screenshots/insights-overview.png) | ![Learner status detail](docs/screenshots/learner-status-detail.png) |
| **Upload and validate** | **On a phone** |
| ![Upload and validate](docs/screenshots/upload-validate.png) | ![Insights on a phone](docs/screenshots/insights-phone.png) |

The screenshots use made-up demo learners.

### How the advice is grounded

The next steps follow the national **Policy on Learner Attendance** (parent contact recorded on the learner's profile; for 3 or more consecutive days of unexplained absence, informing the parent of the legal duty to attend and involving the district office or social development; for 10 consecutive days, asking the parent whether the learner has withdrawn before the record is cancelled) and the **Grade 10-12 promotion requirements** (40% in three subjects, one a Home Language, and 30% in three others). They are guidance, not legal advice: check them against your school's code of conduct and district circulars. The SA-SAMS export has no behaviour data and no Home Language flag, so the promotion check only uses the marks it can see, and "consecutive days absent" has to be checked in the class register.

## Architecture

```
Browser ──> Firebase Hosting (frontend/)
   │
   └──────> API on Render (app/main.py, Python stdlib only)
               │  Rule engine: validation, learner status, early-warning
               │  trend, action plan. Deterministic and explainable.
               ├─> Supabase (PostgreSQL over REST)
               ├─> Google Gemini  (anonymised school-level counts only;
               │                   writes the readable briefing, never sees learners)
               └─> Brevo          (token emails)
```

**The analytics ladder.** Describe (Insights charts and tiles), diagnose (evidence on every learner, AI Diagnosis of uploads), predict (early-warning trend) and prescribe (action plan, next steps, support plans). Detection is done by the rule engine on your server. Gemini only turns anonymised totals into prose.

| Layer | Choice |
|---|---|
| Front end | One static file, `frontend/index.html`, no libraries. Charts are inline SVG. Served by **Firebase Hosting** (free Spark plan, global CDN, free HTTPS). Render's static site still works too. |
| Backend | Python 3.11+, standard library only (`http.server`, `urllib`, `json`, `re`). A single file, `app/main.py`. |
| Database | Supabase (PostgreSQL). |
| AI | Google Gemini (`gemini-4-hydrogen` by default), called with the standard library. An OpenAI-compatible self-hosted model can be used instead (see `llm/Dockerfile`). |
| Email | Brevo. |
| CI/CD | GitHub Actions. |
| API hosting | Render (Docker web service). The same container also runs on Google Cloud Run. |

Repository layout:

```
app/main.py            backend (API)
frontend/              web app (index.html, sw.js, manifest.webmanifest)
firebase.json          Firebase Hosting config (publishes frontend/)
SQL/                   phase3_setup.sql, students_unique_key.sql (run once in Supabase)
tests/                 fake Supabase/Gemini/Brevo servers, test suites, browser test
llm/Dockerfile         optional self-hosted model
.github/workflows/     CI (devsecops.yml, ci.yml)
Dockerfile             builds the API for Render
```

## Deploying it

Do the steps in this order.

**1. Database.** In Supabase, open SQL Editor, paste a file, and press Run. Both files are safe to run again.
   1. `SQL/phase3_setup.sql`: term history, interventions and term-report tables.
   2. `SQL/unique_school_names.sql`: makes school names unique. It first lists any duplicates; rename or delete those rows, then run it again.
3. `SQL/students_unique_key.sql`: adds the missing `school_id` column to the learner table, removes duplicate learner rows and adds the unique key that makes re-uploads update instead of duplicate. Run it before deploying a `main.py` that uses it.

**2. API on Render.** Connect the GitHub repo and set the environment variables in [Configuration](#configuration). Pushing to `main` redeploys.

**3. Front end on Firebase Hosting.**

```bash
npm install -g firebase-tools     # once
firebase login                    # once
firebase use --add                # pick your Firebase project
firebase deploy --only hosting    # publish frontend/
```

The page already calls the Render API by default. After the first deploy, set `ALLOWED_ORIGINS` on Render to your `https://<project>.web.app` address (and the `.firebaseapp.com` one) so only your site can call the API.

**4. Check it.** Hard-refresh the site (Ctrl+Shift+R), register a school, upload a CSV, press **Commit**, then open **Insights**. Insights stays empty until a term has been committed.

## Configuration

Set these on the API service (Render → Environment). Never commit keys, and never put the `service_role`, Gemini or Brevo keys in the front end or the repo.

| Variable | Notes |
|---|---|
| `SUPABASE_URL` | Your project URL (required). |
| `SUPABASE_KEY` | The **service_role** key, long and starting `eyJ` (required). |
| `GEMINI_API_KEY` | Use a paid-tier key (see Privacy). Without it, rule-based advice is used. |
| `BREVO_API_KEY`, `MAIL_FROM` | For emailing tokens. The sender must be verified in Brevo. |
| `ALLOWED_ORIGINS` | Optional, set last. Comma-separated site addresses; leave out to allow any site. |
| `MAX_UPLOAD_MB` | Optional, default 5. Keep equal to `MAX_UPLOAD_MB` in `frontend/index.html`. |
| `LOGIN_PER_IP_PER_HOUR`, `LOGIN_GLOBAL_PER_HOUR` | Optional, default 60 / 1200. |
| `REGISTER_PER_IP_PER_HOUR`, `REGISTER_GLOBAL_PER_HOUR` | Optional, default 10 / 60. |
| `GEMINI_MODEL`, `GEMINI_RETRIES`, `GEMINI_FALLBACK_MODEL` | Optional. Defaults: `gemini-4-hydrogen`, 2 retries on 503/429, no fallback model. |
| `GEMINI_PER_SCHOOL_PER_HOUR`, `GEMINI_GLOBAL_PER_HOUR` | Optional, default 20 / 300. |

## Local development and tests

Because the project has no dependencies, running it locally takes seconds:

```powershell
git clone https://github.com/DonByDesign/the-data-wrangler.git
$env:SUPABASE_URL="your-url"
$env:SUPABASE_KEY="your-key"
python app/main.py
```

To use the front end locally, open `frontend/index.html` and point `API_URL` at your local server. Point it back at the Render API before you push.

Results at this release (all passing):

| Suite | Checks | Covers |
|---|---|---|
| `test_phase3.py` | 54 | accounts, history, analytics, interventions, token rotation, tenant isolation |
| `test_gemini.py` | 47 | AI diagnosis, retries, fallbacks, privacy of what is sent |
| `test_report.py` | 23 | School Report |
| `test_status.py` | 14 | learner status engine |
| `e2e_insights.py` | 11 | real browser: header-less CSV, status tiles, action plan, support plan, phone layout |

The tests run against fake Supabase, Gemini and Brevo servers, so no keys are needed:

```powershell
python tests/test_phase3.py     # accounts, history, analytics, interventions, token rotation, tenant isolation
python tests/test_gemini.py     # AI diagnosis, retries, fallbacks
python tests/test_report.py     # School Report
$env:SUPABASE_URL="http://x"; $env:SUPABASE_KEY="k"; python tests/test_status.py   # learner status engine
python tests/e2e_insights.py    # browser test (needs Playwright)
```

## Security

- **Input sanitisation:** custom rules block SQL injection, XSS and HTML payloads.
- **SA ID validation:** strict 13-digit check (birth date and Luhn checksum).
- **Database security:** Supabase PostgreSQL with Row Level Security. The Phase 3 tables have RLS on with no public policies, so only the server's `service_role` key can use them.
- **Tenant isolation:** every query is filtered by the logged-in school, and update and delete also check ownership. Tests confirm one school cannot touch another's data.
- **Abuse protection:** rate limits on registration, login, token emails and AI calls. Uploads are capped at 5 MB (page and server use the same limit). Database errors are logged, never shown to the user.
- **Automated pipeline:** every push runs GitHub Actions:
  - **Gitleaks** scans for committed keys and secrets.
  - **CodeQL** does static analysis of the Python.
  - **Zero-dependency guard**, an AST script that fails the build if any third-party package is imported.
  - **Tests and image scan** (`ci.yml`): the test suites plus a Docker image vulnerability scan.
- **Tokens are shared secrets, not personal accounts.** Anyone with a school's token sees that school's learners. The **New token** button replaces a school's token and revokes the old one immediately (the new one is shown once and emailed if an address is on file).
- **Audit log:** the server logs login, registration, commits, report views, token changes and intervention changes (learner IDs are masked). Render keeps these in its logs.

## Privacy: what is sent to Google

Only anonymised counts: total, valid and invalid rows, how many errors of each type, school-level averages and how many learners are in each status. Never names, ID numbers, rows or the school's name. Learner statuses and next steps are worked out by the server's own rules, not by the AI. Use a paid-tier Gemini key, because content sent on the free tier may be used by Google to improve its products.

## Troubleshooting

| What you see | Meaning and fix |
|---|---|
| Insights says "No term data yet" | Nothing has been committed. Upload a CSV, check the term and year, and press **Commit**. |
| "No saved data for this learner yet" | Same cause. Commit the term's upload first, then add the support plan. |
| "The Phase 3 tables are missing" | A database call returned 404. Run `SQL/phase3_setup.sql`, check the tables in Table Editor, and look for the `Database error` line in the Render logs. |
| Upload fails with "Could not save the records" | The database is missing the unique key. Run `SQL/students_unique_key.sql`. |
| Logs: `Diagnosis save failed ... 401` | The API is using the anon key. Set `SUPABASE_KEY` to the **service_role** key. |
| Logs: `Gemini HTTP 503` | Google is busy. The server retries, then falls back to rule-based advice. |
| Logs: `Gemini HTTP 403` | Bad key or a billing problem on the Gemini key. |
| Logs: `Email provider rejected ...` | Check the Brevo API key and that `MAIL_FROM` is a verified sender. |
| "Could not connect to the server" | The free Render server may be waking up. Wait about a minute and retry. |
| Login or register takes up to a minute | The free Render server sleeps after about 15 minutes idle. The page wakes it when it opens and shows "Waking up the server…". To keep it awake, add a free monitor at uptimerobot.com that checks `https://the-data-wrangler.onrender.com/api/v1/health` every 5 minutes. |
| "A school with this name is already registered" | Names are unique, ignoring capitals and extra spaces. If it is your school, use "Forgot your token?". Otherwise add your town to the name, for example "Sunrise High (Soweto)". |
| Site still looks old after a deploy | Hard-refresh (Ctrl+Shift+R). The app caches its shell for offline use. |

## Live demo and trust centre
The landing page has a read-only demo (fictional data) and footer links for Privacy, Terms, Security and Your data (export and erase). See `docs/COMPLIANCE.md`.

## DevSecOps and containers
Every push is tested, scanned (secrets, code, image, configuration) and deployed to a throwaway Kubernetes cluster
before the image is published. Production runs on Render; `docker compose` and `k8s/` run the same hardened container
locally. See [docs/DEVSECOPS.md](docs/DEVSECOPS.md), [k8s/README.md](k8s/README.md), [SECURITY.md](SECURITY.md)
and the [ecosystem proposal](docs/ECOSYSTEM.md).

## Engineering history

**v1.** The prototype used FastAPI and Pydantic. It worked, but the IDE plus the framework's dependencies made resource-constrained hardware lag, and Pydantic often fails to compile on devices like Android/Termux that lack Rust or C++ build tools.

**v2.** The engine was refactored to zero-dependency native Python (`ThreadingHTTPServer`, `re`, `json`, `urllib`):

- **Zero dependencies:** no `requirements.txt`, so no CVEs from third-party packages.
- **Small footprint:** runs on low-spec hardware and scales to zero on serverless hosting.
- **Pure standard-library validation:** Pydantic models became plain dictionaries and regex checks, keeping every security control.

**v3.** Added accounts and emailed tokens, AI diagnosis, term history, Insights, interventions and the School Report, then learner status and the admin action plan. The backend is still one stdlib-only file and the front end one static file.

## Status

Built: validation, accounts, history, Insights with learner status and action plan, interventions, AI diagnosis, School Report and Firebase Hosting for the front end.

See [CHANGELOG.md](CHANGELOG.md) for release history.

Not yet done: a district-level view (needs a separate login type), translations of the newer screens (English only for now), real per-person logins and roles (Firebase Authentication would need a small backend change), production monitoring, setting `ALLOWED_ORIGINS` once the Firebase address exists, and fixing the failing CI image scan.
