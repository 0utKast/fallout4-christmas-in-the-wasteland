# -*- coding: utf-8 -*-
r"""
run_santa_trellis2.py — Generación real Image-to-3D de Santa Claus con Microsoft TRELLIS.2-4B (MIT)
Fiel a `assets/santa_3d_lab/santa_concept_sheet.png`:
  1. Paso `--step=crop`: Recorta exactamente la vista frontal de cuerpo completo del Concept Sheet
     y la centra sobre lienzo gris neutro para segmentación limpia.
  2. Paso `--step=generate`: Ejecuta `TRELLIS.2-4B` (`1024_cascade` con `low_vram=True`) sin
     `cumesh.fill_holes` (que corrompe vértices en Blackwell `sm_120`), guarda la malla decodificada
     cruda en `santa_decoded_cache.pt` y ejecuta el exportador limpio `export_clean_glb`.
  3. Paso `--step=export`: Re-exporta `santa_trellis2_raw.glb` desde `santa_decoded_cache.pt` (~10 s)
     con limpieza determinista CPU, simplificación validada (`~90k` caras), UV unwrap con
     `xatlas` Python, horneado PBR 2K (`nvdiffrast` + `grid_sample_3d`) y rescate anti-negros.
  4. Paso `--step=audit`: Importa `santa_trellis2_raw.glb` en Blender 5.3 + Cycles OptiX, normaliza
     altura a `Z in [0, 134]` mirando a `+Y`, guarda `santa_trellis2_raw.blend`, renderiza 4 ángulos
     (`Frontal`, `Retrato 3/4`, `Perfil`, `Espalda`) y compone `santa_trellis2_audit.png`.

Uso:
  python run_santa_trellis2.py               # ejecuta los 3 pasos (crop, generate, audit)
  python run_santa_trellis2.py --step=crop
  python run_santa_trellis2.py --step=generate
  python run_santa_trellis2.py --step=export
  python run_santa_trellis2.py --step=audit
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
MOD_ROOT = THIS_DIR.parent
LAB_DIR = MOD_ROOT / "assets" / "santa_3d_lab"
OUT_DIR = LAB_DIR / "trellis2"
CONCEPT_IMG = LAB_DIR / "santa_concept_sheet.png"

STUDIO_ROOT = Path(r"C:\proyectos_python\TRELLIS2_Studio")
TRELLIS2_REPO = STUDIO_ROOT / "TRELLIS.2"
TRELLIS2_PY = STUDIO_ROOT / ".venv" / "Scripts" / "python.exe"
CONFIG_DIR = STUDIO_ROOT / "config"
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
ARTIFACT_AUDIT = Path(
    r"C:\Users\educa\.gemini\antigravity\brain\82c3add0-87a5-4eb3-a425-ffaa827990d7\santa_trellis2_audit.png"
)


def step_crop() -> Path:
    import numpy as np
    from PIL import Image

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src = Image.open(CONCEPT_IMG).convert("RGB")
    # Vista frontal completa en santa_concept_sheet.png (1344x756): x in [51..453], y in [30..740]
    crop = src.crop((16, 12, 488, 750))
    cw, ch = crop.size
    side = max(cw, ch) + 64
    bg_rgb = np.array([118.0, 121.0, 126.0], dtype=np.float32)
    arr_c = np.array(crop, dtype=np.float32)
    # Fundido suave en los 28 px exteriores del recorte para eliminar todo borde rectangular
    fade_x = np.minimum(np.arange(cw), cw - 1 - np.arange(cw))[None, :] / 28.0
    fade_y = np.minimum(np.arange(ch), ch - 1 - np.arange(ch))[:, None] / 28.0
    alpha_f = np.clip(np.minimum(fade_x, fade_y), 0.0, 1.0)[:, :, None]
    blended = np.clip(arr_c * alpha_f + bg_rgb[None, None, :] * (1.0 - alpha_f), 0, 255).astype(np.uint8)
    canvas = Image.new("RGB", (side, side), (118, 121, 126))
    canvas.paste(Image.fromarray(blended, mode="RGB"), ((side - cw) // 2, (side - ch) // 2))
    out_crop = OUT_DIR / "santa_front_crop.png"
    canvas.resize((1024, 1024), Image.Resampling.LANCZOS).save(out_crop)
    print(f"[TRELLIS2 Crop] Guardado recorte frontal 1024x1024 sin costura en {out_crop}")
    return out_crop


def _prepare_ungated_config() -> Path:
    from huggingface_hub import hf_hub_download

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    orig_cfg = hf_hub_download("microsoft/TRELLIS.2-4B", "pipeline.json")
    data = json.loads(Path(orig_cfg).read_text(encoding="utf-8"))
    args = data["args"]
    for k, v in list(args["models"].items()):
        if isinstance(v, str) and v.startswith("ckpts/"):
            args["models"][k] = f"microsoft/TRELLIS.2-4B/{v}"
    args["image_cond_model"]["args"]["model_name"] = "PIA-SPACE-LAB/dinov3-vitl-pretrain-lvd1689m"
    args["rembg_model"]["args"]["model_name"] = "ZhengPeng7/BiRefNet"
    out_cfg = CONFIG_DIR / "pipeline_ungated.json"
    out_cfg.write_text(json.dumps(data, indent=4), encoding="utf-8")
    print(f"[TRELLIS2 Config] Escrito {out_cfg}")
    return out_cfg


def _blender_decimate_fallback(in_ply: Path, out_ply: Path, target_faces: int) -> None:
    script_p = str(Path(__file__).resolve())
    subprocess.run(
        [
            str(BLENDER_EXE),
            "--background",
            "--python-exit-code",
            "1",
            "--python",
            script_p,
            "--",
            "--blender-decimate-worker",
            str(in_ply),
            str(out_ply),
            str(target_faces),
        ],
        check=True,
    )


def run_blender_decimate_worker(in_ply: str, out_ply: str, target_faces: int) -> None:
    import bpy

    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)

    bpy.ops.wm.ply_import(filepath=in_ply)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    assert meshes, f"No se importaron mallas desde {in_ply}"
    obj = meshes[0]
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    cur_faces = len(obj.data.polygons)
    if cur_faces > target_faces:
        mod = obj.modifiers.new(name="Decimate", type="DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.ratio = max(0.01, min(1.0, float(target_faces) / float(cur_faces)))
        bpy.ops.object.modifier_apply(modifier=mod.name)

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.wm.ply_export(filepath=out_ply, export_selected_objects=True, ascii_format=False)
    print(f"[Blender Decimate OK] Exportado {out_ply} ({len(obj.data.polygons)} caras)")


def _validate_mesh_tensor(verts, faces, *, min_faces: int, max_faces: int, max_edge: float, max_abs: float = 0.505) -> tuple[bool, str]:
    import torch

    if verts.numel() == 0 or faces.numel() == 0:
        return False, "Malla vacía"
    if not torch.isfinite(verts).all():
        return False, "Contiene vértices NaN/Inf"
    vmin = float(verts.min().item())
    vmax = float(verts.max().item())
    if abs(vmin) > max_abs or abs(vmax) > max_abs:
        return False, f"Vértices fuera de rango [{vmin:.4f}, {vmax:.4f}]"
    nf = int(faces.shape[0])
    if nf < min_faces or nf > max_faces:
        return False, f"Conteo de caras fuera de rango: {nf} (esperado [{min_faces}, {max_faces}])"
    tri_v = verts[faces.long()]
    e01 = (tri_v[:, 1] - tri_v[:, 0]).norm(dim=1)
    e12 = (tri_v[:, 2] - tri_v[:, 1]).norm(dim=1)
    e20 = (tri_v[:, 0] - tri_v[:, 2]).norm(dim=1)
    emax = float(torch.maximum(torch.maximum(e01, e12), e20).max().item())
    if emax > max_edge:
        return False, f"Arista máxima demasiado grande: {emax:.4f} > {max_edge}"
    return True, f"OK (verts={verts.shape[0]}, faces={nf}, emax={emax:.4f})"


def export_clean_glb(
    raw_verts,
    raw_faces,
    attr_volume,
    coords,
    attr_layout: dict,
    voxel_size: float,
    glb_path: Path,
    target_faces: int = 90000,
    texture_size: int = 2048,
) -> None:
    import cv2
    import cumesh
    import nvdiffrast.torch as dr
    import numpy as np
    import torch
    import trimesh
    import xatlas
    from flex_gemm.ops.grid_sample import grid_sample_3d
    from o_voxel.postprocess import _batched_unsigned_distance
    from PIL import Image
    from scipy.spatial import cKDTree

    aabb = torch.tensor([[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], dtype=torch.float32, device="cuda")
    voxel_size_t = torch.tensor([voxel_size, voxel_size, voxel_size], dtype=torch.float32, device="cuda")
    grid_size_t = ((aabb[1] - aabb[0]) / voxel_size_t).round().int()

    # 1. Limpieza CPU determinista (sin cumesh.fill_holes ni remesh_narrow_band_dc)
    v_cpu = raw_verts.detach().cpu().float().numpy()
    f_cpu = raw_faces.detach().cpu().int().numpy()
    tri_v = v_cpu[f_cpu]
    finite_m = np.isfinite(tri_v).all(axis=(1, 2))
    bounds_m = (np.abs(tri_v) <= 0.505).all(axis=(1, 2))
    edges = np.linalg.norm(tri_v[:, [1, 2, 0], :] - tri_v, axis=-1)
    edge_m = (edges <= 0.025).all(axis=1)
    keep_f = finite_m & bounds_m & edge_m
    dropped = int((~keep_f).sum())
    f_cpu = f_cpu[keep_f]
    print(f"[Export CPU Clean] Filtrado inicial: descartadas {dropped} caras -> {f_cpu.shape[0]} caras")

    tm = trimesh.Trimesh(vertices=v_cpu, faces=f_cpu, process=False)
    tm.update_faces(tm.nondegenerate_faces())
    tm.update_faces(tm.unique_faces())
    tm.remove_unreferenced_vertices()

    comps = tm.split(only_watertight=False)
    if len(comps) > 1:
        comps.sort(key=lambda c: len(c.faces), reverse=True)
        min_comp_faces = max(16, int(0.005 * len(comps[0].faces)))
        kept_comps = [c for c in comps if len(c.faces) >= min_comp_faces]
        tm = trimesh.util.concatenate(kept_comps)
        print(
            f"[Export CPU Clean] Componentes conexas: {len(comps)} -> conservadas {len(kept_comps)} "
            f"(>= {min_comp_faces} caras) | verts={len(tm.vertices)}, faces={len(tm.faces)}"
        )

    orig_verts_np = np.ascontiguousarray(tm.vertices, dtype=np.float32)
    orig_faces_np = np.ascontiguousarray(tm.faces, dtype=np.int32)
    orig_verts_cuda = torch.from_numpy(orig_verts_np).cuda()
    orig_faces_cuda = torch.from_numpy(orig_faces_np).cuda()

    # 2. Simplificación controlada (~90,000 caras) con cumesh.simplify (SIN fill_holes) o fallback Blender
    simp_verts_np = None
    simp_faces_np = None
    try:
        cm = cumesh.CuMesh()
        cm.init(orig_verts_cuda, orig_faces_cuda)
        cm.simplify(target_faces, verbose=True)
        cm.remove_duplicate_faces()
        cm.repair_non_manifold_edges()
        cm.unify_face_orientations()
        sv, sf = cm.read()
        ok, msg = _validate_mesh_tensor(
            sv, sf, min_faces=40000, max_faces=120000, max_edge=0.04, max_abs=0.505
        )
        print(f"[Export Simplify] cumesh.simplify({target_faces}) + unify: {msg}")
        if ok:
            tm_s = trimesh.Trimesh(
                vertices=sv.detach().cpu().numpy(),
                faces=sf.detach().cpu().numpy(),
                process=False,
            )
            tm_s.update_faces(tm_s.nondegenerate_faces())
            tm_s.update_faces(tm_s.unique_faces())
            tm_s.remove_unreferenced_vertices()
            if tm_s.volume < 0:
                tm_s.invert()
            trimesh.repair.fix_normals(tm_s, multibody=True)
            if tm_s.volume < 0:
                tm_s.invert()
            dots = (tm_s.face_normals * tm_s.vertex_normals[tm_s.faces].mean(axis=1)).sum(axis=1)
            flipped_pct = float((dots < 0).mean() * 100.0) if len(dots) > 0 else 0.0
            print(
                f"[Export Normals] volume={tm_s.volume:.6f}, consistent={tm_s.is_winding_consistent}, "
                f"flipped_faces={int((dots < 0).sum())}/{len(dots)} ({flipped_pct:.2f}%)"
            )
            if flipped_pct > 1.0:
                print("[Export Normals WARN] Flipped > 1.0%; recalculando normales consistentes en Blender...")
                in_ply = OUT_DIR / "_tmp_pre_norm.ply"
                out_ply = OUT_DIR / "_tmp_post_norm.ply"
                tm_s.export(str(in_ply))
                _blender_decimate_fallback(in_ply, out_ply, len(tm_s.faces) + 10)
                tm_s = trimesh.load(str(out_ply), process=False, force="mesh")
                tm_s.update_faces(tm_s.nondegenerate_faces())
                tm_s.update_faces(tm_s.unique_faces())
                tm_s.remove_unreferenced_vertices()
                if tm_s.volume < 0:
                    tm_s.invert()
            simp_verts_np = np.ascontiguousarray(tm_s.vertices, dtype=np.float32)
            simp_faces_np = np.ascontiguousarray(tm_s.faces, dtype=np.int32)
    except Exception as exc:
        print(f"[Export Simplify WARN] Excepción en cumesh.simplify: {exc}")

    if simp_verts_np is None:
        print("[Export Simplify] Activando fallback Blender 5.3 Decimate...")
        in_ply = OUT_DIR / "_tmp_pre_decimate.ply"
        out_ply = OUT_DIR / "_tmp_post_decimate.ply"
        tm.export(str(in_ply))
        _blender_decimate_fallback(in_ply, out_ply, target_faces)
        tm_s = trimesh.load(str(out_ply), process=False, force="mesh")
        tm_s.update_faces(tm_s.nondegenerate_faces())
        tm_s.update_faces(tm_s.unique_faces())
        tm_s.remove_unreferenced_vertices()
        if tm_s.volume < 0:
            tm_s.invert()
        simp_verts_np = np.ascontiguousarray(tm_s.vertices, dtype=np.float32)
        simp_faces_np = np.ascontiguousarray(tm_s.faces, dtype=np.int32)

    # 3. UV Unwrap estable con xatlas Python (evita segfault de cumesh.uv_unwrap)
    print(f"[Export UV] Ejecutando xatlas.parametrize sobre {simp_verts_np.shape[0]} verts / {simp_faces_np.shape[0]} caras...")
    vmapping, indices, uvs = xatlas.parametrize(simp_verts_np, simp_faces_np.astype(np.uint32))
    tm_norm = trimesh.Trimesh(vertices=simp_verts_np, faces=simp_faces_np, process=False)
    v_normals_smooth = np.ascontiguousarray(tm_norm.vertex_normals, dtype=np.float32)

    out_vertices_np = np.ascontiguousarray(simp_verts_np[vmapping], dtype=np.float32)
    out_normals_np = np.ascontiguousarray(v_normals_smooth[vmapping], dtype=np.float32)
    out_faces_np = np.ascontiguousarray(indices, dtype=np.int32)
    out_uvs_np = np.ascontiguousarray(uvs, dtype=np.float32)
    print(f"[Export UV OK] uv verts={out_vertices_np.shape[0]}, faces={out_faces_np.shape[0]}, uv_range=[{out_uvs_np.min():.4f},{out_uvs_np.max():.4f}]")

    # 4. Horneado PBR 2K (nvdiffrast + proyección a malla alta + grid_sample_3d + rescate anti-negros)
    out_vertices_t = torch.from_numpy(out_vertices_np).cuda()
    out_faces_t = torch.from_numpy(out_faces_np).cuda()
    out_uvs_t = torch.from_numpy(out_uvs_np).cuda()

    # Asegurar devanado 2D uniforme (det2D >= 0) solo para rasterización UV
    uv_tri = out_uvs_t[out_faces_t.long()]
    det2d = (uv_tri[:, 1, 0] - uv_tri[:, 0, 0]) * (uv_tri[:, 2, 1] - uv_tri[:, 0, 1]) - (
        uv_tri[:, 1, 1] - uv_tri[:, 0, 1]
    ) * (uv_tri[:, 2, 0] - uv_tri[:, 0, 0])
    rast_faces_t = torch.where(
        (det2d >= 0).unsqueeze(1),
        out_faces_t,
        out_faces_t[:, [0, 2, 1]],
    ).contiguous()
    print(
        f"[Export UV Bake] Triángulos UV volteados para det2D>=0: {int((det2d < 0).sum().item())} / {out_faces_t.shape[0]}"
    )

    ctx = dr.RasterizeCudaContext()
    uvs_rast = torch.cat(
        [out_uvs_t * 2.0 - 1.0, torch.zeros_like(out_uvs_t[:, :1]), torch.ones_like(out_uvs_t[:, :1])],
        dim=-1,
    ).unsqueeze(0)
    rast = torch.zeros((1, texture_size, texture_size, 4), device="cuda", dtype=torch.float32)
    for i in range(0, rast_faces_t.shape[0], 100000):
        rast_chunk, _ = dr.rasterize(
            ctx,
            uvs_rast,
            rast_faces_t[i : i + 100000],
            resolution=[texture_size, texture_size],
        )
        mask_chunk = rast_chunk[..., 3:4] > 0
        rast_chunk[..., 3:4] += i
        rast = torch.where(mask_chunk, rast_chunk, rast)

    mask = rast[0, ..., 3] > 0
    pos = dr.interpolate(out_vertices_t.unsqueeze(0), rast, rast_faces_t)[0][0]
    valid_pos = pos[mask]
    print(f"[Export Bake] Texels válidos rasterizados: {int(mask.sum().item())} / {texture_size * texture_size}")

    # Proyección a la malla original limpia
    projected_pos = valid_pos
    try:
        bvh = cumesh.cuBVH(orig_verts_cuda, orig_faces_cuda)
        dists, face_id, uvw = _batched_unsigned_distance(bvh, valid_pos, return_uvw=True)
        dmax = float(dists.max().item()) if dists.numel() > 0 else 0.0
        print(f"[Export Bake] cuBVH unsigned_distance max={dmax:.5f}")
        if dmax < 0.02 and torch.isfinite(dists).all():
            orig_tri_verts = orig_verts_cuda[orig_faces_cuda[face_id.long()]]
            projected_pos = (orig_tri_verts * uvw.unsqueeze(-1)).sum(dim=1)
        else:
            raise RuntimeError(f"cuBVH dist fuera de umbral: {dmax:.5f}")
    except Exception as exc:
        print(f"[Export Bake WARN] Fallback cKDTree superficie original ({exc})")
        tree_surf = cKDTree(orig_verts_np)
        _, nn_idx = tree_surf.query(valid_pos.detach().cpu().numpy(), k=1, workers=-1)
        projected_pos = orig_verts_cuda[torch.from_numpy(nn_idx).long().cuda()]

    coords_cuda = coords.cuda().int()
    attr_cuda = attr_volume.cuda().float()
    sampled = grid_sample_3d(
        attr_cuda,
        torch.cat([torch.zeros_like(coords_cuda[:, :1]), coords_cuda], dim=-1),
        shape=torch.Size([1, attr_cuda.shape[1], *grid_size_t.tolist()]),
        grid=((projected_pos - aabb[0]) / voxel_size_t).reshape(1, -1, 3),
        mode="trilinear",
    )
    if sampled.dim() == 3 and sampled.shape[0] == 1:
        sampled = sampled.squeeze(0)

    # Rescate anti-píxeles negros: texels que caen justo al borde de un vóxel ocupado
    bc_slice = attr_layout["base_color"]
    al_slice = attr_layout["alpha"]
    rg_slice = attr_layout["roughness"]
    dead_mask = (
        (sampled[..., al_slice].squeeze(-1) < 0.1)
        | ((sampled[..., bc_slice].max(dim=-1).values < 0.015) & (sampled[..., rg_slice].squeeze(-1) < 0.01))
    )
    n_dead = int(dead_mask.sum().item())
    if n_dead > 0:
        coords_world_np = ((coords_cuda.float() + 0.5) * voxel_size_t - 0.5).detach().cpu().numpy()
        voxel_tree = cKDTree(coords_world_np)
        dead_pos_np = projected_pos[dead_mask].detach().cpu().numpy()
        _, nearest_vidx = voxel_tree.query(dead_pos_np, k=1, workers=-1)
        sampled[dead_mask] = attr_cuda[torch.from_numpy(nearest_vidx).long().cuda()]
        print(f"[Export Bake] Rescate anti-negros: corregidos {n_dead} texels mediante cKDTree de vóxeles")
    else:
        print("[Export Bake] Rescate anti-negros: 0 texels muertos detectados")

    attrs = torch.zeros(texture_size, texture_size, attr_cuda.shape[1], device="cuda", dtype=torch.float32)
    attrs[mask] = sampled

    mask_np = mask.detach().cpu().numpy()
    attrs_np = attrs.detach().cpu().numpy()
    base_color_raw = np.clip(attrs_np[..., bc_slice] * 255.0, 0, 255).astype(np.uint8)
    valid_black_pct = float((base_color_raw[mask_np].max(axis=-1) < 5).mean() * 100.0) if mask_np.any() else 100.0
    print(f"[Export Bake] Texels válidos casi negros (<5/255): {valid_black_pct:.3f}%")

    metallic_raw = np.clip(attrs_np[..., attr_layout["metallic"]] * 255.0, 0, 255).astype(np.uint8)[..., 0]
    roughness_raw = np.clip(attrs_np[..., rg_slice] * 255.0, 0, 255).astype(np.uint8)[..., 0]
    alpha_raw = np.clip(attrs_np[..., al_slice] * 255.0, 0, 255).astype(np.uint8)[..., 0]

    mask_inv = (~mask_np).astype(np.uint8)
    base_color = cv2.inpaint(base_color_raw, mask_inv, 5, cv2.INPAINT_TELEA)
    metallic = cv2.inpaint(metallic_raw, mask_inv, 5, cv2.INPAINT_TELEA)[..., None]
    roughness = cv2.inpaint(roughness_raw, mask_inv, 5, cv2.INPAINT_TELEA)[..., None]
    alpha = cv2.inpaint(alpha_raw, mask_inv, 5, cv2.INPAINT_TELEA)[..., None]

    material = trimesh.visual.material.PBRMaterial(
        baseColorTexture=Image.fromarray(np.concatenate([base_color, alpha], axis=-1)),
        baseColorFactor=np.array([255, 255, 255, 255], dtype=np.uint8),
        metallicRoughnessTexture=Image.fromarray(np.concatenate([np.zeros_like(metallic), roughness, metallic], axis=-1)),
        metallicFactor=1.0,
        roughnessFactor=1.0,
        alphaMode="OPAQUE",
        doubleSided=True,
    )

    # Conversión de ejes TRELLIS.2 -> glTF (Y, Z -> Z, -Y; V -> 1 - V)
    v_exp = out_vertices_np.copy()
    n_exp = out_normals_np.copy()
    uv_exp = out_uvs_np.copy()
    v_exp[:, 1], v_exp[:, 2] = out_vertices_np[:, 2].copy(), -out_vertices_np[:, 1].copy()
    n_exp[:, 1], n_exp[:, 2] = out_normals_np[:, 2].copy(), -out_normals_np[:, 1].copy()
    uv_exp[:, 1] = 1.0 - uv_exp[:, 1]

    textured_mesh = trimesh.Trimesh(
        vertices=v_exp,
        faces=out_faces_np,
        vertex_normals=n_exp,
        process=False,
        visual=trimesh.visual.TextureVisuals(uv=uv_exp, material=material),
    )
    textured_mesh.export(str(glb_path))
    print(f"[TRELLIS2 OK] Exportado {glb_path} ({glb_path.stat().st_size / (1024*1024):.2f} MB)")


def _compute_edge_stats(verts, faces) -> tuple[float, float]:
    import torch

    tri_v = verts[faces.long()]
    e01 = (tri_v[:, 1] - tri_v[:, 0]).norm(dim=1)
    e12 = (tri_v[:, 2] - tri_v[:, 1]).norm(dim=1)
    e20 = (tri_v[:, 0] - tri_v[:, 2]).norm(dim=1)
    emax_per_face = torch.maximum(torch.maximum(e01, e12), e20)
    return float(emax_per_face.max().item()), float(torch.quantile(emax_per_face, 0.99).item())


def run_generate_worker(use_cache: bool = False, export_only: bool = False) -> None:
    os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
    if str(TRELLIS2_REPO) not in sys.path:
        sys.path.insert(0, str(TRELLIS2_REPO))

    import torch
    from PIL import Image
    import trellis2.representations.mesh.base as mesh_base_mod

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = OUT_DIR / "santa_decoded_cache.pt"
    glb_path = OUT_DIR / "santa_trellis2_raw.glb"

    if (export_only or use_cache) and cache_path.exists():
        print(f"[TRELLIS2 Cache] Cargando malla decodificada desde {cache_path}...")
        payload = torch.load(cache_path, map_location="cpu", weights_only=False)
        export_clean_glb(
            raw_verts=payload["vertices"],
            raw_faces=payload["faces"],
            attr_volume=payload["attrs"],
            coords=payload["coords"],
            attr_layout=payload["layout"],
            voxel_size=float(payload["voxel_size"]),
            glb_path=glb_path,
            target_faces=90000,
            texture_size=2048,
        )
        return

    # Parche crítico Blackwell sm_120: desactivar cumesh.fill_holes() en Mesh.fill_holes
    # y registrar métricas reales recién salidas de flexible_dual_grid_to_mesh.
    def _no_cumesh_fill_holes(self_mesh, max_hole_perimeter=3e-2):
        v = self_mesh.vertices
        f = self_mesh.faces
        finite_pct = float(torch.isfinite(v).all(dim=1).float().mean().item() * 100.0)
        emax, ep99 = _compute_edge_stats(v, f)
        print(
            f"[TRELLIS2 pre-fill_holes] verts={v.shape[0]}, faces={f.shape[0]}, finite={finite_pct:.2f}%, "
            f"x=[{float(v[:,0].min()):.4f},{float(v[:,0].max()):.4f}], "
            f"y=[{float(v[:,1].min()):.4f},{float(v[:,1].max()):.4f}], "
            f"z=[{float(v[:,2].min()):.4f},{float(v[:,2].max()):.4f}], "
            f"max_edge={emax:.4f}, p99_edge={ep99:.4f} (omitido cumesh.fill_holes por Blackwell sm_120)"
        )

    mesh_base_mod.Mesh.fill_holes = _no_cumesh_fill_holes
    print("[TRELLIS2] Parcheado Mesh.fill_holes (bypass cumesh.fill_holes) + FDG estándar.")

    from trellis2.pipelines import Trellis2ImageTo3DPipeline

    _prepare_ungated_config()

    crop_path = OUT_DIR / "santa_front_crop.png"
    if not crop_path.exists():
        step_crop()

    print(f"[TRELLIS2] Cargando pipeline desde {CONFIG_DIR / 'pipeline_ungated.json'} (low_vram=True)...")
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(str(CONFIG_DIR), config_file="pipeline_ungated.json")
    pipeline.low_vram = True
    pipeline.cuda()

    # Compatibilidad transformers 5.x (DINOv3ViTModel movió `rope_embeddings` -> `rotary_emb` y `layer` -> `model.layer`)
    cond_mod = pipeline.image_cond_model
    if not hasattr(cond_mod.model, "rope_embeddings") and hasattr(cond_mod.model, "rotary_emb"):
        import types
        import torch.nn.functional as F

        def _extract_features_tf5(self_ext, image_t: torch.Tensor) -> torch.Tensor:
            m = self_ext.model
            image_t = image_t.to(m.embeddings.patch_embeddings.weight.dtype)
            hs = m.embeddings(image_t, bool_masked_pos=None)
            pe = m.rotary_emb(image_t)
            hs = m.model(hs, position_embeddings=pe).last_hidden_state
            return F.layer_norm(hs, hs.shape[-1:])

        cond_mod.extract_features = types.MethodType(_extract_features_tf5, cond_mod)
        print("[TRELLIS2] Adaptador DINOv3 transformers 5.x activado.")

    raw_img = Image.open(crop_path)
    print("[TRELLIS2] Ejecutando BiRefNet rembg + preprocess_image...")
    if pipeline.rembg_model is not None and hasattr(pipeline.rembg_model, "model"):
        pipeline.rembg_model.model.float()
    pre_img = pipeline.preprocess_image(raw_img)
    rgba_path = OUT_DIR / "santa_front_crop_rgba.png"
    pre_img.save(rgba_path)
    print(f"[TRELLIS2] Guardada máscara segmentada en {rgba_path} ({pre_img.size})")

    torch.cuda.empty_cache()
    used_mode = "1024_cascade"
    try:
        print("[TRELLIS2] Ejecutando generación 3D (`1024_cascade`, seed=42)...")
        mesh = pipeline.run(
            pre_img,
            seed=42,
            preprocess_image=False,
            pipeline_type="1024_cascade",
        )[0]
    except torch.cuda.OutOfMemoryError as exc:
        print(f"[TRELLIS2 WARN] OOM en 1024_cascade ({exc}); liberando VRAM y reintentando en `512`...")
        for m in pipeline.models.values():
            m.cpu()
        torch.cuda.empty_cache()
        used_mode = "512"
        mesh = pipeline.run(
            pre_img,
            seed=42,
            preprocess_image=False,
            pipeline_type="512",
        )[0]

    for m in pipeline.models.values():
        m.cpu()
    torch.cuda.empty_cache()

    raw_v = mesh.vertices.detach().cpu()
    raw_f = mesh.faces.detach().cpu()
    raw_coords = mesh.coords.detach().cpu()
    raw_attrs = mesh.attrs.detach().cpu()
    cache_payload = {
        "vertices": raw_v,
        "faces": raw_f,
        "coords": raw_coords,
        "attrs": raw_attrs,
        "voxel_size": float(mesh.voxel_size),
        "layout": dict(mesh.layout),
        "used_mode": used_mode,
    }
    torch.save(cache_payload, cache_path)
    print(f"[TRELLIS2 Cache] Guardada caché cruda en {cache_path} ({cache_path.stat().st_size / (1024*1024):.2f} MB)")

    export_clean_glb(
        raw_verts=raw_v,
        raw_faces=raw_f,
        attr_volume=raw_attrs,
        coords=raw_coords,
        attr_layout=dict(mesh.layout),
        voxel_size=float(mesh.voxel_size),
        glb_path=glb_path,
        target_faces=90000,
        texture_size=2048,
    )


def run_blender_audit_worker() -> None:
    import bpy
    from mathutils import Euler, Vector

    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)

    glb_path = OUT_DIR / "santa_trellis2_raw.glb"
    bpy.ops.import_scene.gltf(filepath=str(glb_path))

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    assert meshes, f"No se importaron mallas desde {glb_path}"

    # Unificar/aplicar transformaciones de raíz en caso de nodos jerárquicos glTF
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o.type == "EMPTY":
            bpy.data.objects.remove(o, do_unlink=True)

    # Medir caja global de los meshes importados
    all_pts = []
    for o in meshes:
        for v in o.data.vertices:
            all_pts.append(o.matrix_world @ v.co)
    min_v = Vector((min(p.x for p in all_pts), min(p.y for p in all_pts), min(p.z for p in all_pts)))
    max_v = Vector((max(p.x for p in all_pts), max(p.y for p in all_pts), max(p.z for p in all_pts)))
    dims = max_v - min_v
    center = (min_v + max_v) * 0.5
    print(f"[Audit GLB] Raw bbox dims=({dims.x:.3f}, {dims.y:.3f}, {dims.z:.3f}) min_z={min_v.z:.3f} max_z={max_v.z:.3f}")

    # Escalar uniformemente a altura 134 unidades FO4, centrar XY en (0,0) y apoyar Z=0
    scale_f = 134.0 / max(1e-4, dims.z)
    # import_scene.gltf deja rotation_mode='QUATERNION' y frente mirando a -Y; forzar 'XYZ' + rot_z=pi -> frente en +Y.
    rot_z = math.pi
    print(f"[Audit GLB] Orientación frontal fijada: rot_z={math.degrees(rot_z):.0f} deg (frente -> +Y)")

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.location = -Vector((center.x, center.y, min_v.z))
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    for o in meshes:
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((0.0, 0.0, rot_z), "XYZ")
        o.scale = Vector((scale_f, scale_f, scale_f))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    for o in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.shade_smooth()

    total_verts = sum(len(o.data.vertices) for o in meshes)
    total_faces = sum(len(o.data.polygons) for o in meshes)
    print(f"[Audit GLB] Normalizado Z=[0..134] | meshes={len(meshes)}, verts={total_verts}, faces={total_faces}")

    # Cycles OptiX + Iluminación de estudio fiel a concept sheet
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == "OPTIX")
    scene.cycles.device = "GPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("TrellisStudioWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.20, 0.215, 0.235, 1.0)
    bg.inputs["Strength"].default_value = 0.95
    scene.world = world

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

    cam_d = bpy.data.cameras.new("TrellisAuditCam")
    cam_o = bpy.data.objects.new("TrellisAuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    def look_at(loc, target, lens=54.0):
        cam_d.lens = lens
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "santa_trellis2_raw.blend"))

    scene.render.resolution_x = 1200
    scene.render.resolution_y = 700

    look_at((0.0, 440.0, 68.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(OUT_DIR / "panel_front.png")
    bpy.ops.render.render(write_still=True)

    look_at((-78.0, 128.0, 116.0), (0.0, 2.0, 112.0), lens=56.0)
    scene.render.filepath = str(OUT_DIR / "panel_portrait_34.png")
    bpy.ops.render.render(write_still=True)

    look_at((440.0, 0.0, 68.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(OUT_DIR / "panel_profile.png")
    bpy.ops.render.render(write_still=True)

    look_at((0.0, -440.0, 68.0), (0.0, 0.0, 67.0), lens=54.0)
    scene.render.filepath = str(OUT_DIR / "panel_back.png")
    bpy.ops.render.render(write_still=True)


def compose_audit_sheet() -> None:
    from PIL import Image, ImageDraw

    panels = [
        ("1. TRELLIS.2-4B - FRONTAL CUERPO COMPLETO (Malla y PBR generados desde Concept Art)", OUT_DIR / "panel_front.png"),
        ("2. TRELLIS.2-4B - RETRATO 3/4 CLOSE-UP (Rostro, barba, gorro y cuello)", OUT_DIR / "panel_portrait_34.png"),
        ("3. TRELLIS.2-4B - PERFIL LATERAL (Proporciones y caida del gorro)", OUT_DIR / "panel_profile.png"),
        ("4. TRELLIS.2-4B - VISTA TRASERA (Coherencia de espalda, abrigo, gorro y botas)", OUT_DIR / "panel_back.png"),
    ]
    W, H = 2400, 1400
    canvas = Image.new("RGB", (W, H), (55, 58, 64))
    draw = ImageDraw.Draw(canvas)
    slots = [(0, 0), (1200, 0), (0, 700), (1200, 700)]
    for (title, path), (sx, sy) in zip(panels, slots):
        im = Image.open(path).convert("RGB").resize((1200, 700), Image.Resampling.LANCZOS)
        canvas.paste(im, (sx, sy))
        draw.rectangle([sx + 16, sy + 14, sx + 1040, sy + 48], fill=(22, 26, 32))
        draw.text((sx + 28, sy + 24), title, fill=(242, 236, 224))
    draw.line([(1200, 0), (1200, H)], fill=(28, 30, 34), width=4)
    draw.line([(0, 700), (W, 700)], fill=(28, 30, 34), width=4)

    out_lab = OUT_DIR / "santa_trellis2_audit.png"
    canvas.save(out_lab)
    shutil.copy2(out_lab, ARTIFACT_AUDIT)
    print(f"[TRELLIS2 Audit] Lámina guardada en {out_lab} y {ARTIFACT_AUDIT}")


def main() -> None:
    if "--blender-audit-worker" in sys.argv:
        run_blender_audit_worker()
        return
    if "--blender-decimate-worker" in sys.argv:
        idx = sys.argv.index("--blender-decimate-worker")
        run_blender_decimate_worker(sys.argv[idx + 1], sys.argv[idx + 2], int(sys.argv[idx + 3]))
        return
    if "--generate-worker" in sys.argv:
        use_cache = "--use-cache" in sys.argv
        export_only = "--export-only" in sys.argv
        run_generate_worker(use_cache=use_cache, export_only=export_only)
        return

    step = "all"
    use_cache = "--use-cache" in sys.argv
    for arg in sys.argv[1:]:
        if arg.startswith("--step="):
            step = arg.split("=", 1)[1].lower()

    script_p = str(Path(__file__).resolve())
    if step in ("all", "crop"):
        step_crop()
    if step in ("all", "generate"):
        cmd = [str(TRELLIS2_PY), script_p, "--generate-worker"]
        if use_cache:
            cmd.append("--use-cache")
        subprocess.run(cmd, check=True)
    if step == "export":
        subprocess.run([str(TRELLIS2_PY), script_p, "--generate-worker", "--export-only"], check=True)
    if step in ("all", "audit"):
        subprocess.run(
            [str(BLENDER_EXE), "--background", "--python-exit-code", "1", "--python", script_p, "--", "--blender-audit-worker"],
            check=True,
        )
        compose_audit_sheet()


if __name__ == "__main__":
    main()
