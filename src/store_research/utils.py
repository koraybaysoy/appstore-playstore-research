"""Security-first utilities: path guards, SSRF/DNS validation, robots.txt, PII anonymization, HTTP client, fonts."""

from __future__ import annotations

import ipaddress
import logging
import os
import re
import socket
import threading
import unicodedata
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qs, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from PIL import ImageFont
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import (
    ALLOWED_ASSET_HOST_SUFFIXES,
    DEFAULT_USER_AGENT,
    REQUEST_TIMEOUT_SEC,
)

logger = logging.getLogger(__name__)

_WINDOWS_RESERVED_NAMES = frozenset({
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
})

_ROBOTS_LOCK = threading.Lock()
_ROBOTS_CACHE: dict[str, RobotFileParser | None] = {}
MAX_SAFE_REDIRECTS = 5


def slugify(value: str, max_len: int = 48) -> str:
    """Convert arbitrary text into a strictly safe ASCII filesystem slug."""
    if not isinstance(value, str):
        return "item"
    normalized = unicodedata.normalize("NFKD", value)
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


def anonymize_reviewer_id(raw_author: str, index: int) -> str:
    """Return a KVKK/GDPR-safe anonymized reviewer token instead of personal usernames."""
    _ = raw_author
    return f"reviewer_{max(1, int(index)):02d}"


def verify_host_public_dns(host: str) -> None:
    """Resolve hostname via DNS and block any loopback, private, link-local, or reserved IP."""
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except OSError as exc:
        raise ValueError(f"DNS lookup failed for host {host!r}: {exc}") from exc
    if not infos:
        raise ValueError(f"DNS returned no addresses for host {host!r}")
    for entry in infos:
        ip_str = entry[4][0]
        ip_obj = ipaddress.ip_address(ip_str)
        if not ip_obj.is_global:
            raise ValueError(f"Blocked non-public IP resolution ({ip_str}) for host {host!r}")


def validate_asset_url(url: str, check_dns: bool = False) -> str:
    """Validate an asset or store URL against scheme, IP, domain allow-list, and optional DNS check."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Empty URL")
    trimmed = url.strip()
    parsed = urlparse(trimmed)
    if parsed.scheme not in ("https", "http"):
        raise ValueError(f"Disallowed URL scheme: {parsed.scheme!r}")
    if parsed.scheme == "http":
        trimmed = "https://" + trimmed[len("http://"):]
        parsed = urlparse(trimmed)
    host = (parsed.hostname or "").lower().strip(".")
    if not host:
        raise ValueError("Missing hostname in URL")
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
    if check_dns:
        verify_host_public_dns(host)
    return trimmed


def is_url_allowed_by_robots(
    url: str,
    user_agent: str = DEFAULT_USER_AGENT,
    timeout: int = 8,
) -> bool:
    """Check robots.txt for the target origin (cached per origin; respects Disallow rules)."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    origin = f"{parsed.scheme}://{parsed.netloc}"
    with _ROBOTS_LOCK:
        cached = _ROBOTS_CACHE.get(origin)
        in_cache = origin in _ROBOTS_CACHE

    if not in_cache:
        parser: RobotFileParser | None = None
        robots_url = f"{origin}/robots.txt"
        try:
            safe_robots = validate_asset_url(robots_url, check_dns=True)
            resp = requests.get(
                safe_robots,
                headers={"User-Agent": user_agent},
                timeout=timeout,
                allow_redirects=False,
            )
            if resp.status_code == 200 and resp.text:
                rp = RobotFileParser()
                rp.parse(resp.text.splitlines())
                parser = rp
            elif resp.status_code in (401, 403):
                # Strict fallback: explicit auth denial on robots.txt -> disallow scraping
                rp = RobotFileParser()
                rp.parse(["User-agent: *", "Disallow: /"])
                parser = rp
        except Exception as exc:  # noqa: BLE001
            logger.debug("robots.txt lookup skipped for %s: %s", origin, exc)
            parser = None
        with _ROBOTS_LOCK:
            _ROBOTS_CACHE[origin] = parser
        cached = parser

    if cached is None:
        return True
    return bool(cached.can_fetch(user_agent, url) and cached.can_fetch("*", url))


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


def safe_http_get(
    session: requests.Session,
    url: str,
    params: dict[str, str | int] | None = None,
    timeout: int = REQUEST_TIMEOUT_SEC,
    stream: bool = False,
) -> requests.Response:
    """Perform an HTTPS GET validating allow-list and public DNS on every redirect hop."""
    current = validate_asset_url(url, check_dns=True)
    current_params = params
    for _ in range(MAX_SAFE_REDIRECTS + 1):
        resp = session.get(
            current,
            params=current_params,
            timeout=timeout,
            stream=stream,
            allow_redirects=False,
        )
        current_params = None
        if resp.status_code in (301, 302, 303, 307, 308) and resp.headers.get("Location"):
            next_url = urljoin(current, resp.headers["Location"])
            resp.close()
            current = validate_asset_url(next_url, check_dns=True)
            continue
        return resp
    raise ValueError(f"Too many redirects when fetching {url}")


def http_get_json(
    session: requests.Session,
    url: str,
    params: dict[str, str | int] | None = None,
    timeout: int = REQUEST_TIMEOUT_SEC,
) -> dict:
    """Perform an HTTPS GET and decode JSON safely."""
    resp = safe_http_get(session, url, params=params, timeout=timeout, stream=False)
    resp.raise_for_status()
    return resp.json()


def load_ui_font(size: int = 14) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a crisp TrueType font with Turkish/UTF-8 glyph coverage across Windows/macOS/Linux."""
    candidates = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "DejaVuSans.ttf",
        "arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def parse_store_target(
    raw: str,
) -> tuple[Literal["google_play", "apple_app_store", "query"], str, str | None]:
    """Classify a user target string into (kind, identifier, optional_country)."""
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
    m_apple = re.fullmatch(r"(?:id)?(\d{7,12})", text, flags=re.IGNORECASE)
    if m_apple:
        return ("apple_app_store", m_apple.group(1), None)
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
