# AGENTS.md — ForwardFilter

## Project
Paste a WhatsApp/Telegram job forward or URL; get parsed fields, dedupe,
eligibility check, scam flags, fit score, tracker entry, deadline digest.

## Rules for Codex
- Small PRs, one issue per PR, tests before/alongside code.
- Parser changes require golden tests from sample forwards.
- Never auto-apply, never scrape WhatsApp/LinkedIn, never store credentials.
- URL fetch: timeout, size cap, block private/internal IPs (SSRF guard).
- Log model + reasoning effort + why in EVIDENCE_PACK.md for every stage task.
- Low effort: boilerplate/docs. Medium: build/test/review. High: architecture/hard debug/security only, with reason.
- Run full pytest + lint before claiming done; paste results in PR.
- Verify the file list at repo root after every web-editor commit (no nested paths).
