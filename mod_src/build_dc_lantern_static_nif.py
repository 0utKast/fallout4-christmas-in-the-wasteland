#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_dc_lantern_static_nif.py
==============================
Generates `assets/meshes/NEY/DCChristmasLanternStatic.nif` directly from 100% vanilla
Fallout 4 meshes inside `Fallout4 - Meshes*.ba2` (Open Modding Policy compliant):

  - Visual mesh, animated flame, glow, and On/Off switch controllers:
      meshes\\setdressing\\lightfixtures\\lightoillamponoffswitch.nif
  - Static Havok collision (`bhkPhysicsSystem`, 2068 B, already Elric-compiled by Bethesda):
      meshes\\setdressing\\lightfixtures\\lantern01.nif

Edits performed losslessly:
  1. `BSXFlags` [1]: 0x2CB -> 0x283 (clears Dynamic 0x40 and Complex 0x08; matches
     Bethesda's own static animated `desklamp01onoff.nif` bit-for-bit).
  2. Moves `collision_object` ref 134 from child `NiNode [133]` (coll = -1) to root
     `NiNode [0]` (coll = 134).
  3. Updates `bhkNPCollisionObject [134]` target from 133 -> 0.
  4. Replaces `bhkPhysicsSystem [135]` (1572 B dynamic) with `lantern01.nif`'s 2068 B
     static `bhkPhysicsSystem` and updates block [135]'s size in the NIF header table.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

FO4_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")
THIS_DIR = Path(__file__).resolve().parent
OUT_NIF = THIS_DIR / "assets" / "meshes" / "NEY" / "DCChristmasLanternStatic.nif"

SRC_VISUAL = r"meshes\setdressing\lightfixtures\lightoillamponoffswitch.nif"
SRC_STATIC_COLL = r"meshes\setdressing\lightfixtures\lantern01.nif"
TARGET_BSX = 0x283  # Animated | Havok | Articulated | ExternalEmit (NO Dynamic 0x40, NO Complex 0x08)


def extract_vanilla_nifs(targets: set[str]) -> dict[str, bytes]:
    found: dict[str, bytes] = {}
    for ba2 in sorted(FO4_DATA.glob("Fallout4 - Meshes*.ba2")):
        with open(ba2, "rb") as f:
            _mg, _ver, _kind, nf, nto = struct.unpack("<4sI4sIQ", f.read(24))
            entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(nf)]
            f.seek(nto)
            names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("latin1") for _ in range(nf)]
            for nm, e in zip(names, entries):
                key = nm.replace("/", "\\").lower()
                if key in targets and key not in found:
                    f.seek(e[4])
                    raw = f.read(e[5] if e[5] else e[6])
                    if e[5]:
                        raw = zlib.decompress(raw)
                    found[key] = raw
    missing = targets - set(found)
    if missing:
        raise FileNotFoundError(f"Missing vanilla NIFs in BA2s: {sorted(missing)}")
    return found


def parse_nif_layout(raw: bytes) -> dict:
    nl = raw.index(b"\n") + 1
    off = nl + 4 + 1 + 4  # version, endian, user_ver
    nb, uv2 = struct.unpack_from("<II", raw, off)
    off += 8
    for _ in range(4 if uv2 >= 130 else 3):
        off += 1 + raw[off]
    nt = struct.unpack_from("<H", raw, off)[0]
    off += 2
    types: list[str] = []
    for _ in range(nt):
        ln = struct.unpack_from("<I", raw, off)[0]
        off += 4
        types.append(raw[off : off + ln].decode("latin1"))
        off += ln
    tidx = list(struct.unpack_from(f"<{nb}H", raw, off))
    off += 2 * nb
    bsz_offset = off
    bsz = list(struct.unpack_from(f"<{nb}I", raw, off))
    off += 4 * nb
    ns, _max_s = struct.unpack_from("<II", raw, off)
    off += 8
    strs: list[str] = []
    for _ in range(ns):
        ln = struct.unpack_from("<I", raw, off)[0]
        off += 4
        strs.append(raw[off : off + ln].decode("latin1"))
        off += ln
    ng = struct.unpack_from("<I", raw, off)[0]
    off += 4 + 4 * ng
    blocks_start = off
    blocks: list[tuple[str, bytes]] = []
    for bi in range(nb):
        bt = types[tidx[bi]]
        blk = raw[off : off + bsz[bi]]
        blocks.append((bt, blk))
        off += bsz[bi]
    footer = raw[off:]
    return {
        "header_prefix": raw[:bsz_offset],
        "after_bsz": raw[bsz_offset + 4 * nb : blocks_start],
        "bsz": bsz,
        "types": types,
        "tidx": tidx,
        "strs": strs,
        "blocks": blocks,
        "footer": footer,
        "parsed_end": off + len(footer),
    }


def ninode_coll_offset(blk: bytes) -> int:
    ne = struct.unpack_from("<I", blk, 4)[0]
    # name(4) + num_extra(4) + extras(4*ne) + ctrl(4) + flags(4) + trans(12) + rot(36) + scale(4)
    return 8 + 4 * ne + 8 + 12 + 36 + 4


def build_static_lantern_nif() -> Path:
    nifs = extract_vanilla_nifs({SRC_VISUAL, SRC_STATIC_COLL})
    vis = parse_nif_layout(nifs[SRC_VISUAL])
    coll_src = parse_nif_layout(nifs[SRC_STATIC_COLL])

    assert vis["parsed_end"] == len(nifs[SRC_VISUAL]), "Visual NIF trailing bytes mismatch"
    assert coll_src["parsed_end"] == len(nifs[SRC_STATIC_COLL]), "Collision source NIF trailing bytes mismatch"

    # Extract Bethesda's compiled static bhkPhysicsSystem from lantern01.nif
    static_phys_bytes = next(blk for bt, blk in coll_src["blocks"] if bt == "bhkPhysicsSystem")
    assert len(static_phys_bytes) == 2068, f"Unexpected lantern01 bhkPhysicsSystem size: {len(static_phys_bytes)}"

    blocks = [(bt, bytearray(blk)) for bt, blk in vis["blocks"]]
    bsz = list(vis["bsz"])

    # Verify exact expected block indices on LightOilLampOnOffSwitch.nif
    assert blocks[0][0] == "NiNode"
    assert blocks[1][0] == "BSXFlags"
    assert blocks[133][0] == "NiNode"
    assert blocks[134][0] == "bhkNPCollisionObject"
    assert blocks[135][0] == "bhkPhysicsSystem"

    # Verify no other block references 134 or 135
    for bi, (bt, blk) in enumerate(blocks):
        if bi in (133, 134, 135):
            continue
        assert struct.pack("<i", 134) not in blk and struct.pack("<i", 135) not in blk, (
            f"Unexpected ref to 134/135 in block [{bi}] {bt}"
        )

    # 1. Clear Dynamic (0x40) & Complex (0x08) in BSXFlags [1] -> 0x283
    old_bsx = struct.unpack_from("<I", blocks[1][1], 4)[0]
    assert old_bsx == 0x2CB, f"Expected BSXFlags 0x2CB, got 0x{old_bsx:X}"
    struct.pack_into("<I", blocks[1][1], 4, TARGET_BSX)

    # 2. Move collision object ref 134 from NiNode [133] -> root NiNode [0]
    c_off_0 = ninode_coll_offset(blocks[0][1])
    c_off_133 = ninode_coll_offset(blocks[133][1])
    assert struct.unpack_from("<i", blocks[0][1], c_off_0)[0] == -1
    assert struct.unpack_from("<i", blocks[133][1], c_off_133)[0] == 134
    struct.pack_into("<i", blocks[0][1], c_off_0, 134)
    struct.pack_into("<i", blocks[133][1], c_off_133, -1)

    # 3. Retarget bhkNPCollisionObject [134] from node 133 -> root node 0
    old_target, coll_flags, phys_ref, unk0 = struct.unpack_from("<IHII", blocks[134][1], 0)
    assert (old_target, coll_flags, phys_ref, unk0) == (133, 128, 135, 0)
    struct.pack_into("<I", blocks[134][1], 0, 0)

    # 4. Replace dynamic bhkPhysicsSystem [135] with lantern01.nif's static bhkPhysicsSystem
    blocks[135] = ("bhkPhysicsSystem", bytearray(static_phys_bytes))
    bsz[135] = len(static_phys_bytes)

    out_bytes = (
        vis["header_prefix"]
        + struct.pack(f"<{len(bsz)}I", *bsz)
        + vis["after_bsz"]
        + b"".join(bytes(blk) for _, blk in blocks)
        + vis["footer"]
    )

    # Audit 1: Re-parse output NIF and assert every invariant
    chk = parse_nif_layout(out_bytes)
    assert chk["parsed_end"] == len(out_bytes)
    assert len(chk["blocks"]) == 166
    out_bsx = struct.unpack_from("<I", chk["blocks"][1][1], 4)[0]
    assert out_bsx == TARGET_BSX and (out_bsx & 0x40) == 0
    assert struct.unpack_from("<i", chk["blocks"][0][1], ninode_coll_offset(chk["blocks"][0][1]))[0] == 134
    assert struct.unpack_from("<i", chk["blocks"][133][1], ninode_coll_offset(chk["blocks"][133][1]))[0] == -1
    assert struct.unpack_from("<IHII", chk["blocks"][134][1], 0) == (0, 128, 135, 0)
    assert chk["blocks"][135][1] == static_phys_bytes

    OUT_NIF.parent.mkdir(parents=True, exist_ok=True)
    OUT_NIF.write_bytes(out_bytes)
    print(
        f"[AUDIT 1 PASS] {OUT_NIF} ({len(out_bytes)} B, 166 blocks, "
        f"BSX=0x{out_bsx:X} [Dynamic=False], coll=root[0]->134->135 [static 2068B])"
    )
    return OUT_NIF


if __name__ == "__main__":
    build_static_lantern_nif()
