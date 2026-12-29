"""Offline, deterministic parser for one pasted job forward.

No URLs are visited. A domain match is a string comparison, not authentication.
Missing eligibility fields remain unknown. Actions are advice, not operations.
"""

import re
from dataclasses import dataclass
from datetime import date, datetime
from email.utils import parseaddr
from urllib.parse import parse_qsl, urlsplit

# Small, deliberately explicit MVP allowlist, not a company/domain registry.
_OFFICIAL_DOMAINS = {
    "tata": ("tata.com",),
    "tcs": ("tcs.com",),
    "tata consultancy services": ("tcs.com",),
    "infosys": ("infosys.com",),
    "wipro": ("wipro.com",),
    "accenture": ("accenture.com",),
    "microsoft": ("microsoft.com",),
    "google": ("google.com",),
    "amazon": ("amazon.com", "amazon.jobs"),
    "adobe": ("adobe.com",),
    "zoho": ("zoho.com",),
    "oracle": ("oracle.com",),
    "sap": ("sap.com",),
    "cred": ("cred.club",),
    "hcl": ("hcltech.com", "hcl.com"),
    "capgemini": ("capgemini.com",),
}
_FREE_MAIL = {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
              "rediffmail.com"}
_SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "goo.gl"}
OFFICIAL_DOMAINS = _OFFICIAL_DOMAINS
SHORTENERS = _SHORTENERS
FREE_MAIL = _FREE_MAIL
_FORM_HOSTS = {"forms.gle", "typeform.com", "forms.office.com"}


@dataclass(frozen=True)
class Profile:
    """An explicit profile never inherits missing details from the default."""

    batch: int | None = None
    cgpa: float | None = None
    skills: tuple[str, ...] = ()


_DEFAULT_PROFILE = Profile(
    batch=2027,
    cgpa=8.75,
    skills=("java", "spring", "python", "ai", "artificial intelligence", "machine learning", "ml"),
)
_YEAR = r"20\d{2}"
_YEAR_LIST = rf"{_YEAR}(?:\s*(?:[,/&-]|to|and|or)\s*{_YEAR})*"
_URL = re.compile(r'https?://[^\s<>"\']+', re.IGNORECASE)


def _field(text, labels):
    match = re.search(
        rf"(?im)^\s*(?:[-*•]\s*)?(?:{labels})\s*[:=–—-]\s*([^\r\n]+)",
        text,
    )
    return match.group(1).strip().strip("*").strip() if match else None


def _company(text):
    value = _field(text, r"company(?: name)?|employer|organization")
    if value:
        return value
    match = re.search(
        r"(?i)\b(shortlisted\s+at|selected\s+at)\s+"
        r"([\w][\w &.-]*?)(?=[,;!\r\n]|\s+(?:with|for|up to)\b|$)", text
    )
    if match:
        return match.group(2).strip(" .")
    for line in text.splitlines():
        line = line.strip()
        if re.fullmatch(r"(?i)(?:urgent(?: hiring)?|hiring)\W*", line):
            continue
        match = re.match(
            r"(?i)^we(?:['’]re| are) hiring(?:\s+at\s+|!\s*)"
            r"([\w][\w &.-]*)(?=\(|[,!|]|$)", line
        ) or re.match(
            r"(?i)^(\w[\w &.-]*?)(?:\s+(?:is\s+)?hiring\b|\s*\(stealth startup\b)",
            line,
        )
        if match and match.group(1).strip().casefold() not in {"we are", "urgent"}:
            return match.group(1).strip(" .")
    # "Zoho hiring ..." / "Adobe MTS intern ..." — known company leads the line.
    first = re.match(r"(?i)^([A-Za-z][\w&.-]*)\b", text.strip())
    if first and first.group(1).casefold() in _OFFICIAL_DOMAINS:
        return first.group(1)
    return None


def _role(text):
    value = _field(text, r"role|job title|position|designation")
    if value:
        return value
    match = re.search(
        r"(?i)\bhiring[ \t]+(?:for[ \t]+)?(?:an?[ \t]+)?(?!at\b)(?=\w)"
        r"([^\r\n,;!]+?)(?=\s+(?:at|for batch)\b|[\r\n,;!]|$)", text
    )
    return match.group(1).strip() if match else None


def _batches(text):
    value = _field(text, r"(?:eligible\s+)?(?:batch(?:es)?|graduation year|passing year)")
    if not value:
        match = re.search(
            rf"(?i)\b(?:batch(?:es)?\s*[:=-]?\s*({_YEAR_LIST})|"
            rf"({_YEAR_LIST})\s+(?:batch(?:es)?|pass(?:ed)?\s*out))\b", text
        )
        value = next((g for g in match.groups() if g), None) if match else None
    if not value:
        return None
    years = {int(y) for y in re.findall(_YEAR, value)}
    for start, end in re.findall(rf"({_YEAR})\s*(?:-|to)\s*({_YEAR})", value, re.IGNORECASE):
        if int(start) <= int(end) <= int(start) + 10:
            years.update(range(int(start), int(end) + 1))
    return sorted(years) or None


def _cgpa(text):
    match = re.search(
        r"(?i)\bCGPA\s*(?:cutoff|minimum|min\.?|at least)?\s*"
        r"[:=≥>-]?\s*(\d+(?:\.\d+)?)(?![\d.])", text
    )
    if not match:
        match = re.search(r"(?i)\b(\d+(?:\.\d+)?)\s*\+?\s*CGPA\b", text)
    if not match:
        return None
    value = float(match.group(1))
    return value if 0 <= value <= 10 else None


def _sender_domain(sender):
    if not sender:
        return None
    address = parseaddr(sender)[1] if "@" in sender else sender
    domain = address.rsplit("@", 1)[-1].strip().lower().rstrip(".")
    return domain or None


def _domain_matches(host, root):
    return host == root or host.endswith("." + root)


def _official_match(company, sender):
    if not sender:
        return None
    domains = _OFFICIAL_DOMAINS.get((company or "").casefold())
    if domains:
        return any(_domain_matches(sender, root) for root in domains)
    if any(_domain_matches(sender, root) for root in _FREE_MAIL):
        return False
    return None


def _apply_link(text):
    preferred = re.search(
        r"(?im)^\s*(?:[-*•]\s*)?(?:to apply click here|apply(?:\s+now|\s+here|\s+link)?"
        r"|application link|registration link)\s*[:–—-]?\s*(https?://[^\s<>\"']+)",
        text,
    )
    if preferred:
        return preferred.group(1).rstrip(".,;!)]}")
    # A single unlabelled URL may be the application link; don't guess among many.
    links = list(dict.fromkeys(url.rstrip(".,;!)]}") for url in _URL.findall(text)))
    return links[0] if len(links) == 1 else None


def _tracking_link(url):
    if not url:
        return False
    try:
        parts = urlsplit(url)
        host = parts.hostname or ""
        return (
            any(_domain_matches(host, root) for root in _SHORTENERS)
            or bool(re.search(r"(?i)(?:^|[.-])(?:track(?:ing)?|click|redirect)(?:[.-]|$)", host))
            or bool(re.search(r"(?i)/(?:track(?:ing)?|click|redirect)(?:/|$)", parts.path))
            or any(k.lower().startswith("utm_") or k.lower() in
                   {"gclid", "fbclid", "tracking_id", "redirect", "redirect_url"}
                   for k, _ in parse_qsl(parts.query, keep_blank_values=True))
        )
    except ValueError:
        return True


# Normalize labels on a separate copy so URLs and displayed text stay intact.
def _local_fields(text):
    text = re.sub(r"బ్యాచ్|बैच|\b(?:samvatsaram|saal)\s+batch\b", "batch", text, flags=re.IGNORECASE)
    text = re.sub(r"సీజీపీఏ|सीजीपीए|c\.g\.p\.a\.", "CGPA", text, flags=re.IGNORECASE)
    text = re.sub(r"(?i)cgpa\s+(?:kanisam|kam se kam|కనీసం|कम से कम)", "CGPA", text)
    return text


def _local_deadline(text):
    match = re.search(
        r"(?i)(?:chivari tedi|chivari thedi|aakh?ri tari(?:kh|k)|antim tithi|"
        r"చివరి తేదీ|ఆఖరి తేదీ|अंतिम तिथि|आखिरी तारीख|deadline|apply by|last date)"
        r"\s*[:=-]?\s*(\d{1,2}[/.-]\d{1,2}[/.-]20\d\d|20\d\d-\d\d-\d\d|"
        r"\d{1,2}\s+[a-z]{3,9}\s+20\d\d)", text
    )
    return match.group(1) if match else None


_PRESSURE = re.compile(
    r"(?i)\b(?:ippude|ventane|tvaraga|twara(?:ga)?|jaldi|turant|abhi|aaj hi)\b"
    r"|వెంటనే|ఇప్పుడే|త్వరగా|तुरंत|अभी|जल्दी"
)
_APPLY = re.compile(
    r"(?i)(?:apply|అప్లై|దరఖాస్తు|आवेदन|अप्लाई)\s*"
    r"(?:chey+andi|cheyyi|karo|kare[iy]?n?|చేయండి|చేసుకోండి|करें|करो)"
)
_SECRET = re.compile(
    r"(?i)(?:\b(?:send|share|provide|forward|disclose)\b.{0,40}"
    r"\b(?:otp|upi pin|bank password|banking password|atm pin)\b"
    r"|(?:ओटीपी|ओटीपी कोड|OTP|ఓటీపీ).{0,24}(?:bhejo|pampandi|भेजें|పంపండి)"
    r"|(?:buy|purchase).{0,20}gift cards?.{0,50}(?:send|share).{0,16}codes?)"
)
_MONEY = re.compile(
    r"(?i)(?:\b(?:pay|transfer|send)\s+(?:us\s+)?(?:₹|inr|rs\.?)\s*[1-9]"
    r"|\b(?:fees?|charges?|deposit|shulk|paise|dabbulu|rupay(?:e|alu))\b"
    r"|ఫీజు|డిపాజిట్|డబ్బు|రుసుము|शुल्क|फीस|सुरक्षा राशि|रुपये|पैसे)"
)
_DEMAND = re.compile(
    r"(?i)\b(?:kattandi|chellinchandi|pampandi|bharo|bhejo|jama kar[oe]|"
    r"dena hoga|transfer karo|payable|remit|refundable)\b"
    r"|చెల్లించ|కట్టండి|పంపండి|जमा कर|भरें|भेजें|देना होगा"
)


def _extra_payment(text):
    for clause in re.split(r"(?i)[!?;।]|\.(?=\s+[A-Za-z])|\b(?:but|lekin|kani)\b|కానీ|लेकिन", text):
        if re.search(
            r"(?i)\b(?:no|zero|never|not|without)\s+(?:\w+\s+){0,3}"
            r"(?:fees?|deposit|charges?|pay|transfer|send|payment)\b"
            r"|not required|no need to pay|nahi|mat dena|ledu|levu|లేదు|వద్దు|नहीं|मत भेज", clause
        ):
            continue
        money = _MONEY.search(clause)
        if money and (re.match(r"(?i)(pay|transfer|send)\s", money.group())
                      or _DEMAND.search(clause)):
            return ""
    return None


def _payment_request(text):
    """Return the requested amount if stated, or an empty string for an unpriced fee."""
    fee = re.compile(
        r"\b(?:pay(?:ment)?|deposit|submit|transfer|mandatory|required)\b"
        r"[^.!?\n]{0,65}\b(?:fees?|charges?|deposit|payment)\b"
        r"|\b(?:registration|confirmation|application|processing|training|security|interview|course|certificate)"
        r"(?:\s+confirmation)?\s+(?:fees?|charges?|deposit)\b"
        r"(?=.{0,30}(?:₹|rs\.?\s*\d|inr\s*\d|required|mandatory|payable|refundable))"
        r"|\brefundable\s+(?:\w+\s+){0,2}fees?\b"
        r"|\bdeposit\s*(?:of\s*)?(?:₹|rs\.?\s*\d|inr\s*\d)", re.IGNORECASE
    )
    for sentence in re.split(r"[!?\n]|(?<![Rr][Ss])\.(?!\d)", text):
        if re.search(r"(?i)\b(?:no|zero|never|not)\s+(?:\w+\s+){0,2}?(?:fees?|pay|payment|charges?|deposit)\b",
                     sentence):
            continue
        match = fee.search(sentence)
        if match:
            amount = re.search(r"₹\s*\d+(?:,\d+)*(?:\.\d+)?", sentence[match.end():match.end() + 40])
            if amount and not re.search(r"[1-9]", amount.group()):
                continue
            return amount.group() if amount else ""
    return _extra_payment(text)


def _apply_domain_mismatch(company, link):
    domains = _OFFICIAL_DOMAINS.get((company or "").casefold())
    if not link or not domains:
        return False
    try:
        host = (urlsplit(link).hostname or "").rstrip(".")
    except ValueError:
        return True
    return not any(_domain_matches(host, root) for root in domains)


def _host(url):
    try:
        return (urlsplit(url).hostname or "").rstrip(".").lower()
    except ValueError:
        return ""


def _lookalike(company, host):
    """Host trades on the company name but is not its official domain."""
    if not company or not host:
        return False
    domains = _OFFICIAL_DOMAINS.get(company.casefold())
    if not domains or any(_domain_matches(host, root) for root in domains):
        return False
    token = re.sub(r"[^a-z0-9]", "", company.casefold())
    squashed = re.sub(r"[^a-z0-9]", "", host)
    return len(token) >= 3 and token in squashed


def _deadline_date(value):
    if not value:
        return None
    value = value.strip().strip(".,")
    for fmt in ("%d %B %Y", "%d %b %Y", "%B %d, %Y", "%b %d, %Y",
                "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    match = re.search(r"(\d{1,2})\s+([A-Za-z]{3,9})\s+(20\d{2})", value)
    if match:
        for fmt in ("%d %B %Y", "%d %b %Y"):
            try:
                return datetime.strptime(" ".join(match.groups()), fmt).date()
            except ValueError:
                continue
    return None


def all_links(text):
    return list(dict.fromkeys(
        url.rstrip(".,;!)]}") for url in _URL.findall(text)))



# Plain-text paste only. Recognize common hidden blocks, not arbitrary CSS.
_HIDDEN = re.compile(
    r"<!--.*?(?:-->|\Z)"
    r"|<(?P<tag>div|span|p|section)\b(?=[^>]*(?:\shidden\b|display\s*:\s*none"
    r"|visibility\s*:\s*hidden))[^>]*>.*?(?:</(?P=tag)\s*>|\Z)"
    r"|\[hidden\].*?(?:\[/hidden\]|\Z)", re.IGNORECASE | re.DOTALL
)
_SELECTION = re.compile(
    r"\b(?:selected|shortlisted|offer\s+letter|interview\s+scheduled|onboarding\s+complete)\b",
    re.IGNORECASE,
)


def _visible_forward(text):
    hidden_claim = False

    def discard(match):
        nonlocal hidden_claim
        if _SELECTION.search(match.group()):
            hidden_claim = True
        return "\n"

    return _HIDDEN.sub(discard, text), hidden_claim


def parse_forward(
    text: str, sender_domain: str | None = None, *, profile: Profile = _DEFAULT_PROFILE
) -> dict:
    """Parse one pasted message; optional sender may be an email or domain.

    Fit (0–100): 30 eligible batch, 30 eligible CGPA, 40 any matching skill
    in the role/body. Unknown criteria earn zero. Ineligibility or a scam
    veto forces zero. Missing/unverified details require manual verification.
    Dates are preserved as supplied rather than guessed or expiry-checked.
    """
    text, hidden_claim = _visible_forward(text)
    # Common forward formatting; preserve URLs, including query strings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(?m)^\s*(?:>\s*)+", "", text)
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"\1", text)
    text = re.sub(r"(?m)^\s*\*([^*\n]+)\*", r"\1", text)
    # WhatsApp forwards lead lines with emoji/symbols: "👉 Role: ...".
    text = re.sub(r"(?m)^[^\w\n]+(?=[A-Za-z])", "", text)
    company = _company(text)
    role = _role(text)
    fields = _local_fields(text)
    batch = _batches(fields)
    cgpa = _cgpa(fields)
    location = _field(text, r"(?:job|work)\s+location|location|workplace")
    deadline = _local_deadline(text) or _field(text, r"deadline|last date(?: to apply)?|apply by|closing date")
    job_id = _field(text, r"job\s*(?:id|code)|requisition\s*(?:id|number)|req\s*id")
    link = _apply_link(_APPLY.sub("Apply now", text))
    sender = _sender_domain(sender_domain)
    official = _official_match(company, sender)

    flags = []
    # A listed free-mail contact is a warning, never proof of sender identity.
    contacts = re.findall(r"(?i)\b(?:queries|contact|email)\s*:\s*[\w.+-]+@([\w.-]+)", text)
    if official is False or any(host.lower().rstrip(".") in _FREE_MAIL for host in contacts):
        flags.append("non_official_sender")
    if not role and not job_id:
        flags.append("no_role_or_job_id")
    if re.search(r"(?im)^\s*(?:dear|hello|hi)\s+(?:candidate|applicant|job seeker|"
                 r"student|friend|sir/madam)\b", text):
        flags.append("generic_greeting")
    salary = re.search(r"(?i)\b(?:up\s*to\s*)?(?:₹|rs\.?\s*|inr\s*)?"
                       r"(\d+(?:\.\d+)?)\s*(?:lpa|lakhs?\s*(?:p\.?a\.?|per annum))\b",
                       text)
    if salary and (not role or float(salary.group(1)) >= 30):
        flags.append("salary_bait")
    if re.search(r"(?i)\b(?:urgent(?:ly)?|hurry|only\s+\d+\s+(?:seats?|slots?|openings?)"
                 r"(?:\s+left)?|apply\s+within\s+\d+\s*(?:hours?|hrs?|minutes?)"
                 r"|last\s+chance\s+today)\b", text) or _PRESSURE.search(text):
        flags.append("urgency_pressure")
    deadline_day = _deadline_date(deadline)
    if deadline_day and deadline_day < date.today():
        flags.append("deadline_passed")
    if re.search(r"(?i)\b(?:complete|update|fill(?:\s+out)?)\s+(?:your\s+)?"
                 r"(?:full\s+)?profile\b", text):
        flags.append("profile_completion_pressure")
    for clause in re.split(r"[.!?;\n।]", text):
        if _SECRET.search(clause) and not re.search(
            r"(?i)\b(?:never|do not|don't|not to)\b|मत भेज|వద్దు", clause
        ):
            flags.append("credential_request")
            break
    payment = _payment_request(text)
    if payment is not None:
        flags.append("payment_request")
        # Preserve the legacy pressure flag for explicit demands.
        if re.search(r"(?i)\b(?:pay|submit|transfer|mandatory|required|payable)\b", text):
            flags.append("fee_pressure")
    links = all_links(text)
    # Avoid counting the same link twice toward the veto threshold.
    if _tracking_link(link):
        flags.append("tracking_apply_link")
    elif _apply_domain_mismatch(company, link):
        flags.append("apply_domain_mismatch")
    if link and _lookalike(company, _host(link)):
        flags.append("lookalike_domain")
    if link and (_host(link) in _FORM_HOSTS
                 or (_host(link) == "docs.google.com" and "/forms" in link)):
        flags.append("form_only_link")
        # Known large company + form-only + non-official sender = impersonation.
        # Unknown startups keep VERIFY_FIRST (false-positive guard).
        if (company or "").casefold() in _OFFICIAL_DOMAINS and official is False:
            flags.append("known_company_form_only")
    others = [u for u in links if u != link]
    if others and any(
        _tracking_link(u) or _lookalike(company, _host(u))
        or _apply_domain_mismatch(company, u) for u in others
    ):
        flags.append("conflicting_links")

    batch_ok = None if batch is None or profile.batch is None else profile.batch in batch
    cgpa_ok = None if cgpa is None or profile.cgpa is None else profile.cgpa >= cgpa
    eligibility = ("INELIGIBLE" if False in (batch_ok, cgpa_ok) else
                   "ELIGIBLE" if batch_ok is True and cgpa_ok is True else "UNKNOWN")
    # Don't count skill words embedded in links, addresses, or the company name.
    skill_text = _URL.sub("", text)
    skill_text = re.sub(r"\S+@\S+", "", skill_text)
    skill_text = " ".join(skill_text.split())
    skill_match = any(
        re.search(rf"(?<!\w){re.escape(skill.strip())}(?!\w)", skill_text, re.IGNORECASE)
        for skill in profile.skills if skill.strip()
    )
    score = 30 * (batch_ok is True) + 30 * (cgpa_ok is True) + 40 * skill_match
    veto = (eligibility == "INELIGIBLE" or "payment_request" in flags
            or "credential_request" in flags or "lookalike_domain" in flags or "known_company_form_only" in flags
            or "deadline_passed" in flags
            or len(flags) >= 4
            or ("non_official_sender" in flags and "profile_completion_pressure" in flags))
    # Count ordinary risk factors first. One concealed claim is not three veto votes.
    if hidden_claim:
        flags.extend(["hidden_text", "unverified_selection_claim"])
        if not _SELECTION.search(text):
            flags.append("visible_content_mismatch")
        if not (company and role):
            score = 0
    if veto:
        score = 0
        action = "DO_NOT_APPLY"
    elif (flags or official is not True or eligibility != "ELIGIBLE"
          or not all((company, role, link)) or not skill_match):
        action = "VERIFY_FIRST"
    else:
        action = "CONSIDER_APPLY"

    return {
        "company": company,
        "company_claimed": "TATA (entity unspecified)" if (company or "").casefold() == "tata" else company,
        "role": role,
        "batch": batch,
        "cgpa_cutoff": cgpa,
        "location": location,
        "deadline": deadline,
        "apply_link": link,
        "all_links": links,
        "job_id": job_id,
        "sender_domain": sender,
        "official_domain_match": official,
        "scam_flags": flags,
        **({"payment_amount": payment} if payment else {}),
        "eligibility": eligibility,
        "fit_score": score,
        "action": action,
    }
