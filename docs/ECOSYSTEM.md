# Education ecosystem (proposal, not built)

```
Paper Builder  <->  Data Wrangler  <->  School intelligence layer
assessment          processing,         academic performance,
and learning        interventions       reporting, decision support
```

Principles for the third application, so the first two need no rework later:
- **Apps stay separate** (own repo, database schema, pipeline). No app reads another's tables.
- **One sign-in and one school ID** shared by all three (Supabase Auth is the candidate).
- **Versioned HTTPS APIs** between apps, authenticated service to service.
- **Least data:** the intelligence layer receives school, grade and subject totals by term, not learner records,
  unless a school has agreed to more in its operator agreement.
- **Same pipeline standard** in every repo (the table in `DEVSECOPS.md`).

A first contract to agree on: `period`, `school_id`, `grade`, `subject`, `learners`, `average_mark`, `pass_rate`,
`attendance_rate`. Small groups should be suppressed so no individual can be worked out.
