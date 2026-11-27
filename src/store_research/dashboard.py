"""Secure, zero-CDN, XSS-safe local HTML ASO Intelligence Studio (Stripe + App Store Connect + Plausible top-nav style)."""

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


_DASHBOARD_CSS = """/* Store Research ASO Studio - Top-Nav Analytics Layout (App Store Connect + Stripe + Plausible inspired) */
:root {
  --canvas: #f6f8fa;
  --surface: #ffffff;
  --surface-subtle: #f8fafc;
  --surface-hover: #f1f5f9;
  --ink: #0f172a;
  --ink-secondary: #334155;
  --muted: #64748b;
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --ios-blue: #0071e3;
  --ios-bg: #eff6ff;
  --ios-bd: #bfdbfe;
  --gp-green: #0f9d58;
  --gp-bg: #ecfdf5;
  --gp-bd: #a7f3d0;
  --indigo: #4f46e5;
  --indigo-bg: #eef2ff;
  --amber: #b45309;
  --amber-bg: #fffbeb;
  --amber-bd: #fde68a;
  --rose: #be123c;
  --rose-bg: #fff1f2;
  --rose-bd: #fecdd3;
  --shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.02);
  --radius: 10px;
}

body.dark {
  --canvas: #0b1120;
  --surface: #111827;
  --surface-subtle: #0f172a;
  --surface-hover: #1e293b;
  --ink: #f8fafc;
  --ink-secondary: #cbd5e1;
  --muted: #94a3b8;
  --border: #1e293b;
  --border-strong: #334155;
  --ios-blue: #38bdf8;
  --ios-bg: rgba(56, 189, 248, 0.12);
  --ios-bd: rgba(56, 189, 248, 0.28);
  --gp-green: #34d399;
  --gp-bg: rgba(52, 211, 153, 0.12);
  --gp-bd: rgba(52, 211, 153, 0.28);
  --indigo: #818cf8;
  --indigo-bg: rgba(129, 140, 248, 0.14);
  --amber: #fbbf24;
  --amber-bg: rgba(245, 158, 11, 0.12);
  --amber-bd: rgba(245, 158, 11, 0.28);
  --rose: #fb7185;
  --rose-bg: rgba(244, 63, 94, 0.12);
  --rose-bd: rgba(244, 63, 94, 0.28);
  --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.35);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
  background: var(--canvas);
  color: var(--ink);
  line-height: 1.5;
  font-size: 14px;
  -webkit-font-smoothing: antialiased;
}
.hidden { display: none !important; }

/* Two-Tier Sticky Top Navigation (Stripe + App Store Connect style, zero left sidebar) */
header.top-shell {
  position: sticky;
  top: 0;
  z-index: 30;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.top-row-1 {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.brand-cluster {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.brand-badge {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: var(--ios-blue);
  color: #ffffff;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 12.5px;
  flex-shrink: 0;
}
.brand-name { font-size: 14px; font-weight: 700; letter-spacing: -0.015em; }
.context-divider { color: var(--border-strong); font-weight: 300; }
.campaign-pill {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink-secondary);
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 4px 10px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 320px;
}
.context-meta-pill {
  font-size: 11.5px;
  color: var(--muted);
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 3px 8px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

.top-actions { display: flex; align-items: center; gap: 8px; }
.btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
  border-radius: 7px;
  padding: 6px 12px;
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  text-decoration: none;
}
.btn:hover { background: var(--surface-hover); }
.btn-accent {
  background: var(--ios-blue);
  color: #ffffff;
  border-color: var(--ios-blue);
  font-weight: 600;
}
.btn-accent:hover { opacity: 0.92; background: var(--ios-blue); }

/* Level 2 Horizontal Underline Tabs */
.top-row-2 {
  border-top: 1px solid var(--border);
  background: var(--surface);
}
.tabs-inner {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  overflow-x: auto;
}
nav.tab-bar {
  display: flex;
  align-items: center;
  gap: 4px;
}
.tab-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 12px;
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
  text-decoration: none;
  border-bottom: 2px solid transparent;
  white-space: nowrap;
}
.tab-link:hover { color: var(--ink); }
.tab-link.active {
  color: var(--ios-blue);
  font-weight: 600;
  border-bottom-color: var(--ios-blue);
}
.tab-cnt {
  font-size: 11px;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 0 6px;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.report-shortcuts {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 12px;
  white-space: nowrap;
}
.report-shortcuts a {
  color: var(--muted);
  text-decoration: none;
  font-weight: 500;
}
.report-shortcuts a:hover { color: var(--ios-blue); text-decoration: underline; }

/* Full-Width Workspace Container */
.page-wrap {
  max-width: 1400px;
  margin: 0 auto;
  padding: 22px 24px 56px 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

/* Plausible-style Joined Metric Strip */
.metric-strip {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-card);
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  overflow: hidden;
}
.metric-cell {
  padding: 16px 20px;
  border-right: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}
.metric-cell:last-child { border-right: none; }
.metric-label { font-size: 12px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }
.metric-val {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.03em;
  margin-top: 4px;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.metric-foot { font-size: 12px; color: var(--muted); margin-top: 3px; }

/* Executive Cockpit Row: Score Gauge + 6-Dim Breakdown | Own App / Market Pulse */
.cockpit-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 18px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 20px;
  box-shadow: var(--shadow-card);
}
.card-compact { margin-bottom: 14px; }
.card-hd {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 14px;
}
.card-hd-flat { margin-bottom: 0; }
.card h2 { margin: 0; font-size: 15px; font-weight: 700; letter-spacing: -0.015em; }
.card-sub { margin: 2px 0 0 0; font-size: 12.5px; color: var(--muted); }

/* SVG Donut Gauge + 6-Dim Bars */
.gauge-layout {
  display: grid;
  grid-template-columns: 150px minmax(0, 1fr);
  gap: 20px;
  align-items: center;
}
.gauge-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}
.gauge-box svg { width: 132px; height: 132px; }
.gauge-caption { font-size: 11.5px; color: var(--muted); margin-top: 6px; font-weight: 500; }

.dim-bars-list { display: flex; flex-direction: column; gap: 9px; }
.dim-row-item { display: grid; grid-template-columns: 155px 1fr 48px; align-items: center; gap: 10px; font-size: 12.5px; }
.dim-row-name { color: var(--ink-secondary); font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.dim-track { height: 7px; border-radius: 999px; background: var(--surface-hover); overflow: hidden; }
.dim-fill { height: 100%; border-radius: 999px; background: var(--ios-blue); }
.dim-fill-gp { background: var(--gp-green); }
.dim-val { text-align: right; font-variant-numeric: tabular-nums; font-weight: 700; color: var(--ink); font-size: 12px; }

/* Badges */
.badges { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.badge {
  display: inline-flex;
  align-items: center;
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--surface-subtle);
  color: var(--ink-secondary);
  border: 1px solid var(--border);
}
.badge.ios { color: var(--ios-blue); background: var(--ios-bg); border-color: var(--ios-bd); }
.badge.gp, .badge.good { color: var(--gp-green); background: var(--gp-bg); border-color: var(--gp-bd); }
.badge.warn { color: var(--amber); background: var(--amber-bg); border-color: var(--amber-bd); }
.badge.danger { color: var(--rose); background: var(--rose-bg); border-color: var(--rose-bd); }
.badge.own { background: var(--indigo); color: #ffffff; border-color: var(--indigo); }

/* 3-Column / 2-Column Intelligence Grid */
.intel-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 18px;
}

/* Dense Appfigures-style Data Tables */
.table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 8px; }
table.aso-table { width: 100%; border-collapse: collapse; font-size: 13px; text-align: left; }
table.aso-table th {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: var(--muted);
  background: var(--surface-subtle);
  padding: 9px 12px;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}
table.aso-table td { padding: 10px 12px; border-bottom: 1px solid var(--border); vertical-align: middle; }
table.aso-table tr:last-child td { border-bottom: none; }
table.aso-table tr:hover td { background: var(--surface-hover); }
.app-cell { display: flex; align-items: center; gap: 10px; }
.app-cell img { width: 34px; height: 34px; border-radius: 8px; object-fit: cover; border: 1px solid var(--border); cursor: pointer; }
.app-name-strong { font-weight: 600; color: var(--ink); }
.app-dev-sub { font-size: 11.5px; color: var(--muted); }

.sat-wrap { display: flex; align-items: center; gap: 8px; font-variant-numeric: tabular-nums; font-size: 12px; font-weight: 600; }
.sat-track { width: 68px; height: 6px; border-radius: 999px; background: var(--surface-hover); overflow: hidden; }
.sat-fill { height: 100%; background: var(--indigo); border-radius: 999px; }
.sat-fill-opp { background: var(--gp-green); }

/* Blue-Ocean iOS Squircle Icon Hue Lab */
.squircle-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 10px;
}
.squircle-card {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 12px 10px;
  text-align: center;
}
.squircle-preview {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  margin: 0 auto 8px auto;
  border: 1px solid rgba(15, 23, 42, 0.12);
}
.squircle-name { font-size: 12px; font-weight: 700; }
.squircle-meta { font-size: 11px; color: var(--muted); font-family: ui-monospace, monospace; margin-top: 2px; }

.complaint-list { list-style: none; padding: 0; margin: 12px 0 0 0; display: grid; gap: 7px; }
.complaint-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 10px;
  border-radius: 7px;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  font-size: 12.5px;
}

/* Swatches & Icon Shelf */
.swatches { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
.swatch { width: 14px; height: 14px; border-radius: 4px; border: 1px solid rgba(15, 23, 42, 0.16); display: inline-block; }
.icon-wall { display: grid; grid-template-columns: repeat(auto-fill, minmax(146px, 1fr)); gap: 12px; }
.icon-tile {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 12px;
  text-align: center;
}
.icon-tile img {
  width: 60px;
  height: 60px;
  border-radius: 14px;
  object-fit: cover;
  display: block;
  margin: 0 auto 8px auto;
  border: 1px solid var(--border);
  cursor: pointer;
}
.icon-tile .name { font-size: 12.5px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.icon-tile .swatches { justify-content: center; margin-top: 8px; }

/* Filter Controls */
.controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.controls select, .controls input {
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--border);
  border-radius: 7px;
  padding: 7px 11px;
  font-size: 13px;
}
.controls input { min-width: 240px; }
.controls select:focus, .controls input:focus { outline: 2px solid var(--ios-blue); outline-offset: 1px; }

/* Storefront Creative Detail Cards */
.app-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  margin-bottom: 16px;
  box-shadow: var(--shadow-card);
}
.app-head {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border);
  padding-bottom: 14px;
  margin-bottom: 16px;
}
.app-identity { display: flex; gap: 14px; align-items: center; flex: 1; min-width: 260px; }
.app-identity img { width: 58px; height: 58px; border-radius: 14px; object-fit: cover; border: 1px solid var(--border); cursor: pointer; }
.app-title { font-size: 16px; font-weight: 700; margin: 0; letter-spacing: -0.015em; }
.app-sub { color: var(--muted); font-size: 12.5px; margin: 2px 0 4px 0; }
.score-pill {
  padding: 8px 14px;
  border-radius: 8px;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  text-align: right;
  font-variant-numeric: tabular-nums;
}
.score-pill strong { display: block; font-size: 16px; }
.score-A { color: var(--gp-green); }
.score-B { color: var(--ios-blue); }
.score-C { color: var(--amber); }
.score-D, .score-F { color: var(--rose); }

.dims-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 10px; margin-bottom: 14px; }
.dim-box {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 9px 12px;
  font-size: 12px;
}
.section-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
  margin: 15px 0 8px 0;
}
.gallery { display: flex; gap: 10px; overflow-x: auto; padding-bottom: 8px; }
.gallery img { height: 240px; width: auto; border-radius: 8px; border: 1px solid var(--border); cursor: pointer; flex-shrink: 0; }
.feature-graphic { max-width: 520px; width: 100%; border-radius: 8px; border: 1px solid var(--border); cursor: pointer; }
.video-row { display: flex; flex-wrap: wrap; gap: 14px; align-items: flex-start; }
.video-row video { max-height: 280px; max-width: 480px; border-radius: 8px; border: 1px solid var(--border); background: #000; }
.video-row img.storyboard { max-height: 280px; border-radius: 8px; border: 1px solid var(--border); cursor: pointer; }
.desc-box {
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px 14px;
  font-size: 12.5px;
  color: var(--ink-secondary);
  white-space: pre-wrap;
  max-height: 165px;
  overflow-y: auto;
}
.links-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.links-row a {
  color: var(--ios-blue);
  text-decoration: none;
  font-size: 12px;
  font-weight: 600;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--surface-subtle);
}
.links-row a:hover { background: var(--surface-hover); }

/* Lightbox */
.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.88);
  display: none;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  padding: 24px;
}
.lightbox.open { display: flex; }
.lightbox img { max-width: 94vw; max-height: 85vh; border-radius: 8px; background: #fff; }
.lightbox-caption { color: #f8fafc; margin-top: 10px; font-size: 13px; }

@media (max-width: 980px) {
  .cockpit-grid, .intel-grid { grid-template-columns: 1fr; }
  .gauge-layout { grid-template-columns: 1fr; }
}
"""

_DASHBOARD_JS = """/* Store Research ASO Studio - Safe DOM renderer using createElement, createElementNS, and textContent only */
(function () {
  "use strict";

  var SVG_NS = "http://www.w3.org/2000/svg";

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

  function svgEl(tag, attrs, text) {
    var node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== undefined && attrs[k] !== null) {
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

  // Light / Dark Slate theme toggle
  var themeToggle = document.getElementById("theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      var isDark = document.body.classList.toggle("dark");
      themeToggle.textContent = isDark ? "Light Mode" : "Dark Mode";
    });
  }

  // Tab active highlight on click
  var tabLinks = Array.prototype.slice.call(document.querySelectorAll(".tab-link"));
  tabLinks.forEach(function (lnk) {
    lnk.addEventListener("click", function () {
      tabLinks.forEach(function (x) { x.classList.remove("active"); });
      lnk.classList.add("active");
    });
  });

  // Lightbox
  var lightbox = document.getElementById("lightbox");
  var lightboxImg = document.getElementById("lightbox-img");
  var lightboxCaption = document.getElementById("lightbox-caption");
  function openLightbox(src, alt) {
    if (!src) return;
    lightboxImg.setAttribute("src", src);
    lightboxImg.setAttribute("alt", alt || "Preview");
    lightboxCaption.textContent = alt || "";
    lightbox.classList.add("open");
  }
  lightbox.addEventListener("click", function () {
    lightbox.classList.remove("open");
    lightboxImg.removeAttribute("src");
  });

  // Context Header
  var campaignLabel = runData.campaign_name || runData.query || "ASO Araştırması";
  document.getElementById("campaign-pill").textContent = campaignLabel;
  document.getElementById("region-pill").textContent =
    String(runData.country || "us").toUpperCase() + " / " + String(runData.lang || "en").toUpperCase() +
    (runData.official_only ? " · OFFICIAL API" : " · LOCAL");

  var kwTiers = ca.keyword_tiers || {};
  var kwTotal = (kwTiers.must_have || []).length + (kwTiers.opportunity || []).length;
  var tabCntMatrix = document.getElementById("tab-cnt-matrix");
  var tabCntKw = document.getElementById("tab-cnt-kw");
  var tabCntCards = document.getElementById("tab-cnt-cards");
  if (tabCntMatrix) tabCntMatrix.textContent = String(apps.length);
  if (tabCntKw) tabCntKw.textContent = String(kwTotal || (ca.top_title_keywords || []).length);
  if (tabCntCards) tabCntCards.textContent = String(apps.length);

  // Plausible-style Joined Metric Strip
  var strip = document.getElementById("metric-strip");
  [
    ["İncelenen Uygulama", String(ca.total_apps || apps.length), "iOS: " + (ca.apple_app_store_count || 0) + " · Play: " + (ca.google_play_count || 0)],
    ["Ort. ASO Skoru", String(ca.avg_aso_score || 0) + " / 100", "2026 6-boyutlu ağırlıklı skor"],
    ["Metin Doğallığı", String(ca.avg_copy_naturalness_score || 100) + " / 100", "Yerleşik lint-copy puanı"],
    ["Video Kullanımı", "%" + String(ca.video_adoption_pct || 0), String(ca.video_adoption_count || 0) + " uygulamada önizleme"],
    ["Ort. Puan / Görsel", String(ca.avg_rating || 0) + " ★", String(ca.avg_screenshot_count || 0) + " ort. ekran görüntüsü"]
  ].forEach(function (m) {
    var cell = el("div", { class: "metric-cell" });
    cell.appendChild(el("div", { class: "metric-label" }, m[0]));
    cell.appendChild(el("div", { class: "metric-val" }, m[1]));
    cell.appendChild(el("div", { class: "metric-foot" }, m[2]));
    strip.appendChild(cell);
  });

  // Cockpit Left: SVG ASO Score Donut Gauge + 6-Dimension Breakdown
  var dimLabels = {
    title_subtitle: "Başlık & Alt Başlık (%20)",
    description: "Açıklama & SEO (%15)",
    visual_assets: "Görsel & Video (%25)",
    ratings_reviews: "Puan & Yorum (%20)",
    metadata_freshness: "Güncellik & Meta (%10)",
    conversion_signals: "Dönüşüm Sinyali (%10)"
  };

  var ownBench = ca.own_app_benchmark || null;
  var gaugeScore = ownBench ? Number(ownBench.own_score || 0) : Number(ca.avg_aso_score || 0);
  var gaugeCaption = ownBench
    ? ("Kendi Uygulaman (" + ownBench.own_title + ")")
    : "Kategori Ortalama ASO Skoru";

  var gaugeWrap = document.getElementById("gauge-box");
  var r = 52;
  var circ = 2 * Math.PI * r;
  var pct = Math.max(0, Math.min(100, gaugeScore)) / 100;
  var svg = svgEl("svg", { viewBox: "0 0 132 132" });
  svg.appendChild(svgEl("circle", { cx: 66, cy: 66, r: r, fill: "none", stroke: "var(--surface-hover)", "stroke-width": 11 }));
  svg.appendChild(svgEl("circle", {
    cx: 66, cy: 66, r: r, fill: "none",
    stroke: "var(--ios-blue)", "stroke-width": 11,
    "stroke-linecap": "round",
    "stroke-dasharray": circ.toFixed(1),
    "stroke-dashoffset": (circ * (1 - pct)).toFixed(1),
    transform: "rotate(-90 66 66)"
  }));
  svg.appendChild(svgEl("text", { x: 66, y: 64, "text-anchor": "middle", fill: "var(--ink)", "font-size": 24, "font-weight": 800 }, String(gaugeScore)));
  svg.appendChild(svgEl("text", { x: 66, y: 82, "text-anchor": "middle", fill: "var(--muted)", "font-size": 11, "font-weight": 600 }, "OUT OF 100"));
  gaugeWrap.appendChild(svg);
  gaugeWrap.appendChild(el("div", { class: "gauge-caption" }, gaugeCaption));

  var cockpitDims = document.getElementById("cockpit-dims");
  Object.keys(dimLabels).forEach(function (k) {
    var avgDim = 0;
    if (ownBench && ownBench.dimension_gaps && ownBench.dimension_gaps[k]) {
      avgDim = Number(ownBench.dimension_gaps[k].own || 0);
    } else if (apps.length > 0) {
      var sum = apps.reduce(function (acc, a) { return acc + Number((a.aso && a.aso.dimension_scores && a.aso.dimension_scores[k]) || 0); }, 0);
      avgDim = Math.round((sum / apps.length) * 10) / 10;
    }
    var row = el("div", { class: "dim-row-item" });
    row.appendChild(el("span", { class: "dim-row-name" }, dimLabels[k]));
    var trk = el("div", { class: "dim-track" });
    trk.appendChild(el("div", { class: "dim-fill" + (avgDim >= 8 ? " dim-fill-gp" : ""), style: { width: Math.min(100, avgDim * 10) + "%" } }));
    row.appendChild(trk);
    row.appendChild(el("span", { class: "dim-val" }, avgDim + "/10"));
    cockpitDims.appendChild(row);
  });

  // Cockpit Right: Own-App Gap OR Icon Hue Lab + Complaints
  var huePanelBody = document.getElementById("hue-lab-body");
  if (ownBench) {
    var dAvg = Number(ownBench.delta_vs_avg || 0);
    var ownBadges = el("div", { class: "badges" });
    ownBadges.appendChild(el("span", { class: "badge own" }, "OWN: " + ownBench.own_title));
    ownBadges.appendChild(el("span", { class: "badge " + (dAvg >= 0 ? "good" : "warn") },
      (dAvg > 0 ? "+" : "") + dAvg + " pazar ort. farkı"));
    ownBadges.appendChild(el("span", { class: "badge" }, "Lider: " + ownBench.leader_score + "/100"));
    huePanelBody.appendChild(ownBadges);
  }
  var recHues = ca.recommended_differentiation_hues || [];
  if (recHues.length > 0) {
    var sqGrid = el("div", { class: "squircle-grid" });
    recHues.forEach(function (h) {
      var sc = el("div", { class: "squircle-card" });
      var sq = el("div", { class: "squircle-preview" });
      if (/^#[0-9A-Fa-f]{6}$/.test(h.example_hex || "")) {
        sq.style.backgroundColor = h.example_hex;
      }
      sc.appendChild(sq);
      sc.appendChild(el("div", { class: "squircle-name" }, h.hue));
      sc.appendChild(el("div", { class: "squircle-meta" }, h.example_hex + " · %" + h.market_pct));
      sqGrid.appendChild(sc);
    });
    huePanelBody.appendChild(sqGrid);
  }
  var complaints = ca.top_user_complaints || [];
  if (complaints.length > 0) {
    var cl = el("ul", { class: "complaint-list" });
    complaints.slice(0, 4).forEach(function (c) {
      var li = el("li", { class: "complaint-row" });
      li.appendChild(el("span", null, c.theme));
      li.appendChild(el("span", { class: "badge danger" }, c.app_count + " rakip"));
      cl.appendChild(li);
    });
    huePanelBody.appendChild(cl);
  }

  // Intelligence Row Left: Appfigures-style Keyword Saturation & Opportunity Table
  var kwTbody = document.getElementById("kw-tbody");
  var kwRowsData = [];
  (kwTiers.must_have || []).slice(0, 6).forEach(function (k) {
    kwRowsData.push({ term: k.term, tier: "Must-Have", app_count: k.app_count, sat: k.saturation_pct || 0, isOpp: false });
  });
  (kwTiers.opportunity || []).slice(0, 6).forEach(function (k) {
    kwRowsData.push({ term: k.term, tier: "Opportunity", app_count: k.app_count, sat: k.saturation_pct || 0, isOpp: true });
  });
  kwRowsData.forEach(function (item) {
    var tr = el("tr");
    tr.appendChild(el("td", { class: "app-name-strong" }, item.term));
    var tdTier = el("td");
    tdTier.appendChild(el("span", { class: "badge " + (item.isOpp ? "good" : "ios") }, item.tier));
    tr.appendChild(tdTier);
    tr.appendChild(el("td", null, item.app_count + " / " + (ca.total_apps || apps.length)));
    var tdSat = el("td");
    var sw = el("div", { class: "sat-wrap" });
    var tk = el("div", { class: "sat-track" });
    tk.appendChild(el("div", { class: "sat-fill" + (item.isOpp ? " sat-fill-opp" : ""), style: { width: Math.min(100, Number(item.sat || 0)) + "%" } }));
    sw.appendChild(tk);
    sw.appendChild(el("span", null, "%" + item.sat));
    tdSat.appendChild(sw);
    tr.appendChild(tdSat);
    kwTbody.appendChild(tr);
  });

  // Intelligence Row Right: Competitor ASO Leaderboard Table
  var matrixTbody = document.getElementById("matrix-tbody");
  apps.slice().sort(function (a, b) {
    return ((b.aso && b.aso.total_score) || 0) - ((a.aso && a.aso.total_score) || 0);
  }).forEach(function (app) {
    var tr = el("tr");
    var tdApp = el("td");
    var cell = el("div", { class: "app-cell" });
    var iconRel = app.assets && app.assets.icon && app.assets.icon.local_path
      ? safeRelUrl("apps/" + app.folder_name + "/" + app.assets.icon.local_path)
      : "";
    if (iconRel) {
      var im = el("img", { src: iconRel, alt: app.title, loading: "lazy" });
      im.addEventListener("click", function () { openLightbox(iconRel, app.title); });
      cell.appendChild(im);
    }
    var nCol = el("div");
    var nLine = el("div", { class: "app-name-strong" }, app.title + " ");
    if (app.is_own_app) nLine.appendChild(el("span", { class: "badge own" }, "OWN"));
    nCol.appendChild(nLine);
    nCol.appendChild(el("div", { class: "app-dev-sub" }, app.developer || ""));
    cell.appendChild(nCol);
    tdApp.appendChild(cell);
    tr.appendChild(tdApp);

    var tdStore = el("td");
    tdStore.appendChild(el("span", { class: "badge " + (app.store === "apple_app_store" ? "ios" : "gp") },
      app.store === "apple_app_store" ? "iOS" : "Play"));
    tr.appendChild(tdStore);

    var sc = Number((app.aso && app.aso.total_score) || 0);
    var gr = (app.aso && app.aso.grade) || "C";
    tr.appendChild(el("td", { class: "app-name-strong" }, sc + " (" + gr + ")"));
    tr.appendChild(el("td", null, String((app.aso && app.aso.copy_naturalness_score) || 100) + "/100"));

    var tdPal = el("td");
    var swr = el("div", { class: "swatches" });
    var cols = (app.assets && app.assets.icon && app.assets.icon.dominant_colors) || [];
    cols.slice(0, 4).forEach(function (hx) {
      if (/^#[0-9A-Fa-f]{6}$/.test(hx)) {
        swr.appendChild(el("span", { class: "swatch", title: hx, style: { backgroundColor: hx } }));
      }
    });
    tdPal.appendChild(swr);
    tr.appendChild(tdPal);
    matrixTbody.appendChild(tr);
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
    tile.appendChild(el("div", { class: "app-sub" }, (app.store === "apple_app_store" ? "iOS" : "Play") + (app.is_own_app ? " · OWN" : "")));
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

  // Filterable Storefront Creative Cards
  var storeFilter = document.getElementById("store-filter");
  var sortBy = document.getElementById("sort-by");
  var searchBox = document.getElementById("search-box");
  var appsContainer = document.getElementById("apps-container");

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
      if (sortVal === "copy") return ((b.aso && b.aso.copy_naturalness_score) || 0) - ((a.aso && a.aso.copy_naturalness_score) || 0);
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
      if (app.subtitle_or_short_desc) textCol.appendChild(el("div", { class: "app-sub" }, app.subtitle_or_short_desc));
      var badges = el("div", { class: "badges" });
      if (app.is_own_app) badges.appendChild(el("span", { class: "badge own" }, "SENİN UYGULAMAN"));
      badges.appendChild(el("span", { class: "badge " + (app.store === "apple_app_store" ? "ios" : "gp") },
        app.store === "apple_app_store" ? "Apple App Store" : "Google Play"));
      badges.appendChild(el("span", { class: "badge" }, app.developer || "-"));
      badges.appendChild(el("span", { class: "badge" }, "Tier: " + ((app.aso && app.aso.brand_tier) || "-")));
      badges.appendChild(el("span", { class: "badge" }, String(app.rating || 0) + " ★ (" + Number(app.ratings_count || 0).toLocaleString() + ")"));
      badges.appendChild(el("span", { class: "badge " + (((app.aso && app.aso.copy_naturalness_score) || 100) >= 85 ? "good" : "warn") },
        "Metin: " + String((app.aso && app.aso.copy_naturalness_score) || 100) + "/100"));
      textCol.appendChild(badges);
      ident.appendChild(textCol);
      head.appendChild(ident);

      var grade = (app.aso && app.aso.grade) || "C";
      var scorePill = el("div", { class: "score-pill score-" + grade });
      scorePill.appendChild(el("strong", null, String((app.aso && app.aso.total_score) || 0) + "/100"));
      scorePill.appendChild(el("span", { class: "app-sub" }, "Not: " + grade));
      head.appendChild(scorePill);
      card.appendChild(head);

      var dimsGrid = el("div", { class: "dims-grid" });
      var dimScores = (app.aso && app.aso.dimension_scores) || {};
      Object.keys(dimLabels).forEach(function (k) {
        var val = Number(dimScores[k] || 0);
        var box = el("div", { class: "dim-box" });
        box.appendChild(el("div", null, dimLabels[k] + ": " + val + "/10"));
        var track = el("div", { class: "dim-track" });
        track.appendChild(el("div", { class: "dim-fill", style: { width: Math.min(100, val * 10) + "%" } }));
        box.appendChild(track);
        dimsGrid.appendChild(box);
      });
      card.appendChild(dimsGrid);

      if (app.assets && app.assets.feature_graphic && app.assets.feature_graphic.downloaded) {
        var fgRel = safeRelUrl("apps/" + app.folder_name + "/" + app.assets.feature_graphic.local_path);
        if (fgRel) {
          card.appendChild(el("div", { class: "section-label" }, "Feature Graphic (Google Play)"));
          var fgImg = el("img", { class: "feature-graphic", src: fgRel, alt: "Feature Graphic", loading: "lazy" });
          fgImg.addEventListener("click", function () { openLightbox(fgRel, app.title + " Feature Graphic"); });
          card.appendChild(fgImg);
        }
      }

      var shots = (app.assets && app.assets.screenshots_phone) || [];
      if (shots.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "Vitrin Ekran Görüntüleri (" + shots.length + " adet)"));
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

      var videos = (app.assets && app.assets.videos) || [];
      var downloadedVideos = videos.filter(function (v) { return v.downloaded && v.local_path; });
      if (downloadedVideos.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "Önizleme Videoları & Hibrit Storyboard (" + downloadedVideos.length + " adet)"));
        var vrow = el("div", { class: "video-row" });
        downloadedVideos.forEach(function (v) {
          var vRel = safeRelUrl("apps/" + app.folder_name + "/" + v.local_path);
          if (vRel) vrow.appendChild(el("video", { controls: "controls", preload: "metadata", src: vRel }));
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

      var topUni = (app.aso && app.aso.top_unigrams) || [];
      if (topUni.length > 0) {
        card.appendChild(el("div", { class: "section-label" }, "Öne Çıkan Anahtar Kelimeler"));
        var kwWrap = el("div", { class: "badges" });
        topUni.slice(0, 12).forEach(function (k) {
          kwWrap.appendChild(el("span", { class: "badge" }, k.term + " ×" + k.count));
        });
        card.appendChild(kwWrap);
      }

      if (app.description) {
        card.appendChild(el("div", { class: "section-label" }, "Açıklama Metni (Başlık: " + app.aso.title_chars + "/" + app.aso.title_limit + " | Alt/Kısa: " + app.aso.subtitle_chars + "/" + app.aso.subtitle_limit + ")"));
        card.appendChild(el("div", { class: "desc-box" }, app.description.slice(0, 900)));
      }

      var links = el("div", { class: "links-row" });
      links.appendChild(el("a", { href: safeRelUrl("apps/" + app.folder_name + "/report.md") }, "report.md"));
      links.appendChild(el("a", { href: safeRelUrl("apps/" + app.folder_name + "/metadata.md") }, "metadata.md"));
      links.appendChild(el("a", { href: safeRelUrl("apps/" + app.folder_name + "/evidence.json") }, "evidence.json"));
      var ext = safeExternalUrl(app.store_url);
      if (ext) {
        links.appendChild(el("a", { href: ext, target: "_blank", rel: "noopener noreferrer" }, "Mağaza Sayfası ↗"));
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
    """Write self-contained dashboard.html, dashboard.css, and dashboard.js inside run_dir."""
    css_path = safe_join(run_dir, "dashboard.css")
    js_path = safe_join(run_dir, "dashboard.js")
    html_path = safe_join(run_dir, "dashboard.html")

    css_path.write_text(_DASHBOARD_CSS, encoding="utf-8")
    js_path.write_text(_DASHBOARD_JS, encoding="utf-8")

    safe_payload = _safe_json_for_script_tag(run.to_dict())

    html_doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; media-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'none';">
  <title>Store Research &amp; ASO Analytics Studio</title>
  <link rel="stylesheet" href="dashboard.css">
</head>
<body>
  <header class="top-shell">
    <div class="top-row-1">
      <div class="brand-cluster">
        <div class="brand-badge">ASO</div>
        <span class="brand-name">Store Research</span>
        <span class="context-divider">/</span>
        <span class="campaign-pill" id="campaign-pill">Kampanya</span>
        <span class="context-meta-pill" id="region-pill">US / EN</span>
      </div>
      <div class="top-actions">
        <button type="button" class="btn" id="theme-toggle">Dark Mode</button>
        <a class="btn" href="apps_index.csv">CSV İndir</a>
        <a class="btn btn-accent" href="UYGULAMA_OPTIMIZASYON_PLANI.md">Optimizasyon Planı</a>
      </div>
    </div>
    <div class="top-row-2">
      <div class="tabs-inner">
        <nav class="tab-bar" aria-label="Bölüm Sekmeleri">
          <a class="tab-link active" href="#overview">Genel Bakış</a>
          <a class="tab-link" href="#cockpit">ASO Skor Kartı</a>
          <a class="tab-link" href="#keywords-matrix">Anahtar Kelimeler <span class="tab-cnt" id="tab-cnt-kw">0</span></a>
          <a class="tab-link" href="#competitor-matrix">Rakip Sıralaması <span class="tab-cnt" id="tab-cnt-matrix">0</span></a>
          <a class="tab-link" href="#icon-wall-section">İkon Duvarı</a>
          <a class="tab-link" href="#creatives-section">Vitrin &amp; Videolar <span class="tab-cnt" id="tab-cnt-cards">0</span></a>
        </nav>
        <div class="report-shortcuts">
          <a href="GENEL_RAPOR.md">GENEL_RAPOR.md</a>
          <a href="UYGULAMA_OPTIMIZASYON_PLANI.md">OPTIMIZASYON_PLANI.md</a>
        </div>
      </div>
    </div>
  </header>

  <main class="page-wrap" id="overview">
    <section class="metric-strip" id="metric-strip"></section>

    <section class="cockpit-grid" id="cockpit">
      <div class="card">
        <div class="card-hd">
          <div>
            <h2>ASO Sağlık Göstergesi &amp; 6 Boyutlu Dağılım</h2>
            <p class="card-sub">2026 App Store ve Google Play ağırlıklı skor dağılımı.</p>
          </div>
          <span class="badge ios">2026 Rubric</span>
        </div>
        <div class="gauge-layout">
          <div class="gauge-box" id="gauge-box"></div>
          <div class="dim-bars-list" id="cockpit-dims"></div>
        </div>
      </div>

      <div class="card">
        <div class="card-hd">
          <div>
            <h2>Blue-Ocean İkon Renk Boşluğu &amp; Şikayetler</h2>
            <p class="card-sub">Arama sonuçlarında ayrışan boş ikon tonları ve tekrar eden kullanıcı şikayetleri.</p>
          </div>
          <span class="badge good">Fırsat Alanları</span>
        </div>
        <div id="hue-lab-body"></div>
      </div>
    </section>

    <section class="intel-grid">
      <div class="card" id="keywords-matrix">
        <div class="card-hd">
          <div>
            <h2>Anahtar Kelime Doygunluk &amp; Fırsat Matrisi</h2>
            <p class="card-sub">Zorunlu kategori kelimeleri ve düşük rekabetli giriş fırsatları.</p>
          </div>
          <span class="badge">Must-Have vs Opportunity</span>
        </div>
        <div class="table-wrap">
          <table class="aso-table">
            <thead>
              <tr>
                <th>Anahtar Kelime</th>
                <th>Katman</th>
                <th>Rakip</th>
                <th>Doygunluk</th>
              </tr>
            </thead>
            <tbody id="kw-tbody"></tbody>
          </table>
        </div>
      </div>

      <div class="card" id="competitor-matrix">
        <div class="card-hd">
          <div>
            <h2>Rakip ASO Liderlik Tablosu</h2>
            <p class="card-sub">Skor, metin doğallığı (`lint-copy`) ve baskın ikon renkleri.</p>
          </div>
          <span class="badge">Sıralı</span>
        </div>
        <div class="table-wrap">
          <table class="aso-table">
            <thead>
              <tr>
                <th>Uygulama</th>
                <th>Mağaza</th>
                <th>ASO</th>
                <th>Metin</th>
                <th>Palet</th>
              </tr>
            </thead>
            <tbody id="matrix-tbody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="card" id="icon-wall-section">
      <div class="card-hd">
        <div>
          <h2>Rakip İkon Duvarı &amp; Renk Kümeleri</h2>
          <p class="card-sub">Küçük boyut okunabilirliği ve renk ayrışması için yan yana incele.</p>
        </div>
      </div>
      <div class="icon-wall" id="icon-wall"></div>
    </section>

    <section id="creatives-section">
      <div class="card card-compact">
        <div class="card-hd card-hd-flat">
          <div>
            <h2>Vitrin Ekran Görüntüleri, Videolar &amp; Derin ASO Kartları</h2>
            <p class="card-sub">Mağaza, sıralama veya anahtar kelimeyle filtrele.</p>
          </div>
          <div class="controls">
            <select id="store-filter" aria-label="Mağaza Filtresi">
              <option value="all">Tüm Mağazalar</option>
              <option value="google_play">Sadece Google Play</option>
              <option value="apple_app_store">Sadece Apple App Store</option>
            </select>
            <select id="sort-by" aria-label="Sıralama">
              <option value="score">ASO Skoruna Göre</option>
              <option value="copy">Metin Doğallığına Göre</option>
              <option value="rating">Puan Ortalamasına Göre</option>
              <option value="ratings_count">Oy Sayısına Göre</option>
              <option value="screenshots">Ekran Görüntüsü Sayısına Göre</option>
            </select>
            <input id="search-box" type="search" placeholder="Uygulama, geliştirici veya kategori ara...">
          </div>
        </div>
      </div>
      <div id="apps-container"></div>
    </section>
  </main>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true">
    <img id="lightbox-img" alt="Önizleme">
    <div class="lightbox-caption" id="lightbox-caption"></div>
  </div>

  <script id="research-data" type="application/json">{safe_payload}</script>
  <script src="dashboard.js"></script>
</body>
</html>
"""
    html_path.write_text(html_doc, encoding="utf-8")
    return html_path
