# -*- coding: utf-8 -*-
"""
render_ney_master_and_docs.py
=============================
Composites all 16 native 4K UHD clips, 11 transparent 4K RGBA overlays, and
the 150.00s 48 kHz mastered audio into
Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4, verifies via ffprobe +
16-frame 4K QA contact sheet, and generates:
  - KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN/LEEME_MONTAJE_CAMTASIA_SEGUNDO_A_SEGUNDO.md
  - KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN/YOUTUBE_METADATA_EN.txt
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN"
AUDIO_DIR = KIT_DIR / "01_AUDIO"
MASTER_AUDIO_WAV = AUDIO_DIR / "00_MASTER_AUDIO_150S_CHRISTMAS_WASTELAND_EN.wav"
OUT_MASTER_MP4 = KIT_DIR / "Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4"
DOCS_MD = KIT_DIR / "LEEME_MONTAJE_CAMTASIA_SEGUNDO_A_SEGUNDO.md"
YOUTUBE_TXT = KIT_DIR / "YOUTUBE_METADATA_EN.txt"
QA_GRID_JPG = WORK_DIR / "verify_ney_master_16frames.jpg"

CLIPS_MANIFEST = WORK_DIR / "clips_manifest.json"
OVERLAYS_MANIFEST = WORK_DIR / "overlays_manifest.json"

BUILD_DIR = WORK_DIR / "_build_master"
CONCAT_TXT = BUILD_DIR / "clips_concat.txt"
FILTER_SCRIPT = BUILD_DIR / "filter_complex.txt"

FFMPEG_BIN = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE_BIN = shutil.which("ffprobe") or "ffprobe"

TOTAL_SEC = 150.0

QA_TIMESTAMPS = [
    4.0, 12.8, 20.5, 30.0,
    40.0, 50.0, 60.5, 71.0,
    80.5, 90.0, 99.5, 108.5,
    118.5, 129.0, 139.0, 147.0,
]

OVERLAY_NOTES = {
    0: "HERO Title Reveal — CHRISTMAS IN THE WASTELAND (centro)",
    1: "Corner Slate + Lower Third Act I — Winter Signal 104.7 MHz",
    2: "Lower Third Audio Feature — 600+ Studio Voice Lines (EN & ES)",
    3: "Corner Slate + Lower Third Act II — 106.3 MHz & Meet Nicholas",
    4: "Corner Slate + Lower Third Spark 1 — Thomas's Roadside Stand & Gift",
    5: "Corner Slate + Lower Third Spark 2 — Matthew's Toy Workshop",
    6: "Corner Slate + Lower Third Spark 3 — Overpass & Midnight Truce",
    7: "Lower Third Pacifist Gameplay — Zero Violence Required & Truce Bell",
    8: "Corner Slate + Lower Third Finale — Christmas in Diamond City",
    9: "Lower Third Compatibility — 1.10.163 & Next-Gen · Zero CC · Open Perms",
    10: "End Card Finale — CHRISTMAS IN THE WASTELAND + https://videotutoriales.com/",
}


def detect_nvenc() -> bool:
    try:
        res = subprocess.run([FFMPEG_BIN, "-hide_banner", "-encoders"], capture_output=True, text=True, check=True)
        return "h264_nvenc" in res.stdout
    except Exception:
        return False


def build_concat_and_filtergraph(clips: list[dict], overlays: list[dict]) -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    concat_lines = []
    for c in clips:
        p = pathlib.Path(c["muted_path"]).resolve().as_posix()
        assert pathlib.Path(c["muted_path"]).is_file(), f"Missing clip: {c['muted_path']}"
        concat_lines.append(f"file '{p}'")
    CONCAT_TXT.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    n_ov = len(overlays)
    fg_parts = ["[0:v]null[v0];"]
    for i, ov in enumerate(overlays, start=1):
        assert pathlib.Path(ov["mov_path"]).is_file(), f"Missing overlay: {ov['mov_path']}"
        st = float(ov["start_sec"])
        en = float(ov["end_sec"])
        fg_parts.append(f"[{i}:v]setpts=PTS-STARTPTS+{st:.3f}/TB[ov{i}];")
        fg_parts.append(
            f"[v{i-1}][ov{i}]overlay=0:0:format=rgb:eof_action=pass:enable='between(t,{st:.3f},{en:.3f})'[v{i}];"
        )
    fg_parts.append(f"[v{n_ov}]format=yuv420p[vout]")
    FILTER_SCRIPT.write_text("\n".join(fg_parts), encoding="utf-8")


def render_4k_master(overlays: list[dict]) -> None:
    assert MASTER_AUDIO_WAV.is_file(), f"Missing master audio WAV: {MASTER_AUDIO_WAV}"
    t0 = time.time()
    use_nvenc = detect_nvenc()
    print(f"=== Encoder Selected: {'h264_nvenc (RTX GPU)' if use_nvenc else 'libx264 (CPU)'} ===")
    v_enc = (
        ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-maxrate", "65M", "-bufsize", "130M"]
        if use_nvenc
        else ["-c:v", "libx264", "-preset", "medium", "-crf", "16"]
    )
    cmd = [
        FFMPEG_BIN, "-y", "-hide_banner", "-loglevel", "warning", "-stats",
        "-f", "concat", "-safe", "0", "-i", str(CONCAT_TXT),
    ]
    for ov in overlays:
        cmd.extend(["-i", str(ov["mov_path"])])
    audio_idx = len(overlays) + 1
    cmd.extend(["-i", str(MASTER_AUDIO_WAV)])
    fg_text = FILTER_SCRIPT.read_text(encoding="utf-8")
    cmd.extend([
        "-filter_complex", fg_text,
        "-map", "[vout]",
        "-map", f"{audio_idx}:a",
        *v_enc,
        "-r", "30",
        "-fps_mode", "cfr",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "320k",
        "-ar", "48000",
        "-ac", "2",
        "-movflags", "+faststart",
        "-t", f"{TOTAL_SEC:.1f}",
        str(OUT_MASTER_MP4),
    ])

    print(f"=== Rendering Native 4K UHD (3840x2160 @ 30fps, 150.0s) Master -> {OUT_MASTER_MP4.name} ===")
    subprocess.run(cmd, check=True)
    mb = OUT_MASTER_MP4.stat().st_size / (1024 * 1024)
    print(f"  [OK] Master MP4 encoded ({mb:.1f} MB in {time.time() - t0:.1f}s)")


def verify_master_ffprobe() -> dict:
    cmd = [
        FFPROBE_BIN, "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,sample_rate,channels",
        "-show_entries", "format=duration,bit_rate,size",
        "-of", "json",
        str(OUT_MASTER_MP4),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    info = json.loads(res.stdout)

    vstream = next(s for s in info["streams"] if s["codec_type"] == "video")
    astream = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dur = float(info["format"]["duration"])
    size_mb = float(info["format"]["size"]) / (1024 * 1024)

    w = int(vstream["width"])
    h = int(vstream["height"])
    num, den = vstream["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    sr = int(astream["sample_rate"])
    ch = int(astream["channels"])
    bitrate_mbps = float(info["format"].get("bit_rate", 0)) / 1_000_000.0

    assert w == 3840 and h == 2160, f"Unexpected resolution: {w}x{h}"
    assert 29.9 <= fps <= 30.1, f"Unexpected FPS: {fps:.3f}"
    assert 149.5 <= dur <= 150.5, f"Unexpected duration: {dur:.3f}s"
    assert sr == 48000 and ch == 2, f"Unexpected audio: {sr} Hz, {ch} ch"

    print(
        f"  [FFPROBE OK] {w}x{h} @ {fps:.2f} fps | {dur:.2f}s | {size_mb:.1f} MB | {bitrate_mbps:.1f} Mbps | "
        f"Audio {astream['codec_name']} {sr} Hz {ch}ch"
    )
    return {
        "width": w,
        "height": h,
        "fps": fps,
        "duration": dur,
        "size_mb": size_mb,
        "sample_rate": sr,
        "channels": ch,
        "bitrate_mbps": bitrate_mbps,
        "vcodec": vstream["codec_name"],
        "acodec": astream["codec_name"],
    }


def extract_16frame_qa_grid() -> None:
    tmp_dir = WORK_DIR / "_tmp_qa_frames"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tw, th = 960, 540
    cols, rows = 4, 4
    grid = Image.new("RGB", (cols * tw, rows * th), (10, 14, 20))
    draw = ImageDraw.Draw(grid)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
    except Exception:
        font = ImageFont.load_default()

    print("=== Extracting 16-Frame 4K Visual QA Contact Sheet ===")
    for i, ts in enumerate(QA_TIMESTAMPS):
        fpng = tmp_dir / f"frame_{i:02d}_{ts:.1f}.png"
        subprocess.run([
            FFMPEG_BIN, "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}",
            "-i", str(OUT_MASTER_MP4),
            "-frames:v", "1",
            str(fpng),
        ], check=True)
        im = Image.open(fpng).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x, y = c * tw, r * th
        grid.paste(im, (x, y))
        draw.rectangle([x + 8, y + 8, x + 250, y + 38], fill=(10, 14, 20))
        draw.text((x + 16, y + 14), f"F{i + 1:02d}  t = {ts:6.1f}s", fill=(242, 184, 75), font=font)
        fpng.unlink(missing_ok=True)

    shutil.rmtree(tmp_dir, ignore_errors=True)
    grid.save(QA_GRID_JPG, quality=90)
    print(f"  [OK] Saved QA Sheet -> {QA_GRID_JPG}")


def generate_camtasia_guide_md(clips: list[dict], overlays: list[dict], probe: dict) -> None:
    def fmt_mmss(sec: float) -> str:
        m = int(sec // 60)
        s = sec - m * 60
        return f"{m}:{s:05.2f}"

    lines = [
        "# Guía de Montaje Camtasia Segundo a Segundo — Christmas in the Wasteland (English 4K Trailer Kit)",
        "",
        "## 1. Ajustes de Proyecto Camtasia (4K UHD Nativo)",
        "- **Resolución del lienzo (*Canvas*):** `3840 × 2160` (4K UHD real sin reescalado).",
        "- **Velocidad de fotogramas:** `30 fps` CFR (idéntica a la captura original de Bandicam).",
        "- **Duración total exacta:** `2:30.00` (`150.00 s`).",
        "- **Audio del proyecto:** `48 000 Hz`, estéreo.",
        "- **Máster listo para YouTube ya generado:** [`Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4`](./Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4) "
        f"(`{probe['width']}×{probe['height']}`, `{probe['fps']:.2f} fps`, `{probe['duration']:.2f} s`, "
        f"`{probe['size_mb']:.1f} MB`, `{probe['bitrate_mbps']:.1f} Mbps`, `{probe['vcodec']}` / `{probe['acodec']}`).",
        "",
        "---",
        "",
        "## 2. Estructura de las 3 Pistas (*Timeline*)",
        "",
        "### Pista 1 (Audio Maestro): `01_AUDIO/` — Posición `0:00.00` (`0.00 s`)",
        "Arrastra una sola pista continua desde `0:00.00` para todo el tráiler:",
        "- **Principal recomendada (Mix Maestro Completo):** `01_AUDIO/00_MASTER_AUDIO_150S_CHRISTMAS_WASTELAND_EN.wav`",
        "- **Solo voces aisladas (locutor John Doe Deep + Clara y Nicolás EN sin música/SFX):** `01_AUDIO/01_VOICES_ONLY_150S_CHRISTMAS_WASTELAND_EN.wav`",
        "- **Solo banda sonora 3 actos (ElevenLabs Music):** `01_AUDIO/02_MUSIC_ONLY_150S_ELEVENLABS.wav`",
        "- **Stems individuales por separado:** `01_AUDIO/stems_individuales/` (`music_elevenlabs/`, `sfx_elevenlabs/`, `narrator_john_doe_deep/`, `character_studio_lines/`).",
        "",
        "---",
        "",
        "### Pista 2 (Vídeo 4K sin audio): `02_CLIPS_VIDEO/`",
        "| # | Archivo `.mp4` (4K @ 30 fps) | Inicio | Fin | Duración | Escena / Contenido |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ]

    for c in clips:
        t0, t1, dur = float(c["t0"]), float(c["t1"]), float(c["target_dur"])
        lines.append(
            f"| {c['idx']:02d} | `{c['filename']}` | `{fmt_mmss(t0)}` (`{t0:.2f}s`) | `{fmt_mmss(t1)}` (`{t1:.2f}s`) | `{dur:.2f}s` | {c['desc']} |"
        )

    lines.extend([
        "",
        "*(Nota: en `02_CLIPS_VIDEO_CON_AUDIO_JUEGO/` dispones de los mismos 16 clips con el audio original del juego por si prefieres ajustar manualmente algún ambiente en Camtasia.)*",
        "",
        "---",
        "",
        "### Pista 3 (Gráficos 4K Transparentes RGBA): `03_ANIMACIONES_MOV/`",
        "Estética **Lantern Gold × Crimson Coat × Evergreen Pine** en `3840 × 2160 @ 30 fps` (`PNG RGBA`, zona inferior despejada para subtítulos nativos de Fallout 4):",
        "",
        "| # | Archivo `.mov` (Transparente RGBA) | Entrada | Salida | Duración | Elemento en pantalla |",
        "| :---: | :--- | :---: | :---: | :---: | :--- |",
    ])

    for i, ov in enumerate(overlays):
        st, dur = float(ov["start_sec"]), float(ov["duration"])
        en = st + dur
        note = OVERLAY_NOTES.get(i, ov["mov_name"])
        lines.append(
            f"| {i+1:02d} | `{ov['mov_name']}` | `{fmt_mmss(st)}` (`{st:.2f}s`) | `{fmt_mmss(en)}` (`{en:.2f}s`) | `{dur:.2f}s` | {note} |"
        )

    DOCS_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  [OK] Camtasia guide written -> {DOCS_MD}")


def generate_youtube_metadata() -> None:
    title = "Christmas in the Wasteland — Official 4K Trailer | Fallout 4 Holiday Story Mod"
    desc = """Christmas in the Wasteland (Navidad en el Yermo) — A heartwarming, non-violent Fallout 4 holiday story mod featuring a custom 3D Nicholas (Santa Claus), over 600 studio voice lines in English and Spanish, original music, dynamic Diamond City decorations, and full compatibility with Fallout 4 1.10.163 and Next-Gen.

In a world frozen by war and suspicion, a lonely radio signal at 104.7 MHz echoes out from Clara Buci's underground cellar. Help her restore an antique ham radio, light one small tree, and draw a quiet traveler in a crimson coat down from the hills to discover whether kindness still survives in the Commonwealth.

WHAT THIS MOD INCLUDES (Base Game Fallout 4 · Zero Creation Club · 100% Open Permissions):
• Zero-Violence Holiday Questline: Track radio signals with your Pip-Boy, solve peaceful encounters, negotiate truces, and earn every ending without firing a single shot.
• Three Sparks of Kindness: Fix Thomas's roadside water pump and leave a handcrafted gift silently in his cooler, restore Matthew's starlight music box in his lamplit toy workshop, and mediate a dawn truce between starving raiders and a cornered caravan using Nicholas's Truce Bell.
• Over 600 Studio Voice Lines (EN & ES): Full English and Spanish voice acting across Nicholas, Clara Buci, Thomas, Matthew, Caleb, Martha, Male & Female Sole Survivor, and dozens of festive Diamond City citizens.
• Dynamic Diamond City Transformation: Celebrate the finale in a decorated Diamond City Square glowing with garlands, golden lanterns, original holiday carols, warm citizen greetings, and Nicholas's Lantern of Hope for your settlements.
• Universal Compatibility: 100% Base Game (Fallout4.esm only), Zero Creation Club required, compatible with both Fallout 4 1.10.163 and Next-Gen / Anniversary editions, and released with full Open Permissions.

CHAPTERS:
0:00 — Cold Open: A Small Spark in the Dark (Clara Buci)
0:10 — Christmas in the Wasteland Title Reveal
0:16 — Act I: The 104.7 MHz Winter Signal & Clara's Cellar
0:45 — Act II: 106.3 MHz & Meeting Nicholas beside the Campfire
1:06 — Spark 1: Thomas's Roadside Stand & Silent Delivery
1:25 — Spark 2: Matthew's Toy Workshop & Starlight Music Box
1:44 — Spark 3: Dawn Overpass & The Midnight Truce Bell
2:04 — Finale: Christmas Returns to Diamond City
2:14 — 1.10.163 & Next-Gen Ready · Zero CC · Open Permissions
2:24 — Merry Christmas from the Wasteland

Central Hub (All Mods, Comics, Videos & Updates):
https://videotutoriales.com/

Free on Nexus Mods & GitHub — 100% Open Permissions.
"""
    tags = (
        "Fallout 4, Fallout 4 Mod, Christmas in the Wasteland, Navidad en el Yermo, "
        "Fallout 4 Christmas Mod, Fallout 4 Quest Mod, Santa Claus Fallout 4, "
        "Pacifist Quest Fallout 4, Diamond City Christmas, Bilingual Voices, "
        "Open Permissions, Fallout 4 1.10.163, Fallout 4 Next Gen, 4K Trailer"
    )
    full_txt = f"TITLE:\n{title}\n\nDESCRIPTION:\n{desc}\nTAGS:\n{tags}\n"
    assert "https://videotutoriales.com/" in full_txt, "Missing mandatory https://videotutoriales.com/ link!"
    assert "<" not in full_txt and ">" not in full_txt, "YouTube metadata must contain ZERO '<' or '>' characters!"
    YOUTUBE_TXT.write_text(full_txt, encoding="utf-8")
    print(f"  [OK] YouTube metadata verified (0 '<' or '>', hub link present) -> {YOUTUBE_TXT}")


def main() -> None:
    clips_data = json.loads(CLIPS_MANIFEST.read_text(encoding="utf-8"))
    overlays = json.loads(OVERLAYS_MANIFEST.read_text(encoding="utf-8"))
    clips = clips_data["clips"]

    build_concat_and_filtergraph(clips, overlays)
    render_4k_master(overlays)
    probe = verify_master_ffprobe()
    extract_16frame_qa_grid()
    generate_camtasia_guide_md(clips, overlays, probe)
    generate_youtube_metadata()


if __name__ == "__main__":
    main()
