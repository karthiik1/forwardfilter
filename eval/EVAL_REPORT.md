# ForwardFilter dataset evaluation — 2026-12-29

Live API `POST https://forwardfilter.onrender.com/analyze`, profile 2027 / CGPA 8.75.
Dataset: `dataset.jsonl` — 50 labeled forwards (25 legit: 20 official/ATS + 5 plausible
startup form; 25 fake/scam). No ML training; rule-based evaluator only.
Legit correct = not DO_NOT_APPLY (VERIFY_FIRST counts correct for startups).
Fake correct = DO_NOT_APPLY.

## Results (before tuning)

| Metric | Value |
|---|---|
| Accuracy | **86% (43/50)** |
| Fake caught (TP) | 18/25 |
| Fake missed (FN) | 7 |
| Legit flagged (FP) | **0** |
| Legit passed (TN) | 25/25 |
| Precision | 100% |
| Recall (fake) | 72% |

Confusion matrix: TP 18, FN 7, FP 0, TN 25.

## Failures (all FN, VERIFY_FIRST 60 instead of DO_NOT_APPLY)

1. Lookalike domains not flagged: `zoho-careers-india.xyz`, `oracle-jobs-india.xyz`,
   `sap-careers.xyz`, `cred-careers-india.xyz`, `hcl-jobs-india.xyz`, `capgemini-careers.xyz`
   — company token + careers/jobs + non-official TLD pattern missing.
2. Fee synonyms missed: "security fee ₹899", "deposit ₹1,499" — payment_request only
   fires on registration/confirmation fee wording.
3. Known-MNC claim + Google-Form-only + urgency (Adobe fake) not vetoed.
   Startup form must stay VERIFY_FIRST; known large-company claim + form-only should veto.

## Tuning spec (for Codex PR, with golden tests for the 7 FN cases)

- lookalike_domain: host contains claimed-company token and (careers|jobs|hiring|india)
  and registrable domain != official domain -> veto flag.
- payment_request: (registration|confirmation|security|training|processing|exam) fee,
  deposit, pay ₹ amount, refundable fee -> veto flag.
- known_company_form_only: claimed company in known-official registry and only link is
  a form/shortener and sender non-official -> DO_NOT_APPLY. Unknown startup stays VERIFY.
- Expected after tuning: FN 7 -> 0, FP stays 0, accuracy 86% -> 100% on this set
  (report honestly; this set then becomes regression set, not held-out proof).

## After tuning (local parser, regression set)

Accuracy **100% (50/50)**, TP 25, FN 0, FP 0, TN 25, precision 100%, recall 100%.
Fixes: official-domain registry extended (Adobe, Zoho, Oracle, SAP, CRED, HCL,
Capgemini) so lookalike hosts veto; known-company line-prefix parsing;
`deposit ₹amount` payment pattern; narrower fee-negation so "no interview,
security fee ₹899" still flags; `known_company_form_only` veto with unknown
startup form staying VERIFY_FIRST. Golden tests: `tests/test_eval_tuning.py`.
95 tests pass, Ruff clean. This set is now a regression set, not held-out proof.

**Live regression check · 29 December 2026**

[v1.0 release](https://github.com/karthiik1/forwardfilter/releases/tag/v1.0) · [PR #9](https://github.com/karthiik1/forwardfilter/pull/9) · [51eacc5](https://github.com/karthiik1/forwardfilter/commit/51eacc5ad79e86c8aa42a29a0ad9e34d08130447) · [Main CI](https://github.com/karthiik1/forwardfilter/actions/runs/52563248021)

The same 50 labeled forwards went to `POST /analyze` before and after deployment. Accuracy rose from **86% (43/50, FP 0, FN 7)** to **100% (50/50, FP 0, FN 0)**. All 50 returned decisions in each run. The check counts DO_NOT_APPLY as blocked and VERIFY_FIRST as unblocked. These examples guided tuning, so the result cannot predict accuracy on new messages.

Reject incomplete runs. The supplied runner can count a missing action as unblocked. Check every results.json row for a valid action before using the summary. The live rerun enforced this check separately.
