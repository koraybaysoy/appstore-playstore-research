<div align="center">

# Store Research & ASO Toolkit

**AI 코딩 에이전트를 위한 로컬 App Store / Google Play 경쟁 앱 분석, 이미지·영상 에셋 다운로더, ASO 리포트 생성기 및 AI 상투어 검수 도구.**

<p>
  <a href="../../README.md">English</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <strong>한국어</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/License-MIT-22C55E" alt="MIT License">
  <img src="https://img.shields.io/badge/MCP-Ready-8B5CF6" alt="MCP Ready">
  <img src="https://img.shields.io/badge/Agents-Claude%20%7C%20Codex%20%7C%20Antigravity%20%7C%20Cursor%20%7C%20Copilot-0EA5E9" alt="Multi-Agent Compatible">
</p>

<br>

<p>
  <img src="../../assets/dashboard-preview.png" alt="경쟁작 ASO 매트릭스, 키워드 티어, 아이콘 색상 공백, 증거 원장을 보여주는 로컬 Store Research HTML 대시보드 미리보기" width="100%">
</p>
<p><sub>각 분석 완료 후 자동 생성되는 완전 로컬 ASO 분석 스튜디오(<code>dashboard.html</code>, 무CDN, 엄격한 CSP, 라이트/다크 모드 지원).</sub></p>

</div>

---

## 프로젝트 소개

모바일 앱이나 게임 개발에는 몇 달이 걸리지만 스토어 페이지 최적화(ASO)와 시각 에셋 분석은 출시 직전에 급하게 처리되는 경우가 많습니다. 이 도구는 별도의 유료 API 키 없이 로컬에서 실행되며, 장르 검색어 또는 경쟁 앱 URL을 입력하면 **Google Play Store**와 **Apple App Store**에서 메타데이터, 아이콘, 피처 그래픽, 스크린샷, 미리보기 영상을 모두 수집합니다.

또한 번호가 매겨진 스크린샷 시트(`screenshots_sheet.png`)와 타임스탬프가 포함된 영상 스토리보드(`*_storyboard.png`)를 자동 생성하여 Claude Code, Codex, Antigravity, Cursor, GitHub Copilot 같은 멀티모달 AI 에이전트가 경쟁사 크리에이티브를 직접 검토하고 내 앱에 맞는 스토어 문구와 제작 브리프를 작성할 수 있도록 돕습니다.

## 주요 기능

- **양대 스토어 수집 (API 키 불필요):**
  - **Google Play:** 제목, 간단한 설명, 전체 설명(HTML 포함), 카테고리, 평점, 다운로드 구간, 인앱 결제·광고 여부, 업데이트 내역, 개발자 답변 포함 리뷰, 512px 아이콘, 1024x500 피처 그래픽, 중복 제거된 스크린샷, YouTube 홍보 영상.
  - **Apple App Store:** iTunes Search/Lookup API와 `apps.apple.com` SSR (`#serialized-server-data`) 파싱을 결합해 부제목(Subtitle), 프로모션 텍스트, 인앱 결제 목록, 앱 내 이벤트, iPhone/iPad 스크린샷, `.m3u8`/`.mp4` 미리보기 영상, RSS 리뷰 수집.
- **에셋 다운로드 및 시각 전처리:**
  - `yt-dlp`로 YouTube 영상, `ffmpeg`로 Apple HLS `.m3u8` 영상을 저장하고 Pillow로 해상도, 화면 방향, 비율, 주요 색상 팔레트 추출.
- **2026 기준 ASO / SEO 스코어링:**
  - Apple(제목 30자, 부제목 30자, 키워드 100바이트)과 Google Play(제목 30자, 짧은 설명 80자, 전체 설명 4000자, 금지어 규칙) 기준으로 6개 영역 0-100 점수, N-gram 키워드 맵, 부정 리뷰 불만 테마 집계.
- **리포트 및 로컬 비교 대시보드 (`dashboard.html`):**
  - 앱별 `metadata.json`, `metadata.md`, `report.md` 및 캠페인 전체 `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md`, 외부 CDN과 `innerHTML` 없는 로컬 `dashboard.html` 생성.
- **AI 상투어 검사 및 키워드 잠금 검증 (`lint-copy`):**
  - 영어 및 터키어 스토어 문구에서 em 대시, AI 상투 표현, 단조로운 문장 리듬을 검출하고 잠금 지정한 ASO 키워드의 100% 보존 여부를 검증합니다.
- **자사 앱 비교, 공식 API 준수 모드 및 미디어 정리 (`--my-app`, `--official-only`, `purge-media`):**
  - 자사 앱을 시장 평균 및 카테고리 리더와 직접 비교(`--my-app`)하고, 중복 없는 Apple 100바이트 키워드와 아이콘 색상 공백을 추천합니다. 리뷰 작성자 자동 익명화(`reviewer_XX`), `robots.txt` 준수, 공식 API 전용 모드(`--official-only`), 리포트를 유지한 외부 미디어 삭제(`purge-media`)를 지원합니다.

## Plugin 또는 Agent Skills로 한 번에 설치

```bash
# skills.sh / npx skills (Claude Code, Codex, Cursor, Antigravity, Copilot)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Claude Code Plugin 원스텝 설치
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

## 지원 AI 코딩 에이전트

| 도구 | 설정 / 스킬 경로 | 지원 상태 |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | 기본 지원 |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | 기본 지원 |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | 기본 지원 |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | 기본 지원 |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | 기본 지원 |
| **Claude Desktop / MCP 클라이언트** | `python -m store_research.mcp_server` | 기본 지원 |

## 빠른 설치

필수 환경: **Python 3.11+** 및 시스템 `PATH`의 **FFmpeg**.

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

## CLI 사용 예시

```bash
./.venv/bin/python -m store_research.cli search "roguelike deckbuilder" --stores both --country us --lang en --limit 8
./.venv/bin/python -m store_research.cli research --query "roguelike deckbuilder" --stores both --limit 5 --country us --lang en --name "roguelike-us"
./.venv/bin/python -m store_research.cli lint-copy --lang en --field apple_subtitle --keywords "merge,puzzle,offline" --text "Offline Merge & Logic Puzzle"
```

## 사용한 오픈소스 프로젝트

이 프로젝트는 아래 오픈소스 라이브러리와 개방형 표준을 기반으로 합니다.

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (Google Play 메타데이터 및 리뷰 수집)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) 및 [FFmpeg](https://ffmpeg.org/) (YouTube·Apple HLS 영상 다운로드 및 스토리보드 프레임 추출)
- [Pillow](https://python-pillow.org/) (이미지 검증, 색상 팔레트 추출, 콘택트 시트 생성)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) 및 [Requests](https://requests.readthedocs.io/) (Apple 웹 페이지 파싱 및 HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (로컬 MCP 서버)
- [AGENTS.md](https://agents.md/) 및 [Agent Skills](https://agentskills.io/) 개방형 표준

## 라이선스

[MIT](../../LICENSE)
