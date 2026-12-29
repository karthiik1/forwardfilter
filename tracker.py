"""Local SQLite tracker. Store parsed snapshots only, never the input profile."""

import csv
import io
import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import date, datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def link_key(link):
    if not link:
        return None
    url = urlsplit(link)
    if not url.hostname or url.username is not None:
        raise ValueError("Invalid link")
    port = url.port
    host = url.hostname.rstrip(".")
    if ":" in host:
        host = f"[{host}]"
    if port and port != {"http": 80, "https": 443}.get(url.scheme):
        host += f":{port}"
    params = sorted(
        (key, value)
        for key, value in parse_qsl(url.query, keep_blank_values=True)
        if not key.lower().startswith("utm_") and key.lower() not in {"gclid", "fbclid"}
    )
    return urlunsplit((url.scheme, host, url.path.rstrip("/"), urlencode(params), ""))


def deadline(value):
    for fmt in ("%Y-%m-%d", "%d %B %Y", "%d %b %Y", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value or "", fmt).date()
        except ValueError:
            continue
    return None


class Tracker:
    def __init__(self, path):
        self.path = path

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS jobs(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link TEXT UNIQUE, position TEXT UNIQUE, snapshot TEXT NOT NULL)""")
            yield db

    def save(self, job):
        link = link_key(job["apply_link"])
        pair = [
            " ".join((job[k] or "").casefold().split()) for k in ("company", "role")
        ]
        position = json.dumps(pair) if all(pair) else None
        if not link and not position:
            raise ValueError("Supply a job link or both company and role.")
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO jobs(link,position,snapshot) VALUES (?,?,?)",
                (link, position, json.dumps(job)),
            )
            return {"id": cursor.lastrowid, **job}

    def delete(self, job_id):
        with self.connect() as db:
            return db.execute("DELETE FROM jobs WHERE id=?", (job_id,)).rowcount

    def jobs(self):
        with self.connect() as db:
            rows = db.execute("SELECT id,snapshot FROM jobs ORDER BY id DESC")
            return [{"id": key, **json.loads(snapshot)} for key, snapshot in rows]

    def digest(self, days):
        today = date.today()
        upcoming = []
        for job in self.jobs():
            due = deadline(job["deadline"])
            if due and 0 <= (due - today).days <= days:
                upcoming.append(job | {"due": due.isoformat()})
        return sorted(upcoming, key=lambda job: job["due"])


def cell(value):
    if isinstance(value, list):
        value = ", ".join(map(str, value))
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export(jobs):
    columns = (
        "id",
        "company",
        "role",
        "location",
        "deadline",
        "apply_link",
        "job_id",
        "fit_score",
        "action",
        "scam_flags",
    )
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(columns)
    for job in jobs:
        writer.writerow(cell(job[key]) for key in columns)
    return output.getvalue()
