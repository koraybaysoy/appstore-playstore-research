<div align="center">

# Store Research & ASO Toolkit

**AI コーディングエージェント向けのローカル App Store / Google Play 競合調査、画像・動画アセット収集、ASO 分析レポート生成、AI テンプレ表現チェッカー。**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <strong>日本語</strong> ·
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
  <img src="../../assets/dashboard-preview.png" alt="競合ASOマトリクス、キーワード階層、アイコン色相ギャップ、エビデンス台帳を表示するローカルStore Research HTMLダッシュボードのプレビュー" width="100%">
</p>
<p><sub>各調査の完了時に自動生成される完全ローカルASO分析スタジオ（<code>dashboard.html</code>、CDN不要、厳格なCSP、ライト/ダークモード対応）。</sub></p>

</div>

---

## 概要

モバイルアプリやゲームの開発には何ヶ月もかかりますが、ストアページ最適化（ASO）やクリエイティブ比較は後回しになりがちです。本ツールは API 課金なしでローカル実行でき、ジャンル検索または競合 URL の一覧から **Google Play Store** と **Apple App Store** のメタデータ、アイコン、フィーチャーグラフィック、スクリーンショット、プレビュー動画を一括取得します。

さらに番号付きのスクリーンショット一覧画像 (`screenshots_sheet.png`) とタイムスタンプ付き動画ストーリーボード (`*_storyboard.png`) を自動生成するため、Claude Code・Codex・Antigravity・Cursor・GitHub Copilot などのマルチモーダル AI エージェントが競合のビジュアルを直接確認し、自社アプリ向けのストア文面や制作ブリーフを作成できます。

## 主な機能

- **両ストア対応（API キー不要）：**
  - **Google Play:** タイトル、簡単な説明、詳細説明（HTML 含む）、カテゴリ、評価、インストール数帯、アプリ内課金・広告フラグ、更新履歴、開発者返信付きレビュー、512px アイコン、1024x500 フィーチャーグラフィック、重複除外済みスクリーンショット、YouTube 紹介動画。
  - **Apple App Store:** iTunes Search/Lookup API と `apps.apple.com` の SSR (`#serialized-server-data`) 解析を組み合わせ、API 単体では取れないサブタイトル、プロモーションテキスト、アプリ内課金一覧、App 内イベント、iPhone/iPad スクリーンショット、`.m3u8`/`.mp4` プレビュー動画、RSS レビューを取得。
- **アセット保存と画像・動画解析：**
  - `yt-dlp` で YouTube 動画、`ffmpeg` で Apple HLS `.m3u8` 動画を保存し、Pillow で解像度・縦横比・主要カラーパレットを抽出。
- **2026 年基準 ASO / SEO スコアリング：**
  - Apple（30 文字タイトル、30 文字サブタイトル、100 バイトキーワード）および Google Play（30 文字タイトル、80 文字短文、4000 文字説明、禁止表現チェック）の基準で 6 項目 0-100 スコア、頻出 N-gram、低評価レビューの不満テーマを集計。
- **レポートとローカル比較ダッシュボード (`dashboard.html`)：**
  - アプリ別の `metadata.json`、`metadata.md`、`report.md` に加え、`apps_index.csv`、`GENEL_RAPOR.md`、`UYGULAMA_OPTIMIZASYON_PLANI.md`、外部 CDN 不使用・厳格 CSP の `dashboard.html` を生成。
- **AI 臭チェックとキーワード固定検証 (`lint-copy`)：**
  - 英語・トルコ語のストア文面から em ダッシュや AI 定型表現を検出し、指定した ASO キーワードの 100% 保持を検証。
- **自社比較・公式準拠モード・メディア一括削除 (`--my-app`, `--official-only`, `purge-media`)：**
  - 自社アプリを市場平均・トップ競合と直接比較 (`--my-app`) し、重複除外済みの Apple 100 バイトキーワードとアイコン色相の空白領域を提示。レビュー投稿者を自動匿名化 (`reviewer_XX`) し、`robots.txt` を遵守、公式 API 限定モード (`--official-only`) とレポートを残すメディア削除 (`purge-media`) を備えています。

## Plugin / Agent Skills としてワンコマンド導入

```bash
# skills.sh / npx skills (Claude Code, Codex, Cursor, Antigravity, Copilot)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Claude Code Plugin ワンステップ導入
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## 対応 AI コーディングエージェント

| ツール | 設定・スキルパス | 対応 |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | 標準対応 |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | 標準対応 |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | 標準対応 |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | 標準対応 |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | 標準対応 |
| **Claude Desktop / MCP クライアント** | `python -m store_research.mcp_server` | 標準対応 |

## セットアップ

必要環境：**Python 3.11+** および `PATH` 上の **FFmpeg**。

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

## CLI 実行例

```bash
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## 使用しているオープンソースプロジェクト

本プロジェクトは以下のオープンソースライブラリと標準仕様を活用しています。

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper)（Google Play メタデータ・レビュー取得）
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) / [FFmpeg](https://ffmpeg.org/)（YouTube・Apple HLS 動画保存とストーリーボード抽出）
- [Pillow](https://python-pillow.org/)（画像検証・カラーパレット抽出・コンタクトシート生成）
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) / [Requests](https://requests.readthedocs.io/)（Apple Web ページ解析・HTTP）
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk)（ローカル MCP サーバー）
- [AGENTS.md](https://agents.md/) / [Agent Skills](https://agentskills.io/) オープン標準

## ライセンス

[MIT](../../LICENSE)
