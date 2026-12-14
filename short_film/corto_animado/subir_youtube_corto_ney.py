# -*- coding: utf-8 -*-
"""
subir_youtube_corto_ney.py — Subida automatizada en 4K UHD del Corto Completo
«NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND» a YouTube (por defecto oculto / unlisted)
reutilizando el motor resumible libcurl/Schannel de `Mods_Minecraft/scripts/youtube_upload.py`.

Uso:
  python subir_youtube_corto_ney.py --lang en --privacy unlisted
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORTO_DIR = Path(__file__).resolve().parent
RENDER_DIR = CORTO_DIR / "05_RENDER_4K"
MC_SCRIPTS = Path(r"c:\proyectos_python\Mods_Minecraft\scripts")
if str(MC_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(MC_SCRIPTS))

from youtube_upload import (  # noqa: E402
    DEFAULT_CLIENT_SECRET,
    DEFAULT_TOKEN_PATH,
    _upload_with_curl,
    _upload_with_requests_stream,
    get_credentials,
    init_resumable_session,
    print_video_status,
    query_resume_offset,
    validate_youtube_metadata,
)


def parse_corto_metadata(meta_path: Path) -> tuple[str, str, list[str]]:
    raw = meta_path.read_text(encoding="utf-8").strip()
    m_title = re.search(r"(?:TITLE|TÍTULO):\s*\r?\n(.+?)\r?\n\r?\n", raw, flags=re.DOTALL)
    m_desc = re.search(r"(?:DESCRIPTION|DESCRIPCIÓN):\s*\r?\n(.*?)\r?\n\r?\n(?:TAGS|ETIQUETAS):", raw, flags=re.DOTALL)
    m_tags = re.search(r"(?:TAGS|ETIQUETAS):\s*\r?\n(.+)$", raw, flags=re.DOTALL)
    if not (m_title and m_desc and m_tags):
        raise ValueError(f"Formato inesperado en {meta_path}")
    title = m_title.group(1).strip()
    description = m_desc.group(1).strip()
    tags = [t.strip() for t in m_tags.group(1).split(",") if t.strip()]
    return title, description, tags


def upload_corto_resumable(
    creds: Any,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    lang: str,
    privacy: str,
) -> dict[str, Any]:
    from google.auth.transport.requests import Request

    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())

    file_size = video_path.stat().st_size
    mime_type = mimetypes.guess_type(str(video_path))[0] or "video/mp4"
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "20",  # Gaming / Videojuegos
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    upload_url = init_resumable_session(creds.token, file_size, mime_type, body)
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    offset = 0

    for attempt in range(1, 6):
        try:
            if offset == 0 and curl_bin:
                print(
                    f"  [Subida libcurl] Enviando {file_size / (1024 * 1024):.1f} MB "
                    f"(intento {attempt}/5)...",
                    flush=True,
                )
                code, speed_bps, payload = _upload_with_curl(curl_bin, upload_url, video_path, mime_type, timeout_s=7200)
            else:
                print(
                    f"  [Subida streaming requests] Offset {offset}/{file_size} bytes "
                    f"(intento {attempt}/5)...",
                    flush=True,
                )
                code, speed_bps, payload = _upload_with_requests_stream(
                    upload_url, video_path, file_size, offset, mime_type
                )

            if code in (200, 201) and payload.get("id"):
                mb_s = speed_bps / (1024 * 1024)
                print(f"  [Subida completada] Velocidad media: {mb_s:.2f} MB/s ({mb_s * 8:.1f} Mbps)", flush=True)
                return payload

            if code in (500, 502, 503, 504):
                raise RuntimeError(f"HTTP transitorio {code}")

            raise RuntimeError(f"Error HTTP {code} al subir vídeo: {payload}")
        except Exception as exc:
            if attempt >= 5:
                raise
            wait_s = 2 ** attempt
            print(f"  [Reintento {attempt}/5] {exc} — consultando offset y esperando {wait_s}s...", flush=True)
            time.sleep(wait_s)
            offset, done_payload = query_resume_offset(upload_url, file_size)
            if done_payload and done_payload.get("id"):
                return done_payload

    raise RuntimeError("No se pudo completar la subida a YouTube tras 5 intentos.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=["en", "es"], default="en")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], default="unlisted")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.lang == "en":
        video_path = RENDER_DIR / "ChristmasInTheWasteland_ShortFilm_Complete_EN_4K.mp4"
        meta_path = RENDER_DIR / "YOUTUBE_METADATA_CORTO_EN.txt"
    else:
        video_path = RENDER_DIR / "NavidadEnElYermo_Corto_Completo_ES_4K.mp4"
        meta_path = RENDER_DIR / "YOUTUBE_METADATA_CORTO_ES.txt"

    if not video_path.is_file():
        raise FileNotFoundError(f"Falta vídeo 4K: {video_path}")
    if not meta_path.is_file():
        raise FileNotFoundError(f"Falta archivo de metadatos: {meta_path}")

    title, description, tags = parse_corto_metadata(meta_path)
    validate_youtube_metadata(title, description)

    print("=" * 80)
    print(f"YOUTUBE UPLOAD CORTOMETRAJE 4K ({args.lang.upper()})")
    print("=" * 80)
    print(f"  Vídeo       : {video_path.name} ({video_path.stat().st_size / (1024 * 1024):.2f} MB)")
    print(f"  Título ({len(title)}c) : {title}")
    print(f"  Descripción : {len(description)} chars | 0 '<'/'>' | Portal OK")
    print(f"  Tags ({len(tags)})   : {', '.join(tags)}")
    print(f"  Privacidad  : {args.privacy}")
    print("=" * 80)

    if args.dry_run:
        print("[DRY-RUN OK] Metadatos validados correctamente.")
        return

    creds = get_credentials(DEFAULT_CLIENT_SECRET, DEFAULT_TOKEN_PATH)
    from googleapiclient.discovery import build

    youtube = build("youtube", "v3", credentials=creds)
    resp = upload_corto_resumable(creds, video_path, title, description, tags, args.lang, args.privacy)
    vid_id = resp["id"]
    url = f"https://www.youtube.com/watch?v={vid_id}"
    studio_url = f"https://studio.youtube.com/video/{vid_id}/edit"

    out_json = RENDER_DIR / f"youtube_upload_result_{args.lang}.json"
    out_json.write_text(
        json.dumps(
            {
                "lang": args.lang,
                "video_id": vid_id,
                "url": url,
                "studio_url": studio_url,
                "title": title,
                "privacy": args.privacy,
                "video_file": str(video_path),
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(f"\n[UPLOAD OK] Video ID : {vid_id}")
    print(f"  URL YouTube        : {url}")
    print(f"  URL Studio         : {studio_url}")
    print(f"  Resultado JSON     : {out_json.name}")
    print_video_status(youtube, vid_id)


if __name__ == "__main__":
    main()
