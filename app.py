"""ForwardFilter single-user local API."""

import os
import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from metadata import preview
from parser import Profile, parse_forward
from tracker import Tracker, export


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
    db = Tracker(path or os.getenv("FORWARDFILTER_DB", "forwardfilter.sqlite3"))
    api = FastAPI(title="ForwardFilter")
    api.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )

    @api.get("/", include_in_schema=False)
    def home():
        return FileResponse(
            Path(__file__).with_name("index.html"),
            headers={
                "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"
            },
        )

    @api.get("/health")
    def health():
        return {"status": "ok"}

    @api.post("/analyze")
    def analyze(body: Forward):
        return body.analyze()

    @api.post("/metadata")
    async def metadata(body: Link):
        return await preview(body.url)

    @api.post("/tracker", status_code=201)
    def save(body: Forward):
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
    def jobs():
        return db.jobs()

    @api.delete("/tracker/{job_id}", status_code=204)
    def delete(job_id: int):
        if not 0 < job_id < 2**63 or not db.delete(job_id):
            raise HTTPException(404, "Job not found.")

    @api.get("/tracker.csv")
    def csv_download():
        return Response(
            export(db.jobs()),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="forwardfilter.csv"'},
        )

    @api.get("/digest")
    def digest(days: int = Query(7, ge=0, le=365)):
        return db.digest(days)

    return api


app = create_app()
