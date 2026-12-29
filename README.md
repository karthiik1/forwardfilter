# ForwardFilter

[![CI](https://github.com/karthiik1/forwardfilter/actions/workflows/ci.yml/badge.svg)](https://github.com/karthiik1/forwardfilter/actions/workflows/ci.yml)

Review a pasted job forward, compare it with your profile and track deadlines in a local SQLite database. The app gives advisory scores and warning signs. It cannot authenticate a sender, confirm eligibility or apply for a job.

## Demo

**Live URL pending.** The repository includes a [Render Blueprint](render.yaml). No deployed URL has been verified. After deployment, use the HTTPS address shown in the Render dashboard and check the service at `/health`.

1. Choose **Official-looking sample** and **Analyze forward**. The synthetic TCS example scores 100 with its prefilled profile. Change the graduation year to 2026 and analyze again to see the score fall to zero.
2. Choose **Scam sample** and analyze. The reconstructed TATA claim returns `DO_NOT_APPLY`, zero and six flags. Neither example establishes anything about a real employer or applicant.
3. **Save to tracker** stores a snapshot. Try saving the same listing again after reanalysis to see duplicate detection, then export the CSV or delete the row.

**Screenshots pending.** Add the two review states and a populated tracker here after capturing the running demo with synthetic data only.

## Run locally

Use Python 3.12 from the repository root. On macOS or Linux run the following commands.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [ForwardFilter](http://127.0.0.1:8000/) and follow the demo above. Both sample buttons replace the message and profile. Pasting or saving text never opens its links.

## Deploy to Render Free

Use a free Render account with access to this repository. [Render Docker hosting](https://render.com/hosting/docker) and [Blueprint instructions](https://render.com/docs/infrastructure-as-code) describe the setup. Stop if asked for a card, an upgrade or any payment.

1. After merging the shipping PR, sign in to [Render](https://dashboard.render.com/) and select **New → Blueprint**. Connect `karthiik1/forwardfilter`, name the Blueprint `forwardfilter`, select `main` and leave the path as `render.yaml`.
2. Review the proposed resources. Expect one **Free** Docker web service with health check `/health`, no disk and no paid add-ons. Select **Deploy Blueprint** only if these match.
3. Wait for **Live**, open the assigned HTTPS URL and verify that `/health` returns `{"status":"ok"}`. Open the homepage first to establish a demo session. Exercise both samples and check that a different browser session has an empty tracker.
4. The Blueprint turns off automatic service deploys for code pushes. Use **Manual Deploy → Deploy latest commit** for subsequent code updates. Changes to the Blueprint itself can be synced separately.

To test this branch before a merge, use **New → Web Service**, connect the same repository, choose `mvp/step-3-ship`, Docker, the root Dockerfile and Free. Set the health check to `/health` and turn auto-deploy off. Use only one deployment method.

The Dockerfile runs Uvicorn as a non-root user on `0.0.0.0` and reads `PORT` (default 10000). Render supplies `RENDER_EXTERNAL_HOSTNAME`. For another HTTPS proxy, set `FORWARDFILTER_HOST` to one exact DNS hostname without scheme, port or wildcard. This overrides the Render hostname. Without either variable, only localhost and 127.0.0.1 are trusted. Keep the local server on loopback.

## Architecture

```mermaid
flowchart TD
    A["Static HTML and JavaScript"] --> B["FastAPI and host validation"]
    B --> C["Offline parser and profile scoring"]
    C --> D["Explicit save"]
    D --> E["SQLite snapshots"]
    E --> F["Tracker, CSV and deadline digest"]
    B --> G["Local-only HTTPS metadata preview"]
```

## Privacy and limits

- **Local** uses one unauthenticated tracker. Set `FORWARDFILTER_DB` before startup to override `forwardfilter.sqlite3`. Anyone with access to this service can read or delete its rows.
- **Hosted demo** sends the message and profile to the server. Use fictional inputs only. A random Secure, HttpOnly session cookie selects a separate SQLite file per browser session. This is a demo without accounts or recovery. Clearing the cookie loses access but does not erase the server file. Delete saved entries explicitly. [Free storage is temporary](https://render.com/docs/free) and can disappear on sleep, restart or redeploy. The first request after idle time can be slow.
- Saved snapshots include extracted fields, sender domain, URL, flags and scores. The app does not save the original message or profile as separate fields. Avoid credentials and private data, including URL tokens. Treat CSV exports as private. Hosted URL previews are disabled.
- No scraping, automatic applications, or scheduled outreach. Scores use text and domain heuristics plus background link verification; a 403 bot block is reported as unverifiable, not dead. Check the original listing independently.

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
| POST /verify | Analyze, then verify the apply link in the background: SSRF-safe redirect resolution (HTTPS only, public IPs only, no credentials/cookies, max 5 hops, capped body, timeout), final-domain verdict (official / ATS such as Greenhouse, Lever, Workday, SmartRecruiters / lookalike / form-only / shortener / mismatch / dead / unverifiable), and page title/text matched against company, role, job ID and deadline. Returns the analysis plus `link_verification` evidence; dead, lookalike and mismatched links veto to `DO_NOT_APPLY`. The UI runs this automatically after Analyze and shows the evidence. |
| POST /tracker | Same body as analysis. Recomputes the result and saves a snapshot. Returns 201 or 409 on duplicate. |
| GET /tracker | Saved rows, newest first |
| DELETE /tracker/{id} | Removes one row, returning 204 or 404 |
| GET /tracker.csv | Downloads CSV with spreadsheet formula prefixes escaped |
| GET /digest?days=7 | Sorted deadlines from the server's local date through day 7 inclusive. Accepts 0–365. |
| POST /metadata | Local-only preview with JSON body `{"url":"https://careers.example.org/job/123"}`. Returns a page title and description. |

Either a normalized link or the combination of company and role identifies a duplicate. The latter folds case and whitespace and can group separate openings for the same role. URL keys normalize the host, default port, trailing slash and query order, removing fragments, UTM parameters, gclid and fbclid. Supply a link or both company and role to save.

The digest understands YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY and dates such as 15 Jan 2027 or 15 January 2027. Unrecognized dates remain visible in the tracker. There are no scheduled messages.

The optional preview contacts the pasted host, which can observe the request. Use public links only. It accepts HTTPS on port 443 with a public IPv4 DNS answer, pins the checked address, rejects redirects and compressed content, and limits HTML to 256 KiB and network time to five seconds. Messaging and LinkedIn domains are blocked. It never logs in, executes page scripts or fetches subresources.

## Check the build

```sh
pytest -q
ruff check .
```

GitHub Actions runs the same commands on pushes and pull requests using Python 3.12. Tests use temporary databases and simulated metadata responses. The TATA reconstruction and synthetic examples are parser regression cases only.
