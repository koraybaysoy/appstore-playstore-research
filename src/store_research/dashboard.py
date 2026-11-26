"""Secure, zero-CDN, XSS-safe local HTML Visual Market & ASO Comparison Dashboard."""

from __future__ import annotations

import json
from pathlib import Path

from .models import ResearchRun
from .utils import safe_join


def _safe_json_for_script_tag(obj: object) -> str:
    """Serialize JSON safely for embedding inside <script type='application/json'>."""
    raw = json.dumps(obj, ensure_ascii=False)
    return (
        raw.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


_DASHBOARD_CSS = """/* Store Research & ASO Visual Studio — Self-contained stylesheet */
:root {
  --bg: #0d1117;
  --surface: #161b22;
  --surface-2: #1f2633;
  --border: #2d3748;
  --text: #e6edf3;
  --muted: #94a3b8;
  --accent: #38bdf8;
  --green: #22c55e;
  --amber: #f59e0b;
  --red: #ef4444;
  --ios: #a78bfa;
  --gp: #34d399;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.5;
}
.container { max-width: 1440px; margin: 0 auto; padding: 24px; }
header.hero {
  background: linear-gradient(135deg, #161b22 0%, #1e293b 100%);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 24px 28px;
  margin-bottom: 20px;
}
.hero h1 { margin: 0 0 6px 0; font-size: 1.65rem; }
.hero .meta { color: var(--muted); font-size: 0.92rem; display: flex; flex-wrap: wrap; gap: 16px; }
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.kpi-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px 18px;
}
.kpi-label { font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
.kpi-val { font-size: 1.55rem; font-weight: 700; margin-top: 4px; color: var(--accent); }
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 18px 20px;
  margin-bottom: 22px;
}
.panel h2 { margin: 0 0 14px 0; font-size: 1.15rem; }
.icon-wall {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  align-items: flex-start;
}
.icon-tile {
  width: 122px;
  text-align: center;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 10px;
}
.icon-tile img {
  width: 76px;
  height: 76px;
  border-radius: 18px;
  object-fit: cover;
  display: block;
  margin: 0 auto 8px auto;
  border: 1px solid rgba(255,255,255,0.1);
}
.icon-tile .name {
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.swatches { display: flex; justify-content: center; gap: 4px; margin-top: 6px; }
.swatch {
  width: 14px;
  height: 14px;
  border-radius: 4px;
  border: 1px solid rgba(255,255,255,0.25);
  display: inline-block;
}
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 18px;
  align-items: center;
}
.controls select, .controls input {
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 0.9rem;
}
.controls input { min-width: 240px; }
.app-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
}
.app-head {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border);
  padding-bottom: 14px;
  margin-bottom: 16px;
}
.app-identity { display: flex; gap: 14px; align-items: center; min-width: 260px; flex: 1; }
.app-identity img {
  width: 68px;
  height: 68px;
  border-radius: 16px;
  object-fit: cover;
  border: 1px solid rgba(255,255,255,0.12);
}
.app-title { font-size: 1.2rem; font-weight: 700; margin: 0; }
.app-sub { color: var(--muted); font-size: 0.9rem; margin: 2px 0 4px 0; }
.badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.badge.gp { color: var(--gp); border-color: rgba(52,211,153,0.4); }
.badge.ios { color: var(--ios); border-color: rgba(167,139,250,0.4); }
.score-pill {
  font-size: 1.25rem;
  font-weight: 800;
  padding: 10px 16px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  text-align: center;
  min-width: 112px;
}
.score-A { color: var(--green); }
.score-B { color: var(--accent); }
.score-C { color: var(--amber); }
.score-D, .score-F { color: var(--red); }
.dims-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}
.dim-box {
  background: var(--surface-2);
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 0.82rem;
}
.dim-bar-track {
  height: 6px;
  background: #0d1117;
  border-radius: 999px;
  overflow: hidden;
  margin-top: 6px;
}
.dim-bar-fill { height: 100%; background: var(--accent); border-radius: 999px; }
.section-label {
  font-size: 0.82rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
  margin: 14px 0 8px 0;
}
.gallery {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding-bottom: 8px;
}
.gallery img {
  height: 280px;
  width: auto;
  border-radius: 10px;
  border: 1px solid var(--border);
  cursor: pointer;
  flex-shrink: 0;
  transition: transform 0.15s ease;
}
.gallery img:hover { transform: scale(1.02); }
.feature-graphic {
  max-width: 520px;
  width: 100%;
  border-radius: 10px;
  border: 1px solid var(--border);
  cursor: pointer;
}
.video-row { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; }
.video-row video {
  max-height: 300px;
  max-width: 520px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: #000;
}
.video-row img.storyboard {
  max-height: 300px;
  border-radius: 10px;
  border: 1px solid var(--border);
  cursor: pointer;
}
.kw-list { display: flex; flex-wrap: wrap; gap: 6px; }
.kw-pill {
  background: rgba(56,189,248,0.12);
  color: #bae6fd;
  border: 1px solid rgba(56,189,248,0.3);
  border-radius: 999px;
  padding: 3px 9px;
  font-size: 0.78rem;
}
.links-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
.links-row a {
  color: var(--accent);
  text-decoration: none;
  font-size: 0.86rem;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface-2);
}
.links-row a:hover { border-color: var(--accent); }
.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.88);
  display: none;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 24px;
}
.lightbox.open { display: flex; }
.lightbox img { max-width: 95vw; max-height: 92vh; border-radius: 10px; }
.desc-box {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  font-size: 0.86rem;
  color: #cbd5e1;
  white-space: pre-wrap;
  max-height: 170px;
  overflow-y: auto;
}
"""

_DASHBOARD_JS = """/* Store Research & ASO Visual Studio — Safe DOM renderer using createElement and textContent only */
(function () {
  "use strict";

  function el(tag, attrs, text) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === "class") {
          node.className = attrs[k];
        } else if (k === "style" && typeof attrs[k] === "object") {
          Object.assign(node.style, attrs[k]);
        } else if (attrs[k] !== undefined && attrs[k] !== null) {
          node.setAttribute(k, String(attrs[k]));
        }
      });
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function safeRelUrl(path) {
    if (!path || typeof path !== "string") return "";
    if (path.indexOf("..") !== -1 || /^[a-zA-Z]+:/.test(path)) return "";
    return path;
  }

  function safeExternalUrl(url) {
    if (!url || typeof url !== "string") return "";
    if (url.indexOf("https://") === 0) return url;
    return "";
  }

  var dataNode = document.getElementById("research-data");
  if (!dataNode) return;
  var runData = JSON.parse(dataNode.textContent || "{}");
  var apps = Array.isArray(runData.apps) ? runData.apps : [];
  var ca = runData.cross_analysis || {};

  // Lightbox
  var lightbox = document.getElementById("lightbox");
  var lightboxImg = document.getElementById("lightbox-img");
  function openLightbox(src, alt) {
    if (!src) return;
    lightboxImg.setAttribute("src", src);
    lightboxImg.setAttribute("alt", alt || "Preview");
    lightbox.classList.add("open");
  }
  lightbox.addEventListener("click", function () {
    lightbox.classList.remove("open");
    lightboxImg.removeAttribute("src");
  });

  // Header
  document.getElementById("hero-title").textContent =
    "Market & ASO Görsel Stüdyosu — " + (runData.campaign_name || runData.query || "Araştırma");
  var heroMeta = document.getElementById("hero-meta");
  [
    "Arama: " + (runData.query || "-"),
    "Bölge/Dil: " + String(runData.country || "").toUpperCase() + " / " + (runData.lang || ""),
    "Tarih: " + String(runData.created_at || "").slice(0, 16),
    "Toplam Uygulama: " + apps.length
  ].forEach(function (txt) {
    heroMeta.appendChild(el("span", null, txt));
  });

  // KPI Cards
  var kpiGrid = document.getElementById("kpi-grid");
  var kpis = [
    ["Toplam Rakip", String(ca.total_apps || apps.length)],
    ["Ort. ASO Skoru", String(ca.avg_aso_score || 0) + " / 100"],
    ["Ort. Puan", String(ca.avg_rating || 0) + " ★"],
    ["Ort. Ekran Görüntüsü", String(ca.avg_screenshot_count || 0) + " adet"],
    ["Video Kullanımı", "%" + String(ca.video_adoption_pct || 0)],
    ["Ort. Başlık Uz.", String(ca.avg_title_chars || 0) + " / 30"]
  ];
  kpis.forEach(function (item) {
    var card = el("div", { class: "kpi-card" });
    card.appendChild(el("div", { class: "kpi-label" }, item[0]));
    card.appendChild(el("div", { class: "kpi-val" }, item[1]));
    kpiGrid.appendChild(card);
  });

  // Top Market Keywords
  var kwBox = document.getElementById("market-keywords");
  (ca.top_title_keywords || []).slice(0, 18).forEach(function (kw) {
    kwBox.appendChild(el("span", { class: "kw-pill" }, kw.term + " (" + kw.app_count + ")"));
  });

  // Icon Wall
  var iconWall = document.getElementById("icon-wall");
  apps.forEach(function (app) {
    var tile = el("div", { class: "icon-tile" });
    var iconRel = app.assets && app.assets.icon && app.assets.icon.local_path
      ? safeRelUrl("apps/" + app.folder_name + "/" + app.assets.icon.local_path)
      : "";
    if (iconRel) {
      var img = el("img", { src: iconRel, alt: app.title, loading: "lazy" });
      img.addEventListener("click", function () { openLightbox(iconRel, app.title); });
      tile.appendChild(img);
    }
    tile.appendChild(el("div", { class: "name", title: app.title }, app.title));
    tile.appendChild(el("div", { class: "app-sub" }, app.store === "apple_app_store" ? "iOS" : "Android"));
    var swWrap = el("div", { class: "swatches" });
    var colors = (app.assets && app.assets.icon && app.assets.icon.dominant_colors) || [];
    colors.slice(0, 4).forEach(function (hex) {
      if (/^#[0-9A-Fa-f]{6}$/.test(hex)) {
        swWrap.appendChild(el("span", { class: "swatch", title: hex, style: { backgroundColor: hex } }));
      }
    });
    tile.appendChild(swWrap);
    iconWall.appendChild(tile);
  });

  // Filter & Render App Cards
  var storeFilter = document.getElementById("store-filter");
  var sortBy = document.getElementById("sort-by");
  var searchBox = document.getElementById("search-box");
  var appsContainer = document.getElementById("apps-container");

  var dimLabels = {
    title_subtitle: "Başlık & Alt Başlık (%20)",
    description: "Açıklama & SEO (%15)",
    visual_assets: "Görsel & Video (%25)",
    ratings_reviews: "Puan & Yorum (%20)",
    metadata_freshness: "Güncellik & Meta (%10)",
    conversion_signals: "Dönüşüm Sinyali (%10)"
  };

  function renderApps() {
    appsContainer.replaceChildren();
    var storeVal = storeFilter.value;
    var sortVal = sortBy.value;
    var q = (searchBox.value || "").toLowerCase().trim();

    var filtered = apps.filter(function (a) {
      if (storeVal !== "all" && a.store !== storeVal) return false;
      if (q) {
        var hay = (a.title + " " + a.subtitle_or_short_desc + " " + a.developer + " " + a.category).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });

    filtered.sort(function (a, b) {
      if (sortVal === "rating") return (b.rating || 0) - (a.rating || 0);
      if (sortVal === "ratings_count") return (b.ratings_count || 0) - (a.ratings_count || 0);
      if (sortVal === "screenshots") {
        return ((b.assets && b.assets.screenshots_phone) || []).length -
               ((a.assets && a.assets.screenshots_phone) || []).length;
      }
      return ((b.aso && b.aso.total_score) || 0) - ((a.aso && a.aso.total_score) || 0);
    });

    filtered.forEach(function (app) {
      var card = el("article", { class: "app-card" });
      var head = el("div", { class: "app-head" });
      var ident = el("div", { class: "app-identity" });

      var iconRel = app.assets && app.assets.icon && app.assets.icon.local_path
        ? safeRelUrl("apps/" + app.folder_name + "/" + app.assets.icon.local_path)
        : "";
      if (iconRel) {
        var iconImg = el("img", { src: iconRel, alt: app.title, loading: "lazy" });
        iconImg.addEventListener("click", function () { openLightbox(iconRel, app.title); });
        ident.appendChild(iconImg);
      }

      var textCol = el("div");
      textCol.appendChild(el("h3", { class: "app-title" }, app.title));
      if (app.subtitle_or_short_desc) {
        textCol.appendChild(el("div", { class: "app-sub" }, app.subtitle_or_short_desc));
      }
      var badges = el("div", { class: "badges" });
      badges.appendChild(el(
        "span",
        { class: "badge " + (app.store === "apple_app_store" ? "ios" : "gp") },
        app.store === "apple_app_store" ? "Apple App Store" : "Google Play"
      ));
      badges.appendChild(el("span", { class: "badge" }, app.developer || "-"));
      badges.appendChild(el("span", { class: "badge" }, app.category || "-"));
      badges.appendChild(el("span", { class: "badge" }, "Tier: " + ((app.aso && app.aso.brand_tier) || "-")));
      badges.appendChild(el("span", { class: "badge" }, String(app.rating || 0) + " ★ (" + Number(app.ratings_count || 0).toLocaleString() + ")"));
      if (app.installs) {
        badges.appendChild(el("span", { class: "badge" }, "İndirme: " + app.installs));
      }
      textCol.appendChild(badges);
      ident.appendChild(textCol);
      head.appendChild(ident);

      var grade = (app.aso && app.aso.grade) || "C";
      var scorePill = el("div", { class: "score-pill score-" + grade });
      scorePill.appendChild(el("div", null, String((app.aso && app.aso.total_score) || 0) + "/100"));
      scorePill.appendChild(el("div", { class: "app-sub" }, "Not: " + grade));
      head.appendChild(scorePill);
      card.appendChild(head);

      // 6-Dimension Score Bars
      var dimsGrid = el("div", { class: "dims-grid" });
      var dimScores = (app.aso && app.aso.dimension_scores) || {};
      Object.keys(dimLabels).forEach(function (k) {
        var val = Number(dimScores[k] || 0);
        var box = el("div", { class: "dim-box" });
        box.appendChild(el("div", null, dimLabels[k] + ": " + val + "/10"));
        var track = el("div", { class: "dim-bar-track" });
        track.appendChild(el("div", { class: "dim-bar-fill", style: { width: Math.min(100, val * 10) + "%" } }));
        box.appendChild(track);
        dimsGrid.appendChild(box);
      });
      card.appendChild(dimsGrid);

      // Feature Graphic (Google Play)
      if (app.assets && app.assets.feature_graphic && app.assets.feature_graphic.downloaded) {
        var fgRel = safeRelUrl("apps/" + app.folder_name + "/" + app.assets.feature_graphic.local_path);
        if (fgRel) {
          card.appendChild(el("div", { class: "section-label" }, "Feature Graphic (Google Play)"));
          var fgImg = el("img", { class: "feature-graphic", src: fgRel, alt: "Feature Graphic", loading: "lazy" });
          fgImg.addEventListener("click", function () { openLightbox(fgRel, app.title + " Feature Graphic"); });
          card.appendChild(fgImg);
        }
      }

      // Phone Screenshots Gallery
      var shots = (app.assets && app.assets.screenshots_phone) || [];
      if (shots.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "Vitrin Ekran Görüntüleri (" + shots.length + " adet — büyütmek için tıkla)"));
        var gallery = el("div", { class: "gallery" });
        shots.forEach(function (s, idx) {
          if (!s.downloaded || !s.local_path) return;
          var sRel = safeRelUrl("apps/" + app.folder_name + "/" + s.local_path);
          if (!sRel) return;
          var simg = el("img", {
            src: sRel,
            alt: app.title + " #" + (idx + 1),
            title: "#" + (idx + 1) + " (" + s.width + "x" + s.height + ")",
            loading: "lazy"
          });
          simg.addEventListener("click", function () { openLightbox(sRel, app.title + " #" + (idx + 1)); });
          gallery.appendChild(simg);
        });
        card.appendChild(gallery);
      }

      // Videos + Storyboards
      var videos = (app.assets && app.assets.videos) || [];
      var downloadedVideos = videos.filter(function (v) { return v.downloaded && v.local_path; });
      if (downloadedVideos.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "Önizleme Videoları & Storyboard (" + downloadedVideos.length + " adet)"));
        var vrow = el("div", { class: "video-row" });
        downloadedVideos.forEach(function (v) {
          var vRel = safeRelUrl("apps/" + app.folder_name + "/" + v.local_path);
          if (vRel) {
            var vid = el("video", { controls: "controls", preload: "metadata", src: vRel });
            vrow.appendChild(vid);
          }
          if (v.storyboard_path) {
            var sbRel = safeRelUrl("apps/" + app.folder_name + "/" + v.storyboard_path);
            if (sbRel) {
              var sbImg = el("img", { class: "storyboard", src: sbRel, alt: "Video Storyboard", loading: "lazy" });
              sbImg.addEventListener("click", function () { openLightbox(sbRel, app.title + " Storyboard"); });
              vrow.appendChild(sbImg);
            }
          }
        });
        card.appendChild(vrow);
      }

      // Top Keywords
      var topUni = (app.aso && app.aso.top_unigrams) || [];
      if (topUni.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "En Sık Anahtar Kelimeler (Açıklama)"));
        var kwWrap = el("div", { class: "kw-list" });
        topUni.slice(0, 12).forEach(function (k) {
          kwWrap.appendChild(el("span", { class: "kw-pill" }, k.term + " ×" + k.count));
        });
        card.appendChild(kwWrap);
      }

      // Description excerpt
      if (app.description) {
        card.appendChild(el("div", { class: "section-label" }, "Açıklama Metni (Başlık: " + app.aso.title_chars + "/" + app.aso.title_limit + " | Alt/Kısa: " + app.aso.subtitle_chars + "/" + app.aso.subtitle_limit + ")"));
        card.appendChild(el("div", { class: "desc-box" }, app.description.slice(0, 900)));
      }

      // Links
      var links = el("div", { class: "links-row" });
      links.appendChild(el("a", { href: safeRelUrl("apps/" + app.folder_name + "/report.md") }, "İnceleme Raporu (report.md)"));
      links.appendChild(el("a", { href: safeRelUrl("apps/" + app.folder_name + "/metadata.md") }, "Tam Metin Arşivi (metadata.md)"));
      var ext = safeExternalUrl(app.store_url);
      if (ext) {
        links.appendChild(el("a", { href: ext, target: "_blank", rel: "noopener noreferrer" }, "Mağaza Sayfasını Aç ↗"));
      }
      card.appendChild(links);

      appsContainer.appendChild(card);
    });
  }

  storeFilter.addEventListener("change", renderApps);
  sortBy.addEventListener("change", renderApps);
  searchBox.addEventListener("input", renderApps);
  renderApps();
})();
"""


def write_dashboard(run: ResearchRun, run_dir: Path) -> Path:
    """Write dashboard.html, dashboard.css, and dashboard.js inside run_dir."""
    css_path = safe_join(run_dir, "dashboard.css")
    js_path = safe_join(run_dir, "dashboard.js")
    html_path = safe_join(run_dir, "dashboard.html")

    css_path.write_text(_DASHBOARD_CSS, encoding="utf-8")
    js_path.write_text(_DASHBOARD_JS, encoding="utf-8")

    # Compact payload containing everything needed for the visual dashboard
    safe_payload = _safe_json_for_script_tag(run.to_dict())

    html_doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; media-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none';">
  <title>ASO &amp; Market Görsel Stüdyosu</title>
  <link rel="stylesheet" href="dashboard.css">
</head>
<body>
  <div class="container">
    <header class="hero">
      <h1 id="hero-title">Market &amp; ASO Görsel Stüdyosu</h1>
      <div class="meta" id="hero-meta"></div>
    </header>

    <section class="kpi-grid" id="kpi-grid"></section>

    <section class="panel">
      <h2>Başlık &amp; Alt Başlıklarda En Çok Kullanılan Anahtar Kelimeler</h2>
      <div class="kw-list" id="market-keywords"></div>
    </section>

    <section class="panel">
      <h2>Rakip İkon Duvarı &amp; Baskın Renk Paletleri (Yan Yana Karşılaştırma)</h2>
      <div class="icon-wall" id="icon-wall"></div>
    </section>

    <section class="controls">
      <select id="store-filter" aria-label="Mağaza Filtresi">
        <option value="all">Tüm Mağazalar</option>
        <option value="google_play">Sadece Google Play</option>
        <option value="apple_app_store">Sadece Apple App Store</option>
      </select>
      <select id="sort-by" aria-label="Sıralama">
        <option value="score">ASO Skoruna Göre Sırala</option>
        <option value="rating">Puan Ortalamasına Göre</option>
        <option value="ratings_count">Oy Sayısına Göre</option>
        <option value="screenshots">Ekran Görüntüsü Sayısına Göre</option>
      </select>
      <input id="search-box" type="search" placeholder="Uygulama, geliştirici veya kategori ara...">
    </section>

    <main id="apps-container"></main>
  </div>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true">
    <img id="lightbox-img" alt="Önizleme">
  </div>

  <script id="research-data" type="application/json">{safe_payload}</script>
  <script src="dashboard.js"></script>
</body>
</html>
"""
    html_path.write_text(html_doc, encoding="utf-8")
    return html_path
