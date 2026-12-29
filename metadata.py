"""Opt-in HTML previews. Never follow redirects or fetch subresources."""

import asyncio
import ipaddress
import re
import socket
from html.parser import HTMLParser

import aiohttp
from fastapi import HTTPException
from yarl import URL

LIMIT = 256 * 1024
BLOCKED = (
    "localhost",
    "local",
    "internal",
    "whatsapp.com",
    "whatsapp.net",
    "wa.me",
    "telegram.org",
    "telegram.me",
    "telegram.dog",
    "t.me",
    "telegra.ph",
    "linkedin.com",
    "lnkd.in",
)


def check_url(raw):
    try:
        url = URL(raw)
        host = (url.raw_host or "").rstrip(".")
        if (
            url.scheme != "https"
            or url.port != 443
            or url.user is not None
            or url.password is not None
            or "." not in host
            or not re.fullmatch(r"[a-z0-9.-]+[.][a-z]+", host)
            or any(host == d or host.endswith("." + d) for d in BLOCKED)
        ):
            raise ValueError
        return url.with_host(host).with_fragment(None)
    except (ValueError, UnicodeError):
        raise HTTPException(
            422, "Use a public HTTPS job site without credentials."
        ) from None


async def resolve(host):
    return await asyncio.get_running_loop().getaddrinfo(
        host, 443, family=socket.AF_INET, type=socket.SOCK_STREAM
    )


async def public_ip(host):
    answers = await resolve(host)
    ips = [ipaddress.IPv4Address(record[4][0]) for record in answers]
    if not ips or any(
        not ip.is_global or ip.is_multicast or ip.is_reserved for ip in ips
    ):
        raise HTTPException(422, "Destination is not a public address.")
    return str(ips[0])


async def read_page(url, ip):
    # Connect to the checked address. Preserve the original TLS identity and Host.
    headers = {
        "Host": url.raw_host,
        "Accept": "text/html",
        "Accept-Encoding": "identity",
    }
    async with (
        aiohttp.ClientSession(
            auto_decompress=False, trust_env=False, cookie_jar=aiohttp.DummyCookieJar()
        ) as session,
        session.get(
            url.with_host(ip),
            headers=headers,
            allow_redirects=False,
            server_hostname=url.raw_host,
        ) as response,
    ):
        if (
            response.status != 200
            or response.content_type != "text/html"
            or response.headers.get("Content-Encoding", "identity") != "identity"
        ):
            raise HTTPException(502, "Expected a direct, uncompressed HTML page.")
        data = bytearray()
        async for chunk in response.content.iter_chunked(8192):
            if len(data) + len(chunk) > LIMIT:
                raise HTTPException(413, "Page exceeds 256 KiB.")
            data.extend(chunk)
        return data.decode("utf-8", errors="replace")


class Preview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = self.description = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            values = dict(attrs)
            if (values.get("name") or "").lower() == "description":
                self.description = (values.get("content") or "")[:500]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, text):
        if self.in_title:
            self.title = (self.title + text)[:200]


async def preview(raw):
    url = check_url(raw)
    try:
        async with asyncio.timeout(5):
            page = await read_page(url, await public_ip(url.raw_host))
    except TimeoutError:
        raise HTTPException(504, "Lookup timed out.") from None
    except (aiohttp.ClientError, OSError, ValueError):
        raise HTTPException(502, "Could not load the page.") from None
    parser = Preview()
    parser.feed(page)
    return {"title": parser.title.strip(), "description": parser.description.strip()}
