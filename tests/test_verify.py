"""Link background verification + edge-case parser tests (offline, mocked fetch)."""

import asyncio

from parser import parse_forward
from verify import apply_verification, domain_verdict, verify_link

GOOD = """Company: TCS
Role: Java Developer Intern
Eligible batch: 2027
Minimum CGPA: 8.5
Deadline: 15 January 2027
Job ID: TCS-123
Apply: https://careers.tcs.com/jobs/123
Skills: Java
"""


def run(coro):
    return asyncio.run(coro)


def fake_fetch(pages):
    async def fetch(url):
        return pages[url]
    return fetch


def test_official_link_verified_with_matching_details():
    analysis = parse_forward(GOOD, "tcs.com")
    pages = {"https://careers.tcs.com/jobs/123": (
        200, {}, ("<title>TCS Java Developer Intern TCS-123</title>"
                  "<p>Apply by 15 January 2027</p>"))}
    ev = run(verify_link(analysis, fetcher=fake_fetch(pages)))
    assert ev["domain_verdict"] == "official"
    assert ev["flags"] == []
    assert any(m.startswith("company:") for m in ev["matched_details"])
    result = apply_verification(analysis, ev)
    assert result["action"] == "CONSIDER_APPLY"


def test_ats_link_recognised():
    assert domain_verdict("Example Labs",
                          "https://boards.greenhouse.io/example/jobs/1") == "ats"
    assert domain_verdict("TCS", "https://tcs.wd3.myworkdayjobs.com/x") == "ats"


def test_lookalike_and_mismatch_domains():
    assert domain_verdict("TCS", "https://tcs-careers.xyz/jobs/1") == "lookalike"
    assert domain_verdict("TCS", "https://careers.infosys.com/jobs/1") == "mismatch"
    assert domain_verdict("TCS", "https://forms.gle/abc") == "form_only"
    assert domain_verdict("TCS", "https://bit.ly/abc") == "shortener_unresolved"


def test_shortener_redirect_to_fake_is_vetoed():
    text = GOOD.replace("https://careers.tcs.com/jobs/123", "https://bit.ly/xyz")
    analysis = parse_forward(text, "tcs.com")
    pages = {
        "https://bit.ly/xyz": (302, {"Location": "https://tcs-careers.xyz/j"}, ""),
        "https://tcs-careers.xyz/j": (200, {}, "<title>TCS jobs</title>"),
    }
    ev = run(verify_link(analysis, fetcher=fake_fetch(pages)))
    assert [h["status"] for h in ev["redirect_chain"]] == [302, 200]
    assert ev["final_domain"] == "tcs-careers.xyz"
    assert "lookalike_domain" in ev["flags"]
    assert "shortener_to_unverified" in ev["flags"]
    result = apply_verification(analysis, ev)
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


def test_dead_link_flagged():
    analysis = parse_forward(GOOD, "tcs.com")
    pages = {"https://careers.tcs.com/jobs/123": (404, {}, "")}
    ev = run(verify_link(analysis, fetcher=fake_fetch(pages)))
    assert ev["domain_verdict"] == "dead"
    assert ev["flags"] == ["link_dead"]
    assert apply_verification(analysis, ev)["action"] == "DO_NOT_APPLY"


def test_mismatched_company_page_details():
    analysis = parse_forward(GOOD, "tcs.com")
    pages = {"https://careers.tcs.com/jobs/123": (
        200, {}, "<title>Infosys Sales Executive</title><p>Walk-in drive</p>")}
    ev = run(verify_link(analysis, fetcher=fake_fetch(pages)))
    assert "link_details_mismatch" in ev["flags"]
    assert ev["mismatched_details"]


def test_no_link_evidence():
    analysis = parse_forward("Company: TCS\nRole: Java Intern", "tcs.com")
    ev = run(verify_link(analysis))
    assert ev["domain_verdict"] == "no_link"
    assert ev["flags"] == ["no_apply_link"]


def test_expired_deadline_urgency_salary_bait():
    text = GOOD.replace("15 January 2027", "10 December 2026") + \
        "\nSalary: 60 LPA for freshers!! URGENT, only 3 seats left!!"
    result = parse_forward(text, "tcs.com")
    assert "deadline_passed" in result["scam_flags"]
    assert "urgency_pressure" in result["scam_flags"]
    assert "salary_bait" in result["scam_flags"]
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


def test_conflicting_second_fake_link_flagged():
    result = parse_forward(
        GOOD + "\nMirror: https://tcs-careers.xyz/jobs/123", "tcs.com")
    assert "conflicting_links" in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


def test_lookalike_apply_link_vetoed():
    result = parse_forward(
        GOOD.replace("careers.tcs.com", "tcs-careers.xyz"), "hr@tcs-careers.xyz")
    assert "lookalike_domain" in result["scam_flags"]
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


def test_messy_whatsapp_forward_parses():
    result = parse_forward(
        "🔥🔥 *TCS HIRING* 🔥\n👉 Role: Java Intern\n"
        "👉 Batch: 2027 | CGPA: 8.0+\n⏰ Deadline: 15 January 2027\n"
        "🔗 Apply: https://careers.tcs.com/jobs/123\n"
        "🔗 https://careers.tcs.com/jobs/123\nShare with friends 🙏")
    assert result["company"] == "TCS"
    assert result["role"] == "Java Intern"
    assert result["batch"] == [2027]
    assert result["cgpa_cutoff"] == 8.0
    assert result["eligibility"] == "ELIGIBLE"


def test_bot_blocked_403_is_unverifiable_not_dead():
    analysis = parse_forward(GOOD, "tcs.com")
    pages = {"https://careers.tcs.com/jobs/123": (403, {}, "")}
    ev = run(verify_link(analysis, fetcher=fake_fetch(pages)))
    assert ev["domain_verdict"] == "official"
    assert ev["flags"] == ["link_unverifiable"]
    assert apply_verification(analysis, ev)["action"] == "VERIFY_FIRST"
