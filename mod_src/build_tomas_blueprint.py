# -*- coding: utf-8 -*-
"""
build_tomas_blueprint.py — Generador y Auditor de Plano 2D Verificado para el Puesto de Agua de Tomás
Cumple `.agents/rules/diseno-espacial-escenarios.md` (Leyes 1–4):
  - Escanea terreno real LAND y vías RRTrackRamp02 alrededor de (-46336, -10240)
  - Verifica separación >= 120 u respecto al fuego (cero taburetes en llamas y cero rutas cruzando fuego)
  - Verifica 0 solapamientos OBND entre puesto, tienda, barriles, bombas, nevera sobre peana y carteles
  - Dibuja `plano_puesto_tomas.png` con cajas OBND, círculos de fuego, línea de vía férrea y orientaciones NPC
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_navidad_en_el_yermo as b

# Centro de la nueva explanada oeste despejada (paralela a las vías, mirando hacia el Este +X)
T_X = -46765.0
T_Y = -9990.0

# Posición conocida de la vía férrea RRTrackRamp02 en Fallout4.esm: c1=(-46336, -10240) + (-281.5, -804.8), rz=189°
TRACK_ORIGIN = (-46336.0 - 281.5, -10240.0 - 804.8)
TRACK_DIR = (math.sin(math.radians(9.0)), math.cos(math.radians(9.0)))  # rumbo ~N-NE paralelo por el este

# Catálogo exacto de elementos con cajas aproximadas (hx, hy) del OBND y su radio libre mínimo
LAYOUT_ITEMS = [
    # (key, label, dx, dy, hx, hy, color, rot_arrow_deg_from_east, kind)
    ("STALL",        "Puesto Principal",  -45.0,  +20.0, 50.0, 65.0, (165, 110, 60),    0.0, "stall"),
    ("TOMAS",        "Tomas (NPC)",       +50.0,  +20.0, 22.0, 22.0, (40, 210, 120),   -15.0, "npc"),
    ("LAMP",         "Farola Estatica",   -20.0,   +8.0, 12.0, 12.0, (255, 220, 90),   None, "prop"),
    ("COOLER_STAND", "Caja Peana + Nevera",+125.0,-105.0, 36.0, 28.0, (70, 185, 240),    0.0, "hero"),
    ("SIGN_COOLER",  "Cartel Nevera",     +130.0, -195.0, 15.0, 42.0, (215, 155, 70),    0.0, "sign"),
    ("SIGN_MAIN",    "Cartel Principal",  +130.0, +165.0, 15.0, 56.0, (215, 155, 70),    0.0, "sign"),
    ("PUMP",         "Bomba Manual",       -25.0, +195.0, 37.0, 37.0, (80, 150, 230),    0.0, "work"),
    ("BARREL1",      "Barril Agua 1",     -115.0, +235.0, 27.0, 27.0, (135, 105, 75),   None, "prop"),
    ("BARREL2",      "Barril Agua 2",     -115.0, +145.0, 27.0, 27.0, (135, 105, 75),   None, "prop"),
    ("CRATE1",       "Caja Suministros",   -55.0,  -95.0, 28.0, 28.0, (155, 125, 85),   None, "prop"),
    ("CAMPFIRE",     "Hoguera",            -95.0, -265.0, 38.0, 38.0, (255, 95, 45),    None, "fire"),
    ("STOOL",        "Taburete (r=129u)",  +30.0, -295.0, 18.0, 18.0, (200, 180, 90),  166.0, "seat"),
    ("TENT",         "Tienda Campana",    -305.0,  +45.0,145.0,210.0, (75, 115, 185),    0.0, "tent"),
    ("SLEEPBAG",     "Saco Dormir",       -295.0,  +45.0, 35.0, 68.0, (180, 185, 150),  None, "prop"),
]


def point_to_line_dist(px: float, py: float, ax: float, ay: float, ux: float, uy: float) -> float:
    vx, vy = px - ax, py - ay
    return abs(vx * (-uy) + vy * ux)


def segment_point_dist(ax: float, ay: float, bx: float, by: float, px: float, py: float) -> float:
    abx, aby = bx - ax, by - ay
    ab2 = abx * abx + aby * aby
    if ab2 < 1e-6:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / ab2))
    return math.hypot(px - (ax + t * abx), py - (ay + t * aby))


def main() -> None:
    _, lands = b.extract_esm_data()
    z_center = b.sample_land_z(lands, T_X, T_Y)
    print(f"=== AUDITORIA PLANO 2D PUESTO DE TOMAS ({T_X:.0f}, {T_Y:.0f}, Z={z_center:.1f}) ===")

    coords = {}
    for key, label, dx, dy, hx, hy, col, ang, kind in LAYOUT_ITEMS:
        wx, wy = T_X + dx, T_Y + dy
        wz = b.sample_land_z(lands, wx, wy)
        d_track = point_to_line_dist(wx, wy, TRACK_ORIGIN[0], TRACK_ORIGIN[1], TRACK_DIR[0], TRACK_DIR[1])
        coords[key] = (wx, wy, wz, hx, hy, kind, label)
        print(f"  {key:13s}: ({wx:8.1f}, {wy:8.1f}, Z={wz:7.2f} dz={wz-z_center:+5.1f})  dist_via={d_track:5.1f}u  [{label}]")
        assert d_track >= 120.0, f"VIOLACION LEY 1: {key} demasiado cerca de la via ({d_track:.1f} u)"

    # Auditoria Ley 2: separacion >= 120u respecto a la hoguera en muebles/NPCs/rutas
    fx, fy, *_ = coords["CAMPFIRE"]
    for key, (wx, wy, wz, hx, hy, kind, label) in coords.items():
        if key in ("CAMPFIRE",):
            continue
        dc = math.hypot(wx - fx, wy - fy)
        assert dc >= 120.0, f"VIOLACION LEY 2: {key} demasiado cerca de hoguera ({dc:.1f} u < 120 u)"

    # Rutas probables de sandbox de Tomas (NPC <-> STOOL, PUMP, STALL)
    tx, ty = coords["TOMAS"][:2]
    for dst_key in ("STOOL", "PUMP", "STALL"):
        bx, by = coords[dst_key][:2]
        d_fire = segment_point_dist(tx, ty, bx, by, fx, fy)
        print(f"  Ruta TOMAS -> {dst_key:6s}: dist_min_fuego = {d_fire:5.1f} u")
        assert d_fire >= 120.0, f"VIOLACION LEY 2: ruta TOMAS->{dst_key} cruza hoguera ({d_fire:.1f} u)"
        for sign_key in ("SIGN_MAIN", "SIGN_COOLER"):
            sx, sy = coords[sign_key][:2]
            d_sign = segment_point_dist(tx, ty, bx, by, sx, sy)
            assert d_sign >= 55.0, f"VIOLACION LEY 2: ruta TOMAS->{dst_key} atraviesa {sign_key} ({d_sign:.1f} u)"

    # Auditoria OBND solapes (excluyendo pareja esperada TENT+SLEEPBAG, STALL+LAMP, TOMAS fuera de STALL)
    expected_pairs = {frozenset({"TENT", "SLEEPBAG"}), frozenset({"STALL", "LAMP"})}
    keys = list(coords.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            if frozenset({k1, k2}) in expected_pairs:
                continue
            x1, y1, _, hx1, hy1, _, _ = coords[k1]
            x2, y2, _, hx2, hy2, _, _ = coords[k2]
            if abs(x1 - x2) < (hx1 + hx2 + 8.0) and abs(y1 - y2) < (hy1 + hy2 + 8.0):
                raise AssertionError(f"SOLAPE OBND entre {k1} y {k2} (dx={abs(x1-x2):.1f}, dy={abs(y1-y2):.1f})")
    print("ALL SPATIAL BLUEPRINT ASSERTIONS PASSED (0 colisiones OBND, fuego >=120u, rutas libres, via libre >=120u)!")

    # Render PNG 2D plano verificable
    W, H = 1280, 960
    im = Image.new("RGB", (W, H), (22, 26, 32))
    draw = ImageDraw.Draw(im)
    scale = 1.05  # px per game unit
    cx_img, cy_img = 680, 480

    def to_px(wx: float, wy: float) -> tuple[int, int]:
        return (int(cx_img + (wx - T_X) * scale), int(cy_img - (wy - T_Y) * scale))

    # Grid cada 100u
    for g in range(-600, 601, 100):
        xpx, _ = to_px(T_X + g, T_Y)
        _, ypx = to_px(T_X, T_Y + g)
        draw.line([(xpx, 40), (xpx, H - 40)], fill=(38, 44, 52), width=1)
        draw.line([(40, ypx), (W - 40, ypx)], fill=(38, 44, 52), width=1)

    # Dibujar via ferrea real al este
    pA = to_px(TRACK_ORIGIN[0] - TRACK_DIR[0] * 1200, TRACK_ORIGIN[1] - TRACK_DIR[1] * 1200)
    pB = to_px(TRACK_ORIGIN[0] + TRACK_DIR[0] * 2200, TRACK_ORIGIN[1] + TRACK_DIR[1] * 2200)
    draw.line([pA, pB], fill=(120, 75, 55), width=16)
    draw.line([pA, pB], fill=(210, 150, 110), width=3)
    tl_px = to_px(T_X + 350, T_Y + 280)
    draw.text((tl_px[0] - 40, tl_px[1]), "VIA FERREA\nRRTrackRamp02\n(DESPEJADA)", fill=(235, 175, 130))

    # Circulo seguridad 120u hoguera
    fpx, fpy = to_px(fx, fy)
    r_px = int(120 * scale)
    draw.ellipse([fpx - r_px, fpy - r_px, fpx + r_px, fpy + r_px], outline=(255, 110, 50), width=2)
    draw.text((fpx - 58, fpy + r_px + 6), "Zona seguridad fuego R=120u", fill=(255, 145, 95))

    # Dibujar rutas de sandbox
    for dst_key in ("STOOL", "PUMP", "STALL"):
        p1 = to_px(tx, ty)
        p2 = to_px(*coords[dst_key][:2])
        draw.line([p1, p2], fill=(70, 170, 110), width=2)

    # Dibujar OBND de cada elemento + flecha orientacion
    for key, label, dx, dy, hx, hy, col, ang, kind in LAYOUT_ITEMS:
        wx, wy = T_X + dx, T_Y + dy
        px, py = to_px(wx, wy)
        bw, bh = int(hx * scale), int(hy * scale)
        draw.rectangle([px - bw, py - bh, px + bw, py + bh], outline=col, fill=tuple(max(0, c // 4) for c in col), width=2)
        if ang is not None:
            rad = math.radians(ang)
            ex, ey = int(px + math.cos(rad) * 34), int(py - math.sin(rad) * 34)
            draw.line([(px, py), (ex, ey)], fill=(255, 255, 255), width=3)
            draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 255, 255))
        draw.text((px - bw, py - bh - 14), label, fill=col)

    draw.text((24, 18), "PLANO 2D VERIFICADO - PUESTO DE AGUA DE TOMAS (Explanada Oeste despejada, orientacion +X Este hacia llegada del jugador)", fill=(235, 240, 245))
    draw.text((24, H - 30), f"Centro: ({T_X:.0f}, {T_Y:.0f}, Z={z_center:.1f}) | 0 solapes OBND | Fuego >=120u | Nevera elevada sobre peana Z+38.5u", fill=(180, 210, 190))

    out_png = Path(r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\plano_puesto_tomas.png")
    im.save(out_png)
    print(f"[Blueprint] Guardado: {out_png}")


if __name__ == "__main__":
    main()
