"""Apple App Store search, iTunes Lookup API, web page scraper (subtitle/videos/events), and RSS reviews."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

from bs4 import BeautifulSoup

from .config import REQUEST_TIMEOUT_SEC
from .models import AppRecord, IAPItem, InAppEvent, ReviewSample
from .utils import (
    anonymize_reviewer_id,
    create_http_session,
    http_get_json,
    is_url_allowed_by_robots,
    safe_http_get,
    slugify,
)

logger = logging.getLogger(__name__)


def _upgrade_apple_image_url(url: str | None, target_width: int = 1284) -> str:
    """Upgrade Apple mzstatic artwork URLs to high-resolution PNG/JPG."""
    if not url or not isinstance(url, str):
        return ""
    cleaned = url.strip()
    # Replace template placeholders like {w}x{h}bb.{f} or {w}x{h}{c}.{f}
    if "{w}" in cleaned and "{h}" in cleaned:
        cleaned = (
            cleaned.replace("{w}", str(target_width))
            .replace("{h}", str(target_width))
            .replace("{c}", "bb")
            .replace("{f}", "png")
        )
        return cleaned
    # Upgrade icon URLs such as 512x512bb.jpg -> 1024x1024bb.png
    cleaned = re.sub(r"/\d+x\d+bb\.(jpg|jpeg|webp)$", "/1024x1024bb.png", cleaned)
    return cleaned


def search_app_store(
    query: str,
    country: str = "us",
    lang: str = "en",
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Search Apple App Store via official iTunes Search API."""
    session = create_http_session(lang=lang, country=country)
    payload = http_get_json(
        session,
        "https://itunes.apple.com/search",
        params={
            "term": query,
            "country": country.lower(),
            "entity": "software",
            "limit": min(max(limit, 1), 30),
        },
    )
    results: list[dict[str, Any]] = []
    for item in payload.get("results") or []:
        track_id = item.get("trackId")
        if not track_id:
            continue
        results.append({
            "store": "apple_app_store",
            "app_id": str(track_id),
            "bundle_id": str(item.get("bundleId") or ""),
            "title": str(item.get("trackName") or ""),
            "developer": str(item.get("artistName") or ""),
            "rating": round(float(item.get("averageUserRating") or 0.0), 2),
            "ratings_count": int(item.get("userRatingCount") or 0),
            "free": float(item.get("price") or 0.0) == 0.0,
            "price": float(item.get("price") or 0.0),
            "icon_url": item.get("artworkUrl512") or item.get("artworkUrl100") or "",
            "store_url": item.get("trackViewUrl") or f"https://apps.apple.com/{country.lower()}/app/id{track_id}",
        })
    return results


def _walk_json_extract(node: Any, state: dict[str, Any], target_app_id: str = "") -> None:
    """Recursively traverse Apple's serialized-server-data JSON for rich fields."""
    if isinstance(node, dict):
        # 1. Preview videos (.m3u8 HLS playlists or direct .mp4)
        for key in ("videoUrl", "previewUrl", "url", "hlsUrl", "streamUrl"):
            val = node.get(key)
            if isinstance(val, str) and (".m3u8" in val or ".mp4" in val or ".mov" in val):
                if "apple.com" in val or "mzstatic.com" in val:
                    state["videos"].append(val)

        # 2. Main App Subtitle (Apple strict limit is 30 chars; ignore In-App Event subtitles!)
        sub = node.get("subtitle")
        is_event_node = any(k in node for k in ("badge", "eventStartDate", "eventEndDate", "appEventId"))
        if isinstance(sub, str) and not is_event_node:
            sub_clean = sub.strip()
            low = sub_clean.lower()
            if (
                2 <= len(sub_clean) <= 32
                and low not in ("free", "get", "in-app purchases", "open", "view", "offers in-app purchases")
            ):
                node_id = str(node.get("adamId") or node.get("id") or "")
                if target_app_id and node_id == target_app_id:
                    state["subtitle"] = sub_clean
                elif not state["subtitle"] and ("lockup" in str(node.get("$kind") or "").lower() or "appName" in node):
                    state["subtitle"] = sub_clean

        # 3. Promotional text
        promo = node.get("promotionalText") or node.get("promoText")
        if isinstance(promo, str) and promo.strip() and not state["promo_text"]:
            state["promo_text"] = promo.strip()

        # 4. In-App Purchases items
        if node.get("title") in ("In-App Purchases", "Uygulama İçi Satın Alımlar") and isinstance(node.get("items"), list):
            for sub_item in node["items"]:
                if isinstance(sub_item, dict):
                    label = sub_item.get("title") or sub_item.get("text") or sub_item.get("leadingText")
                    price = sub_item.get("trailingText") or sub_item.get("price") or sub_item.get("subtitle") or ""
                    if isinstance(label, str) and label.strip():
                        state["iaps"].append((label.strip(), str(price).strip()))

        # 5. In-App Events
        badge = node.get("badge") or node.get("kind")
        if (
            isinstance(badge, str)
            and any(k in badge.upper() for k in ("EVENT", "CHALLENGE", "SEASON", "UPDATE", "COMPETITION", "PREMIERE"))
            and isinstance(node.get("title"), str)
            and isinstance(node.get("subtitle"), str)
        ):
            state["events"].append({
                "badge": badge.strip(),
                "title": node["title"].strip(),
                "subtitle": node["subtitle"].strip(),
                "description": str(node.get("detail") or node.get("description") or "").strip(),
            })

        for v in node.values():
            _walk_json_extract(v, state, target_app_id=target_app_id)
    elif isinstance(node, list):
        for item in node:
            _walk_json_extract(item, state, target_app_id=target_app_id)


def _scrape_apple_web_extras(
    session,
    app_id: str,
    country: str,
) -> dict[str, Any]:
    """Fetch apps.apple.com HTML to recover Subtitle, Promo Text, IAPs, Events, and Preview Videos."""
    extras: dict[str, Any] = {
        "subtitle": "",
        "promo_text": "",
        "videos": [],
        "iaps": [],
        "events": [],
    }
    for platform in ("iphone", "ipad"):
        url = f"https://apps.apple.com/{country.lower()}/app/id{app_id}?platform={platform}"
        if not is_url_allowed_by_robots(url):
            logger.info("Skipping Apple web scrape due to robots.txt: %s", url)
            break
        try:
            resp = safe_http_get(session, url, timeout=REQUEST_TIMEOUT_SEC)
            if resp.status_code != 200:
                continue
            html = resp.text
            soup = BeautifulSoup(html, "html.parser")

            # HTML fallback for subtitle (<h2 class="product-header__subtitle ...">)
            if not extras["subtitle"]:
                h2 = soup.select_one("h2.product-header__subtitle, h2.subtitle")
                if h2 and h2.get_text(strip=True):
                    extras["subtitle"] = h2.get_text(strip=True)

            # Parse <script id="serialized-server-data"> (modern Apple App Store web payload)
            script_tag = soup.find("script", id="serialized-server-data")
            if script_tag and script_tag.string:
                try:
                    data = json.loads(script_tag.string)
                    _walk_json_extract(data, extras, target_app_id=app_id)
                except json.JSONDecodeError:
                    pass

            # Regex fallback for HLS / MP4 preview video URLs embedded anywhere in SSR JSON
            for match in re.findall(
                r"https://[a-zA-Z0-9._-]+\.(?:apple\.com|mzstatic\.com)/[^\"'\\s<>]+?\.(?:m3u8|mp4|mov)",
                html,
            ):
                clean_match = match.replace("\\u002F", "/").replace("\\/", "/")
                if clean_match not in extras["videos"]:
                    extras["videos"].append(clean_match)

            # Parse HTML list of In-App Purchases if not found in JSON
            if not extras["iaps"]:
                for li in soup.select("li.list-with-numbers__item"):
                    name_el = li.select_one(".list-with-numbers__item__title")
                    price_el = li.select_one(".list-with-numbers__item__price")
                    if name_el:
                        extras["iaps"].append((
                            name_el.get_text(strip=True),
                            price_el.get_text(strip=True) if price_el else "",
                        ))

            # If we already found subtitle + at least one video on iPhone, skip redundant iPad request
            if extras["subtitle"] and extras["videos"]:
                break
        except Exception as exc:  # noqa: BLE001
            logger.debug("Apple web scrape (%s) error for %s: %s", platform, app_id, exc)

    # Deduplicate videos while preserving order, preferring master .m3u8 or .mp4
    seen_videos: list[str] = []
    for v in extras["videos"]:
        if v not in seen_videos and not v.endswith(("poster.mp4",)):
            seen_videos.append(v)
    extras["videos"] = seen_videos[:3]

    # Deduplicate IAPs
    seen_iaps: list[tuple[str, str]] = []
    seen_names: set[str] = set()
    for name, price in extras["iaps"]:
        if name not in seen_names:
            seen_names.add(name)
            seen_iaps.append((name, price))
    extras["iaps"] = seen_iaps[:15]
    return extras


def _fetch_apple_reviews(
    session,
    app_id: str,
    country: str,
    limit: int = 15,
    anonymize: bool = True,
) -> list[ReviewSample]:
    """Fetch recent App Store reviews from Apple's public customer reviews RSS JSON feed."""
    url = f"https://itunes.apple.com/{country.lower()}/rss/customerreviews/id={app_id}/sortBy=mostRecent/json"
    samples: list[ReviewSample] = []
    try:
        payload = http_get_json(session, url)
        entries = (payload.get("feed") or {}).get("entry") or []
        if isinstance(entries, dict):
            entries = [entries]
        for entry in entries:
            if not isinstance(entry, dict) or "im:rating" not in entry:
                continue
            updated = str((entry.get("updated") or {}).get("label") or "")[:10]
            raw_author = str(((entry.get("author") or {}).get("name") or {}).get("label") or "")
            author_val = anonymize_reviewer_id(raw_author, len(samples) + 1) if anonymize else raw_author
            samples.append(ReviewSample(
                author=author_val,
                rating=int((entry.get("im:rating") or {}).get("label") or 0),
                title=str((entry.get("title") or {}).get("label") or ""),
                text=str((entry.get("content") or {}).get("label") or ""),
                date=updated,
                version=str((entry.get("im:version") or {}).get("label") or ""),
                thumbs_up=int((entry.get("im:voteSum") or {}).get("label") or 0),
            ))
            if len(samples) >= limit:
                break
    except Exception as exc:  # noqa: BLE001
        logger.debug("Could not fetch Apple RSS reviews for %s: %s", app_id, exc)
    return samples


def fetch_app_store_app(
    app_id: str,
    country: str = "us",
    lang: str = "en",
    fetch_reviews: bool = True,
    review_count: int = 15,
    official_only: bool = False,
) -> AppRecord:
    """Fetch Apple App Store listing via iTunes Lookup API, optional Web SSR Scraper, and RSS Reviews."""
    clean_id = re.sub(r"\D+", "", str(app_id))
    if not clean_id:
        raise ValueError(f"Invalid Apple App Store ID: {app_id!r}")

    session = create_http_session(lang=lang, country=country)
    lookup = http_get_json(
        session,
        "https://itunes.apple.com/lookup",
        params={"id": clean_id, "country": country.lower()},
    )
    results = lookup.get("results") or []
    if not results:
        raise ValueError(f"Apple App Store app not found for id={clean_id} in country={country}")
    info = results[0]

    if official_only:
        extras: dict[str, Any] = {"subtitle": "", "promo_text": "", "videos": [], "iaps": [], "events": []}
    else:
        extras = _scrape_apple_web_extras(session, clean_id, country)
    reviews = _fetch_apple_reviews(session, clean_id, country, limit=review_count, anonymize=True) if fetch_reviews else []

    title = str(info.get("trackName") or "").strip()
    folder_name = f"ios_{slugify(title, 32)}_{clean_id}"
    genres = [str(g) for g in (info.get("genres") or []) if g]
    primary_cat = str(info.get("primaryGenreName") or (genres[0] if genres else ""))
    secondary_cats = [g for g in genres if g != primary_cat]

    icon_url = _upgrade_apple_image_url(info.get("artworkUrl512") or info.get("artworkUrl100"))
    phone_shots = [
        _upgrade_apple_image_url(u)
        for u in (info.get("screenshotUrls") or [])
        if isinstance(u, str) and u.strip()
    ]
    ipad_shots = [
        _upgrade_apple_image_url(u)
        for u in (info.get("ipadScreenshotUrls") or [])
        if isinstance(u, str) and u.strip()
    ]

    iap_items = [IAPItem(name=n, price=p) for n, p in extras["iaps"]]
    events = [
        InAppEvent(
            title=ev["title"],
            subtitle=ev.get("subtitle", ""),
            badge=ev.get("badge", ""),
            description=ev.get("description", ""),
        )
        for ev in extras["events"]
    ]

    last_updated = str(info.get("currentVersionReleaseDate") or "")[:10]
    released = str(info.get("releaseDate") or "")[:10]

    record = AppRecord(
        store="apple_app_store",
        app_id=clean_id,
        folder_name=folder_name,
        country=country.lower(),
        lang=lang.lower(),
        store_url=str(info.get("trackViewUrl") or f"https://apps.apple.com/{country.lower()}/app/id{clean_id}"),
        title=title,
        subtitle_or_short_desc=extras["subtitle"],
        promotional_text=extras["promo_text"],
        description=str(info.get("description") or "").strip(),
        description_html="",
        developer=str(info.get("artistName") or "").strip(),
        developer_id=str(info.get("artistId") or ""),
        developer_website=str(info.get("sellerUrl") or "").strip(),
        category=primary_cat,
        secondary_categories=secondary_cats,
        tags=[str(t) for t in (info.get("advisories") or [])],
        rating=round(float(info.get("averageUserRating") or 0.0), 2),
        ratings_count=int(info.get("userRatingCount") or 0),
        reviews_count=int(info.get("userRatingCount") or 0),
        installs="",
        min_installs=0,
        price=float(info.get("price") or 0.0),
        currency=str(info.get("currency") or "USD"),
        free=float(info.get("price") or 0.0) == 0.0,
        offers_iap=bool(iap_items),
        iap_price_range=(
            f"{iap_items[0].price} - {iap_items[-1].price}"
            if len(iap_items) >= 2 and iap_items[0].price
            else (iap_items[0].price if iap_items else "")
        ),
        iap_items=iap_items,
        ad_supported=None,
        content_rating=str(info.get("contentAdvisoryRating") or info.get("trackContentRating") or ""),
        size_bytes=int(info.get("fileSizeBytes") or 0),
        version=str(info.get("version") or ""),
        released_date=released,
        last_updated=last_updated,
        whats_new=str(info.get("releaseNotes") or "").strip(),
        languages=[str(lc) for lc in (info.get("languageCodesISO2A") or [])],
        in_app_events=events,
        icon_url=icon_url,
        feature_graphic_url="",
        screenshot_phone_urls=phone_shots,
        screenshot_tablet_urls=ipad_shots,
        video_urls=extras["videos"],
        reviews=reviews,
        fetched_at=datetime.now(tz=timezone.utc).isoformat(),
        raw_extra={
            "bundleId": info.get("bundleId") or "",
            "minimumOsVersion": info.get("minimumOsVersion") or "",
            "supportedDevicesCount": len(info.get("supportedDevices") or []),
            "isGameCenterEnabled": bool(info.get("isGameCenterEnabled", False)),
        },
    )
    return record
