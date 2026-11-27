<div align="center">

# Store Research & ASO Toolkit

**Lokale App-Store- und Google-Play-Wettbewerbsanalyse, Asset- und Video-Downloader, ASO-Audit-Generator und Anti-AI-Slop-Textprüfer für KI-Coding-Agenten.**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ja.md">日本語</a> ·
  <strong>Deutsch</strong> ·
  <a href="README.ko.md">한국어</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-22C55E" alt="MIT License">
  <img src="https://img.shields.io/badge/MCP-Ready-8B5CF6" alt="MCP Ready">
  <img src="https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Copilot-0EA5E9" alt="Multi-Agent Compatible">
</p>

<br>

<p>
  <img src="../../assets/dashboard-preview.png" alt="Lokale Store-Research- und ASO-Dashboard-Vorschau mit Wettbewerbsmatrix, Keyword-Tiers, Icon-Farblücken und Nachweis-Index" width="100%">
</p>
<p><sub>Eigenständiges lokales ASO-Analytics-Studio (<code>dashboard.html</code>, ohne CDN, strikte CSP, helles und dunkles Theme), automatisch nach jedem Lauf erzeugt.</sub></p>

</div>

---

## Überblick

Die Entwicklung einer Mobile-App oder eines Spiels dauert Monate, aber Store-Texte und ASO werden oft kurz vor dem Release erledigt. Dieses Toolkit läuft komplett lokal ohne API-Kosten. Gib eine Suchanfrage oder direkte Store-Links an, und das Tool lädt Metadaten, Icons, Feature Graphics, Smartphone-/Tablet-Screenshots und Vorschauvideos aus dem **Google Play Store** und **Apple App Store** herunter.

Zusätzlich erzeugt es nummerierte Kontaktbögen (`screenshots_sheet.png`) und Video-Storyboards mit Zeitstempeln (`*_storyboard.png`), damit multimodale KI-Agenten (Claude Code, Codex, Antigravity, Cursor, GitHub Copilot) die visuellen Assets der Konkurrenz direkt prüfen und Store-Texte sowie Briefings für deine eigene App erstellen können.

## Funktionen

- **Beide Stores ohne API-Schlüssel:**
  - **Google Play:** Titel, Kurz- und Langbeschreibung (inkl. HTML), Kategorie, Bewertung, Downloads, IAP/Werbung, Changelog, Rezensionen mit Entwicklerantworten, 512px-Icon, 1024x500-Feature-Graphic, deduplizierte Screenshots und YouTube-Trailer.
  - **Apple App Store:** Kombiniert die iTunes Search/Lookup API mit SSR-Parsing (`#serialized-server-data`) von `apps.apple.com` für Untertitel, Promotion-Text, IAP-Liste, In-App-Events, iPhone/iPad-Screenshots, `.m3u8`/`.mp4`-Vorschauvideos und RSS-Rezensionen.
- **Asset-Download & Visuelle Analyse:**
  - Lädt YouTube-Videos via `yt-dlp` und Apple-HLS-Streams via `ffmpeg`, ermittelt Auflösungen, Seitenverhältnisse und dominante Farbpaletten über Pillow.
- **ASO/SEO-Bewertung (Stand 2026):**
  - Prüft Apple- und Google-Play-Zeichenlimits, berechnet 6-teilige ASO-Scores (0-100), erstellt N-Gramm-Keyword-Listen und gruppiert Beschwerden aus negativen Bewertungen.
- **Berichte & Lokales Dashboard (`dashboard.html`):**
  - Erstellt `metadata.json`, `metadata.md`, `report.md` pro App sowie `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md` und ein lokales HTML-Dashboard ohne externe CDNs und ohne `innerHTML`.
- **Anti-AI-Slop-Linter mit Keyword-Lock (`lint-copy`):**
  - Prüft englische und türkische Store-Texte auf Gedankenstriche, KI-Klischees und monotone Satzmuster und stellt sicher, dass alle gesperrten ASO-Keywords zu 100 % erhalten bleiben.
- **Compliance-Modus, Eigen-App-Vergleich & Medienbereinigung (`--my-app`, `--official-only`, `purge-media`):**
  - Vergleicht deine eigene App direkt gegen den Marktdurchschnitt (`--my-app`), erstellt deduplizierte 100-Byte-Apple-Keywords und Icon-Farblücken-Empfehlungen, anonymisiert Rezensenten (`reviewer_XX`), prüft `robots.txt`, unterstützt `--official-only` und löscht Drittanbieter-Medien per `purge-media` bei Erhalt aller Berichte.

## Als Plugin oder Agent Skills installieren

```bash
# skills.sh / npx skills (Claude Code, Codex, Cursor, Antigravity, Copilot)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Ein-Schritt-Installation als Claude Code Plugin
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## Unterstützte KI-Agenten

| Tool | Konfiguration / Skills | Status |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Nativ |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Nativ |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Nativ |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | Nativ |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Nativ |
| **Claude Desktop / MCP-Clients** | `python -m store_research.mcp_server` | Nativ |

## Schnellstart

Voraussetzungen: **Python 3.11+** und **FFmpeg** im `PATH`.

```bash
# macOS / Linux
git clone https://github.com/koraybaysoy/appstore-playstore-research.git
cd appstore-playstore-research
bash ./setup.sh
```

```powershell
# Windows (PowerShell)
git clone https://github.com/koraybaysoy/appstore-playstore-research.git
cd appstore-playstore-research
.\setup.ps1
```

## CLI-Beispiele

```bash
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## Verwendete Open-Source-Projekte

Dieses Projekt nutzt folgende Open-Source-Bibliotheken und offenen Standards:

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (Google-Play-Metadaten und Rezensionen)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) und [FFmpeg](https://ffmpeg.org/) (YouTube- und Apple-HLS-Videodownloads, Storyboard-Frames)
- [Pillow](https://python-pillow.org/) (Bildprüfung, Farbpaletten und Kontaktbögen)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) und [Requests](https://requests.readthedocs.io/) (Apple-Webseiten-Parsing und HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (lokaler MCP-Server)
- Offene Standards [AGENTS.md](https://agents.md/) und [Agent Skills](https://agentskills.io/)

## Lizenz

[MIT](../../LICENSE)
