# ForwardFilter

WhatsApp/Telegram job-forward cleaner: paste a forwarded job message or URL and get parsed fields, dedupe, eligibility check, scam flags, a fit score, a tracker entry, and a deadline digest.

## Problem
Job links flood in from WhatsApp channels, Telegram, LinkedIn and Instagram. Many are duplicates, expired, for the wrong batch, CGPA-ineligible, or scammy (pay-a-fee / random profile forms). Checking each manually wastes time; applying blindly causes ghosting and can trigger reapply locks. Sample #1 in evidence/01-understand.md is a real "shortlisted at TATA" mail from a non-official domain that ForwardFilter must flag as DO_NOT_APPLY with fit score 0.

## Planned features (MVP)
- Paste-text parser: company, role, batch, CGPA cutoff, location, deadline, apply link
- URL metadata fetch with SSRF guards (timeout, size cap, block private/internal IPs)
- Dedupe against your history (normalized company+role+link hash)
- Eligibility rules against your profile, with reasons
- Scam flags: non-official sender, no role/job ID, generic greeting, salary bait, fee/profile-completion pressure, tracking links
- Fit score + apply checklist
- Tracker board: To Apply / Applied / OA / Rejected, CSV export
- Daily digest of deadlines closing soon (automation stage)

## Status
Day 1 (2026-12-29): Stage 1 Understand started — problem diary and golden case #1 in evidence/01-understand.md, plan in PLAN.md, evidence log in EVIDENCE_PACK.md, agent rules in AGENTS.md. Parser v1 (test-first) is next. No live URL yet.

## Stack (planned)
Python FastAPI + SQLite/Postgres + React/Vite frontend. Tests: pytest. CI: GitHub Actions.

## Setup
TBD — setup/run instructions land with the parser v1 and first deploy. Nothing to install yet.

## Non-goals
No auto-applying. No scraping WhatsApp/LinkedIn. No credential storage. You paste the content; ForwardFilter only advises, with reasons.
