<div align="center">

# Store Research & ASO Toolkit

**Yapay zeka kodlama ajanları için lokal App Store ve Google Play rakip araştırması, görsel/video asset indirici, ASO inceleme motoru ve anti-AI-slop metin denetleyicisi.**

<p>
  <a href="../../README.md">English</a> ·
  <strong>Türkçe</strong> ·
  <a href="README.zh-CN.md">简体中文</a> ·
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
  <img src="../../assets/dashboard-preview.png" alt="Rakip ASO matrisi, anahtar kelime fırsat katmanları, ikon renk boşluğu ve yaratıcı kanıt indeksini gösteren yerel Store Research HTML dashboard önizlemesi" width="100%">
</p>
<p><sub>Her araştırma sonunda otomatik üretilen yerel ASO analiz stüdyosu (<code>dashboard.html</code>, üst sekmeli analitik düzen, sıfır CDN, katı CSP, açık ve koyu tema).</sub></p>

</div>

---

## Ne İşe Yarar?

Bir mobil oyun veya uygulamayı geliştirmek aylar sürer ama mağaza vitrini ve ASO çalışması genelde son akşam aceleye gelir. Ücretli ASO araçları yüksek abonelik bedeli ister, üstelik rakiplerin ekran görüntülerini ve önizleme videolarını indirip yan yana incelemeyi yine sana bırakır.

Bu araç sıfır API maliyetiyle tamamen kendi bilgisayarında çalışır. Bir kategori sorgusu veya rakip link listesi verdiğinde hem **Google Play Store** hem **Apple App Store** üzerinden tüm metinleri, ikonları, feature graphic'leri, telefon/tablet ekran görüntülerini ve önizleme videolarını indirir. Her oyun için numaralı ekran görüntüsü tablosu (`screenshots_sheet.png`) ve zaman damgalı video kareleri (`storyboard.png`) çıkarır. Böylece çok modlu AI ajanları (Claude Code, Antigravity, Codex, Cursor, Copilot) rakiplerin görsellerine bizzat bakıp rapor yazar ve kendi projen için mağaza metinleriyle asset brief'ini hazırlar.

## Özellikler

- **Çift Mağaza Veri Toplama (API Anahtarı Gerektirmez):**
  - **Google Play:** Başlık, kısa/uzun açıklama (HTML biçimi dahil), kategori, puan, indirme aralığı, IAP/reklam bilgisi, yenilik notları, geliştirici yanıtlı yorumlar, 512px ikon, 1024x500 feature graphic, tekilleştirilmiş ekran görüntüleri ve YouTube tanıtım videosu.
  - **Apple App Store:** iTunes Search/Lookup API ve `apps.apple.com` SSR (`#serialized-server-data`) ayrıştırıcısı birlikte çalışır. API'nin vermediği alt başlık (Subtitle), Promotional Text, IAP listesi, In-App Events, iPhone/iPad görselleri, `.m3u8`/`.mp4` önizleme videoları ve RSS yorumlarını çeker.
- **Asset İndirme ve Görsel Hazırlık:**
  - İkonları, feature graphic'leri, ekran görüntülerini, YouTube videolarını (`yt-dlp`) ve Apple HLS `.m3u8` önizleme videolarını (`ffmpeg`) indirir.
  - Pillow ile çözünürlük, yönelim (`portrait`/`landscape`), oran ve baskın renk paletini çıkarır.
  - Hızlı karşılaştırma için `screenshots_sheet.png` ve zaman damgalı `*_storyboard.png` üretir.
- **2026 Sistematik ASO ve SEO Zekası:**
  - Apple (30 kar. başlık, 30 kar. alt başlık, başlık/alt başlık tekrarı içermeyen 100 byte keywords) ve Google Play (30 kar. başlık, 80 kar. kısa açıklama, 4.000 kar. NLP açıklama, yasaklı kelime kontrolü) limitlerini denetler.
  - 6 boyutta 0-100 ASO skoru, marka katmanı (`Dominant`, `Established`, `Challenger`), Zorunlu (Must-Have) ve Fırsat (Opportunity Wedge) anahtar kelime katmanları, iOS/Google Play ayrımı, Blue-Ocean ikon renk boşluğu önerisi, rakip açıklama doğallık skoru (`lint-copy`) ve şikayet temaları çıkarır.
  - `--my-app <URL|ID>` parametresiyle kendi canlı uygulamanı pazar ortalaması ve kategori lideriyle başa baş kıyaslar.
- **Raporlar, Kanıt İndeksi ve Lokal Karşılaştırma Paneli:**
  - Uygulama başına `metadata.json`, `evidence.json` (`EV-*` kodları), `metadata.md`, `report.md`; kampanya geneli için `apps_index.csv`, `GENEL_RAPOR.md`, `UYGULAMA_OPTIMIZASYON_PLANI.md` ve harici CDN kullanmayan, CSP/XSS korumalı üst sekmeli açık/koyu `dashboard.html` oluşturur.
- **Doğal Dil ve Anahtar Kelime Kilidi (`lint-copy`):**
  - İngilizce ve Türkçe mağaza metinlerini uzun/orta tire, yapay zeka klişeleri, monoton cümle ritmi ve hitap tutarsızlığına karşı denetler. Kilitli ASO anahtar kelimelerinin %100 korunmasını zorunlu tutar.
- **Uyumluluk Modu ve Medya Temizliği (`--official-only`, `purge-media`):**
  - Katı kurumsal uyumluluk gerektiğinde yalnızca resmi Apple iTunes + RSS API'leriyle çalışır, yorum yazarlarını KVKK/GDPR uyumlu anonimleştirir (`reviewer_XX`), `robots.txt` kontrolü yapar ve `purge-media` ile 3. parti medyaları silip kendi raporlarını korur.

## Plugin veya Agent Skill Olarak Tek Komutta Kurulum

### 1. Evrensel Agent Skills (`skills.sh` / `npx skills`)
**Claude Code, Codex, Cursor, Antigravity, GitHub Copilot, Windsurf** ve diğer Agent Skills istemcilerinde çalışır:

```bash
# Her iki skill'i birlikte kur (store-research + natural-store-copy)
npx skills add https://github.com/koraybaysoy/appstore-playstore-research

# Veya tek bir skill kur
npx skills add https://github.com/koraybaysoy/appstore-playstore-research --skill store-research
npx skills add https://github.com/koraybaysoy/appstore-playstore-research --skill natural-store-copy
```

### 2. Claude Code Plugin (Tek Adımda Marketplace Kurulumu)
```text
/plugin install store-research --marketplace koraybaysoy/appstore-playstore-research
```

### 3. Claude Code Global MCP (Her Projeden Doğrudan Kullanım)
`setup.ps1` veya `setup.sh` kurulumunu 1 kez yaptıktan sonra lokal MCP sunucusunu global kaydedebilirsin:

```powershell
claude mcp add --scope user store-research -e PYTHONPATH="C:\yol\appstore-playstore-research\src" -- "C:\yol\appstore-playstore-research\.venv\Scripts\python.exe" -m store_research.mcp_server
```

### 4. Cursor ve Antigravity Plugin Desteği
- **Cursor:** `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, `.cursor/rules/store-research.mdc` ve `.mcp.json` hazırdır.
- **Antigravity:** Kök `plugin.json`, `mcp_config.json`, `.agents/skills/` ve `.agents/rules/` dahildir.

## Desteklenen AI Kodlama Araçları

| Araç | Yapılandırma / Skill Yolu | Durum |
| :--- | :--- | :--- |
| **OpenAI Codex CLI** | `AGENTS.md` + `.agents/skills/` | Hazır |
| **Antigravity** | `AGENTS.md` + `.agents/skills/` + `.agents/rules/` | Hazır |
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` + `.mcp.json` | Hazır |
| **Cursor** | `AGENTS.md` + `.cursor/rules/store-research.mdc` + `.mcp.json` | Hazır |
| **GitHub Copilot** | `AGENTS.md` + `.github/copilot-instructions.md` | Hazır |
| **Claude Desktop / MCP İstemcileri** | `python -m store_research.mcp_server` (stdio MCP) | Hazır |

## Gereksinimler

- **Python 3.11+**
- Sistem `PATH` içinde **FFmpeg** (Apple `.m3u8` videoları, YouTube birleştirme ve video storyboard kareleri için):
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`

## Hızlı Kurulum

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

## Komut Satırı (CLI) Kullanımı

```powershell
# 1. İndirme yapmadan her iki mağazada hızlı arama yap
.\.venv\Scripts\python.exe -m store_research.cli search "kelime oyunu" --stores both --country tr --lang tr --limit 8

# 2. Tam araştırma (metadata, ikon, feature graphic, ekran görüntüleri, videolar, raporlar, dashboard)
.\.venv\Scripts\python.exe -m store_research.cli research --query "kelime oyunu" --stores both --limit 5 --country tr --lang tr --name "kelime-oyunu-tr"

# 3. Kendi canlı uygulamanı rakiplerle başa baş kıyasla (--my-app)
.\.venv\Scripts\python.exe -m store_research.cli research --query "kelime oyunu" --my-app "https://apps.apple.com/tr/app/uygulaman/id1234567890" --stores both --limit 5 --country tr --lang tr --name "kelime-kiyaslama-tr"

# 4. Katı uyumluluk modu (yalnızca resmi Apple iTunes + RSS API)
.\.venv\Scripts\python.exe -m store_research.cli research --query "kelime oyunu" --official-only --limit 5 --country tr --lang tr --name "kelime-official-tr"

# 5. Yazdığın EN veya TR mağaza metnini doğal dil ve kilitli kelimeler açısından denetle
.\.venv\Scripts\python.exe -m store_research.cli lint-copy --lang tr --field gp_short_desc --keywords "çevrimdışı,bulmaca,blok" --text "Çevrimdışı 150 bölümde blok taşlarını birleştir, zekice bulmaca tahtasını aç"

# 6. İnceleme sonrası 3. parti rakip medyalarını sil, kendi raporlarını koru
.\.venv\Scripts\python.exe -m store_research.cli purge-media "research/<kampanya_klasoru>" --dry-run
.\.venv\Scripts\python.exe -m store_research.cli purge-media "research/<kampanya_klasoru>"

# 7. Asset indirmeden rapor ve dashboard'u yeniden üret
.\.venv\Scripts\python.exe -m store_research.cli rebuild "research/<kampanya_klasoru>"

# 8. Kayıtlı araştırmaları listele
.\.venv\Scripts\python.exe -m store_research.cli list
```

## AI Ajanlarıyla Kullanım (Hazır Prompt)

Depoyu **Claude Code**, **Codex**, **Antigravity**, **Cursor** veya **Copilot** içinde açıp şu şablonu verebilirsin:

```text
Önce .agents/skills/store-research/SKILL.md ve .agents/skills/natural-store-copy/SKILL.md dosyalarını oku.
Kendi hazır projem şu klasörde: "C:\Projeler\benim-oyunum". Önce projeme bakıp temel mekanikleri çıkar.
Sonra "<oyun/uygulama türü>" için Google Play ve App Store'da mağaza başı 5 rakip araştır (US/en ve gerekirse TR/tr).
İndirilen tüm ikonları, screenshots_sheet.png ve video storyboard görsellerini bizzat incele.
Her rakibin report.md dosyasını, GENEL_RAPOR.md sentezini ve UYGULAMA_OPTIMIZASYON_PLANI.md dosyasını benim projeme özel doldur.
Yazdığın tüm EN/TR mağaza metinlerini lint-copy ile kontrol et; PASS almadan teslim etme.
```

## MCP Sunucu Bağlantısı

Claude Code ve Cursor için kök dizinde `.mcp.json` hazırdır. **Claude Desktop** (`claude_desktop_config.json`) için yerel `.venv` Python yolunu tanımla:

```json
{
  "mcpServers": {
    "store-research": {
      "command": "c:/path/to/repo/.venv/Scripts/python.exe",
      "args": ["-m", "store_research.mcp_server"],
      "env": {
        "PYTHONPATH": "c:/path/to/repo/src"
      }
    }
  }
}
```

Sunulan MCP araçları: `search_stores`, `run_market_research`, `list_research_campaigns`, `rebuild_campaign_reports`, `purge_campaign_media_tool`, `lint_store_copy`.

## Kullanılan Açık Kaynak Projeler

Bu araç aşağıdaki açık kaynak kütüphaneler ve standartlar üzerine kuruludur:

- [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (Google Play metadata ve kullanıcı yorumları)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) ve [FFmpeg](https://ffmpeg.org/) (YouTube ve Apple HLS video indirme, storyboard kareleri)
- [Pillow](https://python-pillow.org/) (görsel doğrulama, renk paleti ve contact sheet üretimi)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) ve [Requests](https://requests.readthedocs.io/) (Apple web sayfası ayrıştırma ve HTTP)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk) (lokal MCP sunucusu)
- [AGENTS.md](https://agents.md/) ve [Agent Skills](https://agentskills.io/) açık standartları

## Güvenlik, Sorumlu Kullanım ve Lisans

- **SSRF ve DNS Koruması:** İndirme URL'leri yalnızca HTTPS, izinli Apple/Google/YouTube alan adları, yönlendirme adımı kontrolü ve genel DNS IP doğrulamasıyla sınırlandırılır.
- **Yol, Süreç ve Panel Güvenliği:** Dosya yolları path traversal kontrolünden geçer, `ffmpeg`/`ffprobe` her zaman `shell=False` ile çalışır ve `dashboard.html` katı CSP (`style-src 'self'`, sıfır CDN, sıfır `innerHTML`) uygular.
- **KVKK / GDPR Yorum Anonimleştirme:** Her iki mağazadan alınan yorum yazarları diske yazılmadan önce otomatik olarak `reviewer_01`, `reviewer_02` kimliklerine dönüştürülür.
- **Uyumluluk Modu (`--official-only`) ve `robots.txt`:** Kurumsal veya katı ToS ortamlarında `--official-only` bayrağıyla yalnızca resmi Apple iTunes API ve RSS akışı kullanılabilir; web isteklerinden önce `robots.txt` kontrol edilir.
- **Telif ve Medya Temizliği (`purge-media`):** İndirilen rakip ikonları, ekran görüntüleri ve videolar yalnızca geçici lokal inceleme içindir; asla kendi ürününde kullanma veya yeniden dağıtma. İnceleme bitince `purge-media` komutuyla 3. parti medyaları silip kendi raporlarını saklayabilirsin.
- **Lisans:** [MIT](../../LICENSE)
