"""Strongly typed data models for store listings, assets, evidence ledgers, and ASO metrics."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ImageAsset:
    """Metadata for a single downloaded visual asset."""

    kind: str  # icon | feature_graphic | screenshot_phone | screenshot_tablet | video_poster
    source_url: str
    local_path: str = ""  # relative to app directory
    width: int = 0
    height: int = 0
    orientation: str = ""  # portrait | landscape | square
    aspect_ratio: str = ""
    file_size_bytes: int = 0
    image_format: str = ""
    dominant_colors: list[str] = field(default_factory=list)
    downloaded: bool = False
    error: str = ""


@dataclass
class VideoAsset:
    """Metadata for a downloaded store preview/promo video and its storyboard."""

    source_url: str
    platform_hint: str = ""  # youtube | apple_hls | apple_mp4
    local_path: str = ""  # relative to app directory
    width: int = 0
    height: int = 0
    duration_sec: float = 0.0
    fps: float = 0.0
    file_size_bytes: int = 0
    frame_paths: list[str] = field(default_factory=list)
    storyboard_path: str = ""
    downloaded: bool = False
    error: str = ""


@dataclass
class ReviewSample:
    """Representative store review with anonymized author ID and optional developer reply."""

    author: str = ""
    rating: int = 0
    title: str = ""
    text: str = ""
    date: str = ""
    version: str = ""
    thumbs_up: int = 0
    developer_reply: str = ""
    developer_reply_date: str = ""


@dataclass
class IAPItem:
    """In-App Purchase item displayed on the store page."""

    name: str
    price: str = ""


@dataclass
class InAppEvent:
    """Apple In-App Event or Google Play LiveOps promotional content."""

    title: str
    subtitle: str = ""
    badge: str = ""
    description: str = ""


@dataclass
class EvidenceItem:
    """Traceable local or store evidence reference for auditable ASO claims."""

    evidence_id: str
    category: str  # store_meta | icon | feature_graphic | screenshot | video | reviews
    label: str
    source_path_or_url: str
    detail: str = ""


@dataclass
class AssetInventory:
    """Complete inventory of downloaded visual and video assets for one listing."""

    icon: ImageAsset | None = None
    feature_graphic: ImageAsset | None = None
    screenshots_phone: list[ImageAsset] = field(default_factory=list)
    screenshots_tablet: list[ImageAsset] = field(default_factory=list)
    screenshots_sheet_path: str = ""
    videos: list[VideoAsset] = field(default_factory=list)


@dataclass
class ASOMetrics:
    """Deterministic ASO/SEO metrics, copy naturalness audit, and baseline 0-100 scorecard."""

    brand_tier: str = "Challenger"  # Dominant | Established | Challenger
    title_chars: int = 0
    title_limit: int = 30
    subtitle_chars: int = 0
    subtitle_limit: int = 30
    description_chars: int = 0
    description_words: int = 0
    title_subtitle_overlap: list[str] = field(default_factory=list)
    prohibited_flags: list[str] = field(default_factory=list)
    top_unigrams: list[dict[str, Any]] = field(default_factory=list)
    top_bigrams: list[dict[str, Any]] = field(default_factory=list)
    top_trigrams: list[dict[str, Any]] = field(default_factory=list)
    title_keywords_in_desc_density: float = 0.0
    uses_html_formatting: bool = False
    has_cta: bool = False
    has_social_proof: bool = False
    first_3_lines: str = ""
    days_since_update: int | None = None
    developer_reply_rate: float = 0.0
    negative_review_themes: list[str] = field(default_factory=list)
    copy_naturalness_score: int = 100
    copy_slop_flags: list[str] = field(default_factory=list)
    dimension_scores: dict[str, float] = field(default_factory=dict)
    total_score: float = 0.0
    grade: str = "C"
    automated_flags: list[str] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)


@dataclass
class AppRecord:
    """Normalized cross-platform App Store / Google Play listing record."""

    store: str  # google_play | apple_app_store
    app_id: str
    folder_name: str = ""
    country: str = "us"
    lang: str = "en"
    store_url: str = ""
    title: str = ""
    subtitle_or_short_desc: str = ""
    promotional_text: str = ""
    description: str = ""
    description_html: str = ""
    developer: str = ""
    developer_id: str = ""
    developer_website: str = ""
    category: str = ""
    secondary_categories: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    rating: float = 0.0
    ratings_count: int = 0
    reviews_count: int = 0
    installs: str = ""
    min_installs: int = 0
    price: float = 0.0
    currency: str = "USD"
    free: bool = True
    offers_iap: bool = False
    iap_price_range: str = ""
    iap_items: list[IAPItem] = field(default_factory=list)
    ad_supported: bool | None = None
    content_rating: str = ""
    size_bytes: int = 0
    version: str = ""
    released_date: str = ""
    last_updated: str = ""
    whats_new: str = ""
    languages: list[str] = field(default_factory=list)
    in_app_events: list[InAppEvent] = field(default_factory=list)
    # Raw media URLs prior to downloading
    icon_url: str = ""
    feature_graphic_url: str = ""
    screenshot_phone_urls: list[str] = field(default_factory=list)
    screenshot_tablet_urls: list[str] = field(default_factory=list)
    video_urls: list[str] = field(default_factory=list)
    # Enriched fields
    reviews: list[ReviewSample] = field(default_factory=list)
    assets: AssetInventory = field(default_factory=AssetInventory)
    aso: ASOMetrics = field(default_factory=ASOMetrics)
    evidence_ledger: list[EvidenceItem] = field(default_factory=list)
    is_own_app: bool = False
    fetched_at: str = ""
    raw_extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ResearchRun:
    """Top-level manifest for one research campaign."""

    run_id: str
    campaign_name: str
    query: str
    stores: list[str]
    country: str
    lang: str
    created_at: str
    output_dir: str
    official_only: bool = False
    own_app_target: str = ""
    apps: list[AppRecord] = field(default_factory=list)
    cross_analysis: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
