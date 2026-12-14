# -*- coding: utf-8 -*-
"""
build_santa_iter2_grooming.py — Iteración 2 del Laboratorio 3D AAA (Blender 5.3 + Cycles OptiX)
Grooming completo de Santa Claus / Nicolás fiel a `assets/santa_3d_lab/santa_concept_sheet.png`:
  1. Hornea un Atlas 2K propio (2048x2048, 8 columnas) en Cycles OptiX a partir de ~2.600 hebras 3D reales:
       - Col 0–1: Núcleo denso de barba ondulada
       - Col 2–3: Ondas exteriores rizadas con hebras sueltas (flyaways)
       - Col 4–5: Transición fina mejillas / patillas / hairline
       - Col 6: Bigote frondoso curvado
       - Col 7: Cejas blancas pobladas
     Exporta `SantaGroom_d.png` (RGBA sin halo), `SantaGroom_n.png` (OpenGL), `SantaGroom_n_dx.png` (DirectX FO4) y `SantaGroom_s.png`.
  2. Construye 6 conjuntos de tarjetas 3D curvadas (`Layered Alpha Hair Cards`, sección en arco para captar luz)
     ancladas con KDTree sobre la cara real `MaleHeadHuman` de `santa_master_iter1.blend`:
       `SantaEyebrows_Cards`, `SantaMustache_Cards`, `SantaBeard_Hairline`, `SantaBeard_Core`, `SantaBeard_Outer`, `SantaSideburns_Hair`.
  3. Renderiza la lámina de auditoría `santa_iter2_audit.png` (Atlas 2K + Frontal + 3/4 + Perfil) y guarda `santa_master_iter2.blend`.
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
ITER1_DIR = LAB_DIR / "iter1"
ITER2_DIR = LAB_DIR / "iter2"
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
ARTIFACT_AUDIT = Path(r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\santa_iter2_audit.png")


def postprocess_groom_atlas() -> None:
    """
    Postprocesa los renders del atlas 2K:
      - Limpia pre-multiplicación / bordes oscuros en `SantaGroom_d.png` (color bleed crema-plateado en fondo alpha=0)
      - Construye `SantaGroom_n.png` (OpenGL) y `SantaGroom_n_dx.png` (DirectX FO4 +X/-Y)
      - Construye `SantaGroom_s.png` (1024x1024 R=Spec, G=Smoothness)
      - Construye panel visual comparativo `panel_atlas.png` (1200x600) sobre fondo oscuro
    """
    import numpy as np
    from PIL import Image, ImageFilter

    raw_d = Image.open(ITER2_DIR / "SantaGroom_d_raw.png").convert("RGBA")
    arr = np.array(raw_d, dtype=np.float32)
    alpha = arr[:, :, 3:4] / 255.0

    # Des-premultiplicar sutilmente bordes y rellenar zonas transparentes con blanco plateado cálido para cero halo oscuro al filtrar
    fill_rgb = np.array([232.0, 229.0, 224.0], dtype=np.float32)[None, None, :]
    # Sin dividir por alpha (evita amplificar motas de color del denoiser en bordes finos)
    lum_c = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    white_v = np.clip((lum_c - 55.0) * 1.12 + 178.0, 152.0, 248.0)
    rgb_clean = np.stack(
        [
            np.clip(white_v + 3.0, 0.0, 255.0),
            np.clip(white_v + 1.0, 0.0, 255.0),
            np.clip(white_v - 4.0, 0.0, 255.0),
        ],
        axis=2,
    )
    mix_a = np.clip((alpha - 0.10) * 2.5, 0.0, 1.0)
    rgb_clean = rgb_clean * mix_a + fill_rgb * (1.0 - mix_a)
    out_d = np.concatenate([np.clip(rgb_clean, 0, 255), arr[:, :, 3:4]], axis=2).astype(np.uint8)
    d_im = Image.fromarray(out_d, mode="RGBA")
    d_im.save(ITER2_DIR / "SantaGroom_d.png")
    print(f"[Atlas Post] Guardado {ITER2_DIR / 'SantaGroom_d.png'} ({d_im.size})")

    # Normales
    raw_n = Image.open(ITER2_DIR / "SantaGroom_n_raw.png").convert("RGB")
    n_arr = np.array(raw_n, dtype=np.float32)
    # Donde alpha == 0, forzar normal plana (128, 128, 255)
    bg_n = np.array([128.0, 128.0, 255.0], dtype=np.float32)[None, None, :]
    n_mix = n_arr * np.clip(alpha * 1.4, 0.0, 1.0) + bg_n * (1.0 - np.clip(alpha * 1.4, 0.0, 1.0))
    n_ogl_im = Image.fromarray(np.clip(n_mix, 0, 255).astype(np.uint8), mode="RGB")
    n_ogl_im.save(ITER2_DIR / "SantaGroom_n.png")

    n_dx = n_mix.copy()
    n_dx[:, :, 1] = 255.0 - n_dx[:, :, 1]
    Image.fromarray(np.clip(n_dx, 0, 255).astype(np.uint8), mode="RGB").save(ITER2_DIR / "SantaGroom_n_dx.png")
    print(f"[Atlas Post] Guardados SantaGroom_n.png (OpenGL) y SantaGroom_n_dx.png (DirectX)")

    # Specular / Smoothness (1024x1024)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    a1 = alpha[:, :, 0]
    spec = np.clip((38.0 + 48.0 * lum) * np.clip(a1 * 1.2, 0.0, 1.0), 12.0, 96.0)
    smooth = np.clip((52.0 + 62.0 * lum) * np.clip(a1 * 1.2, 0.0, 1.0), 18.0, 128.0)
    s_arr = np.stack([spec, smooth, np.zeros_like(spec), np.full_like(spec, 255.0)], axis=2).astype(np.uint8)
    Image.fromarray(s_arr, mode="RGBA").resize((1024, 1024), Image.Resampling.LANCZOS).save(ITER2_DIR / "SantaGroom_s.png")
    print(f"[Atlas Post] Guardado {ITER2_DIR / 'SantaGroom_s.png'}")

    # Panel 1 (1200x600): Albedo sobre fondo oscuro + Normal lado a lado con líneas de guía de las 8 columnas
    from PIL import ImageDraw

    p_panel = Image.new("RGB", (1200, 600), (24, 28, 34))
    bg_dark = Image.new("RGBA", (2048, 2048), (28, 32, 38, 255))
    comp_d = Image.alpha_composite(bg_dark, d_im).convert("RGB").resize((580, 580), Image.Resampling.LANCZOS)
    comp_n = n_ogl_im.resize((580, 580), Image.Resampling.LANCZOS)
    p_panel.paste(comp_d, (15, 10))
    p_panel.paste(comp_n, (605, 10))
    dr = ImageDraw.Draw(p_panel)
    for col in range(1, 8):
        x_d = 15 + int(col * 580 / 8)
        x_n = 605 + int(col * 580 / 8)
        dr.line([(x_d, 10), (x_d, 590)], fill=(70, 82, 96), width=1)
        dr.line([(x_n, 10), (x_n, 590)], fill=(70, 82, 96), width=1)
    p_panel.save(ITER2_DIR / "panel_atlas.png")


def compose_audit_sheet() -> None:
    from PIL import Image, ImageDraw

    panels = [
        ("1. ATLAS 2K HORNEADO DESDE CURVAS 3D (Albedo/Alpha + Normal)", ITER2_DIR / "panel_atlas.png"),
        ("2. ROSTRO + CEJAS + BIGOTE + BARBA MULTICAPA (Frontal)", ITER2_DIR / "panel_front.png"),
        ("3. RETRATO 3/4 (Comparativa directa con Concept Sheet)", ITER2_DIR / "panel_34.png"),
        ("4. PERFIL LATERAL (Transicion mejilla, patillas y caida natural)", ITER2_DIR / "panel_profile.png"),
    ]
    W, H = 2400, 1200
    canvas = Image.new("RGB", (W, H), (55, 58, 64))
    draw = ImageDraw.Draw(canvas)
    slots = [(0, 0), (1200, 0), (0, 600), (1200, 600)]
    for (title, path), (sx, sy) in zip(panels, slots):
        im = Image.open(path).convert("RGB").resize((1200, 600), Image.Resampling.LANCZOS)
        canvas.paste(im, (sx, sy))
        draw.rectangle([sx + 16, sy + 14, sx + 810, sy + 48], fill=(24, 28, 34))
        draw.text((sx + 28, sy + 24), title, fill=(240, 235, 225))
    draw.line([(1200, 0), (1200, H)], fill=(30, 32, 36), width=4)
    draw.line([(0, 600), (W, 600)], fill=(30, 32, 36), width=4)

    out_lab = ITER2_DIR / "santa_iter2_audit.png"
    canvas.save(out_lab)
    shutil.copy2(out_lab, ARTIFACT_AUDIT)
    print(f"[Audit Iter2] Lámina guardada en {out_lab} y {ARTIFACT_AUDIT}")


def run_blender_worker() -> None:
    import bmesh
    import bpy
    from mathutils import Euler, Vector
    from mathutils.kdtree import KDTree

    phase = "atlas"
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

    def setup_cycles_optix(samples: int = 64, transparent_bounces: int = 24) -> None:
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
    # FASE A: GENERAR Y HORNEAR ATLAS 2K DE MECHONES DESDE HEBRAS 3D REALES
    # ==========================================================================
    if phase == "atlas":
        clear_scene()
        setup_cycles_optix(samples=64, transparent_bounces=12)
        scene = bpy.context.scene
        scene.render.resolution_x = 2048
        scene.render.resolution_y = 2048
        scene.render.film_transparent = True

        # Cámara ortográfica cubriendo exactamente X in [-1, 1], Y in [-1, 1]
        cam_d = bpy.data.cameras.new("AtlasCam")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 2.0
        cam_o = bpy.data.objects.new("AtlasCam", cam_d)
        cam_o.location = (0.0, 0.0, 3.0)
        cam_o.rotation_euler = (0.0, 0.0, 0.0)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o

        world = bpy.data.worlds.new("AtlasWorld")
        world.use_nodes = True
        bg = world.node_tree.nodes["Background"]
        bg.inputs["Color"].default_value = (0.28, 0.28, 0.29, 1.0)
        bg.inputs["Strength"].default_value = 0.85
        scene.world = world

        for lname, loc, rot_d, eng in (
            ("AtlasKey", (1.2, 1.5, 2.8), (28.0, 0.0, 140.0), 18.0),
            ("AtlasFill", (-1.5, -0.8, 2.4), (32.0, 0.0, -45.0), 9.0),
        ):
            ld = bpy.data.lights.new(lname, type="AREA")
            ld.energy = eng
            ld.size = 2.5
            lo = bpy.data.objects.new(lname, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot_d)
            scene.collection.objects.link(lo)

        # Material de hebras para Albedo (gradiente raíz->punta + profundidad Z + variación de hebra + AO)
        mat_albedo = bpy.data.materials.new("Strand_Albedo_Mat")
        mat_albedo.use_nodes = True
        nt = mat_albedo.node_tree
        nodes = nt.nodes
        links = nt.links
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.56
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = 0.38
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.04
        links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        attr_t = nodes.new("ShaderNodeAttribute")
        attr_t.attribute_name = "StrandCol"
        ao = nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 0.06
        links.new(attr_t.outputs["Color"], ao.inputs["Color"])
        ramp_ao = nodes.new("ShaderNodeValToRGB")
        ramp_ao.color_ramp.elements[0].position = 0.25
        ramp_ao.color_ramp.elements[0].color = (0.74, 0.72, 0.70, 1.0)
        ramp_ao.color_ramp.elements[1].position = 0.90
        ramp_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        links.new(ao.outputs["AO"], ramp_ao.inputs["Fac"])
        mul = nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 0.42
        links.new(attr_t.outputs["Color"], mul.inputs["A"])
        links.new(ramp_ao.outputs["Color"], mul.inputs["B"])
        links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

        # Construir ~2.600 hebras tubulares en un único mesh limpio con atributos de vértice
        rng = random.Random(20261212)
        me_strands = bpy.data.meshes.new("Atlas_Strands_Mesh")
        obj_strands = bpy.data.objects.new("Atlas_Strands", me_strands)
        scene.collection.objects.link(obj_strands)
        bm = bmesh.new()
        strand_colors: list[tuple[float, float, float, float]] = []

        def add_strand(pts: list[Vector], r0: float, r1: float, col_root: tuple[float, float, float], col_tip: tuple[float, float, float], sides: int = 4) -> None:
            n_pts = len(pts)
            rings = []
            for k, p in enumerate(pts):
                t = k / max(1, n_pts - 1)
                # Perfil ahusado en raíz y punta
                rad = r0 * math.sin(min(1.0, t * 4.5) * math.pi * 0.5) * (1.0 - 0.88 * (t ** 1.7)) + r1 * t
                rad = max(0.00022, rad)
                if k < n_pts - 1:
                    tang = (pts[k + 1] - p).normalized()
                else:
                    tang = (p - pts[k - 1]).normalized()
                up = Vector((0.0, 0.0, 1.0))
                side_x = tang.cross(up)
                if side_x.length < 1e-4:
                    side_x = Vector((1.0, 0.0, 0.0))
                side_x.normalize()
                side_z = side_x.cross(tang).normalized()
                c_rgb = (
                    col_root[0] * (1.0 - t) + col_tip[0] * t,
                    col_root[1] * (1.0 - t) + col_tip[1] * t,
                    col_root[2] * (1.0 - t) + col_tip[2] * t,
                    1.0,
                )
                ring = []
                for s_i in range(sides):
                    ang = (2.0 * math.pi * s_i) / sides
                    vpos = p + side_x * (math.cos(ang) * rad) + side_z * (math.sin(ang) * rad * 0.85)
                    ring.append(bm.verts.new(vpos))
                    strand_colors.append(c_rgb)
                rings.append(ring)
            for k in range(n_pts - 1):
                for s_i in range(sides):
                    ns = (s_i + 1) % sides
                    bm.faces.new((rings[k][s_i], rings[k][ns], rings[k + 1][ns], rings[k + 1][s_i]))

        # Config por columna (8 columnas en X in [-1, 1])
        col_specs = [
            # (col_idx, count, half_w, wave_amp, wave_freq, clump_n, r_base, y_top, y_bot, curl_end)
            (0, 380, 0.095, 0.011, 2.2, 4, 0.0026, 0.94, -0.94, 0.025),   # Núcleo denso 1
            (1, 380, 0.095, 0.014, 2.6, 4, 0.0025, 0.94, -0.94, -0.025),  # Núcleo denso 2
            (2, 290, 0.088, 0.024, 3.0, 3, 0.0022, 0.94, -0.95, 0.048),   # Rizo exterior S-izquierdo
            (3, 290, 0.088, 0.024, 3.0, 3, 0.0022, 0.94, -0.95, -0.048),  # Rizo exterior S-derecho
            (4, 220, 0.082, 0.012, 1.8, 3, 0.0017, 0.90, -0.88, 0.018),   # Transición / hairline suave 1
            (5, 220, 0.082, 0.012, 1.8, 3, 0.0017, 0.90, -0.88, -0.018),  # Transición / hairline suave 2
            (6, 330, 0.092, 0.016, 1.5, 2, 0.0023, 0.93, -0.92, 0.055),   # Bigote frondoso curvado
            (7, 250, 0.090, 0.010, 1.2, 2, 0.0025, 0.88, -0.86, 0.022),   # Cejas pobladas
        ]

        for col_idx, cnt, hw, wamp, wfreq, clump_n, rb, ytop, ybot, curl_e in col_specs:
            xc = -1.0 + (col_idx + 0.5) * 0.25
            clump_centers = [rng.uniform(-hw * 0.65, hw * 0.65) for _ in range(clump_n)]
            clump_phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(clump_n)]

            for i in range(cnt):
                ci = i % clump_n
                is_flyaway = (i % 9 == 0)
                spread = hw * (0.98 if is_flyaway else 0.36)
                x0 = xc + clump_centers[ci] * (0.35 if is_flyaway else 1.0) + rng.gauss(0.0, spread * 0.48)
                x0 = max(xc - 0.112, min(xc + 0.112, x0))

                # Variar altura de raíz y punta para evitar bordes rectos artificiales
                ys = ytop - rng.uniform(0.0, 0.22 if col_idx in (4, 5, 6, 7) else 0.12)
                ye = ybot + rng.uniform(0.0, 0.42 if col_idx in (4, 5, 6, 7) else 0.26)
                z_layer = rng.uniform(0.0, 0.08)
                tone_var = rng.uniform(-0.05, 0.04) + (z_layer / 0.08) * 0.08
                c_root = (
                    max(0.68, min(0.95, 0.82 + tone_var)),
                    max(0.66, min(0.93, 0.80 + tone_var)),
                    max(0.63, min(0.90, 0.77 + tone_var)),
                )
                c_tip = (
                    max(0.84, min(0.99, 0.96 + tone_var * 0.4)),
                    max(0.82, min(0.98, 0.95 + tone_var * 0.4)),
                    max(0.79, min(0.96, 0.92 + tone_var * 0.4)),
                )

                n_segs = 14
                pts = []
                ph_i = clump_phases[ci] + rng.uniform(-0.35, 0.35)
                amp_i = wamp * rng.uniform(0.75, 1.35) * (1.35 if is_flyaway else 1.0)
                for s_k in range(n_segs):
                    t = s_k / (n_segs - 1)
                    yy = ys + (ye - ys) * t
                    # En Col 4-7 ahusar progresivamente raíz y punta para transición ultra suave sin cortes cuadrados
                    if col_idx in (4, 5, 6, 7):
                        end_taper = 0.28 + 0.72 * (math.sin(t * math.pi) ** 0.55)
                        x_base = xc + (x0 - xc) * end_taper
                    else:
                        x_base = x0
                    clump_pull = -0.35 * (x_base - (xc + clump_centers[ci])) * math.sin(t * math.pi) if not is_flyaway else 0.0
                    wave_x = amp_i * math.sin(t * math.pi * wfreq + ph_i) + curl_e * (t ** 2.2)
                    if col_idx == 7:
                        wave_x += (0.032 * (t - 0.5))
                    xx = max(xc - 0.114, min(xc + 0.114, x_base + clump_pull + wave_x))
                    zz = z_layer + 0.008 * math.cos(t * math.pi * wfreq + ph_i)
                    pts.append(Vector((xx, yy, zz)))
                add_strand(pts, rb * rng.uniform(0.8, 1.25), rb * 0.14, c_root, c_tip, sides=4)

        bm.to_mesh(me_strands)
        bm.free()
        # Guardar color por vértice
        cattr = me_strands.color_attributes.new(name="StrandCol", type="FLOAT_COLOR", domain="POINT")
        for idx_v, col_v in enumerate(strand_colors):
            cattr.data[idx_v].color = col_v
        for p in me_strands.polygons:
            p.use_smooth = True
        me_strands.update()

        # Render 1: Albedo + Alpha transparente real
        me_strands.materials.append(mat_albedo)
        scene.render.filepath = str(ITER2_DIR / "SantaGroom_d_raw.png")
        scene.render.image_settings.color_mode = "RGBA"
        bpy.ops.render.render(write_still=True)

        # Render 2: Normal Map Tangent-Space puro (View Transform = Raw, Emission = Normal*0.5+0.5)
        scene.render.film_transparent = False
        scene.view_settings.view_transform = "Raw"
        bg.inputs["Color"].default_value = (0.5, 0.5, 1.0, 1.0)
        bg.inputs["Strength"].default_value = 1.0

        mat_norm = bpy.data.materials.new("Strand_Normal_Mat")
        mat_norm.use_nodes = True
        nnt = mat_norm.node_tree
        nn = nnt.nodes
        nl = nnt.links
        nn.clear()
        nout = nn.new("ShaderNodeOutputMaterial")
        nem = nn.new("ShaderNodeEmission")
        ngeom = nn.new("ShaderNodeNewGeometry")
        vm_mul = nn.new("ShaderNodeVectorMath")
        vm_mul.operation = "MULTIPLY_ADD"
        vm_mul.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm_mul.inputs[2].default_value = (0.5, 0.5, 0.5)
        nl.new(ngeom.outputs["Normal"], vm_mul.inputs[0])
        nl.new(vm_mul.outputs["Vector"], nem.inputs["Color"])
        nl.new(nem.outputs["Emission"], nout.inputs["Surface"])

        me_strands.materials.clear()
        me_strands.materials.append(mat_norm)
        scene.cycles.samples = 16
        scene.render.image_settings.color_mode = "RGB"
        scene.render.filepath = str(ITER2_DIR / "SantaGroom_n_raw.png")
        bpy.ops.render.render(write_still=True)
        print("[Blender Atlas] SantaGroom_d_raw.png y SantaGroom_n_raw.png renderizados.")
        return

    # ==========================================================================
    # FASE B: CONSTRUIR TARJETAS MULTICAPA SOBRE santa_master_iter1.blend Y AUDITAR
    # ==========================================================================
    clear_scene()
    bpy.ops.wm.open_mainfile(filepath=str(ITER1_DIR / "santa_master_iter1.blend"))
    setup_cycles_optix(samples=64, transparent_bounces=24)

    scene = bpy.context.scene
    mh = bpy.data.objects["MaleHeadHuman"]
    mh_pts = [mh.matrix_world @ v.co for v in mh.data.vertices]
    kd_face = KDTree(len(mh_pts))
    for i_k, p in enumerate(mh_pts):
        kd_face.insert(p, i_k)
    kd_face.balance()
    mh_norms = [(mh.matrix_world.to_3x3() @ v.normal).normalized() for v in mh.data.vertices]

    def snap_to_skin(pt: Vector, offset_n: float = 0.08) -> tuple[Vector, Vector]:
        co, idx, _ = kd_face.find(pt)
        n = mh_norms[idx]
        return co + n * offset_n, n

    # Cargar texturas del atlas 2K recién horneado + mapas de Iter1 sobre el rostro
    img_gd = bpy.data.images.load(str(ITER2_DIR / "SantaGroom_d.png"))
    img_gn = bpy.data.images.load(str(ITER2_DIR / "SantaGroom_n.png"))
    img_gn.colorspace_settings.name = "Non-Color"

    def make_hair_mat(name: str, is_hairline: bool = False) -> bpy.types.Material:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        ns = nt.nodes
        ls = nt.links
        bs = ns["Principled BSDF"]
        bs.inputs["Roughness"].default_value = 0.56
        if "Sheen Weight" in bs.inputs:
            bs.inputs["Sheen Weight"].default_value = 0.35
        if "Subsurface Weight" in bs.inputs:
            bs.inputs["Subsurface Weight"].default_value = 0.04
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = 0.35

        td = ns.new("ShaderNodeTexImage")
        td.image = img_gd
        ls.new(td.outputs["Color"], bs.inputs["Base Color"])
        if is_hairline:
            mul_a = ns.new("ShaderNodeMath")
            mul_a.operation = "MULTIPLY"
            mul_a.inputs[1].default_value = 0.85
            ls.new(td.outputs["Alpha"], mul_a.inputs[0])
            ls.new(mul_a.outputs["Value"], bs.inputs["Alpha"])
        else:
            ls.new(td.outputs["Alpha"], bs.inputs["Alpha"])

        tn = ns.new("ShaderNodeTexImage")
        tn.image = img_gn
        tn.image.colorspace_settings.name = "Non-Color"
        nm = ns.new("ShaderNodeNormalMap")
        nm.space = "TANGENT"
        nm.inputs["Strength"].default_value = 0.85
        ls.new(tn.outputs["Color"], nm.inputs["Color"])
        ls.new(nm.outputs["Normal"], bs.inputs["Normal"])
        return mat

    mat_cards = make_hair_mat("SantaGroom_Cards_Mat", is_hairline=False)
    mat_hl = make_hair_mat("SantaGroom_Hairline_Mat", is_hairline=True)

    # Reasignar materiales de Iter1 en MaleHeadHuman, ojos azules y pestañas
    mat_mh = bpy.data.materials.new("MH_Evaluated_PBR")
    mat_mh.use_nodes = True
    mnt = mat_mh.node_tree
    mn, ml = mnt.nodes, mnt.links
    bsdf_m = mn["Principled BSDF"]
    if "Subsurface Weight" in bsdf_m.inputs:
        bsdf_m.inputs["Subsurface Weight"].default_value = 0.14
    if "Specular IOR Level" in bsdf_m.inputs:
        bsdf_m.inputs["Specular IOR Level"].default_value = 0.45
    td_m = mn.new("ShaderNodeTexImage")
    td_m.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_d.png"))
    ml.new(td_m.outputs["Color"], bsdf_m.inputs["Base Color"])
    tn_m = mn.new("ShaderNodeTexImage")
    tn_m.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_msn_render.png"))
    tn_m.image.colorspace_settings.name = "Non-Color"
    nm_m = mn.new("ShaderNodeNormalMap")
    nm_m.space = "TANGENT"
    ml.new(tn_m.outputs["Color"], nm_m.inputs["Color"])
    ml.new(nm_m.outputs["Normal"], bsdf_m.inputs["Normal"])
    tr_m = mn.new("ShaderNodeTexImage")
    tr_m.image = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_rough_raw.png"))
    tr_m.image.colorspace_settings.name = "Non-Color"
    mr_m = mn.new("ShaderNodeMapRange")
    mr_m.inputs["To Min"].default_value = 0.42
    mr_m.inputs["To Max"].default_value = 0.78
    ml.new(tr_m.outputs["Color"], mr_m.inputs["Value"])
    ml.new(mr_m.outputs["Result"], bsdf_m.inputs["Roughness"])
    mh.data.materials.clear()
    mh.data.materials.append(mat_mh)

    rear_obj = bpy.data.objects.get("MaleHeadHumanRearTEMP")
    if rear_obj:
        rm = bpy.data.materials.new("Santa_Rear_Mat")
        rm.use_nodes = True
        rm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.31, 0.24, 1.0)
        rm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.72
        rear_obj.data.materials.clear()
        rear_obj.data.materials.append(rm)

    eye_img = bpy.data.images.load(str(ITER1_DIR / "santa_iter1_eye_blue.png"))
    eye_mat = bpy.data.materials.new("Santa_EyeBlue_PBR")
    eye_mat.use_nodes = True
    eb = eye_mat.node_tree.nodes["Principled BSDF"]
    eb.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in eb.inputs:
        eb.inputs["Coat Weight"].default_value = 0.85
    etx = eye_mat.node_tree.nodes.new("ShaderNodeTexImage")
    etx.image = eye_img
    eye_mat.node_tree.links.new(etx.outputs["Color"], eb.inputs["Base Color"])
    eo = bpy.data.objects.get("MaleEyesHumanHazel")
    if eo:
        eo.data.materials.clear()
        eo.data.materials.append(eye_mat)

    lash_obj = bpy.data.objects.get("MaleEyesHumanLashes")
    if lash_obj:
        lm = bpy.data.materials.new("Santa_Lashes")
        lm.use_nodes = True
        lbs = lm.node_tree.nodes["Principled BSDF"]
        lbs.inputs["Base Color"].default_value = (0.55, 0.53, 0.51, 1.0)
        ltx = lm.node_tree.nodes.new("ShaderNodeTexImage")
        ltx.image = eye_img
        lm.node_tree.links.new(ltx.outputs["Alpha"], lbs.inputs["Alpha"])
        lash_obj.data.materials.clear()
        lash_obj.data.materials.append(lm)

    mouth_obj = bpy.data.objects.get("MaleMouthHumanoidDefault")
    if mouth_obj:
        mm = bpy.data.materials.new("Santa_Mouth")
        mm.use_nodes = True
        mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.14, 0.13, 1.0)
        mouth_obj.data.materials.clear()
        mouth_obj.data.materials.append(mm)

    # Helper constructor de tarjetas curvadas (3 vértices de ancho = capta luz lateral; opción stable_up para cejas/bigote sin torsión)
    def build_cards_mesh(name: str, mat: bpy.types.Material, card_defs: list[tuple], stable_up: bool = False) -> bpy.types.Object:
        """
        card_defs: lista de (spine_pts, outward_norms, half_width, col_idx, flip_u[, taper_tip])
        Mapea v=0.98 en spine_pts[0] (raíz) hasta v=0.02 en spine_pts[-1] (punta).
        """
        me = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, me)
        scene.collection.objects.link(obj)
        bm = bmesh.new()
        uv_lay = bm.loops.layers.uv.new("UVMap")

        for item in card_defs:
            if len(item) == 5:
                spine, norms, hw, col_idx, flip_u = item
                taper_tip = False
            else:
                spine, norms, hw, col_idx, flip_u, taper_tip = item
            u0 = col_idx * 0.125 + 0.008
            u1 = (col_idx + 1) * 0.125 - 0.008
            n_rows = len(spine)
            rows_v = []
            for r_i, (p, n_out) in enumerate(zip(spine, norms)):
                t = r_i / max(1, n_rows - 1)
                if r_i < n_rows - 1:
                    tang = (spine[r_i + 1] - p).normalized()
                else:
                    tang = (p - spine[r_i - 1]).normalized()
                if stable_up:
                    # En tarjetas horizontales (cejas/bigote) mantener ancho alineado al plano Z frontal para cero torsión/origami
                    up_v = Vector((0.0, 0.0, 1.0))
                    side = (up_v - tang * up_v.dot(tang))
                    if side.length < 1e-4:
                        side = tang.cross(n_out)
                    side.normalize()
                    arch_mul = 0.05
                else:
                    side = tang.cross(n_out)
                    if side.length < 1e-4:
                        side = Vector((1.0, 0.0, 0.0))
                    side.normalize()
                    arch_mul = 0.16
                if taper_tip:
                    w_r = hw * (0.72 + 0.35 * math.sin(t * math.pi)) * (1.0 - 0.55 * (t ** 1.4))
                else:
                    w_r = hw * (0.85 + 0.25 * math.sin(t * math.pi))
                arch = w_r * arch_mul
                vL = bm.verts.new(p - side * w_r - n_out * (arch * 0.25))
                vC = bm.verts.new(p + n_out * (arch * 0.75))
                vR = bm.verts.new(p + side * w_r - n_out * (arch * 0.25))
                rows_v.append((vL, vC, vR, t))

            for r_i in range(n_rows - 1):
                vL0, vC0, vR0, t0 = rows_v[r_i]
                vL1, vC1, vR1, t1 = rows_v[r_i + 1]
                v_0 = 0.98 - t0 * 0.96
                v_1 = 0.98 - t1 * 0.96
                ua, ub, uc = (u1, 0.5 * (u0 + u1), u0) if flip_u else (u0, 0.5 * (u0 + u1), u1)

                f1 = bm.faces.new((vL0, vC0, vC1, vL1))
                for lp, uvc in zip(f1.loops, ((ua, v_0), (ub, v_0), (ub, v_1), (ua, v_1))):
                    lp[uv_lay].uv = uvc

                f2 = bm.faces.new((vC0, vR0, vR1, vC1))
                for lp, uvc in zip(f2.loops, ((ub, v_0), (uc, v_0), (uc, v_1), (ub, v_1))):
                    lp[uv_lay].uv = uvc

        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        return obj

    rng_g = random.Random(771225)

    # 1) CEJAS POBLADAS CON TARJETAS LONGITUDINALES SUAVES (sin torsión ni zig-zag)
    eyebrow_defs = []
    for side_s in (-1.0, 1.0):
        for layer_i in range(2):
            off_n = 0.14 + layer_i * 0.09
            for strip_j, dz_off in enumerate((-0.08, 0.10)):
                spine = []
                norms = []
                n_pts = 7
                for s_i in range(n_pts):
                    ts = s_i / (n_pts - 1)
                    x_p = side_s * (0.65 + ts * 2.55)
                    z_p = 124.58 + dz_off + 0.38 * math.sin(ts * math.pi * 0.85) + layer_i * 0.04
                    y_p = 7.45 - 1.15 * (ts ** 1.4)
                    ps, ns = snap_to_skin(Vector((x_p, y_p, z_p)), offset_n=off_n)
                    spine.append(ps)
                    norms.append(Vector((side_s * 0.25 * ts, 0.94, 0.20)).normalized())
                col_eb = (0 if layer_i == 0 else 2 if side_s < 0 else 3) if strip_j == 0 else 7
                eyebrow_defs.append((spine, norms, 0.34 - 0.04 * layer_i, col_eb, side_s < 0, True))
    build_cards_mesh("SantaEyebrows_Cards", mat_cards, eyebrow_defs, stable_up=True)

    # 2) BIGOTE FRONDOSO DE PAPÁ NOEL CON ARCO CONTINUO LIMPIO (sin picos ni hueco central)
    mustache_defs = []
    for side_s in (-1.0, 1.0):
        for layer_i in range(3):
            off_n = 0.16 + layer_i * 0.13
            for strip_j, (z_off, dz_drop, hw_s) in enumerate((
                (0.22, 1.25, 0.54),
                (0.02, 1.55, 0.62),
                (-0.18, 1.85, 0.50),
            )):
                spine = []
                norms = []
                # Anclar suavemente inicio (bajo nariz) y final (mejilla/barba) e interpolar arco limpio por delante del labio
                p_start, _ = snap_to_skin(Vector((-side_s * 0.12, 8.2, 119.95 + z_off)), offset_n=off_n + 0.14)
                p_end, _ = snap_to_skin(Vector((side_s * 3.15, 6.2, 119.95 + z_off - dz_drop)), offset_n=off_n + 0.06)
                n_pts = 8
                for s_i in range(n_pts):
                    ts = s_i / (n_pts - 1)
                    p_lin = p_start.lerp(p_end, ts)
                    # Curvatura orgánica en arco hacia delante (+Y) y arriba en la mitad interna sobre el labio superior
                    p_lin.y += 0.55 * math.sin(ts * math.pi * 0.88) + 0.12 * (1.0 - ts)
                    p_lin.z += 0.24 * math.sin(ts * math.pi * 0.72)
                    spine.append(p_lin)
                    norms.append(Vector((side_s * 0.38 * ts, 0.92, -0.05)).normalized())
                if layer_i == 0:
                    col_m = 0 if strip_j % 2 == 0 else 1
                elif layer_i == 1:
                    col_m = 2 if side_s < 0 else 3
                else:
                    col_m = 6
                mustache_defs.append((spine, norms, hw_s * (1.0 - 0.12 * layer_i), col_m, side_s < 0, layer_i >= 1))
    build_cards_mesh("SantaMustache_Cards", mat_cards, mustache_defs, stable_up=True)

    # Helper generador de hebras/tarjetas de barba siguiendo herradura mandibular continua hasta sienes (±94°)
    def make_beard_arc(n_cards: int, ang_max_deg: float, z_root_center: float, z_root_rise: float, off_n: float, drop_center: float, drop_side: float, fwd_y: float, flare_x: float, hw: float, cols: list[int], jitter_seed: int, taper_tip: bool = False) -> list:
        rng_b = random.Random(jitter_seed)
        defs = []
        for i in range(n_cards):
            u_t = -1.0 + 2.0 * (i / max(1, n_cards - 1))
            ang = math.radians(u_t * ang_max_deg)
            rx = 5.55 * math.sin(ang)
            ry = 2.1 + 5.6 * math.cos(ang)
            rz = z_root_center + z_root_rise * (abs(u_t) ** 1.25) + rng_b.uniform(-0.18, 0.18)
            p0, n0 = snap_to_skin(Vector((rx, ry, rz)), offset_n=off_n)

            # Longitud redondeada y compacta (sin pico exagerado)
            drop = drop_center * (math.cos(u_t * math.pi * 0.47) ** 0.72) + drop_side * (abs(u_t) ** 1.35) + rng_b.uniform(-0.28, 0.28)
            spine = [p0]
            norms = [n0]
            out_dir = Vector((math.sin(ang), max(0.20, math.cos(ang)), 0.0)).normalized()
            n_segs = 7
            for s_i in range(1, n_segs):
                ts = s_i / (n_segs - 1)
                c_front = max(0.0, math.cos(ang)) ** 1.5
                bulge = math.sin(ts * math.pi * 0.75) * (0.85 * c_front + 0.25)
                push_fwd = fwd_y * (ts ** 1.05) * c_front
                dx = math.sin(ang) * flare_x * ts + rng_b.uniform(-0.06, 0.06) * ts
                dz = -drop * ts
                p_cur = p0 + out_dir * bulge + Vector((dx, push_fwd, dz))
                if ts < 0.35:
                    p_snap, n_snap = snap_to_skin(p_cur, offset_n=off_n + 0.12)
                    if (p_cur - p_snap).dot(n_snap) < 0.0:
                        p_cur = p_snap
                spine.append(p_cur)
                norms.append((n0 * (1.0 - 0.35 * ts) + out_dir * (0.35 * ts)).normalized())
            col = cols[i % len(cols)]
            defs.append((spine, norms, hw * rng_b.uniform(0.92, 1.08), col, i % 2 == 1, taper_tip))
        return defs

    # 3) HAIRLINE DE TRANSICIÓN EN MEJILLAS / BAJO LABIO (Col 4–5)
    hl_defs = make_beard_arc(
        n_cards=28, ang_max_deg=92.0, z_root_center=117.0, z_root_rise=5.2,
        off_n=0.05, drop_center=3.6, drop_side=2.2, fwd_y=0.45, flare_x=0.22,
        hw=0.72, cols=[4, 5], jitter_seed=101, taper_tip=True,
    )
    build_cards_mesh("SantaBeard_Hairline", mat_hl, hl_defs)

    # 4) NÚCLEO DENSO DE BARBA EN 4 NIVELES SOLAPADOS + RELLENO INTERNO (Col 0–1, cero huecos desde 3/4)
    core_defs = []
    core_defs += make_beard_arc(
        n_cards=28, ang_max_deg=90.0, z_root_center=116.3, z_root_rise=5.0,
        off_n=0.11, drop_center=7.2, drop_side=3.5, fwd_y=1.10, flare_x=0.45,
        hw=0.98, cols=[0, 1], jitter_seed=200,
    )
    core_defs += make_beard_arc(
        n_cards=24, ang_max_deg=82.0, z_root_center=115.6, z_root_rise=4.4,
        off_n=0.22, drop_center=7.5, drop_side=3.4, fwd_y=1.55, flare_x=0.58,
        hw=1.02, cols=[1, 0], jitter_seed=201,
    )
    core_defs += make_beard_arc(
        n_cards=20, ang_max_deg=70.0, z_root_center=114.8, z_root_rise=3.6,
        off_n=0.34, drop_center=7.2, drop_side=3.1, fwd_y=1.95, flare_x=0.68,
        hw=1.06, cols=[0, 1], jitter_seed=202,
    )
    core_defs += make_beard_arc(
        n_cards=16, ang_max_deg=54.0, z_root_center=114.0, z_root_rise=2.6,
        off_n=0.45, drop_center=6.8, drop_side=2.8, fwd_y=2.25, flare_x=0.72,
        hw=1.08, cols=[1, 0], jitter_seed=203,
    )
    build_cards_mesh("SantaBeard_Core", mat_cards, core_defs)

    # 5) ONDAS EXTERIORES RIZADAS DE SILUETA CLÁSICA (Col 2–3, compacta redondeada como concept sheet)
    outer_defs = []
    outer_defs += make_beard_arc(
        n_cards=24, ang_max_deg=84.0, z_root_center=116.0, z_root_rise=4.6,
        off_n=0.54, drop_center=7.8, drop_side=3.6, fwd_y=2.40, flare_x=0.82,
        hw=1.08, cols=[2, 3], jitter_seed=301,
    )
    outer_defs += make_beard_arc(
        n_cards=18, ang_max_deg=64.0, z_root_center=114.8, z_root_rise=3.2,
        off_n=0.66, drop_center=7.6, drop_side=3.2, fwd_y=2.65, flare_x=0.88,
        hw=1.05, cols=[3, 2], jitter_seed=302,
    )
    build_cards_mesh("SantaBeard_Outer", mat_cards, outer_defs)

    # 6) PATILLAS Y CABELLO PLATEADO CEÑIDOS AL CRÁNEO (enlazando continuamente con barba y sienes)
    sideburn_defs = []
    for side_s in (-1.0, 1.0):
        for k, z_r in enumerate((126.0, 125.0, 124.0, 123.0, 122.0, 121.2)):
            x_s = side_s * (5.25 - 0.08 * k)
            y_s = 2.4 - 0.35 * k
            p0, n0 = snap_to_skin(Vector((x_s, y_s, z_r)), offset_n=0.05)
            spine = [p0]
            norms = [n0]
            for s_i in range(1, 5):
                ts = s_i / 4.0
                p_cur, n_cur = snap_to_skin(p0 + Vector((side_s * 0.08 * ts, -0.15 * ts, -3.5 * ts)), offset_n=0.07 + 0.04 * ts)
                spine.append(p_cur)
                norms.append(n_cur)
            sideburn_defs.append((spine, norms, 0.72, 0 if k >= 2 else 4, side_s < 0, k < 2))
    # Nuca plateada pegada al cuello/cráneo asomando suavemente bajo el gorro
    for k in range(12):
        ang = math.radians(112.0 + k * (136.0 / 11.0))
        rx = 5.4 * math.sin(ang)
        ry = -0.6 + 5.6 * math.cos(ang)
        p0, n0 = snap_to_skin(Vector((rx, ry, 122.6)), offset_n=0.06)
        spine = [p0]
        norms = [n0]
        for s_i in range(1, 5):
            ts = s_i / 4.0
            p_cur, n_cur = snap_to_skin(p0 + Vector((0.12 * math.sin(ang) * ts, -0.22 * ts, -4.4 * ts)), offset_n=0.08 + 0.05 * ts)
            spine.append(p_cur)
            norms.append(n_cur)
        sideburn_defs.append((spine, norms, 0.62, 4 if k % 2 == 0 else 5, k % 2 == 1, True))
    build_cards_mesh("SantaSideburns_Hair", mat_cards, sideburn_defs)

    # ------------------------------------------------------------------
    # ILUMINACIÓN DE ESTUDIO Y RENDER DE LOS 3 ÁNGULOS DE AUDITORÍA
    # ------------------------------------------------------------------
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 600
    world = bpy.data.worlds.new("StudioWorld2")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.18, 0.195, 0.215, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world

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

    add_light("KeyLight", "AREA", (55.0, 125.0, 165.0), (58.0, 0.0, 155.0), 42000.0, size=55.0, color=(1.0, 0.96, 0.91))
    add_light("FillLight", "AREA", (-75.0, 95.0, 130.0), (75.0, 0.0, -142.0), 17000.0, size=70.0, color=(0.88, 0.93, 1.0))
    add_light("RimLight", "AREA", (-15.0, -90.0, 160.0), (-62.0, 0.0, 15.0), 24000.0, size=45.0, color=(0.95, 0.97, 1.0))

    cam_data = bpy.data.cameras.new("AuditCam2")
    cam_obj = bpy.data.objects.new("AuditCam2", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def look_at(loc, target, lens=72.0):
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    visible_names = {
        "MaleHeadHuman", "MaleHeadHumanRearTEMP", "MaleEyesHumanHazel", "MaleEyesHumanLashes", "MaleMouthHumanoidDefault",
        "SantaEyebrows_Cards", "SantaMustache_Cards", "SantaBeard_Hairline", "SantaBeard_Core", "SantaBeard_Outer", "SantaSideburns_Hair",
    }
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = (o.name not in visible_names)

    # Panel 2: Frontal (cabeza entera desde frente hasta pecho de barba)
    look_at((0.0, 82.0, 120.5), (0.0, 3.0, 118.8), lens=68.0)
    scene.render.filepath = str(ITER2_DIR / "panel_front.png")
    bpy.ops.render.render(write_still=True)

    # Panel 3: 3/4 (idéntico ángulo al retrato derecho de santa_concept_sheet.png)
    look_at((44.0, 68.0, 122.0), (0.0, 3.0, 118.8), lens=68.0)
    scene.render.filepath = str(ITER2_DIR / "panel_34.png")
    bpy.ops.render.render(write_still=True)

    # Panel 4: Perfil lateral
    look_at((82.0, 6.0, 120.5), (0.0, 2.5, 118.8), lens=68.0)
    scene.render.filepath = str(ITER2_DIR / "panel_profile.png")
    bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=str(ITER2_DIR / "santa_master_iter2.blend"))
    print("[Blender Groom] Tarjetas y 3 renders de auditoría completados.")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    ITER2_DIR.mkdir(parents=True, exist_ok=True)
    script_p = str(Path(__file__).resolve())

    print("[Iter2] Fase A/B: Renderizando Atlas 2K desde ~2.600 hebras 3D en Cycles OptiX...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=atlas"],
        check=True,
    )
    postprocess_groom_atlas()

    print("[Iter2] Fase B/B: Construyendo barba/bigote/cejas en Hair Cards + auditoría...")
    subprocess.run(
        [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--phase=groom"],
        check=True,
    )
    compose_audit_sheet()


if __name__ == "__main__":
    main()
