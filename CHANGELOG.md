# Changelog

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
