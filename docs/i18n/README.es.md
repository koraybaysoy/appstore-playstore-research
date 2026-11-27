<div align="center">

# Store Research & ASO Toolkit

**Herramienta local de investigación de App Store y Google Play, descarga de assets y videos, auditoría ASO y validador de textos sin clichés de IA para agentes de código.**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <strong>Español</strong> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.de.md">Deutsch</a> ·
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
  <img src="../../assets/dashboard-preview.png" alt="Vista previa del panel HTML local de Store Research y ASO con matriz competitiva, niveles de palabras clave, tonos de icono y registro de evidencias" width="100%">
</p>
<p><sub>Estudio local de analítica ASO (<code>dashboard.html</code>, sin CDN, CSP estricta, temas claro y oscuro) generado automáticamente tras cada análisis.</sub></p>

</div>

---

## Qué Hace Este Proyecto

Crear una app o un juego móvil toma meses, pero la ficha de tienda y el ASO suelen resolverse a último momento. Esta herramienta corre localmente en tu computadora sin claves API ni suscripciones. Dado un término de búsqueda o enlaces directos de competidores, recopila metadatos, iconos, gráficos destacados, capturas de pantalla y videos promocionales de **Google Play Store** y **Apple App Store**.

Además genera hojas de contacto numeradas (`screenshots_sheet.png`) y storyboards de video con marcas de tiempo (`*_storyboard.png`) para que agentes multimodales como Claude Code, Codex, Antigravity, Cursor o GitHub Copilot revisen los recursos visuales directamente y redacten los textos y briefs de tu propia aplicación.

## Funciones Principales

- **Extracción Dual (Sin Claves API):**
  - **Google Play:** Título, descripción corta y completa (con HTML), categoría, calificación, descargas, compras integradas, anuncios, notas de versión, reseñas con respuestas del desarrollador, icono 512px, gráfico destacado 1024x500, capturas sin duplicados y video de YouTube.
  - **Apple App Store:** Combina la API de iTunes con el análisis SSR (`#serialized-server-data`) de `apps.apple.com` para obtener subtítulo, texto promocional, compras integradas, eventos dentro de la app, capturas de iPhone/iPad, videos `.m3u8`/`.mp4` y reseñas RSS.
- **Descarga de Assets y Análisis Visual:**
  - Descarga videos de YouTube (`yt-dlp`) y streams HLS de Apple (`ffmpeg`), extrae paletas de colores dominantes, resoluciones y orientaciones con Pillow.
- **Puntuación ASO/SEO 2026:**
  - Verifica límites oficiales de Apple y Google Play, detecta repeticiones entre título y subtítulo, calcula mapas de palabras clave (unigramas/bigramas) y agrupa quejas frecuentes en reseñas negativas.
- **Informes y Panel Local (`dashboard.html`):**
  - Genera `metadata.json`, `metadata.md`, `report.md` por app, más `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md` y un panel HTML local sin CDNs externos ni `innerHTML`.
- **Validador Anti-AI-Slop con Bloqueo de Keywords (`lint-copy`):**
  - Revisa textos de tienda en inglés y turco contra rayas largas, clichés de IA y muletillas mientras asegura que el 100% de tus palabras clave ASO bloqueadas permanezcan intactas.
- **Comparativa Propia, Cumplimiento y Limpieza de Medios (`--my-app`, `--official-only`, `purge-media`):**
  - Compara tu propia app frente al mercado (`--my-app`), genera palabras clave de Apple de 100 bytes sin duplicados y oportunidades de color de icono, anonimiza autores de reseñas (`reviewer_XX`), respeta `robots.txt`, admite `--official-only` y elimina medios de terceros con `purge-media` conservando tus informes.

## Instalar como Plugin o Agent Skills

```bash
# skills.sh / npx skills (Claude Code, Codex, Cursor, Antigravity, Copilot)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Instalación directa como Plugin en Claude Code
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## Agentes de IA Compatibles

| Herramienta | Configuración / Skills | Estado |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Nativo |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Nativo |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Nativo |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | Nativo |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Nativo |
| **Claude Desktop / Clientes MCP** | `python -m store_research.mcp_server` | Nativo |

## Instalación Rápida

Requisitos: **Python 3.11+** y **FFmpeg** disponible en tu `PATH`.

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

## Uso por CLI

```bash
# Búsqueda rápida en ambas tiendas
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8

# Investigación completa con descarga de assets, videos, informes y dashboard
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"

# Validar textos de tienda con bloqueo de palabras clave
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## Proyectos Open Source Utilizados

Este proyecto se apoya en las siguientes librerías y estándares abiertos:

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (metadatos y reseñas de Google Play)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) y [FFmpeg](https://ffmpeg.org/) (descarga de videos de YouTube y Apple HLS, fotogramas de storyboard)
- [Pillow](https://python-pillow.org/) (validación de imágenes, paletas de color y hojas de contacto)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) y [Requests](https://requests.readthedocs.io/) (análisis de páginas de Apple y HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (servidor MCP local)
- Estándares abiertos [AGENTS.md](https://agents.md/) y [Agent Skills](https://agentskills.io/)

## Licencia

[MIT](../../LICENSE)
