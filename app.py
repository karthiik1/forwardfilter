"""ForwardFilter local API and session-scoped hosted demo."""

import asyncio
import subprocess
import hashlib
import os
import re
import secrets
import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from metadata import preview
from parser import Profile, parse_forward
from tracker import Tracker, export
from verify import apply_verification, verify_link


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Candidate(Input):
    batch: int | None = Field(None, ge=1900, le=2100)
    cgpa: float | None = Field(None, ge=0, le=10)
    skills: list[Annotated[str, Field(min_length=1, max_length=64)]] = Field(
        default_factory=list, max_length=50
    )


class Forward(Input):
    text: str = Field(min_length=1, max_length=12000)
    sender_domain: str | None = Field(None, max_length=320)
    profile: Candidate = Field(default_factory=Candidate)

    def analyze(self):
        p = self.profile
        return parse_forward(
            self.text,
            self.sender_domain,
            profile=Profile(p.batch, p.cgpa, tuple(p.skills)),
        )


class Link(Input):
    url: str = Field(min_length=1, max_length=2048)


def create_app(path=None):
    path = Path(path or os.getenv("FORWARDFILTER_DB", "forwardfilter.sqlite3"))
    host = (
        os.getenv("FORWARDFILTER_HOST") or os.getenv("RENDER_EXTERNAL_HOSTNAME") or ""
    ).lower()
    allowed = ["localhost", "127.0.0.1"]
    if host:
        if not re.fullmatch(r"[a-z0-9.-]+", host):
            raise ValueError("Expected one hostname without a scheme, port or wildcard")
        allowed.append(host)
    api = FastAPI(title="ForwardFilter")
    api.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed, www_redirect=False)

    @api.exception_handler(RequestValidationError)
    async def invalid_input(request, exc):
        return JSONResponse({"detail": "Check the message and profile fields and try again."},
                            status_code=422)

    @api.exception_handler(Exception)
    async def unavailable(request, exc):
        return JSONResponse({"detail": "Server temporarily unavailable. Please try again."},
                            status_code=500)

    cookie = "__Host-forwardfilter"

    def tracker(request: Request):
        if not host:
            return Tracker(path)
        token = request.cookies.get(cookie, "")
        if not re.fullmatch(r"[0-9a-f]{64}", token):
            raise HTTPException(
                403, "Open the demo homepage with cookies enabled first."
            )
        # Avoid using a raw cookie as a filename or storing the bearer token.
        key = hashlib.sha256(token.encode()).hexdigest()
        session_path = path.with_name(f"{path.stem}-{key}.sqlite3")
        # A visit alone should not create a permanent file.
        if request.method != "POST" and not session_path.exists():
            return Tracker(":memory:")
        return Tracker(session_path)

    ocr_slot = asyncio.Lock()

    @api.post("/ocr")
    async def extract(request: Request, width: int, height: int, lang: str = "eng"):
        """Accept one bounded grayscale raster, never a user-supplied filename."""
        size = width * height
        if (not 1 <= width <= 2400 or not 1 <= height <= 2400 or size > 3200000
                or lang not in {"eng", "eng+tel", "eng+hin"}
                or request.headers.get("content-type") != "application/octet-stream"):
            raise HTTPException(400, "Invalid screenshot format or size")
        if ocr_slot.locked():
            raise HTTPException(429, "OCR busy. Please retry shortly.")
        async with ocr_slot:
            pixels = bytearray()
            try:
                async with asyncio.timeout(15):
                    async for chunk in request.stream():
                        if len(pixels) + len(chunk) > size:
                            raise HTTPException(413, "Screenshot too large")
                        pixels.extend(chunk)
            except TimeoutError:
                raise HTTPException(408, "Upload timed out")
            if len(pixels) != size:
                raise HTTPException(400, "Incomplete screenshot")
            raster = f"P5\n{width} {height}\n255\n".encode() + pixels
            try:
                result = await asyncio.to_thread(
                    subprocess.run,
                    ["tesseract", "stdin", "stdout", "-l", lang, "--psm", "6"],
                    input=raster, capture_output=True, timeout=18, check=True,
                )
            except (OSError, subprocess.SubprocessError):
                raise HTTPException(503, "OCR unavailable. Paste the message as text.")
            message = result.stdout.decode("utf8", errors="replace").strip()
            if not message or len(message) > 12000:
                raise HTTPException(422, "Crop to readable text and try again.")
            return JSONResponse({"text": message}, headers={"Cache-Control": "no-store"})

    @api.get("/", include_in_schema=False)
    def home(request: Request):
        page = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
        if host:
            page = page.replace("Local workspace", "Hosted demo · Temporary tracker")
            page = page.replace(
                "Analysis runs locally.",
                "Use synthetic data only. Analysis runs on the server.",
            )
            page = page.replace("<details>", "<details hidden>")
        response = HTMLResponse(
            page,
            headers={
                "Cache-Control": "no-store",
                "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
            },
        )
        if host and not re.fullmatch(r"[0-9a-f]{64}", request.cookies.get(cookie, "")):
            response.set_cookie(
                cookie,
                secrets.token_hex(32),
                secure=True,
                httponly=True,
                samesite="strict",
            )
        return response

    @api.get("/health")
    def health():
        return {"status": "ok"}

    @api.post("/analyze")
    def analyze(body: Forward):
        return body.analyze()

    @api.post("/verify")
    async def verify(body: Forward):
        """Analyze, then verify the apply link in the background.

        Resolves redirects SSRF-safely, classifies the final domain
        (official/ATS/lookalike/form/shortener/mismatch/dead) and matches
        page title/text against the forward's company/role/job ID.
        """
        analysis = body.analyze()
        evidence = await verify_link(analysis)
        return apply_verification(analysis, evidence)

    @api.post("/metadata")
    async def metadata(body: Link):
        if host:
            raise HTTPException(403, "URL previews are available locally only.")
        return await preview(body.url)

    @api.post("/tracker", status_code=201)
    def save(body: Forward, db: Annotated[Tracker, Depends(tracker)]):
        try:
            return db.save(body.analyze())
        except sqlite3.IntegrityError:
            raise HTTPException(
                409, "This link or company and role is already saved."
            ) from None
        except ValueError:
            raise HTTPException(
                422, "Include a valid link or a company and role."
            ) from None

    @api.get("/tracker")
    def jobs(db: Annotated[Tracker, Depends(tracker)]):
        return db.jobs()

    @api.delete("/tracker/{job_id}", status_code=204)
    def delete(job_id: int, db: Annotated[Tracker, Depends(tracker)]):
        if not 0 < job_id < 2**63 or not db.delete(job_id):
            raise HTTPException(404, "Job not found.")

    @api.get("/tracker.csv")
    def csv_download(db: Annotated[Tracker, Depends(tracker)]):
        return Response(
            export(db.jobs()),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="forwardfilter.csv"'},
        )

    @api.get("/digest")
    def digest(
        db: Annotated[Tracker, Depends(tracker)], days: int = Query(7, ge=0, le=365)
    ):
        return db.digest(days)

    return api


app = create_app()
