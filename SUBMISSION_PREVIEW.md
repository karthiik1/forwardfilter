# ForwardFilter • GFG submission preview

**Draft for Karthik’s review. No form submission.**

## Proposed project description

Students receive forwarded internship notices in group chats, often as screenshots. ForwardFilter reads an image or pasted message, lets the student correct the text and checks eligibility, payment demands and suspicious application links. It explains why a promising role may still warrant caution. Students can save listings, find duplicates and review deadlines.

## Suggested 60-second walkthrough

- **0–20 seconds** — Paste a fictional screenshot saying “Ventane apply cheyandi. Deposit kattandi.” Review OCR output and choose Analyze. Show the payment and urgency flags.
- **20–40 seconds** — Try the startup sample. Explain why a reachable form still needs verification.
- **40–60 seconds** — Open the held-out report. The first test caught only 6 of 25 risky forwards. Show the false positive, rule changes and the two regression checks.

## Review checklist

- [x] [Live app](https://forwardfilter.onrender.com/) and [repository](https://github.com/karthiik1/forwardfilter)
- [x] [Lifecycle evidence](EVIDENCE_PACK.md) and [application CI](https://github.com/karthiik1/forwardfilter/actions/runs/52567773889)
- [x] [Frozen data](eval/heldout_dataset.jsonl) and [results](eval/HELDOUT_REPORT.md) distinguish first use from retesting
- [x] [SVG demo](docs/assets/demo.svg) and [v1.0](https://github.com/karthiik1/forwardfilter/releases/tag/v1.0) show the earlier release. Current OCR is on main and live.
- [ ] Confirm the event accepts an SVG or provide the MP4 if required. Chrome blocked file access.
- [ ] Review the final wording, participant details and any event-specific fields before submitting separately.

Use only fictional screenshots. OCR runs on the app server. A high fit score cannot authenticate a job. No claim of 100% real-world detection.
