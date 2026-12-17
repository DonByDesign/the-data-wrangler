# Compliance notes (working draft, not legal advice)

The in-app Privacy, Terms and Security pages are plain-language drafts. Have a South African attorney review them before real learner data is processed at scale.

## POPIA position
- School = responsible party. The Data Wrangler = operator. An operator agreement (s20/21) should be signed with each school.
- Learner data is children's data (s34/35): the school must have a lawful basis; security safeguards apply (s19).
- Gemini receives anonymised aggregates only.

## Open items before selling to a department
1. Data residency: confirm/choose South African regions for Supabase and the application host. The DBE's SA-SAMS hosting tender (NECT/2026/10/01) requires it.
2. Individual accounts and roles instead of one shared school token.
3. Independent penetration test.
4. Operator agreement template and a sub-processor list (Render, Supabase, Brevo, Google).
5. Supplier registration on the Central Supplier Database; SITA route for national procurement.
6. Set `CONTACT_EMAIL` in `frontend/index.html` so the legal pages show a contact line.
