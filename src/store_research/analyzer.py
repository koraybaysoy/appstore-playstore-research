"""Deterministic ASO/SEO analyzer, keyword/hue intelligence, evidence ledger, and head-to-head benchmark engine."""

from __future__ import annotations

import colorsys
import re
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from .config import APPLE_SPECS, ASO_WEIGHTS, GOOGLE_PLAY_SPECS, STOP_WORDS
from .copy_linter import lint_copy
from .models import AppRecord, ASOMetrics, EvidenceItem

_WORD_RE = re.compile(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+")
_URL_EMAIL_RE = re.compile(r"(?:https?://\S+|www\.\S+|\S+@\S+\.\S+)", flags=re.IGNORECASE)

_CTA_PATTERNS = re.compile(
    r"\b(download|install|try|start|join|play now|get started|unlock|discover|indir|başla|dene|keşfet|katıl)\b",
    flags=re.IGNORECASE,
)
_SOCIAL_PROOF_PATTERNS = re.compile(
    r"(\b\d+[kKmM]\+|\bmillion|\baward|\beditor'?s choice|\bfeatured|\b#\d|\btop \d|\bödül|\bmilyon)",
    flags=re.IGNORECASE,
)

_COMPLAINT_THEMES: dict[str, tuple[str, ...]] = {
    "Reklam yoğunluğu (Ads)": ("ads", "ad ", "advert", "commercial", "reklam"),
    "Çökme / Bug / Performans": ("crash", "bug", "freeze", "lag", "slow", "glitch", "donuyor", "çöküyor", "hata"),
    "Ücretlendirme / Pay-to-Win": ("expensive", "pay to win", "p2w", "subscription", "money", "greedy", "pahalı", "para", "abonelik"),
    "Zorluk / Denge / Oynanış": ("impossible", "hard", "unfair", "level", "stuck", "zor", "geçilmiyor", "denge"),
    "Hesap / Giriş / Kayıt Kaybı": ("login", "account", "lost progress", "reset", "hesap", "giriş", "kayıt"),
}

_CHROMATIC_HUE_SPECS: tuple[tuple[str, str, str], ...] = (
    ("Emerald / Green", "#10B981", "Yüksek canlılık, güven ve net ayrışma"),
    ("Cyan / Teal", "#06B6D4", "Koyu ve sıcak ikonlar arasında ferah kontrast"),
    ("Amber / Yellow", "#F59E0B", "Arama sonuçlarında ilk bakış dikkat çekiciliği"),
    ("Violet / Purple", "#7C3AED", "Premium ve farklılaşan raf görünümü"),
    ("Crimson / Red", "#EF4444", "Yüksek enerji ve aksiyon vurgusu"),
    ("Cobalt / Blue", "#2563EB", "Temiz, dengeli ve güvenilir vitrin tonu"),
    ("Orange", "#F97316", "Sıcak, oyuncu dostu odak rengi"),
    ("Magenta / Pink", "#EC4899", "Klasik tonlardan keskin görsel ayrışma"),
)


def _tokenize(text: str) -> list[str]:
    if not text:
        return []
    cleaned = _URL_EMAIL_RE.sub(" ", text)
    return [t.lower() for t in _WORD_RE.findall(cleaned) if len(t) >= 2]


def _extract_ngrams(tokens: list[str], n: int, top_k: int = 12) -> list[dict[str, Any]]:
    filtered = [t for t in tokens if t not in STOP_WORDS and not t.isdigit()]
    if len(filtered) < n:
        return []
    grams = [" ".join(filtered[i:i + n]) for i in range(len(filtered) - n + 1)]
    total = max(1, len(grams))
    counts = Counter(grams).most_common(top_k)
    return [
        {"term": term, "count": cnt, "density_pct": round((cnt / total) * 100, 2)}
        for term, cnt in counts
    ]


def _classify_brand_tier(record: AppRecord) -> str:
    if record.ratings_count >= 1_000_000 or record.min_installs >= 100_000_000:
        return "Dominant"
    if record.ratings_count >= 100_000 or record.min_installs >= 10_000_000:
        return "Established"
    return "Challenger"


def _days_since(date_str: str) -> int | None:
    if not date_str:
        return None
    for fmt in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y"):
        try:
            dt = datetime.strptime(date_str.strip()[:18], fmt).replace(tzinfo=timezone.utc)
            delta = datetime.now(tz=timezone.utc) - dt
            return max(0, delta.days)
        except ValueError:
            continue
    return None


def _grade_from_score(score: float) -> str:
    if score >= 85:
        return "A"
    if score >= 70:
        return "B"
    if score >= 50:
        return "C"
    if score >= 30:
        return "D"
    return "F"


def classify_hex_hue(hex_color: str) -> str:
    """Classify a #RRGGBB hex string into a perceptual hue bucket for icon saturation analysis."""
    cleaned = (hex_color or "").strip().lstrip("#")
    if len(cleaned) != 6:
        return "Dark/Neutral"
    try:
        r = int(cleaned[0:2], 16) / 255.0
        g = int(cleaned[2:4], 16) / 255.0
        b = int(cleaned[4:6], 16) / 255.0
    except ValueError:
        return "Dark/Neutral"
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.18:
        return "Light/Neutral" if v >= 0.55 else "Dark/Neutral"
    deg = h * 360.0
    if deg < 18 or deg >= 342:
        return "Crimson / Red"
    if deg < 44:
        return "Orange"
    if deg < 68:
        return "Amber / Yellow"
    if deg < 162:
        return "Emerald / Green"
    if deg < 200:
        return "Cyan / Teal"
    if deg < 252:
        return "Cobalt / Blue"
    if deg < 296:
        return "Violet / Purple"
    return "Magenta / Pink"


def build_apple_100byte_keywords(
    title_terms: list[str],
    subtitle_terms: list[str],
    candidate_pool: list[str],
    max_bytes: int = 100,
) -> str:
    """Build a deduplicated Apple 100-byte Keywords string strictly excluding title & subtitle words."""
    excluded: set[str] = set()
    for phrase in list(title_terms) + list(subtitle_terms):
        for tok in _tokenize(phrase):
            excluded.add(tok.lower())

    packed: list[str] = []
    seen: set[str] = set()
    used_bytes = 0
    for raw_term in candidate_pool:
        for tok in _tokenize(raw_term):
            low = tok.lower()
            if low in excluded or low in seen or low in STOP_WORDS or low.isdigit():
                continue
            piece = ("," if packed else "") + low
            piece_bytes = len(piece.encode("utf-8"))
            if used_bytes + piece_bytes <= max_bytes:
                packed.append(low)
                seen.add(low)
                used_bytes += piece_bytes
    return ",".join(packed)


def build_evidence_ledger(record: AppRecord) -> list[EvidenceItem]:
    """Generate stable Evidence IDs linking every ASO observation to local assets or store sources."""
    ledger: list[EvidenceItem] = [
        EvidenceItem(
            evidence_id="EV-META-01",
            category="store_meta",
            label=f"{record.title} ({record.store})",
            source_path_or_url=record.store_url or "metadata.json",
            detail=f"Rating {record.rating} ({record.ratings_count} votes), updated {record.last_updated or '-'}",
        )
    ]
    icon = record.assets.icon
    if icon and icon.downloaded and icon.local_path:
        ledger.append(EvidenceItem(
            evidence_id="EV-ICON-01",
            category="icon",
            label="App Icon",
            source_path_or_url=icon.local_path,
            detail=f"{icon.width}x{icon.height} {icon.image_format}, colors: {', '.join(icon.dominant_colors[:3])}",
        ))
    fg = record.assets.feature_graphic
    if fg and fg.downloaded and fg.local_path:
        ledger.append(EvidenceItem(
            evidence_id="EV-FG-01",
            category="feature_graphic",
            label="Feature Graphic",
            source_path_or_url=fg.local_path,
            detail=f"{fg.width}x{fg.height} {fg.image_format}",
        ))
    if record.assets.screenshots_sheet_path:
        ledger.append(EvidenceItem(
            evidence_id="EV-SS-SHEET",
            category="screenshot",
            label="Screenshots Contact Sheet",
            source_path_or_url=record.assets.screenshots_sheet_path,
            detail=f"{len(record.assets.screenshots_phone)} phone screenshots combined",
        ))
    for idx, shot in enumerate(record.assets.screenshots_phone, start=1):
        if shot.downloaded and shot.local_path:
            ledger.append(EvidenceItem(
                evidence_id=f"EV-SS-{idx:02d}",
                category="screenshot",
                label=f"Phone Screenshot #{idx}",
                source_path_or_url=shot.local_path,
                detail=f"{shot.width}x{shot.height} ({shot.aspect_ratio or shot.orientation})",
            ))
    for idx, vid in enumerate(record.assets.videos, start=1):
        if vid.downloaded and vid.local_path:
            ledger.append(EvidenceItem(
                evidence_id=f"EV-VID-{idx:02d}",
                category="video",
                label=f"Preview Video #{idx} ({vid.platform_hint})",
                source_path_or_url=vid.storyboard_path or vid.local_path,
                detail=f"{vid.width}x{vid.height}, {vid.duration_sec}s, {len(vid.frame_paths)} keyframes",
            ))
    if record.reviews:
        ledger.append(EvidenceItem(
            evidence_id="EV-REV-01",
            category="reviews",
            label="Anonymized Store Reviews",
            source_path_or_url="metadata.md",
            detail=f"{len(record.reviews)} anonymized reviews sampled",
        ))
    return ledger


def analyze_app(record: AppRecord) -> ASOMetrics:
    """Compute deterministic ASO/SEO metrics, copy naturalness, evidence ledger, and 0-100 scorecard."""
    is_apple = record.store == "apple_app_store"
    tier = _classify_brand_tier(record)

    title_limit = APPLE_SPECS["title_max_chars"] if is_apple else GOOGLE_PLAY_SPECS["title_max_chars"]
    sub_limit = APPLE_SPECS["subtitle_max_chars"] if is_apple else GOOGLE_PLAY_SPECS["short_description_max_chars"]

    title_chars = len(record.title)
    sub_chars = len(record.subtitle_or_short_desc)
    desc_chars = len(record.description)

    title_tokens = [t for t in _tokenize(record.title) if t not in STOP_WORDS]
    sub_tokens = [t for t in _tokenize(record.subtitle_or_short_desc) if t not in STOP_WORDS]
    desc_tokens = _tokenize(record.description)
    overlap = sorted(set(title_tokens) & set(sub_tokens))

    # Prohibited terms check (especially critical for Google Play)
    prohibited_flags: list[str] = []
    title_lower = record.title.lower()
    for term in GOOGLE_PLAY_SPECS["prohibited_title_terms"]:
        if term in title_lower:
            prohibited_flags.append(f"Başlıkta riskli ifade: '{term.strip()}'")
    if record.title.isupper() and len(record.title) > 5 and tier == "Challenger":
        prohibited_flags.append("Başlık tamamen BÜYÜK HARF (Google Play politikasına göre riskli)")

    # Keyword extraction & density
    top_uni = _extract_ngrams(desc_tokens, 1, top_k=15)
    top_bi = _extract_ngrams(desc_tokens, 2, top_k=10)
    top_tri = _extract_ngrams(desc_tokens, 3, top_k=6)

    primary_terms = set(title_tokens + sub_tokens)
    if primary_terms and desc_tokens:
        hits = sum(1 for tok in desc_tokens if tok in primary_terms)
        kw_density = round((hits / len(desc_tokens)) * 100, 2)
    else:
        kw_density = 0.0

    # First 3 lines of description
    non_empty_lines = [ln.strip() for ln in record.description.splitlines() if ln.strip()]
    first_3_lines = "\n".join(non_empty_lines[:3])[:420]
    uses_html = bool(
        record.description_html
        and any(tag in record.description_html.lower() for tag in ("<b>", "<strong>", "<i>", "<ul>", "<br"))
    )
    has_cta = bool(_CTA_PATTERNS.search(record.description))
    has_social = bool(_SOCIAL_PROOF_PATTERNS.search(record.description))

    # Competitor listing copy naturalness check via built-in linter
    copy_lang = record.lang if record.lang in ("en", "tr") else "auto"
    copy_res = lint_copy(record.description, lang=copy_lang, field="general") if record.description else None
    copy_naturalness = copy_res.naturalness_score if copy_res else 100
    copy_slop_flags = list(dict.fromkeys(iss.code for iss in (copy_res.issues if copy_res else [])))[:4]

    days_upd = _days_since(record.last_updated)

    # Review analysis
    replied = sum(1 for r in record.reviews if r.developer_reply.strip())
    reply_rate = round((replied / len(record.reviews)) * 100, 1) if record.reviews else 0.0
    neg_texts = " ".join(
        f"{r.title} {r.text}".lower() for r in record.reviews if r.rating <= 3
    )
    neg_themes: list[str] = []
    for label, triggers in _COMPLAINT_THEMES.items():
        if any(tr in neg_texts for tr in triggers):
            neg_themes.append(label)

    # --- Dimension Scoring (0-10 each, tier-adjusted per ASO skill) ---
    flags: list[str] = []
    strengths: list[str] = []

    # 1. Title & Subtitle (20%)
    s_title = 5.0
    if tier == "Dominant":
        s_title = 8.5 if title_chars > 0 else 4.0
    else:
        if title_chars >= title_limit - 5:
            s_title += 2.0
            strengths.append(f"Başlık karakter alanı etkin kullanılmış ({title_chars}/{title_limit})")
        elif title_chars < 14:
            s_title -= 1.5
            flags.append(f"Başlık kısa ({title_chars}/{title_limit} karakter), anahtar kelime fırsatı boşta")
        if sub_chars > 0:
            s_title += 2.0 if sub_chars >= sub_limit * 0.65 else 1.0
        else:
            s_title -= 1.5
            flags.append("Alt başlık / Kısa açıklama eksik veya tespit edilemedi")
        if overlap:
            s_title -= 1.0
            flags.append(f"Başlık ve alt başlıkta tekrarlanan kelimeler var: {', '.join(overlap)}")
        elif sub_chars > 0:
            s_title += 0.5
            strengths.append("Başlık ve alt başlık arasında anahtar kelime tekrarı yok")
    if prohibited_flags:
        s_title -= 1.0
        flags.extend(prohibited_flags)
    s_title = max(1.0, min(10.0, round(s_title, 1)))

    # 2. Description (15%)
    s_desc = 4.5
    if desc_chars >= 1200:
        s_desc += 2.0
    elif desc_chars >= 500:
        s_desc += 1.0
    else:
        flags.append(f"Açıklama çok kısa ({desc_chars} karakter)")
    if has_cta:
        s_desc += 1.0
    if has_social:
        s_desc += 1.0
    if not is_apple:
        max_single_density = top_uni[0]["density_pct"] if top_uni else 0.0
        if kw_density >= 1.5 and max_single_density <= 5.5:
            s_desc += 1.5
            strengths.append(f"Google Play açıklama anahtar kelime kapsamı güçlü (toplam %{kw_density}, en yüksek tekil %{max_single_density})")
        elif kw_density < 1.0 and tier != "Dominant":
            s_desc -= 1.0
            flags.append(f"Google Play açıklamasında anahtar kelime yoğunluğu düşük (%{kw_density})")
        elif max_single_density > 6.0:
            s_desc -= 1.0
            flags.append(f"Google Play açıklamasında tekil kelime tekrar riski (%{max_single_density})")
        if uses_html:
            s_desc += 0.5
    else:
        if record.promotional_text:
            s_desc += 1.0
            strengths.append("Apple Promotional Text alanı aktif kullanılıyor")
        if len(non_empty_lines) >= 6:
            s_desc += 0.5
    s_desc = max(1.0, min(10.0, round(s_desc, 1)))

    # 3. Visual Assets (25%)
    phone_count = sum(1 for s in record.assets.screenshots_phone if s.downloaded)
    if phone_count == 0:
        phone_count = len(record.screenshot_phone_urls)
    has_video = bool(record.video_urls or any(v.downloaded for v in record.assets.videos))
    has_fg = bool(record.feature_graphic_url or (record.assets.feature_graphic and record.assets.feature_graphic.downloaded))
    has_icon = bool(record.icon_url or (record.assets.icon and record.assets.icon.downloaded))

    s_vis = 3.0
    if has_icon:
        s_vis += 1.5
    if phone_count >= 7:
        s_vis += 3.0
        strengths.append(f"Güçlü vitrin görsel sayısı ({phone_count} adet)")
    elif phone_count >= 5:
        s_vis += 2.0
    elif phone_count >= 3:
        s_vis += 1.0
        flags.append(f"Vitrin ekran görüntüsü sayısı düşük ({phone_count} adet; önerilen 5-8+)")
    else:
        flags.append(f"Kritik: Çok az ekran görüntüsü ({phone_count} adet)")

    if has_video:
        s_vis += 1.5
        strengths.append("Mağaza önizleme/tanıtım videosu mevcut")
    elif tier != "Dominant":
        flags.append("Önizleme videosu yok (video eklemek dönüşümü %20-40 artırabilir)")

    if not is_apple:
        if has_fg:
            s_vis += 1.0
        else:
            flags.append("Google Play Feature Graphic (1024x500) eksik")
    else:
        if len(record.screenshot_tablet_urls) >= 3:
            s_vis += 1.0
            strengths.append(f"iPad ekran görüntüleri de yüklenmiş ({len(record.screenshot_tablet_urls)} adet)")
    s_vis = max(1.0, min(10.0, round(s_vis, 1)))

    # 4. Ratings & Reviews (20%)
    s_rat = 5.0
    if record.rating >= 4.6:
        s_rat = 8.5
        strengths.append(f"Yüksek mağaza puanı ({record.rating:.2f} ★)")
    elif record.rating >= 4.3:
        s_rat = 7.5
    elif record.rating >= 4.0:
        s_rat = 6.5
    elif record.rating > 0:
        s_rat = 4.0
        flags.append(f"Mağaza puanı 4.0 altında ({record.rating:.2f} ★), dönüşümü düşürür")
    else:
        s_rat = 3.0
    if record.ratings_count >= 10_000:
        s_rat += 1.0
    elif record.ratings_count >= 1_000:
        s_rat += 0.5
    if reply_rate >= 30:
        s_rat += 0.5
        strengths.append(f"Geliştirici yorumlara aktif yanıt veriyor (%{reply_rate})")
    s_rat = max(1.0, min(10.0, round(s_rat, 1)))

    # 5. Metadata & Freshness (10%)
    s_meta = 5.5
    if days_upd is not None:
        if days_upd <= 30:
            s_meta += 2.5
            strengths.append(f"Çok güncel uygulama ({days_upd} gün önce güncellendi)")
        elif days_upd <= 90:
            s_meta += 1.0
        else:
            s_meta -= 1.5
            flags.append(f"Uygulama {days_upd} gündür güncellenmemiş (>90 gün)")
    if len(record.languages) >= 10:
        s_meta += 1.5
        strengths.append(f"Geniş yerelleştirme ({len(record.languages)} dil)")
    elif len(record.languages) >= 5:
        s_meta += 0.5
    if record.in_app_events:
        s_meta += 1.0
        strengths.append(f"Aktif In-App Event mevcut ({len(record.in_app_events)} adet)")
    s_meta = max(1.0, min(10.0, round(s_meta, 1)))

    # 6. Conversion Signals (10%)
    s_conv = 5.5
    if record.free:
        s_conv += 1.0
    if record.offers_iap or record.iap_items:
        s_conv += 0.5
    if has_social:
        s_conv += 1.0
    if record.min_installs >= 1_000_000 or record.ratings_count >= 50_000:
        s_conv += 1.5
    if record.whats_new and len(record.whats_new) > 40:
        s_conv += 0.5
    s_conv = max(1.0, min(10.0, round(s_conv, 1)))

    dims = {
        "title_subtitle": s_title,
        "description": s_desc,
        "visual_assets": s_vis,
        "ratings_reviews": s_rat,
        "metadata_freshness": s_meta,
        "conversion_signals": s_conv,
    }
    weighted_10 = sum(dims[k] * ASO_WEIGHTS[k] for k in ASO_WEIGHTS)
    total_score = round(weighted_10 * 10, 1)

    metrics = ASOMetrics(
        brand_tier=tier,
        title_chars=title_chars,
        title_limit=title_limit,
        subtitle_chars=sub_chars,
        subtitle_limit=sub_limit,
        description_chars=desc_chars,
        description_words=len(desc_tokens),
        title_subtitle_overlap=overlap,
        prohibited_flags=prohibited_flags,
        top_unigrams=top_uni,
        top_bigrams=top_bi,
        top_trigrams=top_tri,
        title_keywords_in_desc_density=kw_density,
        uses_html_formatting=uses_html,
        has_cta=has_cta,
        has_social_proof=has_social,
        first_3_lines=first_3_lines,
        days_since_update=days_upd,
        developer_reply_rate=reply_rate,
        negative_review_themes=neg_themes,
        copy_naturalness_score=copy_naturalness,
        copy_slop_flags=copy_slop_flags,
        dimension_scores=dims,
        total_score=total_score,
        grade=_grade_from_score(total_score),
        automated_flags=flags,
        strengths=strengths,
    )
    record.aso = metrics
    record.evidence_ledger = build_evidence_ledger(record)
    return metrics


def _build_own_app_benchmark(
    own_app: AppRecord,
    peers: list[AppRecord],
    must_have_keywords: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute head-to-head gap metrics comparing own_app against market average and category leader."""
    pool = peers or [own_app]
    avg_score = round(sum(a.aso.total_score for a in pool) / len(pool), 1)
    top_peer = max(pool, key=lambda a: a.aso.total_score)
    rated_peers = [a for a in pool if a.rating > 0]
    avg_rating = round(sum(a.rating for a in rated_peers) / len(rated_peers), 2) if rated_peers else 0.0
    avg_shots = round(
        sum(max(len(a.screenshot_phone_urls), len(a.assets.screenshots_phone)) for a in pool) / len(pool), 1
    )
    own_shots = max(len(own_app.screenshot_phone_urls), len(own_app.assets.screenshots_phone))

    dim_gaps: dict[str, dict[str, float]] = {}
    for k in ASO_WEIGHTS:
        own_val = float(own_app.aso.dimension_scores.get(k, 0.0))
        peer_avg = round(sum(float(a.aso.dimension_scores.get(k, 0.0)) for a in pool) / len(pool), 1)
        leader_val = float(top_peer.aso.dimension_scores.get(k, 0.0))
        dim_gaps[k] = {
            "own": own_val,
            "market_avg": peer_avg,
            "leader": leader_val,
            "delta_vs_avg": round(own_val - peer_avg, 1),
        }

    own_tokens = set(_tokenize(f"{own_app.title} {own_app.subtitle_or_short_desc} {own_app.description}"))
    missing_must_have = [
        item["term"] for item in must_have_keywords if item["term"] not in own_tokens
    ][:10]

    return {
        "own_title": own_app.title,
        "own_store": own_app.store,
        "own_app_id": own_app.app_id,
        "own_score": own_app.aso.total_score,
        "own_grade": own_app.aso.grade,
        "market_avg_score": avg_score,
        "delta_vs_avg": round(own_app.aso.total_score - avg_score, 1),
        "leader_title": top_peer.title,
        "leader_score": top_peer.aso.total_score,
        "delta_vs_leader": round(own_app.aso.total_score - top_peer.aso.total_score, 1),
        "own_rating": own_app.rating,
        "market_avg_rating": avg_rating,
        "own_screenshots": own_shots,
        "market_avg_screenshots": avg_shots,
        "own_has_video": bool(own_app.video_urls or any(v.downloaded for v in own_app.assets.videos)),
        "own_copy_naturalness": own_app.aso.copy_naturalness_score,
        "dimension_gaps": dim_gaps,
        "missing_must_have_keywords": missing_must_have,
    }


def build_cross_analysis(apps: list[AppRecord]) -> dict[str, Any]:
    """Compute cross-competitor market benchmarks, keyword opportunity tiers, hue gaps, and own-app delta."""
    if not apps:
        return {}

    total = len(apps)
    gp_apps = [a for a in apps if a.store == "google_play"]
    ios_apps = [a for a in apps if a.store == "apple_app_store"]

    avg_score = round(sum(a.aso.total_score for a in apps) / total, 1)
    avg_copy_naturalness = round(sum(a.aso.copy_naturalness_score for a in apps) / total, 1)
    rated_apps = [a for a in apps if a.rating > 0]
    avg_rating = round(sum(a.rating for a in rated_apps) / len(rated_apps), 2) if rated_apps else 0.0

    # Asset adoption stats
    video_count = sum(1 for a in apps if a.video_urls or any(v.downloaded for v in a.assets.videos))
    fg_count = sum(1 for a in gp_apps if a.feature_graphic_url)
    shot_counts = [
        max(len(a.screenshot_phone_urls), len(a.assets.screenshots_phone))
        for a in apps
    ]
    avg_shots = round(sum(shot_counts) / total, 1)

    orientations: Counter[str] = Counter()
    icon_colors: Counter[str] = Counter()
    screenshot_colors: Counter[str] = Counter()
    hue_counter: Counter[str] = Counter()
    for a in apps:
        if a.assets.icon and a.assets.icon.dominant_colors:
            for idx, c in enumerate(a.assets.icon.dominant_colors[:2]):
                icon_colors[c] += 1
                hue_counter[classify_hex_hue(c)] += 2 if idx == 0 else 1
        for s in a.assets.screenshots_phone:
            if s.orientation:
                orientations[s.orientation] += 1
            for c in s.dominant_colors[:2]:
                screenshot_colors[c] += 1

    # Blue-Ocean Icon Hue Differentiation Map
    total_hue_weight = max(1, sum(hue_counter.values()))
    icon_hue_distribution = [
        {"hue": hue, "count": cnt, "pct": round((cnt / total_hue_weight) * 100, 1)}
        for hue, cnt in hue_counter.most_common()
    ]
    hue_pct_map = {item["hue"]: item["pct"] for item in icon_hue_distribution}
    recommended_hues = sorted(
        (
            {
                "hue": hue_name,
                "example_hex": ex_hex,
                "market_pct": hue_pct_map.get(hue_name, 0.0),
                "rationale": rationale,
            }
            for hue_name, ex_hex, rationale in _CHROMATIC_HUE_SPECS
        ),
        key=lambda x: x["market_pct"],
    )[:3]

    # Aggregate keywords overall and split by store
    title_kw_counter: Counter[str] = Counter()
    ios_title_kw: Counter[str] = Counter()
    gp_title_kw: Counter[str] = Counter()
    desc_uni_counter: Counter[str] = Counter()
    desc_bi_counter: Counter[str] = Counter()
    complaint_counter: Counter[str] = Counter()

    for a in apps:
        seen_title = set(t for t in _tokenize(f"{a.title} {a.subtitle_or_short_desc}") if t not in STOP_WORDS)
        for tok in seen_title:
            title_kw_counter[tok] += 1
            if a.store == "apple_app_store":
                ios_title_kw[tok] += 1
            else:
                gp_title_kw[tok] += 1
        for item in a.aso.top_unigrams[:10]:
            desc_uni_counter[item["term"]] += 1
        for item in a.aso.top_bigrams[:8]:
            desc_bi_counter[item["term"]] += 1
        for theme in a.aso.negative_review_themes:
            complaint_counter[theme] += 1

    # Classify Keyword Opportunity Tiers
    must_have_threshold = max(2, int(round(total * 0.4))) if total >= 3 else 1
    must_have_keywords: list[dict[str, Any]] = []
    opportunity_keywords: list[dict[str, Any]] = []
    for term, cnt in title_kw_counter.most_common(30):
        sat_pct = round((cnt / total) * 100, 1)
        entry = {"term": term, "app_count": cnt, "saturation_pct": sat_pct}
        if cnt >= must_have_threshold:
            must_have_keywords.append(entry)
        else:
            opportunity_keywords.append(entry)
    # Also surface high-frequency description terms rarely placed in titles as wedge opportunities
    title_set = {k["term"] for k in must_have_keywords} | {k["term"] for k in opportunity_keywords}
    for term, cnt in desc_uni_counter.most_common(20):
        if term not in title_set and cnt >= 1:
            opportunity_keywords.append({
                "term": term,
                "app_count": cnt,
                "saturation_pct": round((cnt / total) * 100, 1),
            })

    avg_title_chars = round(sum(a.aso.title_chars for a in apps) / total, 1)
    gp_avg_short = (
        round(sum(a.aso.subtitle_chars for a in gp_apps) / len(gp_apps), 1)
        if gp_apps else 0.0
    )
    ios_avg_sub = (
        round(sum(a.aso.subtitle_chars for a in ios_apps) / len(ios_apps), 1)
        if ios_apps else 0.0
    )

    update_days = [a.aso.days_since_update for a in apps if a.aso.days_since_update is not None]
    avg_days_since_update = round(sum(update_days) / len(update_days), 1) if update_days else None

    own_apps = [a for a in apps if a.is_own_app]
    own_benchmark = (
        _build_own_app_benchmark(own_apps[0], [a for a in apps if not a.is_own_app], must_have_keywords)
        if own_apps else None
    )

    return {
        "total_apps": total,
        "google_play_count": len(gp_apps),
        "apple_app_store_count": len(ios_apps),
        "avg_aso_score": avg_score,
        "avg_copy_naturalness_score": avg_copy_naturalness,
        "avg_rating": avg_rating,
        "avg_screenshot_count": avg_shots,
        "video_adoption_count": video_count,
        "video_adoption_pct": round((video_count / total) * 100, 1),
        "gp_feature_graphic_pct": round((fg_count / len(gp_apps)) * 100, 1) if gp_apps else 0.0,
        "screenshot_orientations": dict(orientations),
        "top_icon_colors": [{"hex": h, "count": c} for h, c in icon_colors.most_common(8)],
        "top_screenshot_colors": [{"hex": h, "count": c} for h, c in screenshot_colors.most_common(8)],
        "icon_hue_distribution": icon_hue_distribution,
        "recommended_differentiation_hues": recommended_hues,
        "avg_title_chars": avg_title_chars,
        "gp_avg_short_desc_chars": gp_avg_short,
        "ios_avg_subtitle_chars": ios_avg_sub,
        "avg_days_since_update": avg_days_since_update,
        "top_title_keywords": [{"term": t, "app_count": c} for t, c in title_kw_counter.most_common(20)],
        "ios_title_keywords": [{"term": t, "app_count": c} for t, c in ios_title_kw.most_common(12)],
        "gp_title_keywords": [{"term": t, "app_count": c} for t, c in gp_title_kw.most_common(12)],
        "top_description_keywords": [{"term": t, "app_count": c} for t, c in desc_uni_counter.most_common(20)],
        "top_description_bigrams": [{"term": t, "app_count": c} for t, c in desc_bi_counter.most_common(15)],
        "keyword_tiers": {
            "must_have": must_have_keywords[:12],
            "opportunity": opportunity_keywords[:14],
            "long_tail": [{"term": t, "app_count": c} for t, c in desc_bi_counter.most_common(12)],
        },
        "top_user_complaints": [{"theme": t, "app_count": c} for t, c in complaint_counter.most_common(10)],
        "monetization_summary": {
            "free_count": sum(1 for a in apps if a.free),
            "paid_count": sum(1 for a in apps if not a.free),
            "iap_count": sum(1 for a in apps if a.offers_iap or a.iap_items),
            "ads_count": sum(1 for a in apps if a.ad_supported is True),
        },
        "own_app_benchmark": own_benchmark,
    }
