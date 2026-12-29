"""Run with python -m eval.score from the repository root."""
import json
from collections import Counter
from datetime import date
from pathlib import Path
from unittest.mock import patch

from parser import Profile, parse_forward


class Snapshot(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 29)


def score(name):
    rows = Path(__file__).with_name(name).read_text(encoding="utf8").splitlines()
    counts = Counter()
    errors = []
    with patch("parser.date", Snapshot):
        for line in rows:
            row = json.loads(line)
            result = parse_forward(row["text"], row.get("sender_domain"),
                                   profile=Profile(**row.get("profile", {})))
            blocked = result["action"] == "DO_NOT_APPLY"
            correct = blocked == (row["label"] == "fake")
            counts[("T" if correct else "F") + ("P" if blocked else "N")] += 1
            if not correct:
                errors.append((row["id"], result["scam_flags"]))
    return counts, errors


if __name__ == "__main__":
    for name in ("heldout_dataset.jsonl", "dataset.jsonl"):
        print(name, score(name))
