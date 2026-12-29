# Codex Evidence Pack — ForwardFilter

Project: ForwardFilter — WhatsApp/Telegram job-forward cleaner
Repo: https://github.com/karthiik1/forwardfilter | Live: TBD | Release: TBD
Builder: Kumar Karthik Malla

## Summary for judges
Paste a job forward or URL; ForwardFilter parses it, dedupes it, checks eligibility, flags scam/ineligible/duplicate with reasons, and gives a fit score plus tracker entry. Demo flow: paste a real forward, see flags and fit score, decide in seconds instead of applying blindly. See README.md and PLAN.md.

## Stage evidence

### Stage 1 — Understand (2026-12-29)
- Goal: prove the pain is real and define MVP scope from real forwards.
- Codex capability used: explain/summarize messy forwards, cluster pain points, draft problem diary and golden-test expectations.
- Model + reasoning effort + why: Medium — planning/synthesis of real samples, not architecture or hard debug; High not justified yet.
- Prompt summary: turn a real suspicious shortlist mail into Sample #1 with red flags and the exact structured output ForwardFilter should return; lock MVP in/out scope.
- Output / decision taken: Sample #1 logged in evidence/01-understand.md (fit_score 0, DO_NOT_APPLY); PLAN.md scope frozen; target 20 real samples in week 1.
- Human judgment: problem choice and scope cuts kept human; no auto-apply, no scraping.
- Proof: evidence/01-understand.md, PLAN.md, commit history in this repo.

### Stage 2 — Plan
- Goal: architecture diagram, data model, API contract, AGENTS.md. Status: AGENTS.md and PLAN.md drafted Day 1; diagram/API contract next.

### Stage 3 — Build
- Goal: parser, eligibility engine, API, UI in small commits/PRs. Status: not started; parser v1 test-first is next.

### Stage 4 — Test
- Goal: golden tests on 20 forwards, eligibility edge cases, API tests. Status: golden case #1 defined in evidence/01-understand.md.

### Stage 5 — Review
- Goal: PR review, security pass (SSRF on URL fetch, input sanitization), refactor. Status: pending first code PR.

### Stage 6 — Document
- Goal: README, demo, this evidence pack. Status: Day 1 README/PLAN/evidence started.

### Stage 7 — Ship
- Goal: live URL, release tag v1.0. Status: pending.

### Stage 8 — Automate
- Goal: GitHub Actions CI, nightly deadline digest, stale-job cleanup. Status: pending.

For each stage as work lands, record: goal, Codex capability, model + effort + why, prompt summary, output/decision, human judgment, and proof links (commit/PR/test/Actions).

## Model & effort log
| Date | Stage | Model | Effort | Why this effort | Result | Link |
|---|---|---|---|---|---|---|
| 2026-12-29 | 1 Understand / planning | Codex (planning session) | Medium | Synthesis of real sample + scope lock; not architecture/hard debug | PLAN.md, Sample #1 golden case, MVP frozen | evidence/01-understand.md |

## Metrics
Tests: 0 yet (golden case #1 defined) | Coverage: TBD | Parser accuracy on 20 samples: TBD | Live uptime: TBD

## Failures & fixes
- AGENTS.md was first committed nested as AGENTS.md/AGENTS.md via the web editor path handling; corrected to root AGENTS.md and nested copy removed (see commit history). Lesson: verify file list at repo root after every web-editor commit.

## What Codex did NOT do
Decisions kept human: problem choice, eligibility rules, scope cuts, final review, and whether to apply to any job. The tool advises; it never auto-applies.
