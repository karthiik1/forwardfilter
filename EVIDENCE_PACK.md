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
- Goal: parser, eligibility engine, API, UI in small commits/PRs. Status: parser v1 implemented test-first on the feature branch — see entry below. API/UI remain pending.

### Stage 4 — Test
- Goal: golden tests on 20 forwards, eligibility edge cases, API tests. Status: 19 parser tests passed; 1 redacted real-sample reconstruction plus synthetic fixtures. The 20-real-forward target and API tests remain pending.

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

| 2026-12-29 | 3 Build / 4 Test — MVP step 1 | GPT-6.2 Sol | Medium | Normal parser implementation, test-first verification and review; no architecture, hard debugging or security design requiring High; not Instant | 19 pytest cases passed; Ruff clean | [Tests](https://github.com/karthiik1/forwardfilter/commit/957dd62db16ec4cd5bd0b478ba78e8495b9934bd), [Parser](https://github.com/karthiik1/forwardfilter/commit/dc266a0) |

## Metrics
Tests: 47 passed (parser and API), one dependency warning | Coverage: TBD | Parser accuracy on 20 samples: TBD | Live uptime: TBD

## Failures & fixes
- AGENTS.md was first committed nested as AGENTS.md/AGENTS.md via the web editor path handling; corrected to root AGENTS.md and nested copy removed (see commit history). Lesson: verify file list at repo root after every web-editor commit.

## What Codex did NOT do
Decisions kept human: problem choice, eligibility rules, scope cuts, final review, and whether to apply to any job. The tool advises; it never auto-applies.

## Step 1 — Parser v1 (2026-12-29)

- **Goal / prompt:** Parse pasted job forwards and optional sender domain, extract job fields, flag suspicious patterns, and score a 2027 / 8.75 CGPA / Java-Spring / Python-AI profile. Required TATA case: zero score, DO_NOT_APPLY, at least four flags. Parser and tests only.
- **Model:** GPT-6.2 Sol; **reasoning effort:** Medium, per builder's specified session setting. Medium is appropriate for a normal deterministic parser build, test and review; High reserved for architecture, hard debugging or security work. Not Instant.
- **Capabilities used and why:**
  - GitHub connector: read repository metadata, tree, agent rules, plan, evidence and real golden sample; verify the published file content byte-for-byte. Branch/file writes returned HTTP 403, so no integration permission was changed.
  - Codex workspace shell/Python: reconstruct the verified repository snapshot locally, author pytest golden cases before the parser, run the failing baseline and full suite, inspect output and review scope.
  - Git: separate test-first and implementation commits locally; verify blob hashes and preserve change boundaries.
  - pytest: reproducible golden and parameterized regression tests. Ruff: lint the scoped Python files; corrected four regex alias warnings and reran lint.
  - Browser plugin: use the authenticated GitHub web editor to create a feature branch and publish separate commits after the connector denied writes; check repository root paths after commits. No new credentials or permissions requested.
  - Discord not used: no design doubt warranted external outreach. No other plugins were needed for this offline parser scope.
- **Decision / human judgment:** The profile and no-auto-apply scope are builder-specified. Proposed scoring: 30 points exact batch eligibility, 30 CGPA eligibility, 40 any positive profile skill match; unknowns zero. Ineligible or scam veto forces zero. Fee pressure, four or more flags, or non-official sender plus profile pressure veto. Other flags, incomplete eligibility, unknown sender, missing role/link or no skills prompt VERIFY_FIRST; clean aligned entries CONSIDER_APPLY. These are heuristic advisory labels, not verification or proof of fraud.
- **Limitations:** Company domain allowlist is deliberately small and offline; domain comparison does not authenticate sender or link. Dates remain verbatim, no expiry check yet. Regex rules can miss novel or ambiguous text. Only one documented real sample (redacted reconstruction; synthetic URL), all additional fixtures synthetic. No network requests, fetching, scraping, credentials, auto-applying, or later-step features in the parser.
- **Test-first evidence:** initial full pytest stopped at collection with ModuleNotFoundError (parser not created yet). First commit: [golden tests](https://github.com/karthiik1/forwardfilter/commit/957dd62db16ec4cd5bd0b478ba78e8495b9934bd). Second: [parser implementation](https://github.com/karthiik1/forwardfilter/commit/dc266a0). Both remote blobs compared byte-for-byte with the tested local files.
- **Full suite and lint:** Python 3.12.16, pytest 9.2.0; pytest plugin autoload disabled to avoid unrelated environment plugins; installed test and lint dependencies outside the repo. Commands from repo root (ordinary environment with tools installed):

  ```sh
  python -m pytest
  python -m ruff check parser.py tests
  ```

  ```text
  collected 19 items
  tests/test_parser.py ................... [100%]
  ============================== 19 passed in 0.04s ==============================
  All checks passed!
  ```

- **Mandatory TATA check:** minimal supplied text returned exactly four flags (non_official_sender, no_role_or_job_id, salary_bait, profile_completion_pressure), fit_score 0, DO_NOT_APPLY. Full diary reconstruction returned six flags (adds generic_greeting and tracking_apply_link).
- **Proof:** [MVP step 1 branch](https://github.com/karthiik1/forwardfilter/tree/mvp/step-1-parser). No merge into main; review before merging. Remaining stages not started in this task.

## Step 1 review follow-up (2026-12-29)

- **Model and effort.** Codex (GPT-6 family). The owner reported GPT-6.3 Astra / Medium in the UI. The exact variant and effort switch are unavailable to verify here. Standard review for import configuration and docs, with additional adversarial checks for deceptive hosts and cross-profile scoring because both can change the advice.
- **Tools used.** GitHub connector for PR metadata, file hashes, commit data and directory checks. File and PR writes returned 403. Browser plugin for the signed-in GitHub editor and PR description. GitHub offered automatic commit titles. Workspace shell, Python and an isolated venv using staged dependencies for reproduction, editing and TATA checks. Git for separate local commits, tree comparison and clean clones. pytest for regression tests and Ruff for lint. No Discord outreach or external job URL access.
- **Reproduction.** Plain pytest -q failed collection with ModuleNotFoundError for parser. Commit 46558b4 configures the pytest root import path. All 19 original tests then passed. The expanded suite at 9b61aee produced 8 failures and 20 passes before the implementation at 6a58d20.
- **Review decisions.** Nine synthetic cases vary the application URL or profile on the same forward. A mixed-case company host passes the offline comparison. Suffix and userinfo spoofs prompt VERIFY_FIRST even with a matching sender. Fee pressure forces zero. Tracking takes precedence over host mismatch to avoid double counting. A legitimate external recruiting host may also trigger review. No link is authenticated.
- **Profiles.** Omit the profile keyword for the original defaults. Profile() supplies no facts and yields UNKNOWN, 0, VERIFY_FIRST on the test forward. Alternate batch, CGPA, unrelated skills and partial data exercise independent score changes. The labels describe parser output only.
- **Verification.** The workspace had no Git remote. A shallow mirror used GitHub's signed commit data and the matching local Git tree. Both the tree and commit IDs matched GitHub. A fresh git clone --no-local at 6a58d201fb04b9899b7d483c59768c96c3d9eb0c had a clean status. Python 3.12.16, pytest 9.2.0, Ruff 0.17.8, PYTHONPATH unset.

  ```text
  $ pytest -q
  ............................                                             [100%]
  28 passed in 0.08s
  $ ruff check .
  All checks passed!
  ```

- **TATA regression.** Direct checks returned 0 DO_NOT_APPLY with four flags for the short text and six for the reconstruction. [PR #1](https://github.com/karthiik1/forwardfilter/pull/1) remains for human review.

## Step 2 — Local API and tracker (2026-12-29)

**Scope and model.** Started mvp/step-2-api-ui from main ce02b29 after PR #1 merged. Codex, GPT-6 family. The owner identifies the session as GPT-6.3 Astra, Medium. The precise runtime variant and effort control were not independently visible. Medium for routine API, UI, tests and docs, with deeper review of DNS pinning, timeout and size boundaries, SQLite uniqueness and CSV safety because pasted data is untrusted.

**Capabilities used**

- GitHub connector for branch and merge state, commit data, file hashes, root trees and PR operations. Branch creation returned HTTP 403. Browser plugin for authenticated GitHub branch creation, web-editor commits and PR workflow. Checked paths and blob IDs after each editor commit.
- Shell, Git, Python 3.12.16 and venv for isolated dependencies, separate commits and fresh clones. Package versions came from the staged runtime and test tools. No fresh download from PyPI was tested. GitHub commit payloads and matching Git trees supplied local shallow mirrors because the workspace had no direct GitHub remote.
- FastAPI, Pydantic, Uvicorn, SQLite and standard-library CSV for validation, serving the page, storing parsed snapshots and exporting. aiohttp and its yarl URL parser for explicit TLS previews. HTMLParser extracts plain text. HTTPX ASGI transport, AnyIO, pytest and Ruff for offline tests and lint.
- Local Playwright could not launch the missing Chromium executable. Connected Chrome could not reach the isolated loopback server. Checked the cloud browser option. Used curl and Node with simulated DOM elements against live Uvicorn to exercise the served page script, sample analysis, save and refresh, CSV, changed profile, stale result reset, deletion and blocked localhost. Visual layout and real browser downloads remain unverified.
- No Discord question was needed. No messaging service scraping, automatic applications, external job-site probes or GFG submission.

**Test-first review.** c864b56 introduced failing API tests before app.py existed. Expanded coverage includes the TATA zero-score DO_NOT_APPLY regression, synthetic official-looking and deceptive links, empty and different profiles, both duplicate keys, CSV quoting and formula safety, digest boundaries, blocked hosts, mixed DNS answers, mock TLS destination, redirects, timeouts and streamed size overflow. Ruff found a mutable test response attribute, fixed in ea54332.

**Clean check at 6b0f80c59c5204b725560cf191aa1d07f46464c7.** Used git clone --no-local, matched the GitHub commit and tree IDs, verified a clean working tree before and after, and unset PYTHONPATH. pytest 9.2.0 and Ruff 0.17.8.

```text
$ pytest -q
...............................................                          [100%]
47 passed, 1 warning in 1.37s
$ ruff check .
All checks passed!
```

AnyIO 4.14.2 imports the deprecated pytest CallSpec2 alias. The warning is visible and does not affect the results.

**Decisions and limits.** Single-user loopback only. Unknown profile details remain blank. A normalized URL or complete company and role pair blocks duplicates, so distinct openings with identical titles may collide. Digest dates use server-local days. Preview is opt-in, HTTPS only, public IPv4, five seconds and 256 KiB, without redirects, credentials or compressed HTML. Live remote behavior was simulated. See README.md for setup, endpoint contracts and limitations.
