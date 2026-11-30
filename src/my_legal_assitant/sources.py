"""Read-only official-source helpers. No scraping of private/court systems."""

from __future__ import annotations

from urllib import error, request
from urllib.parse import urlparse

OFFICIAL_HOSTS = {
    "indiacode.nic.in",
    "www.indiacode.nic.in",
    "indiacode.gov.in",
    "supremecourt.gov.in",
    "www.supremecourt.gov.in",
    "sci.gov.in",
    "judgments.ecourts.gov.in",
    "ecourts.gov.in",
    "nalsa.gov.in",
    "www.nalsa.gov.in",
    "ncw.nic.in",
    "ncwapps.nic.in",
    "www.ncw.nic.in",
    "ncpcr.gov.in",
    "www.ncpcr.gov.in",
    "wcd.nic.in",
    "www.wcd.nic.in",
    "mha.gov.in",
    "ncrb.gov.in",
    "pib.gov.in",
    "gov.in",
}

MAX_BYTES = 500_000


def is_official_source(url: str) -> bool:
    """Prefer official sources. Conservative allowlist; verify content separately."""
    host = urlparse(url).hostname or ""
    host = host.lower().rstrip(".")
    if host in OFFICIAL_HOSTS:
        return True
    return host.endswith(".gov.in") or host.endswith(".nic.in")


def fetch_official_source(url: str, *, timeout: int = 15) -> str:
    """Fetch read-only text from an official source. Never submits data."""
    if not is_official_source(url):
        raise ValueError("Only official Indian government/nic.in sources are allowed for automated checking.")
    req = request.Request(url, method="GET", headers={"User-Agent": "my_legal_assitant read-only source check"})
    try:
        with request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - official allowlist
            raw = resp.read(MAX_BYTES + 1)
    except (error.URLError, error.HTTPError, TimeoutError) as exc:
        raise RuntimeError("Official-source fetch failed; verify manually at indiacode.nic.in.") from exc
    if len(raw) > MAX_BYTES:
        raw = raw[:MAX_BYTES]
    return raw.decode("utf-8", errors="replace")
