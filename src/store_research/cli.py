"""Command-line interface for App Store & Google Play Market Research Suite."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from .app_store import search_app_store
from .config import DEFAULT_RESEARCH_DIR
from .copy_linter import lint_copy
from .google_play import search_google_play
from .pipeline import purge_campaign_media, rebuild_run_reports, run_research
from .utils import format_bytes


def _configure_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )


def _cmd_search(args: argparse.Namespace) -> int:
    stores = _parse_stores(args.stores)
    if args.official_only:
        stores = ["apple_app_store"]
    out: dict[str, list] = {}
    if "google_play" in stores:
        out["google_play"] = search_google_play(args.query, lang=args.lang, country=args.country, limit=args.limit)
    if "apple_app_store" in stores:
        out["apple_app_store"] = search_app_store(args.query, country=args.country, lang=args.lang, limit=args.limit)

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    for store, items in out.items():
        print(f"\n=== {store.upper()} ({len(items)} sonuç) ===")
        for i, item in enumerate(items, start=1):
            print(
                f"  {i:2d}. {item['title']}  [{item['app_id']}]  "
                f"★ {item['rating']}  |  {item['developer']}"
            )
    return 0


def _cmd_research(args: argparse.Namespace) -> int:
    stores = _parse_stores(args.stores)
    run = run_research(
        query=args.query or "",
        targets=args.targets or [],
        stores=stores,
        limit_per_store=args.limit,
        country=args.country,
        lang=args.lang,
        campaign_name=args.name or "",
        output_root=Path(args.output) if args.output else DEFAULT_RESEARCH_DIR,
        download_videos=not args.no_videos,
        download_tablet=not args.no_tablet,
        fetch_reviews=not args.no_reviews,
        review_count=args.review_count,
        official_only=bool(args.official_only),
        my_app=args.my_app or "",
    )
    print(f"\n[OK] Araştırma tamamlandı: {run.output_dir}")
    print(f"   İncelenen uygulama sayısı : {len(run.apps)}")
    print(f"   Uyumluluk modu            : {'OFFICIAL APIs ONLY' if run.official_only else 'Lokal Araştırma'}")
    print(f"   Ortalama ASO skoru        : {run.cross_analysis.get('avg_aso_score', 0)}/100")
    print(f"   Genel Rapor               : {Path(run.output_dir) / 'GENEL_RAPOR.md'}")
    print(f"   Optimizasyon & Asset Planı: {Path(run.output_dir) / 'UYGULAMA_OPTIMIZASYON_PLANI.md'}")
    print(f"   Görsel Dashboard          : {Path(run.output_dir) / 'dashboard.html'}")
    return 0


def _cmd_rebuild(args: argparse.Namespace) -> int:
    run = rebuild_run_reports(Path(args.campaign_dir))
    print(f"[OK] Raporlar ve dashboard yeniden üretildi: {run.output_dir} ({len(run.apps)} uygulama)")
    return 0


def _cmd_purge_media(args: argparse.Namespace) -> int:
    res = purge_campaign_media(Path(args.campaign_dir), dry_run=bool(args.dry_run))
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    mode = "DRY-RUN (silinmedi)" if res["dry_run"] else "TEMİZLENDİ"
    print(f"[{mode}] {res['campaign_dir']}")
    print(f"   Eşleşen 3. parti medya dosyası : {res['files_matched']}")
    print(f"   Açılan alan                    : {format_bytes(res['reclaimed_bytes'])}")
    print("   Korunan çıktılar               : GENEL_RAPOR.md, UYGULAMA_OPTIMIZASYON_PLANI.md, report.md, metadata.*, evidence.json, dashboard.html")
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    root = Path(args.output) if args.output else DEFAULT_RESEARCH_DIR
    if not root.exists():
        print("Henüz kayıtlı araştırma bulunmuyor.")
        return 0
    dirs = sorted([d for d in root.iterdir() if d.is_dir()], reverse=True)
    if not dirs:
        print("Henüz kayıtlı araştırma bulunmuyor.")
        return 0
    for d in dirs:
        cfg_file = d / "run_config.json"
        if cfg_file.exists():
            cfg = json.loads(cfg_file.read_text(encoding="utf-8"))
            mode_tag = "official-only" if cfg.get("official_only") else "local"
            print(
                f"- {d.name} | {cfg.get('campaign_name')} | "
                f"{cfg.get('app_count', 0)} uygulama | {cfg.get('country', '').upper()}/{cfg.get('lang', '')} | {mode_tag}"
            )
        else:
            print(f"- {d.name}")
    return 0


def _cmd_lint_copy(args: argparse.Namespace) -> int:
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        print("Hata: --text veya --file parametresi zorunludur.", file=sys.stderr)
        return 1

    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    res = lint_copy(text=text, lang=args.lang, field=args.field, locked_keywords=keywords)

    if args.json:
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
        return 0 if res.passed else 2

    status = "PASS" if res.passed else "FAIL"
    print(f"[{status}] Dil: {res.lang.upper()} | Alan: {res.field} | Doğallık Skoru: {res.naturalness_score}/100")
    print(f"       Karakter: {res.char_count} ({res.byte_count} byte) | Kelime: {res.word_count} | Cümle: {res.sentence_count}")
    if res.locked_keywords_checked:
        print(f"       Kilitli Anahtar Kelimeler: {res.keyword_hits}")
    if res.missing_keywords:
        print(f"       EKSİK KİLİTLİ KELİMELER: {', '.join(res.missing_keywords)}")
    if res.issues:
        print("       Bulgular:")
        for iss in res.issues:
            ex = f" -> \"{iss.excerpt}\"" if iss.excerpt else ""
            print(f"         - [{iss.severity.upper()}] {iss.code}: {iss.message}{ex}")
    else:
        print("       Hiçbir AI kalıbı, em-dash veya anahtar kelime kaybı bulunmadı.")
    return 0 if res.passed else 2


def _parse_stores(raw: str) -> list[str]:
    low = (raw or "both").strip().lower()
    if low in ("both", "all"):
        return ["google_play", "apple_app_store"]
    mapping = {
        "gp": "google_play",
        "google": "google_play",
        "google_play": "google_play",
        "android": "google_play",
        "ios": "apple_app_store",
        "apple": "apple_app_store",
        "appstore": "apple_app_store",
        "apple_app_store": "apple_app_store",
    }
    res: list[str] = []
    for part in low.split(","):
        mapped = mapping.get(part.strip())
        if mapped and mapped not in res:
            res.append(mapped)
    return res or ["google_play", "apple_app_store"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="store-research",
        description="App Store & Google Play Market Research, Asset Harvester & ASO Intelligence Suite",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Detaylı log çıktısı")
    sub = parser.add_subparsers(dest="command", required=True)

    # search
    p_search = sub.add_parser("search", help="İndirme yapmadan her iki mağazada hızlı arama yap")
    p_search.add_argument("query", help="Aranacak oyun/uygulama türü veya anahtar kelime")
    p_search.add_argument("--stores", default="both", help="both | google_play | apple_app_store")
    p_search.add_argument("--country", default="us", help="Ülke kodu (ör: us, tr, de)")
    p_search.add_argument("--lang", default="en", help="Dil kodu (ör: en, tr)")
    p_search.add_argument("--limit", type=int, default=8, help="Mağaza başı sonuç sayısı")
    p_search.add_argument("--official-only", action="store_true", help="Yalnızca resmi Apple iTunes API kullan")
    p_search.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_search.set_defaults(func=_cmd_search)

    # research
    p_res = sub.add_parser("research", help="Tam araştırma: metadata + tüm görsel/video indirme + raporlar + dashboard")
    p_res.add_argument("--query", default="", help="Mağazalarda aranacak oyun/uygulama türü veya keyword")
    p_res.add_argument("--targets", nargs="*", default=[], help="Doğrudan analiz edilecek mağaza URL'leri veya ID'ler")
    p_res.add_argument("--my-app", default="", help="Kendi uygulamanın mağaza URL'si veya ID'si (başa baş kıyaslama için)")
    p_res.add_argument("--stores", default="both", help="both | google_play | apple_app_store")
    p_res.add_argument("--limit", type=int, default=5, help="Aramada mağaza başı maksimum uygulama sayısı")
    p_res.add_argument("--country", default="us", help="Ülke kodu (ör: us, tr)")
    p_res.add_argument("--lang", default="en", help="Dil kodu (ör: en, tr)")
    p_res.add_argument("--name", default="", help="Kampanya klasör adı")
    p_res.add_argument("--output", default="", help="Çıktı kök klasörü (varsayılan: ./research)")
    p_res.add_argument("--no-videos", action="store_true", help="Video indirmeyi atla")
    p_res.add_argument("--no-tablet", action="store_true", help="iPad/tablet ekran görüntülerini atla")
    p_res.add_argument("--no-reviews", action="store_true", help="Kullanıcı yorumlarını çekmeyi atla")
    p_res.add_argument("--review-count", type=int, default=15, help="Uygulama başı anonim yorum sayısı")
    p_res.add_argument(
        "--official-only",
        action="store_true",
        help="Uyumluluk modu: yalnızca resmi Apple iTunes API + RSS akışını kullan (HTML scraping ve yt-dlp atlanır)",
    )
    p_res.set_defaults(func=_cmd_research)

    # rebuild
    p_reb = sub.add_parser("rebuild", help="Mevcut bir kampanyanın rapor ve dashboard dosyalarını yeniden oluştur")
    p_reb.add_argument("campaign_dir", help="Mevcut araştırma klasör yolu")
    p_reb.set_defaults(func=_cmd_rebuild)

    # purge-media
    p_purge = sub.add_parser(
        "purge-media",
        help="İndirilen 3. parti rakip medyalarını (ikon/ekran görüntüsü/video) sil, kendi raporlarını koru",
    )
    p_purge.add_argument("campaign_dir", help="Temizlenecek araştırma klasör yolu")
    p_purge.add_argument("--dry-run", action="store_true", help="Silmeden önce etkilenecek dosyaları ve boyutu göster")
    p_purge.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_purge.set_defaults(func=_cmd_purge_media)

    # list
    p_list = sub.add_parser("list", help="Kayıtlı araştırma kampanyalarını listele")
    p_list.add_argument("--output", default="", help="Araştırma kök klasörü")
    p_list.set_defaults(func=_cmd_list)

    # lint-copy
    p_lint = sub.add_parser(
        "lint-copy",
        help="EN/TR mağaza metinlerini AI-slop, em-dash, dil/hitap ve Kilitli Anahtar Kelime açısından denetle",
    )
    p_lint.add_argument("--text", default="", help="Denetlenecek metin")
    p_lint.add_argument("--file", default="", help="Denetlenecek metin dosyası")
    p_lint.add_argument("--lang", default="auto", help="auto | en | tr")
    p_lint.add_argument(
        "--field",
        default="general",
        help="general | apple_title | apple_subtitle | apple_keywords | apple_promo | apple_description | gp_title | gp_short_desc | gp_description | caption",
    )
    p_lint.add_argument("--keywords", default="", help="Virgülle ayrılmış zorunlu kilitli ASO anahtar kelimeleri")
    p_lint.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    p_lint.set_defaults(func=_cmd_lint_copy)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _configure_logging(args.verbose)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
