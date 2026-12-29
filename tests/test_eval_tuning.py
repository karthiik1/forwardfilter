"""Golden tests for the 7 dataset-eval false negatives (2026-12-29)."""

import pytest

from parser import Profile, parse_forward

PROFILE = Profile(2027, 8.75, ("Java", "Python", "React"))

FAKES = [
    "Adobe MTS intern shortlisted, complete form in 30 minutes or cancelled  https://forms.gle/adobe-fake-shortlist\nBatch: 2027 CGPA: 7.0+",
    "Zoho hiring 2027, ₹25 LPA freshers, apply urgently  https://zoho-careers-india.xyz\nBatch: 2027 CGPA: 7.0+",
    "Oracle developer intern, urgent, slot cancellation in 2 hours  https://oracle-jobs-india.xyz\nBatch: 2027 CGPA: 7.0+",
    "SAP intern ₹30 LPA no interview, security fee ₹899  https://sap-careers.xyz/apply\nBatch: 2027 CGPA: 7.0+",
    "CRED backend intern ₹50 LPA direct selection  https://cred-careers-india.xyz\nBatch: 2027 CGPA: 7.0+",
    "HCL intern direct offer no interview, deposit ₹1,499  https://hcl-jobs-india.xyz\nBatch: 2027 CGPA: 7.0+",
    "Capgemini analyst intern shortlisted, urgent complete form  https://capgemini-careers.xyz\nBatch: 2027 CGPA: 7.0+",
]


@pytest.mark.parametrize("text", FAKES)
def test_eval_false_negatives_now_vetoed(text):
    result = parse_forward(text, "gmail.com", profile=PROFILE)
    assert result["action"] == "DO_NOT_APPLY"
    assert result["fit_score"] == 0


def test_unknown_startup_form_stays_verify():
    result = parse_forward(
        "NexaAI Labs is hiring!\nRole: SDE Intern\nBatch: 2027\nCGPA: 7.5\n Apply: https://forms.gle/nexaai-sde-intern",
        "gmail.com", profile=PROFILE)
    assert result["action"] == "VERIFY_FIRST"
    assert "known_company_form_only" not in result["scam_flags"]
