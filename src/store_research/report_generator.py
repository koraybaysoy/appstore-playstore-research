"""Markdown, JSON, and CSV report generator for per-app audits, master market synthesis, and ASO production plan."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .models import AppRecord, ResearchRun
from .utils import format_bytes, safe_join


def _store_label(store: str) -> str:
    return "Apple App Store" if store == "apple_app_store" else "Google Play Store"


def _md_escape(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\r\n", " ").replace("\n", " ").strip()


def write_app_outputs(record: AppRecord, app_dir: Path) -> dict[str, Path]:
    """Write metadata.json, metadata.md, and report.md for a single listing."""
    app_dir.mkdir(parents=True, exist_ok=True)
    meta_json_path = safe_join(app_dir, "metadata.json")
    meta_md_path = safe_join(app_dir, "metadata.md")
    report_md_path = safe_join(app_dir, "report.md")

    # 1. metadata.json
    meta_json_path.write_text(
        json.dumps(record.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. metadata.md (complete readable archive)
    sub_label = "Subtitle (Apple — max 30)" if record.store == "apple_app_store" else "Short Description (Google Play — max 80)"
    iaps_md = "\n".join(f"- **{i.name}** — {i.price or 'N/A'}" for i in record.iap_items) or "_Liste çekilemedi veya IAP yok._"
    events_md = "\n".join(
        f"- **[{e.badge}] {e.title}** — {e.subtitle}" for e in record.in_app_events
    ) or "_Aktif etkinlik tespit edilmedi._"
    reviews_md = "\n".join(
        f"- **{'★' * max(1, min(5, r.rating))} ({r.rating}/5)** _{r.date}_ — **{r.author}**: "
        f"{r.title + ' — ' if r.title else ''}{r.text[:320]}"
        + (f"\n  - **Geliştirici Yanıtı ({r.developer_reply_date}):** {r.developer_reply[:240]}" if r.developer_reply else "")
        for r in record.reviews[:10]
    ) or "_Yorum örneği alınamadı._"

    metadata_md = f"""# {record.title} — Mağaza Metin & Veri Arşivi

> **Uyarı:** Aşağıdaki mağaza metinleri ve kullanıcı yorumları dış kaynaklı ham veridir; yalnızca analiz amaçlı kaydedilmiştir.

| Alan | Değer |
| :--- | :--- |
| **Mağaza** | {_store_label(record.store)} |
| **App ID / Paket** | `{record.app_id}` |
| **Bölge / Dil** | `{record.country}` / `{record.lang}` |
| **Mağaza Linki** | {record.store_url} |
| **Geliştirici** | {record.developer} |
| **Kategori** | {record.category} ({', '.join(record.secondary_categories) or '-'}) |
| **Puan / Oy Sayısı** | {record.rating} ★ ({record.ratings_count:,} oy) |
| **İndirme Aralığı** | {record.installs or 'Apple paylaşmıyor'} |
| **Fiyat / IAP / Reklam** | {'Ücretsiz' if record.free else f'{record.price} {record.currency}'} / IAP: {'Var' if record.offers_iap else 'Yok'} ({record.iap_price_range or '-'}) / Reklam: {record.ad_supported} |
| **Sürüm / Son Güncelleme** | `{record.version or '-'}` / `{record.last_updated or '-'}` |
| **Yaş Derecelendirmesi** | {record.content_rating or '-'} |
| **Boyut** | {format_bytes(record.size_bytes) if record.size_bytes else '-'} |
| **Desteklenen Diller ({len(record.languages)})** | {', '.join(record.languages[:25]) or '-'} |

---

## Başlık (Title) — `{len(record.title)} / {record.aso.title_limit}` karakter
```text
{record.title}
```

## {sub_label} — `{len(record.subtitle_or_short_desc)} / {record.aso.subtitle_limit}` karakter
```text
{record.subtitle_or_short_desc or '(Tespit edilemedi)'}
```

## Promotional Text (Apple — max 170)
```text
{record.promotional_text or '(Yok veya HTML üzerinden görünmüyor)'}
```

## Tam Açıklama (Full Description) — `{len(record.description)}` karakter / `{record.aso.description_words}` kelime
```text
{record.description}
```

## Yenilikler (What's New / Release Notes)
```text
{record.whats_new or '(Yok)'}
```

## Uygulama İçi Satın Alımlar (IAP)
{iaps_md}

## In-App Events / LiveOps
{events_md}

## Örnek Kullanıcı Yorumları (Son {min(10, len(record.reviews))} Yorum)
{reviews_md}
"""
    meta_md_path.write_text(metadata_md, encoding="utf-8")

    # 3. report.md (Deep Per-App ASO & Market Asset Audit Report)
    aso = record.aso
    dims = aso.dimension_scores
    icon = record.assets.icon
    fg = record.assets.feature_graphic
    phone_shots = record.assets.screenshots_phone
    tablet_shots = record.assets.screenshots_tablet
    videos = record.assets.videos

    shot_rows = "\n".join(
        f"| #{i} | `{s.local_path or '-'}` | {s.width}x{s.height} | {s.aspect_ratio or '-'} ({s.orientation or '-'}) | "
        f"{format_bytes(s.file_size_bytes)} | {', '.join(s.dominant_colors[:3]) or '-'} |"
        for i, s in enumerate(phone_shots, start=1)
    ) or "| - | Ekran görüntüsü indirilemedi | - | - | - | - |"

    video_rows = "\n".join(
        f"| #{i} | `{v.local_path or '-'}` | {v.platform_hint} | {v.width}x{v.height} | "
        f"{v.duration_sec}s | {v.fps} fps | `{v.storyboard_path or '-'}` | {'OK' if v.downloaded else v.error} |"
        for i, v in enumerate(videos, start=1)
    ) or "| - | Önizleme videosu bulunmuyor | - | - | - | - | - | - |"

    uni_rows = "\n".join(
        f"| `{k['term']}` | {k['count']} | %{k['density_pct']} |"
        for k in aso.top_unigrams[:12]
    ) or "| - | 0 | %0 |"

    bi_rows = "\n".join(
        f"| `{k['term']}` | {k['count']} | %{k['density_pct']} |"
        for k in aso.top_bigrams[:8]
    ) or "| - | 0 | %0 |"

    strengths_md = "\n".join(f"- ✅ {s}" for s in aso.strengths) or "- _Belirgin otomatik güçlü yön saptanmadı._"
    flags_md = "\n".join(f"- ⚠️ {f}" for f in aso.automated_flags) or "- ✅ Kritik otomatik ASO uyarısı bulunmadı."
    complaints_md = "\n".join(f"- 🔻 {c}" for c in aso.negative_review_themes) or "- _Örnek olumsuz yorumlarda baskın şikayet teması görülmedi._"

    sheet_preview = (
        f"![Vitrin Contact Sheet]({record.assets.screenshots_sheet_path})"
        if record.assets.screenshots_sheet_path
        else "_Contact sheet oluşturulamadı._"
    )
    icon_preview = (
        f"![App Icon]({icon.local_path})"
        if icon and icon.downloaded and icon.local_path
        else "_İkon indirilemedi._"
    )
    fg_preview = (
        f"![Feature Graphic]({fg.local_path})"
        if fg and fg.downloaded and fg.local_path
        else "_Feature Graphic yok (Apple mağazasında kullanılmaz veya Google Play'de eksik)._"
    )
    sb_previews = "\n\n".join(
        f"![Video {i} Storyboard]({v.storyboard_path})"
        for i, v in enumerate(videos, start=1)
        if v.storyboard_path
    ) or "_Video storyboard bulunmuyor._"

    report_md = f"""# {record.title} — ASO & Market Asset İnceleme Raporu

- **Mağaza:** {_store_label(record.store)} (`{record.country.upper()}` / `{record.lang}`)
- **ID:** `{record.app_id}` | **Geliştirici:** {record.developer} | **Kategori:** {record.category}
- **Marka Olgunluk Katmanı (Brand Tier):** `{aso.brand_tier}`
- **Otomatik Baz ASO Skoru:** **{aso.total_score} / 100 (Not: {aso.grade})**
- **Mağaza Linki:** {record.store_url}

---

## 1. ASO Skor Kartı (6 Boyut)

| Boyut | Ağırlık | Skor (/10) | Durum Özeti |
| :--- | :---: | :---: | :--- |
| 1. Başlık & Alt Başlık / Kısa Açıklama | %20 | **{dims.get('title_subtitle', 0)}** | Başlık: `{aso.title_chars}/{aso.title_limit}`, Alt/Kısa: `{aso.subtitle_chars}/{aso.subtitle_limit}` |
| 2. Açıklama & SEO Stratejisi | %15 | **{dims.get('description', 0)}** | `{aso.description_chars}` kar., `{aso.description_words}` kelime, Anahtar yoğunluğu: `%{aso.title_keywords_in_desc_density}` |
| 3. Görsel Asset'ler & Video | %25 | **{dims.get('visual_assets', 0)}** | Telefon SS: `{len(phone_shots)}`, Tablet SS: `{len(tablet_shots)}`, Video: `{len(videos)}` |
| 4. Puanlar & Yorum Yönetimi | %20 | **{dims.get('ratings_reviews', 0)}** | `{record.rating} ★` (`{record.ratings_count:,}` oy), Yanıt oranı: `%{aso.developer_reply_rate}` |
| 5. Metadata & Güncellik | %10 | **{dims.get('metadata_freshness', 0)}** | Son güncelleme: `{record.last_updated or '-'}` (`{aso.days_since_update if aso.days_since_update is not None else '?'}` gün önce) |
| 6. Dönüşüm Sinyalleri (CRO) | %10 | **{dims.get('conversion_signals', 0)}** | Fiyat: `{'Ücretsiz' if record.free else record.price}`, İndirme: `{record.installs or '-'}`, IAP: `{'Var' if record.offers_iap else 'Yok'}` |
| **TOPLAM (Ağırlıklı)** | **%100** | **{aso.total_score}/100 ({aso.grade})** | **Tier:** {aso.brand_tier} |

### Güçlü Yönler
{strengths_md}

### Tespit Edilen Eksikler / Fırsatlar
{flags_md}

---

## 2. SEO & Metin Analizi (Nelere Dikkat Edilmiş?)

- **Başlık (`{aso.title_chars}/{aso.title_limit}`):** `{record.title}`
- **Alt Başlık / Kısa Açıklama (`{aso.subtitle_chars}/{aso.subtitle_limit}`):** `{record.subtitle_or_short_desc or '-'}`
- **Başlık ↔ Alt Başlık Tekrar Eden Kelimeler:** `{', '.join(aso.title_subtitle_overlap) or 'Yok (İyi)'}`
- **Google Play HTML Biçimlendirme:** `{'Kullanılıyor' if aso.uses_html_formatting else 'Kullanılmıyor / Uygulanamaz'}`
- **CTA (Harekete Geçirici Çağrı):** `{'Var' if aso.has_cta else 'Yok'}` | **Sosyal Kanıt:** `{'Var' if aso.has_social_proof else 'Yok'}`

### İlk 3 Satır (Katlama Üstü / Above-the-Fold Kancası)
> {aso.first_3_lines.replace(chr(10), chr(10) + '> ') or '(Yok)'}

### En Sık Kullanılan Tekil Anahtar Kelimeler (Unigrams)
| Anahtar Kelime | Tekrar | Yoğunluk |
| :--- | :---: | :---: |
{uni_rows}

### En Sık Kullanılan İkili İfadeler (Bigrams / Uzun Kuyruk)
| İfade | Tekrar | Yoğunluk |
| :--- | :---: | :---: |
{bi_rows}

---

## 3. Market Asset Envanteri (İkon, Feature Graphic, Vitrin Görselleri, Video)

### İkon & Logo Analizi
- **Dosya:** `{icon.local_path if icon and icon.downloaded else '-'}`
- **Çözünürlük / Format:** `{f'{icon.width}x{icon.height} ({icon.image_format})' if icon and icon.downloaded else '-'}`
- **Baskın Renk Paleti:** `{', '.join(icon.dominant_colors) if icon and icon.dominant_colors else '-'}`

{icon_preview}

### Feature Graphic (Google Play Vitrin Banner'ı)
- **Dosya:** `{fg.local_path if fg and fg.downloaded else '-'}`
- **Çözünürlük / Renkler:** `{f'{fg.width}x{fg.height} — ' + ', '.join(fg.dominant_colors) if fg and fg.downloaded else '-'}`

{fg_preview}

### Vitrin Ekran Görüntüleri ({len(phone_shots)} Telefon / {len(tablet_shots)} Tablet)
| Sıra | Dosya | Çözünürlük | Oran & Yön | Boyut | Baskın Renkler |
| :---: | :--- | :---: | :---: | :---: | :--- |
{shot_rows}

{sheet_preview}

### Mağaza Önizleme / Tanıtım Videoları ({len(videos)} adet)
| Sıra | Dosya | Kaynak | Çözünürlük | Süre | FPS | Storyboard | Durum |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
{video_rows}

{sb_previews}

---

## 4. Kullanıcı Yorumları & Şikayet Temaları (Fırsat Alanları)
{complaints_md}

---

## 5. Derin Görsel & Yaratıcı İnceleme (Multimodal / Uzman Değerlendirme)
<!-- AGENT_VISUAL_AUDIT_START -->
> **Not:** Bu bölüm, indirilen `assets/icon/`, `assets/feature_graphic/`, `assets/screenshots_sheet.png` ve `assets/video_frames/*_storyboard.png` görselleri bizzat incelenerek doldurulur / güncellenir.

- **İkon Kompozisyonu:** _İkon, karakter/sembol odağı, kontrast ve küçük boyutta okunabilirlik açısından incelenecek._
- **İlk 3 Ekran Görüntüsü Dönüşüm Hunisi:** _İlk 3 görselde verilen temel değer önerisi, başlık (caption) tipografisi ve Apple caption indeksleme uyumu incelenecek._
- **Görsel Hikaye Akışı (1 → N):** _Oynanış/arayüz oranı, cihaz çerçevesi kullanımı, panoramik geçişler ve renk bütünlüğü incelenecek._
- **Video İlk 3 Saniye Kancası & Sessiz İzlenebilirlik:** _Storyboard karelerinden video kurgusu, metin kullanımı ve oynanış gösterim hızı incelenecek._
- **Kendi Uygulamamız İçin Çıkarımlar:** _Bu rakipten alınacak güçlü pratikler ve açıkta bıraktığı fırsatlar listelenecek._
<!-- AGENT_VISUAL_AUDIT_END -->
"""
    report_md_path.write_text(report_md, encoding="utf-8")
    return {
        "metadata_json": meta_json_path,
        "metadata_md": meta_md_path,
        "report_md": report_md_path,
    }


def write_run_outputs(run: ResearchRun, run_dir: Path) -> dict[str, Path]:
    """Write apps_index.json, apps_index.csv, GENEL_RAPOR.md, and UYGULAMA_OPTIMIZASYON_PLANI.md."""
    run_dir.mkdir(parents=True, exist_ok=True)
    config_path = safe_join(run_dir, "run_config.json")
    index_json_path = safe_join(run_dir, "apps_index.json")
    index_csv_path = safe_join(run_dir, "apps_index.csv")
    master_md_path = safe_join(run_dir, "GENEL_RAPOR.md")
    playbook_md_path = safe_join(run_dir, "UYGULAMA_OPTIMIZASYON_PLANI.md")

    config_path.write_text(
        json.dumps(
            {
                "run_id": run.run_id,
                "campaign_name": run.campaign_name,
                "query": run.query,
                "stores": run.stores,
                "country": run.country,
                "lang": run.lang,
                "created_at": run.created_at,
                "app_count": len(run.apps),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    index_json_path.write_text(
        json.dumps(run.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Excel-friendly UTF-8-SIG CSV
    csv_fields = [
        "store", "app_id", "folder_name", "title", "subtitle_or_short_desc",
        "developer", "category", "rating", "ratings_count", "installs",
        "free", "price", "offers_iap", "iap_price_range", "last_updated",
        "days_since_update", "phone_screenshots", "tablet_screenshots",
        "videos_downloaded", "has_feature_graphic", "brand_tier",
        "aso_score", "aso_grade", "title_chars", "subtitle_chars",
        "description_chars", "kw_density_pct", "store_url",
    ]
    with index_csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields)
        writer.writeheader()
        for a in run.apps:
            writer.writerow({
                "store": a.store,
                "app_id": a.app_id,
                "folder_name": a.folder_name,
                "title": a.title,
                "subtitle_or_short_desc": a.subtitle_or_short_desc,
                "developer": a.developer,
                "category": a.category,
                "rating": a.rating,
                "ratings_count": a.ratings_count,
                "installs": a.installs,
                "free": a.free,
                "price": a.price,
                "offers_iap": a.offers_iap,
                "iap_price_range": a.iap_price_range,
                "last_updated": a.last_updated,
                "days_since_update": a.aso.days_since_update,
                "phone_screenshots": len(a.assets.screenshots_phone),
                "tablet_screenshots": len(a.assets.screenshots_tablet),
                "videos_downloaded": sum(1 for v in a.assets.videos if v.downloaded),
                "has_feature_graphic": bool(a.assets.feature_graphic and a.assets.feature_graphic.downloaded),
                "brand_tier": a.aso.brand_tier,
                "aso_score": a.aso.total_score,
                "aso_grade": a.aso.grade,
                "title_chars": a.aso.title_chars,
                "subtitle_chars": a.aso.subtitle_chars,
                "description_chars": a.aso.description_chars,
                "kw_density_pct": a.aso.title_keywords_in_desc_density,
                "store_url": a.store_url,
            })

    # Master Synthesis Report (GENEL_RAPOR.md)
    ca = run.cross_analysis
    ranked = sorted(run.apps, key=lambda x: x.aso.total_score, reverse=True)
    comp_rows = "\n".join(
        f"| {idx} | {_store_label(a.store)} | [{_md_escape(a.title)}](apps/{a.folder_name}/report.md) | "
        f"`{a.aso.brand_tier}` | **{a.aso.total_score}** ({a.aso.grade}) | {a.rating} ★ ({a.ratings_count:,}) | "
        f"{len(a.assets.screenshots_phone)} SS | {sum(1 for v in a.assets.videos if v.downloaded)}/{len(a.video_urls)} Video | "
        f"{a.aso.title_chars}/{a.aso.title_limit} | {a.aso.subtitle_chars}/{a.aso.subtitle_limit} |"
        for idx, a in enumerate(ranked, start=1)
    ) or "| - | - | - | - | - | - | - | - | - | - |"

    title_kw_rows = "\n".join(
        f"| `{k['term']}` | {k['app_count']} / {ca.get('total_apps', 0)} |"
        for k in (ca.get("top_title_keywords") or [])[:15]
    ) or "| - | 0 |"

    desc_kw_rows = "\n".join(
        f"| `{k['term']}` | {k['app_count']} / {ca.get('total_apps', 0)} |"
        for k in (ca.get("top_description_keywords") or [])[:15]
    ) or "| - | 0 |"

    bi_kw_rows = "\n".join(
        f"| `{k['term']}` | {k['app_count']} / {ca.get('total_apps', 0)} |"
        for k in (ca.get("top_description_bigrams") or [])[:12]
    ) or "| - | 0 |"

    icon_palette = ", ".join(
        f"`{c['hex']}` ({c['count']})" for c in (ca.get("top_icon_colors") or [])
    ) or "-"
    ss_palette = ", ".join(
        f"`{c['hex']}` ({c['count']})" for c in (ca.get("top_screenshot_colors") or [])
    ) or "-"
    complaints = "\n".join(
        f"- **{c['theme']}** ({c['app_count']} rakipte görüldü)"
        for c in (ca.get("top_user_complaints") or [])
    ) or "- _Belirgin ortak şikayet teması yok._"

    orient_str = ", ".join(
        f"{k}: {v}" for k, v in (ca.get("screenshot_orientations") or {}).items()
    ) or "-"

    monet = ca.get("monetization_summary") or {}

    general_md = f"""# Genel Pazar, ASO & Market Asset Analiz Raporu — {run.campaign_name}

- **Arama / Konu:** `{run.query}`
- **Mağazalar:** {', '.join(_store_label(s) for s in run.stores)}
- **Bölge / Dil:** `{run.country.upper()}` / `{run.lang}`
- **Tarih:** `{run.created_at}`
- **İncelenen Toplam Uygulama/Oyun:** **{ca.get('total_apps', 0)}** (Google Play: {ca.get('google_play_count', 0)}, Apple App Store: {ca.get('apple_app_store_count', 0)})
- **Görsel Karşılaştırma Paneli:** [`dashboard.html`](dashboard.html) | **Tablo Verisi:** [`apps_index.csv`](apps_index.csv)

---

## 1. Kategori Özeti & Benchmark Metrikleri

| Metrik | Pazar Ortalaması / Değeri |
| :--- | :--- |
| **Ortalama ASO Skoru** | **{ca.get('avg_aso_score', 0)} / 100** |
| **Ortalama Mağaza Puanı** | **{ca.get('avg_rating', 0)} ★** |
| **Ortalama Vitrin Ekran Görüntüsü** | **{ca.get('avg_screenshot_count', 0)} adet** |
| **Önizleme Videosu Kullanım Oranı** | **%{ca.get('video_adoption_pct', 0)}** ({ca.get('video_adoption_count', 0)}/{ca.get('total_apps', 0)} uygulama) |
| **Google Play Feature Graphic Oranı** | **%{ca.get('gp_feature_graphic_pct', 0)}** |
| **Ekran Görüntüsü Yön Dağılımı** | {orient_str} |
| **Ortalama Başlık Uzunluğu** | `{ca.get('avg_title_chars', 0)} / 30` karakter |
| **Google Play Ort. Kısa Açıklama** | `{ca.get('gp_avg_short_desc_chars', 0)} / 80` karakter |
| **Apple App Store Ort. Subtitle** | `{ca.get('ios_avg_subtitle_chars', 0)} / 30` karakter |
| **Ort. Son Güncelleme Yaşı** | `{ca.get('avg_days_since_update', '-')} gün` |
| **Gelir Modeli Dağılımı** | Ücretsiz: {monet.get('free_count', 0)}, Ücretli: {monet.get('paid_count', 0)}, IAP: {monet.get('iap_count', 0)}, Reklamlı: {monet.get('ads_count', 0)} |

---

## 2. Rakip Karşılaştırma Matrisi (ASO Skoruna Göre Sıralı)

| # | Mağaza | Uygulama / Rapor Linki | Tier | ASO Skoru | Puan (Oy) | Görseller | Video | Başlık | Alt/Kısa |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
{comp_rows}

---

## 3. SEO & Anahtar Kelime Haritası

### A) Başlık ve Alt Başlıklarda En Çok Hedeflenen Kelimeler (En Yüksek İndeks Ağırlığı)
| Anahtar Kelime | Kullanan Rakip Sayısı |
| :--- | :---: |
{title_kw_rows}

### B) Açıklamalarda Öne Çıkan Tekil Anahtar Kelimeler (Google Play NLP & Semantik Havuz)
| Anahtar Kelime | Kullanan Rakip Sayısı |
| :--- | :---: |
{desc_kw_rows}

### C) İkili İfade Kalıpları (Long-Tail Bigrams)
| İfade | Kullanan Rakip Sayısı |
| :--- | :---: |
{bi_kw_rows}

---

## 4. Görsel & Yaratıcı Pazar Trendleri (Asset Benchmark)

- **İkonlarda En Baskın Renkler:** {icon_palette}
  - *Strateji Notu:* Rakiplerin yoğunlaştığı renklerin zıttı veya yüksek kontrastlı tamamlayıcı tonu seçmek arama sonuçlarında tıklama oranını (CTR) belirgin şekilde artırır.
- **Vitrin Görsellerinde En Baskın Renkler:** {ss_palette}
- **Yönelim Trendi:** {orient_str}

---

## 5. Kullanıcı Şikayetleri & Farklılaşma Fırsatları (Review Mining)
{complaints}

---

## 6. Uzman Sentezi & Pazar Konumlandırma Özeti
<!-- AGENT_MASTER_SYNTHESIS_START -->
> **Not:** Her oyunun görsel asset'leri (`assets/screenshots_sheet.png`, ikonlar, video storyboard'ları) incelendikten sonra pazarın görsel dili, kazanan ekran görüntüsü şablonları ve net farklılaşma stratejisi bu bölüme işlenir.
<!-- AGENT_MASTER_SYNTHESIS_END -->
"""
    master_md_path.write_text(general_md, encoding="utf-8")

    # Actionable Playbook for User's Own App (UYGULAMA_OPTIMIZASYON_PLANI.md)
    top_kw_seed = [k["term"] for k in (ca.get("top_title_keywords") or [])[:12]]
    top_desc_seed = [k["term"] for k in (ca.get("top_description_keywords") or [])[:15]]
    # Build a ready-to-edit 100-byte Apple keyword seed string (comma-separated, no spaces)
    apple_kw_parts: list[str] = []
    byte_len = 0
    for term in dict.fromkeys(top_kw_seed + top_desc_seed):
        candidate = ("," if apple_kw_parts else "") + term
        if byte_len + len(candidate.encode("utf-8")) <= 100:
            apple_kw_parts.append(term)
            byte_len += len(candidate.encode("utf-8"))
    apple_kw_seed_str = ",".join(apple_kw_parts)

    playbook_md = f"""# Kendi Uygulaman İçin Play Store & App Store Optimizasyon + Asset Üretim Planı

> Bu plan `{run.campaign_name}` araştırmasındaki **{ca.get('total_apps', 0)}** rakibin metin, SEO ve görsel/video verilerinden otomatik üretilmiştir. Uygulamanın adı, temel mekaniği ve fark yaratan özelliği eklendikten sonra doğrudan mağaza yayınına hazırdır.

---

## 1. Apple App Store Metadata Taslağı (2026 Kurallarına Tam Uyumlu)

| Alan | Limit | Strateji & Kural | Önerilen Başlangıç Taslağı / Havuz |
| :--- | :---: | :--- | :--- |
| **App Name (Title)** | `30 karakter` | `[Marka Adı]: [Ana Keyword]` veya `[Marka] - [2 Güçlü Keyword]` | _Örn:_ `<Marka>: {' '.join(top_kw_seed[:2]).title()}` |
| **Subtitle** | `30 karakter` | Başlıktaki kelimeleri **ASLA tekrarlama**. Fayda + 2. derece keyword ekle. | _Örn:_ `{' '.join(top_kw_seed[2:5]).title()}` |
| **Keywords Field (Gizli)** | `100 byte` | Virgülle ayır, boşluk koyma, tekil yaz, başlık/alt başlıktakileri tekrarlama. | `{apple_kw_seed_str}` (`{len(apple_kw_seed_str.encode('utf-8'))}/100 byte`) |
| **Promotional Text** | `170 karakter` | İndekslenmez, güncelleme gerekmeden değişir — sezon/etkinlik/sosyal kanıt için kullan. | _Güncel kampanya veya ana değer önerisi kancası._ |
| **Description** | `4.000 karakter` | Apple aramasında indekslenmez — **%100 dönüşüm odaklı**, ilk 3 satır güçlü kanca + madde işaretleri + sosyal kanıt + CTA. | _İlk 3 satırda oyunun temel hazzı / faydası + 5 özellik-fayda maddesi._ |
| **In-App Events** | `30 / 50 kar.` | Aramalarda indekslenir! Lansmandan sonra ilk Challenge / Season etkinliğini planla. | _Örn: Launch Challenge / Yeni Sezon._ |

---

## 2. Google Play Store Metadata Taslağı (2026 Kurallarına Tam Uyumlu)

| Alan | Limit | Strateji & Kural | Önerilen Başlangıç Taslağı / Havuz |
| :--- | :---: | :--- | :--- |
| **App Title** | `30 karakter` | Emoji, BÜYÜK HARF, `#1`, `Best`, `Free` **yasak**. Marka + 1-2 yüksek hacimli kelime. | _Örn:_ `<Marka> - {' '.join(top_kw_seed[:2]).title()}` |
| **Short Description** | `80 karakter` | Katlama üstünde görünür ve indekslenir. CTA/performans iddiası yasak; net mekanik + değer önerisi. | _Ana mekanik + hedef kitle + temel kelime havuzu (72-79 karakter hedefle)._ |
| **Full Description** | `4.000 karakter` | **Ağır indekslenir (Google NLP)!** İlk 3 cümlede ana kelimeler, toplamda **%2–%3 doğal anahtar kelime yoğunluğu**, `<b>` başlıklar ve düzenli madde listesi. | **Hedef Kelime Havuzu:** `{', '.join(top_desc_seed[:15])}` |

---

## 3. Asset Üretim Brief'i (İkon, Feature Graphic, Vitrin Görselleri, Video)

### A) Uygulama İkonu (App Icon)
- **Boyutlar:** Apple `1024x1024 px` (alpha yok, düz kare) | Google Play `512x512 px` (32-bit PNG, sistem %30 köşe yuvarlar)
- **Rakiplerin Baskın Renkleri:** {icon_palette}
- **Tasarım Kuralı:**
  - İkon içine küçük metin/slogan veya "FREE/#1" ibaresi **koyma**.
  - Tek bir net odak (karakter yüzü / ana oyun objesi / güçlü sembol), 60x60px boyutunda bile seçilebilir yüksek kontrast.
  - Rakiplerin yoğun kullandığı renk kümesinden ayrışan tamamlayıcı arka plan seç ve Google Play Store Listing Experiments ile en az 2 varyant A/B test et.

### B) Google Play Feature Graphic (Zorunlu Vitrin Banner'ı)
- **Boyut:** Tam `1024 x 500 px` (JPEG veya 24-bit PNG, alpha yok)
- **Tasarım Kuralı:**
  - Kenarlardan %15 güvenli boşluk (safe zone) bırak — video oynatma butonu tam ortada görünecektir.
  - Ana görsel kompozisyon + okunaklı oyun/uygulama logosu; alt kısımda küçük metin veya "Hemen İndir" CTA'sı kullanma.

### C) Vitrin Ekran Görüntüleri Hikaye Planı (Screenshots)
- **Önerilen Adet:** Google Play için **8 adet** (`1080x1920` veya `1920x1080`), Apple iPhone 6.9" için **8–10 adet** (`1260x2736`) + iPad 13" (`2064x2752`).
- **Pazar Yönelim Trendi:** {orient_str}
- **Kritik 2025/2026 Kuralı:** Apple, ekran görüntüsü üzerindeki başlık metinlerini (captions) arama için **indeksliyor**! Her görselde en fazla 4–6 kelimelik, yüksek kontrastlı ve anahtar kelime içeren tek bir fayda başlığı kullan.

| Sıra | Amaç | İçerik & Mesaj Kurgusu |
| :---: | :--- | :--- |
| **#1** | **Ana Kanca (Hero)** | Oyunun/uygulamanın en çarpıcı anı + 1 anahtar kelimeli kısa başlık (İlk 3 ekran görüntüsü dönüşümün %90'ını belirler!) |
| **#2** | **Temel Mekanik / Değer** | Kullanıcının 10 saniyede ne yapacağını gösteren canlı oynanış / ekran |
| **#3** | **İlerleme / Ödül / Fark** | Rakiplerin şikayet ettiği noktayı çözen veya bağımlılık döngüsünü gösteren özellik |
| **#4** | **İçerik Çeşitliliği** | Karakterler / seviyeler / haritalar / modlar / şablonlar |
| **#5** | **Özelleştirme / Güçlendirme** | Upgrade, koleksiyon, kişiselleştirme veya özel araçlar |
| **#6** | **Sosyal / Rekabet / Etkinlik** | Liderlik tablosu, turnuva, arkadaşlarla oynama veya çevrimdışı mod |
| **#7** | **Derinlik / End-Game / Pro Özellik** | Uzun vadeli motivasyon veya gelişmiş kullanım senaryosu |
| **#8** | **Özet / Güven / Ekosistem** | Genel atmosfer veya cihazlar arası deneyim |

### D) Önizleme Videosu (App Preview / Promo Video)
- **Apple:** `15–30 sn`, dikey veya yatay (ekran görüntüleriyle aynı yön), H.264, `1080p`/`1260x2736`, gerçek uygulama/oyun içi görüntüler zorunlu (Guideline 2.3.4).
- **Google Play:** YouTube (liste dışı veya herkese açık), ilk `30 sn` sessiz otomatik oynatmaya uygun, reklamsız.
- **Önerilen 25 Saniyelik Senaryo Akışı:**
  - `00:00 – 00:03`: **Kanca** — En yüksek görsel/aksiyon enerjili sahne (logo introsu ile vakit kaybetme!).
  - `00:03 – 00:10`: **Temel Döngü** — Oynanış/kullanım kolayca anlaşılır, sessiz izlenebilir büyük kısa metin etiketleri.
  - `00:10 – 00:18`: **Çeşitlilik & Yükseliş** — Farklı seviyeler, efektler, ödül/başarı anı.
  - `00:18 – 00:25`: **Zirve & Logo Kapanış** — Final aksiyon + net marka logosu.

---

## 4. Yayın Sonrası A/B Test & Optimizasyon Kontrol Listesi
- [ ] **Google Play Store Listing Experiments:** İkon (3 varyant) → İlk 3 Screenshot → Kısa Açıklama sırasıyla min. 7 gün test et.
- [ ] **Apple Product Page Optimization (PPO):** En iyi 2–3 ekran görüntüsü kurgusunu %90 güven aralığına ulaşana kadar test et.
- [ ] **Android Vitals / Performans:** Crash oranı `< %1.09`, ANR oranı `< %0.47` altında tut (sıralamayı doğrudan etkiler).
- [ ] **Yerelleştirme Önceliği:** İlk dalga `EN-US`, `TR`, `DE`, `FR`, `ES`, `PT-BR`, `JP`, `KR` metin + ekran görüntüsü başlıklarını yerelleştir.
"""
    playbook_md_path.write_text(playbook_md, encoding="utf-8")
    return {
        "run_config": config_path,
        "apps_index_json": index_json_path,
        "apps_index_csv": index_csv_path,
        "general_report": master_md_path,
        "optimization_plan": playbook_md_path,
    }
