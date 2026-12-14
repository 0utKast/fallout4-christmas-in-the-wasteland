"""Prepara las 7 evidencias visuales reales de Santa Claus como láminas 4K (3840x2160)
para su montaje directo en Camtasia, conservando proporciones y estética editorial oscura.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

VIDEO_DIR = Path(__file__).resolve().parent
IN_DIR = VIDEO_DIR / "evidencias_visuales"
OUT_DIR = VIDEO_DIR / "evidencias_4k"

W, H = 3840, 2160
BG_COLOR = (11, 15, 25)         # #0b0f19
BAR_BG = (17, 24, 39)           # #111827
ACCENT = (56, 189, 248)         # #38bdf8
TEXT_COLOR = (248, 250, 252)    # #f8fafc
SUB_COLOR = (148, 163, 184)     # #94a3b8
BORDER_COL = (51, 65, 85)       # #334155

FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_REG = Path(r"C:\Windows\Fonts\segoeui.ttf")

EVIDENCES = [
    (
        "00_concept_sheet.png",
        "ev_00_concept_sheet_4k.png",
        "REFERENCIA MAESTRA: HOJA DE CONCEPTO MULTI-ÁNGULO",
        "Objetivo visual de partida (frontal, perfil y primer plano 3/4)",
    ),
    (
        "01_fase0_kitbash_audit.png",
        "ev_01_fase0_kitbash_audit_4k.png",
        "FASE 0 — KITBASHING VANILLA Y DIAGNÓSTICO EN PARTIDA",
        "Doble deformación, barba opaca y necesidad de FaceGeom + cuerpo propio",
    ),
    (
        "02_iter1_mpfb2_face.png",
        "ev_02_iter1_mpfb2_face_4k.png",
        "ITERACIÓN 1 — MANIQUÍ MPFB2 (CC0) Y ROSTRO 1.696 VÉRTICES",
        "Escultura high-poly proyectada sin romper la topología .tri de lip-sync",
    ),
    (
        "03_iter2_hair_cards.png",
        "ev_03_iter2_hair_cards_4k.png",
        "ITERACIÓN 2 — ATLAS 2K DE 2.600 HEBRAS Y ALPHA HAIR CARDS",
        "Seis capas de tarjetas curvas ancladas con KDTree frente al aspecto plástico",
    ),
    (
        "04_iter3_outfit_procedural.png",
        "ev_04_iter3_outfit_procedural_4k.png",
        "ITERACIÓN 3 — VESTUARIO PROCEDURAL Y PRUEBA SENTADA (82°)",
        "Sólido en rig y postura, pero lejos de la caída orgánica del Concept Sheet",
    ),
    (
        "05_trellis2_raw_blender.png",
        "ev_05_trellis2_raw_blender_4k.png",
        "SALTO HÍBRIDO — TRELLIS.2-4B (MIT) EN RTX 5070 Ti BLACKWELL",
        "88.508 caras orientadas y mapas PBR 2K: fidelidad de estatua monolítica",
    ),
    (
        "06_iter4_fo4_rig_6gates.png",
        "ev_06_iter4_fo4_rig_6gates_4k.png",
        "ITERACIÓN 4 — AUDITORÍA 6-GATES SOBRE LOS .NIF FINALES",
        "Partición Z = 61.0, 42 rayos Fibonacci, ArmAlign Bip01 y ranuras BOD2",
    ),
]


def render_evidence_4k(src_name: str, dst_name: str, title: str, subtitle: str) -> Path:
    src = IN_DIR / src_name
    dst = OUT_DIR / dst_name
    assert src.exists(), f"Falta evidencia fuente: {src}"

    canvas = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    header_h = 176
    draw.rectangle([0, 0, W, header_h], fill=BAR_BG)
    draw.rectangle([0, 0, 18, header_h], fill=ACCENT)
    draw.line([(0, header_h), (W, header_h)], fill=BORDER_COL, width=3)

    f_title = ImageFont.truetype(str(FONT_BOLD), 56)
    f_sub = ImageFont.truetype(str(FONT_REG), 34)
    draw.text((64, 34), title, fill=TEXT_COLOR, font=f_title)
    draw.text((64, 108), subtitle, fill=SUB_COLOR, font=f_sub)

    pad_x = 64
    pad_y = 36
    avail_w = W - 2 * pad_x
    avail_h = H - header_h - 2 * pad_y

    with Image.open(src) as im_raw:
        im = im_raw.convert("RGB")
        iw, ih = im.size
        scale = min(avail_w / float(iw), avail_h / float(ih))
        nw = max(1, int(round(iw * scale)))
        nh = max(1, int(round(ih * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

    ox = (W - nw) // 2
    oy = header_h + pad_y + (avail_h - nh) // 2
    draw.rectangle([ox - 3, oy - 3, ox + nw + 3, oy + nh + 3], outline=BORDER_COL, width=3)
    canvas.paste(resized, (ox, oy))
    canvas.save(dst, optimize=False)
    return dst


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for src_name, dst_name, title, subtitle in EVIDENCES:
        out_p = render_evidence_4k(src_name, dst_name, title, subtitle)
        with Image.open(out_p) as check_im:
            assert check_im.size == (W, H), f"Tamaño inesperado {out_p.name}: {check_im.size}"
        print(f"[EV 4K OK] {out_p.name} ({out_p.stat().st_size:,} B, {W}x{H})")


if __name__ == "__main__":
    main()
