<div align="center">

# Store Research & ASO Toolkit

**Local App Store and Google Play competitor research, visual/video asset downloader, ASO audit generator, and anti-AI-slop copy linter for AI coding agents.**

<p>
  <strong>English</strong> ·
  <a href="docs/i18n/README.tr.md">Türkçe</a> ·
  <a href="docs/i18n/README.zh-CN.md">简体中文</a> ·
  <a href="docs/i18n/README.es.md">Español</a> ·
  <a href="docs/i18n/README.pt-BR.md">Português</a> ·
  <a href="docs/i18n/README.ja.md">日本語</a> ·
  <a href="docs/i18n/README.de.md">Deutsch</a> ·
  <a href="docs/i18n/README.ko.md">한국어</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-22C55E" alt="MIT License">
  <img src="https://img.shields.io/badge/MCP-Ready-8B5CF6" alt="MCP Ready">
  <img src="https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Copilot-0EA5E9" alt="Multi-Agent Compatible">
</p>

</div>

---

## Why This Exists

Shipping a mobile app or game takes months. Store listing optimization often gets rushed in one evening. Paid ASO tools charge monthly fees and still leave you manually saving screenshots, downloading preview videos, and copying descriptions across both stores.

This toolkit runs locally on your machine with zero API fees. Point it at a genre query or a list of competitor URLs, and it pulls metadata, icons, feature graphics, phone/tablet screenshots, and preview videos from both **Google Play Store** and **Apple App Store**. It also generates labeled contact sheets and video storyboards so multimodal AI agents (Claude Code, Antigravity, Codex, Cursor, Copilot) can inspect competitor visuals directly and draft store listings for your own project.

## What It Does

- **Dual-Store Scraping (No API Keys):**
  - **Google Play:** Title, short/full description (plus HTML formatting), category, rating, installs, IAP/ads flags, release notes, recent reviews with developer replies, 512px icon, 1024x500 feature graphic, deduplicated high-res screenshots, and YouTube promo video.
  - **Apple App Store:** iTunes Search/Lookup API combined with `apps.apple.com` SSR (`#serialized-server-data`) parsing to capture fields the API omits: subtitle, promotional text, IAP list, in-app events, iPhone/iPad screenshots, `.m3u8`/`.mp4` app preview videos, and RSS customer reviews.
- **Asset Downloading & Visual Prep:**
  - Downloads icons, feature graphics, phone/tablet screenshots, YouTube videos (`yt-dlp`), and Apple HLS `.m3u8` preview videos (`ffmpeg`).
  - Extracts dominant color palettes, dimensions, orientations, and aspect ratios via Pillow.
  - Builds a numbered `screenshots_sheet.png` contact sheet and timestamped `*_storyboard.png` video grids for fast side-by-side review.
- **2026 ASO & SEO Scoring:**
  - Checks Apple limits (30-char title, 30-char subtitle, 100-byte keywords) and Google Play limits (30-char title, 80-char short description, 4,000-char NLP description, prohibited title terms).
  - Computes 6-dimension 0-100 ASO scores, brand maturity tiers (`Dominant`, `Established`, `Challenger`), unigram/bigram keyword maps, and negative review complaint themes.
- **Reports & Local Comparison Studio:**
  - Outputs per-app `metadata.json`, `metadata.md`, `report.md`, plus campaign-level `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md`, and a self-contained local `dashboard.html` (zero external CDNs, strict CSP, no `innerHTML`).
- **Anti-AI-Slop Copy Linter with Keyword-Lock (`lint-copy`):**
  - Validates English and Turkish store copy against em-dashes, AI buzzwords, repetitive sentence structures, and pronoun mixing while enforcing 100% preservation of your locked ASO keywords.

## Install as Plugin or Agent Skills

### 1. Universal Agent Skills (`skills.sh` / `npx skills`)
Works with **Claude Code, Codex, Cursor, Antigravity, GitHub Copilot, Windsurf**, and other Agent Skills clients:

```bash
# Install both skills (store-research + natural-store-copy)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Or install a single skill
npx skills add https://github.com/koraybaysoy/appstore-playstore-research --skill store-research
npx skills add https://github.com/koraybaysoy/appstore-playstore-research --skill natural-store-copy
```

### 2. Claude Code Plugin (One-Step Marketplace Install)
```text
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

### 3. Claude Code Global MCP (Use From Any Project Folder)
After running `setup.ps1` or `setup.sh` once, register the local MCP server globally so Claude Code can call it from any app or game repository:

```bash
claude mcp add --scope user store-research \
  -e PYTHONPATH="/absolute/path/to/appstore-playstore-research/src" \
  -- "/absolute/path/to/appstore-playstore-research/.venv/bin/python" -m store_research.mcp_server
```

### 4. Cursor & Antigravity Plugins
- **Cursor:** Includes `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, `.cursor/rules/store-research.mdc`, and `.mcp.json`.
- **Antigravity:** Includes root `plugin.json`, `mcp_config.json`, `.agents/skills/`, and `.agents/rules/`.

## Supported AI Coding Agents

This repository ships with native config files and project skills for all major coding agents:

| Tool | Config / Discovery Path | Status |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Native |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Native |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Native |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | Native |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Native |
| **Claude Desktop / Any MCP Client** | `python -m store_research.mcp_server` (stdio MCP) | Native |

## Prerequisites

- **Python 3.11+**
- **FFmpeg** in your system `PATH` (required for Apple `.m3u8` preview videos, YouTube stream merging, and video storyboard frame extraction):
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`

## Quick Setup

### Windows (PowerShell)
```powershell
git clone https://github.com/koraybaysoy/appstore-playstore-research.git
cd appstore-playstore-research
.\setup.ps1
```

### macOS / Linux
```bash
git clone https://github.com/koraybaysoy/appstore-playstore-research.git
cd appstore-playstore-research
bash ./setup.sh
```

## CLI Usage

```bash
# 1. Preview search results across both stores before downloading
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8

# 2. Full research run (metadata, icons, feature graphics, screenshots, videos, reports, dashboard)
./.venv/bin/python -m store_research.cli research \
  --query "roguelike deckbuilder" \
  --stores both \
  --limit 5 \
  --country us \
  --lang en \
  --name "roguelike-deckbuilder-us"

# 3. Analyze specific store URLs or IDs directly
./.venv/bin/python -m store_research.cli research \
  --targets "https://play.google.com/store/apps/details?id=com.supercell.clashroyale" "https://apps.apple.com/us/app/clash-royale/id1053012308" \
  --name "clash-royale-benchmark"

# 4. Validate drafted EN or TR store copy for AI slop and locked ASO keywords
./.venv/bin/python -m store_research.cli lint-copy \
  --lang en \
  --field apple_subtitle \
  --keywords "merge,puzzle,offline" \
  --text "Offline Merge & Logic Puzzle"

# 5. Rebuild reports and dashboard.html without re-downloading assets
./.venv/bin/python -m store_research.cli rebuild "research/<campaign_folder>"

# 6. List saved campaigns
./.venv/bin/python -m store_research.cli list
```

*(On Windows, replace `./.venv/bin/python` with `.\.venv\Scripts\python.exe`.)*

## Using With AI Agents (Prompt Example)

Open this repository in **Claude Code**, **Codex**, **Antigravity**, **Cursor**, or **Copilot** and paste a prompt like this:

```text
Read .agents/skills/store-research/SKILL.md and .agents/skills/natural-store-copy/SKILL.md.
Inspect my finished app at "/path/to/my-app" first to understand its core mechanics.
Then run market research for "<genre or keyword>" across Google Play and Apple App Store (5 competitors per store, US/en).
Visually inspect every downloaded icon, screenshots_sheet.png, and video storyboard.
Fill in each competitor's report.md, complete GENEL_RAPOR.md, and produce a tailored store listing and asset brief in UYGULAMA_OPTIMIZASYON_PLANI.md.
Verify every drafted store text with lint-copy until PASS with 100% locked keyword retention.
```

## Connecting as an MCP Server

`.mcp.json` is included at the repository root for Claude Code and Cursor. For **Claude Desktop** (`claude_desktop_config.json`), point to your local `.venv` Python binary:

```json
{
  "mcpServers": {
    "store-research": {
      "command": "/absolute/path/to/repo/.venv/bin/python",
      "args": ["-m", "store_research.mcp_server"],
      "env": {
        "PYTHONPATH": "/absolute/path/to/repo/src"
      }
    }
  }
}
```

Exposed MCP tools: `search_stores`, `run_market_research`, `list_research_campaigns`, `rebuild_campaign_reports`, and `lint_store_copy`.

## Output Structure

All downloaded media stays local under `research/` (git-ignored):

```text
research/
└── 2026-11-26_1230_roguelike-deckbuilder-us/
    ├── dashboard.html                 # Side-by-side icons, screenshots, videos, ASO scores
    ├── GENEL_RAPOR.md                 # Cross-competitor matrix, keyword pools, creative trends
    ├── UYGULAMA_OPTIMIZASYON_PLANI.md # Ready-to-edit store metadata and asset production brief
    ├── apps_index.csv                 # Spreadsheet-ready summary table
    ├── apps_index.json                # Complete structured run data
    └── apps/
        └── gp_example-game_com-example/
            ├── report.md              # Per-app ASO, SEO, and visual/video audit
            ├── metadata.md            # Archived title, descriptions, IAPs, changelog, reviews
            ├── metadata.json          # Raw + normalized listing JSON
            └── assets/
                ├── icon/
                ├── feature_graphic/
                ├── screenshots_phone/
                ├── screenshots_tablet/
                ├── screenshots_sheet.png
                ├── videos/
                └── video_frames/      # Keyframes + timestamped *_storyboard.png
```

## Security & Privacy Notes

- **SSRF Protection:** Asset and video downloads are restricted to HTTPS and allow-listed Apple, Google, and YouTube CDN hosts.
- **Path Safety:** All generated folders and filenames are slugified and checked against directory traversal.
- **Subprocess Safety:** `ffmpeg` and `ffprobe` are always called with `shell=False` and explicit argument arrays.
- **Safe Local Dashboard:** `dashboard.html` enforces a strict Content Security Policy and builds all DOM nodes via `document.createElement` and `textContent` (no `innerHTML`).
- **Prompt Injection Defense:** Agent rules explicitly treat scraped descriptions and user reviews as untrusted data.

## Built With

This project builds on several open-source libraries and standards:

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (Google Play metadata and reviews)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [FFmpeg](https://ffmpeg.org/) (YouTube and Apple HLS video downloads, storyboard frames)
- [Pillow](https://python-pillow.org/) (image validation, palette extraction, contact sheets)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) and [Requests](https://requests.readthedocs.io/) (Apple web metadata parsing and HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (local MCP server)
- [AGENTS.md](https://agents.md/) and [Agent Skills](https://agentskills.io/) open standards

## License

[MIT](LICENSE)
