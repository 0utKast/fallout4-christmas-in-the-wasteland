# -*- coding: utf-8 -*-
"""
extract_ney_clips.py
====================
Extracts 16 native 4K UHD (3840x2160 @ 30fps) clips summing to 150.0s from the
complete English playthrough of Christmas in the Wasteland, writes both muted
(02_CLIPS_VIDEO) and game-audio (02_CLIPS_VIDEO_CON_AUDIO_JUEGO) sets, saves
clips_manifest.json, and builds audit_clips_start_mid_end.jpg for visual QA.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN"
MUTED_DIR = KIT_DIR / "02_CLIPS_VIDEO"
AUDIO_CLIP_DIR = KIT_DIR / "02_CLIPS_VIDEO_CON_AUDIO_JUEGO"
MANIFEST_PATH = WORK_DIR / "clips_manifest.json"
AUDIT_JPG = WORK_DIR / "audit_clips_start_mid_end.jpg"

SOURCE_VIDEO = pathlib.Path(r"C:\Users\educa\Documents\Bandicam\Fallout4 2026-12-13 07-58-47-613.mp4")
FFMPEG_BIN = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE_BIN = shutil.which("ffprobe") or "ffprobe"

WIDTH = 3840
HEIGHT = 2160
FPS = 30

CLIPS_SPEC = [
    (1,  "clip_01_[000s-010s]_cold_open_clara_tree.mp4",          0.0,  10.0, 178.0, "Night approach to the lone glowing Christmas tree above Clara's cellar"),
    (2,  "clip_02_[010s-016s]_hero_diamond_city_xmas.mp4",       10.0,  16.0, 1695.0, "Hero title reveal over Diamond City festive Christmas market"),
    (3,  "clip_03_[016s-025s]_prologue_winter_signal.mp4",       16.0,  25.0, 72.0, "Sanctuary Hills & Pip-Boy tuning into the 104.7 MHz Winter Signal"),
    (4,  "clip_04_[025s-035s]_act1_clara_cellar.mp4",            25.0,  35.0, 215.0, "Act I: Inside Clara Buci's cozy underground cellar"),
    (5,  "clip_05_[035s-045s]_act1_tree_and_holotape.mp4",       35.0,  45.0, 358.0, "Act I: Repairing the ham radio, lighting Clara's tree & Mother's tape"),
    (6,  "clip_06_[045s-055s]_act2_campfire_approach.mp4",       45.0,  55.0, 516.0, "Act II: Following 106.3 MHz through the dark hills to Nicholas's campfire"),
    (7,  "clip_07_[055s-066s]_act2_nicholas_closeup.mp4",        55.0,  66.0, 1091.0, "Act II: Close-up of Nicholas (Santa Claus) beside the campfire"),
    (8,  "clip_08_[066s-076s]_spark1_thomas_stand.mp4",          66.0,  76.0, 673.0, "Spark 1: Approaching Thomas's lamplit roadside water stand"),
    (9,  "clip_09_[076s-085s]_spark1_thomas_pump.mp4",           76.0,  85.0, 742.0, "Spark 1: Thomas's wooden sign & repaired water pump"),
    (10, "clip_10_[085s-095s]_spark2_matthew_workshop.mp4",      85.0,  95.0, 866.0, "Spark 2: Matthew's lamplit toy workshop and repaired stuffed toys"),
    (11, "clip_11_[095s-104s]_spark2_music_box.mp4",             95.0, 104.0, 961.0, "Spark 2: Restoring the starlight wind-up music box at Matthew's bench"),
    (12, "clip_12_[104s-113s]_spark3_dawn_overpass.mp4",        104.0, 113.0, 1202.0, "Spark 3: Golden dawn run along the Commonwealth overpass"),
    (13, "clip_13_[113s-124s]_spark3_midnight_truce.mp4",       113.0, 124.0, 1357.0, "Spark 3: Caleb, Martha, Nicholas & the Midnight Truce gathering"),
    (14, "clip_14_[124s-134s]_finale_dc_christmas_market.mp4",  124.0, 134.0, 1545.0, "Finale: Diamond City Market transformed with Christmas lights and garlands"),
    (15, "clip_15_[134s-144s]_finale_santa_smile_gathering.mp4",134.0, 144.0, 1581.5, "Finale: Nicholas smiling close-up & reunited Wasteland companions"),
    (16, "clip_16_[144s-150s]_endcard_dc_panoramic.mp4",        144.0, 150.0, 1715.0, "End Card: Panoramic Diamond City Christmas square with Santa"),
]


def detect_nvenc() -> bool:
    try:
        res = subprocess.run([FFMPEG_BIN, "-hide_banner", "-encoders"], capture_output=True, text=True, check=True)
        return "h264_nvenc" in res.stdout
    except Exception:
        return False


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (r"C:\Windows\Fonts\consolab.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def extract_clip(
    idx: int,
    filename: str,
    t0: float,
    t1: float,
    src_start: float,
    desc: str,
    use_nvenc: bool,
) -> dict:
    dur = round(t1 - t0, 3)
    muted_path = MUTED_DIR / filename
    audio_path = AUDIO_CLIP_DIR / filename

    v_enc = (
        ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "16", "-b:v", "0", "-maxrate", "60M", "-bufsize", "120M"]
        if use_nvenc
        else ["-c:v", "libx264", "-preset", "medium", "-crf", "17"]
    )

    vf_parts = [f"scale={WIDTH}:{HEIGHT}:flags=lanczos", f"fps={FPS}", "format=yuv420p"]
    if idx == 1:
        vf_parts.append("fade=t=in:st=0:d=0.25")
    if idx == 16:
        fade_st = max(0.0, dur - 0.5)
        vf_parts.append(f"fade=t=out:st={fade_st:.3f}:d=0.50")
    vf = ",".join(vf_parts)

    # Muted clip
    subprocess.run(
        [
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{src_start:.3f}",
            "-i", str(SOURCE_VIDEO),
            "-t", f"{dur:.3f}",
            "-vf", vf,
            *v_enc,
            "-an",
            "-movflags", "+faststart",
            str(muted_path),
        ],
        check=True,
    )

    # Game-audio clip (stream copy video from muted + audio slice from source)
    af_parts = []
    if idx == 1:
        af_parts.append("afade=t=in:st=0:d=0.25")
    if idx == 16:
        fade_st = max(0.0, dur - 0.5)
        af_parts.append(f"afade=t=out:st={fade_st:.3f}:d=0.50")
    af = ",".join(af_parts) if af_parts else "anull"

    subprocess.run(
        [
            FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(muted_path),
            "-ss", f"{src_start:.3f}",
            "-t", f"{dur:.3f}",
            "-i", str(SOURCE_VIDEO),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-af", af,
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
            "-shortest",
            "-movflags", "+faststart",
            str(audio_path),
        ],
        check=True,
    )

    mb = muted_path.stat().st_size / (1024 * 1024)
    print(f"  [OK] Clip {idx:02d}/16 ({dur:4.1f}s @ src={src_start:6.1f}s, {mb:5.1f} MB) -> {filename}")
    return {
        "idx": idx,
        "filename": filename,
        "t0": t0,
        "t1": t1,
        "target_dur": dur,
        "src_start": src_start,
        "muted_path": str(muted_path),
        "audio_path": str(audio_path),
        "desc": desc,
    }


def build_audit_grid(clips: list[dict]) -> None:
    tw, th = 640, 360
    cols = 3
    rows = len(clips)
    grid = Image.new("RGB", (cols * tw, rows * th), (12, 14, 18))
    draw = ImageDraw.Draw(grid)
    font = get_font(20)

    with tempfile.TemporaryDirectory(prefix="ney_clip_qa_") as tmp:
        tmp_dir = pathlib.Path(tmp)
        for r, c in enumerate(clips):
            dur = float(c["target_dur"])
            samples = [
                ("START", 0.2),
                ("MID", dur * 0.5),
                ("END", max(0.3, dur - 0.6)),
            ]
            for col_i, (tag, ts) in enumerate(samples):
                png = tmp_dir / f"c{c['idx']:02d}_{tag}.png"
                subprocess.run(
                    [
                        FFMPEG_BIN, "-y", "-loglevel", "error",
                        "-ss", f"{ts:.3f}",
                        "-i", c["muted_path"],
                        "-frames:v", "1",
                        "-vf", f"scale={tw}:{th}",
                        str(png),
                    ],
                    check=True,
                )
                if not png.exists():
                    subprocess.run(
                        [
                            FFMPEG_BIN, "-y", "-loglevel", "error",
                            "-sseof", "-0.6",
                            "-i", c["muted_path"],
                            "-frames:v", "1",
                            "-vf", f"scale={tw}:{th}",
                            str(png),
                        ],
                        check=True,
                    )
                with Image.open(png) as im:
                    x0, y0 = col_i * tw, r * th
                    grid.paste(im.convert("RGB"), (x0, y0))
                lbl = f"C{c['idx']:02d} {tag} (src={c['src_start']+ts:.1f}s | tl={c['t0']+ts:.1f}s)"
                bbox = draw.textbbox((0, 0), lbl, font=font)
                draw.rectangle([x0 + 6, y0 + 6, x0 + 18 + (bbox[2] - bbox[0]), y0 + 14 + (bbox[3] - bbox[1])], fill=(0, 0, 0))
                draw.text((x0 + 12, y0 + 9), lbl, fill=(255, 224, 102), font=font)

    grid.save(AUDIT_JPG, format="JPEG", quality=88)
    print(f"[AUDIT] Saved Start/Mid/End QA grid -> {AUDIT_JPG}")


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", type=int, help="Re-extract only these clip indices (1..16)")
    ap.add_argument("--only-audit", action="store_true", help="Only rebuild audit_clips_start_mid_end.jpg from existing clips")
    args = ap.parse_args()

    if not SOURCE_VIDEO.is_file():
        raise FileNotFoundError(f"Missing source recording: {SOURCE_VIDEO}")
    MUTED_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_CLIP_DIR.mkdir(parents=True, exist_ok=True)

    if args.only_audit and MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        build_audit_grid(manifest["clips"])
        return

    use_nvenc = detect_nvenc()
    only_set = set(args.only) if args.only else None
    print(f"=== Extracting Native 4K Clips ({WIDTH}x{HEIGHT} @ {FPS}fps, NVENC={use_nvenc}) ===")
    t0 = time.time()
    existing = {}
    if MANIFEST_PATH.is_file():
        for c in json.loads(MANIFEST_PATH.read_text(encoding="utf-8")).get("clips", []):
            existing[c["idx"]] = c

    clips = []
    for spec in CLIPS_SPEC:
        idx = spec[0]
        if only_set and idx not in only_set and idx in existing:
            clips.append(existing[idx])
        else:
            clips.append(extract_clip(*spec, use_nvenc=use_nvenc))

    manifest = {
        "total_sec": 150.0,
        "width": WIDTH,
        "height": HEIGHT,
        "fps": FPS,
        "source_video": str(SOURCE_VIDEO),
        "clips": clips,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST] Saved {MANIFEST_PATH} (16 clips, {sum(c['target_dur'] for c in clips):.1f}s total in {time.time() - t0:.1f}s)")
    build_audit_grid(clips)


if __name__ == "__main__":
    main()
