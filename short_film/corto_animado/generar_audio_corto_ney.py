# -*- coding: utf-8 -*-
"""
generar_audio_corto_ney.py — Sintetizador ElevenLabs (`eleven_v4`) para todas las voces
en Español (`ES`) e Inglés (`EN`) del Cortometraje Animado 4K «Navidad en el Yermo /
Christmas in the Wasteland» (`S01..S32`).

Conserva intactas todas las voces existentes (jamás toca la PVC de Jesús Conde `Ktc4t7ceezAxKSLnym7E`),
recorta silencios extremos, normaliza RMS a 48 kHz estéreo y guarda los manifiestos de duración
para sincronizar milimétricamente `montar_corto_ney_4k.py` y las cartelas de subtítulos `.ass`.

Uso:
  python corto_animado_production/generar_audio_corto_ney.py --lang both
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import (  # noqa: E402
    CAST_EN,
    CAST_ES,
    CORTO_DIR,
    ELEVENLABS_MODEL,
    MOD_ROOT,
)

MASTER_JSON = CORTO_DIR / "storyboard_corto_ney_master.json"
AUDIO_ROOT = CORTO_DIR / "04_AUDIO_MASTER"
SAMPLE_RATE = 48000


def load_elevenlabs_api_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if k:
        return k
    candidates = [
        MOD_ROOT / ".env",
        MOD_ROOT.parent / ".env",
        Path(r"C:\Users\educa\Documents\Mods_Starfield\.env"),
        Path(r"C:\Users\educa\.gemini\.env"),
    ]
    for env_path in candidates:
        if env_path.is_file():
            for ln in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                ln = ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                key, val = ln.split("=", 1)
                if key.strip() == "ELEVENLABS_API_KEY" and val.strip():
                    return val.strip().strip('"').strip("'")
    raise RuntimeError("Missing ELEVENLABS_API_KEY in environment or .env")


def _synthesize_mp3(api_key: str, voice_id: str, text: str, lang: str, out_mp3: Path) -> None:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_192"
    payload: dict[str, Any] = {
        "text": text,
        "model_id": ELEVENLABS_MODEL,
        "language_code": lang,
        "voice_settings": {
            "stability": 0.48,
            "similarity_boost": 0.78,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            out_mp3.write_bytes(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ElevenLabs API error ({exc.code}): {body}") from exc


def _trim_and_write_wav48k(src_mp3: Path, dst_wav: Path) -> float:
    raw = subprocess.check_output(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src_mp3), "-ar", str(SAMPLE_RATE), "-ac", "2", "-f", "f32le", "-"]
    )
    samples = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    if samples.shape[0] > 0:
        mono = np.max(np.abs(samples), axis=1)
        thresh = 10.0 ** (-46.0 / 20.0)
        idx = np.where(mono > thresh)[0]
        if idx.size > 0:
            pad = int(SAMPLE_RATE * 0.045)
            s0 = max(0, int(idx[0]) - pad)
            s1 = min(samples.shape[0], int(idx[-1]) + pad + int(SAMPLE_RATE * 0.015))
            samples = samples[s0:s1].copy()
        # Normalize RMS cleanly to -16.5 dBFS
        rms_arr = np.sqrt(np.mean(samples ** 2, axis=1))
        active = rms_arr[rms_arr > 10.0 ** (-42.0 / 20.0)]
        cur_rms = float(np.sqrt(np.mean(active ** 2))) if active.size > 100 else float(np.sqrt(np.mean(samples ** 2)))
        if cur_rms > 1e-6:
            gain = min((10.0 ** (-16.5 / 20.0)) / cur_rms, 4.5)
            samples = np.clip(samples * gain, -0.96, 0.96)

    fade = min(int(SAMPLE_RATE * 0.015), max(0, samples.shape[0] // 4))
    if fade > 1:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
        samples[:fade] *= ramp
        samples[-fade:] *= ramp[::-1]

    pcm16 = np.clip(samples * 32767.0, -32768.0, 32767.0).astype("<i2")
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())
    return float(samples.shape[0] / SAMPLE_RATE)


def _probe_duration(wav_path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(wav_path)],
        text=True,
    ).strip()
    return float(out)


def generate_for_lang(master: dict[str, Any], lang: str, force: bool = False) -> dict[str, Any]:
    cast = CAST_ES if lang == "es" else CAST_EN
    out_dir = AUDIO_ROOT / f"voices_{lang}"
    raw_dir = AUDIO_ROOT / f"_raw_mp3_{lang}"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    api_key: str | None = None
    items: list[dict[str, Any]] = []
    total_chars = 0
    synthesized = 0

    for sh in master["shots"]:
        sid = sh["shot_id"]
        spk = sh["speaker"]
        voice_id = cast[spk]
        text = sh[f"line_{lang}"]
        total_chars += len(text)

        wav_path = out_dir / f"{sid}_{spk}_{lang}.wav"
        mp3_path = raw_dir / f"{sid}_{spk}_{lang}.mp3"

        if wav_path.is_file() and wav_path.stat().st_size > 16000 and not force:
            dur_s = _probe_duration(wav_path)
            print(f"  [SKIP {lang.upper()}] {wav_path.name} ({dur_s:.2f}s)")
        else:
            if api_key is None:
                api_key = load_elevenlabs_api_key()
            _synthesize_mp3(api_key, voice_id, text, lang, mp3_path)
            dur_s = _trim_and_write_wav48k(mp3_path, wav_path)
            synthesized += 1
            print(f"  [TTS {lang.upper()}] {wav_path.name} <- {spk} ({dur_s:.2f}s, {len(text)} chars)")

        items.append({
            "shot_id": sid,
            "act_num": sh["act_num"],
            "speaker": spk,
            "voice_id": voice_id,
            "wav_file": str(wav_path),
            "dur_s": round(dur_s, 3),
            "text": text,
            "chars": len(text),
        })

    manifest_path = AUDIO_ROOT / f"audio_manifest_{lang}.json"
    manifest = {
        "lang": lang,
        "model": ELEVENLABS_MODEL,
        "count": len(items),
        "newly_synthesized": synthesized,
        "total_chars": total_chars,
        "total_voice_dur_s": round(sum(x["dur_s"] for x in items), 2),
        "clips": items,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[AUDIO {lang.upper()} OK] {len(items)} clips | total_voice={manifest['total_voice_dur_s']}s | chars={total_chars} -> {manifest_path.name}")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["es", "en", "both"], default="both")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        raise FileNotFoundError("ffmpeg not found in PATH")

    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    langs = ["es", "en"] if args.lang == "both" else [args.lang]
    for lg in langs:
        generate_for_lang(master, lg, force=args.force)


if __name__ == "__main__":
    main()
