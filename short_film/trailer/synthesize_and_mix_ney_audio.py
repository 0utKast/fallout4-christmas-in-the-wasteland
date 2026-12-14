# -*- coding: utf-8 -*-
"""
synthesize_and_mix_ney_audio.py
===============================
1. Composes 3 original Fallout/Holiday cinematic scores via ElevenLabs Music API
   (music_v2_5 with music_v1 fallback) spanning 150.00s.
2. Generates 4 bespoke holiday/radio/campfire SFX via ElevenLabs Sound Generation
   + decodes the native Truce Bell chime (NEY_Campana_Tregua.xwm).
3. Synthesizes 11 English trailer announcer blocks (John Doe Deep, eleven_v4, lang=en)
   timed tightly to the 16-clip 4K timeline.
4. Trims and normalizes 4 iconic studio EN voice lines from assets/audio_master_en/
   (Clara Buci + Nicholas/Santa) at exact sentence pauses with zero overlap.
5. Mixes smoothly ducked 150.00s @ 48 kHz stereo WAV master into
   KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN/01_AUDIO/00_MASTER_AUDIO_150S_CHRISTMAS_WASTELAND_EN.wav.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

WORK_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = WORK_DIR.parent
MANIFEST_PATH = WORK_DIR / "clips_manifest.json"
KIT_DIR = ROOT_DIR / "KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN"
AUDIO_DIR = KIT_DIR / "01_AUDIO"
STEMS_DIR = AUDIO_DIR / "stems_individuales"
MUSIC_CACHE_DIR = STEMS_DIR / "music_elevenlabs"
SFX_CACHE_DIR = STEMS_DIR / "sfx_elevenlabs"

STUDIO_EN_DIR = ROOT_DIR / "assets" / "audio_master_en"
TRUCE_BELL_XWM = ROOT_DIR / "assets" / "sound" / "FX" / "NEY" / "NEY_Campana_Tregua.xwm"

FFMPEG_BIN = shutil.which("ffmpeg") or "ffmpeg"
SR = 48000
TOTAL_SEC = 150.0
TOTAL_SAMPLES = int(TOTAL_SEC * SR)

NARRATOR_VOICE_ID = "EiNlNiXeDU1pqqOPrYMO"  # John Doe Deep (EN trailer announcer)

MUSIC_SPECS = [
    {
        "id": "01_NEY_Winter_Signal_And_Hope",
        "length_ms": 58000,
        "prompt": (
            "Melancholic winter cello and delicate vintage music box motif over soft frosty wind ambience "
            "for 10 seconds, swelling warmly into heartfelt acoustic strings, gentle acoustic guitar, and luminous celesta "
            "like a lonely Christmas beacon in a quiet post-apocalyptic night, 84 BPM, instrumental"
        ),
    },
    {
        "id": "02_NEY_Sparks_Of_Kindness",
        "length_ms": 60000,
        "prompt": (
            "Uplifting warm cinematic folk-orchestral score with fingerpicked acoustic guitar, soft subtle sleigh bells, "
            "warm French horns, and soaring cello strings building hopeful emotional momentum, 96 BPM, instrumental"
        ),
    },
    {
        "id": "03_NEY_Truce_And_Diamond_City_Miracle",
        "length_ms": 54000,
        "prompt": (
            "Emotional cinematic orchestral swell transitioning from solemn brass and clear bronze chimes into a "
            "triumphant, heartwarming holiday orchestral finale with shimmering strings, warm brass, and gentle bells "
            "resolving on a luminous sustained major chord, 102 BPM, instrumental"
        ),
    },
]

SFX_SPECS = [
    ("ney_sfx_radio_tune", 2.2, "Vintage 1950s tube ham radio tuning static resolving into a warm glowing signal chime"),
    ("ney_sfx_hearth_swell", 3.0, "Cozy crackling wood campfire rising into a gentle magical winter orchestral shimmer"),
    ("ney_sfx_musicbox_chime", 2.5, "Delicate antique wind-up music box playing a bright warm nostalgic lullaby phrase"),
    ("ney_sfx_miracle_swell", 3.2, "Warm festive orchestral shimmer with distant gentle winter sleigh chimes and triumphant resonant chord"),
]

# Verified non-overlapping studio voice clips from assets/audio_master_en/
STUDIO_CLIPS = [
    ("NEY_VTYP_ClaraBuci/00000964_1.wav", 0.00, 8.72, 0.50, "Clara Cold Open"),
    ("NEY_VTYP_Santa/000009B0_1.wav", 0.00, 10.90, 55.20, "Nicholas Campfire Philosophy"),
    # 3.82s..14.30s = "I am crossing it out forever. If two enemies can share bread without shooting at the edge of the world's end, this world deserves Christmas."
    ("NEY_VTYP_Santa/00000A76_1.wav", 3.82, 14.30, 113.20, "Nicholas Truce Turning Point"),
    ("NEY_VTYP_Santa/00000AB2_1.wav", 0.00, 4.64, 144.30, "Nicholas Closing Sign-Off"),
]

NARRATOR_BLOCKS = [
    {
        "id": "N01",
        "start_sec": 16.20,
        "max_end": 24.80,
        "text": "A faint radio broadcast breaks the winter silence. Tune your Pip-Boy to one-oh-four point seven megahertz and follow the Winter Signal.",
    },
    {
        "id": "N02",
        "start_sec": 25.40,
        "max_end": 34.80,
        "text": "Beneath the ruins, Clara Buci still clings to her mother's holiday tape, told through over six hundred studio voice lines in English and Spanish.",
    },
    {
        "id": "N03",
        "start_sec": 35.40,
        "max_end": 44.50,
        "text": "Repair her antique ham radio, light a single small tree, and send an old Christmas melody across the frozen Commonwealth.",
    },
    {
        "id": "N04",
        "start_sec": 45.30,
        "max_end": 54.60,
        "text": "High in the dark hills, someone answers. Beside a lonely campfire waits an old traveler in a crimson coat, searching for proof that kindness survives.",
    },
    {
        "id": "N05",
        "start_sec": 66.80,
        "max_end": 75.60,
        "text": "Embark on a non-violent holiday quest to uncover three quiet sparks of humanity hidden across the Wasteland.",
    },
    {
        "id": "N06",
        "start_sec": 76.40,
        "max_end": 84.60,
        "text": "Fix Thomas's roadside water pump, a ghoul who shares clean water at dawn, and slip a handcrafted gift inside his cooler.",
    },
    {
        "id": "N07",
        "start_sec": 85.40,
        "max_end": 94.50,
        "text": "Visit Matthew's lamplit workshop, where an old craftsman repairs broken teddy bears and toy cars for children of the ruins.",
    },
    {
        "id": "N08",
        "start_sec": 95.40,
        "max_end": 103.50,
        "text": "Recover an intact wind-up spring from a scavenger camp and bring his starlight music box back to life.",
    },
    {
        "id": "N09",
        "start_sec": 104.30,
        "max_end": 112.20,
        "text": "Then face the hardest test at dawn: starving raiders, a cornered caravan, and a Truce Bell forged for peace.",
    },
    {
        "id": "N10",
        "start_sec": 124.50,
        "max_end": 133.50,
        "text": "Witness Diamond City awaken under garlands, golden lanterns, holiday music, and dozens of warm festive greetings.",
    },
    {
        "id": "N11",
        "start_sec": 134.20,
        "max_end": 143.40,
        "text": "Featuring a custom 3D Nicholas, zero Creation Club, and full Fallout 4 one-ten-one-sixty-three and Next-Gen support, 100 percent free.",
    },
]


def load_elevenlabs_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if k:
        return k
    for envp in (
        ROOT_DIR / ".env",
        ROOT_DIR.parent / ".env",
        pathlib.Path.home() / ".env",
    ):
        if envp.is_file():
            for ln in envp.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "ELEVENLABS_API_KEY" in ln and "=" in ln:
                    val = ln.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val
    raise RuntimeError("Missing ELEVENLABS_API_KEY in environment or .env")


def decode_stereo_f32(path: pathlib.Path) -> np.ndarray:
    cmd = [FFMPEG_BIN, "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def apply_fades(arr: np.ndarray, fade_in_s: float = 0.04, fade_out_s: float = 0.06) -> np.ndarray:
    n = len(arr)
    fi = min(n, int(round(fade_in_s * SR)))
    fo = min(n, int(round(fade_out_s * SR)))
    if fi > 0:
        arr[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        arr[n - fo :] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return arr


def trim_silence(arr: np.ndarray, thresh: float = 0.005, pad_s: float = 0.03) -> np.ndarray:
    amp = np.abs(arr).max(axis=1)
    idx = np.where(amp > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(round(pad_s * SR))
    return arr[max(0, int(idx[0]) - pad) : min(len(arr), int(idx[-1]) + 1 + pad)].copy()


def trim_trailing_silence(arr: np.ndarray, thresh: float = 0.006, pad_s: float = 0.25) -> np.ndarray:
    amp = np.abs(arr).max(axis=1)
    idx = np.where(amp > thresh)[0]
    if len(idx) == 0:
        return arr
    return arr[: min(len(arr), int(idx[-1]) + 1 + int(round(pad_s * SR)))].copy()


def normalize_rms(arr: np.ndarray, target_rms: float = 0.22, max_peak: float = 0.90) -> np.ndarray:
    active = np.abs(arr).mean(axis=1) > 0.015
    rms = float(np.sqrt(np.mean(arr[active] ** 2))) if np.any(active) else float(np.sqrt(np.mean(arr ** 2)))
    if rms > 1e-6:
        arr = arr * (target_rms / rms)
    peak = float(np.max(np.abs(arr)))
    if peak > max_peak:
        arr = np.tanh(arr / max_peak) * max_peak
    return arr.astype(np.float32)


def place_clip(bus: np.ndarray, clip: np.ndarray, start_sec: float, gain: float = 1.0) -> None:
    s0 = int(round(start_sec * SR))
    if s0 >= TOTAL_SAMPLES or s0 + len(clip) <= 0:
        return
    c_start = max(0, -s0)
    b_start = max(0, s0)
    length = min(len(clip) - c_start, TOTAL_SAMPLES - b_start)
    if length > 0:
        bus[b_start : b_start + length] += clip[c_start : c_start + length] * gain


def save_wav16(path: pathlib.Path, arr: np.ndarray) -> None:
    pcm16 = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())


def ensure_elevenlabs_music(api_key: str) -> list[pathlib.Path]:
    MUSIC_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    paths: list[pathlib.Path] = []
    print("\n=== Composing 3 Custom Holiday Scores via ElevenLabs Music API ===")
    for spec in MUSIC_SPECS:
        dst = MUSIC_CACHE_DIR / f"{spec['id']}.mp3"
        if dst.is_file() and dst.stat().st_size > 50000:
            print(f"  [CACHED] {dst.name}")
            paths.append(dst)
            continue
        composed = False
        for model_id in ("music_v2_5", "music_v1"):
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
                data=json.dumps({
                    "prompt": spec["prompt"],
                    "music_length_ms": spec["length_ms"],
                    "force_instrumental": True,
                    "model_id": model_id,
                }).encode("utf-8"),
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=220) as r:
                    dst.write_bytes(r.read())
                    print(f"  [COMPOSED] {dst.name} ({model_id}, {dst.stat().st_size / 1024:.0f} KB)")
                    composed = True
                    break
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", errors="replace")
                if e.code in (401, 402, 403):
                    raise RuntimeError(f"ELEVENLABS_MUSIC_BLOCKED HTTP {e.code}: {body[:300]}")
                print(f"  [WARN] {spec['id']} {model_id} HTTP {e.code}: {body[:200]}")
        if not composed:
            raise RuntimeError(f"Failed composing music track {spec['id']}")
        paths.append(dst)
    return paths


def ensure_elevenlabs_sfx(api_key: str) -> dict[str, pathlib.Path]:
    SFX_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, pathlib.Path] = {}
    print("\n=== Generating 4 Custom SFX via ElevenLabs ===")
    for sid, dur_s, prompt in SFX_SPECS:
        dst = SFX_CACHE_DIR / f"{sid}.mp3"
        if not dst.is_file() or dst.stat().st_size < 2000:
            req = urllib.request.Request(
                "https://api.elevenlabs.io/v1/sound-generation",
                data=json.dumps({
                    "text": prompt,
                    "duration_seconds": dur_s,
                    "prompt_influence": 0.45,
                }).encode("utf-8"),
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                dst.write_bytes(r.read())
            print(f"  [SFX] {dst.name} ({dst.stat().st_size / 1024:.0f} KB)")
        else:
            print(f"  [CACHED] {dst.name}")
        out[sid] = dst
    return out


def synthesize_narrator(api_key: str) -> list[tuple[dict, pathlib.Path]]:
    out_folder = STEMS_DIR / "narrator_john_doe_deep"
    out_folder.mkdir(parents=True, exist_ok=True)
    eq_filter = (
        "highpass=f=65,"
        "equalizer=f=120:width_type=q:width=1.2:g=2.2,"
        "equalizer=f=3200:width_type=q:width=1.5:g=2.0,"
        "acompressor=threshold=-18dB:ratio=3.0:attack=10:release=110:makeup=2.0"
    )
    results: list[tuple[dict, pathlib.Path]] = []
    print("\n=== Synthesizing 11 English Trailer Narrator Blocks (John Doe Deep, eleven_v4) ===")
    for block in NARRATOR_BLOCKS:
        bid = block["id"]
        raw_mp3 = out_folder / f"{bid}_raw.mp3"
        wav_out = out_folder / f"{bid}_48k.wav"

        if not raw_mp3.is_file() or raw_mp3.stat().st_size < 2000:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{NARRATOR_VOICE_ID}?output_format=mp3_44100_192"
            payload = {
                "text": block["text"],
                "model_id": "eleven_v4",
                "language_code": "en",
                "voice_settings": {"stability": 0.48, "similarity_boost": 0.80},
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
            with urllib.request.urlopen(req, timeout=90) as resp:
                raw_mp3.write_bytes(resp.read())

        tmp_wav = out_folder / f"_eq_{bid}.wav"
        subprocess.run(
            [FFMPEG_BIN, "-y", "-loglevel", "error", "-i", str(raw_mp3), "-af", eq_filter, "-ar", str(SR), "-ac", "2", str(tmp_wav)],
            check=True,
        )
        arr = trim_silence(decode_stereo_f32(tmp_wav))
        dur = len(arr) / SR
        avail = block["max_end"] - block["start_sec"]
        if dur > avail:
            tempo = min(1.24, (dur + 0.06) / avail)
            print(f"  [TEMPO {tempo:.3f}x] block {bid}: raw_dur={dur:.2f}s > avail={avail:.2f}s")
            save_wav16(tmp_wav, arr)
            tmp_spd = out_folder / f"_spd_{bid}.wav"
            subprocess.run(
                [FFMPEG_BIN, "-y", "-loglevel", "error", "-i", str(tmp_wav), "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "2", str(tmp_spd)],
                check=True,
            )
            arr = trim_silence(decode_stereo_f32(tmp_spd))
            tmp_spd.unlink(missing_ok=True)
            dur = len(arr) / SR

        tmp_wav.unlink(missing_ok=True)
        arr = apply_fades(normalize_rms(arr, target_rms=0.22, max_peak=0.90), 0.025, 0.045)
        save_wav16(wav_out, arr)
        end_t = block["start_sec"] + dur
        assert end_t <= block["max_end"] + 0.12, f"Block {bid} exceeded window: {end_t:.2f}s > {block['max_end']:.2f}s"
        print(f"  [OK] {wav_out.name}: {block['start_sec']:.2f}s -> {end_t:.2f}s (dur={dur:.2f}s <= {block['max_end']:.2f}s)")
        results.append((block, wav_out))
    return results


def load_studio_clips() -> list[tuple[float, float, str, np.ndarray]]:
    out_dir = STEMS_DIR / "character_studio_lines"
    out_dir.mkdir(parents=True, exist_ok=True)
    items: list[tuple[float, float, str, np.ndarray]] = []
    print("\n=== Loading 4 Studio Character Voice Lines (Clara & Nicholas) ===")
    for rel_fn, cut0, cut1, place_t, lbl in STUDIO_CLIPS:
        src = STUDIO_EN_DIR / rel_fn
        assert src.is_file(), f"Missing studio EN WAV: {src}"
        arr = decode_stereo_f32(src)
        s0, s1 = int(round(cut0 * SR)), min(len(arr), int(round(cut1 * SR)))
        seg = arr[s0:s1].copy()
        seg = apply_fades(normalize_rms(seg, target_rms=0.215, max_peak=0.90), 0.025, 0.05)
        slug = lbl.lower().replace(" ", "_")
        out_w = out_dir / f"{slug}.wav"
        save_wav16(out_w, seg)
        dur = len(seg) / SR
        print(f"  [STUDIO] {lbl}: {place_t:.2f}s -> {place_t + dur:.2f}s (dur={dur:.2f}s from {rel_fn})")
        items.append((place_t, place_t + dur, lbl, seg))
    return items


def build_music_bed(music_paths: list[pathlib.Path]) -> np.ndarray:
    bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    m1 = trim_trailing_silence(decode_stereo_f32(music_paths[0]), thresh=0.006, pad_s=0.25)
    m2 = trim_trailing_silence(decode_stereo_f32(music_paths[1]), thresh=0.006, pad_s=0.25)
    m3 = trim_trailing_silence(decode_stereo_f32(music_paths[2]), thresh=0.006, pad_s=0.25)

    m1 = normalize_rms(m1, target_rms=0.235, max_peak=0.92)
    m2 = normalize_rms(m2, target_rms=0.235, max_peak=0.92)
    m3 = normalize_rms(m3, target_rms=0.240, max_peak=0.92)

    m3_dur = min(len(m3) / SR, 52.0)
    m3_seg = m3[: int(round(m3_dur * SR))].copy()
    m3_start = TOTAL_SEC - (len(m3_seg) / SR)

    m1_dur = min(len(m1) / SR, 54.0)
    m1_seg = m1[: int(round(m1_dur * SR))].copy()
    m2_start = max(44.0, (len(m1_seg) / SR) - 3.0)
    m2_needed = (m3_start + 3.0) - m2_start
    assert m2_needed > 18.0 and int(m2_needed * SR) <= len(m2), f"m2 span mismatch: {m2_needed:.2f}s vs {len(m2)/SR:.2f}s"
    m2_seg = m2[: int(round(m2_needed * SR))].copy()

    m1_seg = apply_fades(m1_seg, 0.25, 3.00)
    m2_seg = apply_fades(m2_seg, 2.80, 3.00)
    m3_seg = apply_fades(m3_seg, 2.80, 0.45)

    place_clip(bus, m1_seg, 0.0, gain=0.95)
    place_clip(bus, m2_seg, m2_start, gain=0.95)
    place_clip(bus, m3_seg, m3_start, gain=0.98)
    print(f"  [MUSIC STITCH] M1(0->{len(m1_seg)/SR:.1f}s) -> M2({m2_start:.1f}->{m2_start+len(m2_seg)/SR:.1f}s) -> M3({m3_start:.1f}->150.0s)")
    return bus


def main() -> None:
    assert MANIFEST_PATH.exists(), f"Run extract_ney_clips.py first ({MANIFEST_PATH} missing)"
    api_key = load_elevenlabs_key()

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    STEMS_DIR.mkdir(parents=True, exist_ok=True)

    music_paths = ensure_elevenlabs_music(api_key)
    sfx_paths = ensure_elevenlabs_sfx(api_key)
    music_bus = build_music_bed(music_paths)
    save_wav16(AUDIO_DIR / "02_MUSIC_ONLY_150S_ELEVENLABS.wav", music_bus)

    narrator_items = synthesize_narrator(api_key)
    studio_items = load_studio_clips()

    voice_bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    sfx_bus = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    voice_windows: list[tuple[float, float, str]] = []

    for block, wpath in narrator_items:
        arr = decode_stereo_f32(wpath)
        st = float(block["start_sec"])
        place_clip(voice_bus, arr, st, gain=1.0)
        voice_windows.append((st, st + len(arr) / SR, f"Narrator {block['id']}"))

    for st, en, lbl, seg in studio_items:
        place_clip(voice_bus, seg, st, gain=1.0)
        voice_windows.append((st, en, lbl))

    voice_windows.sort(key=lambda w: w[0])
    print("\n=== Voice Timeline Overlap Check (150.00s) ===")
    for i, w in enumerate(voice_windows):
        print(f"  {w[0]:6.2f}s -> {w[1]:6.2f}s | {w[2]}")
        if i + 1 < len(voice_windows):
            nxt = voice_windows[i + 1]
            assert w[1] <= nxt[0] + 0.05, f"Voice overlap detected: {w} vs {nxt}"

    radio = apply_fades(decode_stereo_f32(sfx_paths["ney_sfx_radio_tune"]), 0.02, 0.20)
    place_clip(sfx_bus, radio, 15.6, gain=0.32)

    hearth = apply_fades(decode_stereo_f32(sfx_paths["ney_sfx_hearth_swell"]), 0.04, 0.25)
    place_clip(sfx_bus, hearth, 9.6, gain=0.40)
    place_clip(sfx_bus, hearth, 44.8, gain=0.32)

    mbox = apply_fades(decode_stereo_f32(sfx_paths["ney_sfx_musicbox_chime"]), 0.03, 0.25)
    place_clip(sfx_bus, mbox, 94.6, gain=0.35)

    if TRUCE_BELL_XWM.is_file():
        bell_wav = STEMS_DIR / "ney_truce_bell_48k.wav"
        subprocess.run(
            [FFMPEG_BIN, "-y", "-loglevel", "error", "-i", str(TRUCE_BELL_XWM), "-ar", str(SR), "-ac", "2", str(bell_wav)],
            check=True,
        )
        bell = apply_fades(normalize_rms(decode_stereo_f32(bell_wav), target_rms=0.18, max_peak=0.82), 0.01, 0.35)
        place_clip(sfx_bus, bell, 112.1, gain=0.48)

    miracle = apply_fades(decode_stereo_f32(sfx_paths["ney_sfx_miracle_swell"]), 0.04, 0.40)
    place_clip(sfx_bus, miracle, 123.6, gain=0.38)
    place_clip(sfx_bus, miracle, 146.7, gain=0.36)

    t_axis = np.arange(TOTAL_SAMPLES, dtype=np.float32) / SR
    music_env = np.full(TOTAL_SAMPLES, 0.65, dtype=np.float32)
    music_env[(t_axis >= 9.8) & (t_axis <= 16.0)] = 1.00
    for w0, w1, _ in voice_windows:
        mask = (t_axis >= max(0.0, w0 - 0.22)) & (t_axis <= min(TOTAL_SEC, w1 + 0.24))
        music_env[mask] = 0.29

    win_len = int(0.32 * SR)
    hann = np.hanning(win_len).astype(np.float32)
    hann /= hann.sum()
    env_smooth = np.convolve(np.pad(music_env, (win_len // 2, win_len // 2), mode="edge"), hann, mode="valid")[:TOTAL_SAMPLES]
    ducked_music = (music_bus * env_smooth[:, None]).astype(np.float32)

    final_mix = voice_bus + ducked_music + sfx_bus
    peak = float(np.max(np.abs(final_mix)))
    if peak > 0.96:
        final_mix = np.tanh(final_mix / 0.96) * 0.96

    assert len(final_mix) == TOTAL_SAMPLES
    save_wav16(AUDIO_DIR / "01_VOICES_ONLY_150S_CHRISTMAS_WASTELAND_EN.wav", voice_bus)
    out_master = AUDIO_DIR / "00_MASTER_AUDIO_150S_CHRISTMAS_WASTELAND_EN.wav"
    save_wav16(out_master, final_mix)
    print(f"[SAVED MASTER] {out_master} ({len(final_mix)/SR:.2f}s, peak={float(np.max(np.abs(final_mix))):.3f})")


if __name__ == "__main__":
    main()
