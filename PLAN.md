# ForwardFilter — Project Plan

## Problem
Job links flood in from WhatsApp channels, Telegram, LinkedIn and Instagram. Many are duplicates, expired, for the wrong batch, CGPA-ineligible, or scammy (pay-a-fee / random profile forms). Applying blindly wastes time, causes ghosting, and can trigger reapply locks.

ForwardFilter: paste a forwarded message or job URL and it extracts company, role, batch, CGPA cutoff, location, deadline and apply link; dedupes against your history; checks eligibility against your profile; flags scam / ineligible / duplicate with reasons; gives a fit score and apply checklist; tracks applications; and sends a daily digest of deadlines closing soon.

## MVP scope
In: paste-text parser, URL metadata fetch, dedupe (normalized company+role+link hash), eligibility rules, scam flags, fit score, tracker (To Apply / Applied / OA / Rejected), deadline digest, CSV export, sample-forwards demo mode.

Out: auto-applying, scraping WhatsApp, LinkedIn login, payments, mobile app.

## Stack
Python FastAPI + SQLite/Postgres + React/Vite frontend. Tests: pytest. CI: GitHub Actions. Deploy target: free-tier hosting for API + frontend, live URL to follow.

## 8 lifecycle stages
| # | Stage | Work | Evidence artifact |
|---|---|---|---|
| 1 | Understand | Problem diary: 20 real forwards, pain log, user story, scope | evidence/01-understand.md |
| 2 | Plan | Architecture diagram, data model, API contract, AGENTS.md | evidence/02-plan.md, AGENTS.md |
| 3 | Build | Parser, eligibility engine, API, UI in small commits/PRs | commit history, PR links |
| 4 | Test | Parser golden tests (20 forwards), eligibility edge cases, API tests | evidence/04-test.md, pytest report |
| 5 | Review | Self PR review, security pass, refactor | evidence/05-review.md |
| 6 | Document | README, demo, evidence pack | README.md, EVIDENCE_PACK.md |
| 7 | Ship | Live URL, release tag v1.0 | live URL, release |
| 8 | Automate | GitHub Actions CI, nightly deadline digest, stale-job cleanup | evidence/08-automate.md, Actions runs |

Debug/fix work (reproduce, root cause, regression test) happens inside Build/Test/Review and is logged in EVIDENCE_PACK.md.

## Model / reasoning discipline
Low = boilerplate, docs, formatting. Medium = normal build/test/review. High = architecture, hard debug, security only, with reason logged. Never High by default. Every evidence entry records stage, model, effort, why that effort, prompt summary, result, and commit/PR link. See EVIDENCE_PACK.md.

## Risks
- URL fetching SSRF/abuse: timeouts, size caps, block private/internal IPs, no credential storage.
- Scope creep: MVP list above is frozen; extras go to backlog.
- Parser accuracy on messy forwards: golden tests from real samples before expanding features.
- No auto-apply and no scraping: user pastes content; the tool only advises.
