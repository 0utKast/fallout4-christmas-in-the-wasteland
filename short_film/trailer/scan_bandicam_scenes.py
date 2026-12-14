# -*- coding: utf-8 -*-
"""
scan_bandicam_scenes.py
=======================
Generates 4 timestamped 6x6 JPEG contact sheets (3840x2160, 12s interval,
144 frames total) from the complete 4K English playthrough recording of
Christmas in the Wasteland (Navidad en el Yermo).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

WORK_DIR = Path(__file__).resolve().parent
SHEETS_DIR = WORK_DIR / "contact_sheets"
SOURCE_VIDEO = Path(r"C:\Users\educa\Documents\Bandicam\Fallout4 2026-12-13 07-58-47-613.mp4")

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

START_SEC = 4
STEP_SEC = 12
TOTAL_FRAMES = 144
COLS = 6
ROWS = 6
THUMB_W = 640
THUMB_H = 360


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            FFPROBE,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    )
    return float(out.strip())


def extract_thumb(args: tuple[int, int, Path]) -> tuple[int, int, Path]:
    idx, ts, out_jpg = args
    subprocess.run(
        [
            FFMPEG,
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(SOURCE_VIDEO),
            "-frames:v",
            "1",
            "-vf",
            f"scale={THUMB_W}:{THUMB_H}",
            "-q:v",
            "3",
            "-y",
            str(out_jpg),
        ],
        check=True,
    )
    return idx, ts, out_jpg


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def format_mmss(sec: int) -> str:
    return f"{sec // 60:02d}:{sec % 60:02d} ({sec}s)"


def main() -> None:
    if not SOURCE_VIDEO.exists():
        raise FileNotFoundError(f"Source video not found: {SOURCE_VIDEO}")

    dur = get_duration(SOURCE_VIDEO)
    print(f"Source video: {SOURCE_VIDEO.name} ({dur:.2f}s)")

    root_mod = WORK_DIR.parent
    (root_mod / "trailer_production" / "contact_sheets").mkdir(parents=True, exist_ok=True)
    (root_mod / "comic_production").mkdir(parents=True, exist_ok=True)
    (root_mod / "corto_animado_production").mkdir(parents=True, exist_ok=True)

    timestamps = [START_SEC + i * STEP_SEC for i in range(TOTAL_FRAMES) if START_SEC + i * STEP_SEC < dur - 0.5]
    print(f"Extracting {len(timestamps)} thumbnails at {STEP_SEC}s interval...")

    font = load_font(22)

    with tempfile.TemporaryDirectory(prefix="ney_scan_") as tmp:
        tmp_dir = Path(tmp)
        jobs = [(i, ts, tmp_dir / f"thumb_{i:03d}_{ts:04d}.jpg") for i, ts in enumerate(timestamps)]
        results: list[tuple[int, int, Path]] = []
        with ThreadPoolExecutor(max_workers=6) as pool:
            for res in pool.map(extract_thumb, jobs):
                results.append(res)
        results.sort(key=lambda x: x[0])

        per_sheet = COLS * ROWS
        for s_idx in range(0, len(results), per_sheet):
            chunk = results[s_idx : s_idx + per_sheet]
            sheet_num = s_idx // per_sheet + 1
            t_start = chunk[0][1]
            t_end = chunk[-1][1]
            s_name = (
                f"sheet_{sheet_num:02d}_"
                f"{t_start // 60:02d}m{t_start % 60:02d}s_to_"
                f"{t_end // 60:02d}m{t_end % 60:02d}s.jpg"
            )
            canvas = Image.new("RGB", (COLS * THUMB_W, ROWS * THUMB_H), (12, 14, 18))
            draw = ImageDraw.Draw(canvas)
            for pos_i, (_, ts, jpg_path) in enumerate(chunk):
                r, c = divmod(pos_i, COLS)
                x0, y0 = c * THUMB_W, r * THUMB_H
                with Image.open(jpg_path) as im:
                    canvas.paste(im.convert("RGB"), (x0, y0))
                label = format_mmss(ts)
                bbox = draw.textbbox((0, 0), label, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.rectangle([x0 + 6, y0 + 6, x0 + 18 + tw, y0 + 14 + th], fill=(0, 0, 0))
                draw.text((x0 + 12, y0 + 9), label, fill=(255, 224, 102), font=font)

            out_sheet = SHEETS_DIR / s_name
            canvas.save(out_sheet, format="JPEG", quality=88)
            print(f"Saved {out_sheet.name} ({len(chunk)} frames, {canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    main()
