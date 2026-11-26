"""Deterministic Anti-AI-Slop & Keyword-Lock linter for English (EN) and Turkish (TR) store copy."""

from __future__ import annotations

import re
import statistics
from dataclasses import asdict, dataclass, field
from typing import Any

from .config import APPLE_SPECS, GOOGLE_PLAY_SPECS

# --- English AI-Slop Lexicon & Structural Patterns ---
EN_SLOP_PHRASES: tuple[str, ...] = (
    "delve", "tapestry", "beacon", "paramount", "meticulous", "intricate",
    "multifaceted", "transformative", "pivotal", "testament", "foster",
    "leverage", "utilize", "facilitate", "empower", "streamline", "robust",
    "cutting-edge", "ever-evolving", "paradigm shift", "game-changer",
    "game changer", "supercharge", "harness", "elevate", "unleash", "embark",
    "seamless", "seamlessly", "effortlessly", "redefine", "revolutionize",
    "breathtaking", "unparalleled", "unrivaled", "immersive experience",
    "next-level", "dive into", "step into a world", "immerse yourself",
    "master the art of", "journey awaits", "endless possibilities",
    "like never before", "at your fingertips", "look no further",
    "wait no more", "crafted with care", "designed to perfection",
    "in conclusion", "it's worth noting", "it is worth noting",
    "at the end of the day", "in today's world", "in the world of",
    "serves as a", "acts as a", "realm",
)

EN_STRUCTURAL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "İkili zıtlık AI kalıbı ('not just X, it's Y')",
        re.compile(r"\bnot\s+just\b[^.!?]{2,60}\b(?:it'?s|but\s+also|it\s+is)\b", re.IGNORECASE),
    ),
    (
        "İkili zıtlık AI kalıbı ('not only ... but also')",
        re.compile(r"\bnot\s+only\b[^.!?]{2,70}\bbut\s+also\b", re.IGNORECASE),
    ),
    (
        "Yapay seviye şişirme ('take your ... to the next level')",
        re.compile(r"\btake\s+your\b[^.!?]{1,40}\bto\s+the\s+next\s+level\b", re.IGNORECASE),
    ),
    (
        "Klişe hedef kitle kalıbı ('whether you're a ... or a ...')",
        re.compile(r"\bwhether\s+you(?:'re|\s+are)\s+a\b[^.!?]{2,60}\bor\s+a\b", re.IGNORECASE),
    ),
    (
        "Sonda yapay -ing şişirmesi (highlighting/underscoring/showcasing/ensuring seamless)",
        re.compile(r",\s+(?:highlighting|underscoring|reflecting|showcasing|ensuring\s+seamless|delivering\s+an\s+unforgettable)\b", re.IGNORECASE),
    ),
    (
        "Retorik klişe açılış ('Ready to ...?')",
        re.compile(r"(?:^|\n)\s*(?:ready\s+to|are\s+you\s+ready\s+to|think\s+you\s+have\s+what\s+it\s+takes)\b", re.IGNORECASE),
    ),
)

EN_ROBOTIC_OPENERS: frozenset[str] = frozenset({
    "moreover", "furthermore", "additionally", "consequently", "nevertheless", "ultimately",
})

# --- Turkish AI-Slop Lexicon & Structural Patterns ---
TR_SLOP_PHRASES: tuple[str, ...] = (
    "benzersiz bir deneyim", "eşsiz bir deneyim", "unutulmaz bir deneyim",
    "sürükleyici bir deneyim", "dünyasına adım at", "dünyasına dal",
    "evrenine adım at", "sınırları zorla", "bir üst seviyeye taşı",
    "yeni bir boyut kazandır", "yepyeni bir soluk", "keşfetmeye hazır mısın",
    "keşfetmeye hazır mısınız", "maceraya hazır mısın", "maceraya hazır mısınız",
    "büyüleyici", "kusursuz", "üst düzey", "devrim niteliğinde", "çarpıcı",
    "vazgeçilmez", "son teknoloji", "parmaklarının ucunda", "parmaklarınızın ucunda",
    "daha önce hiç olmadığı gibi", "sınırsız olanaklar", "günümüzün hızla değişen",
    "dijital dünyada", "bu bağlamda", "sonuç olarak", "bununla birlikte",
    "öte yandan", "ek olarak", "dahası", "ayrıca belirtmek gerekir ki",
    "unutulmamalıdır ki", "önem arz etmektedir", "büyük bir öneme sahiptir",
    "günün sonunda", "anlam ifade ediyor", "deneyim sunuyor", "olanak tanıyor",
    "unutulmaz bir macera", "sürükleyici bir yolculuk",
)

TR_STRUCTURAL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "İkili zıtlık AI kalıbı ('sadece ... değil, aynı zamanda ...')",
        re.compile(r"\bsadece\b[^.!?]{2,70}\bdeğil\s*,?\s*aynı\s+zamanda\b", re.IGNORECASE),
    ),
    (
        "Klişe hedef kitle kalıbı ('ister yeni başlayan ister ...')",
        re.compile(r"\bister\s+(?:yeni\s+başlayan|acemi)\b[^.!?]{2,50}\bister\s+(?:uzman|profesyonel|usta)\b", re.IGNORECASE),
    ),
    (
        "Yapay edilgen kapanış ('tasarlanmıştır / geliştirilmiştir / sunulmaktadır')",
        re.compile(r"\b(?:tasarlanmıştır|geliştirilmiştir|sunulmaktadır|hazırlanmıştır)\b", re.IGNORECASE),
    ),
)

TR_ROBOTIC_OPENERS: frozenset[str] = frozenset({
    "ayrıca", "bununla", "öte", "ek", "dahası", "sonuç",
})

# Pronouns/endings to detect accidental 'sen' vs 'siz' tone mixing in Turkish
_TR_SEN_RE = re.compile(r"\b(?:sen|seni|senin|sana|sende|senden|kendini|hazır\s+mısın)\b", re.IGNORECASE)
_TR_SIZ_RE = re.compile(r"\b(?:siz|sizi|sizin|size|sizde|sizden|kendinizi|hazır\s+mısınız)\b", re.IGNORECASE)

_FIELD_LIMITS: dict[str, tuple[int, str]] = {
    "apple_title": (APPLE_SPECS["title_max_chars"], "chars"),
    "apple_subtitle": (APPLE_SPECS["subtitle_max_chars"], "chars"),
    "apple_keywords": (APPLE_SPECS["keywords_max_bytes"], "bytes"),
    "apple_promo": (APPLE_SPECS["promo_text_max_chars"], "chars"),
    "apple_description": (APPLE_SPECS["description_max_chars"], "chars"),
    "gp_title": (GOOGLE_PLAY_SPECS["title_max_chars"], "chars"),
    "gp_short_desc": (GOOGLE_PLAY_SPECS["short_description_max_chars"], "chars"),
    "gp_description": (GOOGLE_PLAY_SPECS["description_max_chars"], "chars"),
    "caption": (45, "chars"),
}


@dataclass
class LintIssue:
    """Single actionable issue found in store copy."""

    severity: str  # error | warning
    code: str
    message: str
    excerpt: str = ""


@dataclass
class LintResult:
    """Complete anti-slop + keyword-lock validation result."""

    lang: str
    field: str
    passed: bool
    naturalness_score: int
    char_count: int
    byte_count: int
    word_count: int
    sentence_count: int
    locked_keywords_checked: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    keyword_hits: dict[str, int] = field(default_factory=dict)
    issues: list[LintIssue] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def detect_language(text: str) -> str:
    """Lightweight Turkish vs English detection."""
    if re.search(r"[çğıöşüÇĞİÖŞÜ]", text):
        return "tr"
    tr_hints = len(re.findall(r"\b(?:ve|ile|için|bir|oyun|uygulama|hemen|senin|sizin)\b", text, re.IGNORECASE))
    return "tr" if tr_hints >= 2 else "en"


def _split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+|\n+", cleaned)
    return [p.strip() for p in parts if len(p.strip()) >= 3]


def _keyword_present(text_lower: str, kw: str, lang: str) -> int:
    """Count exact/stem-aware occurrences of a locked ASO keyword without allowing mutation."""
    kw_low = kw.strip().lower()
    if not kw_low:
        return 0
    escaped = re.escape(kw_low)
    if lang == "tr":
        # Turkish is agglutinative: allow natural suffix attachment (e.g. 'bulmaca' -> 'bulmacayı', 'bulmacada')
        # while still requiring the exact keyword root verbatim at a word boundary!
        pattern = re.compile(rf"(?<!\w){escaped}[a-zçğıöşü']*", re.IGNORECASE)
    else:
        pattern = re.compile(rf"(?<!\w){escaped}(?!\w)", re.IGNORECASE)
    return len(pattern.findall(text_lower))


def lint_copy(
    text: str,
    lang: str = "auto",
    field: str = "general",
    locked_keywords: list[str] | None = None,
) -> LintResult:
    """Validate store copy for zero AI slop, natural EN/TR style, platform limits, and 100% Keyword-Lock."""
    raw = text or ""
    detected_lang = detect_language(raw) if lang == "auto" else lang.lower()
    if detected_lang not in ("en", "tr"):
        detected_lang = "en"

    issues: list[LintIssue] = []
    penalty = 0
    locked = [k.strip() for k in (locked_keywords or []) if k and k.strip()]
    locked_lower_set = {k.lower() for k in locked}

    char_count = len(raw)
    byte_count = len(raw.encode("utf-8"))
    words = re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+", raw)
    word_count = len(words)
    sentences = _split_sentences(raw)

    # 1. Hard Ban: Em Dash (—) and En Dash (–)
    em_count = raw.count("\u2014")
    en_count = raw.count("\u2013")
    if em_count > 0:
        issues.append(LintIssue(
            severity="error",
            code="EM_DASH_BANNED",
            message=f"Uzun tire (—) {em_count} kez kullanılmış. Nokta, virgül veya kısa cümle ile değiştir.",
            excerpt="—",
        ))
        penalty += 25
    if en_count > 0:
        issues.append(LintIssue(
            severity="error",
            code="EN_DASH_BANNED",
            message=f"Orta tire (–) {en_count} kez kullanılmış. Standart tire (-) veya virgül kullan.",
            excerpt="–",
        ))
        penalty += 15

    # 2. Platform Character / Byte Limits & Google Play Policy Rules
    if field in _FIELD_LIMITS:
        limit, unit = _FIELD_LIMITS[field]
        measured = byte_count if unit == "bytes" else char_count
        if measured > limit:
            issues.append(LintIssue(
                severity="error",
                code="FIELD_LIMIT_EXCEEDED",
                message=f"'{field}' limiti aşıldı: {measured}/{limit} {unit}.",
            ))
            penalty += 25

    if field == "apple_keywords" and ", " in raw:
        issues.append(LintIssue(
            severity="warning",
            code="APPLE_KW_SPACES",
            message="Apple 100-byte Keywords alanında virgül sonrası boşluk koyma ('a,b,c' formatı kullan).",
        ))
        penalty += 10

    if field in ("gp_title", "gp_short_desc"):
        low = raw.lower()
        for prohibited in GOOGLE_PLAY_SPECS["prohibited_title_terms"]:
            if prohibited in low and prohibited.strip() not in locked_lower_set:
                issues.append(LintIssue(
                    severity="error",
                    code="GP_POLICY_PROHIBITED",
                    message=f"Google Play politikası '{field}' alanında '{prohibited.strip()}' ifadesini yasaklar.",
                    excerpt=prohibited.strip(),
                ))
                penalty += 20
        if "!" in raw and field == "gp_title":
            issues.append(LintIssue(
                severity="warning",
                code="GP_TITLE_EXCLAMATION",
                message="Google Play başlığında ünlem (!) kullanma.",
            ))
            penalty += 5

    # 3. Keyword-Lock Check (100% preservation required)
    text_lower = raw.lower()
    missing_keywords: list[str] = []
    keyword_hits: dict[str, int] = {}
    for kw in locked:
        hits = _keyword_present(text_lower, kw, detected_lang)
        keyword_hits[kw] = hits
        if hits == 0:
            missing_keywords.append(kw)
            issues.append(LintIssue(
                severity="error",
                code="LOCKED_KEYWORD_MISSING",
                message=f"Kilitli ASO anahtar kelimesi kaybolmuş: '{kw}'. Doğallaştırma sırasında silinmemeli!",
                excerpt=kw,
            ))
            penalty += 30

    # 4. Language-specific AI-Slop Lexicon & Structural Patterns
    phrases = TR_SLOP_PHRASES if detected_lang == "tr" else EN_SLOP_PHRASES
    patterns = TR_STRUCTURAL_PATTERNS if detected_lang == "tr" else EN_STRUCTURAL_PATTERNS
    robotic_openers = TR_ROBOTIC_OPENERS if detected_lang == "tr" else EN_ROBOTIC_OPENERS

    for phrase in phrases:
        # Respect Keyword-Lock: if the exact phrase is explicitly locked by user, never ban it!
        if phrase in locked_lower_set or any(phrase == lk for lk in locked_lower_set):
            continue
        m = re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text_lower)
        if m:
            issues.append(LintIssue(
                severity="error",
                code="AI_SLOP_CLICHE",
                message=f"AI klişesi tespit edildi: '{phrase}'. Somut, doğal bir ifadeyle değiştir.",
                excerpt=raw[max(0, m.start() - 15):min(len(raw), m.end() + 15)].strip(),
            ))
            penalty += 14

    for label, pat in patterns:
        m = pat.search(raw)
        if m:
            issues.append(LintIssue(
                severity="error",
                code="AI_SLOP_STRUCTURE",
                message=f"{label}.",
                excerpt=m.group(0)[:90],
            ))
            penalty += 15

    # 5. Robotic Transitions & Repeated Sentence Starters
    opener_hits = 0
    first_words: list[str] = []
    for sent in sentences:
        toks = re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ]+", sent.lower())
        if not toks:
            continue
        fw = toks[0]
        first_words.append(fw)
        if fw in robotic_openers:
            opener_hits += 1
    if opener_hits >= 2:
        issues.append(LintIssue(
            severity="warning",
            code="ROBOTIC_TRANSITIONS",
            message=f"{opener_hits} cümle mekanik geçiş bağlacıyla başlıyor. Bağlaçları çeşitlendir veya kaldır.",
        ))
        penalty += 10

    # Consecutive identical sentence openers (3+ in a row)
    for i in range(len(first_words) - 2):
        if first_words[i] == first_words[i + 1] == first_words[i + 2]:
            issues.append(LintIssue(
                severity="warning",
                code="REPEATED_OPENERS",
                message=f"Üst üste 3 cümle '{first_words[i]}' kelimesiyle başlıyor — cümle girişlerini çeşitlendir.",
            ))
            penalty += 8
            break

    # 6. Cadence / Burstiness Check (monotonous AI sentence lengths)
    if len(sentences) >= 5:
        lengths = [len(re.findall(r"\w+", s)) for s in sentences]
        mean_len = statistics.mean(lengths)
        stdev_len = statistics.pstdev(lengths)
        if mean_len >= 10 and stdev_len < 2.2:
            issues.append(LintIssue(
                severity="warning",
                code="LOW_BURSTINESS",
                message=(
                    f"Cümle uzunlukları çok monoton (ort. {mean_len:.1f} kelime, std sapma {stdev_len:.1f}). "
                    "Kısa ve uzun cümleleri karıştır."
                ),
            ))
            penalty += 8

    # 7. Exclamation Overload
    excl_count = raw.count("!")
    if len(sentences) >= 3 and excl_count > max(2, len(sentences) // 2):
        issues.append(LintIssue(
            severity="warning",
            code="EXCLAMATION_OVERLOAD",
            message=f"Çok fazla ünlem işareti var ({excl_count} adet). Doğal tonda azalt.",
        ))
        penalty += 6

    # 8. Turkish-specific Checks: sen/siz mixing & English-style Title Case in captions
    if detected_lang == "tr":
        has_sen = bool(_TR_SEN_RE.search(raw))
        has_siz = bool(_TR_SIZ_RE.search(raw))
        if has_sen and has_siz:
            issues.append(LintIssue(
                severity="error",
                code="TR_PRONOUN_MIX",
                message="Aynı Türkçe metinde hem 'sen' hem 'siz' hitabı karışmış. Tek bir hitap tonu seç.",
            ))
            penalty += 15

        if field == "caption" and word_count >= 3:
            cap_words = [w for w in words if w[0].isupper()]
            if len(cap_words) == word_count and not raw.isupper():
                issues.append(LintIssue(
                    severity="warning",
                    code="TR_TITLE_CASE_CAPTION",
                    message="Türkçe ekran görüntüsü başlığında her kelime büyük harfle başlamış. TDK cümle düzeni kullan.",
                ))
                penalty += 6

    score = max(0, min(100, 100 - penalty))
    has_errors = any(i.severity == "error" for i in issues)
    passed = (not has_errors) and (not missing_keywords) and score >= 80

    return LintResult(
        lang=detected_lang,
        field=field,
        passed=passed,
        naturalness_score=score,
        char_count=char_count,
        byte_count=byte_count,
        word_count=word_count,
        sentence_count=len(sentences),
        locked_keywords_checked=locked,
        missing_keywords=missing_keywords,
        keyword_hits=keyword_hits,
        issues=issues,
    )
