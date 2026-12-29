import csv
import io
from datetime import date, timedelta

import httpx
import pytest

from app import create_app

pytestmark = pytest.mark.anyio
GOOD = {
    "text": """Company: TCS
Role: Java Intern
Batch: 2027
CGPA: 8.5
Apply: https://careers.tcs.com/jobs/123?id=42""",
    "profile": {"batch": 2027, "cgpa": 9, "skills": ["Java"]},
    "sender_domain": "tcs.com",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client(tmp_path):
    transport = httpx.ASGITransport(app=create_app(tmp_path / "jobs.db"))
    async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as c:
        yield c


async def test_ui_and_health(client):
    assert (await client.get("/health")).json() == {"status": "ok"}
    assert "ForwardFilter" in (await client.get("/")).text
    assert (await client.post("/analyze", json={"text": " "})).status_code == 422


async def test_profile_and_link(client):
    async def analyze(**changes):
        return (await client.post("/analyze", json=GOOD | changes)).json()

    good = await analyze()
    assert (good["fit_score"], good["action"], good["scam_flags"]) == (
        100,
        "CONSIDER_APPLY",
        [],
    )
    unknown = await analyze(profile={})
    assert (unknown["eligibility"], unknown["fit_score"]) == ("UNKNOWN", 0)
    other = await analyze(profile=GOOD["profile"] | {"batch": 2026})
    assert (other["eligibility"], other["fit_score"]) == ("INELIGIBLE", 0)
    fake = await analyze(text=GOOD["text"].replace("tcs.com", "tcs.com.fake.example"))
    assert fake["action"] == "DO_NOT_APPLY"
    assert "apply_domain_mismatch" in fake["scam_flags"]
    tata = await analyze(
        text="Dear Candidate, shortlisted at TATA, up to ₹15.7 LPA, complete your full profile"
        "\nApply: https://tracking.example/click?id=123",
        sender_domain="info@foundjobs.in",
    )
    assert (tata["fit_score"], tata["action"]) == (0, "DO_NOT_APPLY")
    assert len(tata["scam_flags"]) >= 4
    assert (await client.get("/tracker")).json() == []


async def test_tracker(client):
    saved = await client.post("/tracker", json=GOOD)
    assert saved.status_code == 201
    changed = GOOD["text"].replace("careers", "CAREERS") + "&utm_source=mail#apply"
    for text in [changed.replace("Java", "Other"), "Company: tcs\nRole: JAVA   intern"]:
        assert (await client.post("/tracker", json={"text": text})).status_code == 409
    assert (await client.get("/tracker")).json() == [saved.json()]
    url = f"/tracker/{saved.json()['id']}"
    assert (await client.delete(url)).status_code == 204
    assert (await client.delete(url)).status_code == 404
    assert (await client.post("/tracker", json=GOOD)).status_code == 201


async def test_csv(client):
    await client.post("/tracker", json={"text": "Company: =1+2\nRole: Sales, India"})
    export = await client.get("/tracker.csv")
    assert "attachment" in export.headers["content-disposition"]
    (row,) = csv.DictReader(io.StringIO(export.text))
    assert row["company"] == "'=1+2"
    assert row["role"] == "Sales, India"


async def test_digest(client):
    for i in [7, 0, -1, 8, None]:
        day = (
            (date.today() + timedelta(days=i)).strftime("%d %b %Y")
            if i is not None
            else "soon"
        )
        text = f"Company: Labs\nRole: Intern {i}\nDeadline: {day}"
        assert (await client.post("/tracker", json={"text": text})).status_code == 201
    assert [j["role"] for j in (await client.get("/digest?days=7")).json()] == [
        "Intern 0",
        "Intern 7",
    ]


@pytest.mark.parametrize(
    "host",
    [
        "127.0.0.1",
        "[::1]",
        "localhost",
        "169.254.169.254",
        "10.0.0.1",
        "telegram.org",
        "t.me",
        "chat.whatsapp.com",
        "www.linkedin.com",
        "user@jobs.example",
    ],
)
async def test_blocked_hosts(client, host):
    response = await client.post("/metadata", json={"url": f"https://{host}/jobs"})
    assert response.status_code == 422


async def test_metadata(client, monkeypatch):
    import metadata

    async def resolve(*args, **kwargs):
        return [(2, 1, 6, "", (ip, 443)) for ip in ["8.8.8.8", "192.168.0.1"]]

    monkeypatch.setattr(metadata, "resolve", resolve)
    body = {"url": "https://jobs.example/open"}
    assert (await client.post("/metadata", json=body)).status_code == 422

    async def public(*args):
        return "8.8.8.8"

    async def mock_read(url, ip):
        assert ip == "8.8.8.8"
        return '<title>Java &amp; AI</title><meta name="description" content="Intern">'

    monkeypatch.setattr(metadata, "public_ip", public)
    monkeypatch.setattr(metadata, "read_page", mock_read)
    assert (await client.post("/metadata", json=body)).json() == {
        "title": "Java & AI",
        "description": "Intern",
    }


@pytest.mark.parametrize("status,expected", [(200, 413), (302, 502), (408, 504)])
async def test_preview_limits(client, monkeypatch, status, expected):
    import metadata

    async def public(host):
        return "8.8.8.8"

    class Response:
        content_type = "text/html"

        async def __aenter__(self):
            if status == 408:
                raise TimeoutError
            self.status = status
            self.headers = {}
            self.content = self
            return self

        async def __aexit__(self, *args):
            pass

        async def iter_chunked(self, size):
            for _ in range(metadata.LIMIT // size + 1):
                yield b"x" * size

    def get(session, url, **options):
        assert url.host == "8.8.8.8"
        assert (
            options["server_hostname"] == options["headers"]["Host"] == "jobs.example"
        )
        assert options["allow_redirects"] is False
        return Response()

    monkeypatch.setattr(metadata, "public_ip", public)
    monkeypatch.setattr(metadata.aiohttp.ClientSession, "get", get)
    result = await client.post("/metadata", json={"url": "https://jobs.example/open"})
    assert result.status_code == expected


@pytest.mark.parametrize("path", ["/analyze", "/verify"])
async def test_bad_input_is_friendly_json(client, path):
    response = await client.post(path, json={"text": "", "profile": {"cgpa": 15}})
    assert response.status_code == 422
    assert response.json() == {"detail": "Check the message and profile fields and try again."}


async def test_internal_error_hides_exception(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("private text")

    monkeypatch.setattr("app.parse_forward", broken)
    transport = httpx.ASGITransport(app=create_app(tmp_path / "test.db"), raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as c:
        response = await c.post("/analyze", json=GOOD)
    assert response.status_code == 500
    assert response.json() == {"detail": "Server temporarily unavailable. Please try again."}


async def test_analyze_retries_transient_failures_only(client):
    """Run the actual page request helper with simulated proxy and network failures."""
    import asyncio
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js required for browser helper test")
    page = (await client.get("/")).text
    helper = page[page.index("async function request("):page.index("let last")]
    script = helper + """
const assert = require('node:assert/strict')
global.setTimeout = (fn, ms) => { if(ms < 10000) fn() }
let hits = 0
const html = status => new Response('<html>Waking</html>', {status})
async function check() {
  for (const status of [200, 502, 503, 504, 'timeout']) {
    hits = 0
    global.fetch = async () => {
      if (++hits === 3) return Response.json({fit_score: 100})
      if (status === 'timeout') throw new DOMException('timeout','AbortError')
      return html(status)
    }
    assert.equal((await request('/analyze', {})).fit_score, 100)
    assert.equal(hits, 3)
  }
  hits = 0
  global.fetch = async () => { hits++; return html(503) }
  await assert.rejects(request('/analyze', {}), /try again/i)
  assert.equal(hits, 3)
  await assert.rejects(request('/tracker', {}), /try again/i)
  assert.equal(hits, 4)
  global.fetch = async () => { hits++; return Response.json({detail:'Invalid'}, {status:422}) }
  await assert.rejects(request('/analyze', {}), /Invalid/)
  assert.equal(hits, 5)
}
check().catch(err => { console.error(err); process.exitCode = 1 })
"""
    await asyncio.to_thread(subprocess.run, [node, "-e", script], check=True, timeout=10)
