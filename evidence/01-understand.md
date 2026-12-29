# Stage 1 — Understand (started 2026-12-29)

## Problem diary
Job opportunities arrive as WhatsApp/Telegram forwards, LinkedIn/Instagram posts and unsolicited mails. The pain: duplicates, expired links, wrong-batch postings, CGPA cutoffs buried in text, and scam-pattern mails that look like shortlists. Checking each one manually eats time; applying blindly wastes applications and risks reapply locks.

User story: As a job seeker, I paste a forward or mail text and immediately see parsed fields, eligibility, scam flags and a fit score, so I only spend time on real, eligible openings.

Target: 20 real samples logged here in week 1 (redact phone numbers and personal details), each becoming a parser golden test. Progress: 1 / 20.

## Sample #1 — "TATA shortlisted" mail (redacted)
Received 2026-12-28. Sender: info@foundjobs.in (not a Tata domain). Subject pattern: "Action Required: You've Been Selected - Schedule Your Interview Now | Your Application has been shortlisted". Claims: shortlisted at "TATA", salary up to ₹15.7 LPA, complete your full profile or HR may cancel. Recipient details redacted.

### Red flags
- Sender domain is foundjobs.in, not tata.com / tcs.com / any Tata company domain
- No specific Tata company, no role title, no job ID, no location, no interview date/time
- Generic "Dear Candidate" — no name, no reference to an application actually submitted
- Big salary number up front (₹15.7 LPA) with zero role detail
- Pressure + data-harvest pattern: complete your full profile or the shortlist may be cancelled
- "To Apply Click Here" tracking link instead of an official careers page

Verdict: unverified / likely spam-scam pattern. Do not click, do not fill the profile, do not pay anything. Verify only via the official careers page.

### Golden expected output (parser test case #1)
```json
{
  "company_claimed": "TATA (entity unspecified)",
  "role": null,
  "sender_domain": "foundjobs.in",
  "official_domain_match": false,
  "batch": null, "cgpa_cutoff": null, "deadline": null, "job_id": null,
  "scam_flags": ["non_official_sender", "no_role_or_job_id", "generic_greeting", "salary_bait", "profile_completion_pressure", "tracking_apply_link"],
  "eligibility": "unknown — cannot verify",
  "fit_score": 0,
  "action": "DO_NOT_APPLY — verify on official careers page only"
}
```

## Pain log
- 2026-12-28: Sample #1 landed the day before building started — a fake-looking shortlist that could have cost profile data or worse if acted on.
- Recurring: same opening forwarded in multiple groups; batch/CGPA eligibility only visible after opening the link; deadlines missed because forwards have no structure.

## Scope decision from Understand
MVP in/out is frozen in PLAN.md. No auto-apply, no scraping — user pastes content, tool advises with reasons.
