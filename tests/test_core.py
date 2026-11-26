"""Unit and security tests for the Store Research & ASO Intelligence Suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from store_research.analyzer import analyze_app, build_cross_analysis
from store_research.app_store import _walk_json_extract
from store_research.copy_linter import lint_copy
from store_research.dashboard import write_dashboard
from store_research.models import AppRecord, AssetInventory, ImageAsset, ResearchRun, ReviewSample
from store_research.report_generator import write_app_outputs, write_run_outputs
from store_research.utils import parse_store_target, safe_join, slugify, validate_asset_url


def test_slugify_handles_turkish_and_reserved_names() -> None:
    assert slugify("Şehir İnşaatı & Çiftlik Oyunu!") == "sehir-insaati-ciftlik-oyunu"
    assert slugify("CON") == "app-item"
    assert slugify("   ") == "app-item"


def test_safe_join_blocks_path_traversal(tmp_path: Path) -> None:
    good = safe_join(tmp_path, "apps", "gp_test")
    assert good == (tmp_path / "apps" / "gp_test").resolve()

    with pytest.raises(ValueError):
        safe_join(tmp_path, "..", "outside")
    with pytest.raises(ValueError):
        safe_join(tmp_path, "apps/nested")
    with pytest.raises(ValueError):
        safe_join(tmp_path, "apps\\nested")


def test_validate_asset_url_blocks_ssrf_and_allows_store_cdns() -> None:
    assert validate_asset_url("https://play-lh.googleusercontent.com/abc=s512").startswith("https://")
    assert validate_asset_url("http://is1-ssl.mzstatic.com/image/thumb/x.png").startswith("https://")
    assert validate_asset_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ").startswith("https://")

    for bad in (
        "file:///etc/passwd",
        "http://127.0.0.1:8080/admin",
        "http://169.254.169.254/latest/meta-data/",
        "https://localhost/secret",
        "https://evil-unlisted-domain.example/payload.png",
    ):
        with pytest.raises(ValueError):
            validate_asset_url(bad)


def test_parse_store_target_recognizes_all_formats() -> None:
    assert parse_store_target(
        "https://play.google.com/store/apps/details?id=com.supercell.clashroyale&gl=tr"
    ) == ("google_play", "com.supercell.clashroyale", "tr")
    assert parse_store_target(
        "https://apps.apple.com/us/app/clash-royale/id1053012308"
    ) == ("apple_app_store", "1053012308", "us")
    assert parse_store_target("com.king.candycrushsaga") == ("google_play", "com.king.candycrushsaga", None)
    assert parse_store_target("id553834731") == ("apple_app_store", "553834731", None)
    assert parse_store_target("merge puzzle game") == ("query", "merge puzzle game", None)


def test_apple_serialized_json_extractor() -> None:
    mock_payload = {
        "events": [
            {
                "badge": "LIVE EVENT",
                "title": "Rage Season",
                "subtitle": "After taking enough damage, he starts Raging!",
            }
        ],
        "page": {
            "adamId": "123456",
            "title": "Test Game",
            "subtitle": "Epic Merge & Build Puzzle",
            "promotionalText": "New Summer Event Live Now!",
            "previews": [
                {"videoUrl": "https://video-ssl.itunes.apple.com/itunes-assets/Video123/preview.m3u8"}
            ],
            "sections": [
                {
                    "title": "In-App Purchases",
                    "items": [{"leadingText": "Starter Pack", "trailingText": "$4.99"}],
                }
            ],
        },
    }
    state = {"subtitle": "", "promo_text": "", "videos": [], "iaps": [], "events": []}
    _walk_json_extract(mock_payload, state, target_app_id="123456")
    assert state["subtitle"] == "Epic Merge & Build Puzzle"
    assert state["promo_text"] == "New Summer Event Live Now!"
    assert len(state["videos"]) == 1
    assert state["iaps"] == [("Starter Pack", "$4.99")]
    assert len(state["events"]) == 1


def test_aso_analyzer_and_reports_and_xss_safe_dashboard(tmp_path: Path) -> None:
    rec = AppRecord(
        store="google_play",
        app_id="com.example.puzzle",
        folder_name="gp_test-puzzle_com-example-puzzle",
        country="us",
        lang="en",
        store_url="https://play.google.com/store/apps/details?id=com.example.puzzle",
        title="Merge Kingdom: Puzzle RPG",
        subtitle_or_short_desc="Build castles, merge dragons, and conquer tactical puzzle battles offline!",
        description=(
            "Welcome to Merge Kingdom! Build your fantasy castle and merge powerful dragons.\n"
            "Join 500K+ players worldwide in this tactical puzzle RPG adventure.\n"
            "Download now and unlock legendary heroes, merge items, solve puzzles, and win battles.\n" * 6
        ),
        description_html="<b>Merge Kingdom</b><br>Build castles",
        developer="Example Studio",
        category="Puzzle",
        rating=4.65,
        ratings_count=25000,
        installs="1,000,000+",
        min_installs=1_000_000,
        free=True,
        offers_iap=True,
        iap_price_range="$0.99 - $49.99",
        last_updated="2026-11-20",
        icon_url="https://play-lh.googleusercontent.com/icon=s512",
        feature_graphic_url="https://play-lh.googleusercontent.com/fg=w1024-h500",
        screenshot_phone_urls=[f"https://play-lh.googleusercontent.com/s{i}" for i in range(6)],
        reviews=[
            ReviewSample(author="Alice", rating=5, text="Great game!", developer_reply="Thanks!"),
            ReviewSample(author="Bob", rating=2, text="Too many ads and crash on level 5</script><script>alert(1)</script>"),
        ],
        assets=AssetInventory(
            icon=ImageAsset(
                kind="icon",
                source_url="https://play-lh.googleusercontent.com/icon=s512",
                local_path="assets/icon/icon.png",
                width=512,
                height=512,
                orientation="square",
                aspect_ratio="1:1",
                dominant_colors=["#FFAA00", "#112233"],
                downloaded=True,
            ),
            screenshots_phone=[
                ImageAsset(
                    kind="screenshot_phone",
                    source_url="https://play-lh.googleusercontent.com/s1",
                    local_path="assets/screenshots_phone/01.png",
                    width=1080,
                    height=1920,
                    orientation="portrait",
                    aspect_ratio="9:16",
                    dominant_colors=["#223344"],
                    downloaded=True,
                )
            ],
        ),
    )

    metrics = analyze_app(rec)
    assert metrics.brand_tier == "Challenger"
    assert 50 <= metrics.total_score <= 100
    assert "merge" in metrics.title_subtitle_overlap
    assert any("Reklam" in t for t in metrics.negative_review_themes)

    app_dir = tmp_path / "apps" / rec.folder_name
    out_app = write_app_outputs(rec, app_dir)
    assert out_app["metadata_json"].exists()
    assert out_app["metadata_md"].exists()
    assert out_app["report_md"].exists()

    cross = build_cross_analysis([rec])
    run = ResearchRun(
        run_id="test_run",
        campaign_name="Test Campaign",
        query="merge puzzle",
        stores=["google_play"],
        country="us",
        lang="en",
        created_at="2026-11-26T12:00:00Z",
        output_dir=str(tmp_path),
        apps=[rec],
        cross_analysis=cross,
    )
    out_run = write_run_outputs(run, tmp_path)
    assert out_run["general_report"].exists()
    assert out_run["optimization_plan"].exists()
    assert out_run["apps_index_csv"].exists()

    dash = write_dashboard(run, tmp_path)
    html_text = dash.read_text(encoding="utf-8")
    js_text = (tmp_path / "dashboard.js").read_text(encoding="utf-8")
    # Security verification: script breakout prevented, strict CSP present, no innerHTML
    assert "</script><script>alert(1)" not in html_text
    assert "Content-Security-Policy" in html_text
    assert "innerHTML" not in js_text
    assert "document.write" not in js_text


def test_copy_linter_catches_en_and_tr_slop_and_enforces_keyword_lock() -> None:
    # 1. English AI slop with em-dash, cliché, and missing locked keyword -> FAIL
    bad_en = "Embark on an unforgettable adventure — elevate your gameplay seamlessly! It's not just a game, it's a revolution."
    res_bad_en = lint_copy(bad_en, lang="en", field="gp_description", locked_keywords=["merge", "puzzle", "offline"])
    assert not res_bad_en.passed
    codes = {i.code for i in res_bad_en.issues}
    assert "EM_DASH_BANNED" in codes
    assert "AI_SLOP_CLICHE" in codes
    assert "AI_SLOP_STRUCTURE" in codes
    assert "LOCKED_KEYWORD_MISSING" in codes
    assert set(res_bad_en.missing_keywords) == {"merge", "puzzle", "offline"}

    # 2. Natural English preserving 100% locked keywords -> PASS
    good_en = (
        "Merge matching blocks and clear 120 hand-built puzzle boards on the train. "
        "Every stage works offline, so you never lose a run when signal drops. "
        "Chain combos in three-minute rounds and climb the weekly board."
    )
    res_good_en = lint_copy(good_en, lang="en", field="gp_description", locked_keywords=["merge", "puzzle", "offline"])
    assert res_good_en.passed
    assert res_good_en.missing_keywords == []
    assert res_good_en.naturalness_score >= 95

    # 3. Turkish AI slop with em-dash, cliché, sen/siz mixing -> FAIL
    bad_tr = "Benzersiz bir deneyim — sınırları zorlamaya hazır mısın! Sadece bir oyun değil, aynı zamanda sizin yeni tutkunuz."
    res_bad_tr = lint_copy(bad_tr, lang="tr", field="gp_description", locked_keywords=["bulmaca", "çevrimdışı"])
    assert not res_bad_tr.passed
    tr_codes = {i.code for i in res_bad_tr.issues}
    assert "EM_DASH_BANNED" in tr_codes
    assert "TR_PRONOUN_MIX" in tr_codes
    assert "AI_SLOP_CLICHE" in tr_codes
    assert "AI_SLOP_STRUCTURE" in tr_codes

    # 4. Natural Turkish preserving 100% locked keywords (with natural Turkish suffixes) -> PASS
    good_tr = (
        "Metroda ya da uçakta internet aramadan aç. "
        "Bu çevrimdışı bulmaca oyununda 150 bölümü tek hamlede temizlemek için taşları doğru sırayla birleştir. "
        "Günlük görevlerden altın topla, yeni tahta temalarını aç."
    )
    res_good_tr = lint_copy(good_tr, lang="tr", field="gp_description", locked_keywords=["çevrimdışı", "bulmaca"])
    assert res_good_tr.passed
    assert res_good_tr.missing_keywords == []
    assert res_good_tr.naturalness_score >= 95

    # 5. Locked keyword overrides slop ban if explicitly locked by user (e.g. RPG title with 'realm')
    override_en = "Defend the frozen realm with 12 tactical towers and beat every boss offline."
    res_override = lint_copy(override_en, lang="en", field="gp_short_desc", locked_keywords=["realm", "towers", "offline"])
    assert res_override.passed

