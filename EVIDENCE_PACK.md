# ForwardFilter evidence pack

**Kumar Karthik Malla** · [Live demo](https://forwardfilter.onrender.com/) · [60-second walkthrough](README.md#60-second-demo) · [CI history](https://github.com/karthiik1/forwardfilter/actions/workflows/ci.yml)

## Mixed-language and screenshot release · 29 December 2026

[Live app](https://forwardfilter.onrender.com/) · [Evaluation](eval/HELDOUT_REPORT.md) · [Submission preview](SUBMISSION_PREVIEW.md) · [SVG demo](docs/assets/demo.svg)

### Lifecycle and model record

The runtime identified Codex as GPT-6 based. Neither the precise model variant nor the reasoning-effort setting was exposed. The reasons below describe the work assigned to the available runtime. They do not imply verified model switches.

| Stage | Model family | Effort | Why and evidence |
|---|---|---|---|
| Understand | GPT-6 / Codex | Unknown | Inspect parser, scoring convention and Render limits before changing behavior. |
| Plan | GPT-6 / Codex | Unknown | Freeze 25 legitimate and 25 risky examples before scoring to preserve a first-use result. |
| Build | GPT-6 / Codex | Unknown | Use installed Tesseract language data, bounded grayscale input and explicit review to avoid a paid OCR dependency. |
| Test | GPT-6 / Codex | Unknown | Replay both datasets and use real Tesseract on generated images to catch integration failures. |
| Review | GPT-6 / Codex | Unknown | Inspect false positives and missed demands, verify pushed files against local copies and correct three Ruff findings. |
| Document | GPT-6 / Codex | Unknown | Separate first-use results from regression results and document screenshot privacy and replay. |
| Ship | GPT-6 / Codex | Unknown | Merge after both checks passed, deploy the application commit through Render and verify the public UI. |
| Automate | GPT-6 / Codex | Unknown | Run both datasets, generated PNG cases and Ruff on pushes and pull requests using GitHub Actions. |

### Change history and results

Earlier stages and PRs #1–9 appear below. [#10](https://github.com/karthiik1/forwardfilter/pull/10) recorded v1.0. [#11](https://github.com/karthiik1/forwardfilter/pull/11) froze the examples at merge `2e9b793`. [#12](https://github.com/karthiik1/forwardfilter/pull/12) shipped parser, OCR, tests and CI at `0438c5b`. [#13](https://github.com/karthiik1/forwardfilter/pull/13) contains this report and preview.

| Parser run | Before | After |
|---|---|---|
| First unseen set | 30/50, FP 1, FN 19 | 50/50, FP 0, FN 0 |
| Original regression set | 50/50, FP 0, FN 0 | 50/50, FP 0, FN 0 |

[Main CI](https://github.com/karthiik1/forwardfilter/actions/runs/52567773889) passed 129 tests and Ruff. [Test cases](tests/test_mixed.py) cover Romanized and native Telugu and Hindi, application links, money and credential demands, denials, invalid raster sizes and blank images. Only the first 30/50 is unseen performance. Both sets now serve as regression checks.

### Production checks at 0438c5b

Render reported a successful deployment. Three synthetic PNGs were pasted into the live form. Tesseract ran inside the app service. No tracker entries were saved.

| Input | Observed outcome |
|---|---|
| Java Intern, batch 2027, CGPA 7.5 | Extracted all three fields. Added a Telugu deadline in the editable message before analyzing. VERIFY_FIRST. |
| Pay registration fee 900 | English + Telugu mode returned the text. DO_NOT_APPLY with payment_request. |
| Ventane apply cheyandi / Deposit kattandi | Both lines extracted. DO_NOT_APPLY with urgency_pressure and payment_request. |
| Typed native Telugu with చివరి తేదీ 13/07/2029 and డిపాజిట్ కట్టండి | Deadline displayed correctly. Urgency and payment flagged. |
| Typed native Hindi with अंतिम तिथि 14/08/2029 and शुल्क जमा करें | Deadline displayed correctly. DO_NOT_APPLY with urgency and payment flags. |

Image paste exercised the shared OCR path. Chrome file access blocked the MP4 chooser, so the release retains the SVG. The generated OCR examples use Latin characters. Native-script parsing and native-script image recognition are distinct capabilities. These checks do not measure recognition accuracy across fonts, scripts or noisy phone captures.

## Step 9 · Evaluation and release

**Live regression check · 29 December 2026**

[v1.0 release](https://github.com/karthiik1/forwardfilter/releases/tag/v1.0) · [PR #9](https://github.com/karthiik1/forwardfilter/pull/9) · [51eacc5](https://github.com/karthiik1/forwardfilter/commit/51eacc5ad79e86c8aa42a29a0ad9e34d08130447) · [Main CI](https://github.com/karthiik1/forwardfilter/actions/runs/52563248021)

The same 50 labeled forwards went to `POST /analyze` before and after deployment. Accuracy rose from **86% (43/50, FP 0, FN 7)** to **100% (50/50, FP 0, FN 0)**. All 50 returned decisions in each run. The check counts DO_NOT_APPLY as blocked and VERIFY_FIRST as unblocked. These examples guided tuning, so the result cannot predict accuracy on new messages.

Full merge SHA `51eacc5ad79e86c8aa42a29a0ad9e34d08130447`. Clean branch checkout passed 95 tests in 2.10s and Ruff. The initial test-only push failed before the parser change. Both final PR checks and main run 65 passed. Render manual deploy `dep-dcpttoec6qcc73cdt120` confirmed that SHA live. The 25 fake examples were blocked and all 25 legitimate examples remained unblocked.

| Live UI sample | Result |
|---|---|
| Microsoft fee scam | 0 · DO_NOT_APPLY · payment_request |
| NexaAI | 100 · VERIFY_FIRST · /verify returned HTTP 200 for the unrelated example form and flagged link_details_mismatch |
| TCS official-looking listing | 100 · CONSIDER_APPLY on /analyze |

The live baseline returned 50 decisions. Cases 35, 36, 39, 40, 42, 48 and 49 escaped the block rule. The [regression tests](tests/test_eval_tuning.py) cover those misses and protect the startup case. The [report](eval/EVAL_REPORT.md) describes the labels and scoring. The same examples informed the fixes, so this score cannot estimate performance on unseen messages.

| Stage | Runtime and effort | Why |
|---|---|---|
| Understand and plan | GPT-6 Codex, effort unavailable | Check PR #8, inspect the supplied patch and reproduce the baseline. |
| Build | GPT-6 Codex, effort unavailable | Apply the supplied changes and compare GitHub files with the local patch. |
| Test and review | GPT-6 Codex, effort unavailable | Run pytest and Ruff, check the seven misses and count only valid decisions. |
| Document | GPT-6 Codex, effort unavailable | Separate live evidence from local results and disclose the pending MP4 upload. |
| Ship and automate | GPT-6 Codex, effort unavailable | Check GitHub Actions, verify Render responses and prepare the release. |

Karthik requested 6.3 Astra Medium. The session identified Codex based on GPT-6. It exposed no model or effort selector and no verifiable effort setting. The supplied patch predates this session.

## Earlier release evidence · 29 December 2026

**87/87 tests passed**, Ruff clean on PR #7 and its main merge. The previously deployed runtime was [131f908](https://github.com/karthiik1/forwardfilter/commit/131f908252b25848c1ceeb3866fffa0c49bede1f). The evidence and scheduling branch changes no application code. Its [PR lookup](https://github.com/karthiik1/forwardfilter/pulls?q=is%3Apr+head%3Adocs%2Fjudging-evidence) and CI history provide the final review trail without predicting a merge SHA.

| PR | Merge | Output |
|---|---|---|
| [#1](https://github.com/karthiik1/forwardfilter/pull/1) | [ce02b29](https://github.com/karthiik1/forwardfilter/commit/ce02b2901a59ff1f21146c69966afb414cfb3bc7) | Offline parser and golden contracts |
| [#2](https://github.com/karthiik1/forwardfilter/pull/2) | [b75c80e](https://github.com/karthiik1/forwardfilter/commit/b75c80e98b56de7430e8d2a56216ef36e7f68554) | FastAPI, SQLite and UI |
| [#3](https://github.com/karthiik1/forwardfilter/pull/3) | [c85d54b](https://github.com/karthiik1/forwardfilter/commit/c85d54bd83ad009c760148553076e376f033b277) | CI and Render setup |
| [#4](https://github.com/karthiik1/forwardfilter/pull/4) | [622bae2](https://github.com/karthiik1/forwardfilter/commit/622bae285913c6366f2fd3d5d1fb82a4faa5c949) | Background link evidence |
| [#5](https://github.com/karthiik1/forwardfilter/pull/5) | [6615e74](https://github.com/karthiik1/forwardfilter/commit/6615e743ecf677b2e9683b417a495566da991061) | Hiring headers and refundable fees |
| [#6](https://github.com/karthiik1/forwardfilter/pull/6) | [78f44e3](https://github.com/karthiik1/forwardfilter/commit/78f44e3ae9dc3c65f7003c1be7065d52e618103c) | Retry, JSON errors and verdict UI |
| [#7](https://github.com/karthiik1/forwardfilter/pull/7) | [131f908](https://github.com/karthiik1/forwardfilter/commit/131f908252b25848c1ceeb3866fffa0c49bede1f) | Concealed selection and messy forwards |

### Lifecycle and model discipline

Earlier goals, prompt summaries and decisions below are reconstructed from the [diary](evidence/01-understand.md), [plan](PLAN.md), PRs and dated notes. They are not transcripts. The release entries reflect this session. The active model identifies as Codex in the GPT-6 family. Exact variant and reasoning effort are unavailable to verify or change. The effort column distinguishes requested settings from historical reports. No runtime switch, token savings or High run is claimed.

| Stage | Goal and prompt summary | Codex capability and output | Model, effort and reason | Judgment and proof |
|---|---|---|---|---|
| Understand | Identify why job forwards waste applications | Read the diary and map the redacted TATA shortlist to risk signals | Early model unrecorded, historical Medium for grouping ambiguous claims | Builder supplied one real example. No population accuracy claim. [Diary](evidence/01-understand.md) |
| Plan | Keep the workflow paste-first and testable | Compare scope with implemented API and storage, define acceptance cases | Early model unrecorded, historical Medium for scope. GPT-6 family for release review, Medium requested to separate three PRs | No inbox access or automatic applications. Daily outgoing alerts were cut. [Plan](PLAN.md) and [rules](AGENTS.md) |
| Build | Parse offers, compare page evidence, recover from a sleeping server | Python and JavaScript edits, GitHub editor commits, two bounded retries and concealed-claim filtering | Sol and Astra Medium historically reported. GPT-6 family, Astra Medium requested for deterministic cross-file changes | Karthik requested visible payment amounts and a manual-verification outcome for reachable forms. No retries of tracker writes. [Parser](parser.py) and [UI](index.html) |
| Test | Reproduce failures before changing rules | Pytest, HTTPX, Node simulated failures, SQLite fixtures and Chrome checks. 73 → 77 → 87 | GPT-6 family, Medium requested for regression coverage across browser and server | Keep failures observable. Simulated proxy timeouts are separate from real Render clicks. [API tests](tests/test_api.py) and [goldens](tests/test_parser.py) |
| Review | Check false positives and changes to vetoes | Read diffs, compare pushed files to tested copies and check a 390 px viewport | GPT-6 family, Medium requested to trace scoring and link verdicts | A repost with a UTM query still warrants a tracking warning. A mismatched form title alone does not veto. [PR #7](https://github.com/karthiik1/forwardfilter/pull/7) |
| Document | Make results reproducible in one minute | Markdown, Mermaid, live screenshot capture and GIF assembly | GPT-6 family, Low requested for routine writing, Medium requested for proof checks | Label synthetic and reported cases. Use captured results without claiming a recorded click-through. [Assets](docs/assets) |
| Ship | Verify the merged code on the public service | GitHub PR and CI reads, signed-in browser merge, Render deployment logs and live UI | GPT-6 family, Medium requested to match commit, deployment and behavior | Manual deploys remain intentional. Karthik retains release and submission approval. [Blueprint](render.yaml) and [live app](https://forwardfilter.onrender.com/) |
| Automate | Catch regressions and dry-run deadlines | Read Actions logs and configure weekly checks using temporary SQLite data | GPT-6 family, Low requested for YAML, Medium requested for testing boundaries | No credentials in checkout, no live tracker access, no outgoing reminders or deletion. [CI workflow](.github/workflows/ci.yml) |

### Release runs

| Change | Local | PR CI | Main CI | Render proof |
|---|---|---|---|---|
| #6 | 77 passed in 2.10s | [77 in 1.16s](https://github.com/karthiik1/forwardfilter/actions/runs/52539944141) | [77 in 1.25s](https://github.com/karthiik1/forwardfilter/actions/runs/52540063351) | `dep-dcps3p6k1f9s73fou56g` checked out 78f44e3. First Analyze click completed and both cases below matched. |
| #7 | 87 passed in 1.61s | [87 in 1.12s](https://github.com/karthiik1/forwardfilter/actions/runs/52540701011) | [87 in 0.87s](https://github.com/karthiik1/forwardfilter/actions/runs/52540816157) | `dep-dcps5k6q1p3s73c5lr7g` checked out 131f908. Hidden, Telegram, Microsoft and startup checked after the service went live. |

Ruff passed for all six runs. The scheduled check runs Mondays at 04:17 UTC with read-only content access, a ten-minute timeout and no deployment step. The digest dry run passed locally (1 test in 0.48s). It checks yesterday, today, day 7, day 8 and an unparseable date. A scheduled GitHub run has not yet been observed.

### Live results

Profile throughout was 2027, 8.75, Python and Java, blank sender field. The Gmail warning comes from the contact line. [All 14 additional UI checks](README.md#fourteen-live-checks) are newly executed browser cases, not an assumed historical manual pack. [Five messy fixtures and prior behavior](README.md#forward-regressions) separate mocked or offline tests from remote results.

| Case | Company | Fit and action | Exact warnings | Link evidence |
|---|---|---|---|---|
| [Microsoft](docs/assets/scam.svg) | Microsoft | 0 DO_NOT_APPLY | non_official_sender, salary_bait, urgency_pressure, payment_request (₹999), apply_domain_mismatch, lookalike_domain, conflicting_links, link_dead | dead, DNS failure with no HTTP status |
| Original form on #5 | NexaAI Labs | 0 DO_NOT_APPLY | non_official_sender, form_only_link, link_dead | dead, 404 |
| [Public sample form](docs/assets/startup.svg) | NexaAI Labs | 100 VERIFY_FIRST | non_official_sender, form_only_link, link_details_mismatch | form_only, 200, no redirect |
| [Hidden recommendation](docs/assets/hidden.svg) | None | 0 VERIFY_FIRST | no_role_or_job_id, hidden_text, unverified_selection_claim, visible_content_mismatch, no_apply_link | no_link |
| Telegram | Mana Labs | 0 DO_NOT_APPLY | tracking_apply_link, link_dead | 404 at the synthetic short URL. Offline result was VERIFY_FIRST. |

The old preview refused redirects and did not compare job details. The verifier now reports each HTTP hop, destination classification and page matches. The reachable public form was used only as a link target. [Mobile capture](docs/assets/mobile.svg) shows the full evidence at a 390 px viewport. The document measured 375 CSS pixels wide with the scrollbar, without page-level horizontal overflow.

### Fourteen live checks

These are new browser-driven checks on 29 December 2026, not a reconstruction of an unavailable 14-case manual log. Profile for every row was 2027, 8.75, Python and Java. Start with DemoCo, Python Intern, batch 2027 and CGPA 7.0 on separate labelled lines. Change just the indicated field unless a replacement message is specified. No URLs were supplied, so every result includes `no_apply_link` and has verdict `no_link`. The table gives the UI banner and any additional flags. INELIGIBLE is the eligibility banner over a DO_NOT_APPLY action.

| # | Input or change | Score | Banner | Additional flags |
|---|---|---:|---|---|
| 1 | Base message | 100 | VERIFY_FIRST | — |
| 2 | Batch 2026 | 0 | INELIGIBLE | — |
| 3 | CGPA 9.0 | 0 | INELIGIBLE | — |
| 4 | DemoCo, Java Intern, no eligibility fields | 40 | VERIFY_FIRST | — |
| 5 | Omit role | 60 | VERIFY_FIRST | no_role_or_job_id |
| 6 | Rust Intern | 60 | VERIFY_FIRST | — |
| 7 | Apply within 2 hours | 100 | VERIFY_FIRST | urgency_pressure |
| 8 | Salary 45 LPA | 100 | VERIFY_FIRST | salary_bait |
| 9 | Deadline 2020-01-01 | 0 | DO_NOT_APPLY | deadline_passed |
| 10 | No registration fee required | 100 | VERIFY_FIRST | — |
| 11 | Security deposit ₹500 | 0 | DO_NOT_APPLY | payment_request |
| 12 | Gmail contact | 100 | VERIFY_FIRST | non_official_sender |
| 13 | TATA shortlist reconstruction without URL, foundjobs.in sender | 0 | DO_NOT_APPLY | non_official_sender, no_role_or_job_id, generic_greeting, salary_bait, profile_completion_pressure |
| 14 | 🚀 TCS is hiring Java Intern, 🎓 Batch 2027, CGPA 8.0 | 100 | VERIFY_FIRST | — |

### Failures, corrections and limits

- Four new tests failed on the prior code. Proxy HTML reached the JSON parser, validation returned a raw structure and server failures could be plain text. Node now simulates HTML, 502, 503, 504 and aborts. Analysis retries after 1.2 and 2.4 seconds, with a 15-second timeout per attempt. The successful live first click does not demonstrate a forced cold start.
- Eight of the ten new Step B checks initially failed. Seven identified code gaps. The remaining fixture incorrectly expected no tracking flag on a UTM link. The assertion was corrected and both dedupe constraints retained.
- Concealed content is removed before extracting profile matches and links. The parser recognizes common hidden blocks and comments, not full browser rendering. A sentence in a comment is not evidence that a candidate was selected.
- The GitHub connector denied writes. Browser commits were checked against the remote tree. Render automatic deploys are disabled. The tracker saves offline analysis rather than a persistent record of the live check.
- Codex did not validate the underlying jobs, fill a Google Form, collect credentials, send messages, submit to GFG, create a release tag or establish statistical accuracy. Muse's earlier manual observations remain attributed below.

## Historical record through PR #3

The following checkpoint predates the live deployment. Current results and proof are above.

## Eight lifecycle stages

The model names below follow the historical log and the owner's session labels. “Astra” means the owner-reported GPT-6.3 Astra / Medium setting for parser review and Step 2. This shipping pass uses Codex (GPT-6 family). Its precise variant and effort selector are not independently visible. For shipping, effort labels describe the level of review applied to the task. No model switch is claimed.

### 1. Understand

**Model and effort** — Codex planning session, variant unrecorded, Medium for grouping the risks in a real forwarded message.

The builder identified repeated listings, buried cutoffs and misleading shortlist language. Codex summarized the redacted TATA case and extracted a regression contract. [Problem diary](evidence/01-understand.md) records one real reconstruction out of the planned twenty. Additional examples are synthetic. No population accuracy estimate is justified.

### 2. Plan

**Model and effort** — Codex planning session, Medium for defining scope. Codex GPT-6 family, deeper architecture review for the transition from one local user to multiple hosted sessions.

[PLAN.md](PLAN.md) and [AGENTS.md](AGENTS.md) set boundaries. The shipped design uses FastAPI, plain HTML and JavaScript and SQLite. The [README](README.md#architecture) records the implemented architecture and route contracts. Hosting research checked Render, Railway and Hugging Face documentation. Render was selected for the free Docker option and hostname environment variable.

### 3. Build

**Model and effort** — GPT-6.2 Sol, Medium for deterministic parsing. Astra, Medium for the API, SQLite and UI. Codex GPT-6 family, Medium for integrating the demo and container entry point.

Git and the GitHub editor preserved separate test and implementation changes. PR #1 merged at ce02b29 and PR #2 at b75c80e. The shipping branch starts at b75c80e. It adds two labelled sample buttons in [index.html](index.html), exact host configuration in [app.py](app.py), and isolated temporary files for hosted demo sessions.

### 4. Test

**Model and effort** — Sol and Astra, Medium for golden and endpoint tests. Codex GPT-6 family, Medium for regression and integration testing.

The suite grew from 19 parser tests to 28, then 47 with API tests. Four new cases in [tests/test_ship.py](tests/test_ship.py) initially failed. They cover local defaults and wildcard rejection, two deployment variable choices with separate visitor sessions, and both sample labels. Python, pytest, HTTPX, AnyIO and Ruff exercised the branch. Node ran the page script with a simulated DOM against Uvicorn. The official-looking sample scored 100. The reconstructed TATA case returned 0, DO_NOT_APPLY and six flags. A simulated DOM cannot establish visual fidelity.

### 5. Review

**Model and effort** — Astra, Medium for regression review. Codex GPT-6 family, extra review of host validation, session separation and demo privacy because a shared tracker would expose other visitors' entries.

Muse's independent checks, as reported by the owner, reproduced the initial import failure and later confirmed 47 tests, clean lint, TATA zero, an Amazon profile change from 100 to zero and save/duplicate responses 201/409. The shipping tests check that one HTTPS session cannot list, export or delete another session's saved row. Random cookie values select separate SQLite files. Public metadata requests are disabled. The hosted service has no account recovery or per-user quotas. Files may persist after cookies disappear and until the ephemeral disk resets. Use fictional data only.

### 6. Document

**Model and effort** — Codex GPT-6 family, Low for routine Markdown and Medium for checking setup instructions against source and provider documentation.

The [README](README.md) includes local commands, a demo walkthrough, architecture diagram, API routes, exact free-service setup, privacy boundaries and an explicit screenshot placeholder. GitHub connector reads checked the repository tree and file hashes after editor commits. No screenshots or live links were fabricated.

### 7. Ship

**Model and effort** — Codex GPT-6 family, Medium for the Dockerfile and Blueprint, with focused review of public binding and trusted host behavior.

[Dockerfile](Dockerfile) uses a non-root user and an explicit runtime file list. [render.yaml](render.yaml) selects one free web service. Python parsed both YAML configurations and ran the actual Dockerfile startup command outside Docker with PORT=8357. A simulated Render hostname returned HTTP 200 and an unrelated host returned 400. Docker was unavailable, so the image build and Render deployment remain unverified. No paid resources, account changes or card details were used. See [Render Docker hosting](https://render.com/hosting/docker), [environment variables](https://render.com/docs/environment-variables) and [free storage limits](https://render.com/docs/free).

### 8. Automate

**Model and effort** — Codex GPT-6 family, Medium to check repeatability on a fresh hosted runner.

[CI](.github/workflows/ci.yml) runs on pushes and pull requests with read-only repository permission and a ten-minute timeout. It installs requirements on Python 3.12, runs plain pytest and checks the whole repository with Ruff. GitHub Actions recorded the [expected test-first failure](https://github.com/karthiik1/forwardfilter/actions/runs/52499634666) and the [passing implementation](https://github.com/karthiik1/forwardfilter/actions/runs/52499844518). The deadline digest remains an on-demand endpoint. There is no scheduled messaging, automatic job application or stale-row deletion.

## Shipping verification

The GitHub connector read the merge, commits, trees, blob hashes, workflow jobs and PR state. Branch creation returned HTTP 403, so the Browser plugin handled authenticated GitHub edits. Shell, Git and the staged Python environment provided a local shallow mirror with the exact GitHub commit and tree IDs. A separate git clone --no-local was checked for a clean working tree with PYTHONPATH unset. Web searches were limited to hosting and CI documentation. No Discord outreach was needed.

Clean clone at [c530a72](https://github.com/karthiik1/forwardfilter/commit/c530a72693c020112ba3fedcf0f29c8a265a1f23), Python 3.12.16, pytest 9.2.0, Ruff 0.17.8. [Hosted CI passed](https://github.com/karthiik1/forwardfilter/actions/runs/52500090383).

```text
$ pytest -q
...................................................                      [100%]
51 passed, 1 warning in 1.38s
$ ruff check .
All checks passed!
```

AnyIO's pytest plugin uses the deprecated CallSpec2 alias. The local warning remains visible. The final PR description records the rerun after this documentation change.

## Historical implementation notes

These entries describe the state and limitations at each earlier checkpoint.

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


## Step 4 — Edge cases and background link verification (2026-12-29)

Muse implemented the patch and reported the original manual checks. The comparisons below use its recorded baseline and the regression cases in `tests/test_verify.py`. Page responses in these tests are simulated.

| Case | Before | After |
| --- | --- | --- |
| Expired deadline, pressure and high salary | Muse reported 100, `CONSIDER_APPLY` | `deadline_passed`, `urgency_pressure` and `salary_bait` give 0, `DO_NOT_APPLY` |
| Official link plus a second fake link | Second link ignored | `conflicting_links` gives `VERIFY_FIRST` |
| Emoji-led WhatsApp message | Company and role missed | Extracts TCS, Java Intern, 2027 and 8.0 CGPA |
| Short link to a lookalike | Optional metadata preview refused redirects | `POST /verify` records 302 → 200, flags the lookalike and gives 0, `DO_NOT_APPLY` |
| Page evidence | Preview showed title and description without comparing details | The panel shows matches and mismatches. An official 403 gives `VERIFY_FIRST`, while a dead link gives `DO_NOT_APPLY` |

Muse also reported a TCS 403, a blocked lookalike, a Greenhouse 301 → 302 → 404, a GitLab Greenhouse company match, a mismatched page and a blocked localhost request. Codex did not repeat these live checks.

**Model and effort.** Codex (GPT-6 family) applied the patch, checked the regression cases, ran pytest and Ruff, and handled GitHub integration. The requested Astra / Medium setting fits routine integration and regression review. The runtime does not expose the exact variant or effort setting for verification. Muse’s effort setting was not recorded.

**Local checks.** Python 3.12 with pinned dependencies. `pytest -q` reported 63 passed and `ruff check .` reported All checks passed!

## Hiring headers, payment requests and reachable forms — 2026-12-29

[PR #5](https://github.com/karthiik1/forwardfilter/pull/5) merged into main as `6615e743ecf677b2e9683b417a495566da991061` from `fix/forward-company-payment`. The base was `622bae2`.

**Model and effort.** Codex (GPT-6 family) handled reproduction, implementation, testing, review, deployment and documentation. Karthik requested GPT-6.3 Astra / Medium because a focused parser change with deterministic regression tests needs limited investigation. The runtime did not expose the exact variant or effort setting for independent confirmation.

**Before and after.** Karthik reported that Microsoft displayed as “URGENT · 🚨” with no separate fee warning despite a correct 0 / DO_NOT_APPLY. It now shows Microsoft and Software Engineer Interns, plus a ₹999 payment request that independently vetoes applying. NexaAI displayed the role line in place of the company. It now shows NexaAI Labs. The original form's 404 still vetoes applying. The existing verifier already treated a reachable form's content mismatch as a warning. The new tests cover both outcomes and the parser now flags a listed Gmail contact even with the sender field empty.

**Tests.** The original 63 passed and 10 new cases initially failed. After the fix, local pytest passed 73/73 in 0.86s, [PR CI](https://github.com/karthiik1/forwardfilter/actions/runs/52538051568) passed 73/73 in 0.97s and [main CI](https://github.com/karthiik1/forwardfilter/actions/runs/52538206372) passed 73/73 in 0.80s. Ruff reported “All checks passed!” on all three runs.

**Live retest.** Render still listed only the prior deploy after merge. A manual deployment of main (`dep-dcprvb59fdbs73comok0`) checked out `6615e74` and went live. The [hosted UI](https://forwardfilter.onrender.com/) used 2027, CGPA 8.75, Python and Java, with sender blank. The first two messages are the exact fixtures in `tests/test_parser.py`. Only the application URL changed for the third run. Results below include background verification.

| Forward | Company | Score | Action | Flags | Link verdict |
| --- | --- | ---: | --- | --- | --- |
| Microsoft | Microsoft | 0 | DO_NOT_APPLY | non_official_sender, salary_bait, urgency_pressure, payment_request (₹999), apply_domain_mismatch, lookalike_domain, conflicting_links, link_dead | dead, DNS failure (gaierror), no HTTP status |
| Original startup | NexaAI Labs | 0 | DO_NOT_APPLY | non_official_sender, form_only_link, link_dead | dead, HTTP 404 |
| Reachable form | NexaAI Labs | 100 | VERIFY_FIRST | non_official_sender, form_only_link, link_details_mismatch | form_only, HTTP 200 |

The public sample form was used only as a ForwardFilter link target. Its input and final URL were identical, with no redirects. No form was filled or submitted. The title “Understanding Different Question Types in Google Forms” matched neither the company nor the role. The score measures profile fit and does not authenticate the posting.

`https://docs.google.com/forms/d/e/1FAIpQLSciCcNILfeSdgUavm_GYuCFE_G8InD1YVkIWAiTU_B3-l9AkA/viewform`
