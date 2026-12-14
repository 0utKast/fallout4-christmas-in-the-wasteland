# -*- coding: utf-8 -*-
"""
build_santa_iter3_outfit.py — Iteración 3 (Refinada AAA) del Laboratorio 3D (Blender 5.3 + Cycles OptiX)
Vestuario invernal completo de Santa Claus / Nicolás fiel a `assets/santa_3d_lab/santa_concept_sheet.png`:
  - Atlas y base tileable de borreguillo velloso denso (sin huecos ni aspecto poroso, paleta crema-avena cálida).
  - Abrigo de lana carmesí envejecida hasta medio muslo con solapa de cuello abatible en V y bolsillos con costura.
  - Cinturón ancho de cuero con costura superior/inferior, lengüeta perforada y hebilla biselada de latón antiguo brillante.
  - Pantalón burdeos oscuro, botas robustas en Z=0 con puntera/suela definidas y guantes invernales sellados dentro de los puños.
  - Gorro de lana caído a la izquierda (-X) con borde de borreguillo amplio que deja ver las arrugas de la frente sobre las cejas,
    pompón esponjoso y pelo plateado bajo nuca/sienes.
  - Desplegado UV limpio por costuras reales (`mark_seam` + `unwrap` + `pack_islands`) -> Bake 2K PBR en Cycles OptiX.
  - Rigging FO4 (`moutfit.nif` + `mayor_m.nif` sin huesos Cloth) + 4 paneles de auditoría completos (pies a cabeza).
"""

from __future__ import annotations

import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
MOD_ROOT = THIS_DIR.parent
ASSET_DIR = MOD_ROOT / "assets"
LAB_DIR = ASSET_DIR / "santa_3d_lab"
ITER2_DIR = LAB_DIR / "iter2"
ITER3_DIR = LAB_DIR / "iter3"
VANILLA_REF = ASSET_DIR / "santa_3d" / "vanilla_ref"
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
ARTIFACT_AUDIT = Path(
    r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\santa_iter3_audit.png"
)


def postprocess_shearling_textures() -> None:
    import numpy as np
    from PIL import Image, ImageFilter

    bg_n = np.array([128.0, 128.0, 255.0], dtype=np.float32)[None, None, :]

    # 1. Atlas de mechones Alpha (`SantaShearling_d/n/n_dx/s.png`)
    raw_d = Image.open(ITER3_DIR / "SantaShearling_d_raw.png").convert("RGBA")
    arr = np.array(raw_d, dtype=np.float32)
    alpha = arr[:, :, 3:4] / 255.0

    fill_rgb = np.array([220.0, 211.0, 194.0], dtype=np.float32)[None, None, :]
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    oat_v = np.clip((lum - 32.0) * 1.05 + 174.0, 152.0, 242.0)
    rgb_clean = np.stack(
        [
            np.clip(oat_v + 6.0, 0.0, 255.0),
            np.clip(oat_v + 1.0, 0.0, 255.0),
            np.clip(oat_v - 13.0, 0.0, 255.0),
        ],
        axis=2,
    )
    mix_a = np.clip((alpha - 0.08) * 2.5, 0.0, 1.0)
    rgb_clean = rgb_clean * mix_a + fill_rgb * (1.0 - mix_a)
    d_im = Image.fromarray(np.concatenate([np.clip(rgb_clean, 0, 255), arr[:, :, 3:4]], axis=2).astype(np.uint8), mode="RGBA")
    d_im.save(ITER3_DIR / "SantaShearling_d.png")

    raw_n = Image.open(ITER3_DIR / "SantaShearling_n_raw.png").convert("RGB")
    n_arr = np.array(raw_n, dtype=np.float32)
    n_mix = n_arr * np.clip(alpha * 1.4, 0.0, 1.0) + bg_n * (1.0 - np.clip(alpha * 1.4, 0.0, 1.0))
    Image.fromarray(np.clip(n_mix, 0, 255).astype(np.uint8), mode="RGB").save(ITER3_DIR / "SantaShearling_n.png")
    n_dx = n_mix.copy()
    n_dx[:, :, 1] = 255.0 - n_dx[:, :, 1]
    Image.fromarray(np.clip(n_dx, 0, 255).astype(np.uint8), mode="RGB").save(ITER3_DIR / "SantaShearling_n_dx.png")

    a1 = alpha[:, :, 0]
    lum_n = lum / 255.0
    spec = np.clip((18.0 + 22.0 * lum_n) * np.clip(a1 * 1.2, 0.0, 1.0), 8.0, 48.0)
    smooth = np.clip((24.0 + 30.0 * lum_n) * np.clip(a1 * 1.2, 0.0, 1.0), 12.0, 68.0)
    s_arr = np.stack([spec, smooth, np.zeros_like(spec), np.full_like(spec, 255.0)], axis=2).astype(np.uint8)
    Image.fromarray(s_arr, mode="RGBA").resize((512, 512), Image.Resampling.LANCZOS).save(ITER3_DIR / "SantaShearling_s.png")

    # 2. Textura Base Tileable densa de vellón (SIN poros oscuros: fondo cálido claro #C8BCA6 + suave contraste velloso)
    base_d = Image.open(ITER3_DIR / "SantaShearlingBase_d_raw.png").convert("RGBA")
    bd_arr = np.array(base_d, dtype=np.float32)
    bd_a = bd_arr[:, :, 3:4] / 255.0
    bd_lum = 0.299 * bd_arr[:, :, 0] + 0.587 * bd_arr[:, :, 1] + 0.114 * bd_arr[:, :, 2]
    bd_oat = np.clip((bd_lum - 30.0) * 0.90 + 178.0, 162.0, 238.0)
    bd_rgb = np.stack(
        [np.clip(bd_oat + 7.0, 0, 255), np.clip(bd_oat + 1.0, 0, 255), np.clip(bd_oat - 13.0, 0, 255)],
        axis=2,
    )
    deep_wool = np.array([196.0, 185.0, 165.0], dtype=np.float32)[None, None, :]
    bd_final = bd_rgb * np.clip(bd_a * 1.25, 0.0, 1.0) + deep_wool * (1.0 - np.clip(bd_a * 1.25, 0.0, 1.0))
    # Suavizar mínimamente el base map para quitar puntitos de AO microscópicos
    bd_im = Image.fromarray(np.clip(bd_final, 0, 255).astype(np.uint8), mode="RGB").filter(ImageFilter.GaussianBlur(0.5))
    bd_im.save(ITER3_DIR / "SantaShearlingBase_d.png")

    bn_arr = np.array(Image.open(ITER3_DIR / "SantaShearlingBase_n_raw.png").convert("RGB"), dtype=np.float32)
    bn_mix = bn_arr * np.clip(bd_a * 1.2, 0.0, 1.0) + bg_n * (1.0 - np.clip(bd_a * 1.2, 0.0, 1.0))
    # Mezclar suavemente hacia normal suave (65%) para textura táctil mullida sin ruido poroso
    bn_soft = bn_mix * 0.65 + bg_n * 0.35
    Image.fromarray(np.clip(bn_soft, 0, 255).astype(np.uint8), mode="RGB").save(ITER3_DIR / "SantaShearlingBase_n.png")
    bn_dx = bn_soft.copy()
    bn_dx[:, :, 1] = 255.0 - bn_dx[:, :, 1]
    Image.fromarray(np.clip(bn_dx, 0, 255).astype(np.uint8), mode="RGB").save(ITER3_DIR / "SantaShearlingBase_n_dx.png")

    bs_lum = bd_lum / 255.0
    b_spec = np.clip(16.0 + 18.0 * bs_lum, 10.0, 44.0)
    b_smooth = np.clip(22.0 + 26.0 * bs_lum, 14.0, 62.0)
    bs_arr = np.stack([b_spec, b_smooth, np.zeros_like(b_spec)], axis=2).astype(np.uint8)
    Image.fromarray(bs_arr, mode="RGB").resize((512, 512), Image.Resampling.LANCZOS).save(ITER3_DIR / "SantaShearlingBase_s.png")
    print("[Iter3 Shearling] Postprocesado suave velloso completado.")


def postprocess_outfit_maps() -> None:
    import numpy as np
    from PIL import Image

    n_im = Image.open(ITER3_DIR / "SantaOutfit_n.png").convert("RGB")
    n_arr = np.array(n_im, dtype=np.uint8)
    n_dx = n_arr.copy()
    n_dx[:, :, 1] = 255 - n_dx[:, :, 1]
    Image.fromarray(n_dx, mode="RGB").save(ITER3_DIR / "SantaOutfit_n_dx.png")

    rough = np.array(Image.open(ITER3_DIR / "SantaOutfit_rough_raw.png").convert("L"), dtype=np.float32) / 255.0
    metal = np.array(Image.open(ITER3_DIR / "SantaOutfit_metal_raw.png").convert("L"), dtype=np.float32) / 255.0
    smooth = np.clip((1.0 - rough) * 255.0, 12.0, 228.0)
    spec = np.clip(30.0 + (1.0 - rough) * 78.0 + metal * 98.0, 18.0, 218.0)
    s_arr = np.stack([spec, smooth, np.zeros_like(spec)], axis=2).astype(np.uint8)
    Image.fromarray(s_arr, mode="RGB").resize((1024, 1024), Image.Resampling.LANCZOS).save(ITER3_DIR / "SantaOutfit_s.png")
    print("[Iter3 Bake] Mapas SantaOutfit_n_dx.png y SantaOutfit_s.png generados.")


def compose_audit_sheet() -> None:
    from PIL import Image, ImageDraw

    panels = [
        ("1. CUERPO COMPLETO - FRONTAL (Pies a cabeza, solapas V, hebilla y borreguillo)", ITER3_DIR / "panel_front.png"),
        ("2. CUERPO COMPLETO - PERFIL LATERAL (Caida del gorro, silueta y botas en suelo)", ITER3_DIR / "panel_profile.png"),
        ("3. RETRATO 3/4 HEROE (Cejas libres, gorro mullido, solapa abierta y barba)", ITER3_DIR / "panel_portrait_34.png"),
        ("4. PRUEBA DE POSE SENTADA (Caderas -82 deg / Rodillas +82 deg / Cinturon rigido)", ITER3_DIR / "panel_seated.png"),
    ]
    W, H = 2400, 1400
    canvas = Image.new("RGB", (W, H), (55, 58, 64))
    draw = ImageDraw.Draw(canvas)
    slots = [(0, 0), (1200, 0), (0, 700), (1200, 700)]
    for (title, path), (sx, sy) in zip(panels, slots):
        im = Image.open(path).convert("RGB").resize((1200, 700), Image.Resampling.LANCZOS)
        canvas.paste(im, (sx, sy))
        draw.rectangle([sx + 16, sy + 14, sx + 980, sy + 48], fill=(22, 26, 32))
        draw.text((sx + 28, sy + 24), title, fill=(242, 236, 224))
    draw.line([(1200, 0), (1200, H)], fill=(28, 30, 34), width=4)
    draw.line([(0, 700), (W, 700)], fill=(28, 30, 34), width=4)

    out_lab = ITER3_DIR / "santa_iter3_audit.png"
    canvas.save(out_lab)
    shutil.copy2(out_lab, ARTIFACT_AUDIT)
    print(f"[Audit Iter3] Lámina guardada en {out_lab} y {ARTIFACT_AUDIT}")


def run_blender_worker() -> None:
    import bmesh
    import bpy
    from mathutils import Euler, Matrix, Quaternion, Vector
    from mathutils.kdtree import KDTree

    phase = "build"
    for arg in sys.argv:
        if arg.startswith("--phase="):
            phase = arg.split("=", 1)[1]

    def clear_scene() -> None:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for c in list(bpy.data.curves):
            bpy.data.curves.remove(c)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)

    def setup_cycles_optix(samples: int = 48, transparent_bounces: int = 24) -> None:
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use = (dev.type == "OPTIX")
        scene.cycles.device = "GPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.transparent_max_bounces = transparent_bounces
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0

    # ==========================================================================
    # FASE 1: HORNEAR ATLAS Y BASE DE BORREGUILLO EN CYCLES OPTIX
    # ==========================================================================
    if phase == "shearling_atlas":
        clear_scene()
        setup_cycles_optix(samples=56, transparent_bounces=14)
        scene = bpy.context.scene
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 1024
        scene.render.film_transparent = True

        cam_d = bpy.data.cameras.new("FurAtlasCam")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 2.0
        cam_o = bpy.data.objects.new("FurAtlasCam", cam_d)
        cam_o.location = (0.0, 0.0, 3.0)
        cam_o.rotation_euler = (0.0, 0.0, 0.0)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o

        world = bpy.data.worlds.new("FurWorld")
        world.use_nodes = True
        bg = world.node_tree.nodes["Background"]
        bg.inputs["Color"].default_value = (0.38, 0.36, 0.33, 1.0)
        bg.inputs["Strength"].default_value = 0.95
        scene.world = world

        for lname, loc, rot_d, eng in (
            ("FurKey", (1.3, 1.4, 2.8), (28.0, 0.0, 140.0), 19.0),
            ("FurFill", (-1.4, -0.9, 2.3), (32.0, 0.0, -45.0), 11.0),
        ):
            ld = bpy.data.lights.new(lname, type="AREA")
            ld.energy = eng
            ld.size = 2.6
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot_d)
            scene.collection.objects.link(lo)

        mat_wool = bpy.data.materials.new("Shearling_Strand_Mat")
        mat_wool.use_nodes = True
        nt = mat_wool.node_tree
        nodes, links = nt.nodes, nt.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.85
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = 0.72
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        attr_t = nodes.new("ShaderNodeAttribute")
        attr_t.attribute_name = "WoolCol"
        ao = nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 0.06
        links.new(attr_t.outputs["Color"], ao.inputs["Color"])
        ramp_ao = nodes.new("ShaderNodeValToRGB")
        ramp_ao.color_ramp.elements[0].position = 0.25
        ramp_ao.color_ramp.elements[0].color = (0.76, 0.72, 0.66, 1.0)
        ramp_ao.color_ramp.elements[1].position = 0.88
        ramp_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])
        mul = nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 0.42
        links.new(attr_t.outputs["Color"], mul.inputs["A"])
        links.new(ramp_ao.outputs["Color"], mul.inputs["B"])
        links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

        def build_wool_mesh(name: str, strand_pts_list) -> bpy.types.Object:
            me = bpy.data.meshes.new(name + "_Mesh")
            obj = bpy.data.objects.new(name, me)
            scene.collection.objects.link(obj)
            bm = bmesh.new()
            vcols = []
            for pts, r0, r1, c0, c1 in strand_pts_list:
                n_pts = len(pts)
                rings = []
                for k, p in enumerate(pts):
                    t = k / max(1, n_pts - 1)
                    rad = r0 * math.sin(min(1.0, t * 4.0) * math.pi * 0.5) * (1.0 - 0.72 * (t ** 1.4)) + r1 * t
                    rad = max(0.0005, rad)
                    tang = (pts[min(k + 1, n_pts - 1)] - pts[max(k - 1, 0)]).normalized()
                    side_x = tang.cross(Vector((0.0, 0.0, 1.0)))
                    if side_x.length < 1e-4:
                        side_x = Vector((1.0, 0.0, 0.0))
                    side_x.normalize()
                    side_z = side_x.cross(tang).normalized()
                    col = (c0[0] * (1 - t) + c1[0] * t, c0[1] * (1 - t) + c1[1] * t, c0[2] * (1 - t) + c1[2] * t, 1.0)
                    ring = []
                    for s_i in range(4):
                        ang = 0.5 * math.pi * s_i
                        vp = p + side_x * (math.cos(ang) * rad) + side_z * (math.sin(ang) * rad * 0.85)
                        ring.append(bm.verts.new(vp))
                        vcols.append(col)
                    rings.append(ring)
                for k in range(n_pts - 1):
                    for s_i in range(4):
                        ns = (s_i + 1) % 4
                        bm.faces.new((rings[k][s_i], rings[k][ns], rings[k + 1][ns], rings[k + 1][s_i]))
            bm.to_mesh(me)
            bm.free()
            col_attr = me.color_attributes.new(name="WoolCol", type="FLOAT_COLOR", domain="POINT")
            for idx_c, cc in enumerate(vcols):
                col_attr.data[idx_c].color = cc
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(mat_wool)
            return obj

        # 6 mechones cortos esponjosos densos (rizos tupidos)
        rng = random.Random(30302)
        tuft_strands = []
        col_w = 2.0 / 6.0
        for ci in range(6):
            xc = -1.0 + (ci + 0.5) * col_w
            for s_i in range(380):
                base_y = rng.uniform(-0.85, 0.48)
                span_y = rng.uniform(0.30, 0.54)
                x0 = xc + rng.gauss(0.0, 0.048)
                x0 = max(xc - col_w * 0.42, min(xc + col_w * 0.42, x0))
                curl_amp = rng.uniform(0.024, 0.064) * (1 if s_i % 2 == 0 else -1)
                curl_freq = rng.uniform(1.6, 3.0)
                ph = rng.uniform(0.0, 6.28)
                z0 = rng.uniform(-0.04, 0.06)
                pts = []
                for step in range(9):
                    t = step / 8.0
                    py = min(0.95, base_y + span_y * t)
                    px = x0 + curl_amp * math.sin(t * math.pi * curl_freq + ph) + 0.020 * t * math.cos(ph)
                    px = max(xc - col_w * 0.45, min(xc + col_w * 0.45, px))
                    pz = z0 + 0.032 * math.sin(t * math.pi)
                    pts.append(Vector((px, py, pz)))
                shade = rng.uniform(0.88, 1.0)
                c0 = (0.78 * shade, 0.74 * shade, 0.66 * shade)
                c1 = (0.94 * shade, 0.91 * shade, 0.85 * shade)
                tuft_strands.append((pts, 0.0074, 0.0022, c0, c1))

        tuft_obj = build_wool_mesh("ShearlingTufts", tuft_strands)
        scene.render.filepath = str(ITER3_DIR / "SantaShearling_d_raw.png")
        bpy.ops.render.render(write_still=True)

        mat_n = bpy.data.materials.new("AtlasNormalMat")
        mat_n.use_nodes = True
        ntn = mat_n.node_tree
        ntn.nodes.clear()
        on = ntn.nodes.new("ShaderNodeOutputMaterial")
        em = ntn.nodes.new("ShaderNodeEmission")
        geom = ntn.nodes.new("ShaderNodeNewGeometry")
        sep = ntn.nodes.new("ShaderNodeSeparateXYZ")
        comb = ntn.nodes.new("ShaderNodeCombineXYZ")
        ntn.links.new(geom.outputs["Normal"], sep.inputs["Vector"])
        for ax in ("X", "Y", "Z"):
            mp = ntn.nodes.new("ShaderNodeMath")
            mp.operation = "MULTIPLY_ADD"
            mp.inputs[1].default_value = 0.5
            mp.inputs[2].default_value = 0.5
            ntn.links.new(sep.outputs[ax], mp.inputs[0])
            ntn.links.new(mp.outputs["Value"], comb.inputs[ax])
        ntn.links.new(comb.outputs["Vector"], em.inputs["Color"])
        ntn.links.new(em.outputs["Emission"], on.inputs["Surface"])

        tuft_obj.data.materials[0] = mat_n
        scene.render.filepath = str(ITER3_DIR / "SantaShearling_n_raw.png")
        bpy.ops.render.render(write_still=True)

        # Base tileable súper densa (2.800 rizos gruesos para cero porosidad)
        bpy.data.objects.remove(tuft_obj, do_unlink=True)
        base_strands = []
        rng2 = random.Random(40403)
        for _ in range(2800):
            cx = rng2.uniform(-1.0, 1.0)
            cy = rng2.uniform(-1.0, 1.0)
            ang = rng2.uniform(0.0, 6.283)
            rad_c = rng2.uniform(0.042, 0.11)
            arc = rng2.uniform(2.8, 5.2) * (1 if rng2.random() > 0.5 else -1)
            z0 = rng2.uniform(-0.03, 0.05)
            offsets = [(0.0, 0.0)]
            if cx > 0.70:
                offsets.append((-2.0, 0.0))
            elif cx < -0.70:
                offsets.append((2.0, 0.0))
            if cy > 0.70:
                offsets.append((0.0, -2.0))
            elif cy < -0.70:
                offsets.append((0.0, 2.0))
            shade = rng2.uniform(0.86, 1.0)
            c0 = (0.76 * shade, 0.72 * shade, 0.64 * shade)
            c1 = (0.94 * shade, 0.91 * shade, 0.84 * shade)
            pts_rel = []
            for k in range(9):
                t = k / 8.0
                a = ang + arc * t
                rr = rad_c * (0.65 + 0.50 * t)
                pts_rel.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z0 + 0.035 * math.sin(t * math.pi))))
            for ox, oy in offsets:
                pts_abs = [Vector((cx + ox + p.x, cy + oy + p.y, p.z)) for p in pts_rel]
                base_strands.append((pts_abs, 0.0115, 0.0055, c0, c1))

        base_obj = build_wool_mesh("ShearlingBase", base_strands)
        scene.render.filepath = str(ITER3_DIR / "SantaShearlingBase_d_raw.png")
        bpy.ops.render.render(write_still=True)
        base_obj.data.materials[0] = mat_n
        scene.render.filepath = str(ITER3_DIR / "SantaShearlingBase_n_raw.png")
        bpy.ops.render.render(write_still=True)
        print("[Blender Shearling] Renders de borreguillo completados.")
        return

    # ==========================================================================
    # FASE 2: CONSTRUCCIÓN COMPLETA, DESPLEGADO UV POR COSTURAS, BAKE 2K Y AUDIT
    # ==========================================================================
    if phase != "build":
        return

    bpy.ops.wm.open_mainfile(filepath=str(ITER2_DIR / "santa_master_iter2.blend"))
    setup_cycles_optix(samples=48, transparent_bounces=24)
    scene = bpy.context.scene

    for rem_name in ("MCoat:0", "BaseMaleBodyFitted:0", "MCoat:0.001", "BaseMaleBodyFitted:0.001"):
        o_rem = bpy.data.objects.get(rem_name)
        if o_rem:
            bpy.data.objects.remove(o_rem, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type == "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.import_scene.pynifly(filepath=str(VANILLA_REF / "moutfit.nif"), import_cutpoints=False, import_tris=False)
    moutfit_arma = None
    moutfit_cloth0 = None
    for o in list(bpy.data.objects):
        if o.type == "ARMATURE" and "Moutfit" in o.name:
            moutfit_arma = o
        elif o.name == "Moutfit_Cloth:0":
            moutfit_cloth0 = o
        elif o.name.startswith("Moutfit_Cloth") or o.name.startswith("BaseMaleBodyOutfit"):
            bpy.data.objects.remove(o, do_unlink=True)
    assert moutfit_arma is not None and moutfit_cloth0 is not None
    moutfit_arma.name = "SantaArmature_FO4"

    bpy.ops.import_scene.pynifly(filepath=str(VANILLA_REF / "mayor_m.nif"), import_cutpoints=False, import_tris=False)
    weight_src_mayor = None
    for o in list(bpy.data.objects):
        if o.type == "ARMATURE" and o != moutfit_arma:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("SuitM"):
            weight_src_mayor = o
        elif o.name.startswith("BaseMaleBodyFitted"):
            bpy.data.objects.remove(o, do_unlink=True)
    assert weight_src_mayor is not None
    weight_src_mayor.name = "WeightSource_Mayor"

    def bone_pos(bname: str) -> Vector:
        return moutfit_arma.matrix_world @ moutfit_arma.data.bones[bname].head_local

    L_SHLD, L_ELBW, L_FA2, L_WRST = bone_pos("Arm_UpperArm.L"), bone_pos("Arm_ForeArm1.L"), bone_pos("Arm_ForeArm2.L"), bone_pos("Arm_Hand.L")
    R_SHLD, R_ELBW, R_FA2, R_WRST = bone_pos("Arm_UpperArm.R"), bone_pos("Arm_ForeArm1.R"), bone_pos("Arm_ForeArm2.R"), bone_pos("Arm_Hand.R")
    L_HIP, L_KNEE, L_ANK, L_TOE = bone_pos("Leg_Thigh.L"), bone_pos("Leg_Calf.L"), bone_pos("Leg_Foot.L"), bone_pos("Leg_Toe1.L")
    R_HIP, R_KNEE, R_ANK, R_TOE = bone_pos("Leg_Thigh.R"), bone_pos("Leg_Calf.R"), bone_pos("Leg_Foot.R"), bone_pos("Leg_Toe1.R")

    head_ref = bpy.data.objects["MaleHeadHuman"]
    h_world_verts = [head_ref.matrix_world @ v.co for v in head_ref.data.vertices]
    kd_head = KDTree(len(h_world_verts))
    for i_h, hv in enumerate(h_world_verts):
        kd_head.insert(hv, i_h)
    kd_head.balance()

    def smooth01(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def make_loft_mesh(
        name: str,
        rings_pts: list[list[Vector]],
        closed_u: bool = True,
        cap_ends: bool = False,
        seam_cols: tuple[int, ...] = (0,),
    ) -> bpy.types.Object:
        me = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        bm = bmesh.new()
        bm_rings = [[bm.verts.new(p) for p in r] for r in rings_pts]
        n_r = len(bm_rings)
        n_s = len(bm_rings[0])
        for i in range(n_r - 1):
            lim = n_s if closed_u else (n_s - 1)
            for j in range(lim):
                nj = (j + 1) % n_s
                bm.faces.new((bm_rings[i][j], bm_rings[i][nj], bm_rings[i + 1][nj], bm_rings[i + 1][j]))
        # Marcar costuras limpias a lo largo de columnas específicas para UV Unwrap sin fragmentar
        bm.edges.ensure_lookup_table()
        seam_pairs = set()
        for col_idx in seam_cols:
            c = col_idx % n_s
            for i in range(n_r - 1):
                seam_pairs.add((bm_rings[i][c], bm_rings[i + 1][c]))
                seam_pairs.add((bm_rings[i + 1][c], bm_rings[i][c]))
        if cap_ends and closed_u:
            bm.faces.new(list(reversed(bm_rings[0])))
            bm.faces.new(list(bm_rings[-1]))
            for j in range(n_s):
                nj = (j + 1) % n_s
                seam_pairs.add((bm_rings[0][j], bm_rings[0][nj]))
                seam_pairs.add((bm_rings[-1][j], bm_rings[-1][nj]))
        for e in bm.edges:
            if (e.verts[0], e.verts[1]) in seam_pairs or (e.verts[1], e.verts[0]) in seam_pairs:
                e.seam = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        return obj

    def eval_polyline(pts: list[Vector], t: float) -> tuple[Vector, Vector]:
        t = max(0.0, min(1.0, t))
        segs = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
        lens = [s.length for s in segs]
        tot = sum(lens) or 1.0
        target = t * tot
        acc = 0.0
        for i, L in enumerate(lens):
            if acc + L >= target or i == len(lens) - 1:
                lt = (target - acc) / max(1e-5, L)
                return pts[i] + segs[i] * lt, segs[i].normalized()
            acc += L
        return pts[-1], (pts[-1] - pts[-2]).normalized()

    def build_tube_along_path(
        name: str,
        path_pts: list[Vector],
        radii_func,
        n_rings: int = 24,
        n_sides: int = 24,
        cap_ends: bool = False,
        fold_amp: float = 0.0,
        seam_col: int = 0,
    ) -> bpy.types.Object:
        rings = []
        up_hint = Vector((0.0, 0.0, 1.0))
        for i in range(n_rings):
            t = i / max(1, n_rings - 1)
            c, tang = eval_polyline(path_pts, t)
            if abs(tang.dot(up_hint)) > 0.96:
                up_hint = Vector((0.0, 1.0, 0.0))
            u_ax = tang.cross(up_hint).normalized()
            v_ax = u_ax.cross(tang).normalized()
            rx, ry, y_off = radii_func(t)
            ring = []
            for j in range(n_sides):
                ang = (2.0 * math.pi * j) / n_sides
                fold = 0.0
                if fold_amp > 0.0:
                    fold = fold_amp * math.sin(t * math.pi * 7.0 + math.cos(ang) * 1.4) * math.sin(t * math.pi)
                px = (rx + fold) * math.cos(ang)
                py = (ry + fold) * math.sin(ang) + y_off
                ring.append(c + u_ax * px + v_ax * py)
            rings.append(ring)
        return make_loft_mesh(name, rings, closed_u=True, cap_ends=cap_ends, seam_cols=(seam_col,))

    def torso_contour(z: float, ang: float, extra: float = 0.0) -> Vector:
        t = (z - 52.0) / (113.0 - 52.0)
        if z >= 100.0:
            s_u = smooth01((z - 100.0) / 13.0)
            rx = 18.2 * (1.0 - s_u) + 8.2 * s_u
        elif z >= 77.0:
            s_u = smooth01((z - 77.0) / 23.0)
            rx = 16.5 * (1.0 - s_u) + 18.2 * s_u
        else:
            s_u = smooth01((z - 52.0) / 25.0)
            rx = 19.8 * (1.0 - s_u) + 16.5 * s_u

        cy_center = 1.6 * math.sin(smooth01(t) * math.pi * 0.92)
        if z >= 100.0:
            s_u = smooth01((z - 100.0) / 13.0)
            cy_center = cy_center * (1.0 - s_u) + (-2.2) * s_u
            ry_b = 11.2 * (1.0 - s_u) + 7.2 * s_u
            ry_f = 13.0 * (1.0 - s_u) + 7.4 * s_u
        elif z >= 77.0:
            ry_b = 11.2
            belly = math.exp(-((z - 86.5) / 11.5) ** 2)
            ry_f = 13.0 + 3.1 * belly
        else:
            ry_b = 11.4 + 1.2 * (1.0 - smooth01((z - 52.0) / 25.0))
            ry_f = 13.4 + 1.1 * (1.0 - smooth01((z - 52.0) / 25.0))

        belt_dip = math.exp(-((z - 77.1) / 3.4) ** 2)
        above_gather = math.exp(-((z - 82.0) / 2.6) ** 2)
        below_flare = math.exp(-((z - 71.2) / 3.5) ** 2)
        pinch = -1.75 * belt_dip + 0.58 * above_gather + 0.48 * below_flare

        sn = math.sin(ang)
        cs = math.cos(ang)
        ry = ry_f if sn >= 0.0 else ry_b
        ripple = 0.22 * math.sin(ang * 8.0 + z * 0.15) * (above_gather + below_flare)
        spine_dip = -0.55 * max(0.0, -sn) ** 3 * (1.0 - smooth01((z - 102.0) / 11.0))

        front_cone = max(0.0, sn) ** 5
        neck_cut = 0.0
        if z > 101.5:
            neck_cut = -1.4 * smooth01((z - 101.5) / 11.5) * front_cone

        r_cur_x = rx + pinch * 0.88 + extra + ripple
        r_cur_y = ry + pinch + extra + spine_dip + neck_cut + ripple
        px = r_cur_x * cs
        py = cy_center + r_cur_y * sn
        if z < 73.5:
            hem_f = (73.5 - z) / 21.5
            drape = 0.36 * hem_f * math.cos(ang * 7.0 + 0.4)
            px += drape * cs
            py += drape * sn
        return Vector((px, py, z))

    # ------------------------------------------------------------------
    # 1. ABRIGO (`SantaCoat_Wool`) + TÚNICA (`SantaUndertunic_Burgundy`) + MANGAS + BOLSILLOS (UV limpio pre-Solidify)
    # ------------------------------------------------------------------
    n_z_coat = 46
    n_a_coat = 64
    coat_rings = []
    for iz in range(n_z_coat):
        z_nom = 52.0 + (112.5 - 52.0) * (iz / (n_z_coat - 1))
        ring = []
        for ia in range(n_a_coat):
            ang = -math.pi + (2.0 * math.pi * ia) / n_a_coat
            # Escote frontal en V moderado (-6.0u) sobre hombros recogidos al cuello (cero hueco vacío)
            sn_front = max(0.0, math.sin(ang)) ** 3
            z_cur = z_nom - (6.0 * sn_front * smooth01((z_nom - 100.0) / 12.5))
            ring.append(torso_contour(z_cur, ang, extra=0.0))
        coat_rings.append(ring)
    coat_obj = make_loft_mesh("SantaCoat_Wool", coat_rings, closed_u=True, cap_ends=False, seam_cols=(16, 48))

    # Túnica interior ajustada (`Z = 99..113.6`) arropando cuello tras la barba sin sobresalir
    tunic_rings = []
    for iz in range(12):
        z = 99.0 + (113.6 - 99.0) * (iz / 11.0)
        t_u = iz / 11.0
        rx_t = 7.6 * (1.0 - 0.26 * t_u)
        ry_t = 6.4 * (1.0 - 0.19 * t_u)
        cy_t = -1.6 - 1.8 * t_u
        tunic_rings.append([Vector((rx_t * math.cos(a), cy_t + ry_t * math.sin(a), z)) for a in [-math.pi + 2 * math.pi * j / 36 for j in range(36)]])
    tunic_obj = make_loft_mesh("SantaUndertunic_Burgundy", tunic_rings, closed_u=True, cap_ends=True, seam_cols=(9,))

    def build_sleeve(side_sign: float, shld: Vector, elb: Vector, fa2: Vector, wrst: Vector) -> bpy.types.Object:
        p_root = Vector((side_sign * 11.5, shld.y + 0.5, shld.z - 0.8))
        p_mid_u = shld.lerp(elb, 0.55)
        # Extender sellado hasta `wrst` (`0.96`) para cerrar completamente la muñeca tras el guante
        p_w_stop = elb.lerp(wrst, 0.96)
        path = [p_root, shld, p_mid_u, elb, fa2, p_w_stop]

        def r_fn(t: float) -> tuple[float, float, float]:
            if t > 0.88:
                r = 4.4 * (1.0 - 0.32 * ((t - 0.88) / 0.12))
            else:
                r = 6.35 * (1.0 - 0.27 * smooth01(t)) + 0.32 * math.sin(t * math.pi * 2.0)
            return r, r * 0.96, 0.0

        return build_tube_along_path(
            f"Sleeve_{'L' if side_sign < 0 else 'R'}",
            path,
            r_fn,
            n_rings=24,
            n_sides=28,
            cap_ends=True,
            fold_amp=0.22,
            seam_col=21,
        )

    sleeve_l = build_sleeve(-1.0, L_SHLD, L_ELBW, L_FA2, L_WRST)
    sleeve_r = build_sleeve(1.0, R_SHLD, R_ELBW, R_FA2, R_WRST)

    def build_pocket(side_sign: float) -> bpy.types.Object:
        bm = bmesh.new()
        a0 = math.pi * 0.5 + side_sign * 0.36
        a1 = math.pi * 0.5 + side_sign * 0.86
        if a0 > a1:
            a0, a1 = a1, a0
        na, nz = 10, 10
        z0, z1 = 56.8, 69.5
        grid = []
        for iz in range(nz):
            z = z0 + (z1 - z0) * (iz / (nz - 1))
            row = [bm.verts.new(torso_contour(z, a0 + (a1 - a0) * (ia / (na - 1)), extra=0.72)) for ia in range(na)]
            grid.append(row)
        for iz in range(nz - 1):
            for ia in range(na - 1):
                bm.faces.new((grid[iz][ia], grid[iz][ia + 1], grid[iz + 1][ia + 1], grid[iz + 1][ia]))
        f_grid = []
        for iz in range(4):
            z = 66.8 + (70.2 - 66.8) * (iz / 3.0)
            row = [bm.verts.new(torso_contour(z, (a0 - 0.025) + (a1 - a0 + 0.05) * (ia / (na - 1)), extra=1.08 - 0.14 * (iz / 3.0))) for ia in range(na)]
            f_grid.append(row)
        for iz in range(3):
            for ia in range(na - 1):
                bm.faces.new((f_grid[iz][ia], f_grid[iz][ia + 1], f_grid[iz + 1][ia + 1], f_grid[iz + 1][ia]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("Pocket_Mesh")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"Pocket_{'L' if side_sign < 0 else 'R'}", me)
        scene.collection.objects.link(ob)
        sol = ob.modifiers.new("PockThick", "SOLIDIFY")
        sol.thickness = 0.45
        sol.offset = -1.0
        return ob

    pock_l = build_pocket(-1.0)
    pock_r = build_pocket(1.0)

    # Unwrap limpio ANTES de Solidify para evitar triángulos de borde sin costura
    for ob in (coat_obj, sleeve_l, sleeve_r):
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.015)
        bpy.ops.object.mode_set(mode="OBJECT")
    for ob in (pock_l, pock_r):
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(78.0), island_margin=0.015)
        bpy.ops.object.mode_set(mode="OBJECT")

    sol_coat = coat_obj.modifiers.new("CoatThick", "SOLIDIFY")
    sol_coat.thickness = 0.65
    sol_coat.offset = -1.0

    bpy.ops.object.select_all(action="DESELECT")
    for ob in (coat_obj, sleeve_l, sleeve_r, pock_l, pock_r):
        bpy.context.view_layer.objects.active = ob
        for m in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
    for ob in (coat_obj, sleeve_l, sleeve_r, pock_l, pock_r):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = coat_obj
    bpy.ops.object.join()
    for p in coat_obj.data.polygons:
        p.use_smooth = True

    # ------------------------------------------------------------------
    # 2. BOTONES (`SantaCoat_Buttons`)
    # ------------------------------------------------------------------
    btns_bm = bmesh.new()
    for bz in (97.2, 86.8):
        c_front = torso_contour(bz, math.pi * 0.5, extra=1.22)
        bmesh.ops.create_cone(
            btns_bm,
            cap_ends=True,
            cap_tris=False,
            segments=22,
            radius1=1.24,
            radius2=1.12,
            depth=0.55,
            matrix=Matrix.Translation(c_front) @ Matrix.Rotation(math.radians(-82.0), 4, "X"),
        )
    btns_me = bpy.data.meshes.new("SantaCoat_Buttons_Mesh")
    btns_bm.to_mesh(btns_me)
    btns_bm.free()
    btns_obj = bpy.data.objects.new("SantaCoat_Buttons", btns_me)
    scene.collection.objects.link(btns_obj)
    bev_b = btns_obj.modifiers.new("BtnBevel", "BEVEL")
    bev_b.width = 0.08
    bev_b.segments = 2
    bpy.context.view_layer.objects.active = btns_obj
    bpy.ops.object.modifier_apply(modifier="BtnBevel")
    for p in btns_obj.data.polygons:
        p.use_smooth = True

    # ------------------------------------------------------------------
    # 3. CINTURÓN (`SantaBelt_Leather` con costura y lengüeta) + HEBILLA (`SantaBelt_Buckle`)
    # ------------------------------------------------------------------
    belt_rings = []
    for iz in range(9):
        z = 73.4 + (80.8 - 73.4) * (iz / 8.0)
        edge_in = 0.65 if (iz == 0 or iz == 8) else (1.02 if (iz == 1 or iz == 7) else 1.12)
        belt_rings.append([torso_contour(z, -math.pi + (2.0 * math.pi * ia) / n_a_coat, extra=edge_in) for ia in range(n_a_coat)])
    belt_obj = make_loft_mesh("SantaBelt_Leather", belt_rings, closed_u=True, cap_ends=False, seam_cols=(16,))

    # 4 trabillas + lengüeta de cinturón saliendo por izquierda (-X) de la hebilla
    loop_bm = bmesh.new()
    for lang in (math.pi * 0.5 - 0.34, math.pi * 0.5 + 0.34, math.pi * 0.5 - 0.92, math.pi * 0.5 + 0.92):
        l_rings = []
        for iz in range(5):
            z = 73.0 + (81.2 - 73.0) * (iz / 4.0)
            l_rings.append([loop_bm.verts.new(torso_contour(z, lang + (-0.045 + 0.090 * (iu / 4.0)), extra=1.52 if 0 < iz < 4 else 0.72)) for iu in range(5)])
        for iz in range(4):
            for iu in range(4):
                loop_bm.faces.new((l_rings[iz][iu], l_rings[iz][iu + 1], l_rings[iz + 1][iu + 1], l_rings[iz + 1][iu]))
    # Lengüeta del cinturón (tira pasando por la hebilla hacia -X, `ang in [pi/2 - 0.32, pi/2 - 0.02]`)
    t_rings = []
    for iz in range(6):
        z = 74.1 + (80.1 - 74.1) * (iz / 5.0)
        t_rings.append([loop_bm.verts.new(torso_contour(z, (math.pi * 0.5 - 0.32) + 0.30 * (iu / 7.0), extra=1.35)) for iu in range(8)])
    for iz in range(5):
        for iu in range(7):
            loop_bm.faces.new((t_rings[iz][iu], t_rings[iz][iu + 1], t_rings[iz + 1][iu + 1], t_rings[iz + 1][iu]))

    bmesh.ops.recalc_face_normals(loop_bm, faces=loop_bm.faces)
    loop_me = bpy.data.meshes.new("BeltLoops_Mesh")
    loop_bm.to_mesh(loop_me)
    loop_bm.free()
    loop_obj = bpy.data.objects.new("BeltLoops", loop_me)
    scene.collection.objects.link(loop_obj)
    sol_l = loop_obj.modifiers.new("LoopThick", "SOLIDIFY")
    sol_l.thickness = 0.35
    sol_l.offset = -1.0
    bpy.context.view_layer.objects.active = loop_obj
    bpy.ops.object.modifier_apply(modifier="LoopThick")

    bpy.ops.object.select_all(action="DESELECT")
    belt_obj.select_set(True)
    loop_obj.select_set(True)
    bpy.context.view_layer.objects.active = belt_obj
    bpy.ops.object.join()
    for p in belt_obj.data.polygons:
        p.use_smooth = True

    c_bkl = torso_contour(77.1, math.pi * 0.5, extra=1.65)
    bkl_bm = bmesh.new()
    W_b, H_b, T_b, D_b = 4.0, 4.3, 1.20, 0.92
    bars = [
        ((0.0, 0.0, H_b - T_b * 0.5), (W_b * 2.0, D_b, T_b)),
        ((0.0, 0.0, -H_b + T_b * 0.5), (W_b * 2.0, D_b, T_b)),
        ((-W_b + T_b * 0.5, 0.0, 0.0), (T_b, D_b, H_b * 2.0)),
        ((W_b - T_b * 0.5, 0.0, 0.0), (T_b, D_b, H_b * 2.0)),
        ((0.2, 0.15, 0.0), (0.60, 0.65, H_b * 1.7)),
        ((-1.8, 0.45, 0.0), (3.6, 0.45, 0.62)),
    ]
    for (bx, by, bz), (sx, sy, sz) in bars:
        m_bar = Matrix.Translation(c_bkl + Vector((bx, by, bz))) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(bkl_bm, size=1.0, matrix=m_bar)
    bkl_me = bpy.data.meshes.new("SantaBelt_Buckle_Mesh")
    bkl_bm.to_mesh(bkl_me)
    bkl_bm.free()
    buckle_obj = bpy.data.objects.new("SantaBelt_Buckle", bkl_me)
    scene.collection.objects.link(buckle_obj)
    bev_k = buckle_obj.modifiers.new("BklBevel", "BEVEL")
    bev_k.width = 0.22
    bev_k.segments = 3
    bpy.context.view_layer.objects.active = buckle_obj
    bpy.ops.object.modifier_apply(modifier="BklBevel")
    for p in buckle_obj.data.polygons:
        p.use_smooth = True

    # ------------------------------------------------------------------
    # 4. PANTALÓN (`SantaTrousers_Wool`)
    # ------------------------------------------------------------------
    def build_trouser_leg(side_sign: float, hip: Vector, knee: Vector, ank: Vector) -> bpy.types.Object:
        path = [Vector((hip.x * 0.90, hip.y, hip.z + 2.5)), hip, hip.lerp(knee, 0.50), knee, knee.lerp(ank, 0.52)]
        return build_tube_along_path(
            f"Trouser_{'L' if side_sign < 0 else 'R'}",
            path,
            lambda t: (8.4 * (1.0 - 0.30 * smooth01(t)), 8.7 * (1.0 - 0.30 * smooth01(t)), 0.2),
            n_rings=24,
            n_sides=28,
            cap_ends=False,
            fold_amp=0.26,
            seam_col=14 if side_sign < 0 else 0,
        )

    tr_l = build_trouser_leg(-1.0, L_HIP, L_KNEE, L_ANK)
    tr_r = build_trouser_leg(1.0, R_HIP, R_KNEE, R_ANK)
    pelv_rings = [[torso_contour(61.5 + 10.0 * (iz / 7.0), -math.pi + 2 * math.pi * j / 28, extra=-2.2) for j in range(28)] for iz in range(8)]
    pelv_obj = make_loft_mesh("Trouser_Pelvis", pelv_rings, closed_u=True, cap_ends=False, seam_cols=(7,))
    bpy.ops.object.select_all(action="DESELECT")
    for ob in (tr_l, tr_r, pelv_obj):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = tr_l
    bpy.ops.object.join()
    tr_l.name = "SantaTrousers_Wool"

    # ------------------------------------------------------------------
    # 5. BOTAS (`SantaBoots_Leather`, caña vertical firme y puntera/suela apoyadas en Z = 0.0)
    # ------------------------------------------------------------------
    def build_boot(side_sign: float, knee: Vector, ank: Vector, toe: Vector) -> bpy.types.Object:
        cx_sh = knee.lerp(ank, 0.52).x
        cy_sh = -2.2
        cx_ft = ank.x * 0.48 + toe.x * 0.52
        specs = [
            (28.8, cx_sh, cy_sh, 6.4, 6.3, 6.3),
            (24.0, cx_sh, cy_sh - 0.2, 6.1, 6.0, 6.0),
            (18.0, cx_sh * 0.6 + cx_ft * 0.4, cy_sh - 0.5, 5.7, 5.8, 5.8),
            (12.5, cx_ft, -2.5, 5.5, 6.3, 5.6),
            (8.5,  cx_ft, -1.0, 5.6, 8.2, 5.8),
            (5.2,  cx_ft,  1.2, 5.9, 9.6, 7.6),
            (2.3,  cx_ft,  1.6, 6.1, 10.2, 8.2),
            (2.1,  cx_ft,  1.6, 6.5, 10.7, 8.6),
            (0.15, cx_ft,  1.6, 6.5, 10.7, 8.6),
            (0.0,  cx_ft,  1.6, 5.9, 9.9, 7.9),
        ]
        rings = []
        for idx_s, (z, cx, cy, rx, ryf, ryb) in enumerate(specs):
            ring = []
            for j in range(28):
                a = -math.pi + (2.0 * math.pi * j) / 28
                sn, cs = math.sin(a), math.cos(a)
                ry = ryf if sn >= 0 else ryb
                z_cur = z
                if idx_s >= 8 and -3.0 < (cy + ry * sn) < 0.6:
                    z_cur = max(z_cur, 0.55)
                ring.append(Vector((cx + rx * cs, cy + ry * sn, z_cur)))
            rings.append(ring)
        return make_loft_mesh(f"Boot_{'L' if side_sign < 0 else 'R'}", rings, closed_u=True, cap_ends=True, seam_cols=(21,))

    boot_l = build_boot(-1.0, L_KNEE, L_ANK, L_TOE)
    boot_r = build_boot(1.0, R_KNEE, R_ANK, R_TOE)
    bpy.ops.object.select_all(action="DESELECT")
    boot_l.select_set(True)
    boot_r.select_set(True)
    bpy.context.view_layer.objects.active = boot_l
    bpy.ops.object.join()
    boot_l.name = "SantaBoots_Leather"

    # ------------------------------------------------------------------
    # 6. GUANTES SELLADOS DENTRO DEL PUÑO (`SantaGloves_Leather`)
    # ------------------------------------------------------------------
    gloves_obj = moutfit_cloth0.copy()
    gloves_obj.data = moutfit_cloth0.data.copy()
    gloves_obj.name = "SantaGloves_Leather"
    scene.collection.objects.link(gloves_obj)
    mat_gl_w = gloves_obj.matrix_world.copy()
    gloves_obj.matrix_world = Matrix.Identity(4)
    for v in gloves_obj.data.vertices:
        v.co = mat_gl_w @ v.co

    hand_vg_ids = {vg.index for vg in gloves_obj.vertex_groups if ("Hand" in vg.name or "Finger" in vg.name)}
    bm_g = bmesh.new()
    bm_g.from_mesh(gloves_obj.data)
    bm_g.verts.ensure_lookup_table()
    verts_del = []
    for i_v, v in enumerate(gloves_obj.data.vertices):
        hw = sum(g.weight for g in v.groups if g.group in hand_vg_ids)
        near_l = (v.co - L_WRST).length < 13.5 and abs(v.co.x) > 33.8
        near_r = (v.co - R_WRST).length < 13.5 and abs(v.co.x) > 33.8
        if hw < 0.08 and not (near_l or near_r):
            verts_del.append(bm_g.verts[i_v])
    bmesh.ops.delete(bm_g, geom=verts_del, context="VERTS")
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    # Tirar suavemente de los bordes abiertos de muñeca hacia dentro del puño (L_FA2 / R_FA2) para sellar sin hueco
    for v in bm_g.verts:
        if v.is_boundary:
            target = L_FA2 if v.co.x < 0 else R_FA2
            v.co = v.co.lerp(target, 0.35)
        v.co += v.normal * 0.16
    # Marcar seams en aristas límite o en cara interna
    for e in bm_g.edges:
        if e.is_boundary:
            e.seam = True
    bm_g.to_mesh(gloves_obj.data)
    bm_g.free()
    for p in gloves_obj.data.polygons:
        p.use_smooth = True

    # ------------------------------------------------------------------
    # 7. BORREGUILLO SASTRE (`SantaFur_Base`) + TARJETAS PELUDAS (`SantaFur_Cards`)
    # ------------------------------------------------------------------
    fur_rng = random.Random(77332)
    fur_parts = []
    card_anchors: list[tuple[Vector, Vector, float, float, int]] = []

    def displace_wool_lumpy(rings: list[list[Vector]], amp: float = 0.28) -> list[list[Vector]]:
        out = []
        for ir, r in enumerate(rings):
            nr = []
            c = sum(r, Vector((0.0, 0.0, 0.0))) / max(1, len(r))
            for j, p in enumerate(r):
                d = p - c
                dn = d.normalized() if d.length > 1e-4 else Vector((0, 1, 0))
                bump = amp * (0.55 * math.sin(ir * 2.1 + j * 1.4) + 0.45 * math.cos(ir * 3.3 - j * 2.3))
                nr.append(p + dn * bump)
            out.append(nr)
        return out

    # 7A. Cuello chal mullido abrazando el cuello estrechado del abrigo sin huecos (`u=-1` solapa izq -> `u=0` nuca -> `u=+1` solapa der)
    lapel_rings = []
    n_lap = 42
    for k in range(n_lap):
        u = -1.0 + 2.0 * (k / (n_lap - 1))
        ang = -math.pi * 0.5 + u * (math.pi * 0.91)
        if abs(u) < 0.45:
            s_back = abs(u) / 0.45
            z_base = 113.8 - 2.2 * (s_back ** 2)
            ex_base = 0.0
            width_flap = 4.5 + 0.5 * (1.0 - s_back)
        else:
            s = (abs(u) - 0.45) / 0.55
            z_base = 111.6 - 9.0 * s
            ex_base = 0.0 + 0.35 * s
            width_flap = 4.5 - 1.1 * s

        p_in = torso_contour(z_base + 0.8, ang, extra=ex_base - 0.30)
        p_out = torso_contour(z_base - 1.7, ang - math.copysign(0.05, u) if abs(u) > 0.2 else ang, extra=ex_base + width_flap * 0.65)
        if abs(u) < 0.35:
            lift = 1.0 - abs(u) / 0.35
            p_in.z += 1.2 * lift
            p_out.z += 0.3 * lift

        n_surf = Vector((math.cos(ang), math.sin(ang), 0.45)).normalized()
        mid = p_in.lerp(p_out, 0.5)
        ring = []
        for j in range(14):
            a = 2.0 * math.pi * j / 14
            along = (p_out - p_in) * (0.5 * math.cos(a))
            thick = n_surf * (0.98 * math.sin(a))
            ring.append(mid + along + thick)
        lapel_rings.append(ring)
        card_anchors.append((p_out + n_surf * 0.08, (p_out - p_in).normalized() + Vector((0, 0, 0.15)), 1.65, 2.05, k % 6))
        if k % 2 == 0:
            card_anchors.append((mid + n_surf * 0.88, n_surf, 1.55, 1.85, (k + 3) % 6))

    lapel_rings = displace_wool_lumpy(lapel_rings, amp=0.16)
    fur_parts.append(make_loft_mesh("Fur_Collar", lapel_rings, closed_u=False, cap_ends=True))

    # 7B. Tapeta central continua desde Z=53 hasta Z=103.5 (conectando justo dentro del vértice de la V de las solapas)
    plack_rings = []
    for iz in range(30):
        tv = iz / 29.0
        z = 53.2 + (103.6 - 53.2) * tv
        under_belt = math.exp(-((z - 77.1) / 3.9) ** 2)
        top_taper = 1.0 - 0.35 * max(0.0, (z - 99.5) / 4.1)
        ex_max = 1.15 * top_taper * (1.0 - 0.78 * under_belt)
        row = []
        for ju in range(9):
            ang = math.pi * 0.5 + (-0.110 + 0.220 * (ju / 8.0))
            arch = math.sin((ju / 8.0) * math.pi)
            row.append(torso_contour(z, ang, extra=ex_max * (0.18 + 0.85 * arch)))
        plack_rings.append(row)
    fur_parts.append(make_loft_mesh("Fur_Placket", plack_rings, closed_u=False, cap_ends=False))
    for iz in range(24):
        z = 54.5 + (102.0 - 54.5) * (iz / 23.0)
        if 72.5 <= z <= 81.5:
            continue
        for s_edge in (-1.0, 1.0):
            ang = math.pi * 0.5 + s_edge * 0.110
            p = torso_contour(z, ang, extra=0.95)
            n = Vector((s_edge * 0.78, 0.62, 0.0)).normalized()
            card_anchors.append((p, n, 2.0, 3.2, (iz + (1 if s_edge > 0 else 4)) % 6))

    # 7C. Bajo del abrigo (`Z = 50.4..55.6`)
    hem_rings = []
    for iz in range(7):
        tv = iz / 6.0
        z = 50.3 + (55.7 - 50.3) * tv
        bulge = 1.35 * math.sin(tv * math.pi) + 0.55
        hem_rings.append([torso_contour(z, -math.pi + 2 * math.pi * j / 64, extra=bulge) for j in range(64)])
    hem_rings = displace_wool_lumpy(hem_rings, amp=0.30)
    fur_parts.append(make_loft_mesh("Fur_Hem", hem_rings, closed_u=True, cap_ends=True))
    for j in range(64):
        ang = -math.pi + 2 * math.pi * (j + 0.5) / 64
        p_out = torso_contour(53.0, ang, extra=1.75)
        n_out = Vector((math.cos(ang), math.sin(ang), -0.15)).normalized()
        card_anchors.append((p_out, n_out, 2.8, 4.4, j % 6))

    # 7D. Puños de borreguillo ajustados y cerrados alrededor de muñeca (`Arm_Hand` sin aro hueco negro)
    for side_s, fa2, wrst in ((-1.0, L_FA2, L_WRST), (1.0, R_FA2, R_WRST)):
        c_dir = (wrst - fa2).normalized()
        p0 = wrst - c_dir * 4.9
        p1 = wrst - c_dir * 0.2
        c_obj = build_tube_along_path(
            f"Fur_Cuff_{side_s}",
            [p0, p0.lerp(p1, 0.5), p1],
            lambda t: (4.75 + 0.65 * math.sin(t * math.pi), 4.65 + 0.65 * math.sin(t * math.pi), 0.0),
            n_rings=10,
            n_sides=24,
            cap_ends=True,
            fold_amp=0.24,
        )
        fur_parts.append(c_obj)
        mid_c = p0.lerp(p1, 0.5)
        u_ax = c_dir.cross(Vector((0.0, 0.0, 1.0))).normalized()
        v_ax = u_ax.cross(c_dir).normalized()
        for j in range(18):
            a = 2.0 * math.pi * j / 18
            n_out = (u_ax * math.cos(a) + v_ax * math.sin(a)).normalized()
            card_anchors.append((mid_c + n_out * 5.15, n_out, 1.9, 2.8, j % 6))

    # 7E. Bocas de borreguillo en botas (`Z = 25.5..31.5`)
    for side_s, knee, ank in ((-1.0, L_KNEE, L_ANK), (1.0, R_KNEE, R_ANK)):
        bc_x, bc_y = knee.lerp(ank, 0.30).x, knee.lerp(ank, 0.30).y
        bc_obj = build_tube_along_path(
            f"Fur_BootCuff_{side_s}",
            [Vector((bc_x, bc_y, 25.4)), Vector((bc_x, bc_y, 28.5)), Vector((bc_x, bc_y, 31.6))],
            lambda t: (6.75 + 0.72 * math.sin(t * math.pi), 6.75 + 0.72 * math.sin(t * math.pi), 0.0),
            n_rings=10,
            n_sides=24,
            cap_ends=True,
            fold_amp=0.28,
        )
        fur_parts.append(bc_obj)
        for j in range(20):
            a = 2.0 * math.pi * j / 20
            n_out = Vector((math.cos(a), math.sin(a), 0.12)).normalized()
            card_anchors.append((Vector((bc_x + 7.0 * math.cos(a), bc_y + 7.0 * math.sin(a), 28.5)), n_out, 2.4, 3.8, j % 6))

    bpy.ops.object.select_all(action="DESELECT")
    for ob in fur_parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = fur_parts[0]
    bpy.ops.object.join()
    fur_base_obj = fur_parts[0]
    fur_base_obj.name = "SantaFur_Base"
    for p in fur_base_obj.data.polygons:
        p.use_smooth = True

    def build_fur_cards_mesh(name: str, anchors: list[tuple[Vector, Vector, float, float, int]]) -> bpy.types.Object:
        me = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for pos, n_out, w, L, col_i in anchors:
            u0 = col_i / 6.0 + 0.014
            u1 = (col_i + 1) / 6.0 - 0.014
            tang = n_out.cross(Vector((0.0, 0.0, 1.0)))
            if tang.length < 1e-4:
                tang = n_out.cross(Vector((1.0, 0.0, 0.0)))
            tang.normalize()
            up_d = tang.cross(n_out).normalized()
            ang_rot = fur_rng.uniform(-0.70, 0.70)
            d_len = (up_d * math.cos(ang_rot) + tang * math.sin(ang_rot)).normalized()
            d_wid = n_out.cross(d_len).normalized()
            grid = []
            for iv in range(4):
                tv = iv / 3.0
                arch_n = n_out * (0.42 * math.sin(tv * math.pi))
                p_c = pos + d_len * ((tv - 0.45) * L) + arch_n
                row = []
                for iu in range(3):
                    tu = iu / 2.0
                    arch_w = -n_out * (0.20 * ((tu - 0.5) * 2.0) ** 2)
                    row.append(bm.verts.new(p_c + d_wid * ((tu - 0.5) * w) + arch_w))
                grid.append(row)
            for iv in range(3):
                for iu in range(2):
                    f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
                    us = [u0 + (u1 - u0) * (iu / 2.0), u0 + (u1 - u0) * ((iu + 1) / 2.0)]
                    vs = [iv / 3.0, (iv + 1) / 3.0]
                    for loop, uv in zip(f.loops, [(us[0], vs[0]), (us[1], vs[0]), (us[1], vs[1]), (us[0], vs[1])]):
                        loop[uv_layer].uv = uv
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        return obj

    fur_cards_obj = build_fur_cards_mesh("SantaFur_Cards", card_anchors)

    # ------------------------------------------------------------------
    # 8. GORRO CAÍDO CON PUÑO MULLIDO SOBRE LA FRENTE (`SantaHat_*`) + PELO NUCA
    # ------------------------------------------------------------------
    hat_cuff_path = []
    hat_card_anchors = []
    for k in range(33):
        ang = -math.pi + 2.0 * math.pi * (k / 32.0)
        sn, cs = math.sin(ang), math.cos(ang)
        # Borde frontal a Z = 126.4 (muestra frente y arrugas libres por encima de las cejas en Z=124.9)
        z_rim = 124.2 + 2.25 * max(0.0, sn) - 1.85 * max(0.0, -sn)
        probe = Vector((6.2 * cs, 0.2 + 7.2 * sn, z_rim))
        co_h, _, _ = kd_head.find(probe)
        rad_v = co_h - Vector((0.0, 0.0, co_h.z))
        rad_v.z = 0.0
        if rad_v.length < 1e-3:
            rad_v = Vector((cs, sn, 0.0))
        rad_v.normalize()
        p_cuff = Vector((co_h.x, co_h.y, z_rim)) + rad_v * 1.48
        if p_cuff.xy.length < 6.55:
            p_cuff = Vector((p_cuff.x, p_cuff.y, 0.0)).normalized() * 6.55 + Vector((0.0, 0.0, p_cuff.z))
        hat_cuff_path.append(p_cuff)
        n_out = Vector((rad_v.x, rad_v.y, 0.14)).normalized()
        hat_card_anchors.append((p_cuff + n_out * 1.35 + Vector((0, 0, 0.6)), n_out, 2.3, 3.2, k % 6))

    # Construir puño ancho doblado del gorro (`altura ~3.4u, espesor ~1.3u`) en vez de tubo redondo fino
    cuff_rings = []
    for k in range(36):
        p_c, _ = eval_polyline(hat_cuff_path, k / 35.0)
        n_rad = Vector((p_c.x, p_c.y, 0.0)).normalized()
        c_mid = p_c + Vector((0.0, 0.0, 1.3))
        ring = []
        for j in range(12):
            a = 2.0 * math.pi * j / 12
            ring.append(c_mid + n_rad * (1.28 * math.cos(a)) + Vector((0.0, 0.0, 1.82 * math.sin(a))))
        cuff_rings.append(ring)
    cuff_rings = displace_wool_lumpy(cuff_rings, amp=0.18)
    hat_cuff_obj = make_loft_mesh("Hat_CuffBase", cuff_rings, closed_u=True, cap_ends=True)

    pom_center = Vector((-9.8, -2.0, 124.2))
    hat_rings = []
    n_hat_z = 22
    n_hat_u = 32
    spine_pts = [
        Vector((0.0, 0.2, 127.4)),
        Vector((-0.5, 0.0, 130.8)),
        Vector((-2.4, -0.4, 134.0)),
        Vector((-5.4, -1.0, 135.0)),
        Vector((-8.0, -1.5, 133.0)),
        Vector((-9.4, -1.9, 129.0)),
        pom_center,
    ]
    for iz in range(n_hat_z):
        t = iz / (n_hat_z - 1)
        c, tang = eval_polyline(spine_pts, t)
        u_ax = tang.cross(Vector((0.0, 1.0, 0.0)))
        if u_ax.length < 1e-4:
            u_ax = Vector((1.0, 0.0, 0.0))
        u_ax.normalize()
        v_ax = u_ax.cross(tang).normalized()
        rad_u = 6.90 * (1.0 - 0.85 * (t ** 1.35))
        rad_v = 7.40 * (1.0 - 0.85 * (t ** 1.35))
        ring = []
        for ju in range(n_hat_u):
            a = -math.pi + (2.0 * math.pi * ju) / n_hat_u
            if t < 0.16:
                p_rim = hat_cuff_path[int((ju / n_hat_u) * (len(hat_cuff_path) - 1))]
                p_in_rim = Vector((p_rim.x * 0.86, -0.2 + (p_rim.y + 0.2) * 0.86, p_rim.z + 1.5 + t * 9.0))
                ring.append(p_in_rim)
            else:
                fold = 0.32 * math.sin(t * math.pi * 6.0) * math.sin(t * math.pi) * max(0.0, -u_ax.x * math.cos(a) + 0.5)
                ring.append(c + u_ax * ((rad_u + fold) * math.cos(a)) + v_ax * ((rad_v + fold) * math.sin(a)))
        hat_rings.append(ring)
    hat_wool_obj = make_loft_mesh("SantaHat_Wool", hat_rings, closed_u=True, cap_ends=True, seam_cols=(24,))

    bm_pom = bmesh.new()
    bmesh.ops.create_icosphere(bm_pom, subdivisions=3, radius=1.95, matrix=Matrix.Translation(pom_center))
    for v in bm_pom.verts:
        d = (v.co - pom_center).normalized()
        v.co += d * (0.26 * math.sin(d.x * 9.0) * math.cos(d.y * 9.0 + d.z * 7.0))
    pom_me = bpy.data.meshes.new("Hat_PomPom_Mesh")
    bm_pom.to_mesh(pom_me)
    bm_pom.free()
    pom_obj = bpy.data.objects.new("Hat_PomPom", pom_me)
    scene.collection.objects.link(pom_obj)
    for p in pom_obj.data.polygons:
        p.use_smooth = True

    for kp in range(42):
        yy = 1.0 - (kp / 41.0) * 2.0
        rr = math.sqrt(max(0.0, 1.0 - yy * yy))
        th = kp * 2.39996
        n_dir = Vector((math.cos(th) * rr, yy, math.sin(th) * rr)).normalized()
        hat_card_anchors.append((pom_center + n_dir * 1.75, n_dir, 1.95, 2.85, kp % 6))

    bpy.ops.object.select_all(action="DESELECT")
    hat_cuff_obj.select_set(True)
    pom_obj.select_set(True)
    bpy.context.view_layer.objects.active = hat_cuff_obj
    bpy.ops.object.join()
    hat_cuff_obj.name = "SantaHat_FurBase"
    hat_fur_cards_obj = build_fur_cards_mesh("SantaHat_FurCards", hat_card_anchors)

    # Pelo plateado bajo nuca y sienes (encajado bajo el borde del gorro, sin flotar en la mejilla)
    bm_nh = bmesh.new()
    uv_nh = bm_nh.loops.layers.uv.new("UVMap")
    for k in range(22):
        ang = math.radians(-170.0 + 160.0 * (k / 21.0))
        cs, sn = math.cos(ang), math.sin(ang)
        z_start = 124.0 + (0.6 if abs(cs) > 0.7 else -0.6)
        col_i = 4 if (k % 3 == 0) else (0 if k % 2 == 0 else 1)
        u0, u1 = col_i / 8.0 + 0.008, (col_i + 1) / 8.0 - 0.008
        grid = []
        for iv in range(5):
            tv = iv / 4.0
            z_cur = z_start - 6.8 * tv
            probe = Vector((6.2 * cs, -0.2 + 6.8 * sn - 0.5 * tv, z_cur))
            co_h, _, _ = kd_head.find(probe)
            n_out = Vector((cs, sn, 0.04)).normalized()
            p_c = Vector((co_h.x, co_h.y, z_cur)) + n_out * (0.28 + 0.42 * tv)
            tang = Vector((-sn, cs, 0.0)).normalized()
            grid.append([bm_nh.verts.new(p_c + tang * ((iu / 2.0 - 0.5) * 1.45) - n_out * (0.12 * ((iu / 2.0 - 0.5) * 2.0) ** 2)) for iu in range(3)])
        for iv in range(4):
            for iu in range(2):
                f = bm_nh.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
                v0, v1 = 1.0 - (iv + 1) / 4.0, 1.0 - iv / 4.0
                us = [u0 + (u1 - u0) * (iu / 2.0), u0 + (u1 - u0) * ((iu + 1) / 2.0)]
                for loop, uv in zip(f.loops, [(us[0], v1), (us[1], v1), (us[1], v0), (us[0], v0)]):
                    loop[uv_nh].uv = uv
    bmesh.ops.recalc_face_normals(bm_nh, faces=bm_nh.faces)
    me_nh = bpy.data.meshes.new("SantaNapeHair_Cards_Mesh")
    bm_nh.to_mesh(me_nh)
    bm_nh.free()
    nape_hair_obj = bpy.data.objects.new("SantaNapeHair_Cards", me_nh)
    scene.collection.objects.link(nape_hair_obj)
    for p in me_nh.polygons:
        p.use_smooth = True

    # ------------------------------------------------------------------
    # 9. UV UNWRAP LIMPIO POR COSTURAS + SHADERS PBR + BAKE 2K CYCLES OPTIX
    # ------------------------------------------------------------------
    bake_targets = [
        coat_obj,
        tunic_obj,
        btns_obj,
        belt_obj,
        buckle_obj,
        tr_l,
        boot_l,
        gloves_obj,
        hat_wool_obj,
    ]
    # Desplegar solo las piezas nuevas restantes (coat_obj ya se desplegó limpio antes de Solidify!)
    for ob in (tunic_obj, belt_obj, tr_l, boot_l, hat_wool_obj):
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.015)
        bpy.ops.object.mode_set(mode="OBJECT")

    for ob in (buckle_obj, btns_obj, gloves_obj):
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        if ob == gloves_obj:
            bpy.ops.mesh.remove_doubles(threshold=0.002)
        bpy.ops.uv.smart_project(angle_limit=math.radians(78.0), island_margin=0.015, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")

    # Conservar las UVs originales limpias de los guantes (gloves_obj) y empaquetar todo junto en 2K
    bpy.ops.object.select_all(action="DESELECT")
    for ob in bake_targets:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = coat_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=0.010)
    bpy.ops.object.mode_set(mode="OBJECT")

    img_d = bpy.data.images.new("SantaOutfit_d", width=2048, height=2048, alpha=False)
    img_n = bpy.data.images.new("SantaOutfit_n", width=2048, height=2048, alpha=False)
    img_n.colorspace_settings.name = "Non-Color"
    img_r = bpy.data.images.new("SantaOutfit_rough_raw", width=1024, height=1024, alpha=False)
    img_r.colorspace_settings.name = "Non-Color"
    img_m = bpy.data.images.new("SantaOutfit_metal_raw", width=1024, height=1024, alpha=False)
    img_m.colorspace_settings.name = "Non-Color"

    def make_pbr_proc_mat(name: str, kind: str) -> bpy.types.Material:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tex_coord = nodes.new("ShaderNodeTexCoord")
        ao = nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 3.0

        bake_node = nodes.new("ShaderNodeTexImage")
        bake_node.name = "BAKE_TARGET"
        bake_node.image = img_d
        bake_node.select = True
        nodes.active = bake_node

        if kind in ("wool_crimson", "wool_burgundy", "wool_hat"):
            c_dark, c_mid, c_wear = {
                "wool_crimson": ((0.19, 0.028, 0.022, 1.0), (0.37, 0.056, 0.042, 1.0), (0.48, 0.145, 0.110, 1.0)),
                "wool_burgundy": ((0.068, 0.020, 0.024, 1.0), (0.132, 0.040, 0.046, 1.0), (0.19, 0.072, 0.078, 1.0)),
                "wool_hat": ((0.18, 0.026, 0.020, 1.0), (0.35, 0.052, 0.039, 1.0), (0.44, 0.130, 0.100, 1.0)),
            }[kind]
            noise_macro = nodes.new("ShaderNodeTexNoise")
            noise_macro.inputs["Scale"].default_value = 0.16
            noise_macro.inputs["Detail"].default_value = 7.0
            noise_macro.inputs["Roughness"].default_value = 0.65
            links.new(tex_coord.outputs["Object"], noise_macro.inputs["Vector"])

            wave1 = nodes.new("ShaderNodeTexWave")
            wave1.wave_type = "BANDS"
            wave1.bands_direction = "X"
            wave1.inputs["Scale"].default_value = 22.0
            wave1.inputs["Distortion"].default_value = 1.4
            links.new(tex_coord.outputs["Object"], wave1.inputs["Vector"])

            wave2 = nodes.new("ShaderNodeTexWave")
            wave2.wave_type = "BANDS"
            wave2.bands_direction = "Y"
            wave2.inputs["Scale"].default_value = 22.0
            wave2.inputs["Distortion"].default_value = 1.4
            links.new(tex_coord.outputs["Object"], wave2.inputs["Vector"])

            weave_mix = nodes.new("ShaderNodeMath")
            weave_mix.operation = "MULTIPLY"
            links.new(wave1.outputs["Fac"], weave_mix.inputs[0])
            links.new(wave2.outputs["Fac"], weave_mix.inputs[1])

            ramp = nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.24
            ramp.color_ramp.elements[0].color = c_dark
            e_mid = ramp.color_ramp.elements.new(0.54)
            e_mid.color = c_mid
            ramp.color_ramp.elements[2].position = 0.84
            ramp.color_ramp.elements[2].color = c_wear
            links.new(noise_macro.outputs["Fac"], ramp.inputs["Fac"])

            ao_ramp = nodes.new("ShaderNodeValToRGB")
            ao_ramp.color_ramp.elements[0].position = 0.22
            ao_ramp.color_ramp.elements[0].color = (0.46, 0.40, 0.40, 1.0)
            ao_ramp.color_ramp.elements[1].position = 0.88
            ao_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
            links.new(ao.outputs["AO"], ao_ramp.inputs["Fac"])

            mul = nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.inputs["Factor"].default_value = 0.70
            links.new(ramp.outputs["Color"], mul.inputs["A"])
            links.new(ao_ramp.outputs["Color"], mul.inputs["B"])
            links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.34
            bump.inputs["Distance"].default_value = 0.08
            links.new(weave_mix.outputs["Value"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

            bsdf.inputs["Roughness"].default_value = 0.88
            bsdf.inputs["Metallic"].default_value = 0.0

        elif kind in ("leather_black", "leather_worn_boots"):
            v_scuff = 0.115 if kind == "leather_worn_boots" else 0.082
            vor = nodes.new("ShaderNodeTexVoronoi")
            vor.inputs["Scale"].default_value = 6.5
            links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])

            noise_l = nodes.new("ShaderNodeTexNoise")
            noise_l.inputs["Scale"].default_value = 0.24
            noise_l.inputs["Detail"].default_value = 6.0
            links.new(tex_coord.outputs["Object"], noise_l.inputs["Vector"])

            ramp_l = nodes.new("ShaderNodeValToRGB")
            ramp_l.color_ramp.elements[0].position = 0.24
            ramp_l.color_ramp.elements[0].color = (0.028, 0.024, 0.021, 1.0)
            ramp_l.color_ramp.elements[1].position = 0.80
            ramp_l.color_ramp.elements[1].color = (v_scuff, v_scuff * 0.86, v_scuff * 0.74, 1.0)
            links.new(noise_l.outputs["Fac"], ramp_l.inputs["Fac"])

            ao_l = nodes.new("ShaderNodeMix")
            ao_l.data_type = "RGBA"
            ao_l.blend_type = "MULTIPLY"
            ao_l.inputs["Factor"].default_value = 0.58
            links.new(ramp_l.outputs["Color"], ao_l.inputs["A"])
            links.new(ao.outputs["AO"], ao_l.inputs["B"])
            links.new(ao_l.outputs["Result"], bsdf.inputs["Base Color"])

            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.32
            bump.inputs["Distance"].default_value = 0.06
            links.new(vor.outputs["Distance"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

            r_map = nodes.new("ShaderNodeMapRange")
            r_map.inputs["To Min"].default_value = 0.38
            r_map.inputs["To Max"].default_value = 0.66 if kind == "leather_worn_boots" else 0.54
            links.new(noise_l.outputs["Fac"], r_map.inputs["Value"])
            links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])
            bsdf.inputs["Metallic"].default_value = 0.0

        elif kind == "brass_aged":
            noise_b = nodes.new("ShaderNodeTexNoise")
            noise_b.inputs["Scale"].default_value = 1.6
            noise_b.inputs["Detail"].default_value = 8.0
            links.new(tex_coord.outputs["Object"], noise_b.inputs["Vector"])

            ramp_b = nodes.new("ShaderNodeValToRGB")
            ramp_b.color_ramp.elements[0].position = 0.20
            ramp_b.color_ramp.elements[0].color = (0.42, 0.31, 0.11, 1.0)
            ramp_b.color_ramp.elements[1].position = 0.78
            ramp_b.color_ramp.elements[1].color = (0.88, 0.69, 0.30, 1.0)
            links.new(noise_b.outputs["Fac"], ramp_b.inputs["Fac"])
            links.new(ramp_b.outputs["Color"], bsdf.inputs["Base Color"])

            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.14
            bump.inputs["Distance"].default_value = 0.04
            links.new(noise_b.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

            bsdf.inputs["Metallic"].default_value = 0.78
            bsdf.inputs["Roughness"].default_value = 0.26

        else:  # horn_button
            noise_h = nodes.new("ShaderNodeTexNoise")
            noise_h.inputs["Scale"].default_value = 2.8
            links.new(tex_coord.outputs["Object"], noise_h.inputs["Vector"])
            ramp_h = nodes.new("ShaderNodeValToRGB")
            ramp_h.color_ramp.elements[0].color = (0.045, 0.032, 0.025, 1.0)
            ramp_h.color_ramp.elements[1].color = (0.12, 0.09, 0.065, 1.0)
            links.new(noise_h.outputs["Fac"], ramp_h.inputs["Fac"])
            links.new(ramp_h.outputs["Color"], bsdf.inputs["Base Color"])
            bsdf.inputs["Roughness"].default_value = 0.45
            bsdf.inputs["Metallic"].default_value = 0.0

        return mat

    mat_assign = [
        (coat_obj, make_pbr_proc_mat("Proc_Coat", "wool_crimson")),
        (tunic_obj, make_pbr_proc_mat("Proc_Tunic", "wool_burgundy")),
        (tr_l, make_pbr_proc_mat("Proc_Trousers", "wool_burgundy")),
        (hat_wool_obj, make_pbr_proc_mat("Proc_Hat", "wool_hat")),
        (belt_obj, make_pbr_proc_mat("Proc_Belt", "leather_black")),
        (gloves_obj, make_pbr_proc_mat("Proc_Gloves", "leather_black")),
        (boot_l, make_pbr_proc_mat("Proc_Boots", "leather_worn_boots")),
        (buckle_obj, make_pbr_proc_mat("Proc_Buckle", "brass_aged")),
        (btns_obj, make_pbr_proc_mat("Proc_Buttons", "horn_button")),
    ]
    for ob, mt in mat_assign:
        ob.data.materials.clear()
        ob.data.materials.append(mt)

    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ob.hide_render = (ob not in bake_targets)

    bpy.ops.object.select_all(action="DESELECT")
    for ob in bake_targets:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = coat_obj

    scene.cycles.samples = 32
    scene.render.bake.use_selected_to_active = False
    scene.render.bake.margin = 16
    scene.render.bake.use_clear = True

    def set_bake_image(im):
        for _ob, mt in mat_assign:
            n = mt.node_tree.nodes.get("BAKE_TARGET")
            if n:
                n.image = im
                mt.node_tree.nodes.active = n

    set_bake_image(img_d)
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE")
    img_d.filepath_raw = str(ITER3_DIR / "SantaOutfit_d.png")
    img_d.file_format = "PNG"
    img_d.save()

    set_bake_image(img_n)
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    img_n.filepath_raw = str(ITER3_DIR / "SantaOutfit_n.png")
    img_n.file_format = "PNG"
    img_n.save()

    set_bake_image(img_r)
    bpy.ops.object.bake(type="ROUGHNESS")
    img_r.filepath_raw = str(ITER3_DIR / "SantaOutfit_rough_raw.png")
    img_r.file_format = "PNG"
    img_r.save()

    for _ob, mt in mat_assign:
        nt = mt.node_tree
        bsdf = [n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"][0]
        out_n = [n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"][0]
        m_val = bsdf.inputs["Metallic"].default_value
        em_m = nt.nodes.new("ShaderNodeEmission")
        em_m.inputs["Color"].default_value = (m_val, m_val, m_val, 1.0)
        nt.links.new(em_m.outputs["Emission"], out_n.inputs["Surface"])
    set_bake_image(img_m)
    bpy.ops.object.bake(type="EMIT")
    img_m.filepath_raw = str(ITER3_DIR / "SantaOutfit_metal_raw.png")
    img_m.file_format = "PNG"
    img_m.save()

    # ------------------------------------------------------------------
    # 10. ASIGNAR MATERIALES DEFINITIVOS CON TEXTURAS HORNEADAS
    # ------------------------------------------------------------------
    baked_d = bpy.data.images.load(str(ITER3_DIR / "SantaOutfit_d.png"))
    baked_n = bpy.data.images.load(str(ITER3_DIR / "SantaOutfit_n.png"))
    baked_n.colorspace_settings.name = "Non-Color"
    baked_r = bpy.data.images.load(str(ITER3_DIR / "SantaOutfit_rough_raw.png"))
    baked_r.colorspace_settings.name = "Non-Color"
    baked_m = bpy.data.images.load(str(ITER3_DIR / "SantaOutfit_metal_raw.png"))
    baked_m.colorspace_settings.name = "Non-Color"

    mat_outfit_baked = bpy.data.materials.new("SantaOutfit_Baked_PBR")
    mat_outfit_baked.use_nodes = True
    nt = mat_outfit_baked.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    td = nodes.new("ShaderNodeTexImage"); td.image = baked_d; links.new(td.outputs["Color"], bsdf.inputs["Base Color"])
    tr = nodes.new("ShaderNodeTexImage"); tr.image = baked_r; links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    tm = nodes.new("ShaderNodeTexImage"); tm.image = baked_m; links.new(tm.outputs["Color"], bsdf.inputs["Metallic"])
    tn = nodes.new("ShaderNodeTexImage"); tn.image = baked_n
    nmap = nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.82
    links.new(tn.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    for ob in bake_targets:
        ob.data.materials.clear()
        ob.data.materials.append(mat_outfit_baked)

    sh_base_d = bpy.data.images.load(str(ITER3_DIR / "SantaShearlingBase_d.png"))
    sh_base_n = bpy.data.images.load(str(ITER3_DIR / "SantaShearlingBase_n.png"))
    sh_base_n.colorspace_settings.name = "Non-Color"
    mat_fur_base = bpy.data.materials.new("SantaShearlingBase_PBR")
    mat_fur_base.use_nodes = True
    nt = mat_fur_base.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.65
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.5, 6.5, 6.5)
    links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    t_bd = nodes.new("ShaderNodeTexImage"); t_bd.image = sh_base_d; t_bd.projection = "BOX"; t_bd.projection_blend = 0.30
    links.new(mp.outputs["Vector"], t_bd.inputs["Vector"])
    links.new(t_bd.outputs["Color"], bsdf.inputs["Base Color"])
    t_bn = nodes.new("ShaderNodeTexImage"); t_bn.image = sh_base_n; t_bn.projection = "BOX"; t_bn.projection_blend = 0.30
    links.new(mp.outputs["Vector"], t_bn.inputs["Vector"])
    n_b = nodes.new("ShaderNodeNormalMap"); n_b.inputs["Strength"].default_value = 0.34
    links.new(t_bn.outputs["Color"], n_b.inputs["Color"])
    links.new(n_b.outputs["Normal"], bsdf.inputs["Normal"])

    for fb in (fur_base_obj, hat_cuff_obj):
        fb.data.materials.clear()
        fb.data.materials.append(mat_fur_base)

    sh_card_d = bpy.data.images.load(str(ITER3_DIR / "SantaShearling_d.png"))
    sh_card_n = bpy.data.images.load(str(ITER3_DIR / "SantaShearling_n.png"))
    sh_card_n.colorspace_settings.name = "Non-Color"
    mat_fur_card = bpy.data.materials.new("SantaShearlingCards_PBR")
    mat_fur_card.use_nodes = True
    nt = mat_fur_card.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.70
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    t_cd = nodes.new("ShaderNodeTexImage"); t_cd.image = sh_card_d
    links.new(t_cd.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(t_cd.outputs["Alpha"], bsdf.inputs["Alpha"])
    t_cn = nodes.new("ShaderNodeTexImage"); t_cn.image = sh_card_n
    n_c = nodes.new("ShaderNodeNormalMap"); n_c.inputs["Strength"].default_value = 0.60
    links.new(t_cn.outputs["Color"], n_c.inputs["Color"])
    links.new(n_c.outputs["Normal"], bsdf.inputs["Normal"])

    for fc in (fur_cards_obj, hat_fur_cards_obj):
        fc.data.materials.clear()
        fc.data.materials.append(mat_fur_card)

    nape_hair_obj.data.materials.clear()
    nape_hair_obj.data.materials.append(bpy.data.objects["SantaBeard_Core"].data.materials[0])

    # ------------------------------------------------------------------
    # 11. RIGGING FO4 + RENDER 4 PANELES COMPLETOS
    # ------------------------------------------------------------------
    def bind_from_mayor(dst_obj: bpy.types.Object) -> None:
        dst_obj.parent = moutfit_arma
        for vg in list(dst_obj.vertex_groups):
            dst_obj.vertex_groups.remove(vg)
        mod = dst_obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = moutfit_arma
        bpy.ops.object.select_all(action="DESELECT")
        weight_src_mayor.select_set(True)
        dst_obj.select_set(True)
        bpy.context.view_layer.objects.active = weight_src_mayor
        bpy.ops.object.data_transfer(
            data_type="VGROUP_WEIGHTS",
            vert_mapping="NEAREST",
            layers_select_src="ALL",
            layers_select_dst="NAME",
            mix_mode="REPLACE",
        )
        for vg in list(dst_obj.vertex_groups):
            if vg.name.startswith("FO4 Seg") or vg.name.startswith("Cloth_"):
                dst_obj.vertex_groups.remove(vg)
        bpy.context.view_layer.objects.active = dst_obj
        bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
        try:
            bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.45, repeat=3)
        except Exception:
            pass
        bpy.ops.object.mode_set(mode="OBJECT")

    def bind_rigid_bone(dst_obj: bpy.types.Object, bone_name: str) -> None:
        dst_obj.parent = moutfit_arma
        for vg in list(dst_obj.vertex_groups):
            dst_obj.vertex_groups.remove(vg)
        mod = dst_obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = moutfit_arma
        vg = dst_obj.vertex_groups.new(name=bone_name)
        vg.add([v.index for v in dst_obj.data.vertices], 1.0, "REPLACE")

    for ob in (coat_obj, tunic_obj, btns_obj, tr_l, boot_l, fur_base_obj, fur_cards_obj):
        bind_from_mayor(ob)
    for ob in (belt_obj, buckle_obj):
        bind_rigid_bone(ob, "SPINE1")
    gloves_obj.parent = moutfit_arma
    for m in list(gloves_obj.modifiers):
        if m.type == "ARMATURE":
            m.object = moutfit_arma
    for vg in list(gloves_obj.vertex_groups):
        if vg.name.startswith("FO4 Seg") or vg.name.startswith("Cloth_"):
            gloves_obj.vertex_groups.remove(vg)
    for ob in (hat_wool_obj, hat_cuff_obj, hat_fur_cards_obj, nape_hair_obj):
        bind_rigid_bone(ob, "HEAD")

    bpy.data.objects.remove(weight_src_mayor, do_unlink=True)
    bpy.data.objects.remove(moutfit_cloth0, do_unlink=True)

    visible_names = {
        "MaleHeadHuman", "MaleEyesHumanHazel", "MaleEyesHumanLashes", "MaleMouthHumanoidDefault",
        "SantaEyebrows_Cards", "SantaMustache_Cards", "SantaBeard_Hairline", "SantaBeard_Core", "SantaBeard_Outer",
        "SantaSideburns_Hair", "SantaNapeHair_Cards",
        "SantaCoat_Wool", "SantaUndertunic_Burgundy", "SantaCoat_Buttons", "SantaBelt_Leather", "SantaBelt_Buckle",
        "SantaTrousers_Wool", "SantaBoots_Leather", "SantaGloves_Leather", "SantaFur_Base", "SantaFur_Cards",
        "SantaHat_Wool", "SantaHat_FurBase", "SantaHat_FurCards",
    }
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = (o.name not in visible_names)

    for o in list(bpy.data.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.data.worlds.new("StudioWorld3")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.22, 0.235, 0.255, 1.0)
    bg.inputs["Strength"].default_value = 0.98
    scene.world = world

    def add_light(name, ltype, loc, target, energy, size=60.0, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "size"):
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)

    add_light("KeyLight", "AREA", (-95.0, 195.0, 165.0), (0.0, 0.0, 72.0), 92000.0, size=110.0, color=(1.0, 0.96, 0.91))
    add_light("FillLight", "AREA", (130.0, 155.0, 115.0), (0.0, 0.0, 72.0), 42000.0, size=140.0, color=(0.88, 0.93, 1.0))
    add_light("FrontBrassCatch", "AREA", (28.0, 145.0, 96.0), (0.0, 14.0, 77.0), 34000.0, size=85.0, color=(1.0, 0.96, 0.88))
    add_light("LowBounce", "AREA", (0.0, 180.0, 22.0), (0.0, 0.0, 62.0), 34000.0, size=160.0, color=(0.98, 0.96, 0.92))
    add_light("RimLight", "AREA", (0.0, -145.0, 165.0), (0.0, 0.0, 80.0), 54000.0, size=100.0, color=(0.95, 0.97, 1.0))

    cam_d = bpy.data.cameras.new("AuditCam3")
    cam_o = bpy.data.objects.new("AuditCam3", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def look_at(loc, target, lens=65.0):
        cam_d.lens = lens
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.wm.save_as_mainfile(filepath=str(ITER3_DIR / "santa_master_iter3.blend"))

    scene.render.resolution_x = 1200
    scene.render.resolution_y = 700
    scene.cycles.samples = 48

    # Encuadre completo de Z=0 (suela botas) hasta Z=136 (copa gorro) con margen superior e inferior
    look_at((0.0, 440.0, 68.5), (0.0, 0.0, 67.5), lens=54.0)
    scene.render.filepath = str(ITER3_DIR / "panel_front.png")
    bpy.ops.render.render(write_still=True)

    look_at((440.0, 0.0, 68.5), (0.0, 0.0, 67.5), lens=54.0)
    scene.render.filepath = str(ITER3_DIR / "panel_profile.png")
    bpy.ops.render.render(write_still=True)

    look_at((-82.0, 134.0, 121.0), (-1.5, 1.5, 117.5), lens=56.0)
    scene.render.filepath = str(ITER3_DIR / "panel_portrait_34.png")
    bpy.ops.render.render(write_still=True)

    bpy.context.view_layer.objects.active = moutfit_arma
    bpy.ops.object.mode_set(mode="POSE")

    def rotate_pose_bone_world(bname: str, axis_world: Vector, deg: float) -> None:
        pb = moutfit_arma.pose.bones.get(bname)
        if not pb:
            return
        pb.rotation_mode = "QUATERNION"
        bm3 = pb.bone.matrix_local.to_3x3()
        q_w = Quaternion(axis_world.normalized(), math.radians(deg))
        pb.rotation_quaternion = (bm3.inverted().to_quaternion() @ q_w @ bm3.to_quaternion())

    rotate_pose_bone_world("Leg_Thigh.L", Vector((1.0, 0.0, 0.0)), -82.0)
    rotate_pose_bone_world("Leg_Thigh.R", Vector((1.0, 0.0, 0.0)), -82.0)
    rotate_pose_bone_world("Leg_Calf.L", Vector((1.0, 0.0, 0.0)), 82.0)
    rotate_pose_bone_world("Leg_Calf.R", Vector((1.0, 0.0, 0.0)), 82.0)
    rotate_pose_bone_world("Arm_UpperArm.L", Vector((0.0, 1.0, 0.0)), 22.0)
    rotate_pose_bone_world("Arm_UpperArm.R", Vector((0.0, 1.0, 0.0)), -22.0)
    bpy.ops.object.mode_set(mode="OBJECT")

    look_at((-255.0, 305.0, 96.0), (0.0, 12.0, 74.0), lens=50.0)
    scene.render.filepath = str(ITER3_DIR / "panel_seated.png")
    bpy.ops.render.render(write_still=True)
    print("[Iter3] Todos los renders completados.")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    ITER3_DIR.mkdir(parents=True, exist_ok=True)
    script_p = str(Path(__file__).resolve())

    print("[Iter3] Paso 1/2: Generando Atlas 1K y Base Tileable de Borreguillo en Cycles OptiX...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=shearling_atlas"],
        check=True,
    )
    postprocess_shearling_textures()

    print("[Iter3] Paso 2/2: Modelando vestuario propio, desplegado UV limpio, horneando PBR 2K y auditoría...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=build"],
        check=True,
    )
    postprocess_outfit_maps()
    compose_audit_sheet()


if __name__ == "__main__":
    main()
