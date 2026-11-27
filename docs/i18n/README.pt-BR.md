<div align="center">

# Store Research & ASO Toolkit

**Pesquisa local de concorrentes na App Store e Google Play, download de assets e vídeos, auditoria ASO e validador de textos sem clichês de IA para agentes de código.**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a> ·
  <strong>Português</strong> ·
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
  <img src="../../assets/dashboard-preview.png" alt="Prévia do painel HTML local Store Research e ASO com matriz competitiva, níveis de palavras-chave, tons de ícone e registro de evidências" width="100%">
</p>
<p><sub>Estúdio local de análise ASO (<code>dashboard.html</code>, sem CDN, CSP estrita, temas claro e escuro) gerado automaticamente ao final de cada análise.</sub></p>

</div>

---

## O Que Este Projeto Faz

Desenvolver um app ou jogo mobile leva meses, mas a otimização da página da loja costuma ficar para a véspera do lançamento. Esta ferramenta roda localmente sem custo de API. Basta informar uma palavra-chave de categoria ou links de concorrentes para baixar metadados, ícones, feature graphics, capturas de tela e vídeos de prévia da **Google Play Store** e da **Apple App Store**.

Ela também gera folhas de contato numeradas (`screenshots_sheet.png`) e storyboards de vídeo com timestamps (`*_storyboard.png`), permitindo que agentes multimodais (Claude Code, Codex, Antigravity, Cursor, GitHub Copilot) inspecionem os criativos diretamente e produzam relatórios e briefings para o seu próprio app.

## Principais Recursos

- **Coleta Dupla Sem Chaves de API:**
  - **Google Play:** Título, descrição curta e completa (com HTML), categoria, nota, faixa de downloads, compras no app, anúncios, notas de atualização, avaliações com respostas do desenvolvedor, ícone 512px, feature graphic 1024x500, screenshots sem duplicatas e vídeo do YouTube.
  - **Apple App Store:** Combina a API iTunes Search/Lookup com parsing SSR (`#serialized-server-data`) de `apps.apple.com` para capturar subtítulo, texto promocional, lista de IAP, eventos no app, screenshots de iPhone/iPad, vídeos `.m3u8`/`.mp4` e avaliações RSS.
- **Download de Assets e Análise Visual:**
  - Baixa vídeos do YouTube (`yt-dlp`) e streams HLS da Apple (`ffmpeg`), extrai paletas de cores dominantes, resoluções e orientações via Pillow.
- **Pontuação ASO/SEO 2026:**
  - Verifica limites oficiais da Apple e Google Play, calcula notas 0-100 em 6 dimensões, extrai mapas de palavras-chave (unigramas/bigramas) e agrupa reclamações recorrentes das avaliações.
- **Relatórios e Painel Local (`dashboard.html`):**
  - Gera `metadata.json`, `metadata.md`, `report.md` por app, além de `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md` e um painel HTML local sem CDNs externos e sem `innerHTML`.
- **Linter Anti-AI-Slop com Bloqueio de Keywords (`lint-copy`):**
  - Checa textos de loja em inglês e turco contra travessões, clichês de IA e estruturas repetitivas, garantindo 100% de preservação das palavras-chave ASO bloqueadas.
- **Comparativo Próprio, Conformidade e Limpeza de Mídia (`--my-app`, `--official-only`, `purge-media`):**
  - Compara seu próprio app lado a lado com o mercado (`--my-app`), gera campo de 100 bytes da Apple sem duplicatas e mapa de cores livres para ícone, anonimiza autores de avaliações (`reviewer_XX`), respeita `robots.txt`, suporta `--official-only` e limpa mídias de terceiros com `purge-media` mantendo seus relatórios.

## Instalar como Plugin ou Agent Skills

```bash
# skills.sh / npx skills (Claude Code, Codex, Cursor, Antigravity, Copilot)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Instalação em um passo no Claude Code
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## Agentes de IA Compatíveis

| Ferramenta | Configuração / Skills | Status |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Nativo |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Nativo |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Nativo |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | Nativo |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Nativo |
| **Claude Desktop / Clientes MCP** | `python -m store_research.mcp_server` | Nativo |

## Instalação Rápida

Requisitos: **Python 3.11+** e **FFmpeg** no `PATH`.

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

## Uso pela CLI

```bash
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## Projetos Open Source Utilizados

Este projeto usa as seguintes bibliotecas e padrões abertos:

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (metadados e avaliações do Google Play)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) e [FFmpeg](https://ffmpeg.org/) (download de vídeos do YouTube e Apple HLS, frames de storyboard)
- [Pillow](https://python-pillow.org/) (validação de imagens, paletas de cor e folhas de contato)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) e [Requests](https://requests.readthedocs.io/) (parsing da página da Apple e HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (servidor MCP local)
- Padrões abertos [AGENTS.md](https://agents.md/) e [Agent Skills](https://agentskills.io/)

## Licença

[MIT](../../LICENSE)
