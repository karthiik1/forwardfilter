"""Golden contracts: case 1 is reconstructed from the redacted diary; others synthetic."""

import pytest

from parser import parse_forward


def test_tata_shortlist_golden():
    result = parse_forward(
        "Dear Candidate,\nYou've been shortlisted at TATA, up to ₹15.7 LPA. "
        "Complete your full profile or HR may cancel.\n"
        "To Apply Click Here: https://tracking.example/click?id=123",
        "info@foundjobs.in",
    )
    assert result == {
        "company": "TATA",
        "company_claimed": "TATA (entity unspecified)",
        "role": None,
        "batch": None,
        "cgpa_cutoff": None,
        "location": None,
        "deadline": None,
        "apply_link": "https://tracking.example/click?id=123",
        "all_links": ["https://tracking.example/click?id=123"],
        "job_id": None,
        "sender_domain": "foundjobs.in",
        "official_domain_match": False,
        "scam_flags": [
            "non_official_sender", "no_role_or_job_id", "generic_greeting",
            "salary_bait", "profile_completion_pressure", "tracking_apply_link",
        ],
        "eligibility": "UNKNOWN",
        "fit_score": 0,
        "action": "DO_NOT_APPLY",
    }


def test_minimal_requested_tata_case():
    result = parse_forward(
        "shortlisted at TATA, up to ₹15.7 LPA, complete your full profile",
        "info@foundjobs.in",
    )
    assert result["fit_score"] == 0
    assert result["action"] == "DO_NOT_APPLY"
    assert len(result["scam_flags"]) >= 4


GOOD = """Company: TCS
Role: Java Developer Intern
Eligible batch: 2027
Minimum CGPA: 8.5
Location: Hyderabad
Deadline: 15 January 2027
Job ID: TCS-123
Apply: https://careers.tcs.com/jobs/123
Skills: Java, Spring Boot
"""


def test_verified_style_forward_golden():
    assert parse_forward(GOOD, "recruitment@careers.tcs.com") == {
        "company": "TCS",
        "company_claimed": "TCS",
        "role": "Java Developer Intern",
        "batch": [2027],
        "cgpa_cutoff": 8.5,
        "location": "Hyderabad",
        "deadline": "15 January 2027",
        "apply_link": "https://careers.tcs.com/jobs/123",
        "all_links": ["https://careers.tcs.com/jobs/123"],
        "job_id": "TCS-123",
        "sender_domain": "careers.tcs.com",
        "official_domain_match": True,
        "scam_flags": [],
        "eligibility": "ELIGIBLE",
        "fit_score": 100,
        "action": "CONSIDER_APPLY",
    }


@pytest.mark.parametrize("old,new", [("2027\nMinimum", "2026\nMinimum"),
                                     ("8.5", "9.0")])
def test_ineligible_overrides_skill_fit(old, new):
    result = parse_forward(GOOD.replace(old, new), "tcs.com")
    assert result["eligibility"] == "INELIGIBLE"
    assert result["fit_score"] == 0
    assert result["action"] == "DO_NOT_APPLY"


def test_multiple_batches_and_exact_cutoff():
    result = parse_forward(GOOD.replace("2027\nMinimum", "2026/2027\nMinimum")
                           .replace("8.5", "8.75"), "TCS.COM")
    assert result["batch"] == [2026, 2027]
    assert result["eligibility"] == "ELIGIBLE"
    assert result["fit_score"] == 100


@pytest.mark.parametrize("domain", ["tcs.com.evil.example", "fake-tcs.com", "gmail.com"])
def test_sender_suffix_spoof(domain):
    result = parse_forward(GOOD, domain)
    assert result["official_domain_match"] is False
    assert "non_official_sender" in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


def test_optional_sender_is_unknown_not_nonofficial():
    result = parse_forward(GOOD)
    assert result["sender_domain"] is None
    assert result["official_domain_match"] is None
    assert "non_official_sender" not in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


def test_fee_pressure_blocks_even_perfect_fit():
    result = parse_forward(GOOD + "\nPay a registration fee of ₹500.", "tcs.com")
    assert "fee_pressure" in result["scam_flags"]
    assert result["fit_score"] == 0
    assert result["action"] == "DO_NOT_APPLY"


def test_no_fee_statement_not_flagged():
    result = parse_forward(GOOD + "\nNo registration fee required.", "tcs.com")
    assert "fee_pressure" not in result["scam_flags"]


def test_tracking_link_and_preferred_apply_url():
    result = parse_forward(GOOD.replace(
        "Apply: https://careers.tcs.com/jobs/123",
        "Website: https://www.tcs.com\nApply: https://careers.tcs.com/jobs/123?utm_source=mail"
    ), "tcs.com")
    assert result["apply_link"] == "https://careers.tcs.com/jobs/123?utm_source=mail"
    assert "tracking_apply_link" in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


def test_missing_fields_and_unknown_company():
    result = parse_forward("Company: Example Labs\nRole: Python AI Intern")
    assert result["company"] == "Example Labs"
    assert result["role"] == "Python AI Intern"
    assert result["batch"] is result["cgpa_cutoff"] is None
    assert result["eligibility"] == "UNKNOWN"
    assert result["fit_score"] == 40
    assert result["action"] == "VERIFY_FIRST"


def test_empty_text():
    result = parse_forward(" ")
    assert result["company"] is None
    assert result["fit_score"] == 0
    assert result["action"] == "VERIFY_FIRST"


def test_no_substring_skill_matches():
    result = parse_forward(GOOD.replace("Java Developer Intern", "Sales Intern")
                           .replace("Java, Spring Boot", "JavaScript, email"), "tcs.com")
    assert result["fit_score"] == 60
    assert result["action"] == "VERIFY_FIRST"


def test_forward_unlabelled_batch_cgpa_deadline_and_role():
    result = parse_forward(
        "TCS is hiring for Software Engineer Intern\n2027 batch only\n"
        "CGPA 8.0+\nWork location: Pune\nApply by: 31 Jan 2027\n"
        "Apply now: https://careers.tcs.com/job/1\nSkills: Python, AI",
        "tcs.com",
    )
    assert (result["company"], result["role"], result["batch"], result["cgpa_cutoff"]) == (
        "TCS", "Software Engineer Intern", [2027], 8.0)
    assert result["deadline"] == "31 Jan 2027"
    assert result["location"] == "Pune"
    assert result["fit_score"] == 100


def test_regular_salary_for_named_role_not_bait():
    result = parse_forward(GOOD + "\nSalary: up to ₹15.7 LPA", "tcs.com")
    assert "salary_bait" not in result["scam_flags"]


def test_job_id_without_role_does_not_trigger_missing_both():
    result = parse_forward("Company: TCS\nJob ID: ABC-123", "tcs.com")
    assert "no_role_or_job_id" not in result["scam_flags"]
    assert result["action"] == "VERIFY_FIRST"


@pytest.mark.parametrize("host,flags,action", [
    ("Careers.TCS.com", [], "CONSIDER_APPLY"),
    ("careers.tcs.com.evil.example",
     ["apply_domain_mismatch", "lookalike_domain"], "DO_NOT_APPLY"),
    ("careers.tcs.com@jobs.example", ["apply_domain_mismatch"], "VERIFY_FIRST"),
])
def test_apply_host_independent_of_sender(host, flags, action):
    url = f"https://{host}/careers/job/IN-123?country=IN"
    result = parse_forward(GOOD.replace("https://careers.tcs.com/jobs/123", url), "tcs.com")
    assert result["apply_link"] == url
    assert result["official_domain_match"] is True
    assert result["scam_flags"] == flags
    assert result["action"] == action


def test_fake_fee_link_veto():
    text = GOOD.replace("careers.tcs.com", "fake-tcs.example")
    result = parse_forward(text + "Pay a registration fee of ₹500.", "tcs.com")
    assert result["scam_flags"] == [
        "payment_request", "fee_pressure", "apply_domain_mismatch", "lookalike_domain"]
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


@pytest.mark.parametrize("batch,cgpa,skills,status,score,action", [
    (2026, 9.1, ("Java",), "INELIGIBLE", 0, "DO_NOT_APPLY"),
    (2027, 7.9, ("Java",), "INELIGIBLE", 0, "DO_NOT_APPLY"),
    (2027, 9.1, ("Rust",), "ELIGIBLE", 60, "VERIFY_FIRST"),
    (None, None, (), "UNKNOWN", 0, "VERIFY_FIRST"),
    (None, 9.1, ("Java",), "UNKNOWN", 70, "VERIFY_FIRST"),
])
def test_same_forward_different_profile(batch, cgpa, skills, status, score, action):
    from parser import Profile

    result = parse_forward(GOOD, "tcs.com", profile=Profile(batch, cgpa, skills))
    assert (result["eligibility"], result["fit_score"], result["action"]) == (
        status, score, action)
    assert parse_forward(GOOD, "tcs.com")["fit_score"] == 100


MICROSOFT = """🚨 URGENT HIRING 🚨
Microsoft is hiring Software Engineer Interns!!
Batch: 2027 | CGPA: 7.0+ | Salary: ₹45 LPA + laptop
No interview, direct selection for first 50 students only!!
Apply within 2 hours or your slot will be cancelled.
Registration confirmation fee: ₹999 refundable
Apply here: https://microsoft-careers-india.xyz/apply-now
Also fill: https://bit.ly/ms-intern-2027
HR Team, contact: microsoft.hr.recruitment@gmail.com
Forward to 5 friends to confirm your application!"""

NEXAAI = """🚀 We're Hiring! NexaAI Labs (Stealth Startup, Bengaluru)
Role: SDE Intern (AI Products) | Duration: 6 months | Stipend: ₹35,000/month, PPO based on performance
Batch: 2027 | CGPA: 7.5+ | Skills: Python, React, LLMs
Work directly with founders, fast-paced, immediate joining preferred.
Apply: https://forms.gle/nexaai-sde-intern-2027
Queries: careers.nexaailabs@gmail.com
Shortlisted candidates will get a take-home assignment this week."""


def test_microsoft_payment_request():
    result = parse_forward(MICROSOFT)
    assert result["company"] == "Microsoft"
    assert result["role"] == "Software Engineer Interns"
    assert {"lookalike_domain", "payment_request", "urgency_pressure"} <= set(result["scam_flags"])
    assert result["payment_amount"] == "₹999"
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


@pytest.mark.parametrize("status", [404, 200])
def test_startup_form(status):
    import asyncio

    from verify import apply_verification, verify_link

    analysis = parse_forward(NEXAAI)
    assert analysis["company"] == "NexaAI Labs"
    assert set(analysis["scam_flags"]) == {"form_only_link", "non_official_sender"}
    assert (analysis["fit_score"], analysis["action"]) == (100, "VERIFY_FIRST")

    async def fetch(url):
        if url == analysis["apply_link"] and status == 200:
            return 302, {"Location": "https://docs.google.com/forms/d/e/sample/viewform"}, ""
        return status, {}, "<title>Example survey</title>"

    evidence = asyncio.run(verify_link(analysis, fetcher=fetch))
    result = apply_verification(analysis, evidence)
    assert evidence["http_status"] == status
    if status == 404:
        assert evidence["domain_verdict"] == "dead"
        assert evidence["flags"] == ["link_dead"]
        assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")
    else:
        assert evidence["domain_verdict"] == "form_only"
        assert "link_details_mismatch" in result["scam_flags"]
        assert (result["fit_score"], result["action"]) == (100, "VERIFY_FIRST")


@pytest.mark.parametrize("line", ["We are hiring at NexaAI Labs", "NexaAI Labs (Stealth Startup)"])
def test_startup_header(line):
    assert parse_forward("🚀\nURGENT\nHIRING\n" + line)["company"] == "NexaAI Labs"


@pytest.mark.parametrize("fee", ["registration fee: ₹900", "refundable confirmation fee",
                                 "security fee refundable", "processing fee ₹100",
                                 "application fee: ₹500"])
def test_payment_alone_vetoes(fee):
    result = parse_forward(GOOD + "\n" + fee, "tcs.com")
    assert "payment_request" in result["scam_flags"]
    assert (result["fit_score"], result["action"]) == (0, "DO_NOT_APPLY")


HIDDEN = """Unstop · New openings based on your profile!
Python Internship — Vortizo AI · ₹35k/month
AI Internship — ZenoTalent · ₹35k/month
Applied ML — Acadia · ₹30k/month
Explore hackathons and recommended internships.
<!-- Application submitted → screening → assessment → shortlisted →
interview scheduled → final round → Congratulations! You have been selected.
Offer letter ready → onboarding complete. Terms of use and privacy policy. -->"""


def test_hidden_recommendations():
    result = parse_forward(HIDDEN)
    assert (result["company"], result["role"], result["batch"], result["job_id"]) == (None,) * 4
    assert set(result["scam_flags"]) == {
        "hidden_text", "unverified_selection_claim", "visible_content_mismatch",
        "no_role_or_job_id",
    }
    assert (result["fit_score"], result["action"]) == (0, "VERIFY_FIRST")


@pytest.mark.parametrize("markup", ["<!-- {} -->", "<div hidden>{}</div>",
                                    '<span style="display: none">{}</span>'])
def test_hidden_content_is_not_job_data(markup):
    body = "Selected!\nCompany: TCS\nRole: Java\nBatch: 2027\nCGPA: 8\nApply: https://tcs.com"
    result = parse_forward("Openings\n" + markup.format(body), "tcs.com")
    assert result["company"] is result["apply_link"] is result["batch"] is None
    assert result["fit_score"] == 0 and result["action"] == "VERIFY_FIRST"
    assert "unverified_selection_claim" in result["scam_flags"]


def test_hidden_claim_cannot_override_payment_or_generate_interest():
    assert parse_forward("<!-- selected -->\nRegistration fee ₹200")["action"] == "DO_NOT_APPLY"
    assert parse_forward(GOOD + "\n<!-- Offer letter ready -->", "tcs.com")["action"] == "VERIFY_FIRST"
    assert "hidden_text" not in parse_forward(GOOD + "\n<!-- layout -->")["scam_flags"]


TELEGRAM = """Forwarded many times
📢 Mana Labs is hiring Python Intern
Doston, apply cheyyandi — batch: 2027 | minimum CGPA 7.5+ chaalu
Apply: https://bit.ly/mana-ff-example"""

STARTUP = """CloudFern is hiring Python Intern
📍 Hyderabad | 2027 batch | CGPA 7.0+
Queries: jobs@cloudfern.example
Apply: https://jobs.lever.co/cloudfern/example"""


@pytest.mark.parametrize("text,sender,company,role,action,flags", [
    (TELEGRAM, None, "Mana Labs", "Python Intern", "VERIFY_FIRST", ["tracking_apply_link"]),
    (STARTUP, "jobs@cloudfern.example", "CloudFern", "Python Intern", "VERIFY_FIRST", []),
    (("Company: TCS\nRole: Java Intern\nBatch: 2027\nCGPA: 7.0\nDeadline: 2020-01-01\n"
     "Apply: https://careers.tcs.com/jobs/9"), "tcs.com", "TCS", "Java Intern",
     "DO_NOT_APPLY", ["deadline_passed"]),
    (("BrightPath is hiring Java Intern\nBatch: 2027\nCGPA: 7.0\n"
     "Free internship! Certificate fee ₹1,500 after placement"), None, "BrightPath",
     "Java Intern", "DO_NOT_APPLY", ["payment_request"]),
])
def test_messy_forwards(text, sender, company, role, action, flags):
    result = parse_forward(text, sender)
    assert (result["company"], result["role"], result["batch"]) == (company, role, [2027])
    assert result["cgpa_cutoff"] is not None
    assert (result["action"], result["scam_flags"]) == (action, flags)


def test_reposted_opening(tmp_path):
    import sqlite3

    from tracker import Tracker

    db = Tracker(tmp_path / "jobs.db")
    first = parse_forward(STARTUP + "?utm_source=a\nStipend ₹15k\nDeadline: 2099-01-01")
    repost = parse_forward(STARTUP + "?utm_source=b\nStipend ₹18k\nDeadline: 2099-02-01")
    for job in (first, repost):
        assert (job["company"], job["role"], job["batch"]) == ("CloudFern", "Python Intern", [2027])
        assert job["action"] == "VERIFY_FIRST" and job["scam_flags"] == ["tracking_apply_link"]
    db.save(first)
    with pytest.raises(sqlite3.IntegrityError):
        db.save(repost)
    assert len(db.jobs()) == 1 and db.jobs()[0]["deadline"] == "2099-01-01"
