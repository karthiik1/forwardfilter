# ForwardFilter

[**Open the live demo**](https://forwardfilter.onrender.com/) · [Evidence pack](EVIDENCE_PACK.md) · [CI runs](https://github.com/karthiik1/forwardfilter/actions/workflows/ci.yml)

A forwarded internship can match your skills and still ask for money.<br>
Paste the message and add your graduation year, CGPA and skills.<br>
ForwardFilter checks eligibility, suspicious wording and the destination of the application link.<br>
A 100-point fit can still mean **VERIFY_FIRST**. The warning list explains why.<br>
Save a listing to catch reposts, check deadlines or export a CSV. You decide whether to apply.

## Screenshot and mixed-language review

[Open ForwardFilter](https://forwardfilter.onrender.com/) · [Watch the SVG demo](docs/assets/demo.svg) · [First unseen evaluation and replay](eval/HELDOUT_REPORT.md)

1. Remove personal data. Select English for Romanized text, English + తెలుగు or English + हिन्दी.
2. Choose a PNG, JPEG or WebP up to 8 MB, or paste an image into the forward form. The browser resizes it and sends grayscale pixels to this app's Tesseract process. Images are processed in memory with no third-party OCR API.
3. Correct the extracted message, especially numbers and URLs. Review your profile, then choose **Analyze forward**. If OCR fails, paste plain text. Analyze sends reviewed text to the server and may check public links.

Try **Ventane apply cheyandi. Deposit kattandi** or **अभी आवेदन करें। शुल्क जमा करें**. Check for a payment warning and DO_NOT_APPLY. A deadline or urgency alone does not establish fraud.

The first unseen synthetic run scored **30/50**. After fixing general patterns, both 50-row sets pass as regression tests. The second score includes examples that informed the fixes.

Docker installs Tesseract and the English, Telugu and Hindi data. For a local Debian install use `sudo apt-get install tesseract-ocr tesseract-ocr-tel tesseract-ocr-hin fonts-dejavu-core`. Install Pillow in your test environment for generated screenshots. OCR is optional for text-only use. Run `python -m eval.score` for the pinned comparison.

## 60-second demo

[Watch the screenshot loop](docs/assets/demo.svg) · [50-forward evaluation](eval/EVAL_REPORT.md) · The SVG is a 10.5-second loop. The MP4 upload was blocked by Chrome extension file access.

**Live regression check · 29 December 2026**

[v1.0 release](https://github.com/karthiik1/forwardfilter/releases/tag/v1.0) · [PR #9](https://github.com/karthiik1/forwardfilter/pull/9) · [51eacc5](https://github.com/karthiik1/forwardfilter/commit/51eacc5ad79e86c8aa42a29a0ad9e34d08130447) · [Main CI](https://github.com/karthiik1/forwardfilter/actions/runs/52563248021)

The same 50 labeled forwards went to `POST /analyze` before and after deployment. Accuracy rose from **86% (43/50, FP 0, FN 7)** to **100% (50/50, FP 0, FN 0)**. All 50 returned decisions in each run. The check counts DO_NOT_APPLY as blocked and VERIFY_FIRST as unblocked. These examples guided tuning, so the result cannot predict accuracy on new messages.

Use fictional data. Analyze sends the forward to the server and checks the application URL. Each sample replaces the form, including the profile.

| Time | Clicks | What to show |
|---|---|---|
| 0–20 s | **Scam sample** → **Analyze forward** | Microsoft, 0, DO_NOT_APPLY. Point to the ₹999 payment request, imitation domain and final URL. |
| 20–40 s | **Startup form sample** → **Analyze forward** | NexaAI Labs, 100, VERIFY_FIRST. The public example form answered HTTP 200 but its title did not support the job. Never enter information there. |
| 40–60 s | **Hidden-text sample** → **Analyze forward** | The recommendations contain a concealed selection story. No employer or role identified, 0, VERIFY_FIRST. Check the original platform. |

Allow extra time if Render is waking up. After the page loads, analysis retries transient errors twice. Use **Retry analysis** if the server is still unavailable. External link results can change.

| Fee scam | Reachable form and evidence | Concealed claim |
|---|---|---|
| ![Microsoft fee veto](docs/assets/scam.svg) | ![Form with a mismatched page title](docs/assets/startup.svg) | ![Hidden selection claim](docs/assets/hidden.svg) |

[10.5-second screenshot loop](docs/assets/demo.svg) · [Mobile review at 390 px](docs/assets/mobile.svg)

These are captures of the deployed review panel. The SVG files contain the browser JPEGs or a three-frame GIF. The loop cycles through results without simulating any clicks.

## Architecture

```mermaid
flowchart TD
    UI["Browser UI"] --> A["FastAPI POST /analyze"]
    A --> R["Offline parser and eligibility rules"]
    R --> F["Initial fit and warnings"]
    F --> V["UI calls POST /verify"]
    V --> H["HTTPS fetcher with SSRF checks"]
    H --> E["Final verdict and page evidence"]
    E --> S["User chooses Save"]
    S --> T["POST /tracker recomputes offline snapshot"]
    T --> DB["SQLite"]
    DB --> D["Digest and CSV"]
    CI["GitHub Actions"] --> Q["pytest and Ruff"]
    Q --> M["Reviewed merge to main"]
    M --> P["Manual Docker deploy on Render"]
    P --> UI
```

The score gives 30 points each for matching batch and CGPA, plus 40 for a skill match. Unknown criteria earn no points. An eligibility failure or a veto resets the score to zero. The tracker recomputes the offline analysis, so stored scores may differ from the live link verdict.

## Edge cases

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

### Forward regressions

| Forward | Before or risk | Verified outcome | Evidence |
|---|---|---|---|
| Microsoft | Urgency banner mistaken for employer, fee missing | Microsoft, ₹999 payment warning, 0 DO_NOT_APPLY | Live |
| NexaAI original | Role mistaken for company | NexaAI Labs, 404, 0 DO_NOT_APPLY | Live on PR #5 |
| NexaAI public sample form | A reachable form could be mistaken for employer proof | 200, 100 VERIFY_FIRST, mismatch warning | Live |
| Unstop-style recommendations | Comment narrates selection and onboarding | No identified job, 0 VERIFY_FIRST | Live and golden |
| Telegram in Telugu, English and Hindi | Buried batch missed | Mana Labs, Python Intern, 2027, shortened link flagged. Offline VERIFY_FIRST, live 404 → DO_NOT_APPLY | Live and golden |
| CloudFern with company email and Lever | Unlisted startup | Python Intern, 2027, VERIFY_FIRST, no scam flags | Golden |
| Expired official-looking TCS | Otherwise eligible | Java Intern, 2027, deadline_passed, 0 DO_NOT_APPLY | Golden |
| CloudFern repost | Stipend, date and UTM change | Python Intern, 2027, tracking warning, VERIFY_FIRST. Second save rejected, original deadline retained | Golden and SQLite |
| BrightPath | Certificate fee after placement missed | Java Intern, 2027, payment_request, 0 DO_NOT_APPLY | Golden |

[Golden tests](tests/test_parser.py) use synthetic examples or redacted reconstructions. These checks demonstrate specific decisions. They do not estimate real-world accuracy.

## Run locally

Use Python 3.12 from the repository root. On macOS or Linux run the following commands.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [ForwardFilter](http://127.0.0.1:8000/). Install Node.js 20 or newer for the JavaScript retry test. Without Node, pytest explicitly skips that test.

```sh
pytest -q
ruff check .
```

## Deployment and automation

[Render Blueprint](render.yaml) uses the Dockerfile and a health check at `/health`. Automatic deployments are off. After CI succeeds and the PR merges, choose **Manual Deploy → Deploy latest commit** on the service, check the commit SHA in the log and repeat the three demo cases.

[GitHub Actions](.github/workflows/ci.yml) runs the suite and Ruff on pushes and pull requests. Monday at 04:17 UTC the scheduled job also reruns the [deadline boundary test](tests/test_api.py) against a temporary SQLite database. It sends no messages, accesses no live tracker, writes no repository data and deploys nothing. The job has read-only repository access and a ten-minute timeout.

The Dockerfile runs Uvicorn as a non-root user on `0.0.0.0` and reads `PORT` (default 10000). Render supplies `RENDER_EXTERNAL_HOSTNAME`. For another HTTPS proxy, set `FORWARDFILTER_HOST` to one exact DNS hostname without scheme, port or wildcard. This overrides the Render hostname. Without either variable, only localhost and 127.0.0.1 are trusted. Keep the local server on loopback.

## Privacy and limits

- **Local** uses one unauthenticated tracker. Set `FORWARDFILTER_DB` before startup to override `forwardfilter.sqlite3`. Anyone with access to this service can read or delete its rows.
- **Hosted demo** sends the message and profile to the server. Use fictional inputs only. A random Secure, HttpOnly session cookie selects a separate SQLite file per browser session. This is a demo without accounts or recovery. Clearing the cookie loses access but does not erase the server file. Delete saved entries explicitly. [Free storage is temporary](https://render.com/docs/free) and can disappear on sleep, restart or redeploy. The first request after idle time can be slow.
- Saved snapshots include extracted fields, sender domain, URL, flags and scores. The app does not save the original message or profile as separate fields. Avoid credentials and private data, including URL tokens. Treat CSV exports as private. Hosted URL previews are disabled.
- No scraping, automatic applications, or scheduled outreach. Scores use text and domain heuristics plus background link verification; a 403 bot block is reported as unverifiable, not dead. Check the original listing independently.
- A form title mismatch is a warning. A 404 or network failure can mark the link dead even if the failure is temporary. A matching hostname or job description is not proof of authenticity.
- Hidden-text checks recognize comments, some explicitly hidden HTML blocks and marked text. They do not render CSS, detect hidden image layers or recover text stripped by the clipboard.
- The verifier checks public destinations on each hop. With a configured proxy the fallback checks DNS separately and relies on that proxy for the actual connection. Treat the service as a demo, not an unrestricted network gateway.

## API

[Interactive API docs](http://127.0.0.1:8000/docs) are available while the server runs.

```sh
curl -X POST http://127.0.0.1:8000/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text":"Company: TCS\nRole: Java Intern\nBatch: 2027\nCGPA: 8.5\nApply: https://careers.tcs.com/jobs/123","sender_domain":"tcs.com","profile":{"batch":2027,"cgpa":9,"skills":["Java"]}}'
```

| Route | Behavior |
| --- | --- |
| GET /health | Service status |
| POST /analyze | Offline parser. Omitted profile fields stay unknown. |
| POST /verify | Analyze, then verify the apply link in the background: redirect resolution with SSRF checks (HTTPS only, public IPs only, no credentials/cookies, max 5 hops, capped body, timeout), final-domain verdict (official / ATS such as Greenhouse, Lever, Workday, SmartRecruiters / lookalike / form-only / shortener / mismatch / dead / unverifiable), and page title/text matched against company, role, job ID and deadline. Returns the analysis plus `link_verification` evidence; dead, lookalike and domain-mismatched links veto to `DO_NOT_APPLY`. The UI runs this automatically after Analyze and shows the evidence. |
| POST /tracker | Same body as analysis. Recomputes the result and saves a snapshot. Returns 201 or 409 on duplicate. |
| GET /tracker | Saved rows, newest first |
| DELETE /tracker/{id} | Removes one row, returning 204 or 404 |
| GET /tracker.csv | Downloads CSV with spreadsheet formula prefixes escaped |
| GET /digest?days=7 | Sorted deadlines from the server's local date through day 7 inclusive. Accepts 0–365. |
| POST /metadata | Local-only preview with JSON body `{"url":"https://careers.example.org/job/123"}`. Returns a page title and description. |

Either a normalized link or the combination of company and role identifies a duplicate. The latter folds case and whitespace and can group separate openings for the same role. URL keys normalize the host, default port, trailing slash and query order, removing fragments, UTM parameters, gclid and fbclid. Supply a link or both company and role to save.

The digest understands YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY and dates such as 15 Jan 2027 or 15 January 2027. Unrecognized dates remain visible in the tracker. There are no scheduled messages.

Both automatic verification and the optional preview contact the pasted host, which can observe the request. Use public links only. The optional preview accepts HTTPS on port 443 with a public IPv4 DNS answer, pins the checked address, rejects redirects and compressed content, and limits HTML to 256 KiB and network time to five seconds. Messaging and LinkedIn domains are blocked. It never logs in, executes page scripts or fetches subresources.
