"""Local stdio MCP Server exposing Store Research, ASO Intelligence, and Compliance tools."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as _MCPServer  # type: ignore[no-redef]

from .app_store import search_app_store
from .config import DEFAULT_RESEARCH_DIR
from .copy_linter import lint_copy
from .google_play import search_google_play
from .pipeline import purge_campaign_media, rebuild_run_reports, run_research
from .utils import safe_join

mcp = _MCPServer("store-research-aso")


@mcp.tool()
def search_stores(
    query: str,
    stores: str = "both",
    country: str = "us",
    lang: str = "en",
    limit: int = 8,
    official_only: bool = False,
) -> dict[str, Any]:
    """Search Google Play Store and/or Apple App Store without downloading assets yet."""
    selected = (
        ["apple_app_store"]
        if official_only
        else (
            ["google_play", "apple_app_store"]
            if stores in ("both", "all")
            else [s.strip() for s in stores.split(",") if s.strip()]
        )
    )
    result: dict[str, Any] = {}
    if "google_play" in selected:
        result["google_play"] = search_google_play(query, lang=lang, country=country, limit=limit)
    if "apple_app_store" in selected:
        result["apple_app_store"] = search_app_store(query, country=country, lang=lang, limit=limit)
    return result


@mcp.tool()
def run_market_research(
    query: str = "",
    targets: list[str] | None = None,
    my_app: str = "",
    stores: str = "both",
    limit_per_store: int = 5,
    country: str = "us",
    lang: str = "en",
    campaign_name: str = "",
    download_videos: bool = True,
    official_only: bool = False,
) -> dict[str, Any]:
    """Run full App Store & Play Store research, optional own-app gap benchmark, compliance mode, reports, and dashboard."""
    selected = (
        ["google_play", "apple_app_store"]
        if stores in ("both", "all")
        else [s.strip() for s in stores.split(",") if s.strip()]
    )
    run = run_research(
        query=query,
        targets=targets or [],
        stores=selected,
        limit_per_store=limit_per_store,
        country=country,
        lang=lang,
        campaign_name=campaign_name,
        download_videos=download_videos,
        official_only=official_only,
        my_app=my_app,
    )
    return {
        "run_id": run.run_id,
        "output_dir": run.output_dir,
        "official_only": run.official_only,
        "app_count": len(run.apps),
        "cross_analysis": run.cross_analysis,
        "apps": [
            {
                "store": a.store,
                "app_id": a.app_id,
                "is_own_app": a.is_own_app,
                "folder_name": a.folder_name,
                "title": a.title,
                "aso_score": a.aso.total_score,
                "grade": a.aso.grade,
                "copy_naturalness_score": a.aso.copy_naturalness_score,
                "icon_path": a.assets.icon.local_path if a.assets.icon else "",
                "screenshots_sheet": a.assets.screenshots_sheet_path,
                "storyboards": [v.storyboard_path for v in a.assets.videos if v.storyboard_path],
                "report_path": str(Path(run.output_dir) / "apps" / a.folder_name / "report.md"),
                "evidence_path": str(Path(run.output_dir) / "apps" / a.folder_name / "evidence.json"),
            }
            for a in run.apps
        ],
        "general_report": str(Path(run.output_dir) / "GENEL_RAPOR.md"),
        "optimization_plan": str(Path(run.output_dir) / "UYGULAMA_OPTIMIZASYON_PLANI.md"),
        "dashboard_html": str(Path(run.output_dir) / "dashboard.html"),
    }


@mcp.tool()
def list_research_campaigns() -> list[dict[str, Any]]:
    """List all saved market research campaigns under the research directory."""
    if not DEFAULT_RESEARCH_DIR.exists():
        return []
    items: list[dict[str, Any]] = []
    for d in sorted(DEFAULT_RESEARCH_DIR.iterdir(), reverse=True):
        if not d.is_dir():
            continue
        cfg_file = d / "run_config.json"
        if cfg_file.exists():
            cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
            cfg["path"] = str(d)
            items.append(cfg)
    return items


@mcp.tool()
def rebuild_campaign_reports(campaign_folder_name: str) -> dict[str, Any]:
    """Rebuild ASO reports and dashboard.html for an existing campaign folder under research/."""
    target_dir = safe_join(DEFAULT_RESEARCH_DIR, campaign_folder_name)
    run = rebuild_run_reports(target_dir)
    return {
        "run_id": run.run_id,
        "output_dir": run.output_dir,
        "official_only": run.official_only,
        "app_count": len(run.apps),
    }


@mcp.tool()
def purge_campaign_media_tool(campaign_folder_name: str, dry_run: bool = False) -> dict[str, Any]:
    """Delete downloaded third-party media files under a campaign folder while keeping all Markdown/JSON/CSV reports."""
    target_dir = safe_join(DEFAULT_RESEARCH_DIR, campaign_folder_name)
    return purge_campaign_media(target_dir, dry_run=dry_run)


@mcp.tool()
def lint_store_copy(
    text: str,
    lang: str = "auto",
    field: str = "general",
    locked_keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Check English or Turkish store copy for AI slop, em-dashes, grammar/tone consistency, char limits, and 100% locked ASO keyword preservation."""
    return lint_copy(text=text, lang=lang, field=field, locked_keywords=locked_keywords).to_dict()


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
