"""Safe concurrent downloader for icons, feature graphics, screenshots, hybrid video storyboards, and contact sheets."""

from __future__ import annotations

import json
import logging
import math
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageOps

from .config import (
    DOWNLOAD_TIMEOUT_SEC,
    MAX_DOWNLOAD_WORKERS,
    MAX_IMAGE_BYTES,
    MAX_VIDEO_BYTES,
    VIDEO_TIMEOUT_SEC,
)
from .models import AppRecord, AssetInventory, ImageAsset, VideoAsset
from .utils import (
    create_http_session,
    load_ui_font,
    safe_http_get,
    safe_join,
    validate_asset_url,
)

logger = logging.getLogger(__name__)
_PTS_TIME_RE = re.compile(r"pts_time:([0-9]+(?:\.[0-9]+)?)")


def _aspect_ratio_label(width: int, height: int) -> str:
    if width <= 0 or height <= 0:
        return ""
    g = math.gcd(width, height)
    rw, rh = width // g, height // g
    ratio = width / height
    known = [
        (9 / 16, "9:16"),
        (16 / 9, "16:9"),
        (9 / 19.5, "9:19.5"),
        (19.5 / 9, "19.5:9"),
        (3 / 4, "3:4"),
        (4 / 3, "4:3"),
        (1.0, "1:1"),
        (1024 / 500, "2.05:1"),
    ]
    for target, label in known:
        if abs(ratio - target) < 0.04:
            return label
    return f"{rw}:{rh}"


def _extract_dominant_colors(img: Image.Image, top_k: int = 4) -> list[str]:
    """Extract top dominant RGB hex colors using median-cut quantization."""
    try:
        sample = img.convert("RGB").copy()
        sample.thumbnail((120, 120))
        quantized = sample.quantize(colors=top_k, method=Image.Quantize.MEDIANCUT)
        palette = quantized.getpalette() or []
        counts = sorted(quantized.getcolors() or [], key=lambda x: x[0], reverse=True)
        hexes: list[str] = []
        for _, idx in counts[:top_k]:
            base = idx * 3
            if base + 2 < len(palette):
                r, g, b = palette[base], palette[base + 1], palette[base + 2]
                hexes.append(f"#{r:02X}{g:02X}{b:02X}")
        return hexes
    except Exception:  # noqa: BLE001
        return []


def _download_single_image(
    session,
    url: str,
    dest_dir: Path,
    stem: str,
    kind: str,
    app_dir: Path,
) -> ImageAsset:
    """Download, validate magic bytes via Pillow, inspect metadata, and save an image."""
    asset = ImageAsset(kind=kind, source_url=url)
    try:
        resp = safe_http_get(session, url, timeout=DOWNLOAD_TIMEOUT_SEC, stream=True)
        resp.raise_for_status()

        chunks: list[bytes] = []
        total = 0
        for chunk in resp.iter_content(chunk_size=65536):
            if not chunk:
                continue
            total += len(chunk)
            if total > MAX_IMAGE_BYTES:
                raise ValueError(f"Image exceeds max size cap ({MAX_IMAGE_BYTES} bytes)")
            chunks.append(chunk)
        raw_bytes = b"".join(chunks)

        with Image.open(BytesIO(raw_bytes)) as img:
            img.load()
            fmt = (img.format or "PNG").upper()
            ext = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(fmt, ".png")
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = safe_join(dest_dir, f"{stem}{ext}")
            if fmt == "WEBP":
                dest_path = safe_join(dest_dir, f"{stem}.png")
                img.save(dest_path, format="PNG")
                fmt = "PNG"
            else:
                dest_path.write_bytes(raw_bytes)

            w, h = img.size
            asset.width = w
            asset.height = h
            asset.orientation = "square" if abs(w - h) <= 4 else ("portrait" if h > w else "landscape")
            asset.aspect_ratio = _aspect_ratio_label(w, h)
            asset.image_format = fmt
            asset.file_size_bytes = dest_path.stat().st_size
            asset.dominant_colors = _extract_dominant_colors(img, top_k=4)
            asset.local_path = dest_path.relative_to(app_dir).as_posix()
            asset.downloaded = True
    except Exception as exc:  # noqa: BLE001
        asset.error = str(exc)
        logger.debug("Image download failed (%s -> %s): %s", kind, url, exc)
    return asset


def _build_screenshots_contact_sheet(
    screenshots: list[ImageAsset],
    app_dir: Path,
    output_path: Path,
) -> str:
    """Create a labeled Zinc contact sheet of all screenshots using crisp TrueType typography."""
    valid_paths = [
        (idx + 1, app_dir / shot.local_path, shot)
        for idx, shot in enumerate(screenshots)
        if shot.downloaded and shot.local_path and (app_dir / shot.local_path).exists()
    ]
    if not valid_paths:
        return ""

    try:
        thumbs: list[tuple[int, Image.Image, str]] = []
        landscape_count = sum(1 for _, _, s in valid_paths if s.orientation == "landscape")
        is_landscape = landscape_count > len(valid_paths) / 2
        tile_w, tile_h = (480, 270) if is_landscape else (270, 520)
        header_h = 34
        pad = 16
        cols = 3 if is_landscape else min(5, max(1, len(valid_paths)))
        rows = math.ceil(len(valid_paths) / cols)

        for idx, img_path, shot in valid_paths:
            with Image.open(img_path) as im:
                rgb = im.convert("RGB")
                contained = ImageOps.contain(rgb, (tile_w, tile_h))
                thumbs.append((idx, contained, f"#{idx}  {shot.width}x{shot.height} ({shot.aspect_ratio})"))

        canvas_w = pad + cols * (tile_w + pad)
        canvas_h = pad + rows * (tile_h + header_h + pad)
        sheet = Image.new("RGB", (canvas_w, canvas_h), (18, 18, 21))
        draw = ImageDraw.Draw(sheet)
        font = load_ui_font(14)

        for pos, (_idx, thumb, label) in enumerate(thumbs):
            r = pos // cols
            c = pos % cols
            x0 = pad + c * (tile_w + pad)
            y0 = pad + r * (tile_h + header_h + pad)
            draw.rectangle([x0, y0, x0 + tile_w, y0 + header_h - 4], fill=(39, 39, 42))
            draw.text((x0 + 10, y0 + 7), label, fill=(250, 250, 250), font=font)
            ox = x0 + (tile_w - thumb.width) // 2
            oy = y0 + header_h + (tile_h - thumb.height) // 2
            sheet.paste(thumb, (ox, oy))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(output_path, format="PNG", optimize=True)
        return output_path.relative_to(app_dir).as_posix()
    except Exception as exc:  # noqa: BLE001
        logger.debug("Failed building contact sheet: %s", exc)
        return ""


def _probe_video(video_path: Path) -> dict[str, Any]:
    """Read video resolution, duration, and fps using ffprobe safely (no shell)."""
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin or not video_path.exists():
        return {}
    try:
        proc = subprocess.run(
            [
                ffprobe_bin,
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate,duration",
                "-show_entries", "format=duration",
                "-of", "json",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            return {}
        data = json.loads(proc.stdout or "{}")
        streams = data.get("streams") or []
        stream = streams[0] if streams else {}
        fmt = data.get("format") or {}
        dur_raw = stream.get("duration") or fmt.get("duration") or 0
        fps_raw = str(stream.get("r_frame_rate") or "0/1")
        fps = 0.0
        if "/" in fps_raw:
            num, den = fps_raw.split("/", 1)
            if float(den) > 0:
                fps = round(float(num) / float(den), 2)
        return {
            "width": int(stream.get("width") or 0),
            "height": int(stream.get("height") or 0),
            "duration_sec": round(float(dur_raw), 2),
            "fps": fps,
        }
    except Exception:  # noqa: BLE001
        return {}


def _detect_scene_timestamps(ffmpeg_bin: str, video_path: Path, threshold: float = 0.28) -> list[float]:
    """Run ffmpeg scene-change detection to locate abrupt UI/gameplay cuts."""
    try:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-i", str(video_path),
                "-vf", f"select='gt(scene,{threshold})',showinfo",
                "-f", "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=35,
            check=False,
        )
        found = [round(float(m), 2) for m in _PTS_TIME_RE.findall(proc.stderr or "")]
        return sorted(set(t for t in found if t >= 0.0))
    except Exception:  # noqa: BLE001
        return []


def select_hybrid_timestamps(
    duration_sec: float,
    scene_timestamps: list[float],
    max_frames: int = 9,
    min_gap: float = 1.1,
) -> list[tuple[float, str]]:
    """Combine scene-change cuts (SCN) with uniform interval anchors (TIM) up to max_frames."""
    dur = duration_sec if duration_sec and duration_sec > 1.0 else 20.0
    chosen: list[tuple[float, str]] = []

    def _try_add(ts: float, tag: str) -> None:
        clamped = round(max(0.1, min(dur - 0.15, ts)), 2)
        if all(abs(clamped - existing_t) >= min_gap for existing_t, _ in chosen):
            chosen.append((clamped, tag))

    # Always anchor the hook opening (first second) and end-card
    _try_add(0.4, "TIM")
    if dur > 4.0:
        _try_add(dur - 0.5, "TIM")

    # Prioritize visual scene cuts
    for s_ts in scene_timestamps:
        if len(chosen) >= max_frames:
            break
        _try_add(s_ts, "SCN")

    # Fill remaining slots uniformly across timeline
    if len(chosen) < max_frames:
        step = max(0.8, dur / max_frames)
        for i in range(max_frames):
            if len(chosen) >= max_frames:
                break
            _try_add(i * step + 0.3, "TIM")

    chosen.sort(key=lambda item: item[0])
    return chosen[:max_frames]


def _extract_video_storyboard(
    video_path: Path,
    frames_dir: Path,
    stem: str,
    duration_sec: float,
    app_dir: Path,
    max_frames: int = 9,
) -> tuple[list[str], str]:
    """Extract hybrid scene-change + interval keyframes via ffmpeg and compose a timestamped storyboard."""
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin or not video_path.exists():
        return ([], "")

    frames_dir.mkdir(parents=True, exist_ok=True)
    scene_ts = _detect_scene_timestamps(ffmpeg_bin, video_path)
    targets = select_hybrid_timestamps(duration_sec, scene_ts, max_frames=max_frames)

    frame_paths: list[str] = []
    frame_records: list[tuple[float, str, Path]] = []
    for idx, (ts, tag) in enumerate(targets, start=1):
        out_frame = safe_join(frames_dir, f"{stem}_frame_{idx:02d}.jpg")
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-ss", f"{ts:.2f}",
                "-i", str(video_path),
                "-frames:v", "1",
                "-q:v", "3",
                str(out_frame),
            ],
            capture_output=True,
            timeout=25,
            check=False,
        )
        if proc.returncode == 0 and out_frame.exists() and out_frame.stat().st_size > 0:
            frame_paths.append(out_frame.relative_to(app_dir).as_posix())
            frame_records.append((ts, tag, out_frame))

    storyboard_rel = ""
    if frame_records:
        try:
            with Image.open(frame_records[0][2]) as first_im:
                fw, fh = first_im.size
            is_landscape = fw >= fh
            tile_w, tile_h = (384, 216) if is_landscape else (216, 384)
            header_h = 30
            pad = 12
            cols = 3
            rows = math.ceil(len(frame_records) / cols)
            sheet = Image.new(
                "RGB",
                (pad + cols * (tile_w + pad), pad + rows * (tile_h + header_h + pad)),
                (18, 18, 21),
            )
            draw = ImageDraw.Draw(sheet)
            font = load_ui_font(13)
            for pos, (ts, tag, fpath) in enumerate(frame_records):
                r = pos // cols
                c = pos % cols
                x0 = pad + c * (tile_w + pad)
                y0 = pad + r * (tile_h + header_h + pad)
                mins, secs = divmod(int(ts), 60)
                draw.rectangle([x0, y0, x0 + tile_w, y0 + header_h - 2], fill=(39, 39, 42))
                draw.text(
                    (x0 + 8, y0 + 6),
                    f"#{pos + 1} @{mins:02d}:{secs:02d} [{tag}]",
                    fill=(250, 250, 250),
                    font=font,
                )
                with Image.open(fpath) as im:
                    thumb = ImageOps.contain(im.convert("RGB"), (tile_w, tile_h))
                    ox = x0 + (tile_w - thumb.width) // 2
                    oy = y0 + header_h + (tile_h - thumb.height) // 2
                    sheet.paste(thumb, (ox, oy))
            sb_path = safe_join(frames_dir, f"{stem}_storyboard.png")
            sheet.save(sb_path, format="PNG", optimize=True)
            storyboard_rel = sb_path.relative_to(app_dir).as_posix()
        except Exception as exc:  # noqa: BLE001
            logger.debug("Failed creating storyboard grid: %s", exc)

    return (frame_paths, storyboard_rel)


def _download_single_video(
    session,
    url: str,
    videos_dir: Path,
    frames_dir: Path,
    stem: str,
    app_dir: Path,
    official_only: bool = False,
) -> VideoAsset:
    """Download a Google Play YouTube video or Apple App Store HLS/MP4 preview video."""
    v_asset = VideoAsset(source_url=url)
    try:
        safe_url = validate_asset_url(url, check_dns=True)
        videos_dir.mkdir(parents=True, exist_ok=True)
        out_mp4 = safe_join(videos_dir, f"{stem}.mp4")

        if "youtube.com" in safe_url or "youtu.be" in safe_url:
            if official_only:
                v_asset.error = "Skipped YouTube video in --official-only mode"
                return v_asset
            v_asset.platform_hint = "youtube"
            import yt_dlp

            ydl_opts: dict[str, Any] = {
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]",
                "merge_output_format": "mp4",
                "outtmpl": str(safe_join(videos_dir, f"{stem}.%(ext)s")),
                "max_filesize": MAX_VIDEO_BYTES,
                "quiet": True,
                "no_warnings": True,
                "noplaylist": True,
                "socket_timeout": 30,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([safe_url])
            if not out_mp4.exists():
                for candidate in videos_dir.glob(f"{stem}.*"):
                    if candidate.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov"):
                        out_mp4 = candidate
                        break
        elif ".m3u8" in safe_url:
            v_asset.platform_hint = "apple_hls"
            ffmpeg_bin = shutil.which("ffmpeg")
            if not ffmpeg_bin:
                raise RuntimeError("ffmpeg is required to download Apple HLS (.m3u8) preview videos")
            proc = subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-protocol_whitelist", "file,http,https,tcp,tls,crypto",
                    "-i", safe_url,
                    "-c", "copy",
                    "-bsf:a", "aac_adtstoasc",
                    "-movflags", "+faststart",
                    str(out_mp4),
                ],
                capture_output=True,
                timeout=VIDEO_TIMEOUT_SEC,
                check=False,
            )
            if proc.returncode != 0 or not out_mp4.exists():
                proc2 = subprocess.run(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i", safe_url,
                        "-c:v", "libx264",
                        "-preset", "veryfast",
                        "-c:a", "aac",
                        "-movflags", "+faststart",
                        str(out_mp4),
                    ],
                    capture_output=True,
                    timeout=VIDEO_TIMEOUT_SEC,
                    check=False,
                )
                if proc2.returncode != 0 or not out_mp4.exists():
                    raise RuntimeError(f"ffmpeg HLS download failed: {proc2.stderr.decode(errors='ignore')[-300:]}")
        else:
            v_asset.platform_hint = "apple_mp4"
            resp = safe_http_get(session, safe_url, timeout=VIDEO_TIMEOUT_SEC, stream=True)
            resp.raise_for_status()
            total = 0
            with out_mp4.open("wb") as fh:
                for chunk in resp.iter_content(chunk_size=131072):
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > MAX_VIDEO_BYTES:
                        raise ValueError("Video exceeds max size cap")
                    fh.write(chunk)

        if not out_mp4.exists() or out_mp4.stat().st_size == 0:
            raise RuntimeError("Downloaded video file is missing or empty")

        v_asset.file_size_bytes = out_mp4.stat().st_size
        v_asset.local_path = out_mp4.relative_to(app_dir).as_posix()
        v_asset.downloaded = True

        probe = _probe_video(out_mp4)
        v_asset.width = probe.get("width", 0)
        v_asset.height = probe.get("height", 0)
        v_asset.duration_sec = probe.get("duration_sec", 0.0)
        v_asset.fps = probe.get("fps", 0.0)

        frames, storyboard = _extract_video_storyboard(
            out_mp4, frames_dir, stem, v_asset.duration_sec, app_dir
        )
        v_asset.frame_paths = frames
        v_asset.storyboard_path = storyboard
    except Exception as exc:  # noqa: BLE001
        v_asset.error = str(exc)
        logger.warning("Video download failed (%s): %s", url, exc)
    return v_asset


def download_all_assets(
    record: AppRecord,
    app_dir: Path,
    download_videos: bool = True,
    download_tablet: bool = True,
    official_only: bool = False,
) -> AssetInventory:
    """Download all visual and video assets for a listing into structured subfolders."""
    assets_dir = safe_join(app_dir, "assets")
    icon_dir = safe_join(assets_dir, "icon")
    fg_dir = safe_join(assets_dir, "feature_graphic")
    phone_dir = safe_join(assets_dir, "screenshots_phone")
    tablet_dir = safe_join(assets_dir, "screenshots_tablet")
    videos_dir = safe_join(assets_dir, "videos")
    frames_dir = safe_join(assets_dir, "video_frames")

    session = create_http_session(lang=record.lang, country=record.country)
    inventory = AssetInventory()

    tasks: list[tuple[str, int, str, Path, str]] = []
    if record.icon_url:
        tasks.append(("icon", 0, record.icon_url, icon_dir, "icon"))
    if record.feature_graphic_url:
        tasks.append(("feature_graphic", 0, record.feature_graphic_url, fg_dir, "feature_graphic"))
    for idx, url in enumerate(record.screenshot_phone_urls, start=1):
        tasks.append(("screenshot_phone", idx, url, phone_dir, f"{idx:02d}"))
    if download_tablet:
        for idx, url in enumerate(record.screenshot_tablet_urls, start=1):
            tasks.append(("screenshot_tablet", idx, url, tablet_dir, f"{idx:02d}"))

    phone_results: dict[int, ImageAsset] = {}
    tablet_results: dict[int, ImageAsset] = {}

    with ThreadPoolExecutor(max_workers=MAX_DOWNLOAD_WORKERS) as pool:
        future_map = {
            pool.submit(_download_single_image, session, url, ddir, stem, kind, app_dir): (kind, idx)
            for kind, idx, url, ddir, stem in tasks
        }
        for future in as_completed(future_map):
            kind, idx = future_map[future]
            asset = future.result()
            if kind == "icon":
                inventory.icon = asset
            elif kind == "feature_graphic":
                inventory.feature_graphic = asset
            elif kind == "screenshot_phone":
                phone_results[idx] = asset
            elif kind == "screenshot_tablet":
                tablet_results[idx] = asset

    inventory.screenshots_phone = [phone_results[i] for i in sorted(phone_results)]
    inventory.screenshots_tablet = [tablet_results[i] for i in sorted(tablet_results)]

    sheet_source = inventory.screenshots_phone or inventory.screenshots_tablet
    if sheet_source:
        inventory.screenshots_sheet_path = _build_screenshots_contact_sheet(
            sheet_source,
            app_dir,
            safe_join(assets_dir, "screenshots_sheet.png"),
        )

    if download_videos and record.video_urls:
        for idx, v_url in enumerate(record.video_urls[:3], start=1):
            v_asset = _download_single_video(
                session,
                v_url,
                videos_dir,
                frames_dir,
                f"preview_{idx:02d}",
                app_dir,
                official_only=official_only,
            )
            inventory.videos.append(v_asset)

    record.assets = inventory
    return inventory
