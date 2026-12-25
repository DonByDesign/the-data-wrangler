# DevSecOps

## Pipeline
| Stage | What runs | Blocks the build |
|---|---|---|
| Test | API, AI, report, learner-status and security tests | Yes |
| Browser | Upload, insights, demo and translation tests in Chromium | Yes |
| Secrets | Gitleaks | Yes |
| Static analysis | Ruff security rules, Bandit (high), CodeQL | Ruff and Bandit yes; CodeQL reports to the Security tab |
| Image | Build, Trivy (fixable critical/high), CycloneDX SBOM | Yes |
| Configuration | Trivy on Dockerfile and Kubernetes files | Yes |
| Deploy test | Real deployment to a throwaway `kind` cluster plus health check | Yes |
| Publish | The tested image is pushed to GitHub Container Registry (main only) | n/a |

Production deploys are still done by Render from `main`. Render does not wait for this pipeline unless you set the
service's auto-deploy option to **After CI Checks Pass** (recommended, free).

## Threat model
| Threat | Control | Remaining risk |
|---|---|---|
| Stolen school token | Token rotation, audit log, rate limits | One shared token per school; individual accounts needed |
| One school reading another's data | All queries filtered by school | Enforced in application code only |
| Guessing tokens or mass registration | Per-IP and global rate limits | Per-IP limit is spoofable until `TRUSTED_PROXY_HOPS` is set (below) |
| Leaked keys | Env vars only, secret scanning, `.dockerignore` allow-list | Keys must be rotated by hand |
| Vulnerable base image | Image scan, weekly Dependabot and scheduled audit | Unfixed OS issues are ignored |
| Learner data sent to AI | Aggregates only | Keep it that way in every change |

## Risk register (open)
1. `TRUSTED_PROXY_HOPS` is 0 on Render, so a caller can fake the start of `X-Forwarded-For` and dodge per-IP limits.
   Set it to the number of proxies in front of the service, after confirming that number from a real request.
2. Individual accounts and roles (planned: Supabase Auth).
3. Free database tier: no automatic backups and pauses when idle.
4. South African data residency and an independent penetration test.

## Decisions
- **Standard library only.** No third-party runtime packages, so very little supply chain.
- **One replica.** Rate limits and cache are in process memory. Before scaling out, move both to a shared store
  (for example Redis); otherwise limits multiply and pages can show stale figures.
- **Kubernetes for portability, not for production yet.** A managed cluster costs money every month; Render does not.

## Runbook
- **Health:** `GET /api/v1/health`.
- **Roll back on Render:** open the service's Deploys list and roll back to the last good one.
- **Roll back on Kubernetes:** `kubectl -n data-wrangler rollout undo deployment/data-wrangler-api`.
- **Suspected key leak:** rotate the key at the provider, update Render, redeploy, then check the audit log.
- **Backup (free tier):** each school can use *Your data > Download everything*.
