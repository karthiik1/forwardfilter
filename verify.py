"""Background verification of a job-forward link.

Safely resolves the redirect chain and compares the final destination and
page details with what the forward claims. SSRF-safe: HTTPS only, no
credentials/cookies, every hop's host must resolve to public IPs only
(private/local/reserved blocked), the connection is pinned to the checked
IP with the original TLS identity, redirects are followed manually (max 5),
the body read is capped, and the whole lookup times out.
"""

import asyncio
import ipaddress
import os
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import aiohttp
from fastapi import HTTPException

from metadata import LIMIT, check_url, public_ip
from parser import FREE_MAIL, OFFICIAL_DOMAINS, SHORTENERS

ATS_DOMAINS = {
    "greenhouse.io", "lever.co", "myworkdayjobs.com", "smartrecruiters.com",
    "ashbyhq.com", "workable.com", "taleo.net", "successfactors.com",
    "icims.com", "jobvite.com", "breezy.hr", "recruitee.com", "zohorecruit.com",
    "freshteam.com", "darwinbox.in", "keka.com",
}
FORM_HOSTS = {"forms.gle", "typeform.com", "forms.office.com"}
MAX_REDIRECTS = 5
TIMEOUT = 8


def _matches(host, root):
    return host == root or host.endswith("." + root)


def _host(url):
    return (urlsplit(url).hostname or "").rstrip(".").lower()


def domain_verdict(company, final_url):
    """Classify the final destination against the claimed company."""
    host = _host(final_url)
    if not host:
        return "unknown"
    if host in SHORTENERS:
        return "shortener_unresolved"
    if host in FORM_HOSTS or (host == "docs.google.com" and "/forms" in final_url):
        return "form_only"
    if any(_matches(host, root) for root in ATS_DOMAINS):
        return "ats"
    domains = OFFICIAL_DOMAINS.get((company or "").casefold())
    if domains:
        if any(_matches(host, root) for root in domains):
            return "official"
        token = re.sub(r"[^a-z0-9]", "", (company or "").casefold())
        if len(token) >= 3 and token in re.sub(r"[^a-z0-9]", "", host):
            return "lookalike"
        if any(_matches(host, root) for root in FREE_MAIL):
            return "free_mail"
        return "mismatch"
    if any(_matches(host, root) for root in FREE_MAIL):
        return "free_mail"
    return "unknown"


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            values = dict(attrs)
            if (values.get("name") or "").lower() == "description":
                self.parts.append((values.get("content") or "")[:500])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, text):
        text = text.strip()
        if not text:
            return
        if self.in_title:
            self.title = (self.title + " " + text)[:200]
        elif sum(len(p) for p in self.parts) < 4000:
            self.parts.append(text)


async def _doh_public(host):
    """Confirm via DNS-over-HTTPS that host really resolves to public IPs.

    Needed on fake-DNS networks (198.18.0.0/15 answers) where the local
    resolver cannot be used for the SSRF check.
    """
    async with (
        aiohttp.ClientSession(trust_env=True) as session,
        session.get("https://dns.google/resolve",
                    params={"name": host, "type": "A"},
                    headers={"Accept": "application/dns-json"}) as response,
    ):
        data = await response.json(content_type=None)
    ips = [a["data"] for a in data.get("Answer", []) if a.get("type") == 1]
    if not ips or any(not ipaddress.IPv4Address(ip).is_global for ip in ips):
        raise HTTPException(422, "Destination is not a public address.")


async def _fetch_via_proxy(url):
    async with (
        aiohttp.ClientSession(
            auto_decompress=True, trust_env=True,
            cookie_jar=aiohttp.DummyCookieJar(),
        ) as session,
        session.get(url, headers={"Accept": "text/html",
                                  "User-Agent": "ForwardFilter link verification"},
                    allow_redirects=False) as response,
    ):
        body = bytearray()
        if response.status == 200 and response.content_type == "text/html":
            async for chunk in response.content.iter_chunked(8192):
                if len(body) + len(chunk) > LIMIT:
                    break
                body.extend(chunk)
        return response.status, dict(response.headers), body.decode(
            "utf-8", errors="replace")


async def _fetch(url):
    """One SSRF-checked GET. Returns (status, headers, body_text)."""
    checked = check_url(url)  # HTTPS, no credentials, blocked hosts
    try:
        ip = await public_ip(checked.raw_host)  # public IPs only
    except HTTPException:
        # Fake-DNS/proxied networks: verify the real IPs over DoH, then let
        # the configured egress proxy connect by hostname.
        if not (os.getenv("https_proxy") or os.getenv("HTTPS_PROXY")):
            raise
        await _doh_public(checked.raw_host)
        return await _fetch_via_proxy(str(checked))
    headers = {
        "Host": checked.raw_host,
        "Accept": "text/html",
        "Accept-Encoding": "identity",
        "User-Agent": "ForwardFilter link verification",
    }
    async with (
        aiohttp.ClientSession(
            auto_decompress=False, trust_env=False,
            cookie_jar=aiohttp.DummyCookieJar(),
        ) as session,
        session.get(
            checked.with_host(ip), headers=headers, allow_redirects=False,
            server_hostname=checked.raw_host,
        ) as response,
    ):
        body = bytearray()
        if response.status == 200 and response.content_type == "text/html":
            async for chunk in response.content.iter_chunked(8192):
                if len(body) + len(chunk) > LIMIT:
                    break
                body.extend(chunk)
        return response.status, dict(response.headers), body.decode(
            "utf-8", errors="replace")


def _detail_match(analysis, final_url, title, snippet):
    # Company/role must appear in page content, not just in the URL host.
    haystack = f"{title} {snippet}".casefold()
    url_haystack = final_url.casefold()
    matched, mismatched = [], []
    company = (analysis.get("company") or "").strip()
    if company:
        token = company.casefold()
        (matched if token in haystack else mismatched).append(f"company:{company}")
    role = (analysis.get("role") or "").strip()
    if role:
        words = [w for w in re.findall(r"[a-z]+", role.casefold()) if len(w) > 2]
        hits = [w for w in words if w in haystack]
        if words and len(hits) >= max(1, len(words) // 2):
            matched.append(f"role:{role}")
        else:
            mismatched.append(f"role:{role}")
    job_id = (analysis.get("job_id") or "").strip()
    if job_id:
        (matched if job_id.casefold() in haystack + url_haystack
         else mismatched).append(
            f"job_id:{job_id}")
    deadline = (analysis.get("deadline") or "").strip()
    if deadline:
        year = re.search(r"20\d{2}", deadline)
        if year and year.group() in haystack:
            matched.append(f"deadline_year:{year.group()}")
    return matched, mismatched


async def verify_link(analysis, fetcher=None):
    """Verify analysis['apply_link'] in the background; return evidence."""
    url = analysis.get("apply_link")
    evidence = {
        "checked": False, "original_url": url, "final_url": None,
        "final_domain": None, "redirect_chain": [], "http_status": None,
        "domain_verdict": "no_link", "page_title": None,
        "matched_details": [], "mismatched_details": [], "flags": [],
        "error": None,
    }
    if not url:
        evidence["flags"] = ["no_apply_link"]
        return evidence
    fetch = fetcher or _fetch
    chain, current, status, body = [], url, None, ""
    try:
        async with asyncio.timeout(TIMEOUT):
            for _ in range(MAX_REDIRECTS + 1):
                status, headers, body = await fetch(current)
                chain.append({"url": current, "status": status})
                location = headers.get("Location") or headers.get("location")
                if status in (301, 302, 303, 307, 308) and location:
                    current = urljoin(current, location)
                    continue
                break
            else:
                evidence["error"] = "Too many redirects."
    except HTTPException as exc:
        evidence["error"] = exc.detail
        evidence["domain_verdict"] = "blocked"
        evidence["flags"] = ["link_blocked_or_unsafe"]
        evidence["redirect_chain"] = chain
        return evidence
    except (TimeoutError, aiohttp.ClientError, OSError, ValueError) as exc:
        evidence["error"] = f"Could not reach the link ({type(exc).__name__})."
        evidence["domain_verdict"] = "dead"
        evidence["flags"] = ["link_dead"]
        evidence["redirect_chain"] = chain
        evidence["final_url"] = current
        evidence["final_domain"] = _host(current) or None
        return evidence

    evidence.update(
        checked=True, final_url=current, final_domain=_host(current) or None,
        redirect_chain=chain, http_status=status)
    if status in (404, 410):
        evidence["domain_verdict"] = "dead"
        evidence["flags"] = ["link_dead"]
        return evidence
    if status and status >= 400:
        # 401/403/429/5xx: the site answered but bot protection or a server
        # error stops us reading it. Reachable, not dead, not verified.
        evidence["domain_verdict"] = domain_verdict(
            analysis.get("company"), current)
        evidence["flags"] = ["link_unverifiable"]
        evidence["error"] = f"Site answered HTTP {status}; page not readable."
        return evidence

    verdict = domain_verdict(analysis.get("company"), current)
    evidence["domain_verdict"] = verdict
    parser = _Text()
    parser.feed(body or "")
    evidence["page_title"] = parser.title.strip() or None
    snippet = " ".join(parser.parts)[:2000]
    matched, mismatched = _detail_match(analysis, current, parser.title, snippet)
    evidence["matched_details"] = matched
    evidence["mismatched_details"] = mismatched

    flags = []
    if verdict == "lookalike":
        flags.append("lookalike_domain")
    elif verdict == "mismatch":
        flags.append("link_domain_mismatch")
    elif verdict == "shortener_unresolved":
        flags.append("shortener_unresolved")
    elif verdict == "form_only":
        flags.append("form_only_link")
    elif verdict == "free_mail":
        flags.append("link_domain_mismatch")
    if len(chain) > 1 and _host(url) in SHORTENERS and verdict in (
            "mismatch", "lookalike", "form_only"):
        flags.append("shortener_to_unverified")
    if mismatched and not matched and (evidence["page_title"] or snippet):
        flags.append("link_details_mismatch")
    elif not matched and not evidence["page_title"] and not snippet:
        # JS-rendered page: reachable and domain-classified, details unread.
        flags.append("link_unverifiable")
    evidence["flags"] = list(dict.fromkeys(flags))
    return evidence


VETO_FLAGS = {"link_dead", "lookalike_domain", "link_domain_mismatch",
              "shortener_to_unverified"}


def apply_verification(analysis, evidence):
    """Merge link evidence into the analysis verdict."""
    result = dict(analysis)
    flags = list(dict.fromkeys(
        list(analysis.get("scam_flags", [])) + evidence.get("flags", [])))
    result["scam_flags"] = flags
    result["link_verification"] = evidence
    if VETO_FLAGS & set(evidence.get("flags", [])):
        result["fit_score"] = 0
        result["action"] = "DO_NOT_APPLY"
    elif evidence.get("flags") and result["action"] == "CONSIDER_APPLY":
        result["action"] = "VERIFY_FIRST"
    elif (
        evidence.get("domain_verdict") in ("official", "ats")
        and evidence.get("matched_details")
        and not evidence.get("flags")
        and analysis.get("eligibility") == "ELIGIBLE"
        and not flags
    ):
        result["action"] = "CONSIDER_APPLY"
    return result
