"""Security-first utilities: path guards, URL validation, HTTP client, input parsing."""

from __future__ import annotations

import ipaddress
import os
import re
import unicodedata
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qs, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import (
    ALLOWED_ASSET_HOST_SUFFIXES,
    DEFAULT_USER_AGENT,
    REQUEST_TIMEOUT_SEC,
)

_WINDOWS_RESERVED_NAMES = frozenset({
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
})


def slugify(value: str, max_len: int = 48) -> str:
    """Convert arbitrary text into a strictly safe ASCII filesystem slug."""
    if not isinstance(value, str):
        return "item"
    normalized = unicodedata.normalize("NFKD", value)
    # Transliterate common Turkish characters before ASCII folding
    tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    cleaned = normalized.translate(tr_map).encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", cleaned.lower()).strip("-")
    cleaned = cleaned[:max_len].strip("-")
    if not cleaned or cleaned in _WINDOWS_RESERVED_NAMES:
        return "app-item"
    return cleaned


def safe_join(base_dir: Path, *parts: str) -> Path:
    """Join path segments under base_dir and strictly block path traversal."""
    base_resolved = base_dir.resolve()
    sanitized_parts: list[str] = []
    for part in parts:
        if not part or part in (".", "..") or "\x00" in part:
            raise ValueError(f"Invalid path segment: {part!r}")
        if os.path.isabs(part) or "/" in part or "\\" in part:
            raise ValueError(f"Path segment must not contain separators: {part!r}")
        sanitized_parts.append(part)
    candidate = base_resolved.joinpath(*sanitized_parts).resolve()
    base_prefix = str(base_resolved) + os.sep
    if candidate != base_resolved and not str(candidate).startswith(base_prefix):
        raise ValueError(f"Path traversal blocked: {candidate} escapes {base_resolved}")
    return candidate


def validate_asset_url(url: str) -> str:
    """Validate an asset or store URL against scheme, IP, and domain allow-list."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Empty URL")
    trimmed = url.strip()
    parsed = urlparse(trimmed)
    if parsed.scheme not in ("https", "http"):
        raise ValueError(f"Disallowed URL scheme: {parsed.scheme!r}")
    if parsed.scheme == "http":
        # Upgrade known store CDN links to HTTPS
        trimmed = "https://" + trimmed[len("http://"):]
        parsed = urlparse(trimmed)
    host = (parsed.hostname or "").lower().strip(".")
    if not host:
        raise ValueError("Missing hostname in URL")
    # Reject raw IP addresses (SSRF defense against loopback/metadata endpoints)
    try:
        ipaddress.ip_address(host)
        raise ValueError(f"Direct IP URLs are not allowed: {host}")
    except ValueError as exc:
        if "Direct IP URLs" in str(exc):
            raise
    if host in ("localhost", "localhost.localdomain"):
        raise ValueError("Localhost URLs are not allowed")
    allowed = any(
        host == suffix or host.endswith("." + suffix)
        for suffix in ALLOWED_ASSET_HOST_SUFFIXES
    )
    if not allowed:
        raise ValueError(f"Host {host!r} is not in the store/CDN allow-list")
    return trimmed


def create_http_session(lang: str = "en", country: str = "us") -> requests.Session:
    """Create a resilient requests.Session with retries and clean headers."""
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.8,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET", "HEAD"}),
    )
    adapter = HTTPAdapter(max_retries=retries, pool_connections=12, pool_maxsize=12)
    session.mount("https://", adapter)
    session.headers.update({
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept-Language": f"{lang}-{country.upper()},{lang};q=0.9,en;q=0.8",
    })
    return session


def http_get_json(
    session: requests.Session,
    url: str,
    params: dict[str, str | int] | None = None,
    timeout: int = REQUEST_TIMEOUT_SEC,
) -> dict:
    """Perform an HTTPS GET and decode JSON safely."""
    safe_url = validate_asset_url(url)
    resp = session.get(safe_url, params=params, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def parse_store_target(
    raw: str,
) -> tuple[Literal["google_play", "apple_app_store", "query"], str, str | None]:
    """Classify a user target string into (kind, identifier, optional_country).

    Examples:
        - 'https://play.google.com/store/apps/details?id=com.supercell.clashroyale'
          -> ('google_play', 'com.supercell.clashroyale', None)
        - 'https://apps.apple.com/tr/app/clash-royale/id1053012308'
          -> ('apple_app_store', '1053012308', 'tr')
        - 'com.supercell.clashroyale' -> ('google_play', 'com.supercell.clashroyale', None)
        - 'id1053012308' or '1053012308' -> ('apple_app_store', '1053012308', None)
        - 'merge puzzle game' -> ('query', 'merge puzzle game', None)
    """
    text = raw.strip()
    if text.startswith(("http://", "https://")):
        parsed = urlparse(text)
        host = (parsed.hostname or "").lower()
        if "play.google.com" in host:
            qs = parse_qs(parsed.query)
            app_id = (qs.get("id") or [""])[0].strip()
            gl = (qs.get("gl") or [None])[0]
            if app_id:
                return ("google_play", app_id, gl.lower() if gl else None)
        if "apps.apple.com" in host or "itunes.apple.com" in host:
            m_id = re.search(r"/id(\d+)", parsed.path)
            m_country = re.match(r"^/([a-zA-Z]{2})/app/", parsed.path)
            if m_id:
                country = m_country.group(1).lower() if m_country else None
                return ("apple_app_store", m_id.group(1), country)
    # Direct Apple ID format
    m_apple = re.fullmatch(r"(?:id)?(\d{7,12})", text, flags=re.IGNORECASE)
    if m_apple:
        return ("apple_app_store", m_apple.group(1), None)
    # Direct Android package format (e.g. com.company.appname)
    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z0-9_]+){1,}", text):
        return ("google_play", text, None)
    return ("query", text, None)


def format_bytes(num_bytes: int) -> str:
    """Human-readable byte formatter."""
    if num_bytes <= 0:
        return "0 B"
    units = ("B", "KB", "MB", "GB")
    value = float(num_bytes)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{num_bytes} B"
