# -*- coding: utf-8 -*-
"""
build_santa_coat_pbr.py — Genera el abrigo PBR de invierno de Nicolás / Santa
sobre la malla vanilla ClothesMaxsonCoat (0x001FE1A6):
  - Cuero marrón desgastado -> Rojo carmesí invernal profundo (conservando desgaste y costuras)
  - Cuello de piel y ribetes de puños -> Marfil-nieve cálido
  - Hebillas metálicas, correas negras y canal Alfa original -> intactos

Salidas:
  - assets/textures/NEY/SantaCoat_d.dds (2048x2048 DXT5/BC3 con 12 mipmaps)
  - assets/textures/NEY/preview_SantaCoat_d.png (comparativa Antes / Después)
  - assets/materials/NEY/SantaCoat.bgsm (clonado de MaxonCoat.BGSM apuntando a NEY/SantaCoat_d.dds)
"""

from __future__ import annotations

import io
import os
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

THIS_DIR = Path(__file__).resolve().parent
FO4_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")
MAT_BA2 = FO4_DATA / "Fallout4 - Materials.ba2"
TEX5_BA2 = FO4_DATA / "Fallout4 - Textures5.ba2"

OUT_TEX_DIR = THIS_DIR / "assets" / "textures" / "NEY"
OUT_MAT_DIR = THIS_DIR / "assets" / "materials" / "NEY"


def extract_maxon_bgsm() -> bytes:
    with open(MAT_BA2, "rb") as f:
        _magic, _ver, _btype, cnt, name_off = struct.unpack("<4sI4sIQ", f.read(24))
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(cnt)]
        f.seek(name_off)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(cnt)]
        for e, nm in zip(entries, names):
            if nm.lower() == r"materials\armor\knightunderarmor\maxoncoat.bgsm":
                f.seek(e[4])
                raw = f.read(e[5] if e[5] else e[6])
                if e[5]:
                    raw = zlib.decompress(raw)
                return raw
    raise FileNotFoundError("No se encontró MaxonCoat.BGSM en Fallout4 - Materials.ba2")


def extract_maxon_diffuse() -> Image.Image:
    with open(TEX5_BA2, "rb") as f:
        _magic, _ver, _btype, cnt, name_off = struct.unpack("<4sI4sIQ", f.read(24))
        tex_entries = []
        for _ in range(cnt):
            hdr = struct.unpack("<I4sIBBHHHBBH", f.read(24))
            nch = hdr[4]
            chunks = [struct.unpack("<QIIHHI", f.read(24)) for _ in range(nch)]
            tex_entries.append((hdr, chunks))
        f.seek(name_off)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(cnt)]
        for (hdr, chunks), nm in zip(tex_entries, names):
            if nm.lower() == r"textures\armor\knightunderarmor\maxoncoat_d.dds":
                _, _, _, _, _nch, _chsz, h, w, mips, fmt, _iscube = hdr
                raw_mips = bytearray()
                for off, psz, usz, _smip, _emip, _ in chunks:
                    f.seek(off)
                    b = f.read(psz if psz else usz)
                    if psz:
                        b = zlib.decompress(b)
                    raw_mips.extend(b)
                dds = bytearray(128)
                dds[0:4] = b"DDS "
                struct.pack_into("<IIIIIII", dds, 4, 124, 0x000A1007, h, w, max(1, (w // 4) * (h // 4) * 16), 0, mips)
                struct.pack_into("<I", dds, 108, 0x401008)
                struct.pack_into("<II4sIIIII", dds, 76, 32, 0x4, b"DX10", 0, 0, 0, 0, 0)
                dds_bytes = bytes(dds) + struct.pack("<IIIII", fmt, 3, 0, 1, 0) + bytes(raw_mips)
                return Image.open(io.BytesIO(dds_bytes)).convert("RGBA")
    raise FileNotFoundError("No se encontró MaxonCoat_d.DDS en Fallout4 - Textures5.ba2")


def recolor_santa_coat(im: Image.Image) -> Image.Image:
    """Recolorea selectivamente el cuero a rojo carmesí desgastado y la piel a marfil cálido."""
    rgba = np.asarray(im, dtype=np.float32) / 255.0
    rgb = rgba[:, :, :3]
    alpha = rgba[:, :, 3:4]

    h_px, w_px, _ = rgb.shape
    yy, xx = np.mgrid[0:h_px, 0:w_px]
    u = xx / float(w_px)
    v = yy / float(h_px)

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    delta = maxc - minc
    sat = np.where(maxc > 1e-5, delta / np.maximum(maxc, 1e-5), 0.0)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Máscaras UV para zonas especiales del mapa de MaxsonCoat:
    # 1) Cuello de borrego a la izquierda (excluyendo borde de cuero exterior oscuro)
    in_collar = (u >= 0.025) & (u <= 0.245) & (v >= 0.405) & (v <= 0.815)
    # 2) Ribetes de pelo en puños (centro arriba de las mangas)
    in_cuff_fur = ((u >= 0.515) & (u <= 0.562) & (v >= 0.020) & (v <= 0.265)) | (
        (u >= 0.612) & (u <= 0.662) & (v >= 0.020) & (v <= 0.265)
    )
    # 3) Solapas interiores acolchadas (arriba izquierda) -> marfil/crema invernal limpio (sin manchas rojas)
    in_lapel_quilted = (u >= 0.015) & (u <= 0.265) & (v >= 0.015) & (v <= 0.400) & (lum > 0.20)
    # 4) Hebillas metálicas inferiores izquierda y anillas en D -> no teñir de rojo
    in_metal_buckles = ((u <= 0.185) & (v >= 0.815)) | (
        (u >= 0.205) & (u <= 0.285) & (v >= 0.295) & (v <= 0.720) & (sat < 0.34)
    )

    # Piel de cuello/puños (luminancia media/alta y tono crema-rosado cálido)
    fur_mask = (in_collar & (lum > 0.28) & (r >= b)) | (in_cuff_fur & (lum > 0.22) & (r >= b))
    fur_mask = np.clip(fur_mask.astype(np.float32), 0.0, 1.0)

    # Cuero marrón cálido del abrigo (r > g >= b con saturación cálida, fuera de hebillas, solapas y piel)
    warm_brown = (r > g * 1.04) & (g >= b * 0.98) & (sat >= 0.10) & (lum >= 0.045) & (lum <= 0.58)
    leather_mask = warm_brown & (~in_metal_buckles) & (fur_mask < 0.5) & (~in_lapel_quilted)
    # Suavizar ligeramente los bordes entre cuero y costuras
    w_leather = np.clip((sat - 0.08) / 0.12, 0.0, 1.0) * leather_mask.astype(np.float32)

    out = rgb.copy()

    # Transformación 1: Cuero -> Rojo carmesí invernal envejecido (conserva micro-relieve y desgaste)
    crimson_r = np.clip(lum * 1.95 + 0.050, 0.0, 0.72)
    crimson_g = np.clip(lum * 0.44 + 0.014, 0.0, 0.23)
    crimson_b = np.clip(lum * 0.40 + 0.014, 0.0, 0.21)
    wear_blend = np.clip((lum - 0.32) / 0.25, 0.0, 0.45)
    crimson_rgb = np.stack([crimson_r, crimson_g, crimson_b], axis=-1)
    crimson_rgb = crimson_rgb * (1.0 - wear_blend[..., None]) + np.stack([lum * 1.12, lum * 0.65, lum * 0.60], axis=-1) * wear_blend[..., None]
    out = out * (1.0 - w_leather[..., None]) + crimson_rgb * w_leather[..., None]

    # Transformación 2: Piel del cuello y puños -> Marfil-nieve cálido (desaturado + iluminado suave)
    ivory_r = np.clip(lum * 1.32 + 0.08, 0.0, 0.94)
    ivory_g = np.clip(lum * 1.29 + 0.075, 0.0, 0.92)
    ivory_b = np.clip(lum * 1.21 + 0.065, 0.0, 0.87)
    ivory_rgb = np.stack([ivory_r, ivory_g, ivory_b], axis=-1)
    out = out * (1.0 - fur_mask[..., None]) + ivory_rgb * fur_mask[..., None]

    # Transformación 3: Solapas acolchadas -> tono crema limpio invernal sin suciedad roja
    lapel_w = in_lapel_quilted.astype(np.float32) * 0.85
    lapel_rgb = np.stack([np.clip(lum * 1.18, 0, 0.84), np.clip(lum * 1.14, 0, 0.81), np.clip(lum * 1.05, 0, 0.75)], axis=-1)
    out = out * (1.0 - lapel_w[..., None]) + lapel_rgb * lapel_w[..., None]

    final_rgba = np.concatenate([np.clip(out, 0.0, 1.0), alpha], axis=-1)
    return Image.fromarray((final_rgba * 255.0 + 0.5).astype(np.uint8), "RGBA")


def _encode_dxt5_mip(im: Image.Image) -> bytes:
    """Codifica un mipmap RGBA en bloques DXT5 (BC3) vectorizados (16 bytes por bloque 4x4)."""
    w, h = im.size
    arr = np.asarray(im, dtype=np.uint8)
    # Rellenar hasta múltiplo de 4 para mips 2x2 y 1x1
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
    blocks = arr.reshape(nb_y, 4, nb_x, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)
    nblk = blocks.shape[0]

    # --- Canal Alfa BC4 (8 bytes por bloque) ---
    a = blocks[:, :, 3].astype(np.int32)
    a0 = a.max(axis=1)
    a1 = a.min(axis=1)
    same_a = (a0 == a1)
    # Garantizar a0 > a1 (modo 8 valores interpolados) siempre que sea posible
    a0 = np.where(same_a & (a0 < 255), a0 + 1, a0)
    a1 = np.where(same_a & (a0 == 255), 254, a1)

    # Paleta 8 niveles: [a0, a1, (6a0+1a1)/7, ..., (1a0+6a1)/7]
    pal_a = np.stack(
        [a0, a1] + [((7 - k) * a0 + k * a1 + 3) // 7 for k in range(1, 7)],
        axis=1,
    )  # (nblk, 8)
    dist_a = np.abs(a[:, :, None] - pal_a[:, None, :])
    idx_a = dist_a.argmin(axis=2).astype(np.uint64)  # (nblk, 16)
    bits_a = np.zeros(nblk, dtype=np.uint64)
    for k in range(16):
        bits_a |= (idx_a[:, k] & 0x7) << np.uint64(k * 3)
    alpha_bytes = np.empty((nblk, 8), dtype=np.uint8)
    alpha_bytes[:, 0] = a0.astype(np.uint8)
    alpha_bytes[:, 1] = a1.astype(np.uint8)
    for b_i in range(6):
        alpha_bytes[:, 2 + b_i] = ((bits_a >> np.uint64(b_i * 8)) & np.uint64(0xFF)).astype(np.uint8)

    # --- Canal Color DXT1 (8 bytes por bloque) ---
    rgb = blocks[:, :, :3].astype(np.int32)
    lum = (rgb[:, :, 0] * 30 + rgb[:, :, 1] * 59 + rgb[:, :, 2] * 11)
    idx_max = lum.argmax(axis=1)
    idx_min = lum.argmin(axis=1)
    c0 = rgb[np.arange(nblk), idx_max]
    c1 = rgb[np.arange(nblk), idx_min]

    def to_565(c: np.ndarray) -> np.ndarray:
        r5 = (c[:, 0] >> 3) & 0x1F
        g6 = (c[:, 1] >> 2) & 0x3F
        b5 = (c[:, 2] >> 3) & 0x1F
        return ((r5 << 11) | (g6 << 5) | b5).astype(np.uint16)

    def from_565(c565: np.ndarray) -> np.ndarray:
        r = (((c565 >> 11) & 0x1F) * 255 + 15) // 31
        g = (((c565 >> 5) & 0x3F) * 255 + 31) // 63
        b = ((c565 & 0x1F) * 255 + 15) // 31
        return np.stack([r, g, b], axis=1).astype(np.int32)

    q0 = to_565(c0)
    q1 = to_565(c1)
    swap = q0 < q1
    q0_s = np.where(swap, q1, q0)
    q1_s = np.where(swap, q0, q1)
    eq = q0_s == q1_s
    q0_s = np.where(eq & (q0_s < 0xFFFF), q0_s + 1, q0_s)
    q1_s = np.where(eq & (q0_s == 0xFFFF), 0xFFFE, q1_s)

    p0 = from_565(q0_s)
    p1 = from_565(q1_s)
    p2 = (2 * p0 + p1 + 1) // 3
    p3 = (p0 + 2 * p1 + 1) // 3
    pal_c = np.stack([p0, p1, p2, p3], axis=1)  # (nblk, 4, 3)

    diff_c = rgb[:, :, None, :] - pal_c[:, None, :, :]
    dist_c = (diff_c * diff_c).sum(axis=3)
    idx_c = dist_c.argmin(axis=2).astype(np.uint32)  # (nblk, 16)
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

    out = np.concatenate([alpha_bytes, color_bytes], axis=1)
    return out.tobytes()


def write_dxt5_dds_with_mips(im: Image.Image, dst_dds: Path) -> None:
    w0, h0 = im.size
    mips_data = bytearray()
    cur = im
    w, h = w0, h0
    mip_count = 0
    while True:
        mips_data.extend(_encode_dxt5_mip(cur))
        mip_count += 1
        if w == 1 and h == 1:
            break
        w = max(1, w // 2)
        h = max(1, h // 2)
        cur = cur.resize((w, h), Image.LANCZOS)

    pitch = max(1, (w0 + 3) // 4) * max(1, (h0 + 3) // 4) * 16
    hdr = bytearray(128)
    hdr[0:4] = b"DDS "
    struct.pack_into("<IIIIIII", hdr, 4, 124, 0x000A1007, h0, w0, pitch, 0, mip_count)
    struct.pack_into("<II4sIIIII", hdr, 76, 32, 0x4, b"DXT5", 0, 0, 0, 0, 0)
    struct.pack_into("<I", hdr, 108, 0x401008)

    dst_dds.parent.mkdir(parents=True, exist_ok=True)
    dst_dds.write_bytes(bytes(hdr) + bytes(mips_data))

    # Verificación directa con Pillow
    chk = Image.open(dst_dds)
    assert chk.size == (w0, h0), f"Tamaño DDS inesperado: {chk.size}"
    print(f"[DDS] Generado {dst_dds} ({w0}x{h0}, DXT5/BC3, {mip_count} mipmaps, {dst_dds.stat().st_size:,} B)")


def build_santa_bgsm(orig_bgsm: bytes, dst_bgsm: Path) -> None:
    """Clona MaxonCoat.BGSM sustituyendo solo el string length-prefixed del difuso."""
    old_s = b"Armor/KnightUnderArmor/MaxonCoat_d.dds\x00"
    new_s = b"NEY/SantaCoat_d.dds\x00"
    old_block = struct.pack("<I", len(old_s)) + old_s
    new_block = struct.pack("<I", len(new_s)) + new_s
    idx = orig_bgsm.find(old_block)
    if idx < 0:
        raise RuntimeError("No se encontró el bloque de textura difusa en MaxonCoat.BGSM")
    out_bgsm = orig_bgsm[:idx] + new_block + orig_bgsm[idx + len(old_block) :]
    dst_bgsm.parent.mkdir(parents=True, exist_ok=True)
    dst_bgsm.write_bytes(out_bgsm)
    print(f"[BGSM] Generado {dst_bgsm} ({len(out_bgsm)} bytes)")


def main() -> None:
    OUT_TEX_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MAT_DIR.mkdir(parents=True, exist_ok=True)

    orig_bgsm = extract_maxon_bgsm()
    orig_im = extract_maxon_diffuse()
    santa_im = recolor_santa_coat(orig_im)

    # Guardar vista comparativa Antes vs Después (1024x512)
    left = orig_im.convert("RGB").resize((512, 512), Image.LANCZOS)
    right = santa_im.convert("RGB").resize((512, 512), Image.LANCZOS)
    prev = Image.new("RGB", (1024, 512))
    prev.paste(left, (0, 0))
    prev.paste(right, (512, 0))
    prev_path = OUT_TEX_DIR / "preview_SantaCoat_d.png"
    prev.save(prev_path)
    print(f"[Preview] Guardada comparativa en {prev_path}")

    write_dxt5_dds_with_mips(santa_im, OUT_TEX_DIR / "SantaCoat_d.dds")
    build_santa_bgsm(orig_bgsm, OUT_MAT_DIR / "SantaCoat.bgsm")


if __name__ == "__main__":
    main()
