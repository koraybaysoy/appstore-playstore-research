"""End-to-end research pipeline orchestrator, compliance mode, own-app benchmark, and media purge."""

from __future__ import annotations

import json
import logging
import shutil
from dataclasses import fields as dataclass_fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from .analyzer import analyze_app, build_cross_analysis
from .app_store import fetch_app_store_app, search_app_store
from .config import DEFAULT_RESEARCH_DIR
from .dashboard import write_dashboard
from .downloader import download_all_assets
from .google_play import fetch_google_play_app, search_google_play
from .models import (
    AppRecord,
    ASOMetrics,
    AssetInventory,
    EvidenceItem,
    IAPItem,
    ImageAsset,
    InAppEvent,
    ResearchRun,
    ReviewSample,
    VideoAsset,
)
from .report_generator import write_app_outputs, write_run_outputs
from .utils import parse_store_target, safe_join, slugify

logger = logging.getLogger(__name__)

_APP_RECORD_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(AppRecord))
_IMAGE_ASSET_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(ImageAsset))
_VIDEO_ASSET_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(VideoAsset))
_REVIEW_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(ReviewSample))
_IAP_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(IAPItem))
_EVENT_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(InAppEvent))
_EVIDENCE_FIELD_NAMES = frozenset(f.name for f in dataclass_fields(EvidenceItem))


def _filter_fields(raw: dict[str, Any], allowed: frozenset[str]) -> dict[str, Any]:
    return {k: v for k, v in raw.items() if k in allowed}


def run_research(
    query: str = "",
    targets: Sequence[str] = (),
    stores: Sequence[str] = ("google_play", "apple_app_store"),
    limit_per_store: int = 5,
    country: str = "us",
    lang: str = "en",
    campaign_name: str = "",
    output_root: Path | None = None,
    download_videos: bool = True,
    download_tablet: bool = True,
    fetch_reviews: bool = True,
    review_count: int = 15,
    official_only: bool = False,
    my_app: str = "",
) -> ResearchRun:
    """Execute a full App Store & Google Play market research and asset harvest campaign."""
    if not query and not targets and not my_app:
        raise ValueError("Provide at least a search 'query', '--my-app', or one or more direct 'targets'.")

    base_root = (output_root or DEFAULT_RESEARCH_DIR).resolve()
    base_root.mkdir(parents=True, exist_ok=True)

    now = datetime.now(tz=timezone.utc)
    label = campaign_name.strip() or query.strip() or "custom-targets"
    run_id = f"{now.strftime('%Y-%m-%d_%H%M')}_{slugify(label, 40)}"
    run_dir = safe_join(base_root, run_id)
    apps_root = safe_join(run_dir, "apps")
    apps_root.mkdir(parents=True, exist_ok=True)

    normalized_stores = [
        s for s in stores if s in ("google_play", "apple_app_store")
    ] or ["google_play", "apple_app_store"]
    if official_only:
        normalized_stores = ["apple_app_store"]
        logger.info("Compliance mode (--official-only): restricting store fetches to official Apple iTunes & RSS APIs.")

    queue: list[tuple[str, str, str]] = []
    seen_keys: set[tuple[str, str]] = set()
    own_app_key: tuple[str, str] | None = None

    def _enqueue(store: str, app_id: str, ctry: str) -> None:
        if official_only and store != "apple_app_store":
            logger.info("Skipping non-official store target %s::%s in --official-only mode.", store, app_id)
            return
        key = (store, app_id.strip())
        if key not in seen_keys and app_id.strip():
            seen_keys.add(key)
            queue.append((store, app_id.strip(), ctry.lower()))

    # 0. Optional own app target for head-to-head gap benchmarking
    if my_app.strip():
        own_kind, own_ident, own_ctry = parse_store_target(my_app.strip())
        if own_kind in ("google_play", "apple_app_store"):
            own_app_key = (own_kind, own_ident.strip())
            _enqueue(own_kind, own_ident, own_ctry or country)
        else:
            logger.warning("--my-app value %r is not a valid App Store / Google Play URL or ID.", my_app)

    # 1. Direct URLs or App IDs
    for raw in targets:
        kind, ident, ctry_override = parse_store_target(raw)
        if kind in ("google_play", "apple_app_store"):
            _enqueue(kind, ident, ctry_override or country)
        elif kind == "query":
            query = query or ident

    # 2. Keyword / genre search across selected stores
    if query.strip() and limit_per_store > 0:
        if "google_play" in normalized_stores:
            try:
                gp_hits = search_google_play(query, lang=lang, country=country, limit=limit_per_store)
                for h in gp_hits:
                    _enqueue("google_play", h["app_id"], country)
            except Exception as exc:  # noqa: BLE001
                logger.error("Google Play search failed for %r: %s", query, exc)

        if "apple_app_store" in normalized_stores:
            try:
                ios_hits = search_app_store(query, country=country, lang=lang, limit=limit_per_store)
                for h in ios_hits:
                    _enqueue("apple_app_store", h["app_id"], country)
            except Exception as exc:  # noqa: BLE001
                logger.error("Apple App Store search failed for %r: %s", query, exc)

    # 3. Fetch metadata, download assets, analyze ASO + evidence ledger, write per-app reports
    records: list[AppRecord] = []
    for idx, (store, app_id, ctry) in enumerate(queue, start=1):
        logger.info("[%d/%d] Processing %s :: %s (%s)", idx, len(queue), store, app_id, ctry)
        try:
            if store == "google_play":
                record = fetch_google_play_app(
                    app_id,
                    lang=lang,
                    country=ctry,
                    fetch_reviews=fetch_reviews,
                    review_count=review_count,
                )
            else:
                record = fetch_app_store_app(
                    app_id,
                    country=ctry,
                    lang=lang,
                    fetch_reviews=fetch_reviews,
                    review_count=review_count,
                    official_only=official_only,
                )

            if own_app_key and (record.store, record.app_id) == own_app_key:
                record.is_own_app = True

            app_dir = safe_join(apps_root, record.folder_name)
            download_all_assets(
                record,
                app_dir,
                download_videos=download_videos and (not official_only),
                download_tablet=download_tablet,
                official_only=official_only,
            )
            analyze_app(record)
            write_app_outputs(record, app_dir)
            records.append(record)
        except Exception as exc:  # noqa: BLE001
            logger.error("Failed processing %s :: %s -> %s", store, app_id, exc)

    # 4. Cross-competitor analysis, master reports, and visual HTML dashboard
    cross = build_cross_analysis(records)
    run = ResearchRun(
        run_id=run_id,
        campaign_name=label,
        query=query,
        stores=normalized_stores,
        country=country.lower(),
        lang=lang.lower(),
        created_at=now.isoformat(),
        output_dir=str(run_dir),
        official_only=official_only,
        own_app_target=my_app.strip(),
        apps=records,
        cross_analysis=cross,
    )
    write_run_outputs(run, run_dir)
    write_dashboard(run, run_dir)
    return run


def _record_from_dict(d: dict[str, Any]) -> AppRecord:
    """Rehydrate an AppRecord dataclass safely from saved v1.0+ metadata.json."""
    assets_d = d.get("assets") or {}
    icon_d = assets_d.get("icon")
    fg_d = assets_d.get("feature_graphic")
    inventory = AssetInventory(
        icon=ImageAsset(**_filter_fields(icon_d, _IMAGE_ASSET_FIELD_NAMES)) if isinstance(icon_d, dict) else None,
        feature_graphic=ImageAsset(**_filter_fields(fg_d, _IMAGE_ASSET_FIELD_NAMES)) if isinstance(fg_d, dict) else None,
        screenshots_phone=[
            ImageAsset(**_filter_fields(x, _IMAGE_ASSET_FIELD_NAMES))
            for x in (assets_d.get("screenshots_phone") or [])
            if isinstance(x, dict)
        ],
        screenshots_tablet=[
            ImageAsset(**_filter_fields(x, _IMAGE_ASSET_FIELD_NAMES))
            for x in (assets_d.get("screenshots_tablet") or [])
            if isinstance(x, dict)
        ],
        screenshots_sheet_path=str(assets_d.get("screenshots_sheet_path") or ""),
        videos=[
            VideoAsset(**_filter_fields(x, _VIDEO_ASSET_FIELD_NAMES))
            for x in (assets_d.get("videos") or [])
            if isinstance(x, dict)
        ],
    )
    skip_keys = {"assets", "aso", "reviews", "iap_items", "in_app_events", "evidence_ledger"}
    rec_kwargs = {
        k: v for k, v in d.items()
        if k in _APP_RECORD_FIELD_NAMES and k not in skip_keys
    }
    record = AppRecord(
        **rec_kwargs,
        reviews=[
            ReviewSample(**_filter_fields(x, _REVIEW_FIELD_NAMES))
            for x in (d.get("reviews") or [])
            if isinstance(x, dict)
        ],
        iap_items=[
            IAPItem(**_filter_fields(x, _IAP_FIELD_NAMES))
            for x in (d.get("iap_items") or [])
            if isinstance(x, dict)
        ],
        in_app_events=[
            InAppEvent(**_filter_fields(x, _EVENT_FIELD_NAMES))
            for x in (d.get("in_app_events") or [])
            if isinstance(x, dict)
        ],
        evidence_ledger=[
            EvidenceItem(**_filter_fields(x, _EVIDENCE_FIELD_NAMES))
            for x in (d.get("evidence_ledger") or [])
            if isinstance(x, dict)
        ],
        assets=inventory,
        aso=ASOMetrics(),
    )
    return record


def rebuild_run_reports(run_dir: Path) -> ResearchRun:
    """Re-run ASO analysis, reports, and HTML dashboard from existing saved metadata.json files."""
    resolved = run_dir.resolve()
    cfg_path = safe_join(resolved, "run_config.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    apps_root = safe_join(resolved, "apps")

    records: list[AppRecord] = []
    if apps_root.exists():
        for app_dir in sorted(apps_root.iterdir()):
            meta_file = app_dir / "metadata.json"
            if app_dir.is_dir() and meta_file.exists():
                raw = json.loads(meta_file.read_text(encoding="utf-8"))
                rec = _record_from_dict(raw)
                analyze_app(rec)
                write_app_outputs(rec, app_dir)
                records.append(rec)

    run = ResearchRun(
        run_id=cfg.get("run_id") or resolved.name,
        campaign_name=cfg.get("campaign_name") or resolved.name,
        query=cfg.get("query") or "",
        stores=cfg.get("stores") or ["google_play", "apple_app_store"],
        country=cfg.get("country") or "us",
        lang=cfg.get("lang") or "en",
        created_at=cfg.get("created_at") or datetime.now(tz=timezone.utc).isoformat(),
        output_dir=str(resolved),
        official_only=bool(cfg.get("official_only", False)),
        own_app_target=str(cfg.get("own_app_target") or ""),
        apps=records,
        cross_analysis=build_cross_analysis(records),
    )
    write_run_outputs(run, resolved)
    write_dashboard(run, resolved)
    return run


def purge_campaign_media(run_dir: Path, dry_run: bool = False) -> dict[str, Any]:
    """Delete downloaded third-party competitor media under apps/*/assets/ while preserving all reports."""
    resolved = run_dir.resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise FileNotFoundError(f"Campaign folder not found: {resolved}")

    apps_root = safe_join(resolved, "apps")
    removed_files: list[str] = []
    reclaimed_bytes = 0

    if apps_root.exists():
        for app_dir in sorted(apps_root.iterdir()):
            if not app_dir.is_dir():
                continue
            assets_dir = app_dir / "assets"
            if not assets_dir.exists() or not assets_dir.is_dir():
                continue
            for item in sorted(assets_dir.rglob("*")):
                if item.is_file():
                    size = item.stat().st_size
                    reclaimed_bytes += size
                    removed_files.append(item.relative_to(resolved).as_posix())
                    if not dry_run:
                        item.unlink(missing_ok=True)
            if not dry_run:
                shutil.rmtree(assets_dir, ignore_errors=True)

    return {
        "campaign_dir": str(resolved),
        "dry_run": dry_run,
        "files_matched": len(removed_files),
        "reclaimed_bytes": reclaimed_bytes,
        "preserved_reports": [
            "GENEL_RAPOR.md",
            "UYGULAMA_OPTIMIZASYON_PLANI.md",
            "apps_index.csv",
            "apps_index.json",
            "run_config.json",
            "dashboard.html",
            "apps/*/report.md",
            "apps/*/metadata.md",
            "apps/*/metadata.json",
            "apps/*/evidence.json",
        ],
        "sample_files": removed_files[:20],
    }
