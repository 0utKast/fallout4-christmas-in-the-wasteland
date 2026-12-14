# -*- coding: utf-8 -*-
"""
sintetizar_audio_ney_en.py -- Complete English Voice & Spoken Audio Synthesis
for "Christmas in the Wasteland" (eleven_v4, 44.1 kHz mono s16, .wav master + .xwm 48 kbps).

Generates in isolated English folders:
  - assets/voices_en/      (369 dialogue GREE+SCEN clips + 234 DC HELO clips = 603 .xwm + FonixData.cdf)
  - assets/audio_master_en/ (wav/txt cache)
  - assets/sound/FX/NEY_en/ (NEY_Holocinta_Madre.xwm + NEY_Radio_Clara_1047.xwm)
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import ney_data_en as DATA_EN

AUDIO_MASTER_ES_DIR = THIS_DIR / "assets" / "audio_master_es"
AUDIO_MASTER_EN_DIR = THIS_DIR / "assets" / "audio_master_en"
VOICES_ES_DIR = THIS_DIR / "assets" / "voices_es"
VOICES_EN_DIR = THIS_DIR / "assets" / "voices_en"
SFX_EN_DIR = THIS_DIR / "assets" / "sound" / "FX" / "NEY_en"

FO4_ROOT = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4")
XWMAENCODE_BIN = FO4_ROOT / "Tools" / "Audio" / "xwmaencode.exe"
FFMPEG_BIN = Path(shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE")

CAST_EN = {
    "NEY_VTYP_Santa": "Gqe8GJJLg3haJkTwYj2L",       # SANTA voice from Christmas time
    "NEY_VTYP_ClaraBuci": "cgSgspJ2msm6clMCkdW9",   # Jessica
    "NEY_VTYP_MadreClara": "hpp4J3VqNfWAUOO0d1Us",  # Bella
    "NEY_VTYP_Tomas": "N2lVS1w4EtoT3dr4eOWO",       # Callum
    "NEY_VTYP_Mateo": "YXpFCvM1S3JbWEJhoskW",       # Wyatt
    "NEY_VTYP_Caleb": "dHSsq9ijrOaozZjjf5Sg",       # Blake
    "NEY_VTYP_Marta": "XrExE9yKIg1WjnnlVkGX",       # Matilda
    "PlayerVoiceMale01": "nPczCjzI2devNBz1zQrb",    # Brian
    "PlayerVoiceFemale01": "EXAVITQu4vr4xnSDxMaL",  # Sarah
}

DC_HELLO_CAST_EN = {
    "M1": "iP95p4xoKVk53GoZ742B",  # Chris
    "M2": "CwhRBWXzGAHq8TQ4Fs17",  # Roger
    "F1": "hpp4J3VqNfWAUOO0d1Us",  # Bella
    "F2": "XrExE9yKIg1WjnnlVkGX",  # Matilda
}

NPC_FID_TO_VTYP = {
    DATA_EN.FID_NPC_CLARA: "NEY_VTYP_ClaraBuci",
    DATA_EN.FID_NPC_SANTA: "NEY_VTYP_Santa",
    DATA_EN.FID_NPC_TOMAS: "NEY_VTYP_Tomas",
    DATA_EN.FID_NPC_MATEO: "NEY_VTYP_Mateo",
    DATA_EN.FID_NPC_CALEB: "NEY_VTYP_Caleb",
    DATA_EN.FID_NPC_MARTA: "NEY_VTYP_Marta",
}

ALIAS_TO_VTYP = {
    DATA_EN.ALIAS_CLARA: "NEY_VTYP_ClaraBuci",
    DATA_EN.ALIAS_SANTA: "NEY_VTYP_Santa",
    DATA_EN.ALIAS_TOMAS: "NEY_VTYP_Tomas",
    DATA_EN.ALIAS_MATEO: "NEY_VTYP_Mateo",
    DATA_EN.ALIAS_CALEB: "NEY_VTYP_Caleb",
    DATA_EN.ALIAS_MARTA: "NEY_VTYP_Marta",
}

_PRINT_LOCK = threading.Lock()


def load_api_key() -> str:
    val = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if val:
        return val
    env_path = ROOT_DIR / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("ELEVENLABS_API_KEY="):
                return s.split("=", 1)[1].strip().strip("\"'")
    raise RuntimeError(f"ELEVENLABS_API_KEY not found in env or {env_path}")


def el_tts_with_retry(api_key: str, voice_id: str, text: str, max_retries: int = 5) -> bytes:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
    payload = {
        "text": text,
        "model_id": "eleven_v4",
        "language_code": "en",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.82},
    }
    data_b = json.dumps(payload).encode("utf-8")
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(url, data=data_b, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            body = err.read().decode("utf-8", errors="ignore")
            last_err = RuntimeError(f"ElevenLabs HTTP {err.code} (voice={voice_id}): {body}")
            if err.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                time.sleep(min(2.0 * (2 ** (attempt - 1)), 20.0))
                continue
            raise last_err from err
        except (urllib.error.URLError, TimeoutError) as err:
            last_err = err
            if attempt < max_retries:
                time.sleep(min(2.0 * attempt, 12.0))
                continue
            raise
    assert last_err is not None
    raise last_err


def ensure_fonixdata() -> Path:
    VOICES_EN_DIR.mkdir(parents=True, exist_ok=True)
    dst = VOICES_EN_DIR / "FonixData.cdf"
    if not dst.exists():
        for cand in [
            VOICES_ES_DIR / "FonixData.cdf",
            ROOT_DIR / "cronicas_refugio_13" / "assets" / "voices_en" / "FonixData.cdf",
            ROOT_DIR / "cronicas_refugio_13" / "assets" / "voices_es" / "FonixData.cdf",
        ]:
            if cand.exists():
                shutil.copy2(cand, dst)
                break
    if not dst.exists():
        raise FileNotFoundError("FonixData.cdf not found in workspace.")
    return dst


def encode_wav_to_xwm(wav_path: Path, xwm_path: Path) -> None:
    xwm_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [str(XWMAENCODE_BIN), "-b", "48000", str(wav_path), str(xwm_path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def convert_mp3_bytes_to_wav(raw_mp3: bytes, wav_path: Path, af_filter: str = "highpass=f=65,alimiter=limit=0.88") -> None:
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
        tf.write(raw_mp3)
        tmp_mp3 = Path(tf.name)
    try:
        subprocess.run(
            [
                str(FFMPEG_BIN),
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(tmp_mp3),
                "-af",
                af_filter,
                "-ar",
                "44100",
                "-ac",
                "1",
                "-sample_fmt",
                "s16",
                str(wav_path),
            ],
            check=True,
        )
    finally:
        tmp_mp3.unlink(missing_ok=True)


def build_text_cache_bank() -> dict[str, tuple[bytes, bytes]]:
    bank: dict[str, tuple[bytes, bytes]] = {}
    if not VOICES_EN_DIR.exists():
        return bank
    for txt_p in VOICES_EN_DIR.rglob("*.txt"):
        wav_p = txt_p.with_suffix(".wav")
        xwm_p = txt_p.with_suffix(".xwm")
        if wav_p.exists() and xwm_p.exists():
            ck = txt_p.read_text(encoding="utf-8")
            if ck not in bank:
                bank[ck] = (wav_p.read_bytes(), xwm_p.read_bytes())
    return bank


def synth_one_clip_job(
    api_key: str,
    job: tuple[str, str, int, int, str],
    text_bank: dict[str, tuple[bytes, bytes]],
) -> str:
    vtyp, voice_id, low_fid, resp_idx, text = job
    v_dir = VOICES_EN_DIR / vtyp
    m_dir = AUDIO_MASTER_EN_DIR / vtyp
    v_dir.mkdir(parents=True, exist_ok=True)
    m_dir.mkdir(parents=True, exist_ok=True)

    base = f"{low_fid:08X}_{resp_idx}"
    wav_path = v_dir / f"{base}.wav"
    master_path = m_dir / f"{base}.wav"
    xwm_path = v_dir / f"{base}.xwm"
    txt_cache = v_dir / f"{base}.txt"
    cache_key = f"v4_en|{voice_id}|{text}"

    if xwm_path.exists() and wav_path.exists() and txt_cache.exists() and txt_cache.read_text(encoding="utf-8") == cache_key:
        if not master_path.exists():
            shutil.copy2(wav_path, master_path)
        return "cached"

    if cache_key in text_bank:
        wav_bytes, xwm_bytes = text_bank[cache_key]
        wav_path.write_bytes(wav_bytes)
        xwm_path.write_bytes(xwm_bytes)
        master_path.write_bytes(wav_bytes)
        txt_cache.write_text(cache_key, encoding="utf-8")
        return "reused_by_text"

    with _PRINT_LOCK:
        print(f"  [TTS EN] {vtyp}/{base}: {text[:68]}...")
    raw_mp3 = el_tts_with_retry(api_key, voice_id, text)
    convert_mp3_bytes_to_wav(raw_mp3, wav_path)
    shutil.copy2(wav_path, master_path)
    encode_wav_to_xwm(wav_path, xwm_path)
    txt_cache.write_text(cache_key, encoding="utf-8")
    return "synthesized"


def synth_dc_christmas_hellos(api_key: str, active_bases: set[tuple[str, str]], stats: dict[str, int]) -> int:
    master_dir = AUDIO_MASTER_EN_DIR / "dc_hellos"
    master_dir.mkdir(parents=True, exist_ok=True)

    def synth_master(item: dict) -> tuple[dict, Path, str]:
        low_fid = item["info_fid"] & 0x00FFFFFF
        stem = f"{low_fid:08X}_1"
        voice_id = DC_HELLO_CAST_EN[item["voice_slot"]]
        text = item["text"]
        cache_key = f"v4_en|{voice_id}|{text}"

        m_wav = master_dir / f"{stem}.wav"
        m_xwm = master_dir / f"{stem}.xwm"
        m_txt = master_dir / f"{stem}.txt"

        if m_xwm.exists() and m_wav.exists() and m_txt.exists() and m_txt.read_text(encoding="utf-8") == cache_key:
            return item, m_xwm, "cached"

        with _PRINT_LOCK:
            print(f"  [TTS EN DC HELO] {stem} ({item['voice_slot']}): {text[:68]}...")
        raw_mp3 = el_tts_with_retry(api_key, voice_id, text)
        convert_mp3_bytes_to_wav(raw_mp3, m_wav)
        encode_wav_to_xwm(m_wav, m_xwm)
        m_txt.write_text(cache_key, encoding="utf-8")
        return item, m_xwm, "synthesized"

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(synth_master, DATA_EN.DC_CHRISTMAS_HELLOS_ES))

    distributed = 0
    for item, m_xwm, status in results:
        stats[status] += 1
        stem = f"{item['info_fid'] & 0x00FFFFFF:08X}_1"
        target_vtyps = DATA_EN.DC_CITIZEN_VTYPS_MALE if item["sex"] == "M" else DATA_EN.DC_CITIZEN_VTYPS_FEMALE
        for _vfid, vtyp_edid in target_vtyps:
            dst_dir = VOICES_EN_DIR / vtyp_edid
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(m_xwm, dst_dir / f"{stem}.xwm")
            active_bases.add((vtyp_edid, stem))
            distributed += 1

    print(f"[DC HELO EN] {len(DATA_EN.DC_CHRISTMAS_HELLOS_ES)} master lines -> {distributed} .xwm clips distributed.")
    return distributed


def synth_special_radio_and_holotape_en(api_key: str) -> None:
    SFX_EN_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_MASTER_EN_DIR.mkdir(parents=True, exist_ok=True)
    melody_wav = AUDIO_MASTER_ES_DIR / "melodia_noche_de_paz.wav"
    if not melody_wav.exists():
        raise FileNotFoundError(f"Missing {melody_wav}; run generar_audicion_voces_ney.py first.")

    # 1. Mother's holotape (English voice + Silent Night instrumental)
    holo_wav = AUDIO_MASTER_EN_DIR / "NEY_Holocinta_Madre.wav"
    holo_xwm = SFX_EN_DIR / "NEY_Holocinta_Madre.xwm"
    holo_txt_cache = AUDIO_MASTER_EN_DIR / "NEY_Holocinta_Madre.txt"
    madre_txt = (
        "Hello, my little Clara... If you are listening to this at night, I want you to know that you "
        "don't have to be afraid of the dark. I know this world is no longer the one I wished to leave you; "
        "sometimes people forget how to look upward when they are only fighting to reach tomorrow. "
        "But never let the cold out there turn your heart to stone. Light one small lamp even if you think "
        "nobody sees it, play our song... and remember that as long as even one person can still hope for "
        "something good, Christmas has not died completely. Merry Christmas, sweetheart... listen."
    )
    holo_key = f"v4_en|{CAST_EN['NEY_VTYP_MadreClara']}|{madre_txt}"
    if not (holo_xwm.exists() and holo_wav.exists() and holo_txt_cache.exists() and holo_txt_cache.read_text(encoding="utf-8") == holo_key):
        print("[SFX EN] Synthesizing Mother's holotape...")
        madre_voice = AUDIO_MASTER_EN_DIR / "NEY_Madre_Clean_EN.wav"
        raw_mp3 = el_tts_with_retry(api_key, CAST_EN["NEY_VTYP_MadreClara"], madre_txt)
        convert_mp3_bytes_to_wav(raw_mp3, madre_voice)
        subprocess.run(
            [
                str(FFMPEG_BIN),
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(madre_voice),
                "-i",
                str(melody_wav),
                "-filter_complex",
                "[0:a]highpass=f=70,dynaudnorm=f=150:g=15:p=0.92:m=6,volume=4.5dB,alimiter=limit=0.92:level=disabled,apad=pad_dur=0.9[v];[1:a]afade=t=in:st=0:d=1.2,volume=0.82[m];[v][m]concat=n=2:v=0:a=1[out]",
                "-map",
                "[out]",
                "-ar",
                "44100",
                "-ac",
                "1",
                "-sample_fmt",
                "s16",
                str(holo_wav),
            ],
            check=True,
        )
        encode_wav_to_xwm(holo_wav, holo_xwm)
        holo_txt_cache.write_text(holo_key, encoding="utf-8")

    with wave.open(str(holo_wav), "rb") as wf:
        holo_dur = wf.getnframes() / float(wf.getframerate())
    print(f"[SFX EN] NEY_Holocinta_Madre.wav duration = {holo_dur:.2f} s (timer=67.0 s)")
    assert holo_dur <= 67.0, f"English holotape exceeds 67.0 s timer: {holo_dur:.2f} s"

    # 2. Clara's initial radio broadcast on 104.7 MHz
    r_clara_wav = AUDIO_MASTER_EN_DIR / "NEY_Radio_Clara_1047.wav"
    r_clara_xwm = SFX_EN_DIR / "NEY_Radio_Clara_1047.xwm"
    r_clara_cache = AUDIO_MASTER_EN_DIR / "NEY_Radio_Clara_1047.txt"
    clara_radio_txt = (
        "Hello? Is anyone out there on this frequency? No... this isn't a distress call, sorry if I startled anyone. "
        "My name's Clara, I'm down at the old overlook northwest of Diamond City. I'm just trying to get an old "
        "transmitter working, and I need one tube that isn't blown. If anybody nearby hears me and has a minute, please stop by."
    )
    rc_key = f"v4_en|{CAST_EN['NEY_VTYP_ClaraBuci']}|{clara_radio_txt}"
    if not (r_clara_xwm.exists() and r_clara_wav.exists() and r_clara_cache.exists() and r_clara_cache.read_text(encoding="utf-8") == rc_key):
        print("[Radio EN] Synthesizing Clara 104.7 MHz broadcast...")
        raw_mp3 = el_tts_with_retry(api_key, CAST_EN["NEY_VTYP_ClaraBuci"], clara_radio_txt)
        convert_mp3_bytes_to_wav(
            raw_mp3,
            r_clara_wav,
            af_filter="highpass=f=220,lowpass=f=3800,alimiter=limit=0.86,apad=pad_dur=3.5",
        )
        encode_wav_to_xwm(r_clara_wav, r_clara_xwm)
        r_clara_cache.write_text(rc_key, encoding="utf-8")


def main() -> None:
    api_key = load_api_key()
    ensure_fonixdata()

    text_bank = build_text_cache_bank()
    stats = {"cached": 0, "reused_by_text": 0, "synthesized": 0}
    active_bases: set[tuple[str, str]] = set()
    jobs: list[tuple[str, str, int, int, str]] = []

    for gdef in DATA_EN.GREETING_INFOS:
        vtyp = NPC_FID_TO_VTYP[gdef["npc_base_fid"]]
        low_fid = gdef["info_fid"] & 0x00FFFFFF
        for r_idx, (sub_txt, _tts) in enumerate(gdef["responses"], 1):
            jobs.append((vtyp, CAST_EN[vtyp], low_fid, r_idx, sub_txt))
            active_bases.add((vtyp, f"{low_fid:08X}_{r_idx}"))

    for sdef in DATA_EN.SCENE_DEFINITIONS:
        npc_vtyp = ALIAS_TO_VTYP[sdef["actor_idx"]]
        for act in sdef["actions"]:
            for slot in act["options"]:
                for var in slot.get("variants", [slot]):
                    p_low = var["p_info"] & 0x00FFFFFF
                    p_txt = var["p_sub"]
                    for pv in ("PlayerVoiceMale01", "PlayerVoiceFemale01"):
                        jobs.append((pv, CAST_EN[pv], p_low, 1, p_txt))
                        active_bases.add((pv, f"{p_low:08X}_1"))
                    n_low = var["n_info"] & 0x00FFFFFF
                    for r_idx, (sub_txt, _tts) in enumerate(var["n_responses"], 1):
                        jobs.append((npc_vtyp, CAST_EN[npc_vtyp], n_low, r_idx, sub_txt))
                        active_bases.add((npc_vtyp, f"{n_low:08X}_{r_idx}"))

    print(f"[Audio EN] Processing {len(jobs)} GREE/SCEN dialogue clips (max_workers=4)...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for res in pool.map(lambda j: synth_one_clip_job(api_key, j, text_bank), jobs):
            stats[res] += 1

    synth_dc_christmas_hellos(api_key, active_bases, stats)

    # Clean up orphans only inside VOICES_EN_DIR
    removed_orphans = 0
    for fpath in list(VOICES_EN_DIR.rglob("*")):
        if fpath.is_file() and fpath.suffix.lower() in (".wav", ".xwm", ".txt"):
            vtyp = fpath.parent.name
            if (vtyp, fpath.stem) not in active_bases:
                fpath.unlink()
                removed_orphans += 1

    synth_special_radio_and_holotape_en(api_key)

    xwm_total = sum(1 for _ in VOICES_EN_DIR.rglob("*.xwm"))
    print(
        f"[Audio EN] Completed: {len(jobs)} GREE/SCEN + DC HELO -> {xwm_total} .xwm files in voices_en "
        f"(cached={stats['cached']}, reused={stats['reused_by_text']}, synthesized={stats['synthesized']}, orphans_removed={removed_orphans})."
    )
    assert xwm_total == 603, f"Expected 603 .xwm files in voices_en, found {xwm_total}"


if __name__ == "__main__":
    main()
