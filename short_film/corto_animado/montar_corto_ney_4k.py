# -*- coding: utf-8 -*-
"""
montar_corto_ney_4k.py — Ensamblador Maestro 4K UHD (3840x2160 @ 24 fps, ES & EN)
del Cortometraje Animado en 4 Actos «NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND».

Combina por cada Acto y en el Corto Completo continuo:
  - Tomas Flow 4K (`03_CLIPS_FLOW_4K/Sxx_4k.mp4`) si están disponibles, o animación
    cinematográfica Ken Burns 24 fps fluida desde los Keyframes 16:9 (`01_KEYFRAMES_16x9/`)
    con partículas cálidas/invernales y reescalado Lanczos a 4K UHD (`3840x2160`).
  - 10 insertos reales 4K de gameplay de Fallout 4 desde Bandicam con insignia discreta.
  - Voces reales ElevenLabs ES y EN (`04_AUDIO_MASTER/voices_{es,en}/`) con el reparto oficial.
  - Banda sonora navideña ElevenLabs (3 temas) + Noche de Paz del mod + SFX + ducking suave.
  - Cartelas 4K UHD y subtítulos `.ass` quemados de alta legibilidad + capítulos MP4 embebidos.
  - Metadatos YouTube Studio ES/EN (sin `<` ni `>`, con `https://videotutoriales.com/`) y hojas QA 4x4.

Uso:
  python corto_animado_production/montar_corto_ney_4k.py --lang both --act all
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfiltfilt

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import (  # noqa: E402
    CORTO_DIR,
    MOD_SFX_ES_DIR,
    MUSIC_DIR,
    PORTAL_URL,
    SFX_DIR,
    VIDEO_MAIN,
)

MASTER_JSON = CORTO_DIR / "storyboard_corto_ney_master.json"
KEYFRAMES_DIR = CORTO_DIR / "01_KEYFRAMES_16x9"
QA_DIR = CORTO_DIR / "02_QA_SHEETS"
FLOW_DIR = CORTO_DIR / "03_CLIPS_FLOW"
FLOW_4K_DIR = CORTO_DIR / "03_CLIPS_FLOW_4K"
AUDIO_DIR = CORTO_DIR / "04_AUDIO_MASTER"
RENDER_DIR = CORTO_DIR / "05_RENDER_4K"
WORK_TMP = CORTO_DIR / "_build_4k_tmp"

W_4K, H_4K = 3840, 2160
W_KB, H_KB = 1920, 1080
FPS = 24
SAMPLE_RATE = 48000

COL_BG = (12, 13, 19, 255)
COL_GOLD = (240, 185, 74, 255)
COL_CRIMSON = (200, 62, 55, 255)
COL_CREAM = (244, 238, 226, 255)
COL_MUTED = (188, 178, 162, 235)


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDERR:\n{res.stderr[-2500:]}")


def ffprobe_video_info(path: Path) -> tuple[int, int, float, str]:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration,size",
            "-of", "json", str(path),
        ],
        text=True,
    )
    info = json.loads(raw)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    dur = float(info["format"]["duration"])
    desc = f"{v.get('width')}x{v.get('height')} @ {v.get('r_frame_rate')} | {dur:.2f}s | a={a.get('codec_name')} {a.get('sample_rate')}Hz/{a.get('channels')}ch"
    return int(v.get("width", 0)), int(v.get("height", 0)), dur, desc


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / name), size=size)
    except Exception:
        return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size=size)


def decode_audio_stereo_f32(path: Path, t0: float | None = None, t1: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if t0 is not None:
        cmd.extend(["-ss", f"{t0:.4f}"])
    if t1 is not None:
        cmd.extend(["-to", f"{t1:.4f}"])
    cmd.extend(["-i", str(path), "-vn", "-ar", str(SAMPLE_RATE), "-ac", "2", "-f", "f32le", "-"])
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    if arr.size == 0:
        return np.zeros((int(0.5 * SAMPLE_RATE), 2), dtype=np.float32)
    return arr.reshape(-1, 2).copy()


def apply_voice_clarity(samples: np.ndarray) -> np.ndarray:
    if samples.shape[0] < 128:
        return samples
    sos = butter(2, [90.0, 8200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    filt = np.zeros_like(samples)
    for ch in range(2):
        filt[:, ch] = sosfiltfilt(sos, samples[:, ch]).astype(np.float32)
    return (0.76 * samples + 0.24 * filt).astype(np.float32)


def draw_4k_slates(asset_dir: Path, master: dict[str, Any], lang: str) -> dict[str, Path]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    is_es = lang == "es"
    paths: dict[str, Path] = {}

    f_tag = _font("bahnschrift.ttf", 46)
    f_title = _font("georgia.ttf", 122)
    f_sub = _font("bahnschrift.ttf", 54)
    f_body = _font("segoeui.ttf", 44)
    f_small = _font("consolab.ttf", 36)

    def base_canvas(border_col: tuple[int, int, int, int] = COL_GOLD) -> Image.Image:
        im = Image.new("RGBA", (W_4K, H_4K), COL_BG)
        d = ImageDraw.Draw(im)
        # Subtle radial warmth in center
        d.rectangle([180, 140, W_4K - 180, H_4K - 140], outline=(240, 185, 74, 95), width=4)
        d.rectangle([208, 168, W_4K - 208, H_4K - 168], outline=(200, 62, 55, 80), width=2)
        d.line([(180, 140), (560, 140)], fill=border_col, width=10)
        d.line([(180, 140), (180, 420)], fill=border_col, width=10)
        d.line([(W_4K - 560, H_4K - 140), (W_4K - 180, H_4K - 140)], fill=COL_CRIMSON, width=10)
        d.line([(W_4K - 180, H_4K - 420), (W_4K - 180, H_4K - 140)], fill=COL_CRIMSON, width=10)
        # Twinkling snow stars
        rng = np.random.default_rng(2026)
        for _ in range(55):
            sx, sy = int(rng.integers(260, W_4K - 260)), int(rng.integers(220, H_4K - 220))
            r = int(rng.integers(2, 6))
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(248, 228, 186, int(rng.integers(45, 130))))
        return im

    def center_text(d: ImageDraw.ImageDraw, y: int, txt: str, font: ImageFont.FreeTypeFont, fill: Any) -> None:
        w = d.textlength(txt, font=font)
        d.text(((W_4K - w) / 2.0, y), txt, font=font, fill=fill)

    # 1. Opening Slate
    p_open = asset_dir / f"slate_open_{lang}.png"
    im = base_canvas()
    d = ImageDraw.Draw(im)
    center_text(d, 560, "FALLOUT 4 · CORTOMETRAJE ANIMADO 4K" if is_es else "FALLOUT 4 · 4K ANIMATED SHORT FILM", f_tag, COL_CRIMSON)
    center_text(d, 720, "NAVIDAD EN EL YERMO" if is_es else "CHRISTMAS IN THE WASTELAND", f_title, COL_GOLD)
    center_text(d, 930, "Una historia de esperanza sin derramar sangre" if is_es else "A non-violent holiday tale across the Commonwealth", f_sub, COL_CREAM)
    center_text(d, 1180, "4 ACTOS  ·  104.7 MHz \u2192 DIAMOND CITY  ·  EDICIÓN BILINGÜE" if is_es else "4 ACTS  ·  104.7 MHz \u2192 DIAMOND CITY  ·  BILINGUAL EDITION", f_body, COL_MUTED)
    center_text(d, 1780, f"{PORTAL_URL}   ·   FALLOUT 4 1.10.163 + NEXT-GEN · 0 CC · OPEN PERMISSIONS", f_small, COL_GOLD)
    im.save(p_open)
    paths["open"] = p_open

    # 2. Per-Act Slates
    for act_num in (1, 2, 3, 4):
        meta = master["acts"][str(act_num)]
        p_act = asset_dir / f"slate_act{act_num}_{lang}.png"
        im = base_canvas()
        d = ImageDraw.Draw(im)
        center_text(d, 760, f"CAPÍTULO {act_num} DE 4" if is_es else f"CHAPTER {act_num} OF 4", f_tag, COL_CRIMSON)
        center_text(d, 870, meta["title_es"] if is_es else meta["title_en"], _font("georgia.ttf", 84), COL_GOLD)
        center_text(d, 1040, meta["subtitle_es"] if is_es else meta["subtitle_en"], f_sub, COL_CREAM)
        center_text(d, 1800, PORTAL_URL, f_small, COL_MUTED)
        im.save(p_act)
        paths[f"act{act_num}"] = p_act

    # 3. Grand Finale End Slate
    p_end = asset_dir / f"slate_end_{lang}.png"
    im = base_canvas()
    d = ImageDraw.Draw(im)
    center_text(d, 560, "FIN DEL CORTOMETRAJE" if is_es else "END OF SHORT FILM", f_tag, COL_CRIMSON)
    center_text(d, 700, "FELIZ NAVIDAD, VIAJERO" if is_es else "MERRY CHRISTMAS, TRAVELER", f_title, COL_GOLD)
    center_text(d, 910, "«Mientras alguien cuide una chispa, habrá camino a casa.» — N." if is_es else "\"As long as someone tends a spark, there's a road home.\" — N.", f_sub, COL_CREAM)
    center_text(d, 1180, "Descarga gratuita del mod + Cómic de 32 páginas en:" if is_es else "Free mod download + 32-page graphic novel at:", f_body, COL_MUTED)
    center_text(d, 1280, PORTAL_URL, _font("bahnschrift.ttf", 74), COL_GOLD)
    center_text(d, 1520, "Compatible 1.10.163 y Next-Gen · Cero Creation Club · 100% Open Permissions" if is_es else "Supports 1.10.163 & Next-Gen · Zero Creation Club · 100% Open Permissions", f_small, COL_MUTED)
    im.save(p_end)
    paths["end"] = p_end
    return paths


def render_slate_mp4(png_path: Path, dur_s: float, out_mp4: Path, fade_in: float = 0.5, fade_out: float = 0.5) -> None:
    if out_mp4.is_file() and out_mp4.stat().st_size > 20000:
        return
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    fade_out_st = max(0.0, dur_s - fade_out)
    vf = f"format=yuv420p,fade=t=in:st=0:d={fade_in:.2f},fade=t=out:st={fade_out_st:.2f}:d={fade_out:.2f}"
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", str(png_path),
        "-t", f"{dur_s:.3f}",
        "-vf", vf,
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "28M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])


def _ease_in_out(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def find_flow_clip(sid: str, act_num: int, lang: str | None = None) -> Path | None:
    candidates: list[Path] = []
    if lang:
        candidates.append(FLOW_4K_DIR / f"{sid}_lipsync_{lang}_4k.mp4")
    candidates.extend([
        FLOW_4K_DIR / f"{sid}_4k.mp4",
        FLOW_DIR / f"A{act_num}_{sid.lower()}.mp4",
        FLOW_DIR / f"{sid}.mp4",
    ])
    return next((c for c in candidates if c.is_file()), None)


def render_animated_shot_4k(
    sh: dict[str, Any],
    dur_s: float,
    out_mp4: Path,
    flow_clip: Path | None = None,
    pts_factor: float = 1.0,
    lang: str | None = None,
) -> None:
    """Use Google Flow Veo clip if present, otherwise render crisp 4K animated Ken Burns + dual-keyframe blend."""
    sid = sh["shot_id"]
    act_num = sh["act_num"]
    if flow_clip is None:
        flow_clip = find_flow_clip(sid, act_num, lang=lang)

    if flow_clip is not None:
        src_w, src_h, src_dur, _ = ffprobe_video_info(flow_clip)
        is_already_4k = (src_w == W_4K and src_h == H_4K)
        vf_parts: list[str] = []
        if abs(pts_factor - 1.0) >= 0.005:
            vf_parts.append(f"setpts={pts_factor:.6f}*PTS")
        if not is_already_4k:
            vf_parts.append(f"scale={W_4K}:{H_4K}:flags=lanczos")
        vf_parts.extend([
            f"fps={FPS}",
            "format=yuv420p",
            "fade=t=in:st=0:d=0.35",
            f"fade=t=out:st={max(0.0, dur_s - 0.35):.3f}:d=0.35",
        ])
        vf = ",".join(vf_parts)
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(flow_clip),
            "-t", f"{dur_s:.3f}", "-vf", vf, "-an",
            "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "34M",
            "-pix_fmt", "yuv420p", str(out_mp4),
        ])
        return

    # High-craft smooth sub-pixel Ken Burns animation at 1920x1080 piped to FFmpeg 4K Lanczos NVENC
    p_start = KEYFRAMES_DIR / f"{sid}.png"
    p_end = KEYFRAMES_DIR / f"{sid}_end.png"
    img1 = cv2.imread(str(p_start), cv2.IMREAD_COLOR)
    if img1 is None:
        raise FileNotFoundError(f"Missing start keyframe: {p_start}")
    img1 = cv2.resize(img1, (W_KB, H_KB), interpolation=cv2.INTER_LANCZOS4)
    img2 = None
    if p_end.is_file():
        img2 = cv2.imread(str(p_end), cv2.IMREAD_COLOR)
        if img2 is not None:
            img2 = cv2.resize(img2, (W_KB, H_KB), interpolation=cv2.INTER_LANCZOS4)

    n_frames = max(int(round(dur_s * FPS)), 24)
    motion = sh.get("cam_motion", "push_in")

    # Gentle snow/warm ember particles anchored per shot seed
    rng = np.random.default_rng(int(sh["seed"]))
    n_parts = 38
    px = rng.uniform(0, W_KB, n_parts)
    py = rng.uniform(0, H_KB, n_parts)
    pvx = rng.uniform(-14.0, 14.0, n_parts) / FPS
    pvy = rng.uniform(18.0, 42.0, n_parts) / FPS
    prad = rng.integers(1, 4, n_parts)
    is_warm = act_num in (1, 4) or "campfire" in sh.get("scene_hint", "").lower() or sh["act_num"] == 3 and sid in ("S18", "S19", "S23")
    pcol = (195, 228, 255) if is_warm else (245, 240, 232)

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W_KB}x{H_KB}", "-r", str(FPS),
        "-i", "-",
        "-vf", f"scale={W_4K}:{H_4K}:flags=lanczos,fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, dur_s - 0.35):.3f}:d=0.35,format=yuv420p",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "34M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for fi in range(n_frames):
            t = fi / max(1, n_frames - 1)
            e = _ease_in_out(t)
            if motion == "push_in":
                sc = 1.0 + 0.085 * e
                tx, ty = 0.0, 0.0
            elif motion == "pull_out":
                sc = 1.095 - 0.085 * e
                tx, ty = 0.0, 0.0
            elif motion == "pan_right":
                sc = 1.08
                tx = -55.0 + 110.0 * e
                ty = 0.0
            elif motion == "pan_left":
                sc = 1.08
                tx = 55.0 - 110.0 * e
                ty = 0.0
            else:
                sc = 1.02 + 0.03 * e
                tx, ty = 12.0 * (e - 0.5), 0.0

            cx, cy = W_KB * 0.5 + tx, H_KB * 0.5 + ty
            M = np.array([
                [sc, 0.0, W_KB * 0.5 - cx * sc],
                [0.0, sc, H_KB * 0.5 - cy * sc],
            ], dtype=np.float32)

            if img2 is not None and t >= 0.38:
                alpha = _ease_in_out(min(1.0, (t - 0.38) / 0.24))
                blended = cv2.addWeighted(img1, 1.0 - alpha, img2, alpha, 0.0)
            else:
                blended = img1

            frame = cv2.warpAffine(blended, M, (W_KB, H_KB), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
            # Subtle floating winter snow / amber dust
            for k in range(n_parts):
                xk = int((px[k] + pvx[k] * fi) % W_KB)
                yk = int((py[k] + pvy[k] * fi) % H_KB)
                cv2.circle(frame, (xk, yk), int(prad[k]), pcol, -1, lineType=cv2.LINE_AA)

            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg KenBurns render failed for {sid} (exit={rc})")


def render_gameplay_insert_4k(gp: dict[str, Any], badge_text: str, out_mp4: Path, badge_png: Path) -> None:
    if out_mp4.is_file() and out_mp4.stat().st_size > 50000:
        return
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    # Create corner festive badge RGBA
    im = Image.new("RGBA", (1100, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 12, 1080, 104], radius=18, fill=(14, 15, 22, 210), outline=COL_GOLD, width=3)
    d.ellipse([30, 42, 62, 74], fill=COL_CRIMSON)
    d.text((84, 34), badge_text, font=_font("bahnschrift.ttf", 44), fill=COL_GOLD)
    im.save(badge_png)

    dur = float(gp["dur_s"])
    st = float(gp["start_s"])
    fade_out_st = max(0.0, dur - 0.40)
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", f"{st:.3f}", "-t", f"{dur:.3f}", "-i", str(VIDEO_MAIN),
        "-i", str(badge_png),
        "-filter_complex",
        f"[0:v]scale={W_4K}:{H_4K}:flags=lanczos,fps={FPS},fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_st:.2f}:d=0.40[v0];"
        f"[v0][1:v]overlay=90:82:format=auto,format=yuv420p[vout]",
        "-map", "[vout]", "-an",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "17", "-b:v", "34M",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        str(out_mp4),
    ])


def _wrap_ass_text(txt: str, max_chars: int = 62) -> str:
    words = txt.split()
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        if sum(len(x) for x in cur) + len(cur) + len(w) > max_chars and cur:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return "\\N".join(lines[:3])


def _fmt_ass_time(sec: float) -> str:
    cs_total = max(0, int(round(sec * 100.0)))
    h, rem = divmod(cs_total, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass_subtitles(events: list[dict[str, Any]], out_ass: Path) -> None:
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Nicholas,Georgia,78,&H0064D2FF,&H00FFFFFF,&H00121010,&HA00A0A10,-1,0,0,0,100,100,0,0,1,4,2,2,240,240,115,1
Style: Cast,Segoe UI,76,&H00F2F4F8,&H00FFFFFF,&H00121010,&HA00A0A10,-1,0,0,0,100,100,0,0,1,4,2,2,240,240,115,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [hdr]
    for ev in events:
        style = "Nicholas" if ev["speaker"] == "nicholas" else "Cast"
        spk_lbl = ev["speaker_label"]
        body = _wrap_ass_text(f"{spk_lbl}: {ev['text']}")
        lines.append(
            f"Dialogue: 0,{_fmt_ass_time(ev['t0'])},{_fmt_ass_time(ev['t1'])},{style},,0,0,0,,{body}\n"
        )
    out_ass.write_text("".join(lines), encoding="utf-8")


def _speaker_display(spk: str, lang: str) -> str:
    es_map = {
        "nicholas": "Nicolás",
        "clara": "Clara Buci",
        "player": "Viajero 111",
        "thomas": "Tomás",
        "matthew": "Mateo",
        "caleb": "Caleb",
        "martha": "Marta",
    }
    en_map = {
        "nicholas": "Nicholas",
        "clara": "Clara Buci",
        "player": "Sole Survivor",
        "thomas": "Thomas",
        "matthew": "Matthew",
        "caleb": "Caleb",
        "martha": "Martha",
    }
    return (es_map if lang == "es" else en_map).get(spk, spk.title())


def build_act(
    act_num: int,
    master: dict[str, Any],
    manifest: dict[str, Any],
    slates: dict[str, Path],
    lang: str,
    force_shots: bool = False,
    gameplay_mode: str = "none",
) -> dict[str, Any]:
    meta = master["acts"][str(act_num)]
    act_shots = [s for s in master["shots"] if s["act_num"] == act_num]
    voice_by_id = {c["shot_id"]: c for c in manifest["clips"]}
    act_tmp = WORK_TMP / f"act{act_num}_{lang}"
    act_tmp.mkdir(parents=True, exist_ok=True)

    segments: list[Path] = []
    voice_events: list[dict[str, Any]] = []
    sfx_events: list[tuple[float, Path]] = []
    cur_t = 0.0

    # 1. Opening slate only on Act I + Chapter Slate on every Act
    if act_num == 1:
        seg_open = act_tmp / "00_slate_open.mp4"
        render_slate_mp4(slates["open"], 4.0, seg_open)
        segments.append(seg_open)
        cur_t += ffprobe_duration(seg_open)

    seg_chap = act_tmp / f"01_slate_act{act_num}.mp4"
    render_slate_mp4(slates[f"act{act_num}"], 3.5, seg_chap)
    segments.append(seg_chap)
    cur_t += ffprobe_duration(seg_chap)

    # 2. Shots + Optional 4K Gameplay Inserts
    for idx, sh in enumerate(act_shots):
        sid = sh["shot_id"]
        vinfo = voice_by_id[sid]
        vdur = float(vinfo["dur_s"])
        flow_clip = find_flow_clip(sid, act_num, lang=lang)
        ls_meta_path = FLOW_4K_DIR / f"{sid}_lipsync_{lang}_meta.json"

        if flow_clip is not None and flow_clip.name == f"{sid}_lipsync_{lang}_4k.mp4" and ls_meta_path.is_file():
            ls_meta = json.loads(ls_meta_path.read_text(encoding="utf-8"))
            pts_factor = 1.0
            shot_dur = ffprobe_duration(flow_clip)
            voice_offset = float(ls_meta["voice_offset_s"])
            clip_tag = f"ls_{lang}"
        elif flow_clip is not None:
            src_dur = max(1.0, ffprobe_duration(flow_clip))
            if vdur + 1.4 <= src_dur:
                pts_factor = 1.0
                shot_dur = min(src_dur, max(vdur + 2.0, min(src_dur, 10.5)))
                voice_offset = min(0.80, max(0.20, (shot_dur - vdur) * 0.35))
            else:
                target_dur = vdur + 0.85
                pts_factor = max(1.0, min(1.30, target_dur / src_dur))
                shot_dur = src_dur * pts_factor
                voice_offset = max(0.20, (shot_dur - vdur) * 0.40)
            clip_tag = "flow"
        else:
            pts_factor = 1.0
            shot_dur = max(7.5, vdur + 2.4)
            voice_offset = 0.90
            clip_tag = "kb"

        seg_shot = WORK_TMP / f"shot_4k_{sid}_{clip_tag}_{shot_dur:.2f}.mp4"
        if force_shots or not (seg_shot.is_file() and seg_shot.stat().st_size > 50000):
            print(f"  [SHOT {sid}] rendering 4K {clip_tag} clip ({shot_dur:.2f}s, pts={pts_factor:.3f}x, voice@{voice_offset:.2f}s)...")
            render_animated_shot_4k(sh, shot_dur, seg_shot, flow_clip=flow_clip, pts_factor=pts_factor, lang=lang)

        actual_dur = ffprobe_duration(seg_shot)
        t_voice = cur_t + voice_offset
        voice_events.append({
            "shot_id": sid,
            "speaker": sh["speaker"],
            "speaker_label": _speaker_display(sh["speaker"], lang),
            "wav": Path(vinfo["wav_file"]),
            "t0": t_voice,
            "t1": min(cur_t + actual_dur - 0.25, t_voice + vdur),
            "text": vinfo["text"],
        })
        if sh.get("sfx"):
            sfx_p = SFX_DIR / sh["sfx"] if (SFX_DIR / sh["sfx"]).is_file() else (SFX_DIR.parent / sh["sfx"])
            if sfx_p.is_file():
                sfx_events.append((cur_t + float(sh.get("sfx_offset_s", 0.5)), sfx_p))

        segments.append(seg_shot)
        cur_t += actual_dur

        if gameplay_mode == "all" and sh.get("gameplay"):
            gp = sh["gameplay"]
            lbl = gp["label_es"] if lang == "es" else gp["label_en"]
            seg_gp = act_tmp / f"gp_{sid}_{lang}.mp4"
            badge_png = act_tmp / f"badge_{sid}_{lang}.png"
            render_gameplay_insert_4k(gp, lbl, seg_gp, badge_png)
            segments.append(seg_gp)
            cur_t += ffprobe_duration(seg_gp)

    # 3. End Slate on Act IV
    if act_num == 4:
        seg_end = act_tmp / "99_slate_end.mp4"
        render_slate_mp4(slates["end"], 6.5, seg_end)
        segments.append(seg_end)
        cur_t += ffprobe_duration(seg_end)

    # 4. Concatenate silent video stream cleanly
    concat_txt = act_tmp / f"concat_act{act_num}_{lang}.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in segments), encoding="utf-8")
    silent_mp4 = act_tmp / f"silent_act{act_num}_{lang}.mp4"
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(silent_mp4),
    ])
    total_dur = ffprobe_duration(silent_mp4)
    n_samples = int(round(total_dur * SAMPLE_RATE))

    # 5. Build 48 kHz Audio Master (Voice + Ducking Music + SFX)
    voice_bus = np.zeros((n_samples, 2), dtype=np.float32)
    duck_env = np.ones(n_samples, dtype=np.float32)

    for ev in voice_events:
        samples = apply_voice_clarity(decode_audio_stereo_f32(ev["wav"]))
        s0 = int(round(ev["t0"] * SAMPLE_RATE))
        s1 = min(n_samples, s0 + samples.shape[0])
        if s1 > s0:
            voice_bus[s0:s1] += samples[: s1 - s0]
            # Smooth ducking window around voice
            d0 = max(0, s0 - int(0.35 * SAMPLE_RATE))
            d1 = min(n_samples, s1 + int(0.45 * SAMPLE_RATE))
            duck_env[d0:d1] = np.minimum(duck_env[d0:d1], 0.24)

    # Smooth duck envelope to prevent pumping
    win = int(0.18 * SAMPLE_RATE)
    if win > 3:
        kernel = np.ones(win, dtype=np.float32) / win
        duck_env = np.convolve(duck_env, kernel, mode="same").astype(np.float32)
        duck_env = np.clip(duck_env, 0.22, 1.0)

    music_path = MUSIC_DIR / meta["music_track"]
    music_src = decode_audio_stereo_f32(music_path)
    music_bus = np.zeros((n_samples, 2), dtype=np.float32)
    pos = 0
    while pos < n_samples:
        take = min(music_src.shape[0], n_samples - pos)
        music_bus[pos : pos + take] = music_src[:take]
        pos += take

    # Layer subtle Act IV Silent Night hymn beneath Diamond City scenes
    if act_num == 4:
        noche_xwm = MOD_SFX_ES_DIR / "NEY_DiamondCity_NocheDePaz.xwm"
        if noche_xwm.is_file():
            hymn = decode_audio_stereo_f32(noche_xwm)
            h_start = min(n_samples - 1, int(round(12.0 * SAMPLE_RATE)))
            take = min(hymn.shape[0], n_samples - h_start)
            if take > 0:
                music_bus[h_start : h_start + take] += hymn[:take] * 0.16

    music_bus = music_bus * (0.28 * duck_env[:, None])

    sfx_bus = np.zeros((n_samples, 2), dtype=np.float32)
    for st_s, sfx_path in sfx_events:
        arr = decode_audio_stereo_f32(sfx_path)
        s0 = max(0, int(round(st_s * SAMPLE_RATE)))
        s1 = min(n_samples, s0 + arr.shape[0])
        if s1 > s0:
            sfx_bus[s0:s1] += arr[: s1 - s0] * 0.42

    master = voice_bus + music_bus + sfx_bus
    # Gentle tail fade
    tail = min(int(1.2 * SAMPLE_RATE), n_samples // 4)
    if tail > 1:
        master[-tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)[:, None]

    raw_wav = act_tmp / f"raw_mix_act{act_num}_{lang}.wav"
    pcm16 = np.clip(master * 32767.0, -32768.0, 32767.0).astype("<i2")
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())

    master_wav = AUDIO_DIR / f"master_act{act_num}_{lang}_48k.wav"
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=9.0",
        "-ar", str(SAMPLE_RATE), "-ac", "2", "-c:a", "pcm_s16le",
        str(master_wav),
    ])

    ass_path = act_tmp / f"subs_act{act_num}_{lang}.ass"
    write_ass_subtitles(voice_events, ass_path)

    out_name = (
        f"NavidadEnElYermo_Corto_Acto{act_num}_ES_4K.mp4"
        if lang == "es"
        else f"ChristmasInTheWasteland_Short_Act{act_num}_EN_4K.mp4"
    )
    out_mp4 = RENDER_DIR / out_name
    rel_ass = ass_path.relative_to(CORTO_DIR).as_posix()
    run_cmd(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(silent_mp4),
            "-i", str(master_wav),
            "-vf", f"ass={rel_ass}",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "17", "-b:v", "36M", "-maxrate", "54M",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "320k", "-ar", str(SAMPLE_RATE), "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(out_mp4),
        ],
        cwd=CORTO_DIR,
    )
    final_dur = ffprobe_duration(out_mp4)
    print(f"[ACT {act_num} {lang.upper()} OK] {out_mp4.name} ({final_dur:.2f}s)")
    return {"act_num": act_num, "mp4": out_mp4, "dur_s": final_dur, "title": meta["title_es"] if lang == "es" else meta["title_en"]}


def _escape_ffmeta(t: str) -> str:
    return t.replace("\\", "\\\\").replace("=", "\\=").replace(";", "\\;").replace("#", "\\#").replace("\n", "\\\n")


def _fmt_mmss(sec: float) -> str:
    tot = int(round(max(0.0, sec)))
    m, s = divmod(tot, 60)
    return f"{m:02d}:{s:02d}"


def stitch_complete_film(act_results: list[dict[str, Any]], lang: str) -> Path:
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_dir = WORK_TMP / f"complete_{lang}"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    concat_txt = tmp_dir / f"concat_complete_{lang}.txt"
    concat_txt.write_text("\n".join(f"file '{r['mp4'].resolve().as_posix()}'" for r in act_results), encoding="utf-8")

    chapters: list[tuple[float, float, str]] = []
    cur = 0.0
    for r in act_results:
        d = ffprobe_duration(r["mp4"])
        chapters.append((cur, cur + d, r["title"]))
        cur += d

    ffmeta = tmp_dir / f"chapters_{lang}.txt"
    lines = [";FFMETADATA1"]
    for st, en, title in chapters:
        lines.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(round(st * 1000))}", f"END={int(round(en * 1000))}", f"title={_escape_ffmeta(title)}"])
    ffmeta.write_text("\n".join(lines) + "\n", encoding="utf-8")

    out_name = "NavidadEnElYermo_Corto_Completo_ES_4K.mp4" if lang == "es" else "ChristmasInTheWasteland_ShortFilm_Complete_EN_4K.mp4"
    out_mp4 = RENDER_DIR / out_name
    run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-i", str(ffmeta), "-map", "0", "-map_metadata", "1",
        "-c", "copy", "-movflags", "+faststart", str(out_mp4),
    ])
    _, _, tot_dur, desc = ffprobe_video_info(out_mp4)
    print(f"[COMPLETE {lang.upper()} 4K OK] {out_mp4.name} | {desc}")

    # Build 16-frame 4K QA Contact Sheet (4x4)
    tiles: list[Image.Image] = []
    tw, th = 960, 540
    sample_times = np.linspace(1.5, max(2.0, tot_dur - 2.0), 16)
    for idx, ts in enumerate(sample_times):
        png_tmp = tmp_dir / f"qa_{idx:02d}.png"
        run_cmd([
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(out_mp4),
            "-frames:v", "1", "-vf", f"scale={tw}:{th}", str(png_tmp),
        ])
        im = Image.open(png_tmp).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle([tw - 230, 10, tw - 10, 46], fill=(12, 13, 19))
        dr.text((tw - 218, 16), f"#{idx+1:02d} {_fmt_mmss(float(ts))}", fill=(240, 185, 74), font=_font("consolab.ttf", 20))
        tiles.append(im)

    qa_sheet = Image.new("RGB", (tw * 4, th * 4), (12, 13, 19))
    for idx, im in enumerate(tiles):
        r, c = divmod(idx, 4)
        qa_sheet.paste(im, (c * tw, r * th))
    qa_path = QA_DIR / f"qa_corto_completo_{lang}_16frames.jpg"
    qa_sheet.save(qa_path, quality=92)
    print(f"[QA SHEET {lang.upper()}] {qa_path}")

    # Write clean YouTube Studio Metadata (zero '<' or '>', mandatory https://videotutoriales.com/)
    chap_lines = "\n".join(f"{_fmt_mmss(st)} — {title}" for st, _, title in chapters)
    if lang == "es":
        meta_txt = f"""TÍTULO:
Navidad en el Yermo — Cortometraje Animado 4K (Fallout 4 · Historia Navideña Completa)

DESCRIPCIÓN:
¿Cómo reaccionaría Santa Claus ante un mundo devastado como el Yermo de Fallout 4?
En este cortometraje animado 4K UHD en cuatro actos seguimos al viajero del Refugio 111 tras captar una misteriosa emisión navideña en 104.7 MHz, descubrir a Clara Buci, conocer a Nicolás junto a una hoguera solitaria y presenciar tres pequeños gestos capaces de devolver la Navidad a Diamond City sin disparar un solo tiro.

Portal central del proyecto (Mod gratuito, Cómic 32 páginas y novedades):
{PORTAL_URL}

CAPÍTULOS:
{chap_lines}

CARACTERÍSTICAS DEL MOD:
- Compatible con Fallout 4 1.10.163 y Next-Gen (Cero Creation Club)
- 100% Open Permissions y gratuito en Nexus Mods y GitHub
- Doblaje completo bilingüe Español e Inglés y banda sonora navideña original

ETIQUETAS:
Fallout 4, Navidad en el Yermo, Cortometraje Animado 4K, Mod Fallout 4 Español, Santa Claus Fallout, Diamond City Navidad, Open Modding, Machinima 4K
"""
        meta_path = RENDER_DIR / "YOUTUBE_METADATA_CORTO_ES.txt"
    else:
        meta_txt = f"""TITLE:
Christmas in the Wasteland — 4K Animated Short Film (Fallout 4 Complete Holiday Story)

DESCRIPTION:
How would Santa Claus react to a shattered world like the Fallout 4 Wasteland?
In this four-act 4K UHD animated short film, the Vault 111 traveler follows a faint 104.7 MHz holiday cassette signal to Clara Buci's hidden cellar, meets an old man named Nicholas beside a lonely ridge fire, and witnesses three quiet acts of kindness bring Christmas back to Diamond City without firing a single shot.

Central hub for free mod download, 32-page graphic novel, and updates:
{PORTAL_URL}

CHAPTERS:
{chap_lines}

MOD HIGHLIGHTS:
- Native support for Fallout 4 1.10.163 & Next-Gen (Zero Creation Club required)
- Free & 100% Open Permissions on Nexus Mods and GitHub
- Full English & Spanish voice acting with custom holiday soundtrack

TAGS:
Fallout 4, Christmas in the Wasteland, 4K Animated Short Film, Fallout 4 Story Mod, Wasteland Santa Claus, Diamond City Christmas, Open Modding, Fallout 4 Machinima
"""
        meta_path = RENDER_DIR / "YOUTUBE_METADATA_CORTO_EN.txt"

    assert "<" not in meta_txt and ">" not in meta_txt, f"Invalid < or > in {meta_path.name}"
    meta_path.write_text(meta_txt, encoding="utf-8")
    print(f"[META {lang.upper()}] {meta_path.name} (0 '<'/'>' chars verified)")
    return out_mp4


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["es", "en", "both"], default="both")
    ap.add_argument("--act", choices=["1", "2", "3", "4", "all"], default="all")
    ap.add_argument("--force-shots", action="store_true", help="Force re-rendering cached shot segments.")
    ap.add_argument("--gameplay-mode", choices=["none", "all"], default="none", help="Include gameplay inserts or not.")
    ap.add_argument("--stitch-only", action="store_true", help="Stitch existing Act 1-4 MP4s into the complete film.")
    args = ap.parse_args()

    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    WORK_TMP.mkdir(parents=True, exist_ok=True)
    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))

    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    acts = [1, 2, 3, 4] if args.act == "all" else [int(args.act)]

    for lg in langs:
        if args.stitch_only:
            results = []
            for a in (1, 2, 3, 4):
                meta = master["acts"][str(a)]
                out_name = (
                    f"NavidadEnElYermo_Corto_Acto{a}_ES_4K.mp4"
                    if lg == "es"
                    else f"ChristmasInTheWasteland_Short_Act{a}_EN_4K.mp4"
                )
                mp4 = RENDER_DIR / out_name
                if not mp4.is_file():
                    raise FileNotFoundError(f"Missing Act {a} {lg.upper()} MP4 for --stitch-only: {mp4}")
                results.append({
                    "act_num": a,
                    "mp4": mp4,
                    "dur_s": ffprobe_duration(mp4),
                    "title": meta["title_es"] if lg == "es" else meta["title_en"],
                })
            stitch_complete_film(results, lg)
            continue

        manifest = json.loads((AUDIO_DIR / f"audio_manifest_{lg}.json").read_text(encoding="utf-8"))
        slates = draw_4k_slates(WORK_TMP / f"slates_{lg}", master, lg)
        results = [
            build_act(a, master, manifest, slates, lg, force_shots=args.force_shots, gameplay_mode=args.gameplay_mode)
            for a in acts
        ]
        if acts == [1, 2, 3, 4]:
            stitch_complete_film(results, lg)


if __name__ == "__main__":
    main()
