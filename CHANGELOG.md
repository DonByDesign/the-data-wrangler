# Changelog

## v3.9: Wide-format CSV
- Accepts one row per learner with a column per subject, as well as the original one row per subject.
- A header row is no longer reported as a bad record; semicolon, tab and pipe files are read by the server too.
- Unknown or ambiguous subject columns are refused with a clear message rather than guessed.

## v3.8: DevSecOps and Kubernetes
- Hardened image (Python 3.13, patched OS, no pip, non-root, health check); Compose file; `.dockerignore`.
- Pipeline: tests, browser tests, secret scan, CodeQL, security lint, image and config scans, SBOM, `kind` deploy test,
  publish to GitHub Container Registry, Dependabot. Actions pinned to commits.
- Kubernetes manifests (restricted pod security, probes, limits, network policy) with a local overlay.
- Clean shutdown on SIGTERM; optional `TRUSTED_PROXY_HOPS` for trustworthy per-IP rate limits.
- Security policy, threat model and runbook. README screenshots no longer blocked by `.gitignore`.

## v3.7: Header, translations, dark mode
- Removed the keyboard-shortcuts icon, dialog and single-key shortcuts (Escape still closes dialogs).
- Logo is a link to `#home`; inside the demo it also leaves the demo.
- Dark mode: the demo bar's "Register your school" button was white on white; fixed.
- Translations: all four languages now have the same 181 keys (5 were missing). Registration, token, intervention, footer, tab, demo-bar and learner-status labels are translated. The legal pages and the printed PDF header are still English.
- Insights re-render when the language changes.
- The demo and the Insights, Interventions and School report screens are translated (Afrikaans, isiZulu, Setswana): a 257-phrase table (`tools/insights_i18n.py`, built into the page by `tools/build_i18n.py`) maps the server's English sentences in the browser. Names, subject names and free-text notes stay as entered. isiZulu and Setswana need review by a native speaker.
- New regression checks in `tests/e2e_demo.py`.

## v3.6: Early warning
- Learners who pass today but are trending down are projected one term ahead (straight-line trend over the last 2-3 terms, stated confidence, hedged wording). New "Early warning" tile, filter, pill, projection line, first support step, and an action-plan item.
- Rule-based and explainable; the AI still receives anonymised school totals only.
- README architecture and analytics ladder updated; demo data regenerated (3 early-warning learners); new tests in `tests/test_status.py` and `tests/e2e_demo.py`.

## v3.5: Audit release (trust, demo, data rights)
- **Live demo**: "See a live demo" opens a read-only workspace with 34 fictional learners over three terms. No login, no server, nothing saved (`frontend/demo.json`, built by `tests/make_demo.py`).
- **Trust centre**: Privacy (POPIA roles), Terms, Security and "Your data" pages in the footer. Draft text, pending legal review (see `docs/COMPLIANCE.md`).
- **Data rights**: `GET /api/v1/export` downloads everything held for a school; `DELETE /api/v1/school` (typed confirmation) erases it. Both audit-logged.
- **Security headers** on every API response (HSTS, no-referrer, frame denial, CSP) and a content security policy on the page.
- Page metadata (description, Open Graph), noscript message, service worker cache bumped to v4.
- New browser test `tests/e2e_demo.py`.

## v3.4: Server wake-up and unique school names
- The page wakes the sleeping server as soon as it opens and shows "Waking up the server…" in the login and register windows. Buttons wait for the server, then carry on by themselves.
- Registration refuses a school name that is already taken (ignoring capitals and extra spaces) and tells the user to use "Forgot your token?" or add their town to the name. `SQL/unique_school_names.sql` makes the database enforce the same rule.
- `HEAD /api/v1/health` is answered, so uptime monitors can keep the server awake.

## v3.3: Learner status, token control, Firebase
- Learner status engine: failing and absent, chronically failing, chronically absent, new concern, declining, watch, on track, improving, each with evidence and next steps (who, what, when) based on the national Policy on Learner Attendance and the Grade 10-12 promotion rules.
- Insights redesigned around an admin action plan and a filterable learner list; one-click support plans.
- Upload page: header-less CSVs are detected, duplicates are judged by learner and subject, term and year are read from the file name.
- "New token" button: replaces the school token and revokes the old one at once.
- Audit log lines for login, registration, commits, report views, token changes and intervention changes.
- Interventions accept learners found in saved term data, with a clearer message when nothing has been committed.
- Firebase Hosting config for the front end (free tier). README reorganised.

## v3.2: Hardening
- Learner upserts (re-uploads update instead of duplicating), login throttling, 5 MB upload limit, no database errors shown to users.
- SQL: `students_unique_key.sql` adds `school_id` and the unique key to the learner table.

## v3.1: AI diagnosis and School Report
- Gemini diagnosis with retries, optional fallback model and a rule-based fallback.
- Printable School Report per term with optional learner anonymisation.

## v3.0: Phases 3 and 4
- Accounts with the school name shown after login, and emailed tokens (Brevo).
- Term snapshots, Insights charts, interventions, rule-based recommendations.

## v2: Zero-dependency rewrite
- FastAPI/Pydantic replaced by the Python standard library; CI with Gitleaks, CodeQL and a zero-dependency guard.

## v1: Prototype
- FastAPI + Pydantic proof of concept for SA-SAMS CSV validation.
