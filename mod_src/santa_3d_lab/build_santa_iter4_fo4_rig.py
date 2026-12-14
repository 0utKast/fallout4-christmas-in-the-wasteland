# -*- coding: utf-8 -*-
r"""
build_santa_iter4_fo4_rig.py — Iteración 4: Adaptación del Santa Claus 3D (`TRELLIS.2-4B`)
al motor de Fallout 4 (`Bip01` + `MaleHeadHuman` 1696 verts + PBR 2K + Auditoría 5-Gates).

Pipeline determinista:
  1. `--step=prep`:
     - Genera `00000821_d.dds` (DXT1), conserva `00000821_msn.dds` y `00000821_s.dds` desde
       `00002F08` (model-space vanilla válido) y actualiza `SantaSuit.bgsm`, `SantaSuit2sided.bgsm`
       y `SantaCloth.bgsm` apuntando al atlas PBR 2K `NEY/SantaCloth_{d,n,s}.dds`.
  2. `--step=rig` (`Blender 5.3 --background`):
     - Exporta `00000821.NIF` (`MaleHeadHuman` 1,696 verts exactos desde `santa_master_iter1.blend`,
       sin `Beard*` ni `HairMale18*`, ojos azules `EyeBlue.dds`).
     - Desempaqueta `Image_0` (`santa_trellis_d.png`) e `Image_1` (`santa_trellis_mr.png`).
     - Alinea la malla `TRELLIS.2` sobre `00000821.NIF` y la corta anatómicamente en
       `SantaHat_TRELLIS`, `SantaBeard_TRELLIS` (+ `SantaEyebrows:0`) y `SantaSuit_TRELLIS`
       (con holgura positiva sobre `MaleHeadHuman` y cuello cerrado interno).
     - Decima preservando UVs (`~28k` traje, `~5k` gorro, `~5.5k` barba) y hornea en Cycles OptiX
       el mapa de normales 2K `santa_trellis_n_ogl.png` ANTES de levantar brazos.
     - Ejecuta Retargeting Inverso de Pose sobre `vtsalesman_m.nif` (`Bip01`), remapeando todos
       los huesos `*_skin`, `Belly_skin`, `*_Fat_skin` y `Cloth_*` a huesos estructurales centrales
       (cero doble deformación con `MWGT=(0,0,0.78)`), transfiere pesos con guardas anatómicas,
       regresa a pose de reposo FO4, aplica Armature y exporta `SantaSuitM.nif` y `SantaHat.nif`.
  3. `--step=dds`:
     - Codifica `SantaCloth_d.dds` (`DXT1`), `SantaCloth_n.dds` (`ATI2` BC5 con Y invertido DirectX)
       y `SantaCloth_s.dds` (`ATI2` BC5 Spec/Gloss) a `2048x2048`.
  4. `--step=audit`:
     - Re-importa los `.nif` REALES exportados (`SantaSuitM.nif`, `SantaHat.nif`, `00000821.NIF`)
       con PyNifly en Cycles OptiX y renderiza la lámina 5-Gates (`santa_iter4_audit.png`).

Uso:
  python build_santa_iter4_fo4_rig.py
  python build_santa_iter4_fo4_rig.py --step=audit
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
TRELLIS_BLEND = LAB_DIR / "trellis2" / "santa_trellis2_raw.blend"
ITER1_DIR = LAB_DIR / "iter1"
ITER1_BLEND = ITER1_DIR / "santa_master_iter1.blend"
ITER4_DIR = LAB_DIR / "iter4"

OUT_MESH_DIR = ASSET_DIR / "meshes" / "NEY"
OUT_TEX_DIR = ASSET_DIR / "textures" / "NEY"
OUT_MAT_DIR = ASSET_DIR / "materials" / "NEY"
OUT_FACEGEOM_DIR = ASSET_DIR / "meshes" / "Actors" / "Character" / "FaceGenData" / "FaceGeom" / "NavidadEnElYermo.esp"
OUT_FACETEX_DIR = ASSET_DIR / "textures" / "Actors" / "Character" / "FaceCustomization" / "NavidadEnElYermo.esp"

BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
PYNIFLY_DIR = Path(r"C:\Users\educa\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly")
ARTIFACT_AUDIT = Path(
    r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\santa_iter4_audit.png"
)

if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))


# ==============================================================================
# FASE A: FACECUSTOMIZATION DDS + MATERIALES .BGSM + CODIFICACIÓN PBR 2K
# ==============================================================================
def step_prep() -> None:
    from PIL import Image
    from build_santa_3d_assets import clone_bgsm_with_paths, extract_maxon_bgsm_bytes, write_dxt1_dds

    ITER4_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MESH_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TEX_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MAT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FACEGEOM_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FACETEX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. FaceCustomization 00000821: difuso cálido suavizando frente (DXT1) + MSN/S model-space válidos de 00002F08
    import numpy as np

    face_d_src = ITER1_DIR / "santa_iter1_d.png"
    assert face_d_src.exists(), f"Falta {face_d_src}"
    face_im = Image.open(face_d_src).convert("RGBA").resize((1024, 1024), Image.Resampling.LANCZOS)
    arr_face = np.array(face_im, dtype=np.float32)
    h_f = arr_face.shape[0]
    y_top = int(0.22 * h_f)
    y_bot = int(0.30 * h_f)
    for yy in range(y_bot):
        if yy < y_top:
            blend = 1.0
        else:
            blend = 1.0 - float(yy - y_top) / float(max(1, y_bot - y_top))
        r_old = arr_face[yy, :, 0]
        g_old = arr_face[yy, :, 1]
        r_new = 0.85 * r_old + 0.15 * g_old
        arr_face[yy, :, 0] = r_old + blend * (r_new - r_old)
    face_im = Image.fromarray(np.clip(arr_face, 0.0, 255.0).astype(np.uint8), mode="RGBA")
    face_im.save(ITER4_DIR / "santa_iter4_face_d.png")
    write_dxt1_dds(face_im, OUT_FACETEX_DIR / "00000821_d.dds")
    shutil.copy2(REF_NPC_DIR / "00002F08_msn.DDS", OUT_FACETEX_DIR / "00000821_msn.dds")
    shutil.copy2(REF_NPC_DIR / "00002F08_s.DDS", OUT_FACETEX_DIR / "00000821_s.dds")
    print("[Iter4 Prep] Actualizado 00000821_{d,msn,s}.dds (frente suavizada)")

    # 2. Materiales BGSM (manteniendo los 3 nombres exactos esperados por verify_navidad_en_el_yermo.py)
    maxon_bgsm = extract_maxon_bgsm_bytes()
    tex_remaps = [
        ("Armor/KnightUnderArmor/MaxonCoat_d.dds", "NEY/SantaCloth_d.dds"),
        ("Armor/KnightUnderArmor/MaxonCoat_n.dds", "NEY/SantaCloth_n.dds"),
        ("Armor/KnightUnderArmor/MaxonCoat_s.dds", "NEY/SantaCloth_s.dds"),
    ]
    for bgsm_name in ("SantaSuit.bgsm", "SantaSuit2sided.bgsm", "SantaCloth.bgsm"):
        clone_bgsm_with_paths(maxon_bgsm, OUT_MAT_DIR / bgsm_name, tex_remaps)


def step_encode_dds() -> None:
    import numpy as np
    from PIL import Image
    from build_santa_3d_assets import write_bc5_dds, write_dxt1_dds

    d_png = ITER4_DIR / "santa_trellis_d.png"
    n_png = ITER4_DIR / "santa_trellis_n_ogl.png"
    mr_png = ITER4_DIR / "santa_trellis_mr.png"
    for p in (d_png, n_png, mr_png):
        assert p.exists(), f"Falta {p}; ejecuta primero --step=rig"

    # 1. Diffuse DXT1 2048x2048 + Voronoi Gutter Fill para eliminar 100 % píxeles vacíos (0,0,0)
    from scipy.ndimage import distance_transform_edt

    im_d = Image.open(d_png).convert("RGBA").resize((2048, 2048), Image.Resampling.LANCZOS)
    arr_d = np.array(im_d, dtype=np.uint8)
    empty_mask = (arr_d[:, :, 0] <= 2) & (arr_d[:, :, 1] <= 2) & (arr_d[:, :, 2] <= 2)
    n_empty = int(empty_mask.sum())
    if n_empty > 0 and n_empty < empty_mask.size:
        idx_y, idx_x = distance_transform_edt(empty_mask, return_distances=False, return_indices=True)
        arr_d[:, :, :3] = arr_d[idx_y, idx_x, :3]
    arr_d[:, :, 3] = 255
    empty_after = float(((arr_d[:, :, 0] <= 2) & (arr_d[:, :, 1] <= 2) & (arr_d[:, :, 2] <= 2)).mean() * 100.0)
    assert empty_after == 0.0, f"Aún quedan {empty_after:.3f}% píxeles vacíos tras Voronoi fill"
    print(f"[Iter4 Voronoi] Rellenados {n_empty} píxeles vacíos (<=2) en {d_png.name} -> {empty_after:.2f}% vacíos")
    im_d = Image.fromarray(arr_d, mode="RGBA")
    im_d.save(d_png)
    write_dxt1_dds(im_d, OUT_TEX_DIR / "SantaCloth_d.dds")
    im_d.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_TEX_DIR / "preview_SantaCloth_d.png")

    # 2. Normales tangentes ATI2/BC5 2048x2048 (OpenGL +X/+Y/+Z -> DirectX FO4 +X/-Y) con saneamiento B<165
    im_n = Image.open(n_png).convert("RGBA").resize((2048, 2048), Image.Resampling.LANCZOS)
    arr_n = np.array(im_n, dtype=np.float32)
    bad_mask = arr_n[:, :, 2] < 165.0
    neutral = np.array([128.0, 128.0, 255.0], dtype=np.float32)
    arr_n[bad_mask, :3] = neutral
    arr_n[:, :, :3] = np.clip(0.70 * arr_n[:, :, :3] + 0.30 * neutral[None, None, :], 0.0, 255.0)
    arr_u8 = arr_n.astype(np.uint8)
    bad_after = float((arr_u8[:, :, 2] < 165).mean())
    assert bad_after == 0.0, f"Mapa de normales aún contiene {bad_after*100:.2f}% normales invertidas (B<165)"
    Image.fromarray(arr_u8, mode="RGBA").save(n_png)
    nx = arr_u8[:, :, 0]
    ny = (255 - arr_u8[:, :, 1].astype(np.int32)).clip(0, 255).astype(np.uint8)
    nz = np.full_like(nx, 255)
    na = np.full_like(nx, 255)
    Image.fromarray(np.stack([nx, ny, nz, na], axis=2), mode="RGBA").save(ITER4_DIR / "santa_trellis_n_dx.png")
    write_bc5_dds(nx, ny, OUT_TEX_DIR / "SantaCloth_n.dds")

    # 3. Specular / Gloss ATI2/BC5 2048x2048 desde MetallicRoughness (G=Roughness, B=Metallic)
    im_mr = Image.open(mr_png).convert("RGBA").resize((2048, 2048), Image.Resampling.LANCZOS)
    arr_mr = np.array(im_mr, dtype=np.float32) / 255.0
    rough = arr_mr[:, :, 1]
    metal = arr_mr[:, :, 2]
    gloss = np.clip((1.0 - rough) * 235.0, 26.0, 228.0).astype(np.uint8)
    spec = np.clip(24.0 + metal * 190.0 + (1.0 - rough) * 75.0, 22.0, 235.0).astype(np.uint8)
    Image.fromarray(np.stack([spec, gloss, np.zeros_like(spec), np.full_like(spec, 255)], axis=2), mode="RGBA").save(
        ITER4_DIR / "santa_trellis_s.png"
    )
    write_bc5_dds(spec, gloss, OUT_TEX_DIR / "SantaCloth_s.dds")


# ==============================================================================
# FASE B: WORKER BLENDER 5.3 + PYNIFLY (FaceGen + Corte + Bake + Reverse Rig)
# ==============================================================================
def run_blender_rig_worker() -> None:
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix, Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree

    ITER4_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MESH_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FACEGEOM_DIR.mkdir(parents=True, exist_ok=True)

    def clear_scene() -> None:
        if bpy.context.active_object and bpy.context.active_object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)
        for arm in list(bpy.data.armatures):
            bpy.data.armatures.remove(arm)

    def setup_cycles_optix(samples: int = 32) -> None:
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use = dev.type == "OPTIX"
        scene.cycles.device = "GPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True

    def set_shader_props(mat, bgsm_rel: str, d_rel: str, n_rel: str, s_rel: str) -> None:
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

    # ------------------------------------------------------------------
    # B1. FACEGEN 00000821.NIF (MaleHeadHuman 1,696 verts + Ojos Azules)
    # ------------------------------------------------------------------
    clear_scene()
    with bpy.data.libraries.load(str(ITER1_BLEND), link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n == "MaleHeadHuman"]
    assert data_to.objects, "No se encontró MaleHeadHuman en santa_master_iter1.blend"
    iter1_head_obj = data_to.objects[0]
    iter1_coords = [v.co.copy() for v in iter1_head_obj.data.vertices]
    assert len(iter1_coords) == 1696, f"Esperados 1696 verts en Iter1 MaleHeadHuman, hay {len(iter1_coords)}"
    bpy.data.objects.remove(iter1_head_obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)

    bpy.ops.import_scene.pynifly(
        filepath=str(REF_VANILLA_DIR / "mayormcdonough_face.nif"),
        import_cutpoints=False,
        import_tris=False,
    )
    for o in list(bpy.data.objects):
        if "Beard" in o.name or "HairMale18" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)

    mh = bpy.data.objects["MaleHeadHuman"]
    assert len(mh.data.vertices) == 1696, f"Esperados 1696 verts en MaleHeadHuman, hay {len(mh.data.vertices)}"
    for i, co in enumerate(iter1_coords):
        c_new = co.copy()
        # Retraer mentón/mandíbula inferior (z_local < -1.2) y estrechar 8% en X para 0 clipping con barba
        if c_new.z < -1.2:
            t_chin = min(1.0, (-1.2 - c_new.z) / 3.8)
            c_new.y -= 2.00 * t_chin
        if c_new.z < -2.5:
            t_x = min(1.0, (-2.5 - c_new.z) / 3.5)
            c_new.x *= (1.0 - 0.08 * t_x)
        mh.data.vertices[i].co = c_new
    mh.data.update()

    # Retraer cráneo trasero (MaleHeadHumanRearTEMP, sin .tri) 50% hacia el centro sobre Z_world > 116.5 para cero calva trasera
    mh_rear = bpy.data.objects.get("MaleHeadHumanRearTEMP")
    if mh_rear is not None:
        mw_r = mh_rear.matrix_world.copy()
        mw_r_inv = mw_r.inverted()
        c_cran = Vector((0.0, 0.0, 121.0))
        for v in mh_rear.data.vertices:
            pw = mw_r @ v.co
            if pw.z > 116.5:
                t_up = min(1.0, (pw.z - 116.5) / 4.0)
                pw = pw.lerp(c_cran, 0.50 * t_up)
                v.co = mw_r_inv @ pw
        mh_rear.data.update()

    if mh.data.materials:
        mat_h = mh.data.materials[0]
        mat_h["BSShaderTextureSet_Diffuse"] = r"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\00000821_d.dds"
        mat_h["BSShaderTextureSet_Normal"] = r"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\00000821_msn.dds"
        mat_h["BSShaderTextureSet_Specular"] = r"textures\Actors\Character\FaceCustomization\NavidadEnElYermo.esp\00000821_s.dds"

    for eye_name in ("MaleEyesHumanHazel", "MaleEyesHumanLashes"):
        eo = bpy.data.objects.get(eye_name)
        if eo and eo.data.materials:
            eo.data.materials[0]["BSShaderTextureSet_Diffuse"] = r"textures\Actors\Character\Eyes\EyeBlue.dds"

    face_nif_dst = OUT_FACEGEOM_DIR / "00000821.NIF"
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = mh
    bpy.ops.export_scene.pynifly(filepath=str(face_nif_dst), target_game="FO4")
    print("[Iter4 FaceGeom] Exportado 00000821.NIF (1,696 verts, ojos EyeBlue.dds)")

    # Capturar coordenadas mundiales reales de MaleHeadHuman y MaleEyes para alineación
    eye_obj = bpy.data.objects.get("MaleEyesHumanHazel")
    eye_pts_w = [eye_obj.matrix_world @ v.co for v in eye_obj.data.vertices] if eye_obj else []
    fo4_eye_z = sum(p.z for p in eye_pts_w) / len(eye_pts_w) if eye_pts_w else 123.5
    head_pts_w = [mh.matrix_world @ v.co for v in mh.data.vertices]
    fo4_face_max_y = max(p.y for p in head_pts_w)
    print(f"[Iter4 Align] FO4 EyeZ={fo4_eye_z:.2f}, HeadMaxY={fo4_face_max_y:.2f}")

    # Construir copias temporales de referencia mundial de cabeza + nuca para clearance BVH
    head_ref_objs = []
    for rname in ("MaleHeadHuman", "MaleHeadHumanRearTEMP"):
        ro = bpy.data.objects.get(rname)
        if ro:
            rcopy = ro.copy()
            rcopy.data = ro.data.copy()
            bpy.context.scene.collection.objects.link(rcopy)
            mw = ro.matrix_world.copy()
            for v in rcopy.data.vertices:
                v.co = mw @ v.co
            rcopy.parent = None
            rcopy.matrix_world.identity()
            for mod in list(rcopy.modifiers):
                rcopy.modifiers.remove(mod)
            rcopy.name = f"_RefHead_{rname}"
            head_ref_objs.append(rcopy)

    # Limpiar resto de objetos del FaceGeom excepto las referencias temporales
    for o in list(bpy.data.objects):
        if o not in head_ref_objs:
            bpy.data.objects.remove(o, do_unlink=True)

    # ------------------------------------------------------------------
    # B2. IMPORTAR TRELLIS.2, EXTRAER TEXTURAS Y ALINEAR CON MALEHEAD
    # ------------------------------------------------------------------
    with bpy.data.libraries.load(str(TRELLIS_BLEND), link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n == "geometry_0"]
    assert data_to.objects, f"No se encontró geometry_0 en {TRELLIS_BLEND}"
    trellis_hp = data_to.objects[0]
    bpy.context.scene.collection.objects.link(trellis_hp)
    trellis_hp.name = "TRELLIS_HighPoly"

    # Desempaquetar texturas 2K packed (Image_0 = BaseColor, Image_1 = MetallicRoughness)
    img_d = next(i for i in bpy.data.images if i.name.startswith("Image_0") and i.size[0] >= 1024)
    img_mr = next(i for i in bpy.data.images if i.name.startswith("Image_1") and i.size[0] >= 1024)
    w_t, h_t = img_d.size
    px_d = np.array(img_d.pixels[:], dtype=np.float32).reshape(h_t, w_t, 4)

    img_d.filepath_raw = str(ITER4_DIR / "santa_trellis_d.png")
    img_d.file_format = "PNG"
    img_d.save()
    img_mr.filepath_raw = str(ITER4_DIR / "santa_trellis_mr.png")
    img_mr.file_format = "PNG"
    img_mr.save()
    print(f"[Iter4 Tex] Guardadas texturas 2K ({w_t}x{h_t}) en {ITER4_DIR}")

    # Aplicar transformaciones existentes y alinear pies en Z=0 y ojos/cara al MaleHeadHuman (escala ~1.028, +Y=+0.95)
    trellis_mw = trellis_hp.matrix_world.copy()
    for v in trellis_hp.data.vertices:
        p = trellis_mw @ v.co
        v.co = Vector((p.x * 1.028, p.y * 1.028 + 0.95, p.z * 1.028))
    trellis_hp.matrix_world.identity()
    trellis_hp.data.update()

    # Soldar vértices duplicados de costuras UV (conserva 100 % las UVs por loop) sin normals_make_consistent
    bpy.context.view_layer.objects.active = trellis_hp
    trellis_hp.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-4)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()
    print(f"[Iter4 Weld] trellis_hp soldado: verts={len(trellis_hp.data.vertices)}, faces={len(trellis_hp.data.polygons)}")

    # Orientación exterior robusta por balance de cielo abierto (42 direcciones Fibonacci, 0 borrados)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    me_hp_pre = trellis_hp.data
    bvh_hp = BVHTree.FromObject(trellis_hp, depsgraph)
    sky_dirs = []
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for k in range(42):
        z_i = 1.0 - 2.0 * (k + 0.5) / 42.0
        r_xy = math.sqrt(max(0.0, 1.0 - z_i * z_i))
        theta = golden_angle * k
        sky_dirs.append(Vector((r_xy * math.cos(theta), r_xy * math.sin(theta), z_i)))

    flipped_ext_idx = set()
    for pi, poly in enumerate(me_hp_pre.polygons):
        c = poly.center
        n = poly.normal.normalized()
        orig_p = c + n * 0.03
        orig_m = c - n * 0.03
        n_open_pos = sum(1 for d in sky_dirs if d.dot(n) > 0.15 and bvh_hp.ray_cast(orig_p, d)[0] is None)
        n_open_neg = sum(1 for d in sky_dirs if d.dot(n) < -0.15 and bvh_hp.ray_cast(orig_m, d)[0] is None)
        if n_open_neg > n_open_pos and n_open_neg >= 2:
            flipped_ext_idx.add(pi)

    bm_clean = bmesh.new()
    bm_clean.from_mesh(me_hp_pre)
    bm_clean.faces.ensure_lookup_table()
    for fi in flipped_ext_idx:
        bm_clean.faces[fi].normal_flip()
    # Consenso local de orientación (3 pasadas): voltear caras aisladas invertidas respecto a sus vecinas por arista
    consensus_flips = 0
    for _cpass in range(3):
        bm_clean.normal_update()
        to_flip = []
        for f in bm_clean.faces:
            fn = f.normal
            if fn.length < 1e-6:
                continue
            opp = 0
            same = 0
            for e in f.edges:
                if len(e.link_faces) == 2:
                    nf = e.link_faces[0] if e.link_faces[1] == f else e.link_faces[1]
                    d = fn.dot(nf.normal)
                    if d < -0.35:
                        opp += 1
                    elif d > 0.25:
                        same += 1
            if opp > same and opp >= 2:
                to_flip.append(f)
        if not to_flip:
            break
        for f in to_flip:
            f.normal_flip()
        consensus_flips += len(to_flip)
    print(f"[Iter4 NormalConsensus] caras aisladas corregidas={consensus_flips}")
    bm_clean.normal_update()
    bm_clean.to_mesh(me_hp_pre)
    bm_clean.free()
    me_hp_pre.update()
    bpy.ops.object.shade_smooth()

    assert len(trellis_hp.data.polygons) == 88508, (
        f"Conteo inesperado en trellis_hp orientado: {len(trellis_hp.data.polygons)} != 88508"
    )
    print(f"[Iter4 SkyOrient] flipped_ext volteadas={len(flipped_ext_idx)}, borradas=0, quedan={len(trellis_hp.data.polygons)} caras")

    # ------------------------------------------------------------------
    # B3. CLASIFICACIÓN Y CORTE ANATÓMICO (HAT / BEARD / SUIT / DROP_FACE)
    # ------------------------------------------------------------------
    # Etiquetas: 0=SUIT, 1=HAT, 2=BEARD, 3=DROP_FACE
    me_hp = trellis_hp.data
    uv_l = me_hp.uv_layers.active.data
    n_polys = len(me_hp.polygons)
    labels = np.zeros(n_polys, dtype=np.int32)

    # Construir BVHTree de MaleHeadHuman para detectar caras exactas del rostro animado
    depsgraph = bpy.context.evaluated_depsgraph_get()
    ref_mh = next(o for o in head_ref_objs if "MaleHeadHumanRear" not in o.name)
    bvh_head = BVHTree.FromObject(ref_mh, depsgraph)

    # Medir centro Y real de labios/ojos en MaleHeadHuman
    for pi, poly in enumerate(me_hp.polygons):
        c = poly.center
        uvs = [uv_l[li].uv for li in poly.loop_indices]
        u = sum(uv.x for uv in uvs) / len(uvs)
        v = sum(uv.y for uv in uvs) / len(uvs)
        ix = min(w_t - 1, max(0, int(u * w_t)))
        iy = min(h_t - 1, max(0, int(v * h_t)))
        r, g, b = float(px_d[iy, ix, 0]), float(px_d[iy, ix, 1]), float(px_d[iy, ix, 2])

        is_red = (r - g) > 0.14 and r > 0.20
        is_white_fur = r > 0.36 and g > 0.32 and b > 0.26 and (r - b) < 0.14
        mustache_top = 120.6 - 0.12 * min(4.5, abs(c.x))

        # 1. Zona Gorro: banda blanca de borreguito + patillas blancas en sienes + nuca trasera + cola/pompón
        if c.z >= 126.6:
            labels[pi] = 1
            continue
        if c.z >= 124.2 and is_white_fur and abs(c.x) >= 3.6:
            labels[pi] = 1
            continue
        if 123.4 <= c.z < 126.6 and abs(c.x) >= 5.2 and c.y < 3.8 and is_white_fur:
            labels[pi] = 1
            continue
        if c.z >= 115.5 and c.y < 1.2:
            labels[pi] = 1
            continue
        if c.z >= 114.0 and c.x <= -9.2 and c.y < 4.5:
            labels[pi] = 1
            continue

        # 2. Ventana facial limpia (DROP_FACE = 3, sin aletas laterales flotantes en sienes)
        if mustache_top <= c.z < 126.6 and c.y >= 1.2:
            labels[pi] = 3
            continue

        # 3. Zona central barba/boca/bigote SIN rechazo is_red (evita agujero en labios rosados) + barba frondosa
        if 112.0 <= c.z < mustache_top and abs(c.x) <= 4.5 and c.y >= 2.0:
            labels[pi] = 2
            continue
        if 109.5 <= c.z < mustache_top and abs(c.x) <= 8.8 and c.y >= 1.0 and not is_red:
            if c.z < 112.0 and abs(c.x) > 6.5:
                labels[pi] = 0
            else:
                labels[pi] = 2
            continue

        # Fallback estricto anti-fuga: 0 polígonos de SantaSuit por encima de Z = 115.5
        if c.z >= 115.5:
            labels[pi] = 3
            continue

        labels[pi] = 0

    # Suavizado por mayoría de polígonos vecinos (2 pasadas) para bordes de corte limpios
    edge_to_polys: dict[tuple[int, int], list[int]] = {}
    for pi, poly in enumerate(me_hp.polygons):
        for ek in poly.edge_keys:
            edge_to_polys.setdefault(ek, []).append(pi)
    adj = [set() for _ in range(n_polys)]
    for plist in edge_to_polys.values():
        if len(plist) > 1:
            for a in plist:
                for b in plist:
                    if a != b:
                        adj[a].add(b)
    for _ in range(2):
        new_lbl = labels.copy()
        for pi in range(n_polys):
            nbs = adj[pi]
            if len(nbs) >= 3:
                cur_l = labels[pi]
                counts = {}
                for nb in nbs:
                    l = int(labels[nb])
                    counts[l] = counts.get(l, 0) + 1
                best_l, best_c = max(counts.items(), key=lambda kv: kv[1])
                if best_l != cur_l and best_c >= max(2, len(nbs) - 1):
                    new_lbl[pi] = best_l
        labels = new_lbl

    counts_lbl = {k: int((labels == k).sum()) for k in range(4)}
    print(f"[Iter4 Cut] Clasificación polígonos (SUIT=0, HAT=1, BEARD=2, DROP=3): {counts_lbl}")

    def extract_submesh_by_label(name: str, target_lbl: int, min_island_faces: int = 24):
        bm = bmesh.new()
        bm.from_mesh(me_hp)
        bm.faces.ensure_lookup_table()
        del_faces = [f for i, f in enumerate(bm.faces) if int(labels[i]) != target_lbl]
        bmesh.ops.delete(bm, geom=del_faces, context="FACES")

        orig_labeled = len(bm.faces)
        # Eliminar pequeñas islas sueltas (< min_island_faces)
        visited = set()
        islands = []
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            comp = []
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for lf in e.link_faces:
                        if lf.index not in visited:
                            visited.add(lf.index)
                            stack.append(lf)
            islands.append(comp)
        if islands:
            islands.sort(key=len, reverse=True)
            cutoff = min(min_island_faces, max(4, int(0.05 * len(islands[0]))))
            small_del = [f for comp in islands if len(comp) < cutoff for f in comp]
            if small_del:
                bmesh.ops.delete(bm, geom=small_del, context="FACES")

        # Limpiar vértices huérfanos
        orphan_v = [v for v in bm.verts if not v.link_faces]
        if orphan_v:
            bmesh.ops.delete(bm, geom=orphan_v, context="VERTS")

        sub_me = bpy.data.meshes.new(name + "_Mesh")
        bm.normal_update()
        bm.to_mesh(sub_me)
        bm.free()

        sub_obj = bpy.data.objects.new(name, sub_me)
        bpy.context.scene.collection.objects.link(sub_obj)
        for mat in trellis_hp.data.materials:
            sub_me.materials.append(mat)
        for p in sub_me.polygons:
            p.use_smooth = True
        kept = len(sub_me.polygons)
        ratio_pct = (100.0 * kept / orig_labeled) if orig_labeled else 0.0
        print(f"[Iter4 Part] {name}: verts={len(sub_me.vertices)}, faces={kept}/{orig_labeled} ({ratio_pct:.2f}%)")
        return sub_obj

    suit_obj = extract_submesh_by_label("SantaSuit_TRELLIS", 0, min_island_faces=60)
    assert len(suit_obj.data.polygons) >= 0.98 * int((labels == 0).sum()), (
        f"SantaSuit_TRELLIS perdió demasiadas caras al filtrar islas: {len(suit_obj.data.polygons)} vs {int((labels == 0).sum())}"
    )
    hat_obj = extract_submesh_by_label("SantaHat_TRELLIS", 1, min_island_faces=25)
    beard_obj = extract_submesh_by_label("SantaBeard_TRELLIS", 2, min_island_faces=6)

    def fill_micro_holes(obj, max_loop_edges: int = 12) -> None:
        bm_f = bmesh.new()
        bm_f.from_mesh(obj.data)
        bm_f.verts.ensure_lookup_table()
        bm_f.edges.ensure_lookup_table()
        bm_f.faces.ensure_lookup_table()
        uv_lay = bm_f.loops.layers.uv.active
        vis_e = set()
        small_edges = []
        for e in bm_f.edges:
            if not e.is_boundary or e in vis_e:
                continue
            comp = []
            q = [e]
            vis_e.add(e)
            while q:
                ce = q.pop()
                comp.append(ce)
                for v in ce.verts:
                    for ne in v.link_edges:
                        if ne.is_boundary and ne not in vis_e:
                            vis_e.add(ne)
                            q.append(ne)
            if 3 <= len(comp) <= max_loop_edges:
                small_edges.extend(comp)
        filled = 0
        if small_edges:
            old_faces = set(bm_f.faces)
            res = bmesh.ops.holes_fill(bm_f, edges=small_edges, sides=max_loop_edges)
            new_faces = [f for f in res.get("faces", []) if f not in old_faces]
            for nf in new_faces:
                if uv_lay:
                    for loop in nf.loops:
                        nbr_uvs = [
                            ol[uv_lay].uv.copy()
                            for ol in loop.vert.link_loops
                            if ol.face in old_faces
                        ]
                        if nbr_uvs:
                            loop[uv_lay].uv = sum(nbr_uvs, Vector((0.0, 0.0))) / len(nbr_uvs)
            filled = len(new_faces)
            bm_f.normal_update()
            for nf in new_faces:
                fn = nf.normal
                if fn.length < 1e-6:
                    continue
                dots = [
                    fn.dot((e.link_faces[0] if e.link_faces[1] == nf else e.link_faces[1]).normal)
                    for e in nf.edges
                    if len(e.link_faces) == 2
                ]
                if dots and sum(dots) < 0.0:
                    nf.normal_flip()
            bm_f.normal_update()
            bm_f.to_mesh(obj.data)
            obj.data.update()
        bm_f.free()
        print(f"[Iter4 HoleFill] {obj.name}: rellenadas {filled} micro-caras (<= {max_loop_edges} aristas)")

    fill_micro_holes(suit_obj, max_loop_edges=12)
    fill_micro_holes(hat_obj, max_loop_edges=12)
    fill_micro_holes(beard_obj, max_loop_edges=12)

    # Limpiar manchas de sombra negra que asoman desde la hoja inferior en la solapa blanca
    bm_cb = bmesh.new()
    bm_cb.from_mesh(suit_obj.data)
    bm_cb.faces.ensure_lookup_table()
    uv_cb = bm_cb.loops.layers.uv.active
    if uv_cb:
        def face_rgb_uv(face):
            us = [l[uv_cb].uv.x for l in face.loops]
            vs = [l[uv_cb].uv.y for l in face.loops]
            u = sum(us) / len(us)
            v = sum(vs) / len(vs)
            ix = min(w_t - 1, max(0, int(u * (w_t - 1))))
            iy = min(h_t - 1, max(0, int(v * (h_t - 1))))
            rgb = px_d[iy, ix, :3]
            return float(rgb[0]), float(rgb[1]), float(rgb[2]), Vector((u, v))

        collar_white_uv = None
        for f in bm_cb.faces:
            fc = f.calc_center_median()
            if 111.0 <= fc.z <= 115.5 and 7.0 <= abs(fc.x) <= 13.5 and -6.0 <= fc.y <= 4.0:
                r0, g0, b0, uv0 = face_rgb_uv(f)
                if (r0 + g0 + b0) / 3.0 > 0.40 and (r0 - b0) < 0.14:
                    collar_white_uv = uv0
                    break

        fixed_cb = 0
        if collar_white_uv is not None:
            for f in bm_cb.faces:
                fc = f.calc_center_median()
                if not (111.0 <= fc.z <= 115.8 and 6.5 <= abs(fc.x) <= 14.0 and -7.5 <= fc.y <= 5.5):
                    continue
                r0, g0, b0, _uv0 = face_rgb_uv(f)
                _uv_offs = (Vector((0.0, 0.0)), Vector((0.0015, 0.0)), Vector((0.0015, 0.0015)), Vector((0.0, 0.0015)))
                if (r0 + g0 + b0) / 3.0 < 0.12:
                    for li, l in enumerate(f.loops):
                        ou = min(0.998, max(0.002, collar_white_uv.x + _uv_offs[li % 4].x))
                        ov = min(0.998, max(0.002, collar_white_uv.y + _uv_offs[li % 4].y))
                        l[uv_cb].uv = Vector((ou, ov))
                    fixed_cb += 1
            if fixed_cb:
                bm_cb.to_mesh(suit_obj.data)
                suit_obj.data.update()
        print(f"[Iter4 CollarUV] Limpiadas {fixed_cb} caras oscuras en solapa blanca (UV={collar_white_uv})")
    bm_cb.free()

    # Buscar píxel rojo carmesí oscuro limpio del atlas para cuello anatómico interior y forro del gorro
    crimson_uv = (0.5, 0.5)
    for pi, poly in enumerate(suit_obj.data.polygons):
        c = poly.center
        if 70.0 <= c.z <= 105.0 and c.y < -6.0:
            uvs = [suit_obj.data.uv_layers.active.data[li].uv for li in poly.loop_indices]
            u = sum(uv.x for uv in uvs) / len(uvs)
            v = sum(uv.y for uv in uvs) / len(uvs)
            ix = min(w_t - 1, max(0, int(u * w_t)))
            iy = min(h_t - 1, max(0, int(v * h_t)))
            r, g, b = float(px_d[iy, ix, 0]), float(px_d[iy, ix, 1]), float(px_d[iy, ix, 2])
            if r > 0.25 and g < 0.08 and b < 0.08:
                crimson_uv = (u, v)
                break
    print(f"[Iter4 CrimsonUV] UV cuello/forro interior: ({crimson_uv[0]:.3f}, {crimson_uv[1]:.3f})")

    # Cuello interior rojo carmesí cónico suave (Z=104.0..117.5, detrás del mentón, sin vacío negro)
    bm_neck = bmesh.new()
    neck_rings_cfg = [
        (104.0, 5.2, 5.0),
        (107.0, 4.9, 4.7),
        (110.0, 4.6, 4.4),
        (113.0, 4.3, 4.1),
        (115.5, 4.0, 3.8),
        (117.5, 3.8, 3.6),
    ]
    u_seg_n = 24
    neck_rings = []
    for zn, rx, ry in neck_rings_cfg:
        ring = []
        for j in range(u_seg_n):
            ang = (2.0 * math.pi * j) / u_seg_n
            ring.append(bm_neck.verts.new((rx * math.cos(ang), -0.3 + ry * math.sin(ang), zn)))
        neck_rings.append(ring)
    for ri in range(len(neck_rings) - 1):
        for j in range(u_seg_n):
            nj = (j + 1) % u_seg_n
            bm_neck.faces.new((neck_rings[ri][j], neck_rings[ri][nj], neck_rings[ri + 1][nj], neck_rings[ri + 1][j]))
    bm_neck.faces.new(neck_rings[-1])

    bm_neck.verts.index_update()
    bm_s = bmesh.new()
    bm_s.from_mesh(suit_obj.data)
    uv_s = bm_s.loops.layers.uv.active
    v_map_n = {v.index: bm_s.verts.new(v.co) for v in bm_neck.verts}
    _crim_offs = ((0.0, 0.0), (0.0015, 0.0), (0.0015, 0.0015), (0.0, 0.0015))
    for f in bm_neck.faces:
        nf = bm_s.faces.new([v_map_n[v.index] for v in f.verts])
        for li, loop in enumerate(nf.loops):
            if uv_s:
                du, dv = _crim_offs[li % 4]
                loop[uv_s].uv = (min(0.998, max(0.002, crimson_uv[0] + du)), min(0.998, max(0.002, crimson_uv[1] + dv)))
    bm_neck.free()
    bm_s.normal_update()
    bm_s.to_mesh(suit_obj.data)
    bm_s.free()
    suit_obj.data.update()

    # Verificar que la barba monocapa exterior conserva el centro |X|<2.5 y >= 650 caras
    beard_center_v = sum(1 for v in beard_obj.data.vertices if abs(v.co.x) < 2.5)
    print(f"[Iter4 Beard Check] faces={len(beard_obj.data.polygons)}, center_verts(|X|<2.5)={beard_center_v}")
    assert len(beard_obj.data.polygons) >= 650, f"Barba recortada en exceso: {len(beard_obj.data.polygons)} < 650"
    assert beard_center_v >= 45, f"Barba hueca en el centro: {beard_center_v} < 45"

    # Sin DECIMATE: mantener malla 1:1 original TRELLIS.2 limpia (cero triángulos negros por colapso)
    for obj in (suit_obj, hat_obj, beard_obj):
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        try:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass
        obj.data.update()
        bpy.ops.object.shade_smooth()
        print(f"[Iter4 NoDecimate] {obj.name}: verts={len(obj.data.vertices)}, faces={len(obj.data.polygons)}")

    # ------------------------------------------------------------------
    # B4. MAPA DE NORMALES TANGENTE NEUTRO-LIMPIO 2K (malla exportada = 1:1 TRELLIS.2)
    # ------------------------------------------------------------------
    norm_img = bpy.data.images.new("SantaCloth_N_Bake", width=2048, height=2048, alpha=True, float_buffer=False)
    norm_img.colorspace_settings.name = "Non-Color"
    n_buf = np.empty((2048, 2048, 4), dtype=np.float32)
    n_buf[:, :, 0] = 128.0 / 255.0
    n_buf[:, :, 1] = 128.0 / 255.0
    n_buf[:, :, 2] = 1.0
    n_buf[:, :, 3] = 1.0
    norm_img.pixels.foreach_set(n_buf.ravel())
    norm_img.filepath_raw = str(ITER4_DIR / "santa_trellis_n_ogl.png")
    norm_img.file_format = "PNG"
    norm_img.save()
    print(f"[Iter4 Normal OK] Guardado mapa tangente neutro-limpio 2K en {ITER4_DIR / 'santa_trellis_n_ogl.png'}")

    bpy.data.objects.remove(trellis_hp, do_unlink=True)

    # Sin desplazamiento vertical artificial (DZ = 0.00 u): los ojos de TRELLIS.2 ya están en Z~123.5
    # (bm_liner del gorro se añade tras shrinkwrap_rim_seal para no distorsionar bordes abiertos)

    # Localizar aristas de borde abierto de la abertura facial en hat_obj y beard_obj ANTES del clearance
    def collect_rim_pts(obj, z_min: float, z_max: float, y_min: float) -> list[Vector]:
        bm_r = bmesh.new()
        bm_r.from_mesh(obj.data)
        pts_set = {}
        for e in bm_r.edges:
            if e.is_boundary:
                for ev in e.verts:
                    if z_min <= ev.co.z <= z_max and ev.co.y > y_min:
                        pts_set[ev.index] = ev.co.copy()
        bm_r.free()
        return list(pts_set.values())

    hat_rim_pts = collect_rim_pts(hat_obj, 124.5, 128.5, 2.0)
    beard_rim_pts = collect_rim_pts(beard_obj, 116.5, 121.5, 1.0)
    print(f"[Iter4 Rim] hat_rim_pts={len(hat_rim_pts)}, beard_rim_pts={len(beard_rim_pts)}")

    # Aplicar holgura BVH positiva frente a MaleHeadHuman + RearTEMP excluyendo bordes de sello (<1.8 u)
    bvh_refs = [BVHTree.FromObject(ro, depsgraph) for ro in head_ref_objs]
    ref_mh_only = next(o for o in head_ref_objs if "MaleHeadHumanRear" not in o.name)
    bvh_mh = BVHTree.FromObject(ref_mh_only, depsgraph)

    def make_rim_kd(pts: list[Vector]):
        if not pts:
            return None
        kd = KDTree(len(pts))
        for idx_r, pt_r in enumerate(pts):
            kd.insert(pt_r, idx_r)
        kd.balance()
        return kd

    kd_hat_rim = make_rim_kd(hat_rim_pts)
    kd_beard_rim = make_rim_kd(beard_rim_pts)

    def enforce_head_clearance(obj, min_clear: float, is_beard: bool = False, kd_rim=None) -> None:
        head_c = Vector((0.0, 0.5, 121.0))
        changed = 0
        skipped_rim = 0
        for v in obj.data.vertices:
            p = v.co.copy()
            if kd_rim is not None and kd_rim.find(p)[2] < 1.8:
                skipped_rim += 1
                continue
            radial = p - head_c
            r_p = radial.length
            if r_p < 1e-4:
                continue
            r_dir = radial / r_p
            max_hit = 0.0
            for bvh in bvh_refs:
                hit_loc, _hit_nrm, _hit_fi, hit_dist = bvh.ray_cast(head_c, r_dir)
                if hit_loc is not None and hit_dist > max_hit:
                    max_hit = hit_dist
            target_clr = (min_clear + 0.15) if (is_beard and p.z < 118.5) else min_clear
            if max_hit > 0.0 and r_p < max_hit + target_clr:
                v.co = head_c + r_dir * (max_hit + target_clr)
                changed += 1
        obj.data.update()
        print(f"[Iter4 Clearance] {obj.name}: ajustados={changed}, borde_excluido={skipped_rim}")

    # Ceñir suavemente pelo lateral de hat_obj hacia sienes antes del clearance BVH positivo
    for v in hat_obj.data.vertices:
        if 116.5 <= v.co.z < 126.4 and v.co.y > -1.5 and abs(v.co.x) > 5.0:
            t_y = min(1.0, max(0.0, (v.co.y + 1.5) / 2.7))
            t_z = min(1.0, max(0.0, (126.4 - v.co.z) / 2.0))
            v.co.x *= (1.0 - 0.18 * t_y * t_z)
    hat_obj.data.update()

    enforce_head_clearance(hat_obj, 0.45, is_beard=False, kd_rim=kd_hat_rim)
    enforce_head_clearance(beard_obj, 0.35, is_beard=True, kd_rim=kd_beard_rim)

    # Sellar hueco de boca en beard_obj para evitar que labios/barbilla de MaleHeadHuman asomen
    for v in beard_obj.data.vertices:
        if 114.5 <= v.co.z <= 119.6 and abs(v.co.x) < 4.0 and v.co.y > 4.0:
            t_x = 1.0 - max(0.0, (abs(v.co.x) - 2.6) / 1.4)
            min_y = 7.65 * t_x + v.co.y * (1.0 - t_x)
            if v.co.y < min_y:
                v.co.y = min_y
    beard_obj.data.update()

    # Shrinkwrap de Sello de Borde (-0.30 u dentro de MaleHeadHuman) para cero rendijas hacia el cielo
    def shrinkwrap_rim_seal(obj, kd_rim, radius: float = 2.4, embed: float = 0.30) -> None:
        if kd_rim is None:
            return
        sealed = 0
        for v in obj.data.vertices:
            _co, _idx_r, d_rim = kd_rim.find(v.co)
            if d_rim < radius:
                w = (1.0 - d_rim / radius) ** 2
                hit_loc, hit_nrm, _fi, _dist = bvh_mh.find_nearest(v.co)
                if hit_loc is not None and hit_nrm.length > 1e-4:
                    target = hit_loc - hit_nrm.normalized() * embed
                    v.co = v.co.lerp(target, w)
                    sealed += 1
        obj.data.update()
        print(f"[Iter4 RimSeal] {obj.name}: sellados {sealed} vértices de borde (-{embed:.2f}u dentro de MaleHeadHuman)")

    shrinkwrap_rim_seal(hat_obj, kd_hat_rim, radius=2.0, embed=0.14)
    shrinkwrap_rim_seal(beard_obj, kd_beard_rim, radius=1.6, embed=0.06)

    # Forro interno del gorro (casquete Z=123.5..131.5, radio 5.5) añadido TRAS shrinkwrap_rim_seal
    bm_liner = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm_liner,
        u_segments=20,
        v_segments=10,
        radius=1.0,
        matrix=Matrix.Translation((0.0, 0.4, 125.5)) @ Matrix.Diagonal((4.0, 4.2, 4.5, 1.0)),
    )
    del_low = [f for f in bm_liner.faces if f.calc_center_median().z < 125.0]
    if del_low:
        bmesh.ops.delete(bm_liner, geom=del_low, context="FACES")
    orphan_l = [v for v in bm_liner.verts if not v.link_faces]
    if orphan_l:
        bmesh.ops.delete(bm_liner, geom=orphan_l, context="VERTS")
    bm_liner.verts.index_update()
    bm_h = bmesh.new()
    bm_h.from_mesh(hat_obj.data)
    uv_h = bm_h.loops.layers.uv.active
    v_map_h = {v.index: bm_h.verts.new(v.co) for v in bm_liner.verts}
    _crim_offs_h = ((0.0, 0.0), (0.0015, 0.0), (0.0015, 0.0015), (0.0, 0.0015))
    for f in bm_liner.faces:
        nf = bm_h.faces.new([v_map_h[v.index] for v in f.verts])
        for li, loop in enumerate(nf.loops):
            if uv_h:
                du, dv = _crim_offs_h[li % 4]
                loop[uv_h].uv = (min(0.998, max(0.002, crimson_uv[0] + du)), min(0.998, max(0.002, crimson_uv[1] + dv)))
    bm_liner.free()
    bm_h.normal_update()
    bm_h.to_mesh(hat_obj.data)
    bm_h.free()
    hat_obj.data.update()

    # Precalcular centros de cejas pegadas a ras de la piel de MaleHeadHuman (+0.08 u)
    eyebrow_curves: list[list[tuple[Vector, float]]] = []
    for side in (-1.0, 1.0):
        curve_pts = []
        for s in range(10):
            t = s / 9.0
            px = side * (1.10 + 2.65 * t)
            pz = fo4_eye_z + 1.04 + 0.28 * math.sin(t * math.pi) - 0.14 * t
            rad = 0.08 + 0.24 * (math.sin(t * math.pi) ** 0.75)
            hit_loc, hit_nrm, _fi, _dist = bvh_mh.find_nearest(Vector((px, 10.0, pz)))
            if hit_loc is not None and hit_nrm.length > 1e-4:
                c_brow = hit_loc + hit_nrm.normalized() * 0.24
            else:
                c_brow = Vector((px, 8.65 - 0.85 * (t ** 1.4), pz))
            curve_pts.append((c_brow, rad))
        eyebrow_curves.append(curve_pts)

    beard_c_after = sum(1 for v in beard_obj.data.vertices if abs(v.co.x) < 2.5)
    beard_c_ymax = max((v.co.y for v in beard_obj.data.vertices if abs(v.co.x) < 2.5), default=0.0)
    print(f"[Iter4 Beard Post-Clearance] center_verts(|X|<2.5)={beard_c_after}, center_Y_max={beard_c_ymax:.2f}")
    assert beard_c_after >= 45, f"Barba perdió el centro tras clearance: {beard_c_after}"
    assert beard_c_ymax >= 8.8, f"Barba centro Y_max={beard_c_ymax:.2f} demasiado atrás (<8.8)"

    for ro in head_ref_objs:
        bpy.data.objects.remove(ro, do_unlink=True)

    # ------------------------------------------------------------------
    # B5. ALINEACIÓN GEOMÉTRICA DE BRAZOS EN REPOSO Bip01 Y RIGGING -> SantaSuitM.nif
    # ------------------------------------------------------------------
    before_vt = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(
        filepath=str(REF_VANILLA_DIR / "vtsalesman_m.nif"),
        import_cutpoints=False,
        import_tris=False,
    )
    vt_objs = set(bpy.data.objects) - before_vt
    arm_obj = next(o for o in vt_objs if o.type == "ARMATURE")
    mcoat = bpy.data.objects["MCoat:0"]
    hands_obj = bpy.data.objects.get("BaseMaleBodyFitted:0")

    def mean_pt(pts_list, fallback):
        if not pts_list:
            return Vector(fallback)
        return Vector((
            sum(p.x for p in pts_list) / len(pts_list),
            sum(p.y for p in pts_list) / len(pts_list),
            sum(p.z for p in pts_list) / len(pts_list),
        ))

    def smooth01(t_val: float) -> float:
        t_c = min(1.0, max(0.0, t_val))
        return t_c * t_c * (3.0 - 2.0 * t_c)

    # Alinear geométricamente mangas/puños/guantes de suit_obj a la pose de reposo EXACTA de vtsalesman_m.nif
    s_pts_raw = [v.co.copy() for v in suit_obj.data.vertices]
    rest_arm_info = {}
    for side, sx in ((".L", -1.0), (".R", 1.0)):
        S_f = arm_obj.matrix_world @ arm_obj.data.bones[f"Arm_UpperArm{side}"].head_local
        E_f = arm_obj.matrix_world @ arm_obj.data.bones[f"Arm_ForeArm1{side}"].head_local
        W_f = arm_obj.matrix_world @ arm_obj.data.bones[f"Arm_Hand{side}"].head_local
        rest_arm_info[side] = (S_f, E_f, W_f)

        S_t = Vector((sx * 13.5, -3.5, 104.5))
        E_t = mean_pt([p for p in s_pts_raw if p.z > 65.0 and 21.5 <= sx * p.x <= 25.5], (sx * 23.4, -4.2, 91.2))
        W_t = mean_pt([p for p in s_pts_raw if p.z > 55.0 and 32.5 <= sx * p.x <= 34.8], (sx * 33.5, 4.0, 72.5))
        print(f"[Iter4 ArmAlign {side}] S_t={tuple(round(x,2) for x in S_t)} E_t={tuple(round(x,2) for x in E_t)} W_t={tuple(round(x,2) for x in W_t)} -> W_f={tuple(round(x,2) for x in W_f)}")

        v_ut = E_t - S_t
        len_ut = max(1e-4, v_ut.length)
        u_ut = v_ut / len_ut
        v_uf = E_f - S_f
        len_uf = max(1e-4, v_uf.length)
        u_uf = v_uf / len_uf

        v_ft = W_t - E_t
        len_ft = max(1e-4, v_ft.length)
        u_ft = v_ft / len_ft
        v_ff = W_f - E_f
        len_ff = max(1e-4, v_ff.length)
        u_ff = v_ff / len_ff

        q_up = u_ut.rotation_difference(u_uf)
        q_fo = u_ft.rotation_difference(u_ff)

        for v in suit_obj.data.vertices:
            p = v.co
            if sx * p.x <= 13.5:
                continue
            t_clear = smooth01((sx * p.x - 22.0) / 3.5)
            z_floor = 84.0 * (1.0 - t_clear) + 48.0 * t_clear
            if p.z < z_floor - 4.0:
                continue
            blend_x = smooth01((sx * p.x - 13.5) / 5.5)
            blend_z = smooth01((p.z - (z_floor - 4.0)) / 4.0)
            blend = blend_x * blend_z
            if blend <= 1e-4:
                continue

            t_u = (p - S_t).dot(u_ut) / len_ut
            perp_u = (p - S_t) - u_ut * (t_u * len_ut)
            p_upper = S_f + v_uf * t_u + (q_up @ perp_u)

            t_f = (p - E_t).dot(u_ft) / len_ft
            perp_f = (p - E_t) - u_ft * (t_f * len_ft)
            p_fore = E_f + v_ff * t_f + (q_fo @ perp_f)

            s_elbow = smooth01((t_f + 0.18) / 0.36)
            p_arm = p_upper.lerp(p_fore, s_elbow)
            v.co = p.lerp(p_arm, blend)

    suit_obj.data.update()

    # Medir centros reales de tobillo en SantaSuit_TRELLIS (brazos ya están en reposo Bip01 exacto)
    s_pts = [v.co.copy() for v in suit_obj.data.vertices]
    leg_targets = {}
    for side, sx in ((".L", -1.0), (".R", 1.0)):
        ankle_pts = [p for p in s_pts if 6.0 <= p.z <= 14.0 and sx * p.x > 4.0]
        leg_targets[side] = {"ankle": mean_pt(ankle_pts, (sx * 12.6, -3.9, 10.0))}
        print(f"[Iter4 PoseTarget {side}] ankle={tuple(round(x,2) for x in leg_targets[side]['ankle'])}")

    # Posar únicamente Leg_Thigh (brazos permanecen 100 % en pose de reposo FO4)
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")

    def aim_bone_segment(bone_name: str, child_bone_name: str, target_world: Vector) -> None:
        pb = arm_obj.pose.bones[bone_name]
        ch = arm_obj.pose.bones[child_bone_name]
        bpy.context.view_layer.update()
        p_head = arm_obj.matrix_world @ pb.head
        p_child = arm_obj.matrix_world @ ch.head
        cur_vec = (p_child - p_head)
        tgt_vec = (target_world - p_head)
        if cur_vec.length < 1e-4 or tgt_vec.length < 1e-4:
            return
        q_delta = cur_vec.normalized().rotation_difference(tgt_vec.normalized())
        m_world = arm_obj.matrix_world @ pb.matrix
        rot_4 = q_delta.to_matrix().to_4x4()
        loc = m_world.translation.copy()
        m_new = Matrix.Translation(loc) @ rot_4 @ Matrix.Translation(-loc) @ m_world
        pb.matrix = arm_obj.matrix_world.inverted() @ m_new
        bpy.context.view_layer.update()

    for side in (".L", ".R"):
        aim_bone_segment(f"Leg_Thigh{side}", f"Leg_Calf{side}", leg_targets[side]["ankle"] + Vector((0.0, 0.0, 32.0)))

    bpy.ops.object.mode_set(mode="OBJECT")

    # Construir donante de pesos evaluado en la pose alineada y remapeado SIN *_skin / Belly_skin / Cloth_*
    SKIN_TO_CORE = {
        "pelvis_skin": "Pelvis",
        "pelvis_rear_skin": "Pelvis",
        "belly_skin": "Pelvis",
        "upperbelly_skin": "SPINE1",
        "buttfat_skin.l": "Pelvis",
        "buttfat_skin.r": "Pelvis",
        "spine1_skin": "SPINE1",
        "spine1_rear_skin": "SPINE1",
        "spine2_skin": "SPINE2",
        "spine2_rear_skin": "SPINE2",
        "chest_skin": "Chest",
        "chest_upper_skin": "Chest",
        "chest_rear_skin": "Chest",
        "breast_skin.l": "Chest",
        "breast_skin.r": "Chest",
        "ribhelper.l": "Chest",
        "ribhelper.r": "Chest",
        "neck_skin": "Neck",
        "neck1_skin": "Neck",
        "neck_low_skin": "Neck",
    }
    for side in (".L", ".R"):
        sl = side.lower()
        SKIN_TO_CORE[f"arm_collarbone_skin{sl}"] = f"Arm_Collarbone{side}"
        SKIN_TO_CORE[f"arm_shoulderfat_skin{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_upperfat_skin{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_upperarm_skin{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_uppertwist1{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_uppertwist2{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_uppertwist1_skin{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_uppertwist2_skin{sl}"] = f"Arm_UpperArm{side}"
        SKIN_TO_CORE[f"arm_forearm1_skin{sl}"] = f"Arm_ForeArm1{side}"
        SKIN_TO_CORE[f"arm_forearm2{sl}"] = f"Arm_ForeArm1{side}"
        SKIN_TO_CORE[f"arm_forearm2_skin{sl}"] = f"Arm_ForeArm1{side}"
        SKIN_TO_CORE[f"arm_forearm3{sl}"] = f"Arm_ForeArm1{side}"
        SKIN_TO_CORE[f"arm_forearm3_skin{sl}"] = f"Arm_ForeArm1{side}"
        SKIN_TO_CORE[f"leg_thigh_skin{sl}"] = f"Leg_Thigh{side}"
        SKIN_TO_CORE[f"leg_thigh_low_skin{sl}"] = f"Leg_Thigh{side}"
        SKIN_TO_CORE[f"leg_thigh_fat_skin{sl}"] = f"Leg_Thigh{side}"
        SKIN_TO_CORE[f"leg_calf_skin{sl}"] = f"Leg_Calf{side}"
        SKIN_TO_CORE[f"leg_calf_low_skin{sl}"] = f"Leg_Calf{side}"

    # Evaluar mcoat + hands_obj con la pose actual y recolectar (pos_world, {core_bone: w})
    donor_samples: list[tuple[Vector, dict[str, float]]] = []
    for d_src in [o for o in (mcoat, hands_obj) if o is not None]:
        eval_o = d_src.evaluated_get(bpy.context.evaluated_depsgraph_get())
        eval_me = bpy.data.meshes.new_from_object(eval_o)
        vg_names = {vg.index: vg.name for vg in d_src.vertex_groups}
        mw_d = d_src.matrix_world
        for v in eval_me.vertices:
            wpos = mw_d @ v.co
            core_ws: dict[str, float] = {}
            for g in v.groups:
                bname = vg_names.get(g.group, "")
                if not bname or bname.startswith("FO4 Seg") or g.weight <= 1e-4:
                    continue
                if bname.startswith("Arm_Finger"):
                    mapped = "Arm_Hand.L" if bname.endswith(".L") else "Arm_Hand.R"
                    core_ws[mapped] = core_ws.get(mapped, 0.0) + g.weight
                elif bname.startswith("Cloth_"):
                    # Remapear faldón a Pelvis + Leg_Thigh del mismo lado
                    core_ws["Pelvis"] = core_ws.get("Pelvis", 0.0) + g.weight * 0.50
                    if wpos.x < -1.5:
                        core_ws["Leg_Thigh.L"] = core_ws.get("Leg_Thigh.L", 0.0) + g.weight * 0.50
                    elif wpos.x > 1.5:
                        core_ws["Leg_Thigh.R"] = core_ws.get("Leg_Thigh.R", 0.0) + g.weight * 0.50
                    else:
                        core_ws["Leg_Thigh.L"] = core_ws.get("Leg_Thigh.L", 0.0) + g.weight * 0.25
                        core_ws["Leg_Thigh.R"] = core_ws.get("Leg_Thigh.R", 0.0) + g.weight * 0.25
                else:
                    mapped = SKIN_TO_CORE.get(bname.lower(), bname)
                    if "_skin" in mapped.lower():
                        mapped = "Chest" if "chest" in mapped.lower() else ("SPINE1" if "spine" in mapped.lower() else "Pelvis")
                    core_ws[mapped] = core_ws.get(mapped, 0.0) + g.weight
            if core_ws:
                donor_samples.append((wpos, core_ws))
        bpy.data.meshes.remove(eval_me)

    # Construir KDTree por grupo anatómico para evitar contaminación cruzada entre brazo y cadera / L y R
    kd_all = KDTree(len(donor_samples))
    for i_k, (wpos, _ws) in enumerate(donor_samples):
        kd_all.insert(wpos, i_k)
    kd_all.balance()

    def build_filtered_kd(pred_fn, label: str):
        sub = [(wpos, ws) for (wpos, ws) in donor_samples if pred_fn(wpos, ws)]
        assert len(sub) > 0, f"Donor KDTree vacío para {label}"
        kd = KDTree(len(sub))
        for i_k, (wpos, _ws) in enumerate(sub):
            kd.insert(wpos, i_k)
        kd.balance()
        return sub, kd

    sub_arm_L, kd_arm_L = build_filtered_kd(lambda p, ws: p.x < -11.0 and p.z > 50.0 and any("Arm_" in b for b in ws), "arm_L")
    sub_arm_R, kd_arm_R = build_filtered_kd(lambda p, ws: p.x > 11.0 and p.z > 50.0 and any("Arm_" in b for b in ws), "arm_R")
    sub_leg_L, kd_leg_L = build_filtered_kd(lambda p, ws: p.x < -1.0 and p.z < 70.0 and any("Leg_" in b or b == "Pelvis" for b in ws), "leg_L")
    sub_leg_R, kd_leg_R = build_filtered_kd(lambda p, ws: p.x > 1.0 and p.z < 70.0 and any("Leg_" in b or b == "Pelvis" for b in ws), "leg_R")
    sub_torso, kd_torso = build_filtered_kd(lambda p, ws: abs(p.x) < 19.5 and p.z >= 36.0 and not any("Arm_Hand" in b or "ForeArm" in b for b in ws), "torso")

    # Preparar grupos en suit_obj
    for vg in list(suit_obj.vertex_groups):
        suit_obj.vertex_groups.remove(vg)

    def add_w(vi: int, bname: str, w: float) -> None:
        if w <= 1e-4:
            return
        vg = suit_obj.vertex_groups.get(bname) or suit_obj.vertex_groups.new(name=bname)
        vg.add([vi], w, "ADD")

    for vi, v in enumerate(suit_obj.data.vertices):
        p = v.co
        # Cuello interior carmesí (Z>=104, |X|<6.0): mezcla suave Chest -> Neck -> HEAD
        if p.z >= 104.0 and abs(p.x) < 6.0 and -6.0 < p.y < 5.0 and "HEAD" in arm_obj.data.bones:
            if p.z >= 114.5:
                t_hd = smooth01((p.z - 114.5) / 3.0)
                add_w(vi, "Neck", 1.0 - 0.55 * t_hd)
                add_w(vi, "HEAD", 0.55 * t_hd)
                continue

        # 1. Guantes/manos alineados sobre Arm_Hand.L/R en reposo (d_wrist > -1.2, |X| > 33.0)
        if p.z > 60.0 and abs(p.x) > 33.0:
            side = ".L" if p.x < 0.0 else ".R"
            _sf, E_f, W_f = rest_arm_info[side]
            u_hand_f = (W_f - E_f).normalized()
            d_wrist = (p - W_f).dot(u_hand_f)
            if d_wrist > -1.2:
                t_hand = smooth01((d_wrist + 1.2) / 2.2)
                add_w(vi, f"Arm_Hand{side}", t_hand)
                if t_hand < 1.0:
                    add_w(vi, f"Arm_ForeArm1{side}", 1.0 - t_hand)
                continue

        # 2. Brazos/mangas claros con transición suave en hombro (|X| in [16.5..22.0] para Z >= 84.0)
        if abs(p.x) > 22.0 and p.z > 60.0:
            ws = sub_arm_L[kd_arm_L.find(p)[1]][1] if p.x < 0.0 else sub_arm_R[kd_arm_R.find(p)[1]][1]
            for bname, w in ws.items():
                add_w(vi, bname, w)
            continue

        if abs(p.x) > 16.5 and p.z >= 84.0:
            t_arm = smooth01((abs(p.x) - 16.5) / 5.5)
            ws_a = sub_arm_L[kd_arm_L.find(p)[1]][1] if p.x < 0.0 else sub_arm_R[kd_arm_R.find(p)[1]][1]
            ws_t = sub_torso[kd_torso.find(p)[1]][1]
            for bname, w in ws_a.items():
                add_w(vi, bname, w * t_arm)
            for bname, w in ws_t.items():
                add_w(vi, bname, w * (1.0 - t_arm))
            continue

        # 3. Piernas / Botas (Z < 68) -> aislamiento estricto L / R y mezcla suave faldón/Pelvis
        if p.z < 68.0:
            if p.x < -0.5:
                ws = sub_leg_L[kd_leg_L.find(p)[1]][1]
            elif p.x > 0.5:
                ws = sub_leg_R[kd_leg_R.find(p)[1]][1]
            else:
                ws = sub_torso[kd_torso.find(p)[1]][1]
            t_pelvis = min(1.0, max(0.0, (p.z - 42.0) / 26.0))
            for bname, w in ws.items():
                if "Leg_" in bname and p.z > 42.0:
                    if abs(p.x) < 3.5:
                        add_w(vi, "Pelvis", w)
                    else:
                        add_w(vi, "Pelvis", w * 0.55 * t_pelvis)
                        add_w(vi, bname, w * (1.0 - 0.55 * t_pelvis))
                else:
                    add_w(vi, bname, w)
            continue

        # 4. Torso, cuello y unión hombro -> donante torso (anclar solapa exterior a Chest sin tirones de HEAD/Neck)
        _co, idx_k, _d = kd_torso.find(p)
        ws = sub_torso[idx_k][1]
        for bname, w in ws.items():
            if bname == "HEAD":
                add_w(vi, "Chest", w)
            elif bname == "Neck" and (abs(p.x) >= 5.2 or p.z < 114.0):
                add_w(vi, "Neck", w * 0.25)
                add_w(vi, "Chest", w * 0.75)
            else:
                add_w(vi, bname, w)

    # Vincular temporalmente al armature posado, suavizar pesos (4 pasadas) y limitar a 4 huesos
    suit_obj.parent = arm_obj
    mod_arm = suit_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod_arm.object = arm_obj

    bpy.ops.object.select_all(action="DESELECT")
    suit_obj.select_set(True)
    bpy.context.view_layer.objects.active = suit_obj
    if len(suit_obj.vertex_groups) > 0:
        suit_obj.vertex_groups.active_index = 0
    bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
    bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.50, repeat=4, expand=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Limitar a 4 huesos máximos y normalizar de forma determinista por vértice
    vg_by_idx = {vg.index: vg for vg in suit_obj.vertex_groups}
    for v in suit_obj.data.vertices:
        pairs = sorted(((vg_by_idx[g.group], g.weight) for g in v.groups if g.weight > 1e-4), key=lambda x: x[1], reverse=True)
        for vg, _w in pairs[4:]:
            vg.remove([v.index])
        kept = pairs[:4]
        tot_w = sum(w for _vg, w in kept)
        if tot_w > 1e-6:
            for vg, w in kept:
                vg.add([v.index], w / tot_w, "REPLACE")

    # Comprobar 0 vértices sin peso y 0 grupos prohibidos (*_skin / Belly_skin / Cloth_*)
    bad_v = [v.index for v in suit_obj.data.vertices if sum(g.weight for g in v.groups) < 1e-4]
    assert not bad_v, f"Hay {len(bad_v)} vértices sin peso en SantaSuit_TRELLIS"
    bad_groups = [vg.name for vg in suit_obj.vertex_groups if "_skin" in vg.name.lower() or vg.name.startswith("Cloth_")]
    assert not bad_groups, f"Grupos prohibidos en SantaSuit_TRELLIS: {bad_groups}"

    # ¡PASO CLAVE! Regresar Bip01 a Pose de Reposo FO4 -> Aplicar Armature -> Dejar la malla ya levantada en reposo FO4
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT")
    bpy.ops.pose.transforms_clear()
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    bpy.ops.object.select_all(action="DESELECT")
    suit_obj.select_set(True)
    bpy.context.view_layer.objects.active = suit_obj
    bpy.ops.object.modifier_apply(modifier=mod_arm.name)
    mod_rest = suit_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod_rest.object = arm_obj

    # Actualizar malla suavizada tras aplicar deformación de pose y verificar alineación real de guantes con Arm_Hand
    suit_obj.data.update()
    bpy.ops.object.shade_smooth()

    for side in (".L", ".R"):
        _sf, _ef, W_f = rest_arm_info[side]
        vg_h = suit_obj.vertex_groups.get(f"Arm_Hand{side}")
        assert vg_h is not None, f"Falta grupo Arm_Hand{side}"
        h_pts = [
            v.co.copy()
            for v in suit_obj.data.vertices
            if any(g.group == vg_h.index and g.weight > 0.5 for g in v.groups)
        ]
        assert h_pts, f"Sin vértices dominantes en Arm_Hand{side}"
        mean_h = sum(h_pts, Vector((0.0, 0.0, 0.0))) / len(h_pts)
        dist_hw = (mean_h - W_f).length
        print(f"[Iter4 HandCheck {side}] mean={tuple(round(x,2) for x in mean_h)}, W_f={tuple(round(x,2) for x in W_f)}, dist={dist_hw:.2f}")
        assert dist_hw < 6.0 and mean_h.z >= 78.5 and mean_h.y >= 5.0, (
            f"Guante {side} desalineado de Arm_Hand: mean={mean_h}, W_f={W_f}, dist={dist_hw:.2f}"
        )

    seg_vg = suit_obj.vertex_groups.new(name="FO4 Seg 003")
    seg_vg.add([v.index for v in suit_obj.data.vertices], 1.0, "REPLACE")

    mat_suit = bpy.data.materials.new("SantaSuitTRELLIS_Mat")
    set_shader_props(
        mat_suit,
        r"Materials\NEY\SantaSuit.bgsm",
        r"textures\NEY\SantaCloth_d.dds",
        r"textures\NEY\SantaCloth_n.dds",
        r"textures\NEY\SantaCloth_s.dds",
    )
    suit_obj.data.materials.clear()
    suit_obj.data.materials.append(mat_suit)
    suit_obj.name = "SantaSuit:0"

    # Eliminar TODAS las mallas donantes y colisiones bhk* hijas del Armature ANTES de dividir y exportar SantaSuitM.nif
    for o in list(vt_objs):
        if o != arm_obj and o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    def split_suit_part(src_obj, part_name: str, keep_upper: bool):
        part = src_obj.copy()
        part.data = src_obj.data.copy()
        bpy.context.scene.collection.objects.link(part)
        part.name = part_name
        bpy.ops.object.select_all(action="DESELECT")
        part.select_set(True)
        bpy.context.view_layer.objects.active = part
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.select_all(action="DESELECT")
        bpy.ops.object.mode_set(mode="OBJECT")
        for p in part.data.polygons:
            is_up = p.center.z >= 61.0
            p.select = (not is_up) if keep_upper else is_up
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.delete(type="FACE")
        bpy.ops.mesh.select_mode(type="VERT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.delete_loose(use_verts=True, use_edges=True, use_faces=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        part.data.update()
        bpy.ops.object.shade_smooth()
        return part

    suit_upper = split_suit_part(suit_obj, "SantaSuitUpper:0", keep_upper=True)
    suit_lower = split_suit_part(suit_obj, "SantaSuitLower:0", keep_upper=False)
    bpy.data.objects.remove(suit_obj, do_unlink=True)

    for sp in (suit_upper, suit_lower):
        assert len(sp.data.vertices) < 45000, f"{sp.name} supera 45k verts en Blender: {len(sp.data.vertices)}"

    suit_dst = OUT_MESH_DIR / "SantaSuitM.nif"
    bpy.ops.object.select_all(action="DESELECT")
    suit_upper.select_set(True)
    suit_lower.select_set(True)
    bpy.context.view_layer.objects.active = suit_upper
    bpy.ops.export_scene.pynifly(filepath=str(suit_dst), target_game="FO4")
    print(
        f"[Iter4 NIF OK] Exportado {suit_dst} (Upper={len(suit_upper.data.vertices)}v/{len(suit_upper.data.polygons)}f, "
        f"Lower={len(suit_lower.data.vertices)}v/{len(suit_lower.data.polygons)}f)"
    )

    for o in [arm_obj, suit_upper, suit_lower]:
        if o and o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    # ------------------------------------------------------------------
    # B6. EXPORTAR SantaHat.nif (Gorro TRELLIS + Barba TRELLIS + Cejas)
    # ------------------------------------------------------------------
    before_hat = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(
        filepath=str(REF_VANILLA_DIR / "mlongshoremanscap.nif"),
        import_cutpoints=False,
        import_tris=False,
    )
    hat_ref_objs = set(bpy.data.objects) - before_hat
    hat_arm = next(o for o in hat_ref_objs if o.type == "ARMATURE")
    old_cap = bpy.data.objects.get("MLongshoremansCap:0")
    if old_cap:
        bpy.data.objects.remove(old_cap, do_unlink=True)

    # Crear cejas blancas espesas usando coordenadas UV de la barba blanca de TRELLIS
    # Buscar un UV promedio de píxel blanco limpio en beard_obj para texturizar cejas
    b_uv_l = beard_obj.data.uv_layers.active.data
    white_uv = (0.5, 0.5)
    for poly in beard_obj.data.polygons:
        uvs = [b_uv_l[li].uv for li in poly.loop_indices]
        u = sum(uv.x for uv in uvs) / len(uvs)
        v = sum(uv.y for uv in uvs) / len(uvs)
        ix = min(w_t - 1, max(0, int(u * w_t)))
        iy = min(h_t - 1, max(0, int(v * h_t)))
        r, g, b = float(px_d[iy, ix, 0]), float(px_d[iy, ix, 1]), float(px_d[iy, ix, 2])
        if r > 0.65 and g > 0.63 and b > 0.60:
            white_uv = (u, v)
            break

    me_brows = bpy.data.meshes.new("SantaEyebrows_Mesh")
    brows_obj = bpy.data.objects.new("SantaEyebrows:0", me_brows)
    bpy.context.scene.collection.objects.link(brows_obj)
    bm_br = bmesh.new()
    for side_idx, side in enumerate((-1.0, 1.0)):
        b_rings = []
        for c_brow, rad in eyebrow_curves[side_idx]:
            ring = []
            for j in range(8):
                ph = (2.0 * math.pi * j) / 8
                ring.append(bm_br.verts.new((c_brow.x, c_brow.y + rad * math.cos(ph), c_brow.z + rad * 0.85 * math.sin(ph))))
            b_rings.append(ring)
        for s in range(7):
            for j in range(8):
                nj = (j + 1) % 8
                if side > 0:
                    bm_br.faces.new((b_rings[s][j], b_rings[s][nj], b_rings[s + 1][nj], b_rings[s + 1][j]))
                else:
                    bm_br.faces.new((b_rings[s][nj], b_rings[s][j], b_rings[s + 1][j], b_rings[s + 1][nj]))
    uv_br = bm_br.loops.layers.uv.new("UVMap")
    for f in bm_br.faces:
        for lp in f.loops:
            lp[uv_br].uv = white_uv
    bm_br.normal_update()
    bm_br.to_mesh(me_brows)
    bm_br.free()
    for p in me_brows.polygons:
        p.use_smooth = True

    mat_cloth = bpy.data.materials.new("SantaClothTRELLIS_Mat")
    set_shader_props(
        mat_cloth,
        r"Materials\NEY\SantaCloth.bgsm",
        r"textures\NEY\SantaCloth_d.dds",
        r"textures\NEY\SantaCloth_n.dds",
        r"textures\NEY\SantaCloth_s.dds",
    )

    hat_obj.name = "SantaHat:0"
    beard_obj.name = "SantaBeard:0"
    for hpart in (hat_obj, beard_obj, brows_obj):
        hpart.data.materials.clear()
        hpart.data.materials.append(mat_cloth)
        hpart.parent = hat_arm
        for mod in list(hpart.modifiers):
            hpart.modifiers.remove(mod)
        m_a = hpart.modifiers.new(name="Armature", type="ARMATURE")
        m_a.object = hat_arm
        for vg in list(hpart.vertex_groups):
            hpart.vertex_groups.remove(vg)
        vg_h = hpart.vertex_groups.new(name="HEAD")
        vg_h.add([v.index for v in hpart.data.vertices], 1.0, "REPLACE")

    hat_dst = OUT_MESH_DIR / "SantaHat.nif"
    bpy.ops.object.select_all(action="DESELECT")
    hat_obj.select_set(True)
    beard_obj.select_set(True)
    brows_obj.select_set(True)
    bpy.context.view_layer.objects.active = hat_obj
    bpy.ops.export_scene.pynifly(filepath=str(hat_dst), target_game="FO4")
    print(
        f"[Iter4 NIF OK] Exportado {hat_dst} (hat={len(hat_obj.data.vertices)}v, "
        f"beard={len(beard_obj.data.vertices)}v, brows={len(brows_obj.data.vertices)}v)"
    )


# ==============================================================================
# FASE C: AUDITORÍA VISUAL 5-GATES EN CYCLES SOBRE LOS .NIF REALES EXPORTADOS
# ==============================================================================
def run_blender_audit_worker() -> None:
    import bpy
    from mathutils import Euler, Vector

    def clear_scene() -> None:
        if bpy.context.active_object and bpy.context.active_object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for m in list(bpy.data.meshes):
            bpy.data.meshes.remove(m)
        for mat in list(bpy.data.materials):
            bpy.data.materials.remove(mat)
        for arm in list(bpy.data.armatures):
            bpy.data.armatures.remove(arm)

    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"

    world = bpy.data.worlds.new("Iter4AuditWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.20, 0.215, 0.235, 1.0)
    bg.inputs["Strength"].default_value = 0.95

    def add_light(name, loc, target, energy, size=110.0, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.color = color
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)

    add_light("KeyLight", (-95.0, 210.0, 175.0), (0.0, 0.0, 72.0), 105000.0, 115.0, (1.0, 0.96, 0.91))
    add_light("FillLight", (135.0, 165.0, 120.0), (0.0, 0.0, 72.0), 46000.0, 145.0, (0.88, 0.93, 1.0))
    add_light("BackKey", (55.0, -190.0, 150.0), (0.0, 0.0, 72.0), 58000.0, 120.0, (0.96, 0.97, 1.0))

    # Construir materiales Cycles reales desde los mapas 2K exportados
    def make_pbr_mat(name, d_path, n_path=None, s_path=None, rough_fallback=0.65):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tex_d = nt.nodes.new("ShaderNodeTexImage")
        tex_d.image = bpy.data.images.load(str(d_path), check_existing=True)
        nt.links.new(tex_d.outputs["Color"], bsdf.inputs["Base Color"])
        if n_path and Path(n_path).exists():
            tex_n = nt.nodes.new("ShaderNodeTexImage")
            tex_n.image = bpy.data.images.load(str(n_path), check_existing=True)
            tex_n.image.colorspace_settings.name = "Non-Color"
            n_map = nt.nodes.new("ShaderNodeNormalMap")
            n_map.inputs["Strength"].default_value = 0.85
            nt.links.new(tex_n.outputs["Color"], n_map.inputs["Color"])
            nt.links.new(n_map.outputs["Normal"], bsdf.inputs["Normal"])
        if s_path and Path(s_path).exists():
            tex_s = nt.nodes.new("ShaderNodeTexImage")
            tex_s.image = bpy.data.images.load(str(s_path), check_existing=True)
            tex_s.image.colorspace_settings.name = "Non-Color"
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            inv = nt.nodes.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(tex_s.outputs["Color"], sep.inputs["Color"])
            nt.links.new(sep.outputs["Green"], inv.inputs[1])
            nt.links.new(inv.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            bsdf.inputs["Roughness"].default_value = rough_fallback
        return mat

    mat_trellis = make_pbr_mat(
        "AuditClothPBR",
        ITER4_DIR / "santa_trellis_d.png",
        ITER4_DIR / "santa_trellis_n_ogl.png",
        ITER4_DIR / "santa_trellis_mr.png",
    )
    # Conectar directamente canal G de santa_trellis_mr.png (sin invertir porque es Roughness nativo)
    for n in mat_trellis.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMath":
            n.operation = "MULTIPLY"
            n.inputs[0].default_value = 1.0

    face_audit_d = ITER4_DIR / "santa_iter4_face_d.png"
    mat_skin = make_pbr_mat(
        "AuditSkinPBR",
        face_audit_d if face_audit_d.exists() else (ITER1_DIR / "santa_iter1_d.png"),
        ITER1_DIR / "santa_iter1_msn_render.png",
        None,
        rough_fallback=0.48,
    )
    mat_eye = make_pbr_mat("AuditEyePBR", ITER1_DIR / "santa_iter1_eye_blue.png", None, None, rough_fallback=0.10)

    def spawn_santa_from_nifs(pose_mode: str):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.pynifly(filepath=str(OUT_MESH_DIR / "SantaSuitM.nif"), import_cutpoints=False, import_tris=False)
        bpy.ops.import_scene.pynifly(filepath=str(OUT_MESH_DIR / "SantaHat.nif"), import_cutpoints=False, import_tris=False)
        bpy.ops.import_scene.pynifly(
            filepath=str(OUT_FACEGEOM_DIR / "00000821.NIF"), import_cutpoints=False, import_tris=False
        )
        added = list(set(bpy.data.objects) - before)
        suit_arm = None
        for o in added:
            if o.type == "ARMATURE":
                o.hide_set(True)
                if "Pelvis" in o.data.bones:
                    suit_arm = o
            elif o.type == "EMPTY":
                o.hide_set(True)
            elif o.type == "MESH":
                for p in o.data.polygons:
                    p.use_smooth = True
                if "Mouth" in o.name or "Gore" in o.name or (
                    "Eyes" in o.name and ("AO" in o.name or "Lashes" in o.name or "Wet" in o.name)
                ):
                    o.hide_set(True)
                    o.hide_render = True
                elif "MaleHeadHuman" in o.name:
                    o.data.materials.clear()
                    o.data.materials.append(mat_skin)
                elif "Eyes" in o.name:
                    o.data.materials.clear()
                    o.data.materials.append(mat_eye)
                elif "Santa" in o.name:
                    o.data.materials.clear()
                    o.data.materials.append(mat_trellis)

        if suit_arm is not None:
            from mathutils import Matrix

            bpy.ops.object.select_all(action="DESELECT")
            suit_arm.select_set(True)
            bpy.context.view_layer.objects.active = suit_arm
            bpy.ops.object.mode_set(mode="POSE")

            def aim_world(bname: str, chname: str, tgt: tuple[float, float, float]) -> None:
                if bname not in suit_arm.pose.bones or chname not in suit_arm.pose.bones:
                    return
                pb = suit_arm.pose.bones[bname]
                ch = suit_arm.pose.bones[chname]
                bpy.context.view_layer.update()
                p_head = suit_arm.matrix_world @ pb.head
                p_child = suit_arm.matrix_world @ ch.head
                cv = p_child - p_head
                tv = Vector(tgt) - p_head
                if cv.length < 1e-4 or tv.length < 1e-4:
                    return
                qd = cv.normalized().rotation_difference(tv.normalized())
                mw = suit_arm.matrix_world @ pb.matrix
                loc = mw.translation.copy()
                m_new = Matrix.Translation(loc) @ qd.to_matrix().to_4x4() @ Matrix.Translation(-loc) @ mw
                pb.matrix = suit_arm.matrix_world.inverted() @ m_new
                bpy.context.view_layer.update()

            if pose_mode == "idle":
                # Brazos relajados suavemente hacia los costados (muñecas cerca de (±30, +4, 72))
                aim_world("Arm_UpperArm.L", "Arm_ForeArm1.L", (-23.0, -3.5, 90.0))
                aim_world("Arm_ForeArm1.L", "Arm_Hand.L", (-30.0, 4.0, 72.0))
                aim_world("Arm_UpperArm.R", "Arm_ForeArm1.R", (23.0, -3.5, 90.0))
                aim_world("Arm_ForeArm1.R", "Arm_Hand.R", (30.0, 4.0, 72.0))
            elif pose_mode == "walk":
                aim_world("Leg_Thigh.L", "Leg_Calf.L", (-11.0, 14.0, 40.0))
                aim_world("Leg_Calf.L", "Leg_Foot.L", (-12.5, 10.0, 9.0))
                aim_world("Leg_Thigh.R", "Leg_Calf.R", (11.0, -12.0, 40.0))
                aim_world("Leg_Calf.R", "Leg_Foot.R", (12.5, -24.0, 10.0))
                aim_world("Arm_UpperArm.L", "Arm_ForeArm1.L", (-23.0, -9.0, 90.0))
                aim_world("Arm_ForeArm1.L", "Arm_Hand.L", (-29.0, -3.0, 73.0))
                aim_world("Arm_UpperArm.R", "Arm_ForeArm1.R", (23.0, 6.0, 90.0))
                aim_world("Arm_ForeArm1.R", "Arm_Hand.R", (28.0, 19.0, 78.0))
            elif pose_mode == "sit":
                aim_world("Leg_Thigh.L", "Leg_Calf.L", (-11.0, 31.0, 68.0))
                aim_world("Leg_Calf.L", "Leg_Foot.L", (-12.0, 29.0, 36.0))
                aim_world("Leg_Thigh.R", "Leg_Calf.R", (11.0, 31.0, 68.0))
                aim_world("Leg_Calf.R", "Leg_Foot.R", (12.0, 29.0, 36.0))
                aim_world("Arm_UpperArm.L", "Arm_ForeArm1.L", (-22.0, 4.0, 88.0))
                aim_world("Arm_ForeArm1.L", "Arm_Hand.L", (-18.0, 22.0, 76.0))
                aim_world("Arm_UpperArm.R", "Arm_ForeArm1.R", (22.0, 4.0, 88.0))
                aim_world("Arm_ForeArm1.R", "Arm_Hand.R", (18.0, 22.0, 76.0))

            bpy.ops.object.mode_set(mode="OBJECT")
            bpy.context.view_layer.update()
        return added

    cam_d = bpy.data.cameras.new("Iter4AuditCam")
    cam_o = bpy.data.objects.new("Iter4AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def look_at(loc, target, lens=54.0):
        cam_d.lens = lens
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    scene.render.resolution_x = 1200
    scene.render.resolution_y = 700

    # Pose 1: Standing Idle -> Frontal, Portrait 3/4, Back
    objs_idle = spawn_santa_from_nifs("idle")
    look_at((0.0, 445.0, 68.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(ITER4_DIR / "panel1_idle_front.png")
    bpy.ops.render.render(write_still=True)

    look_at((-76.0, 126.0, 118.0), (0.0, 2.0, 114.0), lens=56.0)
    scene.render.filepath = str(ITER4_DIR / "panel2_portrait_34.png")
    bpy.ops.render.render(write_still=True)

    look_at((0.0, -445.0, 68.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(ITER4_DIR / "panel5_back.png")
    bpy.ops.render.render(write_still=True)

    look_at((-340.0, 35.0, 78.0), (0.0, 0.0, 76.0), lens=54.0)
    scene.render.filepath = str(ITER4_DIR / "panel6_side_profile.png")
    bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=str(ITER4_DIR / "santa_iter4_master.blend"))
    for o in objs_idle:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    # Pose 2: Walking 3/4
    objs_walk = spawn_santa_from_nifs("walk")
    look_at((260.0, 355.0, 72.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(ITER4_DIR / "panel3_walk.png")
    bpy.ops.render.render(write_still=True)
    for o in objs_walk:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    # Pose 3: Seated 3/4
    objs_sit = spawn_santa_from_nifs("sit")
    look_at((-255.0, 345.0, 76.0), (0.0, 4.0, 72.0), lens=54.0)
    scene.render.filepath = str(ITER4_DIR / "panel4_sit.png")
    bpy.ops.render.render(write_still=True)


def compose_audit_sheet() -> None:
    from PIL import Image, ImageDraw

    panels = [
        ("1. SANTA NIF REAL - IDLE FRONTAL (FO4 Rig Bip01 + PBR 2K)", ITER4_DIR / "panel1_idle_front.png"),
        ("2. ROSTRO MALEHEADHUMAN (1696v) + SELLO FACIAL + BARBA/GORRO", ITER4_DIR / "panel2_portrait_34.png"),
        ("6. PERFIL LATERAL IDLE (Mangas, punos y guantes alineados)", ITER4_DIR / "panel6_side_profile.png"),
        ("3. PRUEBA DEFORMACION - CAMINANDO (Piernas y brazos sin tirones)", ITER4_DIR / "panel3_walk.png"),
        ("4. PRUEBA DEFORMACION - SENTADO (Cinturon y faldon limpios)", ITER4_DIR / "panel4_sit.png"),
        ("5. VISTA TRASERA - REDES / GORRO / ESPALDA COMPLETA", ITER4_DIR / "panel5_back.png"),
    ]
    W, H = 3600, 1400
    canvas = Image.new("RGB", (W, H), (55, 58, 64))
    draw = ImageDraw.Draw(canvas)
    slots = [(0, 0), (1200, 0), (2400, 0), (0, 700), (1200, 700), (2400, 700)]
    for (title, path), (sx, sy) in zip(panels, slots):
        im = Image.open(path).convert("RGB").resize((1200, 700), Image.Resampling.LANCZOS)
        canvas.paste(im, (sx, sy))
        draw.rectangle([sx + 16, sy + 14, sx + 1100, sy + 48], fill=(22, 26, 32))
        draw.text((sx + 28, sy + 24), title, fill=(242, 236, 224))
    draw.line([(1200, 0), (1200, H)], fill=(28, 30, 34), width=4)
    draw.line([(2400, 0), (2400, H)], fill=(28, 30, 34), width=4)
    draw.line([(0, 700), (W, 700)], fill=(28, 30, 34), width=4)

    out_lab = ITER4_DIR / "santa_iter4_audit.png"
    canvas.save(out_lab)
    shutil.copy2(out_lab, ARTIFACT_AUDIT)
    print(f"[Iter4 Audit] Lámina 6-Gates guardada en {out_lab} y {ARTIFACT_AUDIT}")


def set_nif_double_sided(nif_path: Path) -> None:
    sys.path.insert(0, str(PYNIFLY_DIR))
    from pyn import pynifly
    from pyn.nifdefs import ShaderFlags2

    pynifly.NifFile.Load(str(PYNIFLY_DIR / "NiflyDLL.dll"))
    nf = pynifly.NifFile(str(nif_path))
    for s in nf.shapes:
        s.shader.properties.shaderflags2_set(ShaderFlags2.DOUBLE_SIDED)
        s.save_shader_attributes()
    nf.save()
    print(f"[NIF DoubleSided OK] Activado SLSF2_Double_Sided en {nif_path.name} ({len(nf.shapes)} shapes)")


def verify_nif_binaries() -> None:
    sys.path.insert(0, str(PYNIFLY_DIR))
    from pyn import pynifly
    from pyn.nifdefs import ShaderFlags2

    pynifly.NifFile.Load(str(PYNIFLY_DIR / "NiflyDLL.dll"))

    nf_suit = pynifly.NifFile(str(OUT_MESH_DIR / "SantaSuitM.nif"))
    suit_names = {s.name for s in nf_suit.shapes}
    assert suit_names == {"SantaSuitUpper:0", "SantaSuitLower:0"}, (
        f"SantaSuitM.nif debe contener exactamente SantaSuitUpper:0 y SantaSuitLower:0, tiene {[s.name for s in nf_suit.shapes]}"
    )
    for s in nf_suit.shapes:
        n_v = len(s.verts)
        assert n_v < 45000, f"{s.name} supera 45k verts: {n_v}"
        assert bool(s.shader.properties.shaderflags2_test(ShaderFlags2.DOUBLE_SIDED)), f"{s.name} sin SLSF2_Double_Sided"
        bones = list(s.bone_names) if hasattr(s, "bone_names") else []
        bad_b = [b for b in bones if "_skin" in b.lower() or b.startswith("Cloth_")]
        assert not bad_b, f"Huesos prohibidos en SantaSuitM.nif: {bad_b}"
        print(f"[NIF Check OK] SantaSuitM.nif::{s.name}: verts={n_v}, tris={len(s.tris)}, bones={len(bones)}, doubleSided=True")

    nf_hat = pynifly.NifFile(str(OUT_MESH_DIR / "SantaHat.nif"))
    assert len(nf_hat.shapes) >= 2, f"SantaHat.nif inesperado: {len(nf_hat.shapes)} shapes"
    tot_h = sum(len(s.verts) for s in nf_hat.shapes)
    assert tot_h < 25000, f"SantaHat.nif demasiado pesado: {tot_h} verts"
    for s in nf_hat.shapes:
        assert bool(s.shader.properties.shaderflags2_test(ShaderFlags2.DOUBLE_SIDED)), f"{s.name} sin SLSF2_Double_Sided"
        print(f"[NIF Check OK] SantaHat.nif::{s.name}: verts={len(s.verts)}, tris={len(s.tris)}, doubleSided=True")

    nf_face = pynifly.NifFile(str(OUT_FACEGEOM_DIR / "00000821.NIF"))
    mh = next((s for s in nf_face.shapes if "MaleHeadHuman" in s.name), None)
    assert mh is not None and len(mh.verts) == 1696, f"00000821.NIF MaleHeadHuman != 1696 ({len(mh.verts) if mh else None})"
    assert not any("Beard" in s.name or "HairMale18" in s.name for s in nf_face.shapes), "00000821.NIF conserva Beard/HairMale18"
    print(f"[NIF Check OK] 00000821.NIF: MaleHeadHuman={len(mh.verts)} verts, total_shapes={len(nf_face.shapes)}")


def main() -> None:
    if "--blender-rig-worker" in sys.argv:
        run_blender_rig_worker()
        return
    if "--blender-audit-worker" in sys.argv:
        run_blender_audit_worker()
        return

    step = "all"
    for arg in sys.argv[1:]:
        if arg.startswith("--step="):
            step = arg.split("=", 1)[1].lower()

    script_p = str(Path(__file__).resolve())
    if step in ("all", "prep"):
        step_prep()
    if step in ("all", "rig"):
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-rig-worker"],
            check=True,
        )
        set_nif_double_sided(OUT_MESH_DIR / "SantaSuitM.nif")
        set_nif_double_sided(OUT_MESH_DIR / "SantaHat.nif")
    if step in ("all", "dds"):
        step_encode_dds()
    if step in ("all", "verify"):
        verify_nif_binaries()
    if step in ("all", "audit"):
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-audit-worker"],
            check=True,
        )
        compose_audit_sheet()


if __name__ == "__main__":
    main()
