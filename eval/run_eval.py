"""Run the 50-forward labeled eval against a ForwardFilter API."""

import json
import os
import urllib.error
import urllib.request

API = os.environ.get("FORWARDFILTER_API", "https://forwardfilter.onrender.com/analyze")
HERE = os.path.dirname(__file__)


def main():
    with open(os.path.join(HERE, "dataset.jsonl")) as handle:
        rows = [json.loads(line) for line in handle]
    results = []
    for case in rows:
        body = json.dumps({"text": case["text"],
                           "sender_domain": case["sender_domain"],
                           "profile": case["profile"]}).encode()
        request = urllib.request.Request(
            API, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                out = json.loads(response.read())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            out = {"error": str(error)}
        action = str(out.get("action") or "")
        flagged = action == "DO_NOT_APPLY"
        correct = flagged if case["label"] == "fake" else not flagged
        results.append({"id": case["id"], "label": case["label"],
                        "source_type": case["source_type"], "action": action,
                        "score": out.get("fit_score"), "flagged_fake": flagged,
                        "correct": correct, "flags": out.get("scam_flags", [])})
    tp = sum(r["label"] == "fake" and r["flagged_fake"] for r in results)
    fn = sum(r["label"] == "fake" and not r["flagged_fake"] for r in results)
    fp = sum(r["label"] == "legit" and r["flagged_fake"] for r in results)
    tn = sum(r["label"] == "legit" and not r["flagged_fake"] for r in results)
    summary = {"n": len(results), "accuracy": (tp + tn) / len(results),
               "TP_fake_caught": tp, "FN_fake_missed": fn,
               "FP_legit_flagged": fp, "TN_legit_passed": tn,
               "precision": tp / (tp + fp) if tp + fp else 0,
               "recall_fake": tp / (tp + fn) if tp + fn else 0}
    print(json.dumps(summary, indent=2))
    with open(os.path.join(HERE, "results.json"), "w") as handle:
        json.dump({"summary": summary, "results": results}, handle, indent=2)


if __name__ == "__main__":
    main()
