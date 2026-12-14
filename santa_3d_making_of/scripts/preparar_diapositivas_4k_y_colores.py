"""Construye las 24 diapositivas curadas 4K en selected_slides_4k/ + curated_slide_colors.json.

Renderiza en 3840x2160 sin inpaint (los 4 PDFs carecen de marca de agua, verificado en corner_check),
muestrea colores de acento nativos de las 24 slide_*.png y las 6 ev_*_4k.png, copia las 24 slides
a la carpeta Camtasia 009SantaClausNPC3D y genera hojas de calibración con rejilla en scratch.
"""

from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
OUT_SLIDES = VIDEO_DIR / "selected_slides_4k"
OUT_COLORS = VIDEO_DIR / "curated_slide_colors.json"
EV_DIR = VIDEO_DIR / "evidencias_4k"
CAM_DIR = Path(r"C:\Videotutoriales\DesarrolloCursos\009SantaClausNPC3D\009SantaClausNPC3D.tscproj")
SCRATCH = Path(
    r"C:\Users\educa\.gemini\antigravity\brain\c15ad756-1392-4b6d-865c-847a5c239616\scratch\santa_decks"
)

W, H = 3840, 2160

DECKS = {
    "deck1": "Anatomía_del_Actor_Digital.pdf",
    "deck2": "Del_Caos_Generativo_al_Contrato_Binario.pdf",
    "deck3": "El_Código_de_Santa_Claus.pdf",
    "deck4": "Ingeniería_Determinista_de_Personajes_IA.pdf",
}

SLIDE_PLAN = [
    ("slide_01_portada.png",                      "deck1", 1),
    ("slide_02_estatua_monolitica.png",           "deck2", 2),
    ("slide_03_independencia_modular_gregory.png","deck2", 3),
    ("slide_04_contaminacion_legal_laurent.png",  "deck2", 4),
    ("slide_05_matriz_peaje_legal.png",           "deck2", 5),
    ("slide_06_pila_abierta_blindada.png",        "deck2", 6),
    ("slide_07_fase0_kitbashing.png",             "deck4", 5),
    ("slide_08_iter1_2_lupiani.png",              "deck4", 6),
    ("slide_09_limite_modelado_tradicional.png",  "deck4", 7),
    ("slide_10_salto_hibrido_huyen_fregly.png",   "deck3", 8),
    ("slide_11_incendio_pipeline_cuda.png",       "deck4", 9),
    ("slide_12_estatua_rigida_choque.png",        "deck1", 9),
    ("slide_13_contrato1_osipa_1696.png",         "deck4", 10),
    ("slide_14_problema2_doble_pared.png",        "deck3", 12),
    ("slide_15_oraculo_fibonacci_pharr.png",      "deck3", 13),
    ("slide_16_problema3_uint16.png",             "deck3", 14),
    ("slide_17_solucion3_split_z61.png",          "deck3", 15),
    ("slide_18_problema4_mikktspace_moller.png",  "deck3", 16),
    ("slide_19_solucion4_voronoi_dx.png",         "deck3", 17),
    ("slide_20_problema5_cuaterniones_dunn.png",    "deck3", 18),
    ("slide_21_purga_pesos_ohailey.png",          "deck3", 19),
    ("slide_22_problema6_bod2.png",               "deck3", 20),
    ("slide_23_puente_determinista.png",          "deck3", 22),
    ("slide_24_laboratorio_interactivo.png",      "deck2", 23),
]

EVIDENCE_SLIDES = [
    "ev_00_concept_sheet_4k.png",
    "ev_01_fase0_kitbash_audit_4k.png",
    "ev_02_iter1_mpfb2_face_4k.png",
    "ev_03_iter2_hair_cards_4k.png",
    "ev_04_iter3_outfit_procedural_4k.png",
    "ev_06_iter4_fo4_rig_6gates_4k.png",
]


def render_pdf_4k(doc: pymupdf.Document, page_1based: int, out_path: Path) -> None:
    page = doc[page_1based - 1]
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(W / float(page.rect.width), H / float(page.rect.height)),
        alpha=False,
    )
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if im.size != (W, H):
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    im.save(out_path, optimize=False)


def sample_native_accent_colors(img_path: Path) -> dict:
    with Image.open(img_path) as im:
        small = im.convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
    arr = np.asarray(small, dtype=np.float32)
    flat = arr.reshape(-1, 3)
    bg_rgb = np.median(flat, axis=0)
    bg_luma = float(0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2])

    cmax = flat.max(axis=1)
    cmin = flat.min(axis=1)
    sat = (cmax - cmin) / np.maximum(cmax, 1.0)
    dist_bg = np.linalg.norm(flat - bg_rgb, axis=1)

    if bg_luma > 160:
        mask = (sat >= 0.18) & (dist_bg >= 52.0) & (cmax <= 212.0)
    else:
        mask = (sat >= 0.22) & (dist_bg >= 52.0) & (cmax >= 115.0) & (cmax <= 228.0)

    cands = flat[mask]
    if len(cands) < 20:
        return {
            "bg_luma": round(bg_luma, 1),
            "colors": [{"rgb01": [0.345098, 0.650980, 0.784314], "hex": "#58a6c8"}],
        }

    bins: dict[tuple[int, int, int], list[np.ndarray]] = {}
    for px in cands[::2]:
        key = (int(px[0] // 24), int(px[1] // 24), int(px[2] // 24))
        bins.setdefault(key, []).append(px)

    ranked = sorted(bins.values(), key=len, reverse=True)
    chosen = []
    for cluster in ranked:
        med = np.median(np.vstack(cluster), axis=0)
        if all(np.linalg.norm(med - prev) >= 58.0 for prev in chosen):
            chosen.append(med)
        if len(chosen) >= 5:
            break

    colors_out = []
    for c in chosen:
        r, g, b = [int(round(v)) for v in c]
        colors_out.append(
            {
                "rgb01": [round(r / 255.0, 6), round(g / 255.0, 6), round(b / 255.0, 6)],
                "hex": f"#{r:02x}{g:02x}{b:02x}",
            }
        )
    return {"bg_luma": round(bg_luma, 1), "colors": colors_out}


def write_calibration_sheets(slide_paths: list[Path]) -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    tw, th = 1280, 720
    cols = 2
    font_b = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 22)
    font_g = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 14)

    tiles: list[Image.Image] = []
    for p in slide_paths:
        with Image.open(p) as im:
            tile = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        dr = ImageDraw.Draw(tile)
        sx, sy = tw / float(W), th / float(H)
        for gx in range(200, W, 200):
            x = int(round(gx * sx))
            col = (0, 180, 210) if gx % 400 == 0 else (110, 130, 150)
            dr.line([(x, 0), (x, th)], fill=col, width=1)
            if gx % 400 == 0:
                dr.rectangle([x + 2, 34, x + 52, 52], fill=(0, 0, 0))
                dr.text((x + 4, 35), str(gx), fill=(83, 246, 250), font=font_g)
        for gy in range(200, H, 200):
            y = int(round(gy * sy))
            col = (0, 180, 210) if gy % 400 == 0 else (110, 130, 150)
            dr.line([(0, y), (tw, y)], fill=col, width=1)
            if gy % 400 == 0:
                dr.rectangle([2, y + 2, 52, y + 20], fill=(0, 0, 0))
                dr.text((4, y + 3), str(gy), fill=(83, 246, 250), font=font_g)
        dr.rectangle([0, 0, 680, 30], fill=(0, 0, 0))
        dr.text((8, 4), p.name, fill=(80, 240, 190), font=font_b)
        tiles.append(tile)

    per_sheet = 8
    for idx_s in range(math.ceil(len(tiles) / per_sheet)):
        batch = tiles[idx_s * per_sheet : (idx_s + 1) * per_sheet]
        rows = math.ceil(len(batch) / cols)
        canvas = Image.new("RGB", (tw * cols, th * rows), (12, 16, 22))
        for i, t in enumerate(batch):
            canvas.paste(t, ((i % cols) * tw, (i // cols) * th))
        out_jpg = SCRATCH / f"calib_slides_{idx_s + 1}.jpg"
        canvas.save(out_jpg, quality=88)
        print(f"[CALIB] {out_jpg.name}: {len(batch)} paneles")


def main() -> None:
    OUT_SLIDES.mkdir(parents=True, exist_ok=True)
    CAM_DIR.mkdir(parents=True, exist_ok=True)
    docs = {did: pymupdf.open(str(VIDEO_DIR / fname)) for did, fname in DECKS.items()}
    colors_map: dict[str, dict] = {}
    out_paths: list[Path] = []

    try:
        for fname, deck_id, page_1based in SLIDE_PLAN:
            dst = OUT_SLIDES / fname
            render_pdf_4k(docs[deck_id], page_1based, dst)
            with Image.open(dst) as im:
                assert im.size == (W, H), f"Dimension invalida {fname}: {im.size}"
            colors_map[fname] = sample_native_accent_colors(dst)
            shutil.copy2(dst, CAM_DIR / fname)
            out_paths.append(dst)
    finally:
        for d in docs.values():
            d.close()

    for ev_name in EVIDENCE_SLIDES:
        ev_p = EV_DIR / ev_name
        assert ev_p.exists(), f"Falta evidencia 4K: {ev_p}"
        colors_map[ev_name] = sample_native_accent_colors(ev_p)

    OUT_COLORS.write_text(json.dumps(colors_map, indent=2, ensure_ascii=False), encoding="utf-8")
    write_calibration_sheets(out_paths)
    print(f"[SLIDES 4K OK] {len(out_paths)} slides + {len(EVIDENCE_SLIDES)} evidencias muestreadas -> {OUT_COLORS.name}")


if __name__ == "__main__":
    main()
