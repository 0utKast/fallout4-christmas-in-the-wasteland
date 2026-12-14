# -*- coding: utf-8 -*-
"""
build_santa_iter1_face_and_body.py — Iteración 1 del Laboratorio 3D AAA (Blender 5.3 + MPFB2 CC0 + Cycles OptiX)
Fiel a la hoja de referencia `assets/santa_3d_lab/santa_concept_sheet.png`:
  1. Maniquí anatómico completo corpulento con MPFB2 (CC0), escalado 1:1 a Fallout 4 y orientado +Y.
  2. Cabeza High-Poly esculpida (~45k–60k quads) con arrugas frontales, patas de gallo, surcos nasolabiales,
     bolsas cálidas, pómulos llenos, nariz redondeada y poros multi-octava + Shader PBR anatómico 3-zonas.
  3. Adaptación no destructiva de `MaleHeadHuman` (1696 verts exactos para 100% lip-sync .tri) + apertura
     suave de párpados y horneado Cycles GPU (OptiX RTX 5070 Ti): `_d`, `_msn` (tangent DirectX +X/-Y), `_s`.
  4. Textura de ojo azul celeste cálido (`santa_iter1_eye_blue.png`) alineada al UV real de `EyeBlue.DDS`.
  5. Escena maestra `santa_master_iter1.blend` y lámina de auditoría `santa_iter1_audit.png` (2400x1200).
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
MOD_ROOT = THIS_DIR.parent
ASSET_DIR = MOD_ROOT / "assets"
REF_VANILLA_DIR = ASSET_DIR / "santa_3d" / "vanilla_ref"
REF_NPC_DIR = ASSET_DIR / "npc_3d_ref"
LAB_DIR = ASSET_DIR / "santa_3d_lab"
REF_EYE_DIR = LAB_DIR / "ref"
ITER1_DIR = LAB_DIR / "iter1"
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
ARTIFACT_AUDIT = Path(r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\santa_iter1_audit.png")


def build_eye_blue_texture(dst_png: Path) -> None:
    """Genera textura 512x512 de ojo azul cálido sobre el layout UV exacto de EyeBlue.DDS."""
    import numpy as np
    from PIL import Image, ImageFilter

    base_p = REF_EYE_DIR / "EyeBlue_ref.png"
    base_im = Image.open(base_p).convert("RGBA").resize((512, 512), Image.Resampling.LANCZOS)
    arr = np.array(base_im, dtype=np.float32)
    h, w, _ = arr.shape

    # Coordenadas verificadas de EyeBlue_ref.png: centro real del iris (0.5039, 0.742), radio iris ~0.158
    cx = 0.5039 * w
    cy = 0.7420 * h
    r_iris = 0.160 * w
    r_pupil = 0.056 * w

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    dist = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    # Fibras radiales estromales multi-frecuencia para iris realista
    fibers = (
        0.50 * np.sin(ang * 47.0 + 0.4 * np.sin(ang * 7.0))
        + 0.30 * np.sin(ang * 83.0 - 0.5 * np.cos(ang * 13.0))
        + 0.20 * np.cos(ang * 131.0 + dist * 0.18)
    )
    fibers_n = 0.5 + 0.5 * fibers  # [0, 1]

    t_rad = np.clip((dist - r_pupil) / max(1e-3, r_iris - r_pupil), 0.0, 1.0)
    # Color del iris: azul glaciar/cerúleo vivo en zona media, halo ámbar suave cerca de pupila, anillo limbal oscuro
    col_inner = np.array([105.0, 145.0, 152.0], dtype=np.float32)
    col_mid = np.array([58.0, 126.0, 186.0], dtype=np.float32)
    col_fib = np.array([128.0, 188.0, 232.0], dtype=np.float32)
    col_limbal = np.array([22.0, 48.0, 78.0], dtype=np.float32)

    w_inner = np.exp(-((t_rad / 0.28) ** 2))
    w_limbal = np.clip((t_rad - 0.74) / 0.26, 0.0, 1.0) ** 1.4
    iris_rgb = col_mid[None, None, :] * (1.0 - fibers_n[:, :, None] * 0.45) + col_fib[None, None, :] * (fibers_n[:, :, None] * 0.45)
    iris_rgb = iris_rgb * (1.0 - w_inner[:, :, None] * 0.55) + col_inner[None, None, :] * (w_inner[:, :, None] * 0.55)
    iris_rgb = iris_rgb * (1.0 - w_limbal[:, :, None] * 0.80) + col_limbal[None, None, :] * (w_limbal[:, :, None] * 0.80)

    # Pequeño destello especular sutil pintado (ayuda también al realismo)
    glint = np.exp(-(((xx - (cx - r_iris * 0.30)) / (r_iris * 0.16)) ** 2 + ((yy - (cy - r_iris * 0.30)) / (r_iris * 0.16)) ** 2))
    iris_rgb = np.clip(iris_rgb + glint[:, :, None] * 45.0, 0.0, 255.0)

    # Máscara suave en pupila e iris
    m_iris = np.clip(1.0 - (dist - (r_iris - 2.0)) / 4.5, 0.0, 1.0)
    m_pupil = np.clip(1.0 - (dist - (r_pupil - 1.5)) / 3.0, 0.0, 1.0)

    # Mezclar solo sobre mitad inferior donde está el globo ocular (dejar pestañas superiores intactas)
    eye_region = (yy >= 0.494 * h) & (xx <= 0.855 * w)
    out = arr.copy()
    # Aclarar ligeramente la esclerótica para ojos sanos y amables (quitando lo rojo excesivo)
    sclera_mask = eye_region & (dist > r_iris * 0.96)
    sclera_rgb = out[:, :, :3].copy()
    sclera_rgb[:, :, 0] = np.clip(sclera_rgb[:, :, 0] * 0.88 + 38.0, 0, 245)
    sclera_rgb[:, :, 1] = np.clip(sclera_rgb[:, :, 1] * 0.94 + 34.0, 0, 242)
    sclera_rgb[:, :, 2] = np.clip(sclera_rgb[:, :, 2] * 0.98 + 32.0, 0, 240)
    out[:, :, :3] = np.where(sclera_mask[:, :, None], sclera_rgb, out[:, :, :3])

    apply_iris = eye_region & (m_iris > 0.0)
    out[:, :, :3] = np.where(
        apply_iris[:, :, None],
        out[:, :, :3] * (1.0 - m_iris[:, :, None]) + iris_rgb * m_iris[:, :, None],
        out[:, :, :3],
    )
    pupil_col = np.array([8.0, 9.0, 12.0], dtype=np.float32)[None, None, :]
    out[:, :, :3] = np.where(
        (eye_region & (m_pupil > 0.0))[:, :, None],
        out[:, :, :3] * (1.0 - m_pupil[:, :, None]) + pupil_col * m_pupil[:, :, None],
        out[:, :, :3],
    )

    res_im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGBA")
    res_im.save(dst_png)
    print(f"[EyeBlue] Guardado {dst_png} ({res_im.size})")


def postprocess_baked_textures() -> None:
    """
    Limpia márgenes fuera de islas UV y convierte:
      - `santa_iter1_d.png`: mezcla suave con base `00002F08_d.DDS` en zonas no cubiertas / cuello bajo
      - `santa_iter1_msn_render.png` (OpenGL +X/+Y/+Z) -> `santa_iter1_msn.png` (DirectX FO4 +X/-Y, B=0)
      - `santa_iter1_rough.png` -> `santa_iter1_s.png` (512x512, R=Spec, G=Smoothness, B=0 como FO4)
    """
    import numpy as np
    from PIL import Image, ImageFilter

    base_d = Image.open(REF_NPC_DIR / "00002F08_d.DDS").convert("RGBA").resize((1024, 1024), Image.Resampling.LANCZOS)
    base_msn = Image.open(REF_NPC_DIR / "00002F08_msn.DDS").convert("RGBA").resize((1024, 1024), Image.Resampling.LANCZOS)
    base_d_arr = np.array(base_d, dtype=np.float32)
    base_msn_arr = np.array(base_msn, dtype=np.float32)

    # ------------------------------------------------------------------
    # Guardar copia PNG de 00002F08_d.DDS para textura orgánica base en Cycles
    base_d_png = ITER1_DIR / "base_00002F08_d.png"
    if not base_d_png.exists():
        from PIL import Image
        Image.open(REF_NPC_DIR / "00002F08_d.DDS").convert("RGBA").save(base_d_png)

    # 1. Diffuse: si algún margen externo queda oscuro, completar suavemente con base vanilla
    # ------------------------------------------------------------------
    raw_d = Image.open(ITER1_DIR / "santa_iter1_d_raw.png").convert("RGBA")
    d_arr = np.array(raw_d, dtype=np.float32)
    lum = d_arr[:, :, :3].mean(axis=2)
    h, w, _ = d_arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    valid = (lum > 14.0).astype(np.float32)
    valid_im = Image.fromarray((valid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=3))
    w_bake = np.array(valid_im, dtype=np.float32) / 255.0
    # Transición suave en cuello bajo hacia 00002F08_d para costura invisible con el torso FO4
    neck_blend = np.clip((yy / h - 0.76) / 0.16, 0.0, 1.0)
    w_bake = w_bake * (1.0 - 0.55 * neck_blend)
    final_d = d_arr[:, :, :3] * w_bake[:, :, None] + base_d_arr[:, :, :3] * (1.0 - w_bake[:, :, None])
    out_d = np.concatenate([np.clip(final_d, 0, 255), np.full((h, w, 1), 255.0)], axis=2).astype(np.uint8)
    Image.fromarray(out_d, mode="RGBA").save(ITER1_DIR / "santa_iter1_d.png")
    print(f"[Post] Guardado {ITER1_DIR / 'santa_iter1_d.png'}")

    # 2. Normales: combinación limpia de detalle micro vanilla suavizado + relieve esculpido horneado en Cycles
    raw_n = Image.open(ITER1_DIR / "santa_iter1_msn_raw.png").convert("RGBA")
    n_arr = np.array(raw_n, dtype=np.float32)
    n_invalid = (n_arr[:, :, 2] < 40.0) & (n_arr[:, :, 0] < 20.0)
    bx = (base_msn_arr[:, :, 0] / 255.0) * 2.0 - 1.0
    by = -((base_msn_arr[:, :, 1] / 255.0) * 2.0 - 1.0)
    bz = np.sqrt(np.clip(1.0 - bx * bx - by * by, 0.0, 1.0))
    base_ogl = np.stack([base_msn_arr[:, :, 0], 255.0 - base_msn_arr[:, :, 1], bz * 127.5 + 127.5, np.full((h, w), 255.0)], axis=2)
    n_opengl = np.where(n_invalid[:, :, None], base_ogl, n_arr)
    n_opengl = n_opengl * (1.0 - 0.65 * neck_blend[:, :, None]) + base_ogl * (0.65 * neck_blend[:, :, None])
    Image.fromarray(np.clip(n_opengl, 0, 255).astype(np.uint8), mode="RGBA").save(ITER1_DIR / "santa_iter1_msn_render.png")

    # Versión DirectX FO4: R = R, G = 255 - G, B = 0, A = 255
    n_fo4 = n_opengl.copy()
    n_fo4[:, :, 1] = 255.0 - n_opengl[:, :, 1]
    n_fo4[:, :, 2] = 0.0
    n_fo4[:, :, 3] = 255.0
    Image.fromarray(np.clip(n_fo4, 0, 255).astype(np.uint8), mode="RGBA").save(ITER1_DIR / "santa_iter1_msn.png")
    print(f"[Post] Guardado {ITER1_DIR / 'santa_iter1_msn.png'} (+X/-Y, B=0) y santa_iter1_msn_render.png (+X/+Y/+Z)")

    # 3. Specular / Smoothness (512x512, R=Spec, G=Smoothness, B=0 como 00002F08_s.DDS)
    base_s = Image.open(REF_NPC_DIR / "00002F08_s.DDS").convert("RGBA").resize((512, 512), Image.Resampling.LANCZOS)
    bs_arr = np.array(base_s, dtype=np.float32)
    raw_r = Image.open(ITER1_DIR / "santa_iter1_rough_raw.png").convert("L").resize((512, 512), Image.Resampling.LANCZOS)
    r_arr = np.array(raw_r, dtype=np.float32) / 255.0  # Roughness [0..1]
    smooth = np.clip((1.0 - r_arr) * 145.0, 22.0, 148.0)
    spec = np.clip(smooth * 0.42, 12.0, 82.0)
    neck_s = np.clip((np.mgrid[0:512, 0:512][0].astype(np.float32) / 512.0 - 0.72) / 0.16, 0.0, 1.0)
    out_s = np.zeros((512, 512, 4), dtype=np.uint8)
    out_s[:, :, 0] = np.clip(spec * (1.0 - 0.7 * neck_s) + bs_arr[:, :, 0] * (0.7 * neck_s), 0, 255).astype(np.uint8)
    out_s[:, :, 1] = np.clip(smooth * (1.0 - 0.7 * neck_s) + bs_arr[:, :, 1] * (0.7 * neck_s), 0, 255).astype(np.uint8)
    out_s[:, :, 2] = 0
    out_s[:, :, 3] = 255
    Image.fromarray(out_s, mode="RGBA").save(ITER1_DIR / "santa_iter1_s.png")
    print(f"[Post] Guardado {ITER1_DIR / 'santa_iter1_s.png'} (512x512 R/G)")


def compose_audit_sheet() -> None:
    from PIL import Image, ImageDraw

    panels = [
        ("1. SILUETA CORPORAL: VTSalesman vs MPFB2 (CC0) Santa", ITER1_DIR / "panel_body.png"),
        ("2. ESCULTURA HIGH-POLY MPFB2 (Arrugas + Poros + 3 Zonas)", ITER1_DIR / "panel_highpoly.png"),
        ("3. FO4 MaleHeadHuman (1696v) + Mapas Horneados (Frontal)", ITER1_DIR / "panel_fo4_front.png"),
        ("4. FO4 MaleHeadHuman (1696v) + Mapas Horneados (3/4)", ITER1_DIR / "panel_fo4_34.png"),
    ]
    W, H = 2400, 1200
    canvas = Image.new("RGB", (W, H), (55, 58, 64))
    draw = ImageDraw.Draw(canvas)
    slots = [(0, 0), (1200, 0), (0, 600), (1200, 600)]
    for (title, path), (sx, sy) in zip(panels, slots):
        im = Image.open(path).convert("RGB").resize((1200, 600), Image.Resampling.LANCZOS)
        canvas.paste(im, (sx, sy))
        draw.rectangle([sx + 16, sy + 14, sx + 740, sy + 48], fill=(24, 28, 34))
        draw.text((sx + 28, sy + 24), title, fill=(240, 235, 225))
    draw.line([(1200, 0), (1200, H)], fill=(30, 32, 36), width=4)
    draw.line([(0, 600), (W, 600)], fill=(30, 32, 36), width=4)

    out_lab = ITER1_DIR / "santa_iter1_audit.png"
    canvas.save(out_lab)
    shutil.copy2(out_lab, ARTIFACT_AUDIT)
    print(f"[Audit] Lámina guardada en {out_lab} y {ARTIFACT_AUDIT}")


def run_blender_worker() -> None:
    import bmesh
    import bpy
    from mathutils import Vector, Euler, noise
    from mathutils.kdtree import KDTree
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    from bl_ext.blender_org.mpfb.services.locationservice import LocationService
    from bl_ext.blender_org.mpfb.services.targetservice import TargetService

    phase = "bake"
    for arg in sys.argv:
        if arg.startswith("--phase="):
            phase = arg.split("=", 1)[1]

    def clear_scene() -> None:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)
        for arm in list(bpy.data.armatures):
            bpy.data.armatures.remove(arm)

    def setup_cycles_optix(samples: int = 48) -> None:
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
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0

    def smooth01(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def build_highpoly_skin_material() -> bpy.types.Material:
        """Material anatómico realista de piel anciana cálida con 3 zonas + AO + poros procedimentales."""
        mat = bpy.data.materials.new("Santa_HighPoly_Skin_Mat")
        mat.use_nodes = True
        nt = mat.node_tree
        nodes = nt.nodes
        links = nt.links
        nodes.clear()

        out = nodes.new("ShaderNodeOutputMaterial")
        out.location = (950, 0)
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (620, 0)
        bsdf.inputs["Roughness"].default_value = 0.56
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.14
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.45
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tex_coord = nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-1100, 0)
        sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
        sep_xyz.location = (-880, 260)
        links.new(tex_coord.outputs["Object"], sep_xyz.inputs["Vector"])

        # Ruido orgánico de capilares y pigmentación natural de piel mayor
        noise_mottle = nodes.new("ShaderNodeTexNoise")
        noise_mottle.location = (-880, -40)
        noise_mottle.inputs["Scale"].default_value = 1.65
        noise_mottle.inputs["Detail"].default_value = 7.0
        noise_mottle.inputs["Roughness"].default_value = 0.65
        links.new(tex_coord.outputs["Object"], noise_mottle.inputs["Vector"])

        noise_pores = nodes.new("ShaderNodeTexNoise")
        noise_pores.location = (-880, -320)
        noise_pores.inputs["Scale"].default_value = 18.0
        noise_pores.inputs["Detail"].default_value = 8.0
        noise_pores.inputs["Roughness"].default_value = 0.72
        links.new(tex_coord.outputs["Object"], noise_pores.inputs["Vector"])

        # Color base: mezclar piel procedimental cálida con micro-variación orgánica real de 00002F08_d
        mix_skin = nodes.new("ShaderNodeMix")
        mix_skin.data_type = "RGBA"
        mix_skin.location = (-480, 80)
        mix_skin.inputs["A"].default_value = (0.50, 0.31, 0.23, 1.0)
        mix_skin.inputs["B"].default_value = (0.65, 0.44, 0.34, 1.0)
        links.new(noise_mottle.outputs["Fac"], mix_skin.inputs["Factor"])

        base_d_p = ITER1_DIR / "base_00002F08_d.png"
        if base_d_p.exists():
            uv_node = nodes.new("ShaderNodeTexCoord")
            uv_node.location = (-880, 520)
            tex_base = nodes.new("ShaderNodeTexImage")
            tex_base.location = (-660, 520)
            tex_base.image = bpy.data.images.load(str(base_d_p))
            links.new(uv_node.outputs["UV"], tex_base.inputs["Vector"])
            mix_base = nodes.new("ShaderNodeMix")
            mix_base.data_type = "RGBA"
            mix_base.location = (-280, 120)
            mix_base.inputs["Factor"].default_value = 0.42
            links.new(mix_skin.outputs["Result"], mix_base.inputs["A"])
            links.new(tex_base.outputs["Color"], mix_base.inputs["B"])
            skin_src_socket = mix_base.outputs["Result"]
        else:
            skin_src_socket = mix_skin.outputs["Result"]

        # Zona malar / nariz / orejas (rubor cálido natural, Z ~ 115..123, frente Y > 1.5)
        ao = nodes.new("ShaderNodeAmbientOcclusion")
        ao.location = (-480, 320)
        ao.samples = 16
        ao.inputs["Distance"].default_value = 1.8
        links.new(skin_src_socket, ao.inputs["Color"])

        # Oscurecer sutilmente surcos con AO
        ramp_ao = nodes.new("ShaderNodeValToRGB")
        ramp_ao.location = (-240, 320)
        ramp_ao.color_ramp.elements[0].position = 0.25
        ramp_ao.color_ramp.elements[0].color = (0.58, 0.35, 0.28, 1.0)
        ramp_ao.color_ramp.elements[1].position = 0.92
        ramp_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])

        mul_ao = nodes.new("ShaderNodeMix")
        mul_ao.data_type = "RGBA"
        mul_ao.blend_type = "MULTIPLY"
        mul_ao.location = (60, 180)
        mul_ao.inputs["Factor"].default_value = 0.72
        links.new(skin_src_socket, mul_ao.inputs["A"])
        links.new(ramp_ao.outputs["Color"], mul_ao.inputs["B"])

        # Pintar rubor facial realista y tono labial usando atributos de vértice (Col_SkinZones)
        attr_zone = nodes.new("ShaderNodeAttribute")
        attr_zone.location = (-480, -140)
        attr_zone.attribute_name = "Col_Rosy"
        mix_rosy = nodes.new("ShaderNodeMix")
        mix_rosy.data_type = "RGBA"
        mix_rosy.location = (280, 180)
        mix_rosy.inputs["B"].default_value = (0.58, 0.22, 0.17, 1.0)
        links.new(attr_zone.outputs["Fac"], mix_rosy.inputs["Factor"])
        links.new(mul_ao.outputs["Result"], mix_rosy.inputs["A"])

        # Micro-variación de tonos por poros en Albedo
        mul_pores = nodes.new("ShaderNodeMix")
        mul_pores.data_type = "RGBA"
        mul_pores.location = (440, 140)
        mul_pores.inputs["Factor"].default_value = 0.08
        mul_pores.inputs["B"].default_value = (0.34, 0.19, 0.14, 1.0)
        links.new(noise_pores.outputs["Fac"], mul_pores.inputs["Factor"])
        # Mantener factor muy sutil mediante MapRange
        mr_pore = nodes.new("ShaderNodeMapRange")
        mr_pore.location = (-240, -320)
        mr_pore.inputs["From Min"].default_value = 0.35
        mr_pore.inputs["From Max"].default_value = 0.70
        mr_pore.inputs["To Min"].default_value = 0.0
        mr_pore.inputs["To Max"].default_value = 0.12
        links.new(noise_pores.outputs["Fac"], mr_pore.inputs["Value"])
        links.new(mr_pore.outputs["Result"], mul_pores.inputs["Factor"])
        links.new(mix_rosy.outputs["Result"], mul_pores.inputs["A"])
        links.new(mul_pores.outputs["Result"], bsdf.inputs["Base Color"])

        # Roughness map anatómico (punta nariz y frente más satinadas, mejillas/cuello más mates)
        attr_rough = nodes.new("ShaderNodeAttribute")
        attr_rough.location = (-240, -520)
        attr_rough.attribute_name = "Col_Rough"
        mr_rough = nodes.new("ShaderNodeMapRange")
        mr_rough.location = (60, -460)
        mr_rough.inputs["From Min"].default_value = 0.0
        mr_rough.inputs["From Max"].default_value = 1.0
        mr_rough.inputs["To Min"].default_value = 0.42
        mr_rough.inputs["To Max"].default_value = 0.76
        links.new(attr_rough.outputs["Fac"], mr_rough.inputs["Value"])
        links.new(mr_rough.outputs["Result"], bsdf.inputs["Roughness"])

        # Bump fino de poros de piel
        bump = nodes.new("ShaderNodeBump")
        bump.location = (380, -340)
        bump.inputs["Strength"].default_value = 0.22
        bump.inputs["Distance"].default_value = 0.04
        links.new(noise_pores.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        return mat

    if phase == "bake":
        clear_scene()
        setup_cycles_optix(samples=32)

        # ------------------------------------------------------------------
        # 1. CREAR MANIQUÍ CORPULENTO COMPLETO EN MPFB2 (CC0)
        # ------------------------------------------------------------------
        macro = {
            "gender": 1.0,
            "age": 0.90,
            "weight": 0.90,
            "muscle": 0.46,
            "proportions": 0.60,
            "height": 0.56,
            "cupsize": 0.5,
            "firmness": 0.5,
            "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0},
        }
        hum = HumanService.create_human(
            mask_helpers=False,
            detailed_helpers=False,
            extra_vertex_groups=True,
            scale=0.1,
            macro_detail_dict=macro,
        )
        tdir = Path(LocationService.get_mpfb_data("targets"))
        targets = [
            ("head/head-fat-incr.target.gz", 0.75),
            ("head/head-age-incr.target.gz", 0.85),
            ("head/head-round.target.gz", 0.45),
            ("cheek/l-cheek-volume-incr.target.gz", 0.78),
            ("cheek/r-cheek-volume-incr.target.gz", 0.78),
            ("cheek/l-cheek-bones-incr.target.gz", 0.50),
            ("cheek/r-cheek-bones-incr.target.gz", 0.50),
            ("nose/nose-volume-incr.target.gz", 0.55),
            ("nose/nose-point-width-incr.target.gz", 0.58),
            ("nose/nose-width1-incr.target.gz", 0.42),
            ("nose/nose-width2-incr.target.gz", 0.48),
            ("nose/nose-width3-incr.target.gz", 0.45),
            ("eyes/l-eye-bag-incr.target.gz", 0.72),
            ("eyes/r-eye-bag-incr.target.gz", 0.72),
            ("mouth/mouth-angles-up.target.gz", 0.55),
            ("mouth/mouth-laugh-lines-out.target.gz", 0.65),
            ("chin/chin-width-incr.target.gz", 0.55),
            ("chin/chin-bones-incr.target.gz", 0.45),
            ("stomach/stomach-pregnant-incr.target.gz", 0.46),
            ("torso/measure-waist-circ-incr.target.gz", 0.60),
            ("torso/measure-bust-circ-incr.target.gz", 0.45),
        ]
        for rel, wval in targets:
            TargetService.load_target(hum, str(tdir / rel), weight=wval)
        TargetService.bake_targets(hum)

        # Eliminar vértices ocultos HelperGeometry/JointCubes conservando únicamente la anatomía humana real
        vg_help = hum.vertex_groups.get("HelperGeometry")
        vg_jc = hum.vertex_groups.get("JointCubes")
        help_idx = {vg.index for vg in (vg_help, vg_jc) if vg is not None}
        bpy.context.view_layer.objects.active = hum
        bm = bmesh.new()
        bm.from_mesh(hum.data)
        dlayer = bm.verts.layers.deform.active
        del_verts = [v for v in bm.verts if any(gid in help_idx and w > 0.5 for gid, w in v[dlayer].items())]
        bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
        bm.normal_update()
        bm.to_mesh(hum.data)
        bm.free()
        hum.data.update()

        # Rotar +180° Z para mirar hacia +Y (convención Fallout 4) y escalar a altura exacta FO4 (0 .. 129.15)
        hum.name = "Santa_MPFB2_Body_Full"
        hum.rotation_euler = Euler((0.0, 0.0, math.pi), "XYZ")
        bpy.ops.object.select_all(action="DESELECT")
        hum.select_set(True)
        bpy.context.view_layer.objects.active = hum
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

        zs = [v.co.z for v in hum.data.vertices]
        z_min, z_max = min(zs), max(zs)
        sc = 129.15 / (z_max - z_min)
        for v in hum.data.vertices:
            v.co.x *= sc
            v.co.y *= sc
            v.co.z = (v.co.z - z_min) * sc
        hum.data.update()

        # Material de arcilla cálida para la comparativa corporal
        mat_body = bpy.data.materials.new("MPFB2_Body_Clay")
        mat_body.use_nodes = True
        bsdf_b = mat_body.node_tree.nodes["Principled BSDF"]
        bsdf_b.inputs["Base Color"].default_value = (0.58, 0.42, 0.34, 1.0)
        bsdf_b.inputs["Roughness"].default_value = 0.55
        hum.data.materials.clear()
        hum.data.materials.append(mat_body)

        # ------------------------------------------------------------------
        # 2. IMPORTAR MaleHeadHuman (1696v), CONFORMAR A MPFB2 EN COORDS MUNDO
        #    Y DERIVAR Santa_HighPoly_Head DIRECTAMENTE DESDE MaleHeadHuman
        # ------------------------------------------------------------------
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = None
        before_objs = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(
            filepath=str(REF_VANILLA_DIR / "mayormcdonough_face.nif"),
            import_cutpoints=False,
            import_tris=False,
        )
        imported = set(bpy.data.objects) - before_objs
        for o in list(imported):
            if "Beard" in o.name or "HairMale" in o.name:
                bpy.data.objects.remove(o, do_unlink=True)

        mh = bpy.data.objects["MaleHeadHuman"]
        assert len(mh.data.vertices) == 1696, f"MaleHeadHuman debe tener 1696 verts, tiene {len(mh.data.vertices)}"
        eye_obj = bpy.data.objects["MaleEyesHumanHazel"]

        # Hitos en coordenadas MUNDO de MaleHeadHuman
        eye_pts = [eye_obj.matrix_world @ v.co for v in eye_obj.data.vertices]
        mh_eye_y = sum(p.y for p in eye_pts) / len(eye_pts)
        mh_eye_z = sum(p.z for p in eye_pts) / len(eye_pts)
        mh_pts = [mh.matrix_world @ v.co for v in mh.data.vertices]
        mh_top_z = max(p.z for p in mh_pts)
        mh_front_y = max(p.y for p in mh_pts)
        mh_half_w = 0.5 * (max(p.x for p in mh_pts) - min(p.x for p in mh_pts))

        # Duplicar cuerpo MPFB2 como guía volumétrica temporal (Z >= 103.5) alineada a MaleHeadHuman
        hp_guide = hum.copy()
        hp_guide.data = hum.data.copy()
        hp_guide.name = "Santa_MPFB2_HeadGuide"
        bpy.context.scene.collection.objects.link(hp_guide)
        bm_hp = bmesh.new()
        bm_hp.from_mesh(hp_guide.data)
        del_low = [v for v in bm_hp.verts if v.co.z < 103.5]
        bmesh.ops.delete(bm_hp, geom=del_low, context="VERTS")
        bm_hp.normal_update()
        bm_hp.to_mesh(hp_guide.data)
        bm_hp.free()
        hp_guide.data.update()

        hp_pts = [v.co for v in hp_guide.data.vertices]
        hp_top_z = max(p.z for p in hp_pts)
        hp_front_y = max(p.y for p in hp_pts)
        hp_face_pts = [p for p in hp_pts if p.z > 113.0 and abs(p.x) < 9.0]
        hp_half_w = 0.5 * (max(p.x for p in hp_face_pts) - min(p.x for p in hp_face_pts))
        sx_h = (mh_half_w / max(1e-4, hp_half_w)) * 1.03
        for v in hp_guide.data.vertices:
            v.co.x *= sx_h
            v.co.y = (v.co.y - hp_front_y) * sx_h + mh_front_y
            v.co.z = (v.co.z - hp_top_z) * sx_h + mh_top_z
        hp_guide.data.update()

        # Conformar MaleHeadHuman (1696v) en COORDENADAS MUNDO manteniendo 100% cuello/ojos/boca
        kd_guide = KDTree(len(hp_guide.data.vertices))
        for i_k, hv in enumerate(hp_guide.data.vertices):
            kd_guide.insert(hv.co, i_k)
        kd_guide.balance()

        mh_inv = mh.matrix_world.inverted()
        for v in mh.data.vertices:
            wco = mh.matrix_world @ v.co
            ax = abs(wco.x)

            # Apertura amable del párpado superior sobre ojos (en espacio MUNDO real!)
            if wco.y > 5.0 and 123.35 <= wco.z <= 124.25 and 1.15 <= ax <= 3.15:
                lid_w = math.exp(-(((ax - 2.12) / 0.72) ** 2 + ((wco.z - 123.70) / 0.30) ** 2))
                wco.z += 0.22 * lid_w
                wco.y += 0.08 * lid_w

            # Máscara protectora estricta mundo: cuello (Z<=110.5), ojos (párpado sup e inf intacto), boca, orejas
            neck_keep = smooth01((wco.z - 110.5) / 2.8)
            eye_dist = math.hypot((ax - 2.12) / 1.35, (wco.z - mh_eye_z) / 1.15)
            eye_keep = smooth01((eye_dist - 1.05) / 0.75)
            mouth_dist = math.hypot(ax / 2.25, (wco.z - 118.45) / 0.95)
            mouth_keep = smooth01((mouth_dist - 1.05) / 0.65)
            nose_nostril_keep = smooth01((math.hypot((ax - 0.55) / 0.75, (wco.z - 120.75) / 0.75) - 0.95) / 0.65)
            ear_keep = 1.0 - smooth01((ax - 5.0) / 0.8) * smooth01((5.5 - wco.y) / 2.5)
            w_proj = neck_keep * eye_keep * mouth_keep * nose_nostril_keep * ear_keep

            if w_proj > 0.02:
                co_hit, _, _ = kd_guide.find(wco)
                wco = wco.lerp(co_hit, 0.36 * w_proj)

            # Volumen cálido bonachón en mejillas, pómulos, papada y punta nasal (con transición lateral suave)
            w_cheek = math.exp(-(((ax - 3.15) / 1.75) ** 2 + ((wco.z - 120.0) / 2.0) ** 2)) * neck_keep * eye_keep * mouth_keep
            w_jowl = math.exp(-(((wco.z - 115.6) / 2.1) ** 2 + ((wco.y - 4.4) / 2.6) ** 2)) * math.exp(-((ax / 4.4) ** 2)) * neck_keep * mouth_keep
            w_nose_tip = math.exp(-(((ax) / 0.90) ** 2 + ((wco.z - 121.2) / 0.85) ** 2)) * (1.0 if wco.y > 7.2 else 0.0)
            wco.x += math.copysign(0.38 * w_cheek + 0.28 * w_jowl, wco.x) if ax > 0.35 else 0.0
            wco.y += 0.36 * w_cheek + 0.30 * w_jowl + 0.16 * w_nose_tip
            wco.z -= 0.20 * w_jowl

            v.co = mh_inv @ wco
        mh.data.update()
        assert len(mh.data.vertices) == 1696

        # Eliminar guía MPFB2 temporal tras transferir su volumen a MaleHeadHuman
        bpy.data.objects.remove(hp_guide, do_unlink=True)

        # Crear Santa_HighPoly_Head como copia subdividida (Subsurf 3 = ~100k quads, ZERO huecos internos!)
        hp = mh.copy()
        hp.data = mh.data.copy()
        hp.name = "Santa_HighPoly_Head"
        bpy.context.scene.collection.objects.link(hp)
        bpy.ops.object.select_all(action="DESELECT")
        hp.select_set(True)
        bpy.context.view_layer.objects.active = hp
        sub = hp.modifiers.new("Subsurf", "SUBSURF")
        sub.levels = 3
        sub.render_levels = 3
        bpy.ops.object.modifier_apply(modifier=sub.name)

        # Escultura anatómica de alta frecuencia EN COORDENADAS MUNDO (wco = hp.matrix_world @ v.co)
        col_rosy = hp.data.color_attributes.new(name="Col_Rosy", type="FLOAT_COLOR", domain="POINT")
        col_rough = hp.data.color_attributes.new(name="Col_Rough", type="FLOAT_COLOR", domain="POINT")
        hp_inv = hp.matrix_world.inverted()
        for idx, v in enumerate(hp.data.vertices):
            wco = hp.matrix_world @ v.co
            x, y, z = wco.x, wco.y, wco.z
            ax = abs(x)
            disp = 0.0

            # 1) 3 arrugas frontales horizontales cálidas (frente Z=125.0..127.6, Y>4.2) — suaves sin autocolisión
            if z > 124.8 and y > 4.2 and ax < 3.8:
                f_mask = math.exp(-((ax / 2.9) ** 2)) * smooth01((y - 4.2) / 1.5)
                for fz in (125.45, 126.25, 127.05):
                    w_line = math.exp(-(((z - fz) / 0.19) ** 2))
                    disp -= 0.048 * w_line * f_mask

            # 2) Patas de gallo suaves alejadas de comisura palpebral + bolsas cálidas bajo los ojos
            if y > 4.2 and 121.6 <= z <= 124.6 and 1.1 <= ax <= 4.7:
                for ang_d in (-0.34, 0.0, 0.36):
                    px, pz = 3.65, 123.45
                    u_dir = (ax - px) * math.cos(ang_d) + (z - pz) * math.sin(ang_d)
                    v_dir = -(ax - px) * math.sin(ang_d) + (z - pz) * math.cos(ang_d)
                    if 0.0 <= u_dir <= 1.25:
                        disp -= 0.016 * math.exp(-((v_dir / 0.22) ** 2)) * smooth01(u_dir / 0.28) * smooth01((1.25 - u_dir) / 0.35)
                bag = math.exp(-(((ax - 2.08) / 0.90) ** 2 + ((z - 122.40) / 0.34) ** 2)) * smooth01((y - 5.2) / 1.0)
                disp += 0.065 * bag

            # 3) Surcos nasolabiales amables (gradiente suave >= 0.32u para cero autocolisión)
            if y > 4.5 and 117.4 <= z <= 121.8 and 0.8 <= ax <= 3.5:
                t_nl = (121.3 - z) / 3.4
                if 0.0 <= t_nl <= 1.0:
                    line_x = 1.08 + 1.12 * t_nl
                    d_nl = abs(ax - line_x)
                    crease = math.exp(-((d_nl / 0.32) ** 2)) * math.sin(t_nl * math.pi)
                    cheek_bulge = math.exp(-(((d_nl - 0.65) / 0.55) ** 2)) * (1.0 if ax > line_x else 0.0) * math.sin(t_nl * math.pi)
                    disp -= 0.042 * crease
                    disp += 0.055 * cheek_bulge

            # 4) Poros multi-octava sutiles en nariz y mejillas
            if y > 4.5 and 115.5 <= z <= 126.8:
                pore_mask = math.exp(-(((ax - 1.7) / 2.8) ** 2 + ((z - 121.4) / 3.8) ** 2))
                eye_prot = smooth01((math.hypot((ax - 2.12) / 1.15, (z - 123.51) / 0.85) - 0.9) / 0.6)
                n_val = noise.noise(Vector((x * 5.5, y * 5.5, z * 5.5))) * 0.65 + noise.noise(Vector((x * 12.0, y * 12.0, z * 12.0))) * 0.35
                disp += 0.016 * n_val * pore_mask * eye_prot

            if abs(disp) > 1e-5:
                wco += (hp.matrix_world.to_3x3() @ v.normal).normalized() * disp
                v.co = hp_inv @ wco

            cheek_rosy = math.exp(-(((ax - 2.60) / 1.40) ** 2 + ((z - 120.7) / 1.40) ** 2)) * smooth01((y - 4.4) / 1.8)
            nose_rosy = math.exp(-(((ax) / 0.85) ** 2 + ((z - 121.2) / 1.05) ** 2)) * smooth01((y - 6.8) / 1.2)
            lip_rosy = math.exp(-(((ax) / 1.40) ** 2 + ((z - 118.45) / 0.38) ** 2)) * smooth01((y - 6.4) / 1.0)
            rosy_f = min(1.0, 0.56 * cheek_rosy + 0.50 * nose_rosy + 0.65 * lip_rosy)
            col_rosy.data[idx].color = (rosy_f, rosy_f, rosy_f, 1.0)

            nose_shine = math.exp(-(((ax) / 0.8) ** 2 + ((z - 121.3) / 1.0) ** 2)) * smooth01((y - 6.8) / 1.0)
            forehead_shine = math.exp(-(((ax) / 2.6) ** 2 + ((z - 126.3) / 1.3) ** 2)) * smooth01((y - 5.2) / 1.2)
            rough_f = max(0.0, min(1.0, 0.68 - 0.42 * nose_shine - 0.32 * forehead_shine - 0.25 * lip_rosy))
            col_rough.data[idx].color = (rough_f, rough_f, rough_f, 1.0)

        hp.data.update()
        # Suavizado ligero para asegurar cero autocolisión en surcos horneados
        sm_mod = hp.modifiers.new("GentleSmooth", "SMOOTH")
        sm_mod.factor = 0.28
        sm_mod.iterations = 2
        bpy.ops.object.modifier_apply(modifier=sm_mod.name)
        for p in hp.data.polygons:
            p.use_smooth = True
        hp.data.materials.clear()
        hp.data.materials.append(build_highpoly_skin_material())

        # ------------------------------------------------------------------
        # 4. HORNEAR MAPAS 1K EN CYCLES OPTIX (topología y UV 100% emparejados)
        # ------------------------------------------------------------------
        img_d = bpy.data.images.new("Bake_Diffuse", width=1024, height=1024)
        img_n = bpy.data.images.new("Bake_Normal", width=1024, height=1024, float_buffer=True)
        img_n.colorspace_settings.name = "Non-Color"
        img_r = bpy.data.images.new("Bake_Rough", width=512, height=512)
        img_r.colorspace_settings.name = "Non-Color"

        bake_mat = bpy.data.materials.new("MH_Bake_Target")
        bake_mat.use_nodes = True
        bnt = bake_mat.node_tree
        tex_node = bnt.nodes.new("ShaderNodeTexImage")
        tex_node.select = True
        bnt.nodes.active = tex_node
        mh.data.materials.clear()
        mh.data.materials.append(bake_mat)

        hum.hide_render = True
        for o in bpy.data.objects:
            if o not in (hp, mh):
                o.hide_render = True
        bpy.ops.object.select_all(action="DESELECT")
        hp.select_set(True)
        mh.select_set(True)
        bpy.context.view_layer.objects.active = mh

        scene = bpy.context.scene
        scene.render.bake.use_selected_to_active = True
        scene.render.bake.cage_extrusion = 0.45
        scene.render.bake.max_ray_distance = 1.25
        scene.render.bake.margin = 16
        scene.render.bake.use_pass_direct = False
        scene.render.bake.use_pass_indirect = False
        scene.render.bake.use_pass_color = True

        # Bake Diffuse
        tex_node.image = img_d
        bpy.ops.object.bake(type="DIFFUSE")
        img_d.filepath_raw = str(ITER1_DIR / "santa_iter1_d_raw.png")
        img_d.file_format = "PNG"
        img_d.save()

        # Bake Tangent Normal (OpenGL +X,+Y,+Z)
        tex_node.image = img_n
        scene.render.bake.normal_space = "TANGENT"
        scene.render.bake.normal_r = "POS_X"
        scene.render.bake.normal_g = "POS_Y"
        scene.render.bake.normal_b = "POS_Z"
        bpy.ops.object.bake(type="NORMAL")
        img_n.filepath_raw = str(ITER1_DIR / "santa_iter1_msn_raw.png")
        img_n.file_format = "PNG"
        img_n.save()

        # Bake Roughness
        tex_node.image = img_r
        bpy.ops.object.bake(type="ROUGHNESS")
        img_r.filepath_raw = str(ITER1_DIR / "santa_iter1_rough_raw.png")
        img_r.file_format = "PNG"
        img_r.save()

        # Guardar progreso antes de postprocesar texturas en Python
        bpy.ops.wm.save_as_mainfile(filepath=str(ITER1_DIR / "santa_master_iter1.blend"))
        print("[Blender Bake] Horneado Cycles OptiX completado.")
        return

    # ------------------------------------------------------------------
    # FASE RENDER DE AUDITORÍA VISUAL CON LOS MAPAS YA POST-PROCESADOS
    # ------------------------------------------------------------------
    clear_scene()
    bpy.ops.wm.open_mainfile(filepath=str(ITER1_DIR / "santa_master_iter1.blend"))
    setup_cycles_optix(samples=64)

    scene = bpy.context.scene
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 600
    world = bpy.data.worlds.new("StudioWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.18, 0.195, 0.215, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    # Iluminación de estudio 3 puntos neutra
    def add_light(name, ltype, loc, rot_deg, energy, size=1.0, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "size"):
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        scene.collection.objects.link(lo)
        return lo

    add_light("KeyLight", "AREA", (55.0, 125.0, 165.0), (58.0, 0.0, 155.0), 42000.0, size=55.0, color=(1.0, 0.96, 0.91))
    add_light("FillLight", "AREA", (-75.0, 95.0, 130.0), (75.0, 0.0, -142.0), 16000.0, size=70.0, color=(0.88, 0.93, 1.0))
    add_light("RimLight", "AREA", (-15.0, -90.0, 160.0), (-62.0, 0.0, 15.0), 22000.0, size=45.0, color=(0.95, 0.97, 1.0))

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_data.lens = 68.0
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def look_at(loc, target, lens=68.0):
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # Aplicar mapas horneados limpios a MaleHeadHuman + nuevo ojo azul celeste
    mh = bpy.data.objects["MaleHeadHuman"]
    hp = bpy.data.objects["Santa_HighPoly_Head"]
    hum = bpy.data.objects["Santa_MPFB2_Body_Full"]

    mat_mh = bpy.data.materials.new("MH_Evaluated_PBR")
    mat_mh.use_nodes = True
    mnt = mat_mh.node_tree
    mn = mnt.nodes
    ml = mnt.links
    bsdf_m = mn["Principled BSDF"]
    if "Subsurface Weight" in bsdf_m.inputs:
        bsdf_m.inputs["Subsurface Weight"].default_value = 0.14
    if "Specular IOR Level" in bsdf_m.inputs:
        bsdf_m.inputs["Specular IOR Level"].default_value = 0.45

    tex_d = mn.new("ShaderNodeTexImage")
    tex_d.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_d.png"))
    ml.new(tex_d.outputs["Color"], bsdf_m.inputs["Base Color"])

    tex_n = mn.new("ShaderNodeTexImage")
    tex_n.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_msn_render.png"))
    tex_n.image.colorspace_settings.name = "Non-Color"
    nmap = mn.new("ShaderNodeNormalMap")
    nmap.space = "TANGENT"
    nmap.inputs["Strength"].default_value = 1.0
    ml.new(tex_n.outputs["Color"], nmap.inputs["Color"])
    ml.new(nmap.outputs["Normal"], bsdf_m.inputs["Normal"])

    tex_r = mn.new("ShaderNodeTexImage")
    tex_r.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_rough_raw.png"))
    tex_r.image.colorspace_settings.name = "Non-Color"
    mr = mn.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.42
    mr.inputs["To Max"].default_value = 0.78
    ml.new(tex_r.outputs["Color"], mr.inputs["Value"])
    ml.new(mr.outputs["Result"], bsdf_m.inputs["Roughness"])

    mh.data.materials.clear()
    mh.data.materials.append(mat_mh)
    rear_obj = bpy.data.objects.get("MaleHeadHumanRearTEMP")
    if rear_obj:
        rear_mat = bpy.data.materials.new("Santa_RearHead_PBR")
        rear_mat.use_nodes = True
        rbs = rear_mat.node_tree.nodes["Principled BSDF"]
        rbs.inputs["Base Color"].default_value = (0.48, 0.31, 0.24, 1.0)
        rbs.inputs["Roughness"].default_value = 0.72
        rear_obj.data.materials.clear()
        rear_obj.data.materials.append(rear_mat)

    # Material ojo azul limpio para MaleEyesHumanHazel y MaleEyesHumanLashes
    eye_img = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_eye_blue.png"))
    eye_mat = bpy.data.materials.new("Santa_EyeBlue_PBR")
    eye_mat.use_nodes = True
    eb = eye_mat.node_tree.nodes["Principled BSDF"]
    eb.inputs["Roughness"].default_value = 0.08
    eb.inputs["Coat Weight"].default_value = 0.85 if "Coat Weight" in eb.inputs else 0.0
    etex = eye_mat.node_tree.nodes.new("ShaderNodeTexImage")
    etex.image = eye_img
    eye_mat.node_tree.links.new(etex.outputs["Color"], eb.inputs["Base Color"])
    for ename in ("MaleEyesHumanHazel",):
        eo = bpy.data.objects.get(ename)
        if eo:
            eo.data.materials.clear()
            eo.data.materials.append(eye_mat)

    lash_obj = bpy.data.objects.get("MaleEyesHumanLashes")
    if lash_obj:
        lmat = bpy.data.materials.new("Santa_Lashes")
        lmat.use_nodes = True
        lbs = lmat.node_tree.nodes["Principled BSDF"]
        lbs.inputs["Base Color"].default_value = (0.52, 0.50, 0.48, 1.0)
        lbs.inputs["Roughness"].default_value = 0.65
        ltex = lmat.node_tree.nodes.new("ShaderNodeTexImage")
        ltex.image = eye_img
        lmat.node_tree.links.new(ltex.outputs["Alpha"], lbs.inputs["Alpha"])
        lash_obj.data.materials.clear()
        lash_obj.data.materials.append(lmat)

    mouth_obj = bpy.data.objects.get("MaleMouthHumanoidDefault")
    if mouth_obj:
        mmat = bpy.data.materials.new("Santa_Mouth")
        mmat.use_nodes = True
        mbs = mmat.node_tree.nodes["Principled BSDF"]
        mbs.inputs["Base Color"].default_value = (0.35, 0.14, 0.13, 1.0)
        mbs.inputs["Roughness"].default_value = 0.35
        mouth_obj.data.materials.clear()
        mouth_obj.data.materials.append(mmat)

    # Importar VTSalesman solo para comparación corporal lado a lado en Panel 1
    before_vt = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(filepath=str(REF_VANILLA_DIR / "vtsalesman_m.nif"), import_cutpoints=False, import_tris=False)
    vt_objs = [o for o in (set(bpy.data.objects) - before_vt) if o.type == "MESH"]
    for o in vt_objs:
        o.location.x = -55.0
        o.hide_render = True

    def show_only(visible_objs):
        vis_set = set(visible_objs)
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = (o not in vis_set)

    # Panel 1: Silueta Corporal (VTSalesman antiguo en -X vs MPFB2 Santa frontal en +0 y perfil en +60)
    hum_prof = hum.copy()
    hum_prof.data = hum.data.copy()
    hum_prof.location = (64.0, 0.0, 0.0)
    hum_prof.rotation_euler = (0.0, 0.0, -math.pi * 0.5)
    scene.collection.objects.link(hum_prof)

    hum.location = (8.0, 0.0, 0.0)
    show_only(vt_objs + [hum, hum_prof])
    look_at((5.0, 395.0, 68.0), (5.0, 0.0, 64.0), lens=50.0)
    scene.render.filepath = str(ITER1_DIR / "panel_body.png")
    bpy.ops.render.render(write_still=True)

    # Panel 2: Cabeza High-Poly Esculpida (3/4, cabeza entera con margen superior)
    bpy.data.objects.remove(hum_prof, do_unlink=True)
    hum.location = (0.0, 0.0, 0.0)
    show_only([hp])
    look_at((32.0, 52.0, 124.0), (0.0, 2.0, 120.5), lens=72.0)
    scene.render.filepath = str(ITER1_DIR / "panel_highpoly.png")
    bpy.ops.render.render(write_still=True)

    # Panel 3: MaleHeadHuman (1696v) + Mapas Horneados (Frontal)
    fo4_group = [o for o in (mh, bpy.data.objects.get("MaleEyesHumanHazel"), bpy.data.objects.get("MaleEyesHumanLashes"), bpy.data.objects.get("MaleMouthHumanoidDefault"), bpy.data.objects.get("MaleHeadHumanRearTEMP")) if o]
    show_only(fo4_group)
    look_at((0.0, 60.0, 121.5), (0.0, 2.0, 120.5), lens=72.0)
    scene.render.filepath = str(ITER1_DIR / "panel_fo4_front.png")
    bpy.ops.render.render(write_still=True)

    # Panel 4: MaleHeadHuman (1696v) + Mapas Horneados (3/4, ángulo de referencia)
    look_at((32.0, 52.0, 124.0), (0.0, 2.0, 120.5), lens=72.0)
    scene.render.filepath = str(ITER1_DIR / "panel_fo4_34.png")
    bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=str(ITER1_DIR / "santa_master_iter1.blend"))
    print("[Blender Render] 4 paneles de auditoría renderizados.")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    ITER1_DIR.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    Image.open(REF_NPC_DIR / "00002F08_d.DDS").convert("RGBA").save(ITER1_DIR / "base_00002F08_d.png")
    build_eye_blue_texture(ITER1_DIR / "santa_iter1_eye_blue.png")

    script_p = str(Path(__file__).resolve())
    print("[Iter1] Fase 1/2: MPFB2 + Escultura High-Poly + Cycles OptiX Bake...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=bake"],
        check=True,
    )
    postprocess_baked_textures()

    print("[Iter1] Fase 2/2: Renderizando lámina de auditoría Cycles OptiX...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=render"],
        check=True,
    )
    compose_audit_sheet()


if __name__ == "__main__":
    main()
