<div align="center">

# Store Research & ASO Toolkit

**面向 AI 编程代理的本地 App Store 与 Google Play 竞品调研、素材/视频下载、ASO 审计报告生成以及去 AI 味文案校验工具包。**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <strong>简体中文</strong> ·
  <a href="README.es.md">Español</a> ·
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
  <img src="../../assets/dashboard-preview.png" alt="本地 Store Research 与 ASO HTML 仪表板预览，展示竞品 ASO 矩阵、关键词分层、图标色相空位与证据索引" width="100%">
</p>
<p><sub>每次调研完成后自动生成的独立本地 ASO 分析工作台（<code>dashboard.html</code>，零 CDN，严格 CSP，支持浅色与深色模式）。</sub></p>

</div>

---

## 项目简介

开发一款移动应用或游戏往往需要数月，而应用商店元数据与素材优化却经常被压缩在上线前一天。付费 ASO 平台费用较高，而且截图整理、预览视频下载和竞品文案对比仍然需要大量手动操作。

本项目完全在本地运行，无需任何付费 API 密钥。只需输入品类关键词或竞品链接，工具即可同时抓取 **Google Play Store** 与 **Apple App Store** 的完整元数据、应用图标、置顶大图 (Feature Graphic)、手机/平板截图以及预览视频，并自动生成带编号的截图拼图 (`screenshots_sheet.png`) 和带时间戳的视频分镜图 (`*_storyboard.png`)，让多模态 AI 代理直接审阅竞品视觉素材并输出你的专属商店优化方案。

## 核心功能

- **双商店数据抓取（零 API 费用）：**
  - **Google Play：** 标题、简短描述、完整描述（含 HTML）、分类、评分、下载量级、内购与广告标记、更新日志、带开发者回复的用户评论、512px 图标、1024x500 Feature Graphic、去重高清截图和 YouTube 宣传视频。
  - **Apple App Store：** 结合 iTunes Search/Lookup API 与 `apps.apple.com` 页面 SSR (`#serialized-server-data`) 解析，补全 API 缺失的副标题 (Subtitle)、推广文本、内购列表、应用内活动 (In-App Events)、iPhone/iPad 截图、`.m3u8`/`.mp4` 预览视频及 RSS 评论。
- **素材下载与视觉预处理：**
  - 通过 `yt-dlp` 下载 YouTube 宣传视频，通过 `ffmpeg` 下载 Apple HLS `.m3u8` 预览视频。
  - 使用 Pillow 提取分辨率、横竖屏方向、宽高比和主色调色板，并自动生成 `screenshots_sheet.png` 与视频分镜图。
- **2026 ASO / SEO 评分引擎：**
  - 按 Apple（30 字符标题、30 字符副标题、100 字节关键词）与 Google Play（30 字符标题、80 字符简述、4000 字符描述、敏感词规则）标准执行 6 维度 0-100 评分、词频 N-gram 统计与差评主题聚类。
- **报告与本地对比看板：**
  - 为每款应用生成 `metadata.json`、`metadata.md`、`report.md`，并汇总输出 `apps_index.csv`、`GENEL_RAPOR.md`、`UYGULAMA_OPTIMIZASYON_PLANI.md` 及无外部 CDN、带严格 CSP 的本地交互面板 `dashboard.html`。
- **去 AI 味与关键词锁定检查 (`lint-copy`)：**
  - 检测英文/土耳其语商店文案中的长破折号、AI 套话与重复句式，同时强制校验所有锁定的 ASO 关键词 100% 保留。
- **自有应用对标、合规模式与媒体清理 (`--my-app`, `--official-only`, `purge-media`)：**
  - 支持用 `--my-app` 将自有应用与市场均值及品类头部逐项对比，生成去重的 Apple 100 字节关键词与图标色相差异化建议；默认匿名化评论作者 (`reviewer_XX`)，遵守 `robots.txt`，支持 `--official-only` 官方 API 模式与保留报告的 `purge-media` 清理命令。

## 以 Plugin 或 Agent Skills 一键安装

```bash
# skills.sh / npx skills（支持 Claude Code、Codex、Cursor、Antigravity、Copilot）
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Claude Code Plugin 市场一键安装
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## 兼容的 AI 编程工具

| 工具 | 配置 / 技能路径 | 状态 |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | 原生支持 |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | 原生支持 |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | 原生支持 |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | 原生支持 |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | 原生支持 |
| **Claude Desktop / 任意 MCP 客户端** | `python -m store_research.mcp_server` | 原生支持 |

## 快速安装

环境要求：**Python 3.11+** 与系统 `PATH` 中的 **FFmpeg**。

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

## 常用命令

```bash
# 快速搜索预览
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8

# 完整竞品调研（元数据 + 图标 + 截图 + 视频 + 报告 + 看板）
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"

# 按指定商店链接或 ID 调研
./.venv/bin/python -m store_research.cli research --targets "com.supercell.clashroyale" "id1053012308" --name "clash-benchmark"

# 文案去 AI 味与锁定关键词校验
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## 致谢与依赖项目

本项目基于以下开源库与开放标准构建：

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper)（Google Play 元数据与评论）
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) 与 [FFmpeg](https://ffmpeg.org/)（YouTube 及 Apple HLS 视频下载与分镜帧提取）
- [Pillow](https://python-pillow.org/)（图像校验、主色提取与拼图生成）
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) 与 [Requests](https://requests.readthedocs.io/)（Apple 页面解析与 HTTP 请求）
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk)（本地 MCP 服务）
- [AGENTS.md](https://agents.md/) 与 [Agent Skills](https://agentskills.io/) 开放标准

## 许可证

[MIT](../../LICENSE)
