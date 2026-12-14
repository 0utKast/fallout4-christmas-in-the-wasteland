# -*- coding: utf-8 -*-
"""
sintetizar_audio_ney_es.py — Consolidación de Voice Design y síntesis completa ES
para «Navidad en el Yermo» (eleven_v4, 44.1 kHz mono s16, .wav maestro + .xwm 48 kbps).

Genera:
  - Consolidación idempotente de NEY_Nicolas_Santa_ES y NEY_Clara_Buci_ES en ElevenLabs
  - 100% de diálogos (GREE + SCEN de los 6 personajes + PlayerVoiceMale01/Female01)
  - Audios especiales: Holocinta de la madre, Emisión Clara 104.7 MHz, Melodía Santa 106.3 MHz,
    Campana de Tregua y Acorde Milagro de Diamond City
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import ney_data_es as DATA_ES

AUDIO_MASTER_DIR = THIS_DIR / "assets" / "audio_master_es"
VOICES_DIR = THIS_DIR / "assets" / "voices_es"
SFX_DIR = THIS_DIR / "assets" / "sound" / "FX" / "NEY"
MANIFEST_PATH = AUDIO_MASTER_DIR / "casting_manifest.json"
CAST_PATH = AUDIO_MASTER_DIR / "voice_cast_es.json"

FO4_ROOT = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4")
XWMAENCODE_BIN = FO4_ROOT / "Tools" / "Audio" / "xwmaencode.exe"
FFMPEG_BIN = Path(shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE")

# Elección aprobada por el usuario
APPROVED_GEN_IDS = {
    "NEY_VTYP_Santa": ("NEY_Nicolas_Santa_ES", "vtOhokMROwacrIBBnIF1", "Barítono cálido sereno de Nicolás / Santa (~65 años, es-ES)"),
    "NEY_VTYP_ClaraBuci": ("NEY_Clara_Buci_ES", "GHYS3HIs8vi9pLMLta61", "Joven adulta serena y cercana Clara Buci (~21 años, es-ES)"),
}

FIXED_VOICE_IDS = {
    "NEY_VTYP_MadreClara": "jovsUvShyxmt3L5fVTct",   # B_MedianaEdad_ES
    "NEY_VTYP_Tomas": "jxPbOtuKZgt42RKNOewV",        # B_ViejoDelMar_Rasposo_ES
    "NEY_VTYP_Mateo": "IQRmPIfl49zVNIgrBwTN",        # B_Vic_Chatarrero_ES
    "NEY_VTYP_Caleb": "qUEAHTK1ww4kyO7C2xuu",        # B_Viktor_Aspero_ES
    "NEY_VTYP_Marta": "VPwLhpPlxU9YXcBVpokJ",        # B_Brandt_Veterana_ES
    "PlayerVoiceMale01": "cjVigY5qzO86Huf0OWal",     # Eric (misma voz en Órbita-7, Crónicas R13, Loto de Jade, Prometeo)
    "PlayerVoiceFemale01": "EXAVITQu4vr4xnSDxMaL",   # Sarah (misma voz en Órbita-7, Crónicas R13, Loto de Jade, Prometeo)
}

NPC_FID_TO_VTYP = {
    DATA_ES.FID_NPC_CLARA: "NEY_VTYP_ClaraBuci",
    DATA_ES.FID_NPC_SANTA: "NEY_VTYP_Santa",
    DATA_ES.FID_NPC_TOMAS: "NEY_VTYP_Tomas",
    DATA_ES.FID_NPC_MATEO: "NEY_VTYP_Mateo",
    DATA_ES.FID_NPC_CALEB: "NEY_VTYP_Caleb",
    DATA_ES.FID_NPC_MARTA: "NEY_VTYP_Marta",
}

ALIAS_TO_VTYP = {
    DATA_ES.ALIAS_CLARA: "NEY_VTYP_ClaraBuci",
    DATA_ES.ALIAS_SANTA: "NEY_VTYP_Santa",
    DATA_ES.ALIAS_TOMAS: "NEY_VTYP_Tomas",
    DATA_ES.ALIAS_MATEO: "NEY_VTYP_Mateo",
    DATA_ES.ALIAS_CALEB: "NEY_VTYP_Caleb",
    DATA_ES.ALIAS_MARTA: "NEY_VTYP_Marta",
}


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
    raise RuntimeError(f"No se encontró ELEVENLABS_API_KEY en el entorno ni en {env_path}")


def el_request(api_key: str, method: str, endpoint: str, payload: dict | None = None) -> bytes:
    url = f"https://api.elevenlabs.io{endpoint}"
    data_b = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"xi-api-key": api_key}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data_b, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.read()
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"ElevenLabs HTTP {err.code} en {endpoint}: {body}") from err


def resolve_voice_cast(api_key: str) -> dict[str, str]:
    if CAST_PATH.exists():
        saved = json.loads(CAST_PATH.read_text(encoding="utf-8"))
        if all(k in saved for k in list(APPROVED_GEN_IDS.keys()) + list(FIXED_VOICE_IDS.keys())):
            changed = False
            for fk, fv in FIXED_VOICE_IDS.items():
                if saved.get(fk) != fv:
                    saved[fk] = fv
                    changed = True
            if changed:
                CAST_PATH.write_text(json.dumps(saved, indent=2, ensure_ascii=False), encoding="utf-8")
            return saved

    existing_by_name: dict[str, str] = {}
    voices_resp = json.loads(el_request(api_key, "GET", "/v1/voices").decode("utf-8"))
    for v in voices_resp.get("voices", []):
        existing_by_name[v.get("name", "")] = v["voice_id"]

    cast = dict(FIXED_VOICE_IDS)
    for vtyp, (vname, gvid, vdesc) in APPROVED_GEN_IDS.items():
        if vname in existing_by_name:
            cast[vtyp] = existing_by_name[vname]
            print(f"[Cast] Reutilizada voz consolidada {vname}: {cast[vtyp]}")
        else:
            print(f"[Cast] Consolidando {vname} (generated_voice_id={gvid})...")
            res = json.loads(
                el_request(
                    api_key,
                    "POST",
                    "/v1/text-to-voice/create-voice-from-preview",
                    {
                        "voice_name": vname,
                        "voice_description": vdesc,
                        "generated_voice_id": gvid,
                        "labels": {"project": "NavidadEnElYermo", "language": "es"},
                    },
                ).decode("utf-8")
            )
            cast[vtyp] = res["voice_id"]
            print(f"[Cast] Consolidada {vname} -> {cast[vtyp]}")

    CAST_PATH.parent.mkdir(parents=True, exist_ok=True)
    CAST_PATH.write_text(json.dumps(cast, indent=2, ensure_ascii=False), encoding="utf-8")
    return cast


def ensure_fonixdata() -> Path:
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    dst = VOICES_DIR / "FonixData.cdf"
    if not dst.exists():
        for cand in [
            ROOT_DIR / "cronicas_refugio_13" / "assets" / "voices_es" / "FonixData.cdf",
            ROOT_DIR / "cronicas_refugio_13" / "assets" / "voices_en" / "FonixData.cdf",
        ]:
            if cand.exists():
                shutil.copy2(cand, dst)
                break
    if not dst.exists():
        raise FileNotFoundError("No se encontró FonixData.cdf en el repositorio.")
    return dst


def encode_wav_to_xwm(wav_path: Path, xwm_path: Path) -> None:
    xwm_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [str(XWMAENCODE_BIN), "-b", "48000", str(wav_path), str(xwm_path)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def build_text_cache_bank() -> dict[str, tuple[bytes, bytes]]:
    """Indexa en memoria (v4|voice_id|text -> (wav_bytes, xwm_bytes)) antes de reescribir FormIDs."""
    bank: dict[str, tuple[bytes, bytes]] = {}
    if not VOICES_DIR.exists():
        return bank
    for txt_p in VOICES_DIR.rglob("*.txt"):
        wav_p = txt_p.with_suffix(".wav")
        xwm_p = txt_p.with_suffix(".xwm")
        if wav_p.exists() and xwm_p.exists():
            ck = txt_p.read_text(encoding="utf-8")
            if ck not in bank:
                bank[ck] = (wav_p.read_bytes(), xwm_p.read_bytes())
    return bank


def synthesize_line(
    api_key: str,
    vtyp: str,
    voice_id: str,
    low_fid: int,
    resp_idx: int,
    text: str,
    text_bank: dict[str, tuple[bytes, bytes]] | None = None,
    stats: dict[str, int] | None = None,
) -> Path:
    v_dir = VOICES_DIR / vtyp
    m_dir = AUDIO_MASTER_DIR / vtyp
    v_dir.mkdir(parents=True, exist_ok=True)
    m_dir.mkdir(parents=True, exist_ok=True)

    base = f"{low_fid:08X}_{resp_idx}"
    wav_path = v_dir / f"{base}.wav"
    master_path = m_dir / f"{base}.wav"
    xwm_path = v_dir / f"{base}.xwm"
    txt_cache = v_dir / f"{base}.txt"
    cache_key = f"v4|{voice_id}|{text}"

    if xwm_path.exists() and wav_path.exists() and txt_cache.exists() and txt_cache.read_text(encoding="utf-8") == cache_key:
        if not master_path.exists():
            shutil.copy2(wav_path, master_path)
        if stats is not None:
            stats["cached"] += 1
        return xwm_path

    if text_bank is not None and cache_key in text_bank:
        wav_bytes, xwm_bytes = text_bank[cache_key]
        wav_path.write_bytes(wav_bytes)
        xwm_path.write_bytes(xwm_bytes)
        master_path.write_bytes(wav_bytes)
        txt_cache.write_text(cache_key, encoding="utf-8")
        if stats is not None:
            stats["reused_by_text"] += 1
        return xwm_path

    print(f"  [TTS v4] {vtyp}/{base}: {text[:68]}...")
    raw_mp3 = el_request(
        api_key,
        "POST",
        f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        {
            "text": text,
            "model_id": "eleven_v4",
            "language_code": "es",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.82},
        },
    )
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
                "highpass=f=65,alimiter=limit=0.88",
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

    shutil.copy2(wav_path, master_path)
    encode_wav_to_xwm(wav_path, xwm_path)
    txt_cache.write_text(cache_key, encoding="utf-8")
    if stats is not None:
        stats["synthesized"] += 1
    return xwm_path


def synth_bell_and_miracle_sfx() -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    sr = 44100

    # 1. Campana de Tregua (tañido bronce cálido 2.8s)
    bell_wav = AUDIO_MASTER_DIR / "NEY_Campana_Tregua.wav"
    bell_xwm = SFX_DIR / "NEY_Campana_Tregua.xwm"
    if not bell_xwm.exists():
        t = np.arange(int(2.8 * sr), dtype=np.float64) / sr
        partials = [(587.33, 1.0, 0.95), (1174.66, 0.45, 0.65), (1408.0, 0.30, 0.55), (1760.0, 0.22, 0.42), (2349.32, 0.12, 0.28)]
        sig = np.zeros_like(t)
        for f_hz, amp, tau in partials:
            sig += amp * np.sin(2.0 * math.pi * f_hz * t) * np.exp(-t / tau)
        sig *= (1.0 - np.exp(-t / 0.004))
        sig = sig / np.max(np.abs(sig)) * 0.80
        pcm = (np.clip(sig, -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(str(bell_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())
        encode_wav_to_xwm(bell_wav, bell_xwm)
        print(f"[SFX] Generado {bell_xwm}")

    # 2. Acorde Milagro de Diamond City (celesta + campana cálida 4.5s)
    dc_wav = AUDIO_MASTER_DIR / "NEY_Milagro_DC.wav"
    dc_xwm = SFX_DIR / "NEY_Milagro_DC.xwm"
    if not dc_xwm.exists():
        t_tot = int(4.5 * sr)
        buf = np.zeros(t_tot, dtype=np.float64)
        arpeggio = [(0.0, 523.25), (0.18, 659.25), (0.36, 783.99), (0.54, 1046.50), (0.76, 1318.51)]
        for st_s, f_hz in arpeggio:
            s0 = int(st_s * sr)
            t = np.arange(t_tot - s0, dtype=np.float64) / sr
            env = (1.0 - np.exp(-t / 0.015)) * np.exp(-t / 1.45)
            tone = np.sin(2.0 * math.pi * f_hz * t) + 0.25 * np.sin(2.0 * math.pi * (f_hz * 2.0) * t) * np.exp(-t / 0.5)
            buf[s0:] += 0.35 * env * tone
        buf = buf / np.max(np.abs(buf)) * 0.78
        pcm = (np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(str(dc_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())
        encode_wav_to_xwm(dc_wav, dc_xwm)
        print(f"[SFX] Generado {dc_xwm}")

    # 3. Melodía de nana de caja de música de Mateo («Noche de Paz» en púas metálicas)
    mb_wav = AUDIO_MASTER_DIR / "NEY_CajaMusica_Nana.wav"
    mb_xwm = SFX_DIR / "NEY_CajaMusica_Nana.xwm"
    if not mb_xwm.exists():
        # Notas (tiempo_inicio_s, freq_hz, duracion_decaimiento_s) — frase dulce en Sol mayor (G5..D6)
        notes = [
            (0.05, 783.99, 0.90),  # G5 (Noche de paz...)
            (0.65, 880.00, 0.55),  # A5
            (0.95, 783.99, 0.70),  # G5
            (1.50, 659.25, 1.45),  # E5
            (2.85, 783.99, 0.90),  # G5 (noche de amor...)
            (3.45, 880.00, 0.55),  # A5
            (3.75, 783.99, 0.70),  # G5
            (4.30, 659.25, 1.45),  # E5
            (5.65, 1174.66, 0.95), # D6 (todo duerme...)
            (6.45, 1174.66, 0.65), # D6
            (6.95, 987.77, 1.45),  # B5
            (8.25, 1046.50, 0.95), # C6 (en derredor...)
            (9.05, 1046.50, 0.65), # C6
            (9.55, 783.99, 2.35),  # G5
        ]
        tot_s = 12.6
        buf = np.zeros(int(tot_s * sr), dtype=np.float64)
        for t0, f0, tau in notes:
            i0 = int(t0 * sr)
            t = np.arange(len(buf) - i0, dtype=np.float64) / sr
            env_atk = 1.0 - np.exp(-t / 0.003)
            # Púa metálica de caja de música: fundamental cristalina + 2.º/3.º armónicos + leve tintineo 4.1x inicial
            tone = (
                1.00 * np.sin(2.0 * math.pi * f0 * t) * np.exp(-t / tau)
                + 0.34 * np.sin(2.0 * math.pi * (f0 * 2.0) * t) * np.exp(-t / (tau * 0.55))
                + 0.14 * np.sin(2.0 * math.pi * (f0 * 3.0) * t) * np.exp(-t / (tau * 0.25))
                + 0.08 * np.sin(2.0 * math.pi * (f0 * 4.12) * t) * np.exp(-t / 0.045)
            )
            buf[i0:] += 0.42 * env_atk * tone
        fade_len = int(0.8 * sr)
        buf[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)
        buf = buf / np.max(np.abs(buf)) * 0.82
        pcm = (np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(str(mb_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())
        encode_wav_to_xwm(mb_wav, mb_xwm)
        print(f"[SFX] Generado {mb_xwm}")

    # 4. Melodía ambiental «Noche de Paz» al entrar en Diamond City
    dc_noche_wav = AUDIO_MASTER_DIR / "NEY_DiamondCity_NocheDePaz.wav"
    dc_noche_xwm = SFX_DIR / "NEY_DiamondCity_NocheDePaz.xwm"
    if not dc_noche_xwm.exists():
        melody_src = AUDIO_MASTER_DIR / "melodia_noche_de_paz.wav"
        if not melody_src.exists():
            raise FileNotFoundError(f"Falta {melody_src}; ejecuta generar_audicion_voces_ney.py primero.")
        subprocess.run(
            [
                str(FFMPEG_BIN),
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(melody_src),
                "-af",
                "afade=t=in:st=0:d=2.2,afade=t=out:st=24.8:d=2.6,volume=0.45",
                "-ar",
                "44100",
                "-ac",
                "1",
                "-sample_fmt",
                "s16",
                str(dc_noche_wav),
            ],
            check=True,
        )
        encode_wav_to_xwm(dc_noche_wav, dc_noche_xwm)
        print(f"[SFX] Generado {dc_noche_xwm}")


def synth_special_radio_and_holotape(api_key: str, cast: dict[str, str]) -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    melody_wav = AUDIO_MASTER_DIR / "melodia_noche_de_paz.wav"
    if not melody_wav.exists():
        raise FileNotFoundError(f"Falta {melody_wav}; ejecuta generar_audicion_voces_ney.py primero.")

    # 1. Holocinta completa de la madre (voz B_MedianaEdad_ES + melodía)
    holo_wav = AUDIO_MASTER_DIR / "NEY_Holocinta_Madre.wav"
    holo_xwm = SFX_DIR / "NEY_Holocinta_Madre.xwm"
    if not holo_xwm.exists():
        madre_voice = AUDIO_MASTER_DIR / "NEY_Madre_Clean_ES.wav"
        if not madre_voice.exists():
            madre_txt = (
                "Hola, mi pequeña Clara... Si estás escuchando esto de noche, quiero que sepas que no "
                "tienes por qué tener miedo de la oscuridad. Sé que este mundo ya no es el que me hubiera "
                "gustado dejarte; a veces la gente olvida cómo mirar hacia arriba cuando solo lucha por "
                "llegar a mañana. Pero nunca dejes que el frío de ahí fuera te vuelva el corazón de piedra. "
                "Enciende una luz pequeña aunque creas que nadie la ve, pon nuestra canción... y recuerda "
                "que mientras quede una sola persona capaz de esperar algo bueno, la Navidad no ha muerto "
                "del todo. Feliz Navidad, cariño... escucha."
            )
            raw_mp3 = el_request(
                api_key,
                "POST",
                f"/v1/text-to-speech/{cast['NEY_VTYP_MadreClara']}?output_format=mp3_44100_128",
                {"text": madre_txt, "model_id": "eleven_v4", "language_code": "es", "voice_settings": {"stability": 0.5, "similarity_boost": 0.82}},
            )
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
                tf.write(raw_mp3)
                tmp = Path(tf.name)
            try:
                subprocess.run([str(FFMPEG_BIN), "-y", "-loglevel", "error", "-i", str(tmp), "-af", "highpass=f=65,alimiter=limit=0.88", "-ar", "44100", "-ac", "1", "-sample_fmt", "s16", str(madre_voice)], check=True)
            finally:
                tmp.unlink(missing_ok=True)
        subprocess.run(
            [
                str(FFMPEG_BIN), "-y", "-loglevel", "error",
                "-i", str(madre_voice), "-i", str(melody_wav),
                "-filter_complex", "[0:a]highpass=f=70,dynaudnorm=f=150:g=15:p=0.92:m=6,volume=4.5dB,alimiter=limit=0.92:level=disabled,apad=pad_dur=0.9[v];[1:a]afade=t=in:st=0:d=1.2,volume=0.82[m];[v][m]concat=n=2:v=0:a=1[out]",
                "-map", "[out]", "-ar", "44100", "-ac", "1", "-sample_fmt", "s16", str(holo_wav),
            ],
            check=True,
        )
        encode_wav_to_xwm(holo_wav, holo_xwm)
        print(f"[SFX] Generada holocinta completa {holo_xwm}")

    # 2. Emisora Clara 104.7 MHz (mensaje de prueba + pausa 3.5s)
    r_clara_wav = AUDIO_MASTER_DIR / "NEY_Radio_Clara_1047.wav"
    r_clara_xwm = SFX_DIR / "NEY_Radio_Clara_1047.xwm"
    if not r_clara_xwm.exists():
        clara_radio_txt = (
            "¿Hola? ¿Hay alguien en esta frecuencia? No... no es ninguna llamada de socorro, disculpad si asusté a alguien. "
            "Soy Clara, estoy en el viejo mirador al noroeste de Diamond City. Solo intento poner en marcha un transmisor viejo "
            "y me falta una válvula que no se haya fundido. Si alguien me oye cerca y tiene un minuto, por favor, pasaros."
        )
        tmp_voice = AUDIO_MASTER_DIR / "_tmp_clara_radio.wav"
        raw_mp3 = el_request(
            api_key,
            "POST",
            f"/v1/text-to-speech/{cast['NEY_VTYP_ClaraBuci']}?output_format=mp3_44100_128",
            {"text": clara_radio_txt, "model_id": "eleven_v4", "language_code": "es", "voice_settings": {"stability": 0.5, "similarity_boost": 0.82}},
        )
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            tf.write(raw_mp3)
            tmp = Path(tf.name)
        try:
            subprocess.run(
                [
                    str(FFMPEG_BIN), "-y", "-loglevel", "error", "-i", str(tmp),
                    "-af", "highpass=f=220,lowpass=f=3800,alimiter=limit=0.86,apad=pad_dur=3.5",
                    "-ar", "44100", "-ac", "1", "-sample_fmt", "s16", str(r_clara_wav),
                ],
                check=True,
            )
        finally:
            tmp.unlink(missing_ok=True)
        encode_wav_to_xwm(r_clara_wav, r_clara_xwm)
        print(f"[Radio] Generada señal Clara 104.7 MHz {r_clara_xwm}")

    # 3. Emisora Santa 106.3 MHz (Melodía del Norte + pausa 2.5s)
    r_santa_wav = AUDIO_MASTER_DIR / "NEY_Radio_Santa_1063.wav"
    r_santa_xwm = SFX_DIR / "NEY_Radio_Santa_1063.xwm"
    if not r_santa_xwm.exists():
        subprocess.run(
            [
                str(FFMPEG_BIN), "-y", "-loglevel", "error", "-i", str(melody_wav),
                "-af", "apad=pad_dur=2.5",
                "-ar", "44100", "-ac", "1", "-sample_fmt", "s16", str(r_santa_wav),
            ],
            check=True,
        )
        encode_wav_to_xwm(r_santa_wav, r_santa_xwm)
        print(f"[Radio] Generada señal Santa 106.3 MHz {r_santa_xwm}")


def synth_dc_christmas_hellos(
    api_key: str,
    cast: dict[str, str],
    active_bases: set[tuple[str, str]],
    stats: dict[str, int],
) -> int:
    """Sintetiza 12 saludos navideños de Diamond City y distribuye su .xwm por VTYP y sexo."""
    slot_to_voice = {
        "M1": cast["PlayerVoiceMale01"],
        "M2": cast["NEY_VTYP_Mateo"],
        "F1": cast["PlayerVoiceFemale01"],
        "F2": cast["NEY_VTYP_MadreClara"],
    }
    master_dir = AUDIO_MASTER_DIR / "dc_hellos"
    master_dir.mkdir(parents=True, exist_ok=True)
    distributed = 0

    for item in DATA_ES.DC_CHRISTMAS_HELLOS_ES:
        low_fid = item["info_fid"] & 0x00FFFFFF
        stem = f"{low_fid:08X}_1"
        voice_id = slot_to_voice[item["voice_slot"]]
        text = item["text"]
        cache_key = f"v4|{voice_id}|{text}"

        m_wav = master_dir / f"{stem}.wav"
        m_xwm = master_dir / f"{stem}.xwm"
        m_txt = master_dir / f"{stem}.txt"

        if m_xwm.exists() and m_wav.exists() and m_txt.exists() and m_txt.read_text(encoding="utf-8") == cache_key:
            stats["cached"] += 1
        else:
            print(f"  [TTS DC HELO] {stem} ({item['voice_slot']}): {text[:68]}...")
            raw_mp3 = el_request(
                api_key,
                "POST",
                f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
                {
                    "text": text,
                    "model_id": "eleven_v4",
                    "language_code": "es",
                    "voice_settings": {"stability": 0.5, "similarity_boost": 0.82},
                },
            )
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
                        "highpass=f=65,alimiter=limit=0.88",
                        "-ar",
                        "44100",
                        "-ac",
                        "1",
                        "-sample_fmt",
                        "s16",
                        str(m_wav),
                    ],
                    check=True,
                )
            finally:
                tmp_mp3.unlink(missing_ok=True)

            encode_wav_to_xwm(m_wav, m_xwm)
            m_txt.write_text(cache_key, encoding="utf-8")
            stats["synthesized"] += 1

        target_vtyps = DATA_ES.DC_CITIZEN_VTYPS_MALE if item["sex"] == "M" else DATA_ES.DC_CITIZEN_VTYPS_FEMALE
        for _vfid, vtyp_edid in target_vtyps:
            dst_dir = VOICES_DIR / vtyp_edid
            dst_dir.mkdir(parents=True, exist_ok=True)
            dst_xwm = dst_dir / f"{stem}.xwm"
            shutil.copy2(m_xwm, dst_xwm)
            active_bases.add((vtyp_edid, stem))
            distributed += 1

    print(f"[DC HELO] {len(DATA_ES.DC_CHRISTMAS_HELLOS_ES)} líneas maestras -> {distributed} clips .xwm distribuidos.")
    return distributed


def main() -> None:
    api_key = load_api_key()
    cast = resolve_voice_cast(api_key)
    ensure_fonixdata()

    text_bank = build_text_cache_bank()
    stats = {"cached": 0, "reused_by_text": 0, "synthesized": 0}
    active_bases: set[tuple[str, str]] = set()
    total_voice_clips = 0

    for gdef in DATA_ES.GREETING_INFOS:
        vtyp = NPC_FID_TO_VTYP[gdef["npc_base_fid"]]
        low_fid = gdef["info_fid"] & 0x00FFFFFF
        for r_idx, (sub_txt, _tts) in enumerate(gdef["responses"], 1):
            synthesize_line(api_key, vtyp, cast[vtyp], low_fid, r_idx, sub_txt, text_bank=text_bank, stats=stats)
            active_bases.add((vtyp, f"{low_fid:08X}_{r_idx}"))
            total_voice_clips += 1

    for sdef in DATA_ES.SCENE_DEFINITIONS:
        npc_vtyp = ALIAS_TO_VTYP[sdef["actor_idx"]]
        for act in sdef["actions"]:
            for slot in act["options"]:
                for var in slot.get("variants", [slot]):
                    p_low = var["p_info"] & 0x00FFFFFF
                    p_txt = var["p_sub"]
                    for pv in ("PlayerVoiceMale01", "PlayerVoiceFemale01"):
                        synthesize_line(api_key, pv, cast[pv], p_low, 1, p_txt, text_bank=text_bank, stats=stats)
                        active_bases.add((pv, f"{p_low:08X}_1"))
                        total_voice_clips += 1
                    n_low = var["n_info"] & 0x00FFFFFF
                    for r_idx, (sub_txt, _tts) in enumerate(var["n_responses"], 1):
                        synthesize_line(api_key, npc_vtyp, cast[npc_vtyp], n_low, r_idx, sub_txt, text_bank=text_bank, stats=stats)
                        active_bases.add((npc_vtyp, f"{n_low:08X}_{r_idx}"))
                        total_voice_clips += 1

    synth_dc_christmas_hellos(api_key, cast, active_bases, stats)

    # Limpieza segura de huérfanos solo en VOICES_DIR (preservando AUDIO_MASTER_DIR)
    removed_orphans = 0
    for fpath in list(VOICES_DIR.rglob("*")):
        if fpath.is_file() and fpath.suffix.lower() in (".wav", ".xwm", ".txt"):
            vtyp = fpath.parent.name
            if (vtyp, fpath.stem) not in active_bases:
                fpath.unlink()
                removed_orphans += 1

    synth_bell_and_miracle_sfx()
    synth_special_radio_and_holotape(api_key, cast)
    print(
        f"[Audio ES] Síntesis completada: {total_voice_clips} clips activos "
        f"(caché directa={stats['cached']}, reutilizados por texto={stats['reused_by_text']}, "
        f"sintetizados ElevenLabs={stats['synthesized']}, huérfanos limpiados={removed_orphans}) + SFX/Radio listos."
    )


if __name__ == "__main__":
    main()
