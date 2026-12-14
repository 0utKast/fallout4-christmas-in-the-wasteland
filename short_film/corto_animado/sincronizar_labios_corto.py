# -*- coding: utf-8 -*-
"""
sincronizar_labios_corto.py — Lip-sync IA local (ByteDance LatentSync 1.6 @ 512x512)
para planos de primer/medio plano con diálogo visible en el Corto 4K UHD.

Características:
  - Nunca modifica los clips originales de 03_CLIPS_FLOW/ (crea copias limpias en _build_4k_tmp/lipsync_in/).
  - Permite recorte inicial/duración por plano (ej. S04 desde t=2.55s para eliminar al extraño de la izquierda).
  - Genera WAV acolchado a 16 kHz con silencio exacto al inicio (`voice_offset_s`) y al final.
  - Ejecuta LatentSync 1.6 (`--enable_deepcache`) en `c:\\proyectos_python\\LatentSync_Studio\\.venv`
    con fallback automático a `num_frames=8` (`stage2_512_16gb.yaml`) o LatentSync-1.5 si hubiese OOM en 16 GB VRAM.
  - Escala la salida limpia a 3840x2160 @ 24 fps (`03_CLIPS_FLOW_4K/{sid}_lipsync_{lang}_4k.mp4`, sin audio)
    y escribe `{sid}_lipsync_{lang}_meta.json` para sincronización exacta `0 ms` en `montar_corto_ney_4k.py`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import CORTO_DIR  # noqa: E402

FLOW_DIR = CORTO_DIR / "03_CLIPS_FLOW"
FLOW_4K_DIR = CORTO_DIR / "03_CLIPS_FLOW_4K"
AUDIO_DIR = CORTO_DIR / "04_AUDIO_MASTER"
WORK_TMP = CORTO_DIR / "_build_4k_tmp"

LATENTSYNC_DIR = Path(r"c:\proyectos_python\LatentSync_Studio")
LATENTSYNC_PY = LATENTSYNC_DIR / ".venv" / "Scripts" / "python.exe"
CFG_512 = LATENTSYNC_DIR / "configs" / "unet" / "stage2_512.yaml"
CFG_512_16GB = LATENTSYNC_DIR / "configs" / "unet" / "stage2_512_16gb.yaml"
CKPT_16 = LATENTSYNC_DIR / "checkpoints" / "latentsync_unet.pt"
CFG_15 = LATENTSYNC_DIR / "configs" / "unet" / "stage2.yaml"
CKPT_15 = LATENTSYNC_DIR / "checkpoints_v15" / "latentsync_unet.pt"

# Configuración verificada por plano para lip-sync limpio
# S04: personaje ajeno desaparece por completo antes de t=2.50s -> arrancamos en t=2.55s (9.48s netos).
SHOT_SPECS: dict[str, dict[str, Any]] = {
    "S04": {
        "start_s": 2.55,
        "dur_s": 9.48,
        "voice_offset_s": 0.60,
        "update_base_4k": True,
    },
    "S07": {
        "start_s": 0.00,
        "dur_s": 10.50,
        "voice_offset_s": 0.65,
        "update_base_4k": False,
    },
    # S09: recorte 16:9 (1066x600+107+60 -> 1280x720) elimina barras 57px y texto '24fps / 00:35'
    "S09": {
        "start_s": 0.00,
        "dur_s": 11.00,
        "voice_offset_s": 0.65,
        "vf_crop": "crop=1066:600:107:60,scale=1280:720:flags=lanczos",
        "update_base_4k": False,
    },
    # Acto III: S16 (Mateo frontal 100% detección) y S24 (subventana frontal de Clara 2.20..7.80s)
    "S16": {
        "start_s": 0.00,
        "dur_s": 10.00,
        "voice_offset_s": 0.50,
        "auto_stretch_to_fit": True,
        "update_base_4k": False,
    },
    "S24": {
        "start_s": 0.00,
        "dur_s": 12.00,
        "voice_offset_s": 1.20,
        "sync_window": (2.20, 7.80),
        "sync_roi": (840, 720, 440, 0),
        "update_base_4k": False,
    },
    # Acto IV: S27 (Clara ROI derecho 720x720+560+0), S28 (Santa full), S32 (Santa ROI izq 680x720+0+0 hasta 9.20s)
    "S27": {
        "start_s": 0.00,
        "dur_s": 11.50,
        "voice_offset_s": 0.65,
        "sync_window": (0.00, 11.50),
        "sync_roi": (720, 720, 560, 0),
        "update_base_4k": False,
    },
    "S28": {
        "start_s": 0.00,
        "dur_s": 13.50,
        "voice_offset_s": 0.65,
        "update_base_4k": False,
    },
    "S32": {
        "start_s": 0.00,
        "dur_s": 14.50,
        "voice_offset_s": 0.65,
        "sync_window": (0.00, 9.20),
        "sync_roi": (680, 720, 0, 0),
        "update_base_4k": False,
    },
}


def run_cmd(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def prepare_clean_video_25fps(
    src_mp4: Path, dst_mp4: Path, start_s: float, dur_s: float, vf_crop: str = "", pts_factor: float = 1.0
) -> float:
    """Recorta e iguala a 25 fps H.264 sin audio para entrada estable de LatentSync."""
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    vf_parts: list[str] = []
    if vf_crop:
        vf_parts.append(vf_crop)
    if abs(pts_factor - 1.0) >= 0.005:
        vf_parts.append(f"setpts={pts_factor:.6f}*PTS")
    vf_parts.extend(["fps=25", "format=yuv420p"])
    vf = ",".join(vf_parts)
    out_dur = dur_s * pts_factor
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-ss", f"{start_s:.3f}",
        "-t", f"{dur_s:.3f}",
        "-i", str(src_mp4),
        "-t", f"{out_dur:.3f}",
        "-vf", vf,
        "-an",
        "-c:v", "libx264", "-crf", "14", "-preset", "fast",
        str(dst_mp4),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg clean video failed: {res.stderr}")
    return ffprobe_duration(dst_mp4)


def slice_wav_window(full_wav: Path, dst_wav: Path, w_start: float, w_end: float) -> None:
    """Extrae subventana temporal exacta [w_start, w_end] de un WAV 16 kHz mono."""
    sr = 16000
    with wave.open(str(full_wav), "rb") as rf:
        raw = rf.readframes(rf.getnframes())
    arr = np.frombuffer(raw, dtype="<i2")
    s0 = max(0, int(round(w_start * sr)))
    s1 = min(len(arr), int(round(w_end * sr)))
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(arr[s0:s1].tobytes())


def splice_sync_window_25fps(
    full_clean_mp4: Path,
    win_raw_mp4: Path,
    dst_mp4: Path,
    w_start: float,
    w_end: float,
    sid: str,
    lang: str,
    sync_roi: tuple[int, int, int, int] | None = None,
) -> None:
    """Reemplaza [w_start..w_end] de full_clean_mp4 (25 fps) con win_raw_mp4 (opcionalmente solo ROI) sin segmentos vacíos."""
    total_frames = int(round(ffprobe_duration(full_clean_mp4) * 25))
    w0_f = max(0, int(round(w_start * 25)))
    w1_f = min(total_frames, int(round(w_end * 25)))

    mid_in = f"[0:v]trim=start_frame={w0_f}:end_frame={w1_f},setpts=PTS-STARTPTS[base_mid];" if (w0_f > 0 or w1_f < total_frames) else "[0:v]setpts=PTS-STARTPTS[base_mid];"
    if sync_roi is not None:
        rw, rh, rx, ry = sync_roi
        mid_build = (
            f"{mid_in}"
            f"[1:v]scale={rw}:{rh}:flags=lanczos,fps=25,trim=start_frame=0:end_frame={w1_f - w0_f},setpts=PTS-STARTPTS[roi_mid];"
            f"[base_mid][roi_mid]overlay=x={rx}:y={ry}[mid];"
        )
    else:
        mid_build = (
            f"[1:v]scale=1280:720:flags=lanczos,fps=25,trim=start_frame=0:end_frame={w1_f - w0_f},setpts=PTS-STARTPTS[mid];"
        )

    parts: list[str] = []
    concat_inputs: list[str] = []
    if w0_f > 0:
        parts.append(f"[0:v]trim=start_frame=0:end_frame={w0_f},setpts=PTS-STARTPTS[pre];")
        concat_inputs.append("[pre]")
    parts.append(mid_build)
    concat_inputs.append("[mid]")
    if w1_f < total_frames:
        parts.append(f"[0:v]trim=start_frame={w1_f},setpts=PTS-STARTPTS[post];")
        concat_inputs.append("[post]")

    if len(concat_inputs) == 1:
        # Caso S27: toda la duración cubierta en ROI sin concat
        fc = "".join(parts) + "[mid]fps=25,format=yuv420p[vout]"
    else:
        fc = "".join(parts) + f"{''.join(concat_inputs)}concat=n={len(concat_inputs)}:v=1:a=0,fps=25,format=yuv420p[vout]"
    dst_mp4.parent.mkdir(parents=True, exist_ok=True)
    res = run_cmd([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(full_clean_mp4),
        "-i", str(win_raw_mp4),
        "-filter_complex", fc, "-map", "[vout]",
        "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast",
        str(dst_mp4),
    ])
    if res.returncode != 0:
        raise RuntimeError(f"splice_sync_window_25fps failed ({sid} {lang}):\n{res.stderr}")


def prepare_padded_wav_16k(src_wav: Path, dst_wav: Path, total_dur_s: float, voice_offset_s: float) -> None:
    """Construye WAV 16 kHz mono con silencio exacto al principio (voice_offset_s) y final."""
    sr = 16000
    raw = subprocess.check_output(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src_wav), "-vn", "-ar", str(sr), "-ac", "1", "-f", "s16le", "-"]
    )
    voice_i16 = np.frombuffer(raw, dtype="<i2")
    n_total = max(int(round(total_dur_s * sr)), int(round(voice_offset_s * sr)) + len(voice_i16) + 160)
    out = np.zeros(n_total, dtype="<i2")
    s0 = int(round(voice_offset_s * sr))
    s1 = min(n_total, s0 + len(voice_i16))
    if s1 > s0:
        out[s0:s1] = voice_i16[: s1 - s0]

    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(out.tobytes())


def ensure_stage2_16gb_config() -> Path:
    if not CFG_512_16GB.is_file():
        txt = CFG_512.read_text(encoding="utf-8")
        txt = txt.replace("num_frames: 16", "num_frames: 8")
        CFG_512_16GB.write_text(txt, encoding="utf-8")
    return CFG_512_16GB


def ensure_v15_checkpoints() -> Path:
    CKPT_15.parent.mkdir(parents=True, exist_ok=True)
    if CKPT_15.is_file():
        return CKPT_15
    print("  [LatentSync-1.5 fallback] Descargando pesos 256x256 desde ByteDance/LatentSync-1.5...")
    dl_code = (
        "from huggingface_hub import hf_hub_download\n"
        f"hf_hub_download('ByteDance/LatentSync-1.5', 'latentsync_unet.pt', local_dir=r'{CKPT_15.parent}')\n"
    )
    res = run_cmd([str(LATENTSYNC_PY), "-c", dl_code], cwd=LATENTSYNC_DIR)
    if res.returncode != 0:
        raise RuntimeError(f"Descarga LatentSync-1.5 fallida:\n{res.stderr}")
    return CKPT_15


def run_latentsync_inference(clean_mp4: Path, padded_wav: Path, raw_out_mp4: Path, sid: str, lang: str, seed: int = 1247) -> str:
    raw_out_mp4.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = WORK_TMP / f"ls_tmp_{sid}_{lang}"
    env = os.environ.copy()
    env["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    env["PYTHONUTF8"] = "1"

    ensure_stage2_16gb_config()
    attempts = [
        ("v1.6_512_nf16", CFG_512, CKPT_16),
        ("v1.6_512_nf8", CFG_512_16GB, CKPT_16),
    ]

    last_err = ""
    for tag, cfg_path, ckpt_path in attempts:
        print(f"  [LatentSync {sid} {lang.upper()}] ejecutando {tag} (--enable_deepcache)...")
        cmd = [
            str(LATENTSYNC_PY), "-m", "scripts.inference",
            "--unet_config_path", str(cfg_path),
            "--inference_ckpt_path", str(ckpt_path),
            "--inference_steps", "20",
            "--guidance_scale", "1.5",
            "--seed", str(seed),
            "--enable_deepcache",
            "--temp_dir", str(temp_dir),
            "--video_path", str(clean_mp4),
            "--audio_path", str(padded_wav),
            "--video_out_path", str(raw_out_mp4),
        ]
        res = run_cmd(cmd, cwd=LATENTSYNC_DIR, env=env)
        if res.returncode == 0 and raw_out_mp4.is_file() and raw_out_mp4.stat().st_size > 50000:
            return tag
        last_err = (res.stdout[-1200:] + "\n" + res.stderr[-1500:]).strip()
        print(f"  [WARN {tag}] fallo (rc={res.returncode}): {last_err[-400:]}")
        if "out of memory" not in last_err.lower() and tag == "v1.6_512_nf16":
            # Si no fue OOM, igualmente probamos fallback si falla algo específico, si no levantamos error
            if "face not detected" in last_err.lower():
                raise RuntimeError(f"FaceDetector error en {sid}: {last_err}")

    # Fallback final a LatentSync 1.5 (256x256, ~8 GB VRAM)
    ckpt15 = ensure_v15_checkpoints()
    print(f"  [LatentSync {sid} {lang.upper()}] fallback final a v1.5_256...")
    cmd = [
        str(LATENTSYNC_PY), "-m", "scripts.inference",
        "--unet_config_path", str(CFG_15),
        "--inference_ckpt_path", str(ckpt15),
        "--inference_steps", "20",
        "--guidance_scale", "1.5",
        "--seed", str(seed),
        "--enable_deepcache",
        "--temp_dir", str(temp_dir),
        "--video_path", str(clean_mp4),
        "--audio_path", str(padded_wav),
        "--video_out_path", str(raw_out_mp4),
    ]
    res = run_cmd(cmd, cwd=LATENTSYNC_DIR, env=env)
    if res.returncode == 0 and raw_out_mp4.is_file() and raw_out_mp4.stat().st_size > 50000:
        return "v1.5_256"
    raise RuntimeError(f"LatentSync falló en todos los intentos para {sid} ({lang}):\n{last_err}\n{res.stderr[-1200:]}")


def upscale_to_4k_24fps(src_mp4: Path, dst_4k_mp4: Path) -> float:
    dst_4k_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(src_mp4),
        "-vf", "scale=3840:2160:flags=lanczos+accurate_rnd+full_chroma_int,unsharp=5:5:0.25:3:3:0.0,fps=24,format=yuv420p",
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "40M", "-maxrate", "60M",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(dst_4k_mp4),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"Upscale 4K failed for {dst_4k_mp4.name}:\n{res.stderr}")
    return ffprobe_duration(dst_4k_mp4)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", nargs="+", default=["S04", "S07"], choices=sorted(SHOT_SPECS.keys()))
    ap.add_argument("--lang", choices=["es", "en", "both"], default="both")
    ap.add_argument("--force", action="store_true", help="Re-ejecutar incluso si ya existe la salida 4K.")
    args = ap.parse_args()

    if not LATENTSYNC_PY.is_file():
        raise FileNotFoundError(f"Falta entorno LatentSync en {LATENTSYNC_PY}")

    in_dir = WORK_TMP / "lipsync_in"
    out_dir = WORK_TMP / "lipsync_out"
    FLOW_4K_DIR.mkdir(parents=True, exist_ok=True)

    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    manifests = {
        lg: {c["shot_id"]: c for c in json.loads((AUDIO_DIR / f"audio_manifest_{lg}.json").read_text(encoding="utf-8"))["clips"]}
        for lg in langs
    }

    for sid in args.shots:
        spec = SHOT_SPECS[sid]
        src_mp4 = FLOW_DIR / f"{sid}.mp4"
        if not src_mp4.is_file():
            raise FileNotFoundError(f"Falta clip base {src_mp4}")

        clean_mp4 = in_dir / f"{sid}_clean.mp4"
        actual_clean_dur = prepare_clean_video_25fps(
            src_mp4, clean_mp4, spec["start_s"], spec["dur_s"], vf_crop=spec.get("vf_crop", "")
        )
        print(f"\n=== [{sid}] clean 25fps: start={spec['start_s']:.2f}s dur={actual_clean_dur:.2f}s ===")

        if spec.get("update_base_4k"):
            base_4k = FLOW_4K_DIR / f"{sid}_4k.mp4"
            base_dur = upscale_to_4k_24fps(clean_mp4, base_4k)
            print(f"  [BASE 4K CLEAN] {base_4k.name} actualizado ({base_dur:.2f}s, sin personaje extraño)")

        for lg in langs:
            dst_4k = FLOW_4K_DIR / f"{sid}_lipsync_{lg}_4k.mp4"
            meta_p = FLOW_4K_DIR / f"{sid}_lipsync_{lg}_meta.json"
            if not args.force and dst_4k.is_file() and meta_p.is_file() and dst_4k.stat().st_size > 100000:
                print(f"  [SKIP] {dst_4k.name} ya existe (usa --force para regenerar).")
                continue

            vinfo = manifests[lg][sid]
            src_wav = Path(vinfo["wav_file"])
            vdur = float(vinfo["dur_s"])
            needed_dur = spec["voice_offset_s"] + vdur + 0.30

            lang_clean_mp4 = clean_mp4
            lang_clean_dur = actual_clean_dur
            pts_factor = 1.0
            if needed_dur > actual_clean_dur:
                if not spec.get("auto_stretch_to_fit"):
                    raise ValueError(
                        f"{sid} ({lg}): voz ({spec['voice_offset_s']:.2f} + {vdur:.2f}) excede clip ({actual_clean_dur:.2f})"
                    )
                pts_factor = min(1.25, (needed_dur + 0.25) / actual_clean_dur)
                lang_clean_mp4 = in_dir / f"{sid}_{lg}_clean.mp4"
                lang_clean_dur = prepare_clean_video_25fps(
                    src_mp4, lang_clean_mp4, spec["start_s"], spec["dur_s"],
                    vf_crop=spec.get("vf_crop", ""), pts_factor=pts_factor,
                )
                print(f"  [STRETCH {sid} {lg.upper()}] {actual_clean_dur:.2f}s -> {lang_clean_dur:.2f}s ({pts_factor:.3f}x)")

            padded_wav = in_dir / f"{sid}_{lg}_padded.wav"
            prepare_padded_wav_16k(src_wav, padded_wav, lang_clean_dur, spec["voice_offset_s"])

            raw_out = out_dir / f"{sid}_{lg}_raw.mp4"
            if spec.get("sync_window"):
                w_start, w_end = spec["sync_window"]
                roi = spec.get("sync_roi")
                roi_vf = f"crop={roi[0]}:{roi[1]}:{roi[2]}:{roi[3]}" if roi else ""
                win_mp4 = in_dir / f"{sid}_{lg}_win.mp4"
                win_wav = in_dir / f"{sid}_{lg}_win.wav"
                win_raw = out_dir / f"{sid}_{lg}_win_raw.mp4"
                prepare_clean_video_25fps(lang_clean_mp4, win_mp4, w_start, w_end - w_start, vf_crop=roi_vf)
                slice_wav_window(padded_wav, win_wav, w_start, w_end)
                engine_used = run_latentsync_inference(win_mp4, win_wav, win_raw, f"{sid}_win", lg)
                splice_sync_window_25fps(lang_clean_mp4, win_raw, raw_out, w_start, w_end, sid, lg, sync_roi=roi)
            else:
                engine_used = run_latentsync_inference(lang_clean_mp4, padded_wav, raw_out, sid, lg)

            final_dur = upscale_to_4k_24fps(raw_out, dst_4k)
            meta = {
                "shot_id": sid,
                "lang": lg,
                "engine": engine_used,
                "source_clip": src_mp4.name,
                "trim_start_s": spec["start_s"],
                "pts_factor": round(pts_factor, 4),
                "sync_window": list(spec["sync_window"]) if spec.get("sync_window") else None,
                "clean_dur_s": lang_clean_dur,
                "final_4k_dur_s": final_dur,
                "voice_offset_s": spec["voice_offset_s"],
                "voice_dur_s": vdur,
                "voice_wav": str(src_wav),
            }
            meta_p.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"  [OK {sid} {lg.upper()}] {dst_4k.name} ({final_dur:.2f}s, voice@{spec['voice_offset_s']:.2f}s, engine={engine_used})")


if __name__ == "__main__":
    main()
