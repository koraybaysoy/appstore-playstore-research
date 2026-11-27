"""Unit, ASO intelligence, compliance, and security tests for the Store Research & ASO Suite."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.robotparser import RobotFileParser

import pytest

from store_research import utils
from store_research.analyzer import (
    analyze_app,
    build_apple_100byte_keywords,
    build_cross_analysis,
    classify_hex_hue,
)
from store_research.app_store import _walk_json_extract
from store_research.cli import build_parser
from store_research.copy_linter import lint_copy
from store_research.dashboard import write_dashboard
from store_research.downloader import select_hybrid_timestamps
from store_research.models import AppRecord, AssetInventory, ImageAsset, ResearchRun, ReviewSample
from store_research.pipeline import purge_campaign_media, rebuild_run_reports
from store_research.report_generator import write_app_outputs, write_run_outputs
from store_research.utils import (
    anonymize_reviewer_id,
    is_url_allowed_by_robots,
    parse_store_target,
    safe_join,
    slugify,
    validate_asset_url,
)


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


def test_anonymize_reviewer_id_and_robots_txt_enforcement() -> None:
    assert anonymize_reviewer_id("John Doe", 1) == "reviewer_01"
    assert anonymize_reviewer_id("Ayşe Yılmaz", 12) == "reviewer_12"
    assert "John" not in anonymize_reviewer_id("John Doe", 3)

    rp = RobotFileParser()
    rp.parse(["User-agent: *", "Disallow: /blocked/", "Allow: /public/"])
    origin = "https://apps.apple.com"
    prev = utils._ROBOTS_CACHE.get(origin)
    existed = origin in utils._ROBOTS_CACHE
    try:
        utils._ROBOTS_CACHE[origin] = rp
        assert is_url_allowed_by_robots("https://apps.apple.com/public/app") is True
        assert is_url_allowed_by_robots("https://apps.apple.com/blocked/secret") is False
    finally:
        if existed:
            utils._ROBOTS_CACHE[origin] = prev
        else:
            utils._ROBOTS_CACHE.pop(origin, None)


def test_apple_100byte_keywords_deduplication_and_hue_classifier() -> None:
    kw_str = build_apple_100byte_keywords(
        title_terms=["Merge", "Kingdom"],
        subtitle_terms=["Offline", "Puzzle"],
        candidate_pool=["merge", "kingdom", "offline", "dragon", "castle", "tactical", "hero", "dragon", "strategy"],
        max_bytes=100,
    )
    parts = kw_str.split(",")
    assert "merge" not in parts
    assert "kingdom" not in parts
    assert "offline" not in parts
    assert "puzzle" not in parts
    assert "dragon" in parts
    assert len(parts) == len(set(parts))
    assert ", " not in kw_str
    assert len(kw_str.encode("utf-8")) <= 100

    assert classify_hex_hue("#10B981") == "Emerald / Green"
    assert classify_hex_hue("#EF4444") == "Crimson / Red"
    assert classify_hex_hue("#2563EB") == "Cobalt / Blue"
    assert classify_hex_hue("#18181B") == "Dark/Neutral"


def test_hybrid_video_timestamps_combine_scene_and_interval() -> None:
    ts = select_hybrid_timestamps(duration_sec=28.0, scene_timestamps=[3.2, 9.5, 16.4], max_frames=9)
    assert len(ts) <= 9
    tags = {tag for _, tag in ts}
    assert "SCN" in tags
    assert "TIM" in tags
    # Sorted chronologically
    times = [t for t, _ in ts]
    assert times == sorted(times)


def test_aso_analyzer_own_benchmark_evidence_and_xss_safe_dashboard(tmp_path: Path) -> None:
    own_rec = AppRecord(
        store="google_play",
        app_id="com.example.ownpuzzle",
        folder_name="gp_own-puzzle_com-example-ownpuzzle",
        country="us",
        lang="en",
        is_own_app=True,
        store_url="https://play.google.com/store/apps/details?id=com.example.ownpuzzle",
        title="Merge Kingdom: Puzzle RPG",
        subtitle_or_short_desc="Build castles, merge dragons, and conquer tactical puzzle battles offline!",
        description=(
            "Build your fantasy castle and merge dragons in three-minute rounds.\n"
            "Join 500K+ players worldwide in this tactical puzzle RPG adventure.\n"
            "Download now and unlock heroes, merge items, solve puzzles, and win battles.\n" * 6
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
            ReviewSample(author="reviewer_01", rating=5, text="Great game!", developer_reply="Thanks!"),
            ReviewSample(author="reviewer_02", rating=2, text="Too many ads and crash on level 5</script><script>alert(1)</script>"),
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
                dominant_colors=["#EF4444", "#112233"],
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

    rival_rec = AppRecord(
        store="apple_app_store",
        app_id="1053012308",
        folder_name="ios_rival-merge_1053012308",
        country="us",
        lang="en",
        store_url="https://apps.apple.com/us/app/rival-merge/id1053012308",
        title="Dragon Merge Tactics",
        subtitle_or_short_desc="Offline Castle Card Strategy",
        description=(
            "Draft tactical units and merge dragons offline across 100 handcrafted stages. "
            "Beat weekly bosses and unlock new castles without losing progress.\n" * 6
        ),
        developer="Rival Games",
        category="Games",
        rating=4.8,
        ratings_count=150000,
        free=True,
        offers_iap=True,
        last_updated="2026-11-22",
        icon_url="https://is1-ssl.mzstatic.com/icon.png",
        screenshot_phone_urls=[f"https://is1-ssl.mzstatic.com/s{i}.png" for i in range(7)],
        video_urls=["https://video-ssl.itunes.apple.com/preview.m3u8"],
        assets=AssetInventory(
            icon=ImageAsset(
                kind="icon",
                source_url="https://is1-ssl.mzstatic.com/icon.png",
                local_path="assets/icon/icon.png",
                width=1024,
                height=1024,
                orientation="square",
                aspect_ratio="1:1",
                dominant_colors=["#DC2626", "#18181B"],
                downloaded=True,
            ),
        ),
    )

    metrics_own = analyze_app(own_rec)
    analyze_app(rival_rec)
    assert metrics_own.brand_tier == "Challenger"
    assert 50 <= metrics_own.total_score <= 100
    assert 0 <= metrics_own.copy_naturalness_score <= 100
    assert "merge" in metrics_own.title_subtitle_overlap
    assert any("Reklam" in t for t in metrics_own.negative_review_themes)
    assert any(ev.evidence_id == "EV-ICON-01" for ev in own_rec.evidence_ledger)

    for rec in (own_rec, rival_rec):
        app_dir = tmp_path / "apps" / rec.folder_name
        out_app = write_app_outputs(rec, app_dir)
        assert out_app["metadata_json"].exists()
        assert out_app["evidence_json"].exists()
        assert out_app["metadata_md"].exists()
        assert out_app["report_md"].exists()
        # Zero em-dashes or en-dashes in generated reports
        report_txt = out_app["report_md"].read_text(encoding="utf-8")
        assert "\u2014" not in report_txt
        assert "\u2013" not in report_txt

    cross = build_cross_analysis([own_rec, rival_rec])
    assert cross["own_app_benchmark"] is not None
    assert cross["own_app_benchmark"]["own_title"] == "Merge Kingdom: Puzzle RPG"
    assert len(cross["recommended_differentiation_hues"]) == 3
    assert "must_have" in cross["keyword_tiers"]

    run = ResearchRun(
        run_id="test_run",
        campaign_name="Test Campaign",
        query="merge puzzle",
        stores=["google_play", "apple_app_store"],
        country="us",
        lang="en",
        created_at="2026-11-26T12:00:00Z",
        output_dir=str(tmp_path),
        official_only=True,
        own_app_target="com.example.ownpuzzle",
        apps=[own_rec, rival_rec],
        cross_analysis=cross,
    )
    out_run = write_run_outputs(run, tmp_path)
    assert out_run["general_report"].exists()
    assert out_run["optimization_plan"].exists()
    assert out_run["apps_index_csv"].exists()

    gen_txt = out_run["general_report"].read_text(encoding="utf-8")
    plan_txt = out_run["optimization_plan"].read_text(encoding="utf-8")
    assert "\u2014" not in gen_txt and "\u2013" not in gen_txt
    assert "\u2014" not in plan_txt and "\u2013" not in plan_txt

    dash = write_dashboard(run, tmp_path)
    html_text = dash.read_text(encoding="utf-8")
    js_text = (tmp_path / "dashboard.js").read_text(encoding="utf-8")
    # Security & CSP verification: no script breakout, strict CSP, zero inline style attr, zero innerHTML
    assert "</script><script>alert(1)" not in html_text
    assert "Content-Security-Policy" in html_text
    assert 'style="' not in html_text
    assert "innerHTML" not in js_text
    assert "document.write" not in js_text

    # Rebuild persists official_only and own_app_target
    rebuilt = rebuild_run_reports(tmp_path)
    assert rebuilt.official_only is True
    assert rebuilt.own_app_target == "com.example.ownpuzzle"
    assert len(rebuilt.apps) == 2


def test_purge_campaign_media_dry_run_and_preserve_reports(tmp_path: Path) -> None:
    app_dir = tmp_path / "apps" / "gp_demo_com-demo"
    icon_file = app_dir / "assets" / "icon" / "icon.png"
    vid_file = app_dir / "assets" / "videos" / "preview_01.mp4"
    icon_file.parent.mkdir(parents=True, exist_ok=True)
    vid_file.parent.mkdir(parents=True, exist_ok=True)
    icon_file.write_bytes(b"fake-png-bytes")
    vid_file.write_bytes(b"fake-mp4-video-bytes")

    report_file = app_dir / "report.md"
    ev_file = app_dir / "evidence.json"
    master_file = tmp_path / "GENEL_RAPOR.md"
    report_file.write_text("# Report", encoding="utf-8")
    ev_file.write_text(json.dumps({"evidence": []}), encoding="utf-8")
    master_file.write_text("# Master", encoding="utf-8")

    dry = purge_campaign_media(tmp_path, dry_run=True)
    assert dry["dry_run"] is True
    assert dry["files_matched"] == 2
    assert icon_file.exists() and vid_file.exists()

    real = purge_campaign_media(tmp_path, dry_run=False)
    assert real["dry_run"] is False
    assert real["files_matched"] == 2
    assert not icon_file.exists()
    assert not vid_file.exists()
    assert not (app_dir / "assets").exists()
    # Authored reports remain untouched
    assert report_file.exists()
    assert ev_file.exists()
    assert master_file.exists()


def test_cli_parser_supports_official_only_my_app_and_purge_media() -> None:
    parser = build_parser()
    args_res = parser.parse_args([
        "research", "--query", "deckbuilder", "--official-only", "--my-app", "id1053012308", "--limit", "3"
    ])
    assert args_res.official_only is True
    assert args_res.my_app == "id1053012308"
    assert args_res.limit == 3

    args_purge = parser.parse_args(["purge-media", "research/demo", "--dry-run"])
    assert args_purge.command == "purge-media"
    assert args_purge.dry_run is True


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
