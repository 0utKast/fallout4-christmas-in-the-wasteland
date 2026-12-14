# -*- coding: utf-8 -*-
"""
generar_audicion_voces_ney.py — Genera el lote de audición de voces castellanas (es-ES)
para «Navidad en el Yermo» usando ElevenLabs Voice Design (eleven_ttv_v3) + síntesis
expresiva eleven_v4 + muestra de la Holocinta musical de la madre (Noche de Paz),
colocándolo todo ordenado en Desktop\\Audicion_Voces_Navidad_En_El_Yermo\\.
"""

from __future__ import annotations

import base64
import json
import math
import os
import shutil
import struct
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
AUDIO_MASTER_DIR = THIS_DIR / "assets" / "audio_master_es"
MANIFEST_PATH = AUDIO_MASTER_DIR / "casting_manifest.json"
DESKTOP_OUT = Path(r"C:\Users\educa\Desktop\Audicion_Voces_Navidad_En_El_Yermo")
FFMPEG_BIN = shutil.which("ffmpeg") or r"C:\ProgramData\chocolatey\bin\ffmpeg.EXE"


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


def el_post_json(api_key: str, endpoint: str, payload: dict) -> tuple[bytes, str]:
    url = f"https://api.elevenlabs.io{endpoint}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            ctype = resp.headers.get("Content-Type", "")
            return resp.read(), ctype
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"ElevenLabs HTTP {err.code} en {endpoint}: {body}") from err


def master_to_wav(src_audio: Path, dst_wav: Path) -> None:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            FFMPEG_BIN,
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src_audio),
            "-af",
            "highpass=f=65,alimiter=limit=0.88",
            "-ar",
            "44100",
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            str(dst_wav),
        ],
        check=True,
    )


def synth_tts_v4(api_key: str, voice_id: str, text_expr: str, dst_wav: Path) -> None:
    if dst_wav.exists() and dst_wav.stat().st_size > 10240:
        return
    payload = {
        "text": text_expr,
        "model_id": "eleven_v4",
        "language_code": "es",
        "voice_settings": {
            "stability": 0.0,
            "similarity_boost": 0.80,
        },
    }
    raw_mp3, _ = el_post_json(api_key, f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128", payload)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
        tf.write(raw_mp3)
        tmp_mp3 = Path(tf.name)
    try:
        master_to_wav(tmp_mp3, dst_wav)
    finally:
        tmp_mp3.unlink(missing_ok=True)


def design_voice_previews(api_key: str, voice_desc: str, sample_text: str, out_dir: Path, prefix: str) -> list[dict]:
    """Llama a POST /v1/text-to-voice/design (eleven_ttv_v3) y guarda hasta 3 candidatas .wav."""
    payload = {
        "voice_description": voice_desc,
        "text": sample_text,
        "model_id": "eleven_ttv_v3",
    }
    raw_json, _ = el_post_json(api_key, "/v1/text-to-voice/design", payload)
    data = json.loads(raw_json.decode("utf-8"))
    results = []
    for idx, prev in enumerate(data.get("previews", []), 1):
        gvid = prev["generated_voice_id"]
        audio_b = base64.b64decode(prev["audio_base_64"])
        wav_path = out_dir / f"{prefix}_{idx}.wav"
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            tf.write(audio_b)
            tmp_mp3 = Path(tf.name)
        try:
            master_to_wav(tmp_mp3, wav_path)
        finally:
            tmp_mp3.unlink(missing_ok=True)
        results.append({"generated_voice_id": gvid, "wav": str(wav_path), "duration_s": prev.get("duration_secs")})
    return results


def generate_noche_de_paz_music_box(dst_wav: Path, sr: int = 44100) -> None:
    """Sintetiza un arreglo cálido de caja de música / celesta vintage de 'Noche de Paz' (1818, Dominio Público)."""
    if dst_wav.exists() and dst_wav.stat().st_size > 10240:
        return

    # Frecuencias exactas (La4 = 440 Hz) en Do mayor / Sol (6/8 pastoral)
    NOTE_HZ = {
        "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.00,
    }
    bpm_eighth = 0.42  # pulso tranquilo de nana en 6/8
    # (nota, duracion_corcheas, nota_acorde_bajo_opcional)
    melody = [
        ("G4", 1.5, "C4"), ("A4", 0.5, None), ("G4", 1.0, None), ("E4", 3.0, "G4"),
        ("G4", 1.5, "C4"), ("A4", 0.5, None), ("G4", 1.0, None), ("E4", 3.0, "G4"),
        ("D5", 2.0, "G4"), ("D5", 1.0, None), ("B4", 3.0, "G4"),
        ("C5", 2.0, "C4"), ("C5", 1.0, None), ("G4", 3.0, "E4"),
        ("A4", 2.0, "F4"), ("A4", 1.0, None), ("C5", 1.5, "F4"), ("B4", 0.5, None), ("A4", 1.0, None),
        ("G4", 1.5, "C4"), ("A4", 0.5, None), ("G4", 1.0, None), ("E4", 3.0, "G4"),
        ("D5", 2.0, "G4"), ("D5", 1.0, None), ("F5", 1.5, "G4"), ("D5", 0.5, None), ("B4", 1.0, None),
        ("C5", 3.0, "C4"), ("E5", 3.0, "G4"),
        ("C5", 1.5, "C4"), ("G4", 0.5, None), ("E4", 1.0, None), ("G4", 1.5, "G4"), ("F4", 0.5, None), ("D4", 1.0, None),
        ("C4", 5.5, "C4"),
    ]

    total_beats = sum(d for _, d, _ in melody)
    total_samples = int((total_beats * bpm_eighth + 2.5) * sr)
    buf = np.zeros(total_samples, dtype=np.float64)

    def add_celesta_note(start_idx: int, freq: float, dur_s: float, amp: float) -> None:
        n_samp = min(int((dur_s + 1.4) * sr), total_samples - start_idx)
        if n_samp <= 0:
            return
        t = np.arange(n_samp, dtype=np.float64) / sr
        env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / (0.65 + dur_s * 0.45))
        tone = (
            1.0 * np.sin(2.0 * math.pi * freq * t)
            + 0.24 * np.sin(2.0 * math.pi * (freq * 2.0) * t) * np.exp(-t / 0.35)
            + 0.08 * np.sin(2.0 * math.pi * (freq * 3.0) * t) * np.exp(-t / 0.18)
        )
        buf[start_idx : start_idx + n_samp] += amp * env * tone

    cur_beat = 0.2
    for note, dur_b, bass in melody:
        idx = int(cur_beat * bpm_eighth * sr)
        dur_s = dur_b * bpm_eighth
        add_celesta_note(idx, NOTE_HZ[note], dur_s, 0.36)
        if bass:
            add_celesta_note(idx, NOTE_HZ[bass] * 0.5, dur_s * 1.4, 0.18)
        cur_beat += dur_b

    # Eco de sala cálido + sutil calidez de cinta analógica
    echo = np.zeros_like(buf)
    d1, d2 = int(0.11 * sr), int(0.23 * sr)
    echo[d1:] += buf[:-d1] * 0.22
    echo[d2:] += buf[:-d2] * 0.11
    mix = buf + echo

    rng = np.random.default_rng(2077)
    hiss = rng.normal(0.0, 0.0025, size=len(mix))
    mix = mix + hiss
    peak = np.max(np.abs(mix))
    if peak > 0:
        mix = mix / peak * 0.78

    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"[Música] Generada melodía Noche de Paz en {dst_wav} ({len(mix)/sr:.1f}s)")


def build_combined_holotape_sample(voice_wav: Path, music_wav: Path, dst_wav: Path) -> None:
    """Combina voz emotiva de la madre + pausa 1s + entrada suave de melodía."""
    subprocess.run(
        [
            FFMPEG_BIN,
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(voice_wav),
            "-i",
            str(music_wav),
            "-filter_complex",
            "[0:a]apad=pad_dur=0.9[v];[1:a]afade=t=in:st=0:d=1.2,volume=0.82[m];[v][m]concat=n=2:v=0:a=1[out]",
            "-map",
            "[out]",
            "-ar",
            "44100",
            "-ac",
            "1",
            "-sample_fmt",
            "s16",
            str(dst_wav),
        ],
        check=True,
    )


def main() -> None:
    api_key = load_api_key()
    AUDIO_MASTER_DIR.mkdir(parents=True, exist_ok=True)
    DESKTOP_OUT.mkdir(parents=True, exist_ok=True)

    manifest: dict = {}
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    # 1. Melodía base de Noche de Paz (Dominio Público)
    melody_wav = AUDIO_MASTER_DIR / "melodia_noche_de_paz.wav"
    generate_noche_de_paz_music_box(melody_wav)
    shutil.copy2(melody_wav, DESKTOP_OUT / "00_Melodia_NocheDePaz_CajaDeMusica.wav")

    # 2. Diseñar con Voice Design (eleven_ttv_v3) a medida para Nicolás/Santa y Clara Buci
    santa_sample_txt = (
        "[warmly] Puedes guardar el arma si llevas una, viajero. Aquí arriba no hay nada que merezca una bala... "
        "[reflective] Solo un viejo mirando el mapa de un mundo que ya no reconoce. Acércate al fuego; "
        "hace demasiado frío fuera para quedarse en las sombras."
    )
    clara_sample_txt = (
        "[softly] Ey... despacio, no llevo armas. ¿De verdad me oíste por esa chatarra? Pensaba que el transmisor "
        "ni siquiera salía de la colina. [warmly] Soy Clara... Clara Buci. Ven, acércate un momento al fuego."
    )

    santa_dir = DESKTOP_OUT / "01_Nicolas_Santa"
    santa_dir.mkdir(parents=True, exist_ok=True)
    if "santa_design" not in manifest:
        print("[Voice Design] Diseñando 3 candidatas originales para Nicolás / Santa...")
        manifest["santa_design"] = design_voice_previews(
            api_key,
            (
                "Voz masculina madura de unos sesenta y cinco años en español neutro peninsular de España. "
                "Barítono grave, cálido, pausado, sereno y profundamente humano, con ligero cansancio amable "
                "al hablar junto al fuego; nada teatral ni caricaturesco, estilo sabio y entrañable."
            ),
            santa_sample_txt,
            santa_dir,
            "A_Design_Santa",
        )
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Comparativa adicional de Santa con voz consolidada (Mario 2 Storyteller / Salgado ES)
    synth_tts_v4(api_key, "F8Cw15ORG3sZCfrJcHJb", santa_sample_txt, santa_dir / "B_Salgado_ES_68.wav")
    synth_tts_v4(api_key, "8lbMAldPdNgaVy6tKwSs", santa_sample_txt, santa_dir / "C_Mario_Storyteller_ES.wav")

    clara_dir = DESKTOP_OUT / "02_Clara_Buci"
    clara_dir.mkdir(parents=True, exist_ok=True)
    if "clara_design" not in manifest:
        print("[Voice Design] Diseñando 3 candidatas originales para Clara Buci...")
        manifest["clara_design"] = design_voice_previews(
            api_key,
            (
                "Voz femenina de joven adulta de veintiún años en español neutro peninsular de España. "
                "Timbre cálido, cercano, natural y ligeramente vulnerable pero serena, sin tono infantil "
                "ni de locutora artificial; auténtica superviviente humilde con esperanza contenida."
            ),
            clara_sample_txt,
            clara_dir,
            "A_Design_Clara",
        )
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    synth_tts_v4(api_key, "P8Ou6JoxoVNXU4DvZelY", clara_sample_txt, clara_dir / "B_Sora_26_ES.wav")
    synth_tts_v4(api_key, "gD1IexrzCvsXPHUuT0s3", clara_sample_txt, clara_dir / "C_SaraMartin3_ES.wav")

    # 3. Madre de Clara + muestras completas de Holocinta
    madre_dir = DESKTOP_OUT / "03_Madre_Clara_y_Holocinta"
    madre_dir.mkdir(parents=True, exist_ok=True)
    madre_txt = (
        "[warmly] Hola, mi pequeña Clara... Si estás escuchando esto de noche, quiero que sepas que no "
        "tienes por qué tener miedo de la oscuridad. [softly] Nunca dejes que el frío de ahí fuera te vuelva "
        "el corazón de piedra. Enciende una luz pequeña aunque creas que nadie la ve, pon nuestra canción... "
        "y recuerda que mientras quede alguien capaz de esperar algo bueno, la Navidad no ha muerto del todo. "
        "Feliz Navidad, cariño... escucha."
    )
    madre_a = madre_dir / "A_Clara30_Calida_ES.wav"
    madre_b = madre_dir / "B_MedianaEdad_ES.wav"
    synth_tts_v4(api_key, "vJQDmN2HYOe14JWspFHY", madre_txt, madre_a)
    synth_tts_v4(api_key, "jovsUvShyxmt3L5fVTct", madre_txt, madre_b)
    build_combined_holotape_sample(madre_a, melody_wav, madre_dir / "C_HOLOCINTA_COMPLETA_Muestra_A.wav")
    build_combined_holotape_sample(madre_b, melody_wav, madre_dir / "D_HOLOCINTA_COMPLETA_Muestra_B.wav")

    # 4. Resto del reparto (2 candidatas cada uno con eleven_v4)
    secondary_roles = [
        (
            "04_Tomas",
            "[quietly] No te acerques demasiado si te impresiona la cara... Sé lo que parezco a la luz de la tarde. "
            "[warmly] Alguien tiene que dejar algo limpio en el camino, aunque sea un necrófago al que nadie quiere mirar.",
            [
                ("A_Hakunin_Anciano_ES", "Po38ZQ9wxTZF7YjaRVmN"),
                ("B_ViejoDelMar_Rasposo_ES", "jxPbOtuKZgt42RKNOewV"),
            ],
        ),
        (
            "05_Mateo",
            "[reflective] La gente entra aquí esperando encontrar munición o escopetas... y se ríe cuando ve ositos "
            "cosidos y coches sin óxido. Pero un chico que cuida un juguete recuerda que el mundo no nació roto.",
            [
                ("A_ReneDali_70_ES", "c6WvUiKnr1YJUE4F47Sb"),
                ("B_Vic_Chatarrero_ES", "IQRmPIfl49zVNIgrBwTN"),
            ],
        ),
        (
            "06_Caleb",
            "[serious] ¡Ni un paso más, viejo! ¿Qué clase de trampa es esta? [tired] ¿Quién sale a caminar "
            "entre rifles con un abrigo rojo y un farol?",
            [
                ("A_Goro_Duro_ES", "NZHle2RUmbDHc9QM3Lyo"),
                ("B_Viktor_Aspero_ES", "qUEAHTK1ww4kyO7C2xuu"),
            ],
        ),
        (
            "07_Marta",
            "[serious] ¡Son saqueadores! Si bajamos la escopeta nos vaciarán el carro en cuanto caiga la noche... "
            "aunque si ese viejo logra que bajen los rifles hasta el alba, quizá tengamos una oportunidad.",
            [
                ("A_Maida_Comerciante_ES", "EhTCI8dvfbUhMdhh1ILC"),
                ("B_Brandt_Veterana_ES", "VPwLhpPlxU9YXcBVpokJ"),
            ],
        ),
    ]

    for folder, line_txt, cands in secondary_roles:
        rdir = DESKTOP_OUT / folder
        rdir.mkdir(parents=True, exist_ok=True)
        for cname, vid in cands:
            synth_tts_v4(api_key, vid, line_txt, rdir / f"{cname}.wav")

    readme_txt = (
        "AUDICIÓN DE VOCES — NAVIDAD EN EL YERMO (ESPAÑOL)\n"
        "==================================================\n\n"
        "Escucha las carpetas numeradas y dime tu elección por personaje:\n"
        "  01_Nicolas_Santa   -> A_Design_Santa_1/2/3, B_Salgado_ES_68 o C_Mario_Storyteller_ES\n"
        "  02_Clara_Buci      -> A_Design_Clara_1/2/3, B_Sora_26_ES o C_SaraMartin3_ES\n"
        "  03_Madre_Clara     -> A_Clara30_Calida_ES o B_MedianaEdad_ES (+ muestras completas C y D con música)\n"
        "  04_Tomas           -> A_Hakunin_Anciano_ES o B_ViejoDelMar_Rasposo_ES\n"
        "  05_Mateo           -> A_ReneDali_70_ES o B_Vic_Chatarrero_ES\n"
        "  06_Caleb           -> A_Goro_Duro_ES o B_Viktor_Aspero_ES\n"
        "  07_Marta           -> A_Maida_Comerciante_ES o B_Brandt_Veterana_ES\n"
    )
    (DESKTOP_OUT / "LEEME_AUDICION.txt").write_text(readme_txt, encoding="utf-8")
    print(f"[Audición] Todo listo en {DESKTOP_OUT}")


if __name__ == "__main__":
    main()
