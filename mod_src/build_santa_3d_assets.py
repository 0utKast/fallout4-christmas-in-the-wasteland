# -*- coding: utf-8 -*-
"""
build_santa_3d_assets.py — Activos 3D y PBR AAA de Santa Claus / Nicolás para «Navidad en el Yermo»
(Blender 5.3 + io_scene_nifly, 100 % compatible Fallout 4 1.10.163 + Next-Gen):

  Base intacta seleccionada tras auditoría comparativa (ArmoredCoat vs Bathrobe vs MayorSuit vs VTSalesman):
    - `Meshes\Clothes\VaultTecSalesman\MCoat.nif`: abrigo largo invernal cerrado hasta las rodillas,
      sin agujeros, sin arneses militares ni fajines sueltos de Hancock.
  1. Texturas PBR propias en assets/textures/NEY/:
     - SantaCoatBase_d.dds (lana carmesí navideña limpia + pantalón carmesí + camisa blanca + botas negras)
     - SantaCloth_d/n/s.dds (atlas 4 cuadrantes: terciopelo rojo, lana/barba blanca fibrosa, cuero negro, latón oro)
  2. Materiales .BGSM en assets/materials/NEY/:
     - SantaSuit.bgsm / SantaSuit2sided.bgsm / SantaCloth.bgsm
  3. Mallas 3D .NIF en assets/meshes/NEY/:
     - SantaSuitM.nif (abrigo largo rojo con modelado sano y moderado sin pico, cuello/tira central/bajo/puños de
       borreguillo blanco, cinturón negro ceñido y hebilla dorada riggeados solo a columna para no flotar sentado)
     - SantaHat.nif (gorro proporcionado ajustado al cráneo + barba larga frondosa ondulada + bigote clásico 3D)
  4. Lámina de Auditoría Visual 5-Gates (`santa_audit_sheet.png` + `santa_3d_preview.png`):
     - Frontal de pie | Perfil lateral de pie | Primer plano rostro MayorMcDonough + barba + gorro | Pose sentada

Uso:
  python build_santa_3d_assets.py
"""

from __future__ import annotations

import math
import os
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path

if "--blender-worker" not in sys.argv:
    import numpy as np
    from PIL import Image

THIS_DIR = Path(__file__).resolve().parent
ASSET_DIR = THIS_DIR / "assets"
REF_DIR = ASSET_DIR / "santa_3d" / "vanilla_ref"
OUT_MESH_DIR = ASSET_DIR / "meshes" / "NEY"
OUT_TEX_DIR = ASSET_DIR / "textures" / "NEY"
OUT_MAT_DIR = ASSET_DIR / "materials" / "NEY"
OUT_PREVIEW = ASSET_DIR / "santa_3d" / "santa_3d_preview.png"
OUT_AUDIT = ASSET_DIR / "santa_3d" / "santa_audit_sheet.png"

FO4_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


# ==============================================================================
# 1. CODIFICADORES DDS NATIVOS (DXT1 / BC1, DXT5 / BC3 y ATI2 / BC5)
# ==============================================================================
def _pad_and_block_rgba(im: Image.Image) -> np.ndarray:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    h, w, _ = arr.shape
    pw = max(4, ((w + 3) // 4) * 4)
    ph = max(4, ((h + 3) // 4) * 4)
    if pw != w or ph != h:
        pad = np.zeros((ph, pw, 4), dtype=np.uint8)
        pad[:h, :w] = arr
        if w < pw:
            pad[:h, w:pw] = arr[:, -1:]
        if h < ph:
            pad[h:ph, :] = pad[h - 1 : h, :]
        arr = pad
    nb_y, nb_x = ph // 4, pw // 4
    return arr.reshape(nb_y, 4, nb_x, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)


def _encode_dxt_color_blocks(blocks: np.ndarray) -> np.ndarray:
    nblk = blocks.shape[0]
    rgb = blocks[:, :, :3].astype(np.int32)
    lum = rgb[:, :, 0] * 30 + rgb[:, :, 1] * 59 + rgb[:, :, 2] * 11
    c0 = rgb[np.arange(nblk), lum.argmax(axis=1)]
    c1 = rgb[np.arange(nblk), lum.argmin(axis=1)]

    def to_565(c: np.ndarray) -> np.ndarray:
        return ((((c[:, 0] >> 3) & 0x1F) << 11) | (((c[:, 1] >> 2) & 0x3F) << 5) | ((c[:, 2] >> 3) & 0x1F)).astype(np.uint16)

    def from_565(c565: np.ndarray) -> np.ndarray:
        r = (((c565 >> 11) & 0x1F) * 255 + 15) // 31
        g = (((c565 >> 5) & 0x3F) * 255 + 31) // 63
        b = ((c565 & 0x1F) * 255 + 15) // 31
        return np.stack([r, g, b], axis=1).astype(np.int32)

    q0, q1 = to_565(c0), to_565(c1)
    swap = q0 < q1
    q0_s = np.where(swap, q1, q0)
    q1_s = np.where(swap, q0, q1)
    eq = q0_s == q1_s
    q0_s = np.where(eq & (q0_s < 0xFFFF), q0_s + 1, q0_s)
    q1_s = np.where(eq & (q0_s == 0xFFFF), 0xFFFE, q1_s)

    p0, p1 = from_565(q0_s), from_565(q1_s)
    pal_c = np.stack([p0, p1, (2 * p0 + p1 + 1) // 3, (p0 + 2 * p1 + 1) // 3], axis=1)
    diff_c = rgb[:, :, None, :] - pal_c[:, None, :, :]
    idx_c = (diff_c * diff_c).sum(axis=3).argmin(axis=2).astype(np.uint32)
    bits_c = np.zeros(nblk, dtype=np.uint32)
    for k in range(16):
        bits_c |= (idx_c[:, k] & 0x3) << np.uint32(k * 2)

    color_bytes = np.empty((nblk, 8), dtype=np.uint8)
    color_bytes[:, 0] = (q0_s & 0xFF).astype(np.uint8)
    color_bytes[:, 1] = ((q0_s >> 8) & 0xFF).astype(np.uint8)
    color_bytes[:, 2] = (q1_s & 0xFF).astype(np.uint8)
    color_bytes[:, 3] = ((q1_s >> 8) & 0xFF).astype(np.uint8)
    color_bytes[:, 4] = (bits_c & 0xFF).astype(np.uint8)
    color_bytes[:, 5] = ((bits_c >> 8) & 0xFF).astype(np.uint8)
    color_bytes[:, 6] = ((bits_c >> 16) & 0xFF).astype(np.uint8)
    color_bytes[:, 7] = ((bits_c >> 24) & 0xFF).astype(np.uint8)
    return color_bytes


def _encode_dxt1_mip(im: Image.Image) -> bytes:
    return _encode_dxt_color_blocks(_pad_and_block_rgba(im)).tobytes()


def _encode_dxt5_mip(im: Image.Image) -> bytes:
    blocks = _pad_and_block_rgba(im)
    nblk = blocks.shape[0]
    a = blocks[:, :, 3].astype(np.int32)
    a0 = a.max(axis=1)
    a1 = a.min(axis=1)
    same_a = a0 == a1
    a0 = np.where(same_a & (a0 < 255), a0 + 1, a0)
    a1 = np.where(same_a & (a0 == 255), 254, a1)
    pal_a = np.stack([a0, a1] + [((7 - k) * a0 + k * a1 + 3) // 7 for k in range(1, 7)], axis=1)
    idx_a = np.abs(a[:, :, None] - pal_a[:, None, :]).argmin(axis=2).astype(np.uint64)
    bits_a = np.zeros(nblk, dtype=np.uint64)
    for k in range(16):
        bits_a |= (idx_a[:, k] & 0x7) << np.uint64(k * 3)
    alpha_bytes = np.empty((nblk, 8), dtype=np.uint8)
    alpha_bytes[:, 0] = a0.astype(np.uint8)
    alpha_bytes[:, 1] = a1.astype(np.uint8)
    for b_i in range(6):
        alpha_bytes[:, 2 + b_i] = ((bits_a >> np.uint64(b_i * 8)) & np.uint64(0xFF)).astype(np.uint8)
    color_bytes = _encode_dxt_color_blocks(blocks)
    return np.concatenate([alpha_bytes, color_bytes], axis=1).tobytes()


def _encode_bc4_plane(ch: np.ndarray) -> np.ndarray:
    h, w = ch.shape
    pw = max(4, ((w + 3) // 4) * 4)
    ph = max(4, ((h + 3) // 4) * 4)
    if pw != w or ph != h:
        pad = np.zeros((ph, pw), dtype=np.uint8)
        pad[:h, :w] = ch
        if w < pw:
            pad[:h, w:pw] = ch[:, -1:]
        if h < ph:
            pad[h:ph, :] = pad[h - 1 : h, :]
        ch = pad
    nb_y, nb_x = ph // 4, pw // 4
    blocks = ch.reshape(nb_y, 4, nb_x, 4).transpose(0, 2, 1, 3).reshape(-1, 16).astype(np.int32)
    nblk = blocks.shape[0]
    c0 = blocks.max(axis=1)
    c1 = blocks.min(axis=1)
    eq = c0 == c1
    c0 = np.where(eq & (c0 < 255), c0 + 1, c0)
    c1 = np.where(eq & (c0 == 255), 254, c1)
    pal = np.stack([c0, c1] + [((7 - k) * c0 + k * c1 + 3) // 7 for k in range(1, 7)], axis=1)
    idx = np.abs(blocks[:, :, None] - pal[:, None, :]).argmin(axis=2).astype(np.uint64)
    bits = np.zeros(nblk, dtype=np.uint64)
    for k in range(16):
        bits |= (idx[:, k] & 0x7) << np.uint64(k * 3)
    out = np.empty((nblk, 8), dtype=np.uint8)
    out[:, 0] = c0.astype(np.uint8)
    out[:, 1] = c1.astype(np.uint8)
    for b_i in range(6):
        out[:, 2 + b_i] = ((bits >> np.uint64(b_i * 8)) & np.uint64(0xFF)).astype(np.uint8)
    return out


def _write_dxt_dds(im: Image.Image, dst_dds: Path, fourcc: bytes, enc_fn, block_bytes: int) -> None:
    w0, h0 = im.size
    mips_data = bytearray()
    cur = im.convert("RGBA")
    w, h = w0, h0
    mip_count = 0
    while True:
        mips_data.extend(enc_fn(cur))
        mip_count += 1
        if w == 1 and h == 1:
            break
        w, h = max(1, w // 2), max(1, h // 2)
        cur = cur.resize((w, h), Image.LANCZOS)

    pitch = max(1, (w0 + 3) // 4) * max(1, (h0 + 3) // 4) * block_bytes
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<IIIIIII", hdr, 4, 124, 0x000A1007, h0, w0, pitch, 0, mip_count)
    struct.pack_into("<II4sIIIII", hdr, 76, 32, 0x4, fourcc, 0, 0, 0, 0, 0)
    struct.pack_into("<I", hdr, 108, 0x401008)
    dst_dds.parent.mkdir(parents=True, exist_ok=True)
    dst_dds.write_bytes(bytes(hdr) + bytes(mips_data))
    print(f"[DDS {fourcc.decode()}] {dst_dds.name} ({w0}x{h0}, {mip_count} mips, {dst_dds.stat().st_size:,} B)")


def write_dxt1_dds(im: Image.Image, dst_dds: Path) -> None:
    """Codifica un DDS DXT1/BC1 completo con cadena de mipmaps (8 bytes/bloque)."""
    _write_dxt_dds(im, dst_dds, b"DXT1", _encode_dxt1_mip, 8)


def write_dxt5_dds(im: Image.Image, dst_dds: Path) -> None:
    _write_dxt_dds(im, dst_dds, b"DXT5", _encode_dxt5_mip, 16)


def write_bc5_dds(r_plane: np.ndarray, g_plane: np.ndarray, dst_dds: Path) -> None:
    h0, w0 = r_plane.shape
    im_rg = Image.fromarray(np.stack([r_plane, g_plane, np.zeros_like(r_plane), np.full_like(r_plane, 255)], axis=2), mode="RGBA")
    mips_data = bytearray()
    cur = im_rg
    w, h = w0, h0
    mip_count = 0
    while True:
        arr = np.array(cur, dtype=np.uint8)
        b_r = _encode_bc4_plane(arr[:, :, 0])
        b_g = _encode_bc4_plane(arr[:, :, 1])
        mips_data.extend(np.concatenate([b_r, b_g], axis=1).tobytes())
        mip_count += 1
        if w == 1 and h == 1:
            break
        w, h = max(1, w // 2), max(1, h // 2)
        cur = cur.resize((w, h), Image.LANCZOS)

    pitch = max(1, (w0 + 3) // 4) * max(1, (h0 + 3) // 4) * 16
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<IIIIIII", hdr, 4, 124, 0x000A1007, h0, w0, pitch, 0, mip_count)
    struct.pack_into("<II4sIIIII", hdr, 76, 32, 0x4, b"ATI2", 0, 0, 0, 0, 0)
    struct.pack_into("<I", hdr, 108, 0x401008)
    dst_dds.parent.mkdir(parents=True, exist_ok=True)
    dst_dds.write_bytes(bytes(hdr) + bytes(mips_data))
    print(f"[DDS BC5 ] {dst_dds.name} ({w0}x{h0}, {mip_count} mips, {dst_dds.stat().st_size:,} B)")


# ==============================================================================
# 2. TEXTURIZADO QUIRÚRGICO DE VTSalesman_d.dds Y ATLAS PBR SANTA_CLOTH
# ==============================================================================
def build_recolored_vtsalesman_diffuse() -> Image.Image:
    """Convierte VTSalesman_d.dds (2048x2048) en abrigo navideño rojo carmesí limpio,
    pantalón rojo cálido a juego, camisa blanca, corbata burdeos y botas negras limpias."""
    src_dds = REF_DIR / "VTSalesman_d.dds"
    im = Image.open(src_dds).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    h, w = r.shape
    yy, xx = np.mgrid[0:h, 0:w]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Regiones UV limpias de VTSalesman_d.dds (verificadas sobre mapa 2048x2048)
    in_shirt_area = (xx >= 115) & (xx <= 565) & (yy <= 530)
    is_tie = (xx >= 265) & (xx <= 405) & (yy >= 115) & (yy <= 525) & (r > g + 14.0) & (r > b + 12.0)
    is_shirt_white = in_shirt_area & (~is_tie) & (lum >= 112.0) & (np.abs(r - b) < 34.0)

    # Zona de zapatos/botas (cuero oscuro sin invadir la manga izquierda, e incluye óvalos de tacón/empeine en y=515..710)
    in_boot_left = (
        (xx >= 215)
        & (xx <= 765)
        & (yy >= 400)
        & (yy <= 940)
        & (yy < (685.0 + np.maximum(0.0, xx - 340.0) * 0.72))
        & (~in_shirt_area)
        & (lum < 155.0)
    )
    in_boot_ovals = (xx >= 1340) & (xx <= 1890) & (yy >= 515) & (yy <= 710) & ((r - g) > 4.0) & (lum < 125.0)
    in_boot_sole = (xx >= 1164) & (xx <= 1316) & (yy >= 716) & (yy <= 1106) & (lum < 150.0)
    is_dark_shoe = in_boot_left | in_boot_ovals | in_boot_sole

    # Pantalones (cuadrante superior derecho x >= 820, y <= 705)
    in_pants = (xx >= 820) & (yy <= 705) & (lum > 18.0)

    # Abrigo caqui / beige / solapas / mangas -> todo lo cálido terroso que no sea camisa/corbata/bota/pantalón
    is_tan_coat = (~in_pants) & (~is_shirt_white) & (~is_tie) & (~is_dark_shoe) & (lum > 24.0)

    # Suavizar suciedad y contrastar textura de lana roja carmesí clásica cálida
    lum_clean = np.clip((lum - 88.0) * 0.62 + 106.0, 44.0, 172.0)
    target_coat = np.stack(
        [
            np.clip(lum_clean * 1.48 + 26.0, 96, 214),
            np.clip(lum_clean * 0.16 + 4.0, 8, 42),
            np.clip(lum_clean * 0.17 + 4.0, 9, 44),
        ],
        axis=2,
    )
    # Pantalón carmesí ligeramente más profundo y uniforme
    lum_pants = np.clip((lum - 46.0) * 0.72 + 78.0, 38.0, 145.0)
    target_pants = np.stack(
        [
            np.clip(lum_pants * 1.50 + 20.0, 78, 178),
            np.clip(lum_pants * 0.16 + 3.0, 7, 34),
            np.clip(lum_pants * 0.17 + 4.0, 8, 36),
        ],
        axis=2,
    )
    # Camisa blanca nieve limpia
    target_shirt = np.stack(
        [
            np.clip(lum * 1.15 + 68.0, 175, 244),
            np.clip(lum * 1.15 + 66.0, 172, 242),
            np.clip(lum * 1.14 + 62.0, 168, 238),
        ],
        axis=2,
    )
    # Corbata roja elegante
    target_tie = np.stack(
        [
            np.clip(lum * 1.35 + 16.0, 70, 175),
            np.clip(lum * 0.15 + 3.0, 6, 30),
            np.clip(lum * 0.16 + 4.0, 8, 32),
        ],
        axis=2,
    )
    # Botas de cuero negro satinado
    target_boots = np.stack(
        [
            np.clip(lum * 0.36 + 6.0, 14, 46),
            np.clip(lum * 0.36 + 6.0, 14, 46),
            np.clip(lum * 0.38 + 7.0, 15, 48),
        ],
        axis=2,
    )

    res_rgb = np.stack([r, g, b], axis=2)
    res_rgb = np.where(is_tan_coat[:, :, None], target_coat, res_rgb)
    res_rgb = np.where(in_pants[:, :, None], target_pants, res_rgb)
    res_rgb = np.where(is_shirt_white[:, :, None], target_shirt, res_rgb)
    res_rgb = np.where(is_tie[:, :, None], target_tie, res_rgb)
    res_rgb = np.where(is_dark_shoe[:, :, None], target_boots, res_rgb)

    out = np.concatenate([res_rgb, a[:, :, None]], axis=2).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def build_santa_cloth_pbr(size: int = 1024) -> tuple[Image.Image, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Atlas PBR 4 cuadrantes:
      - Sup-Izq ('red'): Lana/terciopelo carmesí cálido (a juego con SantaCoatBase_d)
      - Sup-Der ('fur'): Borreguillo y pelo de barba/bigote blanco nieve con hebras verticales suaves
      - Inf-Izq ('belt'): Cuero negro granulado de cinturón
      - Inf-Der ('gold'): Latón dorado cepillado de hebilla
    """
    rng = np.random.default_rng(202612)
    half = size // 2

    def smooth_noise(h_px: int, w_px: int, scale_blocks_y: int, scale_blocks_x: int | None = None) -> np.ndarray:
        sx = scale_blocks_y if scale_blocks_x is None else scale_blocks_x
        g_h, g_w = max(2, h_px // scale_blocks_y), max(2, w_px // sx)
        coarse = rng.normal(0.0, 1.0, (g_h, g_w)).astype(np.float32)
        im_n = Image.fromarray(((coarse * 0.15 + 0.5).clip(0, 1) * 255).astype(np.uint8), mode="L")
        return np.array(im_n.resize((w_px, h_px), Image.BICUBIC), dtype=np.float32) / 255.0 - 0.5

    # 1. Lana carmesí cálida mate (Top-Left) — tono armónico con SantaCoatBase_d
    n_velvet = smooth_noise(half, half, 14) * 0.42 + smooth_noise(half, half, 4) * 0.35 + rng.normal(0.0, 0.035, (half, half))
    vel_r = np.clip(174.0 + n_velvet * 24.0, 128, 206)
    vel_g = np.clip(21.0 + n_velvet * 7.0, 9, 38)
    vel_b = np.clip(23.0 + n_velvet * 7.0, 10, 40)
    vel_h = n_velvet * 0.40

    # 2. Piel/borreguillo/barba blanco nieve fibroso con veta vertical (Top-Right)
    strand = smooth_noise(half, half, 32, 3) * 0.55 + smooth_noise(half, half, 10, 2) * 0.35
    puff = smooth_noise(half, half, 10, 10) * 0.45
    n_fur = strand + puff
    fur_l = np.clip(236.0 + n_fur * 26.0, 198, 252)
    fur_r = np.clip(fur_l, 198, 252)
    fur_g = np.clip(fur_l - 2.0, 196, 250)
    fur_b = np.clip(fur_l - 4.0, 192, 247)
    fur_h = n_fur * 1.85

    # 3. Cuero negro granulado (Bottom-Left)
    n_lea = smooth_noise(half, half, 8) * 0.4 + smooth_noise(half, half, 3) * 0.45 + rng.normal(0.0, 0.04, (half, half))
    lea_v = np.clip(26.0 + n_lea * 12.0, 14, 48)
    lea_h = n_lea * 0.80

    # 4. Latón dorado cepillado (Bottom-Right)
    streak = smooth_noise(half, 32, 4)
    streak_full = np.repeat(streak, max(1, half // 32), axis=1)[:, :half]
    n_gold = smooth_noise(half, half, 14) * 0.22 + streak_full * 0.35
    gold_r = np.clip(226.0 + n_gold * 30.0, 185, 250)
    gold_g = np.clip(174.0 + n_gold * 26.0, 136, 210)
    gold_b = np.clip(62.0 + n_gold * 16.0, 38, 96)
    gold_h = n_gold * 0.22

    diff = np.full((size, size, 4), 255, dtype=np.uint8)
    diff[:half, :half, 0:3] = np.stack([vel_r, vel_g, vel_b], axis=2).astype(np.uint8)
    diff[:half, half:, 0:3] = np.stack([fur_r, fur_g, fur_b], axis=2).astype(np.uint8)
    diff[half:, :half, 0:3] = np.stack([lea_v, lea_v, lea_v + 2], axis=2).astype(np.uint8)
    diff[half:, half:, 0:3] = np.stack([gold_r, gold_g, gold_b], axis=2).astype(np.uint8)

    hmap = np.zeros((size, size), dtype=np.float32)
    hmap[:half, :half] = vel_h
    hmap[:half, half:] = fur_h
    hmap[half:, :half] = lea_h
    hmap[half:, half:] = gold_h
    gx = np.gradient(hmap, axis=1) * 4.2
    gy = np.gradient(hmap, axis=0) * 4.2
    nx = np.clip(-gx * 127.0 + 128.0, 16, 240).astype(np.uint8)
    ny = np.clip(-gy * 127.0 + 128.0, 16, 240).astype(np.uint8)

    spec_r = np.zeros((size, size), dtype=np.uint8)
    spec_g = np.zeros((size, size), dtype=np.uint8)
    spec_r[:half, :half], spec_g[:half, :half] = 48, 18   # Lana roja cálida mate (no plástica)
    spec_r[:half, half:], spec_g[:half, half:] = 42, 16   # Borreguillo y barba blancos mates
    spec_r[half:, :half], spec_g[half:, :half] = 152, 92  # Cuero negro satinado
    spec_r[half:, half:], spec_g[half:, half:] = 212, 224 # Hebilla dorada brillante

    return Image.fromarray(diff, mode="RGBA"), nx, ny, spec_r, spec_g


def clone_bgsm_with_paths(src_bgsm: bytes, dst_bgsm: Path, replacements: list[tuple[str, str]]) -> None:
    buf = src_bgsm
    for old_p, new_p in replacements:
        ob = (old_p + "\x00").encode("utf-8")
        nb = (new_p + "\x00").encode("utf-8")
        old_blk = struct.pack("<I", len(ob)) + ob
        new_blk = struct.pack("<I", len(nb)) + nb
        idx = buf.find(old_blk)
        if idx < 0:
            raise RuntimeError(f"No se encontró {old_p!r} en plantilla BGSM para {dst_bgsm.name}")
        buf = buf[:idx] + new_blk + buf[idx + len(old_blk) :]
    dst_bgsm.parent.mkdir(parents=True, exist_ok=True)
    dst_bgsm.write_bytes(buf)
    print(f"[BGSM] {dst_bgsm.name} ({len(buf)} B)")


def extract_maxon_bgsm_bytes() -> bytes:
    with open(FO4_DATA / "Fallout4 - Materials.ba2", "rb") as f:
        _m, _v, _bt, cnt, noff = struct.unpack("<4sI4sIQ", f.read(24))
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(cnt)]
        f.seek(noff)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(cnt)]
        for e, nm in zip(entries, names):
            if nm.lower() == r"materials\armor\knightunderarmor\maxoncoat.bgsm":
                f.seek(e[4])
                raw = f.read(e[5] if e[5] else e[6])
                if e[5]:
                    raw = zlib.decompress(raw)
                return raw
    raise FileNotFoundError("No se encontró MaxonCoat.BGSM")


def prepare_textures_and_materials() -> None:
    OUT_TEX_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MAT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Textura base recolorida del abrigo VTSalesman + materiales SantaSuit / SantaSuit2sided
    coat_im = build_recolored_vtsalesman_diffuse()
    coat_im.resize((512, 512), Image.LANCZOS).save(OUT_TEX_DIR / "preview_SantaCoatBase_d.png")
    write_dxt5_dds(coat_im, OUT_TEX_DIR / "SantaCoatBase_d.dds")

    vt_bgsm = (REF_DIR / "VTSalesman.bgsm").read_bytes()
    clone_bgsm_with_paths(
        vt_bgsm,
        OUT_MAT_DIR / "SantaSuit.bgsm",
        [("clothes/vaulttecsalesman/vtsalesman_d.dds", "NEY/SantaCoatBase_d.dds")],
    )
    clone_bgsm_with_paths(
        vt_bgsm,
        OUT_MAT_DIR / "SantaSuit2sided.bgsm",
        [("clothes/vaulttecsalesman/vtsalesman_d.dds", "NEY/SantaCoatBase_d.dds")],
    )

    # 2. Atlas PBR de accesorios y barba/bigote
    cloth_im, nx, ny, spec_r, spec_g = build_santa_cloth_pbr(1024)
    cloth_im.resize((512, 512), Image.LANCZOS).save(OUT_TEX_DIR / "preview_SantaCloth_d.png")
    write_dxt5_dds(cloth_im, OUT_TEX_DIR / "SantaCloth_d.dds")
    write_bc5_dds(nx, ny, OUT_TEX_DIR / "SantaCloth_n.dds")
    write_bc5_dds(spec_r, spec_g, OUT_TEX_DIR / "SantaCloth_s.dds")

    maxon_bgsm = extract_maxon_bgsm_bytes()
    clone_bgsm_with_paths(
        maxon_bgsm,
        OUT_MAT_DIR / "SantaCloth.bgsm",
        [
            ("Armor/KnightUnderArmor/MaxonCoat_d.dds", "NEY/SantaCloth_d.dds"),
            ("Armor/KnightUnderArmor/MaxonCoat_n.dds", "NEY/SantaCloth_n.dds"),
            ("Armor/KnightUnderArmor/MaxonCoat_s.dds", "NEY/SantaCloth_s.dds"),
        ],
    )


# ==============================================================================
# 3. WORKER BLENDER 5.3 + PYNIFLY (Abrigo, Barba larga, Gorro y Auditoría 5-Gates)
# ==============================================================================
def run_blender_worker() -> None:
    import bpy
    import bmesh
    from mathutils import Vector, Matrix, Euler

    OUT_MESH_DIR.mkdir(parents=True, exist_ok=True)

    def clear_scene():
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)
        for arm in list(bpy.data.armatures):
            bpy.data.armatures.remove(arm)

    def set_shader_props(mat, bgsm_rel: str, d_rel: str, n_rel: str, s_rel: str):
        mat["BS_Shader_Block_Name"] = "BSLightingShaderProperty"
        mat["BSLSP_Shader_Name"] = bgsm_rel
        mat["BSShaderTextureSet_Diffuse"] = d_rel
        mat["BSShaderTextureSet_Normal"] = n_rel
        mat["BSShaderTextureSet_Specular"] = s_rel
        mat["BSShaderTextureSet_EnvMap"] = r"textures\Shared\Cubemaps\mipblur_InstInterior.dds"
        for k in ("BSShaderTextureSet_EnvMapMask", "BSLSP_Shader_Type"):
            if k in mat:
                del mat[k]
        if hasattr(mat, "pyn_shader"):
            mat.pyn_shader.Shader_Type = ""
        if mat.node_tree:
            for n in list(mat.node_tree.nodes):
                if n.bl_idname == "ShaderNodeTexImage":
                    n.image = None

    def assign_quadrant_uv(obj, quad: str, vertical_strands: bool = False):
        bounds = {
            "red": (0.08, 0.42, 0.58, 0.92),
            "fur": (0.58, 0.92, 0.58, 0.92),
            "belt": (0.08, 0.42, 0.08, 0.42),
            "gold": (0.58, 0.92, 0.08, 0.42),
        }[quad]
        u0, u1, v0, v1 = bounds
        me = obj.data
        uv_layer = me.uv_layers.active or me.uv_layers.new(name="UVMap")
        zs = [v.co.z for v in me.vertices]
        xs = [v.co.x for v in me.vertices]
        z_min, z_max = min(zs), max(zs)
        x_min, x_max = min(xs), max(xs)
        z_span = max(0.01, z_max - z_min)
        x_span = max(0.01, x_max - x_min)
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                if vertical_strands:
                    tu = (v.x - x_min) / x_span
                else:
                    tu = (math.atan2(v.x, v.y) + math.pi) / (2.0 * math.pi)
                tv = (v.z - z_min) / z_span
                uv_layer.data[li].uv = (u0 + tu * (u1 - u0), v0 + tv * (v1 - v0))

    def bind_weights_from_source(dst_obj, src_obj, armature_obj, torso_only_rigid: bool = False, strip_leg_weights: bool = False):
        dst_obj.parent = armature_obj
        for vg in list(dst_obj.vertex_groups):
            dst_obj.vertex_groups.remove(vg)
        mod = dst_obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = armature_obj

        bpy.ops.object.select_all(action="DESELECT")
        src_obj.select_set(True)
        dst_obj.select_set(True)
        bpy.context.view_layer.objects.active = src_obj
        bpy.ops.object.data_transfer(
            data_type="VGROUP_WEIGHTS",
            vert_mapping="NEAREST",
            layers_select_src="ALL",
            layers_select_dst="NAME",
            mix_mode="REPLACE",
        )
        for vg in list(dst_obj.vertex_groups):
            if vg.name.startswith("FO4 Seg"):
                dst_obj.vertex_groups.remove(vg)
        if torso_only_rigid:
            keep_bones = {"SPINE1", "SPINE2", "Spine1_skin", "Spine2_skin", "UpperBelly_skin", "Belly_skin", "Pelvis_skin", "Chest_skin"}
            for vg in list(dst_obj.vertex_groups):
                if vg.name not in keep_bones:
                    dst_obj.vertex_groups.remove(vg)
            spine_vg = dst_obj.vertex_groups.get("SPINE1") or dst_obj.vertex_groups.new(name="SPINE1")
            for v in dst_obj.data.vertices:
                tot = sum(g.weight for g in v.groups)
                if tot > 1e-4:
                    for g in v.groups:
                        g.weight /= tot
                else:
                    spine_vg.add([v.index], 1.0, "REPLACE")
        elif strip_leg_weights:
            # Copiar pesos EXCLUSIVAMENTE desde vértices de la falda del abrigo (Cloth_BN_TrenchCoat_*),
            # jamás desde las perneras interiores del pantalón (Leg_Thigh/Leg_Calf) a la misma cota Z.
            from mathutils.kdtree import KDTree

            src_me = src_obj.data
            cloth_vgs = {vg.index: vg.name for vg in src_obj.vertex_groups if vg.name.startswith("Cloth_BN_TrenchCoat_")}
            valid_src = []
            for sv in src_me.vertices:
                c_ws = [(cloth_vgs[g.group], g.weight) for g in sv.groups if g.group in cloth_vgs and g.weight > 0.05]
                if c_ws:
                    valid_src.append((src_obj.matrix_world @ sv.co, c_ws))

            kd = KDTree(len(valid_src))
            for i_k, (w_co, _ws) in enumerate(valid_src):
                kd.insert(w_co, i_k)
            kd.balance()

            for vg in list(dst_obj.vertex_groups):
                dst_obj.vertex_groups.remove(vg)

            for dv in dst_obj.data.vertices:
                w_dv = dst_obj.matrix_world @ dv.co
                _co, idx_k, _dist = kd.find(w_dv)
                _src_co, src_ws = valid_src[idx_k]
                tot = sum(w for _bn, w in src_ws) or 1.0
                for bname, w in src_ws:
                    vg = dst_obj.vertex_groups.get(bname) or dst_obj.vertex_groups.new(name=bname)
                    vg.add([dv.index], w / tot, "REPLACE")

    def smooth01(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    # ------------------------------------------------------------------
    # A. CONSTRUIR SantaSuitM.nif SOBRE VTSalesman\MCoat.nif
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.import_scene.pynifly(filepath=str(REF_DIR / "vtsalesman_m.nif"), import_cutpoints=False, import_tris=False)

    arm_obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    mcoat = bpy.data.objects["MCoat:0"]
    hands_obj = bpy.data.objects.get("BaseMaleBodyFitted:0")

    orig_pts = [mcoat.matrix_world @ v.co for v in mcoat.data.vertices]
    arm_profile = []
    for ax in range(15, 35, 2):
        sl = [p for p in orig_pts if p.z >= 74.0 and ax <= abs(p.x) < ax + 2]
        if sl:
            arm_profile.append((ax + 1.0, sum(p.y for p in sl) / len(sl), sum(p.z for p in sl) / len(sl)))

    def interp_arm_center(abs_x: float) -> tuple[float, float]:
        if not arm_profile:
            return (0.0, 90.0)
        if abs_x <= arm_profile[0][0]:
            return (arm_profile[0][1], arm_profile[0][2])
        if abs_x >= arm_profile[-1][0]:
            return (arm_profile[-1][1], arm_profile[-1][2])
        for k in range(len(arm_profile) - 1):
            x0, y0, z0 = arm_profile[k]
            x1, y1, z1 = arm_profile[k + 1]
            if x0 <= abs_x <= x1:
                t = (abs_x - x0) / max(1e-4, x1 - x0)
                return (y0 + t * (y1 - y0), z0 + t * (z1 - z0))
        return (arm_profile[-1][1], arm_profile[-1][2])

    # Modelado suave y sano (porque MayorMcDonough + MWGT=0.78 aporta volumen en juego sin exagerar vientre)
    def santa_clean_coat_delta(wco: Vector) -> Vector:
        dx = 0.0
        dy = 0.0
        dz = 0.0
        ax = abs(wco.x)

        # 1. Cuerpo ancho de abrigo invernal (hombros, pecho y cintura equilibrados, cero pico)
        tz_t = smooth01((wco.z - 34.0) / 14.0) * smooth01((118.0 - wco.z) / 8.0)
        tx_t = smooth01((23.5 - ax) / 8.0)
        wt = tz_t * tx_t
        if wt > 1e-4:
            # +16% anchura en cintura/faldón, +12% en hombros
            xg = 0.165 - 0.040 * smooth01((wco.z - 94.0) / 18.0)
            dx += wco.x * xg * wt
            # Arco amplio chest->waist->hem (máximo +3.8 u suave integral sin pico)
            z_barrel = smooth01((wco.z - 42.0) / 24.0) * smooth01((112.0 - wco.z) / 15.0)
            broad_front = math.cos(min(1.0, ax / 21.0) * (math.pi * 0.38)) ** 0.62
            if wco.y >= -1.0:
                dy += 3.80 * z_barrel * broad_front * wt
            else:
                dy -= 2.05 * z_barrel * wt

        # 2. Mangas ligeramente más abrigadas (z >= 72, sin tocar muñeca ni manos)
        if wco.z >= 72.0 and 14.5 <= ax <= 33.5:
            wa = smooth01((wco.z - 72.0) / 5.0) * smooth01((ax - 14.5) / 4.5) * smooth01((33.5 - ax) / 3.5)
            if wa > 1e-4:
                yc, zc = interp_arm_center(ax)
                gain = 0.13 * smooth01((33.0 - ax) / 12.0) + 0.03
                dy += (wco.y - yc) * gain * wa
                arm_dz_mask = 1.0 - 0.55 * smooth01((wco.z - zc) / 4.5)
                dz += (wco.z - zc) * gain * wa * arm_dz_mask

        return Vector((dx, dy, dz))

    bm_c = bmesh.new()
    bm_c.from_mesh(mcoat.data)
    for v in bm_c.verts:
        wco = mcoat.matrix_world @ v.co
        wco += santa_clean_coat_delta(wco)
        v.co = mcoat.matrix_world.inverted() @ wco
    bm_c.normal_update()
    bm_c.to_mesh(mcoat.data)
    mcoat.data.update()
    bm_c.free()

    # Asignar material SantaSuit al abrigo (mantiene normal y specular limpios de VTSalesman)
    set_shader_props(
        mcoat.data.materials[0],
        r"Materials\NEY\SantaSuit.bgsm",
        r"textures\NEY\SantaCoatBase_d.dds",
        r"textures\Clothes\VaultTecSalesman\VTSalesman_n.dds",
        r"textures\Clothes\VaultTecSalesman\VTSalesman_s.dds",
    )

    # Medir contorno polar real de cintura Z=81..85.5 sobre mcoat
    c_pts = [mcoat.matrix_world @ v.co for v in mcoat.data.vertices]
    belt_pts = [p for p in c_pts if 81.0 <= p.z <= 85.8 and abs(p.x) < 22.0]
    yf_b = max(p.y for p in belt_pts)
    yb_b = min(p.y for p in belt_pts)
    yc_belt = 0.5 * (yf_b + yb_b)

    n_belt_bins = 48
    raw_rb = [[] for _ in range(n_belt_bins)]
    for p in belt_pts:
        ang = math.atan2(p.x, p.y - yc_belt)
        if ang < 0.0:
            ang += 2.0 * math.pi
        idx = int((ang / (2.0 * math.pi)) * n_belt_bins) % n_belt_bins
        raw_rb[idx].append(math.hypot(p.x, p.y - yc_belt))
    bin_rb = [max(lst) if lst else 15.0 for lst in raw_rb]
    smooth_belt_r = []
    for i in range(n_belt_bins):
        acc = 0.22 * bin_rb[(i - 1) % n_belt_bins] + 0.56 * bin_rb[i] + 0.22 * bin_rb[(i + 1) % n_belt_bins]
        smooth_belt_r.append(max(bin_rb[i] + 0.08, acc + 0.12))

    # Medir contorno polar del bajo del abrigo Z=37.5..41.5
    hem_pts = [p for p in c_pts if 37.5 <= p.z <= 42.0]
    yf_h = max(p.y for p in hem_pts)
    yb_h = min(p.y for p in hem_pts)
    yc_hem = 0.5 * (yf_h + yb_h)
    raw_rh = [[] for _ in range(n_belt_bins)]
    z_hem_by_bin = [[] for _ in range(n_belt_bins)]
    for p in hem_pts:
        ang = math.atan2(p.x, p.y - yc_hem)
        if ang < 0.0:
            ang += 2.0 * math.pi
        idx = int((ang / (2.0 * math.pi)) * n_belt_bins) % n_belt_bins
        raw_rh[idx].append(math.hypot(p.x, p.y - yc_hem))
        z_hem_by_bin[idx].append(p.z)
    smooth_hem_r = []
    smooth_hem_z = []
    for i in range(n_belt_bins):
        r0 = max(raw_rh[i]) if raw_rh[i] else 19.0
        z0 = min(z_hem_by_bin[i]) if z_hem_by_bin[i] else 39.2
        smooth_hem_r.append(r0 + 0.15)
        smooth_hem_z.append(z0 + 0.45)

    def create_addon_mesh(
        name: str,
        bm_builder,
        quad: str,
        torso_only_rigid: bool = False,
        strip_leg_weights: bool = False,
        vertical_strands: bool = False,
    ):
        me = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        bm = bmesh.new()
        bm_builder(bm)
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        assign_quadrant_uv(obj, quad, vertical_strands=vertical_strands)
        mat = bpy.data.materials.new(name=name + "_Mat")
        set_shader_props(
            mat,
            r"Materials\NEY\SantaCloth.bgsm",
            r"textures\NEY\SantaCloth_d.dds",
            r"textures\NEY\SantaCloth_n.dds",
            r"textures\NEY\SantaCloth_s.dds",
        )
        me.materials.append(mat)
        bind_weights_from_source(obj, mcoat, arm_obj, torso_only_rigid=torso_only_rigid, strip_leg_weights=strip_leg_weights)
        return obj

    # B1. Cinturón negro ceñido riggeado SOLO a columna/pelvis (cero flotación al sentarse)
    def build_belt_bm(bm):
        z_bot, z_top = 81.6, 85.4
        thick, inset = 0.52, 0.25
        outer_top, outer_bot, inner_top, inner_bot = [], [], [], []
        for i in range(n_belt_bins):
            th = (2.0 * math.pi * i) / n_belt_bins
            sx, sy = math.sin(th), math.cos(th)
            r_surf = smooth_belt_r[i]
            drop = 0.30 * max(0.0, sy)
            r_out = r_surf + thick
            r_in = max(2.0, r_surf - inset)
            outer_bot.append(bm.verts.new((sx * r_out, yc_belt + sy * r_out, z_bot - drop)))
            outer_top.append(bm.verts.new((sx * r_out, yc_belt + sy * r_out, z_top - drop)))
            inner_bot.append(bm.verts.new((sx * r_in, yc_belt + sy * r_in, z_bot - drop)))
            inner_top.append(bm.verts.new((sx * r_in, yc_belt + sy * r_in, z_top - drop)))
        for i in range(n_belt_bins):
            ni = (i + 1) % n_belt_bins
            bm.faces.new((outer_bot[i], outer_bot[ni], outer_top[ni], outer_top[i]))
            bm.faces.new((outer_top[i], outer_top[ni], inner_top[ni], inner_top[i]))
            bm.faces.new((inner_top[i], inner_top[ni], inner_bot[ni], inner_bot[i]))
            bm.faces.new((inner_bot[i], inner_bot[ni], outer_bot[ni], outer_bot[i]))

    create_addon_mesh("SantaBelt:0", build_belt_bm, "belt", torso_only_rigid=True)

    # B2. Hebilla dorada pegada al cinturón y riggeada igualmente a columna
    front_belt_y = yc_belt + smooth_belt_r[0] + 0.50

    def build_buckle_bm(bm):
        y_back = front_belt_y - 0.35
        y_front = front_belt_y + 0.30
        z_center = 83.2
        hw, hh = 2.8, 2.55
        bw, bh = 0.72, 0.70
        boxes = [
            (0.0, hh - bh * 0.5, hw, bh * 0.5),
            (0.0, -hh + bh * 0.5, hw, bh * 0.5),
            (-hw + bw * 0.5, 0.0, bw * 0.5, hh),
            (hw - bw * 0.5, 0.0, bw * 0.5, hh),
            (0.0, 0.0, 0.20, hh - 0.25),
        ]
        for cx, cz, hx, hz in boxes:
            mat = Matrix.Translation((cx, 0.5 * (y_back + y_front), z_center + cz))
            ret = bmesh.ops.create_cube(bm, size=1.0)
            for v in ret["verts"]:
                v.co.x *= hx * 2.0
                v.co.y *= (y_front - y_back)
                v.co.z *= hz * 2.0
                v.co = mat @ v.co

    create_addon_mesh("SantaBuckle:0", build_buckle_bm, "gold", torso_only_rigid=True)

    # B3. Ribetes de piel blanca clásica: cuello-chal, tira central vertical frontal, bajo del abrigo y puños
    def front_y_at_z(zv: float) -> float:
        sl = [p.y for p in c_pts if abs(p.z - zv) <= 3.0 and abs(p.x) <= 2.6 and p.y > 2.0]
        return max(sl) if sl else 13.5

    def build_fur_trim_bm(bm):
        # 1) Cuello de borreguillo mullido rodeando nuca y solapas del abrigo sin traspasar solapa delantera
        segs = 32
        neck_pts = []
        for i in range(segs):
            th = (2.0 * math.pi * i) / segs
            cx = -8.4 * math.sin(th)
            cy = -1.6 + 7.5 * math.cos(th)
            cz = 112.5 - 3.6 * max(0.0, math.cos(th))
            rad = 1.55 + 0.25 * max(0.0, math.cos(th))
            ring = []
            for j in range(10):
                ph = (2.0 * math.pi * j) / 10
                dx = math.sin(th) * (rad * math.cos(ph))
                dy = math.cos(th) * (rad * math.cos(ph))
                dz = rad * math.sin(ph)
                ring.append(bm.verts.new((cx + dx, cy + dy, cz + dz)))
            neck_pts.append(ring)
        for i in range(segs):
            ni = (i + 1) % segs
            for j in range(10):
                nj = (j + 1) % 10
                bm.faces.new((neck_pts[i][j], neck_pts[ni][j], neck_pts[ni][nj], neck_pts[i][nj]))

        # 2) Tira vertical frontal blanca desde la solapa hasta el bajo (se oculta limpiamente tras el cinturón en Z=81..86)
        n_stacks = 18
        n_sec = 10
        strip_rings = []
        for s in range(n_stacks):
            t = s / (n_stacks - 1)
            zv = 40.5 + t * (104.5 - 40.5)
            fy = front_y_at_z(zv)
            # En zona cinturón, hundir ligeramente detrás del cuero para cero z-fighting
            if 80.5 <= zv <= 86.2:
                fy -= 0.45
            else:
                fy += 0.25
            rx = 2.05
            ry = 0.85
            ring = []
            for j in range(n_sec):
                ph = (2.0 * math.pi * j) / n_sec
                ring.append(bm.verts.new((rx * math.cos(ph), fy + ry * math.sin(ph), zv)))
            strip_rings.append(ring)
        for s in range(n_stacks - 1):
            for j in range(n_sec):
                nj = (j + 1) % n_sec
                bm.faces.new((strip_rings[s][j], strip_rings[s][nj], strip_rings[s + 1][nj], strip_rings[s + 1][j]))

        # 3) Puños blancos ceñidos al borde real de las mangas (37.8 <= |x| <= 40.8, z >= 72)
        for sgn in (1.0, -1.0):
            wrist_pts = [p for p in c_pts if p.z >= 72.0 and 37.8 <= sgn * p.x <= 40.8]
            elbow_pts = [p for p in c_pts if p.z >= 72.0 and 32.5 <= sgn * p.x <= 35.5]
            if not wrist_pts or not elbow_pts:
                continue
            cx = sum(p.x for p in wrist_pts) / len(wrist_pts)
            cy = sum(p.y for p in wrist_pts) / len(wrist_pts)
            cz = sum(p.z for p in wrist_pts) / len(wrist_pts)
            ex = sum(p.x for p in elbow_pts) / len(elbow_pts)
            ey = sum(p.y for p in elbow_pts) / len(elbow_pts)
            ez = sum(p.z for p in elbow_pts) / len(elbow_pts)
            axis = Vector((cx - ex, cy - ey, cz - ez)).normalized()
            c_pt = Vector((cx, cy, cz)) - axis * 0.65
            u_vec = axis.cross(Vector((0.0, 0.0, 1.0))).normalized()
            v_vec = u_vec.cross(axis).normalized()
            perps = []
            for p in wrist_pts:
                dv = Vector((p.x - cx, p.y - cy, p.z - cz))
                dv_perp = dv - axis * dv.dot(axis)
                perps.append(dv_perp.length)
            perps.sort()
            c_radius = min(3.75, max(2.9, perps[int(len(perps) * 0.78)] + 0.20))
            cuff_rings = []
            n_ang = 20
            for a_i in range(n_ang):
                th = (2.0 * math.pi * a_i) / n_ang
                radial = u_vec * math.cos(th) + v_vec * math.sin(th)
                ring_c = c_pt + radial * c_radius
                sub_r = []
                for j in range(10):
                    ph = (2.0 * math.pi * j) / 10
                    pt = ring_c + radial * (0.88 * math.cos(ph)) + axis * (1.45 * math.sin(ph))
                    sub_r.append(bm.verts.new(pt))
                cuff_rings.append(sub_r)
            for a_i in range(n_ang):
                na = (a_i + 1) % n_ang
                for j in range(10):
                    nj = (j + 1) % 10
                    bm.faces.new((cuff_rings[a_i][j], cuff_rings[na][j], cuff_rings[na][nj], cuff_rings[a_i][nj]))

    create_addon_mesh("SantaFurTrim:0", build_fur_trim_bm, "fur", torso_only_rigid=False)

    # B4. Ribete blanco mullido en todo el bajo del abrigo largo (copiado EXCLUSIVAMENTE de vértices Cloth_* del faldón)
    def build_hem_fur_bm(bm):
        hem_rings = []
        for i in range(n_belt_bins):
            th = (2.0 * math.pi * i) / n_belt_bins
            sx, sy = math.sin(th), math.cos(th)
            rh = 0.25 * smooth_hem_r[(i - 1) % n_belt_bins] + 0.5 * smooth_hem_r[i] + 0.25 * smooth_hem_r[(i + 1) % n_belt_bins]
            zh = 0.25 * smooth_hem_z[(i - 1) % n_belt_bins] + 0.5 * smooth_hem_z[i] + 0.25 * smooth_hem_z[(i + 1) % n_belt_bins]
            cx, cy = sx * rh, yc_hem + sy * rh
            rad = 1.45
            ring = []
            for j in range(10):
                ph = (2.0 * math.pi * j) / 10
                ring.append(bm.verts.new((cx + sx * rad * math.cos(ph), cy + sy * rad * math.cos(ph), zh + rad * math.sin(ph))))
            hem_rings.append(ring)
        for i in range(n_belt_bins):
            ni = (i + 1) % n_belt_bins
            for j in range(10):
                nj = (j + 1) % 10
                bm.faces.new((hem_rings[i][j], hem_rings[ni][j], hem_rings[ni][nj], hem_rings[i][nj]))

    create_addon_mesh("SantaHemFur:0", build_hem_fur_bm, "fur", strip_leg_weights=True)

    suit_dst = OUT_MESH_DIR / "SantaSuitM.nif"
    export_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("bhk")]
    bpy.ops.object.select_all(action="DESELECT")
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mcoat
    bpy.ops.export_scene.pynifly(filepath=str(suit_dst), target_game="FO4")
    print("[NIF] Exportado:", suit_dst)

    # ------------------------------------------------------------------
    # B. CONSTRUIR SantaHat.nif (Gorro proporcionado + Barba Larga + Bigote)
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.import_scene.pynifly(filepath=str(REF_DIR / "mlongshoremanscap.nif"), import_cutpoints=False, import_tris=False)
    hat_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    old_cap = bpy.data.objects["MLongshoremansCap:0"]
    bpy.data.objects.remove(old_cap, do_unlink=True)

    # Medidas exactas sobre MayorMcDonough (00002F08.NIF): cráneo x=[-6.1,+6.2], y=[-7.7,+8.5], ojos z~123.5
    head_cx = 0.0
    head_cy = 1.05
    head_rx = 7.45
    head_ry = 8.40
    head_z_front = 125.75
    head_z_back = 118.45

    def make_hat_part(name: str, bm_fn, quad: str, vertical_strands: bool = False):
        me = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        bm = bmesh.new()
        bm_fn(bm)
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        assign_quadrant_uv(obj, quad, vertical_strands=vertical_strands)
        mat = bpy.data.materials.new(name=name + "_Mat")
        set_shader_props(
            mat,
            r"Materials\NEY\SantaCloth.bgsm",
            r"textures\NEY\SantaCloth_d.dds",
            r"textures\NEY\SantaCloth_n.dds",
            r"textures\NEY\SantaCloth_s.dds",
        )
        me.materials.append(mat)
        obj.parent = hat_arm
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = hat_arm
        vg = obj.vertex_groups.new(name="HEAD")
        vg.add([v.index for v in me.vertices], 1.0, "REPLACE")
        return obj

    def hat_brim_z(th: float) -> float:
        f_back = 0.5 * (1.0 - math.cos(th))
        return head_z_front + (head_z_back - head_z_front) * f_back

    # B1. Banda blanca proporcionada (no casco grueso)
    def build_hat_band(bm):
        n_ang, n_tube = 32, 12
        rings = []
        for i in range(n_ang):
            th = (2.0 * math.pi * i) / n_ang
            ux, uy = math.sin(th), math.cos(th)
            cx = head_cx + ux * head_rx
            cy = head_cy + uy * head_ry
            cz = hat_brim_z(th) + 0.35
            ring = []
            for j in range(n_tube):
                ph = (2.0 * math.pi * j) / n_tube
                r_tube = 1.18
                px = cx + ux * (r_tube * math.cos(ph))
                py = cy + uy * (r_tube * math.cos(ph))
                pz = cz + r_tube * 1.12 * math.sin(ph)
                ring.append(bm.verts.new((px, py, pz)))
            rings.append(ring)
        for i in range(n_ang):
            ni = (i + 1) % n_ang
            for j in range(n_tube):
                nj = (j + 1) % n_tube
                bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))

    # B2. Gorro de lana puntiagudo clásico y proporcionado (caída lateral natural, NO cilindro alto)
    tip_pos = Vector((head_cx - 11.8, head_cy - 4.8, 119.8))

    def build_hat_cone(bm):
        n_ang = 32
        n_stacks = 18
        rings = []
        for s in range(n_stacks):
            t = s / (n_stacks - 1)
            center_x = head_cx + (tip_pos.x - head_cx) * (t ** 1.55)
            center_y = head_cy + (tip_pos.y - head_cy) * (t ** 1.45)
            # Cúpula ajustada y cónica que cubre el cráneo (pico en z~132.8) y cae en punta natural hacia el lateral
            arch_z = math.sin(t * math.pi) * 8.4 + 2.4 * math.sin(min(1.0, t * 2.2) * math.pi * 0.5) * (1.0 - t)
            shrink = max(0.08, (1.0 - t * 0.90) ** 0.78)
            rx = max(0.75, (head_rx + 0.30) * shrink)
            ry = max(0.75, (head_ry + 0.30) * shrink)
            ring = []
            for i in range(n_ang):
                th = (2.0 * math.pi * i) / n_ang
                z_rim = hat_brim_z(th) * (1.0 - t) + tip_pos.z * t + arch_z
                ring.append(bm.verts.new((center_x + rx * math.sin(th), center_y + ry * math.cos(th), z_rim)))
            rings.append(ring)
        for s in range(n_stacks - 1):
            for i in range(n_ang):
                ni = (i + 1) % n_ang
                bm.faces.new((rings[s][i], rings[s][ni], rings[s + 1][ni], rings[s + 1][i]))
        tip_v = bm.verts.new(tip_pos)
        for i in range(n_ang):
            ni = (i + 1) % n_ang
            bm.faces.new((rings[-1][i], rings[-1][ni], tip_v))

    def build_hat_pom(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.78, matrix=Matrix.Translation(tip_pos))

    # B3 & B4. Barba larga y bigote en Layered Alpha Hair Cards reales (BigBeard16 + Hairline adaptados a 00000821.NIF)
    beard_cards_src = REF_DIR / "santa_beard_cards_src.nif"
    before_b = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(filepath=str(beard_cards_src), import_cutpoints=False, import_tris=False)
    new_b = set(bpy.data.objects) - before_b
    p_beard_cards = next(o for o in new_b if o.type == "MESH" and "Cards" in o.name)
    p_beard_hl = next(o for o in new_b if o.type == "MESH" and "Hairline" in o.name)
    for o in list(new_b):
        if o not in (p_beard_cards, p_beard_hl) and o.type in ("ARMATURE", "EMPTY"):
            bpy.data.objects.remove(o, do_unlink=True)
    for obj_b, is_hl in ((p_beard_cards, False), (p_beard_hl, True)):
        obj_b.parent = hat_arm
        for mod in list(obj_b.modifiers):
            if mod.type == "ARMATURE":
                mod.object = hat_arm
        for vg in list(obj_b.vertex_groups):
            if vg.name.startswith("FO4 Seg"):
                obj_b.vertex_groups.remove(vg)
        mat_b = bpy.data.materials.new(name=obj_b.name + "_Mat")
        set_shader_props(
            mat_b,
            r"Materials\NEY\SantaBeard_Hairline.bgsm" if is_hl else r"Materials\NEY\SantaBeard_1bit.bgsm",
            r"textures\NEY\SantaBeard_d.dds",
            r"textures\NEY\SantaBeard_n.dds",
            r"textures\NEY\SantaBeard_s.dds",
        )
        mat_b["NiAlphaProperty_flags"] = 4333 if is_hl else 4844
        mat_b["NiAlphaProperty_threshold"] = 90
        obj_b.data.materials.clear()
        obj_b.data.materials.append(mat_b)

    # B5. Cejas blancas espesas y bondadosas de Papá Noel claramente bajo el gorro
    def build_santa_eyebrows(bm):
        for side in (-1.0, 1.0):
            b_rings = []
            for s in range(8):
                t = s / 7.0
                px = side * (1.20 + 2.45 * t)
                py = 8.65 - 0.85 * (t ** 1.4)
                pz = 123.80 + 0.35 * math.sin(t * math.pi) - 0.20 * t
                rad = 0.32 + 0.22 * math.sin(t * math.pi)
                ring = []
                for j in range(8):
                    ph = (2.0 * math.pi * j) / 8
                    ring.append(bm.verts.new((px, py + rad * math.cos(ph), pz + rad * 0.85 * math.sin(ph))))
                b_rings.append(ring)
            for s in range(7):
                for j in range(8):
                    nj = (j + 1) % 8
                    if side > 0:
                        bm.faces.new((b_rings[s][j], b_rings[s][nj], b_rings[s + 1][nj], b_rings[s + 1][j]))
                    else:
                        bm.faces.new((b_rings[s][nj], b_rings[s][j], b_rings[s + 1][j], b_rings[s + 1][nj]))

    p_band = make_hat_part("SantaHatBand:0", build_hat_band, "fur")
    p_cone = make_hat_part("SantaHatCone:0", build_hat_cone, "red")
    p_pom = make_hat_part("SantaHatPom:0", build_hat_pom, "fur")
    p_brows = make_hat_part("SantaEyebrows:0", build_santa_eyebrows, "fur", vertical_strands=True)

    hat_dst = OUT_MESH_DIR / "SantaHat.nif"
    bpy.ops.object.select_all(action="DESELECT")
    for o in (p_band, p_cone, p_pom, p_beard_cards, p_beard_hl, p_brows):
        o.select_set(True)
    bpy.context.view_layer.objects.active = p_cone
    bpy.ops.export_scene.pynifly(filepath=str(hat_dst), target_game="FO4")
    print("[NIF] Exportado:", hat_dst)

    # ------------------------------------------------------------------
    # C. AUDITORÍA VISUAL 5-GATES EN BLENDER EEVEE (4 Paneles + Pose Sentada)
    # ------------------------------------------------------------------
    clear_scene()
    coat_preview = str(OUT_TEX_DIR / "preview_SantaCoatBase_d.png")
    cloth_preview = str(OUT_TEX_DIR / "preview_SantaCloth_d.png")
    beard_preview = str(OUT_TEX_DIR / "preview_SantaBeard_d.png")

    def make_render_mat(name: str, preview_png: str, use_alpha: bool = False):
        mat = bpy.data.materials.new(name=name)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        tex_n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex_n.image = bpy.data.images.load(preview_png, check_existing=True)
        if bsdf:
            mat.node_tree.links.new(tex_n.outputs["Color"], bsdf.inputs["Base Color"])
            if use_alpha:
                mat.node_tree.links.new(tex_n.outputs["Alpha"], bsdf.inputs["Alpha"])
            bsdf.inputs["Roughness"].default_value = 0.72
            bsdf.inputs["Metallic"].default_value = 0.04
        return mat

    mat_render_coat = make_render_mat("RenderCoatMat", coat_preview)
    mat_render_cloth = make_render_mat("RenderClothMat", cloth_preview)
    mat_render_beard = make_render_mat("RenderBeardMat", beard_preview, use_alpha=True)

    def spawn_santa_figure(x_off: float, z_rot_deg: float, seated: bool = False):
        roots = []
        suit_arm = None
        # 1. Traje exportado
        before = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(filepath=str(suit_dst), import_cutpoints=False, import_tris=False)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                roots.append(o)
            if o.type == "ARMATURE":
                suit_arm = o
                o.hide_set(True)
            elif o.type == "EMPTY":
                o.hide_set(True)
            elif o.type == "MESH" and not o.name.startswith("bhk"):
                for p in o.data.polygons:
                    p.use_smooth = True
                if "MCoat" in o.name:
                    o.data.materials.clear()
                    o.data.materials.append(mat_render_coat)
                elif "BaseMaleBody" in o.name:
                    m_sk = bpy.data.materials.new(name="SkinMat")
                    m_sk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.78, 0.59, 0.49, 1.0)
                    o.data.materials.clear()
                    o.data.materials.append(m_sk)
                else:
                    o.data.materials.clear()
                    o.data.materials.append(mat_render_cloth)

        # Simular pose sentada real sobre el armature si se solicita (Gate 4 anti-flotación cinturón)
        if seated and suit_arm is not None:
            pb = suit_arm.pose.bones
            for bname, rot_xyz in [
                ("Leg_Thigh.L", (0.0, 0.0, 1.35)),
                ("Leg_Thigh.R", (0.0, 0.0, -1.35)),
                ("Leg_Calf.L", (0.0, 0.0, -1.30)),
                ("Leg_Calf.R", (0.0, 0.0, 1.30)),
                ("SPINE1", (0.0, 0.0, -0.10)),
                ("Arm_UpperArm.L", (0.0, 0.45, 0.0)),
                ("Arm_UpperArm.R", (0.0, -0.45, 0.0)),
            ]:
                if bname in pb:
                    pb[bname].rotation_mode = "XYZ"
                    pb[bname].rotation_euler = Euler(rot_xyz, "XYZ")
            for bname in pb.keys():
                if bname.startswith("Cloth_BN_TrenchCoat_"):
                    pb[bname].rotation_mode = "XYZ"
                    pb[bname].rotation_euler = Euler((0.0, 0.35, 0.0), "XYZ")
            bpy.context.view_layer.update()

        # 2. Gorro + barba larga Alpha Hair Cards exportados
        before = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(filepath=str(hat_dst), import_cutpoints=False, import_tris=False)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                roots.append(o)
            if o.type in ("ARMATURE", "EMPTY"):
                o.hide_set(True)
            elif o.type == "MESH" and not o.name.startswith("bhk"):
                for p in o.data.polygons:
                    p.use_smooth = True
                o.data.materials.clear()
                if "Beard" in o.name:
                    o.data.materials.append(mat_render_beard)
                else:
                    o.data.materials.append(mat_render_cloth)

        # 3. FaceGeom regordete propio (00000821.NIF)
        face_0821 = ASSET_DIR / "meshes" / "Actors" / "Character" / "FaceGenData" / "FaceGeom" / "NavidadEnElYermo.esp" / "00000821.NIF"
        before = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(filepath=str(face_0821), import_cutpoints=False, import_tris=False)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                roots.append(o)
            if o.type in ("ARMATURE", "EMPTY"):
                o.hide_set(True)
            elif o.type == "MESH" and not o.name.startswith("bhk"):
                if "Beard" in o.name or "Gore" in o.name or "MouthShadow" in o.name:
                    o.hide_set(True)
                    o.hide_render = True
                    continue
                mat = bpy.data.materials.new(name=o.name + "_Mat")
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf:
                    if "Hair" in o.name or "Lashes" in o.name:
                        bsdf.inputs["Base Color"].default_value = (0.94, 0.94, 0.96, 1.0)
                    elif "Eyes" in o.name:
                        bsdf.inputs["Base Color"].default_value = (0.28, 0.42, 0.56, 1.0)
                    else:
                        bsdf.inputs["Base Color"].default_value = (0.79, 0.58, 0.48, 1.0)
                    bsdf.inputs["Roughness"].default_value = 0.70
                o.data.materials.clear()
                o.data.materials.append(mat)

        for rt in roots:
            rt.location.x += x_off
            rt.rotation_euler.z += math.radians(z_rot_deg)

    # 3 ángulos cuerpo entero en vista estándar (-58: 3/4, 0: Frontal, +58: Lateral) + 4º sentado (+116: 3/4 sentado)
    spawn_santa_figure(-58.0, 212.0, seated=False)
    spawn_santa_figure(0.0, 180.0, seated=False)
    spawn_santa_figure(58.0, 95.0, seated=False)
    spawn_santa_figure(116.0, 215.0, seated=True)

    cam_data = bpy.data.cameras.new("SantaCam")
    cam_data.lens = 36.0
    cam_obj = bpy.data.objects.new("SantaCam", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    cam_obj.location = Vector((28.0, -310.0, 82.0))
    cam_obj.rotation_euler = (Vector((28.0, 0.0, 74.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()

    for name, loc, energy, col in [
        ("Key", (-90.0, -210.0, 195.0), 75000.0, (1.0, 0.96, 0.90)),
        ("Fill", (140.0, -190.0, 135.0), 55000.0, (0.90, 0.94, 1.0)),
        ("Rim", (25.0, 110.0, 175.0), 48000.0, (1.0, 0.95, 0.88)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="POINT")
        ldata.energy = energy
        ldata.color = col
        ldata.shadow_soft_size = 24.0
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = Vector(loc)
        bpy.context.scene.collection.objects.link(lobj)

    world = bpy.data.worlds.new("SantaWorld")
    bpy.context.scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.16, 0.18, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.filepath = str(OUT_PREVIEW)
    bpy.ops.render.render(write_still=True)
    print("[Render] Guardada vista previa 3D:", OUT_PREVIEW)

    # Render cercano de retrato facial (rostro MayorMcDonough + barba larga + bigote + gorro proporcionado)
    cam_obj.data.lens = 58.0
    cam_obj.location = Vector((-12.0, -68.0, 122.0))
    cam_obj.rotation_euler = (Vector((0.0, 2.0, 117.5)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.filepath = str(OUT_AUDIT)
    bpy.ops.render.render(write_still=True)
    print("[Render] Guardado retrato de auditoría:", OUT_AUDIT)


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    prepare_textures_and_materials()
    if not BLENDER_EXE.exists():
        raise FileNotFoundError(f"No se encontró Blender en {BLENDER_EXE}")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", "--blender-worker"],
        check=True,
    )
    # Garantizar NiAlphaProperty en las formas de barba dentro de SantaHat.nif
    pynifly_dir = Path(r"C:\Users\educa\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly")
    sys.path.insert(0, str(pynifly_dir))
    from pyn import pynifly
    pynifly.NifFile.Load(str(pynifly_dir / "NiflyDLL.dll"))
    nf_hat = pynifly.NifFile(str(OUT_MESH_DIR / "SantaHat.nif"))
    for s in nf_hat.shapes:
        if "Beard" in s.name:
            is_hl = "Hairline" in s.name
            s.has_alpha_property = True
            s.alpha_property.properties.flags = 4333 if is_hl else 4844
            s.alpha_property.properties.threshold = 90
            s.save_alpha_property()
    nf_hat.save()
    nf_hat_chk = pynifly.NifFile(str(OUT_MESH_DIR / "SantaHat.nif"))
    for s in nf_hat_chk.shapes:
        if "Beard" in s.name:
            assert s.has_alpha_property, f"Falta NiAlphaProperty en {s.name} de SantaHat.nif"
            print(f"[SantaHat Alpha OK] {s.name}: verts={len(s.verts)}, flags={s.alpha_property.properties.flags}, thresh={s.alpha_property.properties.threshold}")


if __name__ == "__main__":
    main()
