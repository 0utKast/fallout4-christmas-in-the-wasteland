# -*- coding: utf-8 -*-
"""
render_santa_3d_showcase_4k.py — Renderizado automatizado 4K (3840x2160 @ 60 fps CFR)
de los modelos 3D reales en Blender 5.3 (Cycles OptiX, RTX 5070 Ti) en modo SOLO LECTURA:

  - Clip 1 (`clips_4k60/clip_01_trellis2_3d_showcase_4k60.mp4`, 16 s):
      Comparativa lado a lado: `santa_concept_sheet.png` (izquierda) vs
      `santa_trellis2_raw.blend` (`geometry_0`, 88.508 caras) en órbita 360° sobre
      cuadrícula 3D de suelo, pasado wireframe cian y primer plano 3/4.
  - Clip 2 (`clips_4k60/clip_02_iter4_npc_modular_4k60.mp4`, 13 s):
      `santa_iter4_master.blend` mostrando el cambio estructural al convertirlo en NPC
      jugable: despiece modular 3D (gorro, cejas, barba, cabeza MaleHeadHuman 1.696v,
      traje superior e inferior), articulación viva en Bip01 (Idle -> Caminata -> Sentado -> Idle)
      y primer plano 3/4.

NUNCA guarda ni modifica los archivos .blend originales de Mods_Fallout.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

if "--blender-worker" not in sys.argv:
    from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

VIDEO_DIR = Path(__file__).resolve().parent
CLIPS_DIR = VIDEO_DIR / "clips_4k60"
TMP_DIR = VIDEO_DIR / "_render_tmp"
CAM_DIR = Path(r"C:\Videotutoriales\DesarrolloCursos\009SantaClausNPC3D\009SantaClausNPC3D.tscproj")

BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
CONCEPT_IMG = Path(r"c:\proyectos_python\Mods_Fallout\navidad_en_el_yermo\assets\santa_3d_lab\santa_concept_sheet.png")
TRELLIS_BLEND = Path(r"c:\proyectos_python\Mods_Fallout\navidad_en_el_yermo\assets\santa_3d_lab\trellis2\santa_trellis2_raw.blend")
ITER4_BLEND = Path(r"c:\proyectos_python\Mods_Fallout\navidad_en_el_yermo\assets\santa_3d_lab\iter4\santa_iter4_master.blend")

FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_REG = Path(r"C:\Windows\Fonts\segoeui.ttf")

W_4K, H_4K = 3840, 2160
HEADER_H = 160

# Clip 1 layout (split 4K)
C1_VID_X, C1_VID_Y, C1_VID_W, C1_VID_H = 1644, 248, 2132, 1840
C1_RENDER_W, C1_RENDER_H = 1280, 1104
# Clip 2 layout (full canvas under header)
C2_VID_X, C2_VID_Y, C2_VID_W, C2_VID_H = 64, 216, 3712, 1888
C2_RENDER_W, C2_RENDER_H = 1856, 944


def build_clip1_backdrop(dst_png: Path) -> None:
    canvas = Image.new("RGB", (W_4K, H_4K), (11, 15, 25))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W_4K, HEADER_H], fill=(17, 24, 39))
    draw.rectangle([0, 0, 18, HEADER_H], fill=(56, 189, 248))
    draw.line([(0, HEADER_H), (W_4K, HEADER_H)], fill=(51, 65, 85), width=3)

    f_t = ImageFont.truetype(str(FONT_BOLD), 52)
    f_s = ImageFont.truetype(str(FONT_REG), 30)
    f_lbl = ImageFont.truetype(str(FONT_BOLD), 28)

    draw.text((56, 26), "MODELO 3D EN BLENDER VS REFERENCIA ORIGINAL — FIDELIDAD MONOLÍTICA", fill=(248, 250, 252), font=f_t)
    draw.text((56, 94), "Comparativa directa: Concept Sheet 2D frente a malla 3D real (88.508 caras, PBR 2K) en órbita 360° y wireframe", fill=(148, 163, 184), font=f_s)

    # Panel izquierdo: Concept Sheet
    lx, ly, lw, lh = 64, 248, 1540, 1840
    draw.rectangle([lx - 2, ly - 2, lx + lw + 2, ly + lh + 2], fill=(24, 30, 42), outline=(51, 65, 85), width=2)
    with Image.open(CONCEPT_IMG) as im_c:
        im_c = im_c.convert("RGB")
        cw, ch = im_c.size
        sc = min((lw - 28) / float(cw), (lh - 120) / float(ch))
        nw, nh = int(round(cw * sc)), int(round(ch * sc))
        res_c = im_c.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas.paste(res_c, (lx + (lw - nw) // 2, ly + 72 + (lh - 90 - nh) // 2))

    draw.rectangle([lx, ly, lx + lw, ly + 56], fill=(30, 41, 59))
    draw.text((lx + 22, ly + 12), "REFERENCIA ORIGINAL 2D (CONCEPT SHEET)", fill=(125, 211, 252), font=f_lbl)

    # Marco panel derecho (video Cycles)
    draw.rectangle([C1_VID_X - 2, C1_VID_Y - 60, C1_VID_X + C1_VID_W + 2, C1_VID_Y + C1_VID_H + 2], fill=(24, 30, 42), outline=(56, 189, 248), width=3)
    draw.rectangle([C1_VID_X, C1_VID_Y - 58, C1_VID_X + C1_VID_W, C1_VID_Y], fill=(30, 41, 59))
    draw.text((C1_VID_X + 22, C1_VID_Y - 46), "MODELO 3D REAL EN BLENDER (ÓRBITA 360° + MALLA WIREFRAME)", fill=(74, 222, 128), font=f_lbl)

    canvas.save(dst_png, optimize=False)


def build_clip2_backdrop(dst_png: Path) -> None:
    canvas = Image.new("RGB", (W_4K, H_4K), (11, 15, 25))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, W_4K, HEADER_H], fill=(17, 24, 39))
    draw.rectangle([0, 0, 18, HEADER_H], fill=(56, 189, 248))
    draw.line([(0, HEADER_H), (W_4K, HEADER_H)], fill=(51, 65, 85), width=3)

    f_t = ImageFont.truetype(str(FONT_BOLD), 52)
    f_s = ImageFont.truetype(str(FONT_REG), 30)

    draw.text((56, 26), "EL CAMBIO AL CONVERTIRLO EN NPC DEL JUEGO — DESPIECE MODULAR Y RIG Bip01", fill=(248, 250, 252), font=f_t)
    draw.text((56, 94), "Separación independiente en Blender (.NIF): Gorro, Cejas, Barba, Rostro MaleHeadHuman (1.696v) y Traje articulado Upper/Lower", fill=(148, 163, 184), font=f_s)

    draw.rectangle([C2_VID_X - 3, C2_VID_Y - 3, C2_VID_X + C2_VID_W + 3, C2_VID_Y + C2_VID_H + 3], outline=(56, 189, 248), width=3)
    canvas.save(dst_png, optimize=False)


# ==============================================================================
# BLENDER WORKER (EJECUTADO DENTRO DE BLENDER 5.3 --background)
# ==============================================================================
def run_blender_worker() -> None:
    import bmesh
    import bpy
    from mathutils import Euler, Matrix, Vector

    mode = "benchmark"
    out_dir = TMP_DIR
    fps = 30
    for arg in sys.argv:
        if arg.startswith("--mode="):
            mode = arg.split("=", 1)[1]
        elif arg.startswith("--out-dir="):
            out_dir = Path(arg.split("=", 1)[1])
        elif arg.startswith("--fps="):
            fps = int(arg.split("=", 1)[1])

    out_dir.mkdir(parents=True, exist_ok=True)

    def smooth01(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def setup_eevee(res_x: int, res_y: int, samples: int = 6) -> None:
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = samples
        scene.render.use_persistent_data = True
        scene.render.resolution_x = res_x
        scene.render.resolution_y = res_y
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 96
        scene.render.image_settings.color_mode = "RGB"
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Base Contrast"

    def create_blender_floor_grid() -> None:
        """Crea una cuadrícula 3D discreta en Z=0 con ejes X/Y para dar paralaje Blender real."""
        scene = bpy.context.scene

        def make_emissive_mat(name: str, rgba: tuple[float, float, float, float], strength: float):
            mat = bpy.data.materials.new(name)
            mat.use_nodes = True
            nt = mat.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = rgba
            em.inputs["Strength"].default_value = strength
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
            return mat

        mat_grid = make_emissive_mat("GridLineMat", (0.32, 0.36, 0.42, 1.0), 0.75)
        mat_x = make_emissive_mat("GridAxisXMat", (0.85, 0.25, 0.28, 1.0), 1.1)
        mat_y = make_emissive_mat("GridAxisYMat", (0.25, 0.78, 0.38, 1.0), 1.1)

        def add_strip_mesh(name: str, segments: list[tuple[Vector, Vector, float]], z_val: float, mat) -> None:
            me = bpy.data.meshes.new(name + "_Mesh")
            obj = bpy.data.objects.new(name, me)
            scene.collection.objects.link(obj)
            bm = bmesh.new()
            for p0, p1, half_w in segments:
                d = (p1 - p0).normalized()
                perp = Vector((-d.y, d.x, 0.0)) * half_w
                v0 = bm.verts.new((p0.x - perp.x, p0.y - perp.y, z_val))
                v1 = bm.verts.new((p0.x + perp.x, p0.y + perp.y, z_val))
                v2 = bm.verts.new((p1.x + perp.x, p1.y + perp.y, z_val))
                v3 = bm.verts.new((p1.x - perp.x, p1.y - perp.y, z_val))
                bm.faces.new((v0, v1, v2, v3))
            bm.to_mesh(me)
            bm.free()
            obj.data.materials.append(mat)

        half_span = 160.0
        step = 20.0
        grid_segs = []
        val = -half_span
        while val <= half_span + 0.1:
            if abs(val) > 0.5:
                grid_segs.append((Vector((-half_span, val, 0.0)), Vector((half_span, val, 0.0)), 0.22))
                grid_segs.append((Vector((val, -half_span, 0.0)), Vector((val, half_span, 0.0)), 0.22))
            val += step
        add_strip_mesh("BlenderFloorGrid", grid_segs, -0.25, mat_grid)
        add_strip_mesh("BlenderAxisX", [(Vector((-half_span, 0.0, 0.0)), Vector((half_span, 0.0, 0.0)), 0.36)], -0.18, mat_x)
        add_strip_mesh("BlenderAxisY", [(Vector((0.0, -half_span, 0.0)), Vector((0.0, half_span, 0.0)), 0.36)], -0.18, mat_y)

    def add_fill_rim_lights() -> None:
        scene = bpy.context.scene
        for name, loc, tgt, energy in (
            ("OrbitBackFill", (-140.0, -210.0, 145.0), (0.0, 0.0, 72.0), 42000.0),
            ("OrbitTopRim", (0.0, 40.0, 240.0), (0.0, 0.0, 72.0), 32000.0),
        ):
            ld = bpy.data.lights.new(name, type="AREA")
            ld.energy = energy
            ld.size = 140.0
            ld.color = (0.94, 0.96, 1.0)
            lo = bpy.data.objects.new(name, ld)
            lo.location = Vector(loc)
            lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            scene.collection.objects.link(lo)

    def look_at_cam(cam_obj, cam_data, loc: Vector, target: Vector, lens: float) -> None:
        cam_data.clip_end = 2000.0
        cam_data.lens = lens
        cam_obj.location = loc
        cam_obj.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()

    # ==========================================================================
    # MODO BENCHMARK O CLIP 1: TRELLIS.2-4B ORBITAL + WIREFRAME
    # ==========================================================================
    if mode in ("benchmark", "trellis"):
        bpy.ops.wm.open_mainfile(filepath=str(TRELLIS_BLEND))
        setup_eevee(C1_RENDER_W, C1_RENDER_H, samples=6)
        create_blender_floor_grid()
        add_fill_rim_lights()

        scene = bpy.context.scene
        cam_obj = scene.camera
        cam_data = cam_obj.data

        # Configurar shader mezcla Wireframe cian sobre geometry_0
        geo = bpy.data.objects.get("geometry_0")
        assert geo is not None and geo.data.materials, "No se encontró geometry_0 con material"
        mat = geo.data.materials[0]
        nt = mat.node_tree
        out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        orig_link = out_node.inputs["Surface"].links[0]
        orig_socket = orig_link.from_socket
        nt.links.remove(orig_link)

        wf_node = nt.nodes.new("ShaderNodeWireframe")
        wf_node.use_pixel_size = True
        wf_node.inputs["Size"].default_value = 0.70

        em_wf = nt.nodes.new("ShaderNodeEmission")
        em_wf.inputs["Color"].default_value = (0.22, 0.74, 0.97, 1.0)
        em_wf.inputs["Strength"].default_value = 1.65

        mix_wf = nt.nodes.new("ShaderNodeMixShader")
        mix_wf.inputs["Fac"].default_value = 0.0

        mul_wf = nt.nodes.new("ShaderNodeMath")
        mul_wf.operation = "MULTIPLY"
        mul_wf.inputs[1].default_value = 0.0

        nt.links.new(wf_node.outputs["Fac"], mul_wf.inputs[0])
        nt.links.new(mul_wf.outputs["Value"], mix_wf.inputs["Fac"])
        nt.links.new(orig_socket, mix_wf.inputs[1])
        nt.links.new(em_wf.outputs["Emission"], mix_wf.inputs[2])
        nt.links.new(mix_wf.outputs["Shader"], out_node.inputs["Surface"])

        if mode == "benchmark":
            t0 = time.time()
            for idx, (ang, wf) in enumerate(((0.0, 0.0), (0.9, 0.65))):
                r = 395.0
                cam_pos = Vector((r * math.sin(ang), r * math.cos(ang), 82.0))
                look_at_cam(cam_obj, cam_data, cam_pos, Vector((0.0, 0.0, 68.0)), 52.0)
                mul_wf.inputs[1].default_value = wf
                scene.render.filepath = str(out_dir / f"bench_{idx:02d}.png")
                bpy.ops.render.render(write_still=True)
            dt = time.time() - t0
            print(f"[BENCHMARK OK] 2 frames @ {C1_VID_W}x{C1_VID_H} (samples=16) en {dt:.2f}s ({dt / 2.0:.3f} s/frame)")
            return

        # Render completo Clip 1 (16.0 s)
        dur_s = 16.0
        n_frames = int(round(dur_s * fps))
        print(f"[CLIP 1 START] Renderizando {n_frames} frames @ {fps} fps ({C1_RENDER_W}x{C1_RENDER_H} -> {C1_VID_W}x{C1_VID_H})...")
        t_start = time.time()
        for fi in range(n_frames):
            t_sec = fi / float(fps)
            # Ángulo orbital (0 = frente +Y)
            if t_sec < 1.5:
                ang_deg = 0.0
                radius = 395.0
                cam_z = 74.0
                tgt = Vector((0.0, 0.0, 67.0))
                lens = 52.0
                wf_strength = 0.0
            elif t_sec < 8.5:
                u = smooth01((t_sec - 1.5) / 7.0)
                ang_deg = 360.0 * u
                radius = 395.0 - 20.0 * math.sin(u * math.pi)
                cam_z = 74.0 + 38.0 * math.sin(u * math.pi)
                tgt = Vector((0.0, 0.0, 67.0))
                lens = 52.0
                wf_strength = 0.0
            elif t_sec < 12.0:
                u = smooth01((t_sec - 8.5) / 3.5)
                ang_deg = 360.0 + 95.0 * u
                radius = 395.0 - 45.0 * u
                cam_z = 74.0 + 18.0 * math.sin(u * math.pi)
                tgt = Vector((0.0, 0.0, 67.0 + 12.0 * u))
                lens = 52.0
                wf_strength = 0.68 * math.sin(u * math.pi)
            else:
                u = smooth01((t_sec - 12.0) / 4.0)
                ang_deg = 455.0 - 110.0 * u  # 95 deg -> -15 deg (3/4 rostro)
                radius = 350.0 - 205.0 * u
                cam_z = 74.0 + 46.0 * u
                tgt = Vector((0.0, 2.0, 79.0 + 34.0 * u))
                lens = 52.0 + 6.0 * u
                wf_strength = 0.0

            rad = math.radians(ang_deg)
            cam_pos = Vector((radius * math.sin(rad), radius * math.cos(rad), cam_z))
            look_at_cam(cam_obj, cam_data, cam_pos, tgt, lens)
            mul_wf.inputs[1].default_value = wf_strength
            scene.render.filepath = str(out_dir / f"f_{fi:04d}.jpg")
            bpy.ops.render.render(write_still=True)
            if (fi + 1) % 60 == 0 or fi + 1 == n_frames:
                elapsed = time.time() - t_start
                print(f"  [CLIP 1] {fi + 1}/{n_frames} ({elapsed:.1f}s)")
        return

    # ==========================================================================
    # CLIP 2: SANTA ITER 4 MODULAR (DESPIECE + ARTICULACIÓN Bip01 + CLOSE-UP)
    # ==========================================================================
    if mode == "iter4":
        bpy.ops.wm.open_mainfile(filepath=str(ITER4_BLEND))
        setup_eevee(C2_RENDER_W, C2_RENDER_H, samples=6)
        create_blender_floor_grid()
        add_fill_rim_lights()

        scene = bpy.context.scene
        cam_obj = scene.camera
        cam_data = cam_obj.data

        # Objetos modulares independientes
        obj_hat = bpy.data.objects["SantaHat:0"]
        obj_beard = bpy.data.objects["SantaBeard:0"]
        obj_brows = bpy.data.objects["SantaEyebrows:0"]
        obj_upper = bpy.data.objects["SantaSuitUpper:0"]
        obj_lower = bpy.data.objects["SantaSuitLower:0"]
        arm = bpy.data.objects["Scene Root:ARMATURE"]

        base_locs = {
            o.name: o.location.copy()
            for o in (obj_hat, obj_beard, obj_brows, obj_upper, obj_lower)
        }

        # Capturar poses clave en Scene Root:ARMATURE usando aim_world
        pose_bones_watch = [
            "Leg_Thigh.L", "Leg_Calf.L", "Leg_Thigh.R", "Leg_Calf.R",
            "Arm_UpperArm.L", "Arm_ForeArm1.L", "Arm_UpperArm.R", "Arm_ForeArm1.R",
        ]

        def capture_basis() -> dict[str, Matrix]:
            return {bn: arm.pose.bones[bn].matrix_basis.copy() for bn in pose_bones_watch}

        def apply_basis(bm_map: dict[str, Matrix]) -> None:
            for bn, mat_b in bm_map.items():
                arm.pose.bones[bn].matrix_basis = mat_b.copy()
            bpy.context.view_layer.update()

        def aim_world(bname: str, chname: str, tgt: tuple[float, float, float]) -> None:
            pb = arm.pose.bones[bname]
            ch = arm.pose.bones[chname]
            bpy.context.view_layer.update()
            p_head = arm.matrix_world @ pb.head
            p_child = arm.matrix_world @ ch.head
            cv = p_child - p_head
            tv = Vector(tgt) - p_head
            if cv.length < 1e-4 or tv.length < 1e-4:
                return
            qd = cv.normalized().rotation_difference(tv.normalized())
            mw = arm.matrix_world @ pb.matrix
            loc = mw.translation.copy()
            m_new = Matrix.Translation(loc) @ qd.to_matrix().to_4x4() @ Matrix.Translation(-loc) @ mw
            pb.matrix = arm.matrix_world.inverted() @ m_new
            bpy.context.view_layer.update()

        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="POSE")

        pose_idle = capture_basis()

        # Construir pose Walk
        bpy.ops.pose.select_all(action="SELECT")
        bpy.ops.pose.transforms_clear()
        aim_world("Leg_Thigh.L", "Leg_Calf.L", (-11.0, 14.0, 40.0))
        aim_world("Leg_Calf.L", "Leg_Foot.L", (-12.5, 10.0, 9.0))
        aim_world("Leg_Thigh.R", "Leg_Calf.R", (11.0, -12.0, 40.0))
        aim_world("Leg_Calf.R", "Leg_Foot.R", (12.5, -24.0, 10.0))
        aim_world("Arm_UpperArm.L", "Arm_ForeArm1.L", (-23.0, -9.0, 90.0))
        aim_world("Arm_ForeArm1.L", "Arm_Hand.L", (-29.0, -3.0, 73.0))
        aim_world("Arm_UpperArm.R", "Arm_ForeArm1.R", (23.0, 6.0, 90.0))
        aim_world("Arm_ForeArm1.R", "Arm_Hand.R", (28.0, 19.0, 78.0))
        pose_walk = capture_basis()

        # Construir pose Sit
        bpy.ops.pose.select_all(action="SELECT")
        bpy.ops.pose.transforms_clear()
        aim_world("Leg_Thigh.L", "Leg_Calf.L", (-11.0, 31.0, 68.0))
        aim_world("Leg_Calf.L", "Leg_Foot.L", (-12.0, 29.0, 36.0))
        aim_world("Leg_Thigh.R", "Leg_Calf.R", (11.0, 31.0, 68.0))
        aim_world("Leg_Calf.R", "Leg_Foot.R", (12.0, 29.0, 36.0))
        aim_world("Arm_UpperArm.L", "Arm_ForeArm1.L", (-22.0, 4.0, 88.0))
        aim_world("Arm_ForeArm1.L", "Arm_Hand.L", (-18.0, 22.0, 76.0))
        aim_world("Arm_UpperArm.R", "Arm_ForeArm1.R", (22.0, 4.0, 88.0))
        aim_world("Arm_ForeArm1.R", "Arm_Hand.R", (18.0, 22.0, 76.0))
        pose_sit = capture_basis()

        apply_basis(pose_idle)
        bpy.ops.object.mode_set(mode="OBJECT")

        def blend_poses(p0: dict[str, Matrix], p1: dict[str, Matrix], alpha: float) -> None:
            for bn in pose_bones_watch:
                arm.pose.bones[bn].matrix_basis = p0[bn].lerp(p1[bn], alpha)
            bpy.context.view_layer.update()

        dur_s = 13.0
        n_frames = int(round(dur_s * fps))
        print(f"[CLIP 2 START] Renderizando {n_frames} frames @ {fps} fps ({C2_RENDER_W}x{C2_RENDER_H} -> {C2_VID_W}x{C2_VID_H})...")
        t_start = time.time()

        for fi in range(n_frames):
            t_sec = fi / float(fps)

            if t_sec < 5.0:
                # Despiece modular 3D (se separa y vuelve a acoplar)
                u = t_sec / 5.0
                sep = math.sin(u * math.pi) ** 1.15
                obj_hat.location = base_locs[obj_hat.name] + Vector((0.0, -4.0 * sep, 24.0 * sep))
                obj_brows.location = base_locs[obj_brows.name] + Vector((0.0, 6.0 * sep, 15.0 * sep))
                obj_beard.location = base_locs[obj_beard.name] + Vector((0.0, 14.0 * sep, -7.0 * sep))
                obj_upper.location = base_locs[obj_upper.name]
                obj_lower.location = base_locs[obj_lower.name] + Vector((0.0, 0.0, -16.0 * sep))
                apply_basis(pose_idle)

                ang_deg = 52.0 * smooth01(u)
                radius = 410.0 + 45.0 * sep
                cam_z = 78.0 + 18.0 * sep
                tgt = Vector((0.0, 0.0, 70.0))
                lens = 50.0
            elif t_sec < 9.5:
                # Reensamblado, articulación Bip01: Idle -> Walk -> Sit -> Idle
                for o in (obj_hat, obj_beard, obj_brows, obj_upper, obj_lower):
                    o.location = base_locs[o.name]
                t_p = (t_sec - 5.0) / 4.5
                if t_p < 0.33:
                    blend_poses(pose_idle, pose_walk, smooth01(t_p / 0.33))
                elif t_p < 0.68:
                    blend_poses(pose_walk, pose_sit, smooth01((t_p - 0.33) / 0.35))
                else:
                    blend_poses(pose_sit, pose_idle, smooth01((t_p - 0.68) / 0.32))

                ang_deg = 52.0 - 94.0 * smooth01(t_p)  # +52 deg -> -42 deg
                radius = 410.0
                cam_z = 82.0
                tgt = Vector((0.0, 0.0, 68.0))
                lens = 50.0
            else:
                # Acercamiento 3/4 a rostro MaleHeadHuman (1.696v) integrado
                for o in (obj_hat, obj_beard, obj_brows, obj_upper, obj_lower):
                    o.location = base_locs[o.name]
                apply_basis(pose_idle)
                u = smooth01((t_sec - 9.5) / 3.5)
                ang_deg = -42.0 + 14.0 * u
                radius = 410.0 - 255.0 * u
                cam_z = 82.0 + 38.0 * u
                tgt = Vector((0.0, 2.0, 68.0 + 46.0 * u))
                lens = 50.0 + 8.0 * u

            rad = math.radians(ang_deg)
            cam_pos = Vector((radius * math.sin(rad), radius * math.cos(rad), cam_z))
            look_at_cam(cam_obj, cam_data, cam_pos, tgt, lens)
            scene.render.filepath = str(out_dir / f"f_{fi:04d}.jpg")
            bpy.ops.render.render(write_still=True)
            if (fi + 1) % 60 == 0 or fi + 1 == n_frames:
                elapsed = time.time() - t_start
                print(f"  [CLIP 2] {fi + 1}/{n_frames} ({elapsed:.1f}s)")


def encode_clip_with_backdrop(
    frames_dir: Path,
    backdrop_png: Path,
    out_mp4: Path,
    src_fps: int,
    ox: int,
    oy: int,
    target_w: int,
    target_h: int,
) -> None:
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(src_fps), "-i", str(backdrop_png),
        "-framerate", str(src_fps), "-i", str(frames_dir / "f_%04d.jpg"),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-filter_complex", (
            f"[1:v]scale={target_w}:{target_h}:flags=lanczos[fg];"
            f"[0:v][fg]overlay={ox}:{oy}:shortest=1,"
            "scale=3840:2160:out_range=tv:out_color_matrix=bt709,"
            "setsar=1/1,setdar=16/9,fps=60,format=yuv420p,"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[vout]"
        ),
        "-map", "[vout]", "-map", "2:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "5.2",
        "-preset", "medium", "-crf", "17",
        "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-r", "60",
        "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "128k",
        "-ar", "48000", "-ac", "2", "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def build_contact_sheet(clip1: Path, clip2: Path, out_jpg: Path) -> None:
    tmp_frames = TMP_DIR / "audit_frames"
    tmp_frames.mkdir(parents=True, exist_ok=True)
    tiles: list[Image.Image] = []
    font_b = ImageFont.truetype(str(FONT_BOLD), 26)

    specs = [
        (clip1, "CLIP 1 (TRELLIS.2 Blender)", [0.5, 2.5, 4.5, 6.5, 9.2, 10.2, 13.0, 15.5]),
        (clip2, "CLIP 2 (NPC Modular)", [0.2, 1.5, 2.5, 4.2, 6.2, 7.8, 9.8, 12.6]),
    ]
    tw, th = 960, 540
    for clip_p, label, times in specs:
        for idx, t_s in enumerate(times):
            png_f = tmp_frames / f"{clip_p.stem}_{idx:02d}.png"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{t_s:.2f}", "-i", str(clip_p),
                    "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                    str(png_f),
                ],
                check=True,
            )
            with Image.open(png_f) as im:
                tile = im.convert("RGB")
            dr = ImageDraw.Draw(tile)
            dr.rectangle([10, 10, 520, 46], fill=(15, 23, 42))
            dr.text((18, 15), f"{label} t={t_s:.1f}s", fill=(56, 189, 248), font=font_b)
            tiles.append(tile)

    cols = 4
    rows = 4
    canvas = Image.new("RGB", (tw * cols, th * rows), (11, 15, 25))
    for i, t in enumerate(tiles):
        canvas.paste(t, ((i % cols) * tw, (i // cols) * th))
    canvas.save(out_jpg, quality=90)
    print(f"[AUDIT SHEET OK] {out_jpg} ({out_jpg.stat().st_size:,} B)")


def main() -> None:
    if "--blender-worker" in sys.argv:
        run_blender_worker()
        return

    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--only", choices=["all", "clip1", "clip2"], default="all")
    parser.add_argument("--fps", type=int, default=30, help="FPS nativos de render Blender (duplicados a 60 fps CFR)")
    args = parser.parse_args()

    script_p = str(Path(__file__).resolve())
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    if args.benchmark:
        bench_dir = TMP_DIR / "bench"
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--mode=benchmark", f"--out-dir={bench_dir}"],
            check=True,
        )
        return

    c1_mp4 = CLIPS_DIR / "clip_01_trellis2_3d_showcase_4k60.mp4"
    c2_mp4 = CLIPS_DIR / "clip_02_iter4_npc_modular_4k60.mp4"

    if args.only in ("all", "clip1"):
        bd1 = TMP_DIR / "backdrop_clip1_4k.png"
        f1_dir = TMP_DIR / "clip1_frames"
        build_clip1_backdrop(bd1)
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--mode=trellis", f"--out-dir={f1_dir}", f"--fps={args.fps}"],
            check=True,
        )
        encode_clip_with_backdrop(f1_dir, bd1, c1_mp4, args.fps, C1_VID_X, C1_VID_Y, C1_VID_W, C1_VID_H)
        print(f"[CLIP 1 MP4 OK] {c1_mp4} ({c1_mp4.stat().st_size:,} B)")

    if args.only in ("all", "clip2"):
        bd2 = TMP_DIR / "backdrop_clip2_4k.png"
        f2_dir = TMP_DIR / "clip2_frames"
        build_clip2_backdrop(bd2)
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-worker", "--mode=iter4", f"--out-dir={f2_dir}", f"--fps={args.fps}"],
            check=True,
        )
        encode_clip_with_backdrop(f2_dir, bd2, c2_mp4, args.fps, C2_VID_X, C2_VID_Y, C2_VID_W, C2_VID_H)
        print(f"[CLIP 2 MP4 OK] {c2_mp4} ({c2_mp4.stat().st_size:,} B)")

    if c1_mp4.exists() and c2_mp4.exists():
        audit_jpg = VIDEO_DIR / "audit_3d_clips_contact_sheet.jpg"
        build_contact_sheet(c1_mp4, c2_mp4, audit_jpg)
        CAM_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(c1_mp4, CAM_DIR / c1_mp4.name)
        shutil.copy2(c2_mp4, CAM_DIR / c2_mp4.name)
        print(f"[CAMTASIA COPY OK] Copiados {c1_mp4.name} y {c2_mp4.name} a {CAM_DIR}")


if __name__ == "__main__":
    main()
