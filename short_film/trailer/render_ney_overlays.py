# -*- coding: utf-8 -*-
"""
render_ney_overlays.py
======================
Renders all 11 Holiday Fallout 4 overlays from preview_motion_graphics_ney_en.html
into native 4K UHD (3840x2160 @ 30 fps) QuickTime .MOV (PNG RGBA alpha channel)
plus overlays_contact_sheet.jpg in
KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN/03_ANIMACIONES_MOV/.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
HTML_PATH = WORK_DIR / "preview_motion_graphics_ney_en.html"
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN"
ANIMS_DIR = KIT_DIR / "03_ANIMACIONES_MOV"
PREVIEWS_DIR = ANIMS_DIR / "previews_png"
OVERLAYS_MANIFEST = WORK_DIR / "overlays_manifest.json"
FFMPEG_BIN = shutil.which("ffmpeg") or "ffmpeg"

CHROME_PATHS = [
    pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    pathlib.Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

SCENES_META = [
    {"idx": 0,  "start_sec":   9.80, "duration":  6.0, "peak_t": 3.0, "mov_name": "anim_01_SEG_010_(0m10s)_HERO_CHRISTMAS_WASTELAND_en.mov"},
    {"idx": 1,  "start_sec":  16.20, "duration":  8.6, "peak_t": 4.3, "mov_name": "anim_02_SEG_016_(0m16s)_ACT1_WINTER_SIGNAL_en.mov"},
    {"idx": 2,  "start_sec":  25.50, "duration":  9.0, "peak_t": 4.5, "mov_name": "anim_03_SEG_025_(0m25s)_LT02_600_VOICES_en.mov"},
    {"idx": 3,  "start_sec":  45.50, "duration":  9.0, "peak_t": 4.5, "mov_name": "anim_04_SEG_045_(0m45s)_ACT2_MEET_NICHOLAS_en.mov"},
    {"idx": 4,  "start_sec":  66.80, "duration":  8.7, "peak_t": 4.3, "mov_name": "anim_05_SEG_067_(1m07s)_SPARK1_THOMAS_en.mov"},
    {"idx": 5,  "start_sec":  85.50, "duration":  9.0, "peak_t": 4.5, "mov_name": "anim_06_SEG_085_(1m25s)_SPARK2_MATTHEW_en.mov"},
    {"idx": 6,  "start_sec": 104.40, "duration":  8.0, "peak_t": 4.0, "mov_name": "anim_07_SEG_104_(1m44s)_SPARK3_MIDNIGHT_TRUCE_en.mov"},
    {"idx": 7,  "start_sec": 113.20, "duration": 10.0, "peak_t": 5.0, "mov_name": "anim_08_SEG_113_(1m53s)_LT07_ZERO_VIOLENCE_en.mov"},
    {"idx": 8,  "start_sec": 124.50, "duration":  9.0, "peak_t": 4.5, "mov_name": "anim_09_SEG_124_(2m04s)_FINALE_DIAMOND_CITY_en.mov"},
    {"idx": 9,  "start_sec": 134.20, "duration":  9.2, "peak_t": 4.6, "mov_name": "anim_10_SEG_134_(2m14s)_LT09_COMPATIBILITY_en.mov"},
    {"idx": 10, "start_sec": 144.00, "duration":  6.0, "peak_t": 3.0, "mov_name": "anim_11_SEG_144_(2m24s)_ENDCARD_PORTAL_en.mov"},
]


def find_browser_exe() -> str | None:
    for p in CHROME_PATHS:
        if p.exists():
            return str(p)
    return None


async def render_single_scene(browser, scene: dict, fps: int = 30) -> str:
    idx = scene["idx"]
    dur = scene["duration"]
    peak_t = scene["peak_t"]
    mov_name = scene["mov_name"]
    total_frames = int(round(dur * fps))

    mov_path = ANIMS_DIR / mov_name
    png_preview = PREVIEWS_DIR / (mov_path.stem + "_preview.png")

    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=2,
    )
    page = await context.new_page()
    file_url = HTML_PATH.as_uri() + f"?export=1&scene={idx + 1}"
    await page.goto(file_url, wait_until="load")

    await page.evaluate(f"window.renderAtTime({idx}, {peak_t})")
    await page.screenshot(path=str(png_preview), type="png", omit_background=True)

    cmd = [
        FFMPEG_BIN, "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
        "-c:v", "png", "-compression_level", "1", "-pix_fmt", "rgba",
        str(mov_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    t0 = time.time()
    for fi in range(total_frames):
        t_sec = fi / float(fps)
        await page.evaluate(f"window.renderAtTime({idx}, {t_sec:.5f})")
        png_bytes = await page.screenshot(type="png", omit_background=True)
        proc.stdin.write(png_bytes)

    proc.stdin.close()
    ret = proc.wait()
    await context.close()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed on {mov_name} (rc={ret})")

    mb = mov_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] {mov_name} (4K 3840x2160, {total_frames} frames @ {fps}fps, {mb:.1f} MB in {time.time() - t0:.1f}s)")
    return str(png_preview)


def build_previews_contact_sheet(preview_paths: list[str]) -> pathlib.Path:
    tw, th = 640, 360
    cols = 3
    rows = (len(preview_paths) + cols - 1) // cols
    grid = Image.new("RGB", (cols * tw, rows * th), (10, 14, 20))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
    for i, pp in enumerate(sorted(preview_paths)):
        im = Image.open(pp).convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
        bg = Image.new("RGBA", (tw, th), (14, 21, 30, 255))
        comp = Image.alpha_composite(bg, im).convert("RGB")
        r, c = divmod(i, cols)
        x, y = c * tw, r * th
        grid.paste(comp, (x, y))
        draw.rectangle([x + 4, y + 4, x + 280, y + 28], fill=(10, 14, 20))
        draw.text((x + 8, y + 7), f"OVERLAY {i + 1:02d} (t={SCENES_META[i]['start_sec']:.1f}s)", fill=(242, 184, 75), font=font)
    out_sheet = ANIMS_DIR / "overlays_contact_sheet.jpg"
    grid.save(out_sheet, quality=88)
    print(f"  [GRID] {out_sheet}")
    return out_sheet


async def main_async(fps: int = 30, concurrency: int = 4, only_idxs: set[int] | None = None) -> None:
    ANIMS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    targets = [sc for sc in SCENES_META if not only_idxs or (sc["idx"] + 1) in only_idxs]
    print(f"=== Rendering {len(targets)} Transparent 4K (3840x2160) .MOV Overlays -> {ANIMS_DIR} ===")
    t0 = time.time()
    sem = asyncio.Semaphore(concurrency)
    exe = find_browser_exe()

    async with async_playwright() as p:
        if exe:
            browser = await p.chromium.launch(executable_path=exe, headless=True)
        else:
            browser = await p.chromium.launch(channel="chrome")

        async def worker(sc: dict) -> str:
            async with sem:
                return await render_single_scene(browser, sc, fps=fps)

        await asyncio.gather(*(worker(sc) for sc in targets))
        await browser.close()

    all_previews = [str(PREVIEWS_DIR / (pathlib.Path(sc["mov_name"]).stem + "_preview.png")) for sc in SCENES_META]
    build_previews_contact_sheet(all_previews)
    manifest_items = [
        {**sc, "mov_path": str(ANIMS_DIR / sc["mov_name"]), "end_sec": round(sc["start_sec"] + sc["duration"], 3)}
        for sc in SCENES_META
    ]
    OVERLAYS_MANIFEST.write_text(json.dumps(manifest_items, indent=2), encoding="utf-8")
    print(f"=== Finished {len(targets)} 4K .MOV Overlays in {time.time() - t0:.1f}s ===")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Comma-separated 1-based scene indices to re-render")
    args = ap.parse_args()
    only = {int(x.strip()) for x in args.only.split(",") if x.strip()} if args.only else None
    asyncio.run(main_async(only_idxs=only))
