# -*- coding: utf-8 -*-
"""
build_npc_facegen_and_beard.py — Generador de FaceGen (.NIF + FaceCustomization DDS) y Barba en Layered Alpha Hair Cards
para «Navidad en el Yermo» (cumple `.agents/rules/personajes-3d-realistas.md`):

  1. FaceGeom + FaceCustomization propios preservando exactamente 1696 vértices y orden de `MaleHeadHuman` (100 % lip-sync `.tri`):
     - Santa Claus (`00000821.NIF` + `00000821_d/msn/s.dds`): rostro regordete bonachón con rubor cálido basado en `00002F08.NIF` (sin `Beard13`)
     - Mateo (`00000823.NIF` + `00000823_d/msn/s.dds`): rostro propio diferenciado basado en `000642B6.NIF` (adiós clon Blake Abernathy)
  2. Barba realista de Santa en Layered Alpha Hair Cards (`santa_beard_cards_src.nif` para `SantaHat.nif`):
     - Basada en las tarjetas de pelo reales de Fallout 4 (`BigBeard16.nif` 5.083 verts + `BigBeard06_Hairline.nif` 676 verts)
     - Texturas `SantaBeard_d/n/s.dds` conservando al 100 % la máscara alfa de mechones de `FacialHair02_d.DDS` en tono blanco plateado
     - Materiales `SantaBeard_1bit.bgsm` + `SantaBeard_Hairline.bgsm` y propiedades `NiAlphaProperty` (4844 / 4333, thresh 90)
"""

from __future__ import annotations

import math
import shutil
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
NPC_REF_DIR = ASSET_DIR / "npc_3d_ref"
OUT_TEX_NEY = ASSET_DIR / "textures" / "NEY"
OUT_MAT_NEY = ASSET_DIR / "materials" / "NEY"
OUT_FACEGEOM_DIR = ASSET_DIR / "meshes" / "Actors" / "Character" / "FaceGenData" / "FaceGeom" / "NavidadEnElYermo.esp"
OUT_FACETEX_DIR = ASSET_DIR / "textures" / "Actors" / "Character" / "FaceCustomization" / "NavidadEnElYermo.esp"

FO4_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
PYNIFLY_DIR = Path(r"C:\Users\educa\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly")

DXGI_FMT = {71: b"DXT1", 72: b"DXT1", 74: b"DXT3", 75: b"DXT3", 77: b"DXT5", 78: b"DXT5", 80: b"ATI1", 81: b"ATI1", 83: b"ATI2", 84: b"ATI2"}


def extract_gnrl_from_ba2(ba2_path: Path, want_map: dict[str, Path]) -> None:
    pending = {k.lower(): v for k, v in want_map.items() if not v.exists()}
    if not pending:
        return
    with open(ba2_path, "rb") as f:
        _m, _v, typ, count, name_off = struct.unpack("<4sI4sIQ", f.read(24))
        assert typ == b"GNRL"
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(count)]
        f.seek(name_off)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(count)]
        for nm, e in zip(names, entries):
            dst = pending.get(nm.lower())
            if dst is not None:
                f.seek(e[4])
                raw = f.read(e[5] if e[5] else e[6])
                if e[5]:
                    raw = zlib.decompress(raw)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(raw)
                print(f"[Extract GNRL] {dst.name} ({len(raw):,} B)")


def extract_dx10_from_ba2(ba2_path: Path, want_map: dict[str, Path]) -> None:
    pending = {k.lower(): v for k, v in want_map.items() if not v.exists()}
    if not pending:
        return
    with open(ba2_path, "rb") as f:
        _m, _v, typ, count, name_off = struct.unpack("<4sI4sIQ", f.read(24))
        assert typ == b"DX10"
        records = []
        for _ in range(count):
            _nh, _ext, _dh, _u0, num_chunks, _csz, h, w, num_mips, fmt, _cube = struct.unpack("<I4sIBBHHHBBH", f.read(24))
            chunks = [struct.unpack("<QIIHHI", f.read(24)) for _ in range(num_chunks)]
            records.append((h, w, num_mips, fmt, chunks))
        f.seek(name_off)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(count)]
        for nm, (h, w, num_mips, fmt, chunks) in zip(names, records):
            dst = pending.get(nm.lower())
            if dst is not None:
                fourcc = DXGI_FMT.get(fmt)
                hdr = bytearray(128)
                hdr[0:4] = b"DDS "
                pitch = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * (8 if fourcc in (b"DXT1", b"ATI1") else 16)
                struct.pack_into("<IIIIIII", hdr, 4, 124, 0x000A1007, h, w, pitch, 0, num_mips)
                if fourcc:
                    struct.pack_into("<II4sIIIII", hdr, 76, 32, 0x4, fourcc, 0, 0, 0, 0, 0)
                    extra = b""
                else:
                    struct.pack_into("<II4sIIIII", hdr, 76, 32, 0x4, b"DX10", 0, 0, 0, 0, 0)
                    extra = struct.pack("<5I", fmt, 3, 0, 1, 0)
                struct.pack_into("<I", hdr, 108, 0x401008)
                body = bytearray()
                for off, psz, fsz, _sm, _em, _al in chunks:
                    f.seek(off)
                    raw = f.read(psz if psz else fsz)
                    if psz:
                        raw = zlib.decompress(raw)
                    body.extend(raw)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(bytes(hdr) + extra + bytes(body))
                print(f"[Extract DX10] {dst.name} ({w}x{h}, {len(body):,} B)")


def prepare_assets() -> None:
    sys.path.insert(0, str(THIS_DIR))
    from build_santa_3d_assets import clone_bgsm_with_paths, extract_maxon_bgsm_bytes, write_dxt1_dds, write_dxt5_dds

    NPC_REF_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TEX_NEY.mkdir(parents=True, exist_ok=True)
    OUT_MAT_NEY.mkdir(parents=True, exist_ok=True)
    OUT_FACEGEOM_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FACETEX_DIR.mkdir(parents=True, exist_ok=True)

    extract_gnrl_from_ba2(
        FO4_DATA / "Fallout4 - Meshes.ba2",
        {
            r"meshes\actors\character\facegendata\facegeom\fallout4.esm\000642b6.nif": NPC_REF_DIR / "000642B6.NIF",
            r"meshes\actors\character\characterassets\beards\bigbeard16.nif": REF_DIR / "bigbeard16.nif",
            r"meshes\actors\character\characterassets\beards\bigbeard06_hairline.nif": REF_DIR / "bigbeard06_hairline.nif",
        },
    )
    extract_dx10_from_ba2(
        FO4_DATA / "Fallout4 - Textures1.ba2",
        {
            r"textures\actors\character\hair\facialhair02_d.dds": NPC_REF_DIR / "FacialHair02_d.DDS",
            r"textures\actors\character\hair\facialhair02_n.dds": NPC_REF_DIR / "FacialHair02_n.DDS",
            r"textures\actors\character\hair\facialhair02_s.dds": NPC_REF_DIR / "FacialHair02_s.DDS",
        },
    )
    extract_dx10_from_ba2(
        FO4_DATA / "Fallout4 - Textures3.ba2",
        {
            r"textures\actors\character\facecustomization\fallout4.esm\00002f08_d.dds": NPC_REF_DIR / "00002F08_d.DDS",
            r"textures\actors\character\facecustomization\fallout4.esm\00002f08_msn.dds": NPC_REF_DIR / "00002F08_msn.DDS",
            r"textures\actors\character\facecustomization\fallout4.esm\00002f08_s.dds": NPC_REF_DIR / "00002F08_s.DDS",
        },
    )
    extract_dx10_from_ba2(
        FO4_DATA / "Fallout4 - Textures4.ba2",
        {
            r"textures\actors\character\facecustomization\fallout4.esm\000642b6_d.dds": NPC_REF_DIR / "000642B6_d.DDS",
            r"textures\actors\character\facecustomization\fallout4.esm\000642b6_msn.dds": NPC_REF_DIR / "000642B6_msn.DDS",
            r"textures\actors\character\facecustomization\fallout4.esm\000642b6_s.dds": NPC_REF_DIR / "000642B6_s.DDS",
        },
    )

    # 1. Texturas reales de barba blanca plateada conservando 100 % la máscara alfa de FacialHair02_d.DDS
    fh_im = Image.open(NPC_REF_DIR / "FacialHair02_d.DDS").convert("RGBA")
    fh_arr = np.array(fh_im, dtype=np.float32)
    lum = 0.299 * fh_arr[:, :, 0] + 0.587 * fh_arr[:, :, 1] + 0.114 * fh_arr[:, :, 2]
    # Escalar luminancia neutra al rango blanco plateado cálido manteniendo sombras entre mechones y alfa intacto
    white_v = np.clip((lum - 35.0) * 1.18 + 188.0, 152.0, 248.0)
    sb_arr = np.stack(
        [
            np.clip(white_v + 2.0, 0, 255),
            np.clip(white_v, 0, 255),
            np.clip(white_v - 3.0, 0, 255),
            fh_arr[:, :, 3],
        ],
        axis=2,
    ).astype(np.uint8)
    sb_im = Image.fromarray(sb_arr, mode="RGBA")
    sb_im.save(OUT_TEX_NEY / "preview_SantaBeard_d.png")
    write_dxt5_dds(sb_im, OUT_TEX_NEY / "SantaBeard_d.dds")
    shutil.copy2(NPC_REF_DIR / "FacialHair02_n.DDS", OUT_TEX_NEY / "SantaBeard_n.dds")
    shutil.copy2(NPC_REF_DIR / "FacialHair02_s.DDS", OUT_TEX_NEY / "SantaBeard_s.dds")

    # 2. Materiales BGSM para tarjetas de pelo sin tinte negro de HairTint en ARMO
    maxon_bgsm = extract_maxon_bgsm_bytes()
    for bname in ("SantaBeard_1bit.bgsm", "SantaBeard_Hairline.bgsm"):
        clone_bgsm_with_paths(
            maxon_bgsm,
            OUT_MAT_NEY / bname,
            [
                ("Armor/KnightUnderArmor/MaxonCoat_d.dds", "NEY/SantaBeard_d.dds"),
                ("Armor/KnightUnderArmor/MaxonCoat_n.dds", "NEY/SantaBeard_n.dds"),
                ("Armor/KnightUnderArmor/MaxonCoat_s.dds", "NEY/SantaBeard_s.dds"),
            ],
        )

    # 3. FaceCustomization de Santa (00000821_d/msn/s): rubor cálido sutil en mejillas/nariz sobre 00002F08_d
    santa_im = Image.open(NPC_REF_DIR / "00002F08_d.DDS").convert("RGBA")
    s_arr = np.array(santa_im, dtype=np.float32)
    h, w, _ = s_arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Zonas UV de mejillas en BaseMaleHead (simétricas alrededor del tercio medio-bajo) y puente nasal central
    cheek_l = np.exp(-(((xx - w * 0.34) / (w * 0.085)) ** 2 + ((yy - h * 0.45) / (h * 0.075)) ** 2))
    cheek_r = np.exp(-(((xx - w * 0.66) / (w * 0.085)) ** 2 + ((yy - h * 0.45) / (h * 0.075)) ** 2))
    nose_tip = np.exp(-(((xx - w * 0.50) / (w * 0.045)) ** 2 + ((yy - h * 0.43) / (h * 0.045)) ** 2))
    rosy = np.clip(cheek_l * 0.32 + cheek_r * 0.32 + nose_tip * 0.24, 0.0, 0.36)
    s_arr[:, :, 0] = np.clip(s_arr[:, :, 0] + rosy * 36.0, 0, 255)
    s_arr[:, :, 1] = np.clip(s_arr[:, :, 1] - rosy * 8.0, 0, 255)
    s_arr[:, :, 2] = np.clip(s_arr[:, :, 2] - rosy * 10.0, 0, 255)
    santa_out = Image.fromarray(s_arr.astype(np.uint8), mode="RGBA")
    write_dxt1_dds(santa_out, OUT_FACETEX_DIR / "00000821_d.dds")
    shutil.copy2(NPC_REF_DIR / "00002F08_msn.DDS", OUT_FACETEX_DIR / "00000821_msn.dds")
    shutil.copy2(NPC_REF_DIR / "00002F08_s.DDS", OUT_FACETEX_DIR / "00000821_s.dds")

    # 4. FaceCustomization de Mateo (00000823_d/msn/s): tono más cálido de taller basado en 000642B6
    mateo_im = Image.open(NPC_REF_DIR / "000642B6_d.DDS").convert("RGBA")
    m_arr = np.array(mateo_im, dtype=np.float32)
    m_arr[:, :, 0] = np.clip(m_arr[:, :, 0] * 1.03 + 4.0, 0, 255)
    m_arr[:, :, 1] = np.clip(m_arr[:, :, 1] * 0.99, 0, 255)
    m_arr[:, :, 2] = np.clip(m_arr[:, :, 2] * 0.94, 0, 255)
    write_dxt1_dds(Image.fromarray(m_arr.astype(np.uint8), mode="RGBA"), OUT_FACETEX_DIR / "00000823_d.dds")
    shutil.copy2(NPC_REF_DIR / "000642B6_msn.DDS", OUT_FACETEX_DIR / "00000823_msn.dds")
    shutil.copy2(NPC_REF_DIR / "000642B6_s.DDS", OUT_FACETEX_DIR / "00000823_s.dds")


def run_blender_worker() -> None:
    import bpy
    from mathutils import Vector

    def clear_scene():
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)
        for arm in list(bpy.data.armatures):
            bpy.data.armatures.remove(arm)

    def update_face_tex_paths(head_obj, fid8: str) -> None:
        if not head_obj or not head_obj.data.materials:
            return
        mat = head_obj.data.materials[0]
        mat["BSShaderTextureSet_Diffuse"] = rf"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\{fid8}_d.dds"
        mat["BSShaderTextureSet_Normal"] = rf"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\{fid8}_msn.dds"
        mat["BSShaderTextureSet_Specular"] = rf"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\{fid8}_s.dds"

    # ------------------------------------------------------------------
    # 1. FaceGeom Santa Claus (00000821.NIF): regordete y sin Beard13
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.import_scene.pynifly(filepath=str(REF_DIR / "mayormcdonough_face.nif"), import_cutpoints=False, import_tris=False)
    for o in list(bpy.data.objects):
        if "Beard" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)

    mh = bpy.data.objects["MaleHeadHuman"]
    assert len(mh.data.vertices) == 1696, f"Esperados 1696 verts en MaleHeadHuman, encontrados {len(mh.data.vertices)}"
    for v in mh.data.vertices:
        # Espacio relativo al hueso cabeza (aprox Z in [-12..+8], Y forward ~+9)
        x, y, z = v.co.x, v.co.y, v.co.z
        ax = abs(x)
        # Mejillas llenas (+14% lateral y +0.65 forward en zona malar)
        w_cheek = math.exp(-(((ax - 3.6) / 2.2) ** 2 + ((z + 2.0) / 3.4) ** 2)) * (1.0 if y > 0.5 else 0.3)
        # Papada y mandíbula ancha y bondadosa de anciano
        w_jowl = math.exp(-(((z + 6.4) / 2.5) ** 2 + ((y - 3.8) / 3.2) ** 2)) * (1.0 if ax < 5.5 else 0.4)
        # Mejilla/pomulo alto ligeramente más redondeado
        v.co.x = x + math.copysign(1.0, x) * (0.72 * w_cheek + 0.52 * w_jowl) if ax > 0.35 else x
        v.co.y = y + 0.58 * w_cheek + 0.55 * w_jowl
        v.co.z = z - 0.35 * w_jowl
    mh.data.update()

    # También ajustar sutilmente MouthShadow / Hair hairline si acompaña al mentón (nunca alterar topología)
    update_face_tex_paths(mh, "00000821")
    santa_face_nif = OUT_FACEGEOM_DIR / "00000821.NIF"
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.pynifly(filepath=str(santa_face_nif), target_game="FO4")
    print("[FaceGeom] Exportado Santa:", santa_face_nif)

    # ------------------------------------------------------------------
    # 2. FaceGeom Mateo (00000823.NIF): escultor propio sobre 000642B6
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.import_scene.pynifly(filepath=str(NPC_REF_DIR / "000642B6.NIF"), import_cutpoints=False, import_tris=False)
    mh_m = bpy.data.objects["MaleHeadHuman"]
    assert len(mh_m.data.vertices) == 1696, f"Esperados 1696 verts en MaleHeadHuman Mateo, encontrados {len(mh_m.data.vertices)}"
    for v in mh_m.data.vertices:
        x, y, z = v.co.x, v.co.y, v.co.z
        ax = abs(x)
        # Rasgos propios diferenciados: pómulos algo más estrechos, mandíbula marcada, nariz algo más larga
        w_malar = math.exp(-(((ax - 4.0) / 1.8) ** 2 + ((z + 0.8) / 2.6) ** 2)) * (1.0 if y > 2.0 else 0.0)
        w_chin = math.exp(-(((ax) / 2.4) ** 2 + ((z + 6.8) / 2.2) ** 2)) * (1.0 if y > 4.0 else 0.0)
        w_nose = math.exp(-(((ax) / 1.2) ** 2 + ((z + 0.6) / 1.8) ** 2)) * (1.0 if y > 7.2 else 0.0)
        v.co.x = x - math.copysign(0.32 * w_malar, x) if ax > 0.4 else x
        v.co.y = y + 0.42 * w_chin - 0.25 * w_nose
        v.co.z = z - 0.35 * w_chin - 0.22 * w_nose
    mh_m.data.update()
    update_face_tex_paths(mh_m, "00000823")
    mateo_face_nif = OUT_FACEGEOM_DIR / "00000823.NIF"
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.pynifly(filepath=str(mateo_face_nif), target_game="FO4")
    print("[FaceGeom] Exportado Mateo:", mateo_face_nif)

    # ------------------------------------------------------------------
    # 3. Barba Layered Alpha Hair Cards de Santa (BigBeard16 + Hairline)
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.import_scene.pynifly(filepath=str(REF_DIR / "bigbeard16.nif"), import_cutpoints=False, import_tris=False)
    cards_obj = next(o for o in bpy.data.objects if o.type == "MESH" and "BigBeard16" in o.name)
    cards_obj.name = "SantaBeardCards:0"

    before = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(filepath=str(REF_DIR / "bigbeard06_hairline.nif"), import_cutpoints=False, import_tris=False)
    new_objs = set(bpy.data.objects) - before
    hl_obj = next(o for o in new_objs if o.type == "MESH" and "Hairline" in o.name)
    hl_obj.name = "SantaBeardHairline:0"
    for o in list(new_objs):
        if o != hl_obj and o.type in ("ARMATURE", "EMPTY"):
            bpy.data.objects.remove(o, do_unlink=True)

    arm_beard = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    hl_obj.parent = arm_beard
    for mod in hl_obj.modifiers:
        if mod.type == "ARMATURE":
            mod.object = arm_beard

    # Adaptar las tarjetas de pelo al rostro regordete de 00000821.NIF y alargar en cascada frondosa de Papá Noel
    for obj, is_hl in ((cards_obj, False), (hl_obj, True)):
        for v in obj.data.vertices:
            x, y, z = v.co.x, v.co.y, v.co.z
            ax = abs(x)
            # 1) Acompañar ensanchamiento de mejillas/papada para evitar clipping contra 00000821.NIF
            w_cheek = math.exp(-(((ax - 3.6) / 2.4) ** 2 + ((z - (-2.0)) / 3.6) ** 2))
            v.co.x = x + math.copysign(0.75 * w_cheek, x) if ax > 0.35 else x
            v.co.y = y + 0.62 * w_cheek + (0.12 if not is_hl and y > 4.0 and z < -1.0 else 0.0)
            # 2) Alargar cascada inferior en tarjetas (solo bigbeard16; hairline se queda pegado al rostro)
            if not is_hl and z < -1.8:
                t_drop = min(1.0, (-1.8 - z) / 6.2)
                v.co.z = z - 6.8 * (t_drop ** 1.12)
                # Llevar ligeramente hacia delante conforme baja sobre el cuello/pecho y abrir algo las puntas
                v.co.y += 1.45 * (t_drop ** 1.15)
                v.co.x *= (1.0 + 0.14 * math.sin(t_drop * math.pi * 0.85))
        obj.data.update()

        mat = bpy.data.materials.new(name=obj.name + "_Mat")
        mat["BS_Shader_Block_Name"] = "BSLightingShaderProperty"
        mat["BSLSP_Shader_Name"] = r"Materials\NEY\SantaBeard_Hairline.bgsm" if is_hl else r"Materials\NEY\SantaBeard_1bit.bgsm"
        mat["BSShaderTextureSet_Diffuse"] = r"textures\NEY\SantaBeard_d.dds"
        mat["BSShaderTextureSet_Normal"] = r"textures\NEY\SantaBeard_n.dds"
        mat["BSShaderTextureSet_Specular"] = r"textures\NEY\SantaBeard_s.dds"
        mat["NiAlphaProperty_flags"] = 4333 if is_hl else 4844
        mat["NiAlphaProperty_threshold"] = 90
        if hasattr(mat, "pyn_shader"):
            mat.pyn_shader.Shader_Type = ""
        obj.data.materials.clear()
        obj.data.materials.append(mat)

    beard_src_nif = REF_DIR / "santa_beard_cards_src.nif"
    bpy.ops.object.select_all(action="DESELECT")
    cards_obj.select_set(True)
    hl_obj.select_set(True)
    bpy.context.view_layer.objects.active = cards_obj
    bpy.ops.export_scene.pynifly(filepath=str(beard_src_nif), target_game="FO4")
    print("[Beard Cards] Exportado:", beard_src_nif)


def enforce_nif_metadata() -> None:
    sys.path.insert(0, str(PYNIFLY_DIR))
    from pyn import pynifly
    pynifly.NifFile.Load(str(PYNIFLY_DIR / "NiflyDLL.dll"))

    # Verificar paridad exacta de 1696 vértices en ambos FaceGeom
    for fid8 in ("00000821", "00000823"):
        p = OUT_FACEGEOM_DIR / f"{fid8}.NIF"
        nf = pynifly.NifFile(str(p))
        mh = next((s for s in nf.shapes if "MaleHeadHuman" in s.name), None)
        assert mh is not None and len(mh.verts) == 1696 and len(mh.tris) == 3231, (
            f"{fid8}.NIF rompió topología MaleHeadHuman: {len(mh.verts) if mh else None} verts"
        )
        print(f"[FaceGeom OK] {p.name}: MaleHeadHuman = {len(mh.verts)} verts, {len(mh.tris)} tris (100% compatible .tri lip-sync)")

    # Enforzar NiAlphaProperty exacto en santa_beard_cards_src.nif
    bpath = REF_DIR / "santa_beard_cards_src.nif"
    nfb = pynifly.NifFile(str(bpath))
    for s in nfb.shapes:
        is_hl = "Hairline" in s.name
        s.has_alpha_property = True
        s.alpha_property.properties.flags = 4333 if is_hl else 4844
        s.alpha_property.properties.threshold = 90
        s.save_alpha_property()
    nfb.save()
    nfb_chk = pynifly.NifFile(str(bpath))
    for s in nfb_chk.shapes:
        assert s.has_alpha_property, f"{s.name} carece de NiAlphaProperty!"
        print(f"[Beard Alpha OK] {s.name}: verts={len(s.verts)}, alpha_flags={s.alpha_property.properties.flags}, thresh={s.alpha_property.properties.threshold}")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    prepare_assets()
    if "--prepare-only" in sys.argv:
        return
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", str(Path(__file__).resolve()), "--", "--blender-worker"],
        check=True,
    )
    enforce_nif_metadata()


if __name__ == "__main__":
    main()
