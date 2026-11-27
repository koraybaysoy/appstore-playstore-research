"""Google Play Store search, metadata extraction, and review fetcher."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any

from google_play_scraper import Sort, app as gp_app, reviews as gp_reviews, search as gp_search

from .models import AppRecord, ReviewSample
from .utils import anonymize_reviewer_id, slugify

logger = logging.getLogger(__name__)


def _upgrade_google_image_url(url: str | None, target_size: str = "w2560-h1440-rw") -> str:
    """Request high-resolution variant from Googleusercontent CDN URLs."""
    if not url or not isinstance(url, str):
        return ""
    cleaned = url.strip()
    # Replace existing trailing '=...' resize directive with a crisp high-res spec
    if "=" in cleaned.rsplit("/", 1)[-1]:
        base = cleaned.rsplit("=", 1)[0]
        return f"{base}={target_size}"
    return f"{cleaned}={target_size}"


def _normalize_youtube_url(raw_url: str | None) -> str:
    """Convert YouTube embed links into canonical watch URLs for yt-dlp."""
    if not raw_url or not isinstance(raw_url, str):
        return ""
    url = raw_url.strip()
    m = re.search(r"youtube\.com/embed/([a-zA-Z0-9_-]{6,15})", url)
    if m:
        return f"https://www.youtube.com/watch?v={m.group(1)}"
    return url


def _format_timestamp(ts: Any) -> str:
    if isinstance(ts, (int, float)) and ts > 0:
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
    if isinstance(ts, str):
        return ts.strip()
    return ""


def search_google_play(
    query: str,
    lang: str = "en",
    country: str = "us",
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Search Google Play Store and return ranked app candidates."""
    hits = gp_search(query, lang=lang, country=country, n_hits=min(max(limit, 1), 30))
    results: list[dict[str, Any]] = []
    for item in hits[:limit]:
        app_id = item.get("appId")
        if not app_id:
            continue
        results.append({
            "store": "google_play",
            "app_id": app_id,
            "title": item.get("title") or "",
            "developer": item.get("developer") or "",
            "rating": float(item.get("score") or 0.0),
            "installs": item.get("installs") or "",
            "free": bool(item.get("free", True)),
            "price": float(item.get("price") or 0.0),
            "icon_url": item.get("icon") or "",
            "store_url": f"https://play.google.com/store/apps/details?id={app_id}&hl={lang}&gl={country}",
        })
    return results


def fetch_google_play_app(
    app_id: str,
    lang: str = "en",
    country: str = "us",
    fetch_reviews: bool = True,
    review_count: int = 15,
) -> AppRecord:
    """Fetch complete Google Play Store listing metadata, asset URLs, and reviews."""
    data = gp_app(app_id, lang=lang, country=country)
    title = (data.get("title") or "").strip()
    folder_name = f"gp_{slugify(title, 32)}_{slugify(app_id, 28)}"

    icon_url = _upgrade_google_image_url(data.get("icon"), "s512")
    feature_graphic_url = _upgrade_google_image_url(data.get("headerImage"), "w1024-h500")
    raw_shots = [
        _upgrade_google_image_url(u, "w2560-h1440")
        for u in (data.get("screenshots") or [])
        if isinstance(u, str) and u.strip()
    ]
    # Deduplicate identical base Googleusercontent image IDs (Google Play often repeats phone/tablet slots)
    screenshot_urls: list[str] = []
    seen_shot_bases: set[str] = set()
    for u in raw_shots:
        base_key = u.rsplit("=", 1)[0]
        if base_key not in seen_shot_bases:
            seen_shot_bases.add(base_key)
            screenshot_urls.append(u)

    video_urls: list[str] = []
    raw_video = _normalize_youtube_url(data.get("video"))
    if raw_video:
        video_urls.append(raw_video)

    categories: list[str] = []
    for cat in data.get("categories") or []:
        if isinstance(cat, dict) and cat.get("name"):
            categories.append(str(cat["name"]))
    primary_cat = str(data.get("genre") or (categories[0] if categories else ""))
    secondary_cats = [c for c in categories if c != primary_cat]

    review_samples: list[ReviewSample] = []
    if fetch_reviews and review_count > 0:
        try:
            revs, _ = gp_reviews(
                app_id,
                lang=lang,
                country=country,
                sort=Sort.MOST_RELEVANT,
                count=review_count,
            )
            for idx, rv in enumerate(revs, start=1):
                at = rv.get("at")
                replied_at = rv.get("repliedAt")
                review_samples.append(ReviewSample(
                    author=anonymize_reviewer_id(str(rv.get("userName") or ""), idx),
                    rating=int(rv.get("score") or 0),
                    title="",
                    text=str(rv.get("content") or ""),
                    date=at.strftime("%Y-%m-%d") if hasattr(at, "strftime") else str(at or ""),
                    version=str(rv.get("reviewCreatedVersion") or ""),
                    thumbs_up=int(rv.get("thumbsUpCount") or 0),
                    developer_reply=str(rv.get("replyContent") or ""),
                    developer_reply_date=(
                        replied_at.strftime("%Y-%m-%d")
                        if hasattr(replied_at, "strftime")
                        else str(replied_at or "")
                    ),
                ))
        except Exception as exc:  # noqa: BLE001
            logger.warning("Could not fetch Google Play reviews for %s: %s", app_id, exc)

    record = AppRecord(
        store="google_play",
        app_id=app_id,
        folder_name=folder_name,
        country=country.lower(),
        lang=lang.lower(),
        store_url=data.get("url") or f"https://play.google.com/store/apps/details?id={app_id}&hl={lang}&gl={country}",
        title=title,
        subtitle_or_short_desc=(data.get("summary") or "").strip(),
        promotional_text="",
        description=(data.get("description") or "").strip(),
        description_html=(data.get("descriptionHTML") or "").strip(),
        developer=(data.get("developer") or "").strip(),
        developer_id=str(data.get("developerId") or ""),
        developer_website=(data.get("developerWebsite") or "").strip(),
        category=primary_cat,
        secondary_categories=secondary_cats,
        tags=[str(data.get("genreId"))] if data.get("genreId") else [],
        rating=round(float(data.get("score") or 0.0), 2),
        ratings_count=int(data.get("ratings") or 0),
        reviews_count=int(data.get("reviews") or 0),
        installs=str(data.get("installs") or ""),
        min_installs=int(data.get("minInstalls") or 0),
        price=float(data.get("price") or 0.0),
        currency=str(data.get("currency") or "USD"),
        free=bool(data.get("free", True)),
        offers_iap=bool(data.get("offersIAP", False)),
        iap_price_range=str(data.get("inAppProductPrice") or ""),
        ad_supported=data.get("containsAds"),
        content_rating=str(data.get("contentRating") or ""),
        version=str(data.get("version") or ""),
        released_date=str(data.get("released") or ""),
        last_updated=_format_timestamp(data.get("updated")),
        whats_new=(data.get("recentChanges") or "").strip(),
        icon_url=icon_url,
        feature_graphic_url=feature_graphic_url,
        screenshot_phone_urls=screenshot_urls,
        screenshot_tablet_urls=[],
        video_urls=video_urls,
        reviews=review_samples,
        fetched_at=datetime.now(tz=timezone.utc).isoformat(),
        raw_extra={
            "histogram": data.get("histogram"),
            "videoImage": data.get("videoImage") or "",
            "contentRatingDescription": data.get("contentRatingDescription") or "",
            "privacyPolicy": data.get("privacyPolicy") or "",
            "realInstalls": data.get("realInstalls") or 0,
        },
    )
    return record
