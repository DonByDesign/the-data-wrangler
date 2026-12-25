# Security policy

## Reporting a problem
Use **Security > Report a vulnerability** on this GitHub repository (private reporting). Do not open a public issue,
and never include learner data, school tokens or keys in a report.

## What is in place
- Secrets come from environment variables only; the server refuses to start without them.
- Every query is scoped to the authenticated school. Sensitive actions are audit-logged.
- AI requests carry anonymised totals only.
- Container runs as a non-root user with a read-only filesystem and no Linux capabilities (Compose and Kubernetes).
- CI: tests, secret scanning, CodeQL, Python security lint, image and configuration scanning, SBOM, Dependabot.

## Known gaps
See the risk register in `docs/DEVSECOPS.md`.
