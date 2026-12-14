# -*- coding: utf-8 -*-
"""
build_tomas_signs_3d.py — Genera los 2 carteles de madera 3D en español del Puesto de Tomás
para «Navidad en el Yermo» (Blender 5.3 + io_scene_nifly, 100% compatible Fallout 4):

  1. Texturas PBR propias en assets/textures/NEY/:
     - TomasSignMain_d.dds (1024x1024 DXT5): «PUESTO DE AGUA DE TOMÁS / AGUA LIMPIA · CAMBIO JUSTO...»
     - TomasSignCooler_d.dds (1024x1024 DXT5): «AGUA DEL CRUCE / SI TIENES SED Y NO TIENES CHAPAS...»
     - TomasSign_n.dds (1024x1024 ATI2/BC5): relieve de vetas de madera y juntas entre tablones
     - TomasSign_s.dds (1024x1024 ATI2/BC5): acabado mate de madera seca del Yermo
  2. Materiales .BGSM NO-skinned en assets/materials/NEY/:
     - TomasSignMain.bgsm
     - TomasSignCooler.bgsm
  3. Mallas estáticas 3D .NIF en assets/meshes/NEY/:
     - TomasSignMain.nif
     - TomasSignCooler.nif
  4. Render de verificación frontal en assets/tomas_3d/tomas_signs_preview.png

Uso:
  python build_tomas_signs_3d.py
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

if "--blender-worker" not in sys.argv:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

THIS_DIR = Path(__file__).resolve().parent
ASSET_DIR = THIS_DIR / "assets"
OUT_MESH_DIR = ASSET_DIR / "meshes" / "NEY"
OUT_TEX_DIR = ASSET_DIR / "textures" / "NEY"
OUT_MAT_DIR = ASSET_DIR / "materials" / "NEY"
PREVIEW_DIR = ASSET_DIR / "tomas_3d"
OUT_PREVIEW = PREVIEW_DIR / "tomas_signs_preview.png"

FO4_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")


def extract_woodcrate_bgsm_bytes() -> bytes:
    with open(FO4_DATA / "Fallout4 - Materials.ba2", "rb") as f:
        _m, _v, _bt, cnt, noff = struct.unpack("<4sI4sIQ", f.read(24))
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(cnt)]
        f.seek(noff)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("utf-8", "ignore") for _ in range(cnt)]
        for e, nm in zip(entries, names):
            if nm.lower() == r"materials\setdressing\woodcrate\woodcratenoshy.bgsm" or nm.lower() == r"materials\setdressing\woodcrate\woodcratenoshiny.bgsm":
                f.seek(e[4])
                raw = f.read(e[5] if e[5] else e[6])
                if e[5]:
                    raw = zlib.decompress(raw)
                return raw
    raise FileNotFoundError("No se encontró WoodCrateNoShiny.BGSM en Fallout4 - Materials.ba2")


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    fonts_dir = Path(r"C:\Windows\Fonts")
    for name in candidates:
        p = fonts_dir / name
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def _make_wood_base(size: int = 1024, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Crea base procedural de tablones de madera envejecida y su mapa de altura [0..1]."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)

    # Vetas horizontales suavizadas
    grain = (
        np.sin(yy * 0.19 + np.sin(xx * 0.012) * 3.8 + np.sin(yy * 0.05) * 1.6) * 0.45
        + np.sin(yy * 0.52 + xx * 0.008) * 0.25
        + rng.normal(0.0, 0.22, (size, size)).astype(np.float32)
    )
    # Suavizado horizontal simulado por mezcla con vecinos
    grain = 0.55 * grain + 0.225 * np.roll(grain, 2, axis=1) + 0.225 * np.roll(grain, -2, axis=1)

    # Paleta madera seca marrón cálida (panel superior 0..690) y postes más oscuros (700..1024)
    base_r = 124.0 + grain * 16.0
    base_g = 88.0 + grain * 12.0
    base_b = 58.0 + grain * 9.0

    # Oscurecimiento leve por bordes del tablón (panel principal: x in [32..992], y in [28..668])
    dist_edge = np.minimum(
        np.minimum(xx, size - 1 - xx),
        np.where(yy < 695, np.minimum(yy, 695.0 - yy), np.minimum(yy - 695.0, size - 1 - yy)),
    )
    edge_shade = np.clip(0.68 + 0.32 * (dist_edge / 65.0), 0.62, 1.0)
    # Variación ligera por tablón horizontal (cada ~165 px en panel)
    plank_id = (yy // 168.0).astype(np.int32)
    plank_tint = 0.90 + 0.14 * ((plank_id * 37) % 5) / 4.0
    factor = edge_shade * plank_tint

    # Zona postes/reverso inferior más oscura
    is_post = yy >= 695.0
    factor = np.where(is_post, factor * 0.78, factor)

    rgb = np.stack(
        [
            np.clip(base_r * factor, 18, 235),
            np.clip(base_g * factor, 14, 210),
            np.clip(base_b * factor, 10, 180),
        ],
        axis=2,
    )

    # Juntas oscuras entre tablones + ranuras
    hmap = np.clip(0.5 + grain * 0.18, 0.0, 1.0)
    seam_ys = [168, 336, 504, 695]
    for sy in seam_ys:
        mask = np.abs(yy - sy) <= 4.0
        drop = np.exp(-((yy - sy) ** 2) / 4.5)
        rgb *= (1.0 - 0.62 * drop)[:, :, None]
        hmap = np.where(mask, hmap - 0.35 * drop, hmap)

    # Clavos oxidados en esquinas de cada tablón
    for py in (58, 224, 392, 560):
        for px in (54, size - 54):
            d2 = (xx - px) ** 2 + (yy - py) ** 2
            nail = d2 <= 42.0
            rgb = np.where(nail[:, :, None], np.array([48.0, 32.0, 24.0]), rgb)
            hmap = np.where(nail, 0.85, hmap)

    return rgb.astype(np.uint8), np.clip(hmap, 0.0, 1.0)


def _draw_centered_lines(
    im: Image.Image,
    lines: list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int], int]],
    y_start: int,
    box_w: int,
) -> Image.Image:
    draw = ImageDraw.Draw(im)
    y = y_start
    for text, font, color, gap in lines:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (box_w - tw) // 2 - bbox[0]
        # Sombra dura suave tipo pintura desgastada sobre madera
        draw.text((x + 3, y + 3), text, font=font, fill=(28, 18, 12, 215))
        draw.text((x, y), text, font=font, fill=color + (255,))
        y += th + gap
    return im


def generate_textures_and_materials(lang: str = "es") -> None:
    if "--blender-worker" in sys.argv:
        return
    sys.path.insert(0, str(THIS_DIR))
    from build_santa_3d_assets import clone_bgsm_with_paths, write_bc5_dds, write_dxt5_dds

    tex_out_dir = (ASSET_DIR / "textures" / "NEY_en") if lang == "en" else OUT_TEX_DIR
    tex_out_dir.mkdir(parents=True, exist_ok=True)
    OUT_MAT_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    size = 1024
    wood_rgb, hmap = _make_wood_base(size=size, seed=101)

    f_title_lg = _load_font(["impact.ttf", "arialbd.ttf"], 76)
    f_sub = _load_font(["arialbd.ttf", "tahomabd.ttf"], 54)
    f_body = _load_font(["arialbd.ttf", "tahomabd.ttf"], 50)
    f_quote = _load_font(["georgiab.ttf", "arialbd.ttf"], 46)

    if lang == "en":
        main_lines = [
            ("THOMAS'S WATER STAND", f_title_lg, (252, 238, 198), 72),
            ("CLEAN WATER  \u00b7  FAIR TRADE", f_sub, (194, 234, 244), 68),
            ("CROSSROADS PUMP & COOLER", f_body, (248, 235, 206), 68),
            ("\"NO QUESTIONS  \u00b7  NO DEBTS\"", f_quote, (246, 208, 138), 24),
        ]
        cooler_lines = [
            ("CROSSROADS WATER", f_title_lg, (246, 250, 252), 78),
            ("IF YOU'RE THIRSTY AND", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (250, 238, 204), 66),
            ("OUT OF CAPS, TAKE A", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (250, 238, 204), 66),
            ("BOTTLE AND KEEP GOING.", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (198, 240, 218), 24),
        ]
        mateo_lines = [
            ("MATTHEW'S WORKSHOP", f_title_lg, (254, 236, 186), 72),
            ("TOYS  \u00b7  CLOCKWORK", f_sub, (206, 238, 194), 68),
            ("BEARS, CARS & WIND-UPS", f_body, (248, 234, 204), 68),
            ("\"ALMOST ANYTHING CAN BE FIXED\"", f_quote, (246, 204, 134), 24),
        ]
    else:
        main_lines = [
            ("PUESTO DE AGUA DE TOM\u00c1S", f_title_lg, (252, 238, 198), 72),
            ("AGUA LIMPIA  \u00b7  CAMBIO JUSTO", f_sub, (194, 234, 244), 68),
            ("BOMBA Y NEVERA DEL CRUCE", f_body, (248, 235, 206), 68),
            ("\u00abSIN PREGUNTAS  \u00b7  SIN DEUDAS\u00bb", f_quote, (246, 208, 138), 24),
        ]
        cooler_lines = [
            ("AGUA DEL CRUCE", _load_font(["impact.ttf", "arialbd.ttf"], 82), (246, 250, 252), 78),
            ("SI TIENES SED Y NO", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (250, 238, 204), 66),
            ("TIENES CHAPAS, COGE UNA", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (250, 238, 204), 66),
            ("BOTELLA Y SIGUE ADELANTE.", _load_font(["arialbd.ttf", "tahomabd.ttf"], 60), (198, 240, 218), 24),
        ]
        mateo_lines = [
            ("TALLER DE MATEO", f_title_lg, (254, 236, 186), 72),
            ("JUGUETES  \u00b7  RELOJER\u00cdA", f_sub, (206, 238, 194), 68),
            ("OSITOS, COCHES Y CUERDAS", f_body, (248, 234, 204), 68),
            ("\u00abCASI TODO TIENE ARREGLO\u00bb", f_quote, (246, 204, 134), 24),
        ]

    # 1. Cartel principal del puesto de Tomás / Thomas
    im_main = Image.fromarray(np.dstack([wood_rgb, np.full((size, size), 255, dtype=np.uint8)]), mode="RGBA")
    d_m = ImageDraw.Draw(im_main)
    # Banda pintada oscura superior tras título para máximo contraste
    d_m.rectangle([38, 40, size - 38, 154], fill=(42, 26, 17, 185), outline=(228, 208, 168, 205), width=4)
    d_m.rectangle([38, 170, size - 38, 666], outline=(215, 192, 150, 175), width=3)
    im_main = _draw_centered_lines(im_main, main_lines, y_start=60, box_w=size)

    # Desgaste muy sutil (arañazos de madera sobre la pintura) sin comprometer lectura
    rng = np.random.default_rng(77)
    arr_m = np.array(im_main, dtype=np.float32)
    wear = (rng.random((size, size)) > 0.965).astype(np.float32) * 0.25
    arr_m[:, :, :3] = arr_m[:, :, :3] * (1.0 - wear[:, :, None]) + wood_rgb.astype(np.float32) * wear[:, :, None]
    im_main = Image.fromarray(np.clip(arr_m, 0, 255).astype(np.uint8), mode="RGBA")
    im_main.save(tex_out_dir / "preview_TomasSignMain_d.png")
    write_dxt5_dds(im_main, tex_out_dir / "TomasSignMain_d.dds")

    # 2. Cartel compacto de la nevera gratuita
    im_cooler = Image.fromarray(np.dstack([wood_rgb, np.full((size, size), 255, dtype=np.uint8)]), mode="RGBA")
    d_c = ImageDraw.Draw(im_cooler)
    d_c.rectangle([42, 42, size - 42, 162], fill=(32, 54, 62, 200), outline=(216, 234, 238, 210), width=4)
    d_c.rectangle([42, 176, size - 42, 666], outline=(215, 192, 150, 175), width=3)
    im_cooler = _draw_centered_lines(im_cooler, cooler_lines, y_start=62, box_w=size)
    arr_c = np.array(im_cooler, dtype=np.float32)
    arr_c[:, :, :3] = arr_c[:, :, :3] * (1.0 - wear[:, :, None]) + wood_rgb.astype(np.float32) * wear[:, :, None]
    im_cooler = Image.fromarray(np.clip(arr_c, 0, 255).astype(np.uint8), mode="RGBA")
    im_cooler.save(tex_out_dir / "preview_TomasSignCooler_d.png")
    write_dxt5_dds(im_cooler, tex_out_dir / "TomasSignCooler_d.dds")

    # 2b. Cartel principal del Taller de Juguetes de Mateo / Matthew
    im_mateo = Image.fromarray(np.dstack([wood_rgb, np.full((size, size), 255, dtype=np.uint8)]), mode="RGBA")
    d_mt = ImageDraw.Draw(im_mateo)
    d_mt.rectangle([38, 40, size - 38, 154], fill=(58, 32, 22, 195), outline=(235, 206, 152, 210), width=4)
    d_mt.rectangle([38, 170, size - 38, 666], outline=(218, 190, 142, 180), width=3)
    im_mateo = _draw_centered_lines(im_mateo, mateo_lines, y_start=60, box_w=size)
    arr_mt = np.array(im_mateo, dtype=np.float32)
    arr_mt[:, :, :3] = arr_mt[:, :, :3] * (1.0 - wear[:, :, None]) + wood_rgb.astype(np.float32) * wear[:, :, None]
    im_mateo = Image.fromarray(np.clip(arr_mt, 0, 255).astype(np.uint8), mode="RGBA")
    im_mateo.save(tex_out_dir / "preview_MateoSignMain_d.png")
    write_dxt5_dds(im_mateo, tex_out_dir / "MateoSignMain_d.dds")

    if lang == "en":
        print(f"[EN Signs] 3 diffuse DDS + previews generated in {tex_out_dir}")
        return

    # 3. Normal & Specular compartidos
    gx = np.gradient(hmap, axis=1) * 5.0
    gy = np.gradient(hmap, axis=0) * 5.0
    nx = np.clip(-gx * 127.0 + 128.0, 20, 236).astype(np.uint8)
    ny = np.clip(-gy * 127.0 + 128.0, 20, 236).astype(np.uint8)
    write_bc5_dds(nx, ny, OUT_TEX_DIR / "TomasSign_n.dds")

    spec_r = np.full((size, size), 38, dtype=np.uint8)  # Madera seca mate
    spec_g = np.full((size, size), 18, dtype=np.uint8)
    write_bc5_dds(spec_r, spec_g, OUT_TEX_DIR / "TomasSign_s.dds")

    # 4. Materiales BGSM no-skinned (clonados de WoodCrateNoShiny.BGSM)
    base_bgsm = extract_woodcrate_bgsm_bytes()
    clone_bgsm_with_paths(
        base_bgsm,
        OUT_MAT_DIR / "TomasSignMain.bgsm",
        [
            ("SetDressing/WoodCrate/WoodCrate_d.dds", "NEY/TomasSignMain_d.dds"),
            ("SetDressing/WoodCrate/WoodCrate_n.dds", "NEY/TomasSign_n.dds"),
            ("SetDressing/WoodCrate/WoodCrate_s.dds", "NEY/TomasSign_s.dds"),
        ],
    )
    clone_bgsm_with_paths(
        base_bgsm,
        OUT_MAT_DIR / "TomasSignCooler.bgsm",
        [
            ("SetDressing/WoodCrate/WoodCrate_d.dds", "NEY/TomasSignCooler_d.dds"),
            ("SetDressing/WoodCrate/WoodCrate_n.dds", "NEY/TomasSign_n.dds"),
            ("SetDressing/WoodCrate/WoodCrate_s.dds", "NEY/TomasSign_s.dds"),
        ],
    )
    clone_bgsm_with_paths(
        base_bgsm,
        OUT_MAT_DIR / "MateoSignMain.bgsm",
        [
            ("SetDressing/WoodCrate/WoodCrate_d.dds", "NEY/MateoSignMain_d.dds"),
            ("SetDressing/WoodCrate/WoodCrate_n.dds", "NEY/TomasSign_n.dds"),
            ("SetDressing/WoodCrate/WoodCrate_s.dds", "NEY/TomasSign_s.dds"),
        ],
    )


def run_blender_worker() -> None:
    import bpy
    import bmesh
    from mathutils import Vector

    OUT_MESH_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    def clear_scene():
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)

    def make_sign_material(name: str, bgsm_rel: str, diff_rel: str, preview_png: Path):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        mat["BS_Shader_Block_Name"] = "BSLightingShaderProperty"
        mat["BSLSP_Shader_Name"] = bgsm_rel
        mat["BSShaderTextureSet_Diffuse"] = diff_rel
        mat["BSShaderTextureSet_Normal"] = r"textures\NEY\TomasSign_n.dds"
        mat["BSShaderTextureSet_Specular"] = r"textures\NEY\TomasSign_s.dds"
        if hasattr(mat, "pyn_shader"):
            mat.pyn_shader.Shader_Type = ""
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        tex_n = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex_n.image = bpy.data.images.load(str(preview_png), check_existing=True)
        if bsdf:
            mat.node_tree.links.new(tex_n.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.85
            bsdf.inputs["Metallic"].default_value = 0.0
        return mat

    def add_box_uv_wood(bm, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, front_sign: bool = False):
        """Añade un prisma rectangular al bmesh y devuelve sus caras para mapear UVs sin texto invertido."""
        res = bmesh.ops.create_cube(bm, size=1.0)
        verts = res["verts"]
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        sx, sy, sz = (x1 - x0), (y1 - y0), (z1 - z0)
        for v in verts:
            v.co.x = cx + v.co.x * sx
            v.co.y = cy + v.co.y * sy
            v.co.z = cz + v.co.z * sz
        bm.normal_update()
        uv_layer = bm.loops.layers.uv.verify()
        vset = set(verts)
        for f in bm.faces:
            if not all(v in vset for v in f.verts):
                continue
            # Cara frontal mirando -Y (f.normal.y < -0.5) recibe la zona de texto (u in [0.02..0.98], v in [0.34..0.98])
            if front_sign and f.normal.y < -0.5:
                for loop in f.loops:
                    co = loop.vert.co
                    u = 0.02 + ((co.x - x0) / max(1e-4, sx)) * 0.96
                    v_uv = 0.34 + ((co.z - z0) / max(1e-4, sz)) * 0.64
                    loop[uv_layer].uv = (u, v_uv)
            else:
                # Postes, cantos y parte trasera usan franja inferior de madera sin texto (v in [0.03..0.26])
                for loop in f.loops:
                    co = loop.vert.co
                    if abs(f.normal.y) > 0.5:
                        u = 0.05 + ((co.x - x0) / max(1e-4, sx)) * 0.90
                        v_uv = 0.03 + ((co.z - z0) / max(1e-4, sz)) * 0.23
                    elif abs(f.normal.x) > 0.5:
                        u = 0.05 + ((co.y - y0) / max(1e-4, sy)) * 0.90
                        v_uv = 0.03 + ((co.z - z0) / max(1e-4, sz)) * 0.23
                    else:
                        u = 0.05 + ((co.x - x0) / max(1e-4, sx)) * 0.90
                        v_uv = 0.03 + ((co.y - y0) / max(1e-4, sy)) * 0.23
                    loop[uv_layer].uv = (u, v_uv)

    def build_and_export_sign(
        obj_name: str,
        nif_path: Path,
        mat_spec: tuple[str, str, str, Path],
        board_dims: tuple[float, float, float, float],
        two_posts: bool,
        post_z0: float,
        post_z1: float,
    ):
        clear_scene()
        mat = make_sign_material(*mat_spec)
        me = bpy.data.meshes.new(obj_name + "_Mesh")
        obj = bpy.data.objects.new(obj_name, me)
        bpy.context.scene.collection.objects.link(obj)
        bm = bmesh.new()
        bx, by_half, bz0, bz1 = board_dims
        # Tablero principal
        add_box_uv_wood(bm, -bx, bx, -by_half, by_half, bz0, bz1, front_sign=True)
        # Listones superior/inferior de refuerzo trasero
        add_box_uv_wood(bm, -bx + 4.0, bx - 4.0, by_half, by_half + 3.2, bz0 + 4.0, bz0 + 12.0, front_sign=False)
        add_box_uv_wood(bm, -bx + 4.0, bx - 4.0, by_half, by_half + 3.2, bz1 - 12.0, bz1 - 4.0, front_sign=False)
        # Postes clavados por debajo de Z=0 para terreno irregular
        if two_posts:
            for px in (-bx + 12.0, bx - 12.0):
                add_box_uv_wood(bm, px - 4.0, px + 4.0, by_half + 1.0, by_half + 9.0, post_z0, post_z1, front_sign=False)
        else:
            add_box_uv_wood(bm, -4.5, 4.5, by_half + 1.0, by_half + 9.5, post_z0, post_z1, front_sign=False)

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = False

        bpy.ops.object.select_all(action="DESELECT")
        obj["pynGame"] = "FO4"
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.export_scene.pynifly(
            filepath=str(nif_path),
            target_game="FO4",
            intuit_defaults=False,
            export_animations=False,
        )
        print("[NIF] Exportado estático FO4:", nif_path)

    main_nif = OUT_MESH_DIR / "TomasSignMain.nif"
    build_and_export_sign(
        "TomasSignMain:0",
        main_nif,
        (
            "TomasSignMainMat",
            r"Materials\NEY\TomasSignMain.bgsm",
            r"textures\NEY\TomasSignMain_d.dds",
            OUT_TEX_DIR / "preview_TomasSignMain_d.png",
        ),
        board_dims=(64.0, 2.8, 62.0, 134.0),
        two_posts=True,
        post_z0=-28.0,
        post_z1=142.0,
    )

    cooler_nif = OUT_MESH_DIR / "TomasSignCooler.nif"
    build_and_export_sign(
        "TomasSignCooler:0",
        cooler_nif,
        (
            "TomasSignCoolerMat",
            r"Materials\NEY\TomasSignCooler.bgsm",
            r"textures\NEY\TomasSignCooler_d.dds",
            OUT_TEX_DIR / "preview_TomasSignCooler_d.png",
        ),
        board_dims=(37.0, 2.5, 42.0, 88.0),
        two_posts=False,
        post_z0=-24.0,
        post_z1=94.0,
    )

    mateo_nif = OUT_MESH_DIR / "MateoSignMain.nif"
    build_and_export_sign(
        "MateoSignMain:0",
        mateo_nif,
        (
            "MateoSignMainMat",
            r"Materials\NEY\MateoSignMain.bgsm",
            r"textures\NEY\MateoSignMain_d.dds",
            OUT_TEX_DIR / "preview_MateoSignMain_d.png",
        ),
        board_dims=(64.0, 2.8, 62.0, 134.0),
        two_posts=True,
        post_z0=-28.0,
        post_z1=142.0,
    )

    # Render de verificación re-importando los .NIF exportados (detecta al instante UV invertido o geometría rota)
    clear_scene()
    m1 = make_sign_material("RMain", r"Materials\NEY\TomasSignMain.bgsm", r"textures\NEY\TomasSignMain_d.dds", OUT_TEX_DIR / "preview_TomasSignMain_d.png")
    m2 = make_sign_material("RCool", r"Materials\NEY\TomasSignCooler.bgsm", r"textures\NEY\TomasSignCooler_d.dds", OUT_TEX_DIR / "preview_TomasSignCooler_d.png")

    for nif_p, x_pos, mat in ((main_nif, -58.0, m1), (cooler_nif, 62.0, m2)):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = None
        before = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(filepath=str(nif_p), import_cutpoints=False, import_tris=False)
        for o in set(bpy.data.objects) - before:
            if o.type == "MESH" and not o.name.startswith("bhk"):
                o.location.x += x_pos
                o.data.materials.clear()
                o.data.materials.append(mat)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 840
    scene.render.filepath = str(OUT_PREVIEW)

    # Iluminación neutra frontal + cálida de relleno
    world = bpy.data.worlds.new("SignWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.16, 0.19, 1.0)
        bg.inputs["Strength"].default_value = 0.9
    scene.world = world

    for lname, loc, energy in (
        ("KeyLight", (-40.0, -260.0, 175.0), 42000.0),
        ("FillLight", (110.0, -240.0, 130.0), 26000.0),
    ):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = energy
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        lo.location = loc
        scene.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new("PreviewCam")
    cam_d.lens = 45.0
    cam_o = bpy.data.objects.new("PreviewCam", cam_d)
    cam_o.location = Vector((-4.0, -295.0, 82.0))
    direction = Vector((-4.0, 0.0, 74.0)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    bpy.ops.render.render(write_still=True)
    print("[PREVIEW] Guardado:", OUT_PREVIEW)


def verify_static_nifs() -> None:
    for nif_p, tag in (
        (OUT_MESH_DIR / "TomasSignMain.nif", b"TomasSign"),
        (OUT_MESH_DIR / "TomasSignCooler.nif", b"TomasSign"),
        (OUT_MESH_DIR / "MateoSignMain.nif", b"MateoSign"),
    ):
        raw = nif_p.read_bytes()
        assert b"NiSkinInstance" not in raw and b"BSSkin" not in raw, f"{nif_p.name} no debe contener skinning!"
        assert b"BSLightingShaderProperty" in raw, f"{nif_p.name} carece de BSLightingShaderProperty"
        assert tag in raw, f"{nif_p.name} carece de referencia Materials\\NEY\\*.bgsm"
        print(f"[NIF OK] {nif_p.name}: {len(raw):,} B, estático puro sin skinning.")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    parser = argparse.ArgumentParser(description="Genera carteles 3D PBR para Navidad en el Yermo")
    parser.add_argument("--lang", choices=["es", "en"], default="es")
    args = parser.parse_args()

    generate_textures_and_materials(lang=args.lang)
    if args.lang == "en":
        return
    res = subprocess.run(
        [str(BLENDER_EXE), "-b", "--python-exit-code", "1", "--python", str(__file__), "--", "--blender-worker"],
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Blender worker devolvió código {res.returncode}")
    verify_static_nifs()


if __name__ == "__main__":
    main()
