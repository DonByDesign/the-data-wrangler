# The Data Wrangler: setup (Phase 3 + 4 + Gemini diagnosis)

Everything from before is still here (login shows the registered school, token by email, validation, preview, PDF, history, 4 languages).
New: term snapshots, Insights, interventions, **AI Diagnosis** on the upload results screen, Gemini-written recommendations, and a printable **School Report** per term.

## 1. Put the files in your repo (same layout as now)
| From this folder | Goes to |
|---|---|
| app/main.py | app/main.py (replaces your Gemini-only version; it contains it) |
| frontend/index.html, sw.js, manifest.webmanifest | frontend/ |
| tests/ | tests/ (new) |
| .github/workflows/ci.yml | .github/workflows/ci.yml (new) |
| llm/Dockerfile | optional: only if you ever want a self-hosted model instead of Gemini |
| sql/phase3_setup.sql | run it in Supabase (step 2) |

## 2. Database (before pushing)
Supabase -> SQL Editor -> paste sql/phase3_setup.sql -> Run. Safe to run twice, and **run it again if you already ran an earlier copy**: it now also creates `sasams_term_reports` (the School Report stores each term's validation counts and diagnosis there).

## 3. Render environment (API service -> Environment)
| Variable | Value |
|---|---|
| SUPABASE_URL, SUPABASE_KEY | as now. Use the **service_role** key (see step 6) |
| GEMINI_API_KEY | your key. Use a **paid-tier** key (see "Privacy" below) |
| GEMINI_MODEL | gemini-4-hydrogen (default, can be left out) |
| ALLOWED_ORIGINS | https://data-wrangler-preflight.onrender.com (locks the API to your site. Leave out to allow any site) |
| BREVO_API_KEY, MAIL_FROM | for emailing tokens (as before) |
| GEMINI_PER_SCHOOL_PER_HOUR / GEMINI_GLOBAL_PER_HOUR | optional, default 20 / 300 |
| REGISTER_PER_IP_PER_HOUR / REGISTER_GLOBAL_PER_HOUR | optional, default 10 / 60 |

Without GEMINI_API_KEY nothing breaks: diagnosis and recommendations fall back to built-in rules and say so.

## 4. Push
git add . && git commit -m "Gemini diagnosis, insights, interventions" && git push
Then hard-refresh the site (Ctrl+Shift+R).

## 5. Using it
- Upload tab: pick **Term** and **Year**, upload, then press **Diagnose with AI** under the errors. Commit when ready.
- Insights: charts, risk levels, learners needing attention, recommendations (Gemini writes a briefing if a key is set).
- Interventions: record support and see whether marks move.
- **School Report**: Insights -> pick the term -> **School report**. Tick *Anonymise learners* if it will be shared outside the school, then **Print / Save as PDF** (choose A4, tick "Background graphics" so the charts keep their colours). It is about 3 pages: summary, data quality and diagnosis, performance, learners needing attention, interventions, recommendations, and how to read it. Generate recommendations in Insights first if you want the AI briefing included; building the report itself never calls the AI.
- A term's report only shows its diagnosis if you pressed *Diagnose with AI* while uploading that term. Terms uploaded before this version have no saved validation counts.

## 6. Phase 4 hardening checklist
1. Render: SUPABASE_KEY must be the service_role key. Redeploy and test register, login, upload.
2. Only then run the commented section 3 at the bottom of the SQL file (drops the open anon policies).
3. GitHub -> Settings -> Branches: require the CI checks (test, secrets, image) before merging to main.
4. Never put the service_role or Gemini key in the frontend or the repo.

## Privacy: what goes to Google
Only counts: total rows, valid rows, invalid rows and how many errors of each type (e.g. "identity_validation: 12"), plus school-level averages for recommendations. Never names, ID numbers, rows or the school's name. Even so, use a paid-tier key: Google's Gemini API terms (the version I read) say content sent on the free/unpaid service can be used to improve Google products and read by human reviewers, and tell you not to send personal information to it; paid services are not used that way. Check the current terms when you set it up.

## How the Gemini call is made (and why it looks defensive)
Google's docs now show a newer request format than the one in the earlier main.py, and Gemini 4 models cannot switch thinking off (thinking tokens count against the output cap). So the server asks for low thinking and a 4096-token cap, tries the newest request format first, falls back to older ones if Google answers "400", and remembers the one that works. If everything fails the user gets the rule-based diagnosis, never an error page. I could not call the real Gemini API from here (no key), so the first real call is the first live test: look at the Render logs for "Gemini HTTP" lines if the diagnosis says "rule-based" when you expected AI.

## Things to know
- The report is a browser print, so the PDF is made on the user's device (nothing is generated or stored server-side beyond the saved counts and diagnosis).
- Tenant isolation is enforced in the API (every query filtered by the school); the tests check one school cannot touch another's data.
- Tokens are shared secrets, not personal accounts. Anyone with a token sees that school's learners.
- Re-uploading the same term replaces its snapshot. The "current students" table is updated as before.
- Risk uses marks, attendance and change since last term (no behaviour data in SA-SAMS exports).
- New screens (Insights, Interventions, AI Diagnosis) are English only.
- CSV reading is now stricter and safer: quoted commas ("Smith, Jr"), Excel's BOM and blank lines work; names like O'Neil keep their apostrophe.
- sw.js now caches index.html and its cache is v2.
- ci.yml has not been run on GitHub from here; the tests it runs pass locally.

## Firebase Hosting (free)
1. Create a project at https://console.firebase.google.com (Spark plan, no card needed). Turn Google Analytics off.
2. Install Node.js, then run `npm install -g firebase-tools` and `firebase login`.
3. In the project folder run `firebase use --add` and pick your project.
4. Run `firebase deploy --only hosting`. It prints your `https://<project>.web.app` address.
5. On Render, set `ALLOWED_ORIGINS` to that address (plus the `.firebaseapp.com` one), then redeploy.
