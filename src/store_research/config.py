"""Central configuration, platform specs, and security boundaries."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESEARCH_DIR = PROJECT_ROOT / "research"

# HTTP / Download settings
REQUEST_TIMEOUT_SEC = 25
DOWNLOAD_TIMEOUT_SEC = 45
VIDEO_TIMEOUT_SEC = 180
MAX_IMAGE_BYTES = 25 * 1024 * 1024      # 25 MB per image
MAX_VIDEO_BYTES = 350 * 1024 * 1024     # 350 MB per video
MAX_DOWNLOAD_WORKERS = 6

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# Strict allow-list of host suffixes for asset & video downloads (SSRF guard)
ALLOWED_ASSET_HOST_SUFFIXES: tuple[str, ...] = (
    "googleusercontent.com",
    "ggpht.com",
    "gvt1.com",
    "play.google.com",
    "mzstatic.com",
    "apple.com",
    "itunes.apple.com",
    "apps.apple.com",
    "youtube.com",
    "youtu.be",
    "ytimg.com",
    "googlevideo.com",
)

# Official 2026 Platform ASO Limits (aligned with ASO Skill references)
APPLE_SPECS = {
    "title_max_chars": 30,
    "subtitle_max_chars": 30,
    "keywords_max_bytes": 100,
    "description_max_chars": 4000,
    "promo_text_max_chars": 170,
    "max_screenshots_per_device": 10,
    "recommended_min_screenshots": 5,
    "max_preview_videos": 3,
    "preview_video_min_sec": 15,
    "preview_video_max_sec": 30,
    "icon_recommended_px": (1024, 1024),
    "iphone_69_px": (1260, 2736),
    "ipad_13_px": (2064, 2752),
}

GOOGLE_PLAY_SPECS = {
    "title_max_chars": 30,
    "short_description_max_chars": 80,
    "description_max_chars": 4000,
    "developer_max_chars": 64,
    "min_screenshots": 2,
    "max_screenshots_per_device": 8,
    "recommended_min_screenshots": 5,
    "feature_graphic_px": (1024, 500),
    "icon_px": (512, 512),
    "phone_recommended_px": (1080, 1920),
    "ideal_keyword_density_min": 0.015,
    "ideal_keyword_density_max": 0.035,
    "prohibited_title_terms": (
        "#1",
        "no.1",
        "number 1",
        "best",
        "top ",
        "free",
        "no ads",
        "download now",
        "play now",
        "update now",
        "ücretsiz",
        "en iyi",
        "hemen indir",
    ),
}

# ASO Dimension Weights (out of 100)
ASO_WEIGHTS = {
    "title_subtitle": 0.20,
    "description": 0.15,
    "visual_assets": 0.25,
    "ratings_reviews": 0.20,
    "metadata_freshness": 0.10,
    "conversion_signals": 0.10,
}

# Common English + Turkish stop words for clean keyword/n-gram extraction
STOP_WORDS: frozenset[str] = frozenset({
    # English
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "were",
    "will", "with", "you", "your", "our", "we", "they", "this", "these", "those",
    "can", "all", "more", "most", "into", "over", "also", "just", "get", "now",
    "new", "app", "game", "play", "use", "using", "make", "out", "up", "not", "but",
    "about", "any", "each", "their", "them", "when", "where", "how", "what", "who",
    "than", "then", "very", "only", "so", "if", "no", "yes", "do", "does", "did",
    "been", "being", "would", "could", "should", "may", "might", "must", "through",
    "every", "other", "such", "one", "two", "three", "like", "enjoy", "experience",
    # Turkish
    "ve", "veya", "ile", "bir", "bu", "şu", "o", "da", "de", "ki", "mi", "mı",
    "mu", "mü", "için", "gibi", "daha", "en", "çok", "her", "sen", "siz", "biz",
    "ben", "olan", "olarak", "ama", "fakat", "ancak", "hem", "ya", "ne", "nasıl",
    "neden", "kadar", "sonra", "önce", "şimdi", "tüm", "bütün", "diğer", "aynı",
    "var", "yok", "ol", "olur", "yap", "et", "oyun", "uygulama", "hemen",
})
