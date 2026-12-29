"""Deterministic language, regression and real raster recognition checks."""
import asyncio
import shutil
from io import BytesIO

import httpx
import pytest

from app import app
from eval.score import score
from parser import Profile, parse_forward


@pytest.mark.parametrize("text", [
    "2029 batch | CGPA kanisam 7.2 | chivari tedi 13/07/2029 | ventane apply cheyandi",
    "2029 batch | CGPA kam se kam 7.2 | aakhri tarikh 13/07/2029 | abhi apply karo",
    "2029 బ్యాచ్ | సీజీపీఏ 7.2 | చివరి తేదీ 13/07/2029 | ఇప్పుడే దరఖాస్తు చేయండి",
    "2029 बैच | सीजीपीए 7.2 | अंतिम तिथि 13/07/2029 | अभी आवेदन करें",
])
def test_language_fields(text):
    result = parse_forward(text, profile=Profile())
    assert result["batch"] == [2029]
    assert result["cgpa_cutoff"] == 7.2
    assert result["deadline"] == "13/07/2029"
    assert "urgency_pressure" in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


@pytest.mark.parametrize("apply", [
    "Apply cheyandi", "Apply karo", "అప్లై చేయండి", "आवेदन करें",
])
def test_apply_link(apply):
    result = parse_forward(f"https://news.example/info\n{apply}: https://jobs.example/j")
    assert result["apply_link"] == "https://jobs.example/j"


@pytest.mark.parametrize("request_text", [
    "Fee chellinchandi", "Deposit pampandi", "फीस भरें", "शुल्क जमा करें",
    "Paise bhejo", "deposit jama karo", "రుసుము చెల్లించండి", "డిపాజిట్ కట్టండి",
    "Forward your OTP", "Share the ATM PIN", "Pay Rs 450 for your ID",
    "No fees but deposit dena hoga",
])
def test_veto(request_text):
    assert parse_forward(request_text)["action"] == "DO_NOT_APPLY"


@pytest.mark.parametrize("text", [
    "Never share your OTP", "No security deposit required", "Fees levu",
    "कोई शुल्क नहीं", "డబ్బు పంపవద్దు", "Paise mat dena", "No charge for equipment",
])
def test_negative(text):
    assert parse_forward(text)["action"] != "DO_NOT_APPLY"


@pytest.mark.parametrize("name", ["dataset.jsonl", "heldout_dataset.jsonl"])
def test_snapshot(name):
    counts, errors = score(name)
    assert not errors
    assert counts == {"TN": 25, "TP": 25}


def post(pixels, lang="eng"):
    async def run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost",
        ) as client:
            return await client.post(
                "/ocr", params={"width": 720, "height": 160, "lang": lang},
                content=pixels, headers={"content-type": "application/octet-stream"},
            )
    return asyncio.run(run())


def test_invalid_raster():
    assert post(b"x").status_code == 400
    assert post(b"x", "unknown").status_code == 400
    assert post(bytes(720 * 160 + 1)).status_code == 413


@pytest.mark.skipif(not shutil.which("tesseract"), reason="Install Tesseract")
@pytest.mark.parametrize("text,blocked", [
    ("Role: Java Intern\nBatch: 2027\nCGPA: 7.5", False),
    ("Pay registration fee 900", True),
    ("Ventane apply cheyandi\nDeposit kattandi", True),
    ("", None),
])
def test_screenshot(text, blocked):
    Image = pytest.importorskip("PIL.Image")
    from PIL import ImageDraw, ImageFont

    screen = Image.new("L", (720, 160), 255)
    font = ImageFont.truetype("DejaVuSans.ttf", 36)
    ImageDraw.Draw(screen).multiline_text((20, 10), text, fill=0, font=font)
    png = BytesIO()
    screen.save(png, "PNG")
    response = post(Image.open(png).tobytes())
    if blocked is None:
        assert response.status_code == 422
        return
    extracted = response.json()["text"]
    assert text.split()[0].lower() in extracted.lower()
    assert (parse_forward(extracted)["action"] == "DO_NOT_APPLY") == blocked
