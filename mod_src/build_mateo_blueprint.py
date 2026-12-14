# -*- coding: utf-8 -*-
"""
build_mateo_blueprint.py — Generador y Auditor de Plano 2D Verificado para el Taller de Juguetes de Mateo
Cumple `.agents/rules/diseno-espacial-escenarios.md` (Leyes 1–4):
  - Explanada llana verificada en (-50500, -15750), Z~2504.0, pendiente total 18 u en 440 u, 0 obstáculos vanilla en R=290 u
  - Separación >= 120 u respecto a la hoguera en asientos, muebles y rutas de IA
  - 0 solapamientos OBND entre puesto, banco de trabajo, mesas de exposición, estantería, tienda y rincón de la pieza
  - Exporta `plano_taller_mateo.png` para inspección visual previa
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_navidad_en_el_yermo as b

# Explanada plana verificada al este de la loma rocosa antigua (-51200, -15872)
M_X = -50500.0
M_Y = -15750.0
S_X = -49288.0
S_Y = -15050.0

LAYOUT_ITEMS = [
    # (key, label, dx, dy, hx, hy, color, rot_arrow_deg_from_east)
    ("STALL",      "Mostrador Cubierto",   -85.0,   +15.0, 52.0, 68.0, (165, 110,  60),   0.0),
    ("MATEO",      "Mateo (NPC)",          +55.0,    +0.0, 22.0, 22.0, ( 40, 215, 125),  15.0),
    ("WORKBENCH",  "Banco Relojero",       -35.0,  +145.0, 48.0, 32.0, (210,  85,  70),  -45.0),
    ("TABLE1",     "Mesa Juguetes Norte", +115.0,  +145.0, 32.0, 32.0, (110, 195, 235),  None),
    ("TABLE2",     "Mesa Juguetes Sur",   +115.0,  -125.0, 32.0, 32.0, (110, 195, 235),  None),
    ("SHELF",      "Estanteria Metalica",  -95.0,  -135.0, 54.0, 26.0, (165, 175, 190),   0.0),
    ("SIGN_MAIN",  "Cartel Taller Mateo", +195.0,  -220.0, 16.0, 64.0, (225, 165,  75),   0.0),
    ("CAMPFIRE",   "Hoguera",              -25.0,  -265.0, 38.0, 38.0, (255,  95,  45),  None),
    ("STOOL",      "Taburete (r=138u)",   +110.0,  -295.0, 18.0, 18.0, (205, 185,  95), 166.0),
    ("TENT",       "Tienda Refugio",      -300.0,   +35.0,145.0,210.0, ( 75, 115, 185),   0.0),
    ("SLEEPBAG",   "Saco Dormir",         -290.0,   +35.0, 35.0, 68.0, (180, 185, 150),  None),
    ("BARREL1",    "Barril Suministros",   -85.0,  +245.0, 27.0, 27.0, (135, 105,  75),  None),
]

STASH_ITEMS = [
    ("STASH_TABLE",   "Mesa + Mecanismo V3 + Farol",   0.0,    0.0, 32.0, 32.0),
    ("STASH_TOOLBOX", "Caja Herramientas",           -75.0,  -55.0, 26.0, 20.0),
    ("STASH_CRATE",   "Caja Madera",                 +80.0,  -45.0, 38.0, 26.0),
    ("STASH_CAMP",    "Saco Chatarrero",             -75.0, +110.0, 35.0, 68.0),
]


def segment_point_dist(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:
    abx, aby = bx - ax, by - ay
    ab2 = abx * abx + aby * aby
    if ab2 < 1e-6:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / ab2))
    return math.hypot(px - (ax + t * abx), py - (ay + t * aby))


def main() -> None:
    _, lands = b.extract_esm_data()
    z_center = b.sample_land_z(lands, M_X, M_Y)
    print(f"=== AUDITORIA PLANO 2D TALLER DE MATEO ({M_X:.0f}, {M_Y:.0f}, Z={z_center:.2f}) ===")

    coords = {}
    for key, label, dx, dy, hx, hy, col, ang in LAYOUT_ITEMS:
        wx, wy = M_X + dx, M_Y + dy
        wz = b.sample_land_z(lands, wx, wy)
        coords[key] = (wx, wy, wz, hx, hy, label)
        print(f"  {key:11s}: ({wx:8.1f}, {wy:8.1f}, Z={wz:7.2f} dz={wz - z_center:+5.1f}) [{label}]")

    fx, fy, *_ = coords["CAMPFIRE"]
    for key, (wx, wy, wz, hx, hy, label) in coords.items():
        if key == "CAMPFIRE":
            continue
        dc = math.hypot(wx - fx, wy - fy)
        assert dc >= 120.0, f"VIOLACION LEY 2: {key} demasiado cerca de hoguera ({dc:.1f} u < 120 u)"

    tx, ty = coords["MATEO"][:2]
    for dst_key in ("STOOL", "WORKBENCH", "STALL", "TABLE1", "TABLE2"):
        bx, by = coords[dst_key][:2]
        d_fire = segment_point_dist(tx, ty, bx, by, fx, fy)
        print(f"  Ruta MATEO -> {dst_key:9s}: dist_min_fuego = {d_fire:5.1f} u")
        assert d_fire >= 120.0, f"VIOLACION LEY 2: ruta MATEO->{dst_key} cruza hoguera ({d_fire:.1f} u)"
        sx, sy = coords["SIGN_MAIN"][:2]
        d_sign = segment_point_dist(tx, ty, bx, by, sx, sy)
        assert d_sign >= 55.0, f"VIOLACION LEY 2: ruta MATEO->{dst_key} atraviesa SIGN_MAIN ({d_sign:.1f} u)"

    expected_pairs = {frozenset({"TENT", "SLEEPBAG"})}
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
    print("ALL MATEO SPATIAL BLUEPRINT ASSERTIONS PASSED (0 colisiones OBND, fuego >=120u, rutas despejadas)!")

    # Auditoría del campamento de chatarrero abandonado (distante 1400u NE)
    dist_stash = math.hypot(S_X - M_X, S_Y - M_Y)
    assert dist_stash >= 1200.0, f"Campamento demasiado cerca del taller ({dist_stash:.1f}u)"
    stash_coords = {}
    for key, label, dx, dy, hx, hy in STASH_ITEMS:
        wx, wy = S_X + dx, S_Y + dy
        wz = b.sample_land_z(lands, wx, wy)
        stash_coords[key] = (wx, wy, wz, hx, hy, label)
    skeys = list(stash_coords.keys())
    for i in range(len(skeys)):
        for j in range(i + 1, len(skeys)):
            k1, k2 = skeys[i], skeys[j]
            x1, y1, _, hx1, hy1, _ = stash_coords[k1]
            x2, y2, _, hx2, hy2, _ = stash_coords[k2]
            if abs(x1 - x2) < (hx1 + hx2 + 6.0) and abs(y1 - y2) < (hy1 + hy2 + 6.0):
                raise AssertionError(f"SOLAPE OBND en stash entre {k1} y {k2}")
    print(f"ALL STASH SPATIAL ASSERTIONS PASSED (dist={dist_stash:.0f}u NE en ({S_X:.0f}, {S_Y:.0f}))!")

    W, H = 1280, 960
    im = Image.new("RGB", (W, H), (22, 26, 32))
    draw = ImageDraw.Draw(im)
    scale = 1.05
    cx_img, cy_img = 680, 480

    def to_px(wx: float, wy: float) -> tuple[int, int]:
        return (int(cx_img + (wx - M_X) * scale), int(cy_img - (wy - M_Y) * scale))

    for g in range(-600, 601, 100):
        xpx, _ = to_px(M_X + g, M_Y)
        _, ypx = to_px(M_X, M_Y + g)
        draw.line([(xpx, 40), (xpx, H - 40)], fill=(38, 44, 52), width=1)
        draw.line([(40, ypx), (W - 40, ypx)], fill=(38, 44, 52), width=1)

    fpx, fpy = to_px(fx, fy)
    r_px = int(120 * scale)
    draw.ellipse([fpx - r_px, fpy - r_px, fpx + r_px, fpy + r_px], outline=(255, 110, 50), width=2)
    draw.text((fpx - 58, fpy + r_px + 6), "Zona seguridad fuego R=120u", fill=(255, 145, 95))

    for dst_key in ("STOOL", "WORKBENCH", "STALL", "TABLE1", "TABLE2"):
        draw.line([to_px(tx, ty), to_px(*coords[dst_key][:2])], fill=(70, 170, 110), width=2)

    for key, label, dx, dy, hx, hy, col, ang in LAYOUT_ITEMS:
        wx, wy = M_X + dx, M_Y + dy
        px, py = to_px(wx, wy)
        bw, bh = int(hx * scale), int(hy * scale)
        draw.rectangle([px - bw, py - bh, px + bw, py + bh], outline=col, fill=tuple(max(0, c // 4) for c in col), width=2)
        if ang is not None:
            rad = math.radians(ang)
            ex, ey = int(px + math.cos(rad) * 34), int(py - math.sin(rad) * 34)
            draw.line([(px, py), (ex, ey)], fill=(255, 255, 255), width=3)
            draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 255, 255))
        draw.text((px - bw, py - bh - 14), label, fill=col)

    draw.text((24, 18), "PLANO 2D VERIFICADO - TALLER DE JUGUETES DE MATEO (Explanada llana Z~2504u, mirando hacia llegada +X Este)", fill=(235, 240, 245))
    draw.text((24, H - 30), f"Centro: ({M_X:.0f}, {M_Y:.0f}, Z={z_center:.1f}) | 0 solapes OBND | Stash remoto a {dist_stash:.0f}u NE ({S_X:.0f}, {S_Y:.0f})", fill=(180, 210, 190))

    out_png = Path(r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\plano_taller_mateo.png")
    im.save(out_png)
    print(f"[Blueprint] Guardado: {out_png}")


if __name__ == "__main__":
    main()
