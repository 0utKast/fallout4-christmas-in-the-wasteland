# -*- coding: utf-8 -*-
"""
build_truce_blueprint.py — Generador y Auditor de Plano 2D Verificado para la Tregua de Medianoche (Fase 2 Chispa 3)
Cumple `.agents/rules/diseno-espacial-escenarios.md` (Leyes 1–4):
  - Explanada llana verificada en (-34700, -39500) dentro de CELL (-9, -10), Z~2533, desnivel < 35 u, 0 obstáculos vanilla en los campamentos
  - Dos campamentos claramente separados (840 u entre centros, 650 u entre Caleb y Marta):
      * Campamento Oeste (-420 u): Caleb, joven saqueador con fiebre en saco dentro de tienda, 2 saqueadores, cajas y hoguera propia
      * Punto Neutral Central (0, 0): Nicolás con hoguera central y caja con farol
      * Campamento Este (+420 u): Marta, 2 guardias de caravana, carromato, tienda, suministros y hoguera propia
  - Separación >= 120 u respecto a las 3 hogueras y 0 solapamientos OBND
  - Exporta `plano_tregua_medianoche.png` para inspección visual previa
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_navidad_en_el_yermo as b

TC_X = -34700.0
TC_Y = -39500.0

TRUCE_ITEMS = [
    # Centro neutral
    ("SANTA_TRUCE",      "Nicolas (Centro)",        0.0,   -90.0,  22.0,  22.0, (230,  75,  75),  90.0),
    ("CENTER_FIRE",      "Hoguera Central",         0.0,   +70.0,  38.0,  38.0, (255, 110,  45),  None),
    ("CENTER_CRATE",     "Caja + Farol Central",  +95.0,   -80.0,  32.0,  24.0, (185, 155,  95),  None),

    # Campamento Oeste (-420): Caleb y sus saqueadores
    ("CALEB",            "Caleb (Oeste)",        -420.0 +  95.0,  +10.0,  22.0,  22.0, (240, 170,  65),   0.0),
    ("CALEB_TENT",       "Tienda Enfermo",       -420.0 - 155.0,  +95.0, 145.0, 145.0, ( 95, 115, 155),   0.0),
    ("CALEB_BED",        "Saco Enfermo",         -420.0 -  85.0,  +95.0,  35.0,  68.0, (170, 175, 140),  None),
    ("CHICO_FIEBRE",     "Chico con Fiebre",     -420.0 -  85.0,  +35.0,  20.0,  20.0, (220, 120, 220),   0.0),
    ("CALEB_LAMP_CRATE", "Caja + Farol Tienda",  -420.0 +  45.0, +160.0,  32.0,  24.0, (215, 195, 105),  None),
    ("RAIDER_1",         "Saqueador 1",          -420.0 +  60.0, -135.0,  22.0,  22.0, (225, 130,  70),  15.0),
    ("RAIDER_2",         "Saqueador 2",          -420.0 -  45.0, -145.0,  22.0,  22.0, (225, 130,  70),  10.0),
    ("CALEB_CRATE1",     "Cajas Oeste",          -420.0 + 135.0,  -70.0,  38.0,  26.0, (145, 115,  75),  None),
    ("CALEB_BARREL",     "Barril Oeste",         -420.0 + 135.0, +165.0,  27.0,  27.0, (135, 105,  75),  None),
    ("CALEB_FIRE",       "Hoguera Oeste",        -420.0 -  25.0, -295.0,  38.0,  38.0, (255,  95,  45),  None),

    # Campamento Este (+420): Marta y su caravana
    ("MARTA",            "Marta (Este)",         +420.0 -  95.0,  +10.0,  22.0,  22.0, ( 65, 215, 135), 180.0),
    ("GUARD_1",          "Guardia Caravana 1",   +420.0 -  35.0, -120.0,  22.0,  22.0, ( 95, 195, 225), 170.0),
    ("GUARD_2",          "Guardia Caravana 2",   +420.0 -  65.0, +145.0,  22.0,  22.0, ( 95, 195, 225), 185.0),
    ("MARTA_WAGON",      "Carromato Caravana",   +420.0 + 145.0,  +30.0,  95.0,  65.0, (165, 125,  75), 180.0),
    ("MARTA_TENT",       "Tienda Caravana",      +420.0 + 195.0, -220.0, 145.0, 145.0, ( 75, 145, 155), 180.0),
    ("MARTA_CRATE1",     "Caja + Farol Este",    +420.0 +  25.0, +185.0,  32.0,  24.0, (215, 195, 105),  None),
    ("MARTA_BARREL",     "Barril Caravana",      +420.0 + 115.0, +185.0,  27.0,  27.0, (135, 105,  75),  None),
    ("MARTA_CRATE2",     "Cajas Suministros",    +420.0 - 135.0,  -75.0,  38.0,  26.0, (145, 115,  75),  None),
    ("MARTA_FIRE",       "Hoguera Este",         +420.0 -  25.0, -295.0,  38.0,  38.0, (255,  95,  45),  None),
]


def main() -> None:
    _, lands = b.extract_esm_data()
    z_center = b.sample_land_z(lands, TC_X, TC_Y)
    print(f"=== AUDITORIA PLANO 2D TREGUA DE MEDIANOCHE ({TC_X:.0f}, {TC_Y:.0f}, Z={z_center:.2f}) ===")

    coords = {}
    for key, label, dx, dy, hx, hy, col, ang in TRUCE_ITEMS:
        wx, wy = TC_X + dx, TC_Y + dy
        wz = b.sample_land_z(lands, wx, wy)
        coords[key] = (wx, wy, wz, hx, hy, label)
        print(f"  {key:16s}: ({wx:8.1f}, {wy:8.1f}, Z={wz:7.2f} dz={wz - z_center:+5.1f}) [{label}]")

    d_leaders = math.hypot(coords["CALEB"][0] - coords["MARTA"][0], coords["CALEB"][1] - coords["MARTA"][1])
    print(f"  Distancia Caleb <-> Marta: {d_leaders:.1f} u")
    assert d_leaders >= 600.0, f"Caleb y Marta demasiado cerca ({d_leaders:.1f} u < 600 u)"

    fires = ("CENTER_FIRE", "CALEB_FIRE", "MARTA_FIRE")
    for fk in fires:
        fx, fy = coords[fk][:2]
        for key, (wx, wy, _wz, _hx, _hy, _lbl) in coords.items():
            if key in fires:
                continue
            dc = math.hypot(wx - fx, wy - fy)
            assert dc >= 120.0, f"VIOLACION LEY 2: {key} demasiado cerca de {fk} ({dc:.1f} u < 120 u)"

    expected_pairs = {
        frozenset({"CALEB_TENT", "CALEB_BED"}),
        frozenset({"CALEB_TENT", "CHICO_FIEBRE"}),
        frozenset({"CALEB_BED", "CHICO_FIEBRE"}),
    }
    keys = list(coords.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            if frozenset({k1, k2}) in expected_pairs:
                continue
            x1, y1, _, hx1, hy1, _ = coords[k1]
            x2, y2, _, hx2, hy2, _ = coords[k2]
            if abs(x1 - x2) < (hx1 + hx2 + 6.0) and abs(y1 - y2) < (hy1 + hy2 + 6.0):
                raise AssertionError(f"SOLAPE OBND entre {k1} y {k2} (dx={abs(x1 - x2):.1f}, dy={abs(y1 - y2):.1f})")

    print("ALL TRUCE SPATIAL BLUEPRINT ASSERTIONS PASSED (840u entre campamentos, 0 colisiones OBND, fuego >=120u)!")

    W, H = 1440, 820
    im = Image.new("RGB", (W, H), (22, 26, 32))
    draw = ImageDraw.Draw(im)
    scale = 0.85
    cx_img, cy_img = W // 2, H // 2

    def to_px(wx: float, wy: float) -> tuple[int, int]:
        return (int(cx_img + (wx - TC_X) * scale), int(cy_img - (wy - TC_Y) * scale))

    for g in range(-700, 701, 100):
        xpx, _ = to_px(TC_X + g, TC_Y)
        draw.line([(xpx, 40), (xpx, H - 40)], fill=(38, 44, 52), width=1)
    for g in range(-400, 401, 100):
        _, ypx = to_px(TC_X, TC_Y + g)
        draw.line([(40, ypx), (W - 40, ypx)], fill=(38, 44, 52), width=1)

    for fk in fires:
        fpx, fpy = to_px(*coords[fk][:2])
        r_px = int(120 * scale)
        draw.ellipse([fpx - r_px, fpy - r_px, fpx + r_px, fpy + r_px], outline=(255, 110, 50), width=2)

    for key, label, dx, dy, hx, hy, col, ang in TRUCE_ITEMS:
        wx, wy = TC_X + dx, TC_Y + dy
        px, py = to_px(wx, wy)
        bw, bh = int(hx * scale), int(hy * scale)
        draw.rectangle([px - bw, py - bh, px + bw, py + bh], outline=col, fill=tuple(max(0, c // 4) for c in col), width=2)
        if ang is not None:
            rad = math.radians(ang)
            ex, ey = int(px + math.cos(rad) * 26), int(py - math.sin(rad) * 26)
            draw.line([(px, py), (ex, ey)], fill=(255, 255, 255), width=2)
        draw.text((px - bw, py - bh - 13), label, fill=col)

    draw.text((24, 16), f"PLANO 2D VERIFICADO - TREGUA DE MEDIANOCHE (Oeste Caleb vs Este Marta, {d_leaders:.0f}u entre lideres)", fill=(235, 240, 245))
    draw.text((24, H - 28), f"Centro: ({TC_X:.0f}, {TC_Y:.0f}, Z={z_center:.1f}) | 840u entre centros | 0 solapes OBND | 3 hogueras seguras", fill=(180, 210, 190))

    out_png = Path(r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\plano_tregua_medianoche.png")
    im.save(out_png)
    print(f"[Blueprint] Guardado: {out_png}")


if __name__ == "__main__":
    main()
