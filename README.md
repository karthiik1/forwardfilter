# ForwardFilter

Review a pasted job forward, compare it with your profile and track deadlines in a local SQLite database. The app gives advisory scores and warning signs. It cannot authenticate a sender, confirm eligibility or apply for a job.

## Run locally

Use Python 3.12 from the repository root. On macOS or Linux run the following commands.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [ForwardFilter](http://127.0.0.1:8000/), choose **Try an example**, then **Analyze forward** and **Save to tracker**. Change the graduation year to 2026 and analyze again to compare the synthetic results. The example URL is illustrative. Pasting or saving text never opens it.

The tracker is single-user with no authentication. Keep it on loopback. Set `FORWARDFILTER_DB` to choose a database file before starting the server. The default is `forwardfilter.sqlite3` in the working directory. Saved snapshots include extracted fields, sender domain, URL, flags and scores. Avoid pasting credentials, private URLs or sensitive data. Treat the database and CSV as private files.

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
| POST /tracker | Same body as analysis. Recomputes the result and saves a snapshot. Returns 201 or 409 on duplicate. |
| GET /tracker | Saved rows, newest first |
| DELETE /tracker/{id} | Removes one row, returning 204 or 404 |
| GET /tracker.csv | Downloads CSV with spreadsheet formula prefixes escaped |
| GET /digest?days=7 | Sorted deadlines from the server's local date through day 7 inclusive. Accepts 0–365. |
| POST /metadata | Explicit preview with JSON body `{"url":"https://careers.example.org/job/123"}`. Returns a page title and description. |

Either a normalized link or the combination of company and role identifies a duplicate. The latter folds case and whitespace and can group separate openings for the same role. URL keys normalize the host, default port, trailing slash and query order, removing fragments, UTM parameters, gclid and fbclid. Supply a link or both company and role to save.

The digest understands YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY and dates such as 15 Jan 2027 or 15 January 2027. Unrecognized dates remain visible in the tracker. There are no scheduled messages.

The optional preview contacts the pasted host, which can observe the request. Use public links only. It accepts HTTPS on port 443 with a public IPv4 DNS answer, pins the checked address, rejects redirects and compressed content, and limits HTML to 256 KiB and network time to five seconds. Messaging and LinkedIn domains are blocked. It never logs in, executes page scripts or fetches subresources.

## Check the build

```sh
pytest -q
ruff check .
```

Tests use temporary databases and simulated metadata responses. The TATA reconstruction and synthetic examples are parser regression cases only.
