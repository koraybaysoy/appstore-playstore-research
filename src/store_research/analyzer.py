"""Deterministic ASO/SEO analyzer, keyword/n-gram extractor, and cross-competitor benchmark engine."""

from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from .config import APPLE_SPECS, ASO_WEIGHTS, GOOGLE_PLAY_SPECS, STOP_WORDS
from .models import AppRecord, ASOMetrics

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


def analyze_app(record: AppRecord) -> ASOMetrics:
    """Compute deterministic ASO/SEO metrics and 0-100 baseline scorecard for one listing."""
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
            flags.append(f"Başlık kısa ({title_chars}/{title_limit} karakter) — anahtar kelime fırsatı boşta")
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

    # 3. Visual Assets (25%) — technical baseline; multimodal agent enriches qualitative score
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
        flags.append(f"Mağaza puanı 4.0 altında ({record.rating:.2f} ★) — dönüşümü düşürür")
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
        dimension_scores=dims,
        total_score=total_score,
        grade=_grade_from_score(total_score),
        automated_flags=flags,
        strengths=strengths,
    )
    record.aso = metrics
    return metrics


def build_cross_analysis(apps: list[AppRecord]) -> dict[str, Any]:
    """Compute cross-competitor market benchmarks, keyword pools, and creative trends."""
    if not apps:
        return {}

    total = len(apps)
    gp_apps = [a for a in apps if a.store == "google_play"]
    ios_apps = [a for a in apps if a.store == "apple_app_store"]

    avg_score = round(sum(a.aso.total_score for a in apps) / total, 1)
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

    orientations = Counter()
    icon_colors = Counter()
    screenshot_colors = Counter()
    for a in apps:
        if a.assets.icon and a.assets.icon.dominant_colors:
            for c in a.assets.icon.dominant_colors[:2]:
                icon_colors[c] += 1
        for s in a.assets.screenshots_phone:
            if s.orientation:
                orientations[s.orientation] += 1
            for c in s.dominant_colors[:2]:
                screenshot_colors[c] += 1

    # Aggregate title/subtitle keywords and description keywords across competitors
    title_kw_counter: Counter[str] = Counter()
    desc_uni_counter: Counter[str] = Counter()
    desc_bi_counter: Counter[str] = Counter()
    complaint_counter: Counter[str] = Counter()

    for a in apps:
        seen_title = set(t for t in _tokenize(f"{a.title} {a.subtitle_or_short_desc}") if t not in STOP_WORDS)
        for tok in seen_title:
            title_kw_counter[tok] += 1
        for item in a.aso.top_unigrams[:10]:
            desc_uni_counter[item["term"]] += 1
        for item in a.aso.top_bigrams[:8]:
            desc_bi_counter[item["term"]] += 1
        for theme in a.aso.negative_review_themes:
            complaint_counter[theme] += 1

    # Average character utilization
    avg_title_chars = round(sum(a.aso.title_chars for a in apps) / total, 1)
    gp_avg_short = (
        round(sum(a.aso.subtitle_chars for a in gp_apps) / len(gp_apps), 1)
        if gp_apps else 0.0
    )
    ios_avg_sub = (
        round(sum(a.aso.subtitle_chars for a in ios_apps) / len(ios_apps), 1)
        if ios_apps else 0.0
    )

    # Update freshness
    update_days = [a.aso.days_since_update for a in apps if a.aso.days_since_update is not None]
    avg_days_since_update = round(sum(update_days) / len(update_days), 1) if update_days else None

    return {
        "total_apps": total,
        "google_play_count": len(gp_apps),
        "apple_app_store_count": len(ios_apps),
        "avg_aso_score": avg_score,
        "avg_rating": avg_rating,
        "avg_screenshot_count": avg_shots,
        "video_adoption_count": video_count,
        "video_adoption_pct": round((video_count / total) * 100, 1),
        "gp_feature_graphic_pct": round((fg_count / len(gp_apps)) * 100, 1) if gp_apps else 0.0,
        "screenshot_orientations": dict(orientations),
        "top_icon_colors": [{"hex": h, "count": c} for h, c in icon_colors.most_common(8)],
        "top_screenshot_colors": [{"hex": h, "count": c} for h, c in screenshot_colors.most_common(8)],
        "avg_title_chars": avg_title_chars,
        "gp_avg_short_desc_chars": gp_avg_short,
        "ios_avg_subtitle_chars": ios_avg_sub,
        "avg_days_since_update": avg_days_since_update,
        "top_title_keywords": [{"term": t, "app_count": c} for t, c in title_kw_counter.most_common(20)],
        "top_description_keywords": [{"term": t, "app_count": c} for t, c in desc_uni_counter.most_common(20)],
        "top_description_bigrams": [{"term": t, "app_count": c} for t, c in desc_bi_counter.most_common(15)],
        "top_user_complaints": [{"theme": t, "app_count": c} for t, c in complaint_counter.most_common(10)],
        "monetization_summary": {
            "free_count": sum(1 for a in apps if a.free),
            "paid_count": sum(1 for a in apps if not a.free),
            "iap_count": sum(1 for a in apps if a.offers_iap or a.iap_items),
            "ads_count": sum(1 for a in apps if a.ad_supported is True),
        },
    }
