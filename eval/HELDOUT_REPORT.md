# What the first unseen test found

**30 of 50 correct (60%) on first use.** The parser missed 19 of 25 risky messages. It also blocked a startup that explicitly waived the security deposit. After changes, the same 50 are regression examples.

[Label freeze](https://github.com/karthiik1/forwardfilter/commit/dde603be6ac6b34f23077e6df556e17685208792) · [Messages](heldout_dataset.jsonl) · [Scorer](score.py) · [Implementation](https://github.com/karthiik1/forwardfilter/pull/12)

| Dataset and run | Accuracy | TP (blocked risky) | FP (blocked legit) | FN (missed risky) | TN (unblocked legit) |
|---|---:|---:|---:|---:|---:|
| New, first run | 30/50 (60%) | 6 | 1 | 19 | 24 |
| Original, before | 50/50 (100%) | 25 | 0 | 0 | 25 |
| New, after changes | 50/50 (100%) | 25 | 0 | 0 | 25 |
| Original, after | 50/50 (100%) | 25 | 0 | 0 | 25 |

## How to interpret the numbers

These are authored scenarios, with 15 official-style and 10 startup messages plus 25 risky or borderline requests. Labels describe whether to block given the message. Employer identity and real vacancies were never authenticated. Some rows imitate text from screenshots. The evaluation uses their text directly. Separate generated-image tests cover OCR.

The GitHub branch contained all labels before the first run. The first run used the unchanged main parser from PR #10. Both runs call parse_forward offline with the date fixed at 29 December 2026. The new set uses an empty candidate profile so a different graduation year alone cannot block a legitimate listing. The original set retains its supplied profiles and sender fields. Only DO_NOT_APPLY counts as positive. VERIFY_FIRST counts as unblocked. This measures blocking behavior, including eligibility and expiry rules, without live link checks.

- False positive on ID 21 came from the words “security deposit required” inside a denial.
- False negatives were 26–28, 30, 32–34, 36–37, 39–44 and 46–49. They included currency transfers, indirect fees, requests for secrets and code-switched instructions.
- Changes recognize local payment demands, explicit no-deposit wording, requests for secrets or gift card codes, and multilingual fields. Rules use no row IDs or employer exceptions.
- Further testing needs independently collected, consented examples. Negation spanning multiple clauses, unusual spellings, image quality and contextual warnings remain potential sources of errors.

## Replay

From the merged repository run `python -m eval.score`. To replay the baseline in a disposable checkout of the merged version, run `git show 2e9b793094ed0687ca667c8553b414283f1f59fc:parser.py > parser.py` and repeat the command. That freeze commit retains the unchanged pre-tuning parser. Restore it with `git restore parser.py` before running the full suite. CI checks both datasets on each push and pull request.
