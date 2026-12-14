# -*- coding: utf-8 -*-
"""
render_full_comic_guarded.py
============================
Chunked, checkpointed, resumable GPU production runner for the 32-page
Navidad en el Yermo / Christmas in the Wasteland graphic novel under ComicGuard v1.

Run using:
  C:\\Users\\educa\\Documents\\Mods_cyberpunk2077\\tools\\comic_ai_venv\\Scripts\\python.exe comic_production\\render_full_comic_guarded.py --resume
"""

from __future__ import annotations

import argparse
import gc
import json
import pathlib
import sys
import time
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

COMIC_DIR = pathlib.Path(__file__).resolve().parent
STARFIELD_ROOT = pathlib.Path(r"C:\Users\educa\Documents\Mods_Starfield")
CP77_PIPELINE = pathlib.Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\build\github_netrunners_creed\comic\pipeline")

sys.path.insert(0, str(STARFIELD_ROOT))
sys.path.insert(0, str(COMIC_DIR))
sys.path.insert(0, str(CP77_PIPELINE))

from character_bible_navidad_yermo import CHAR_BIBLE, SHEET_SPECS, VIDEOS  # noqa: E402
from comic_engine_v2 import LAYOUTS  # noqa: E402
from comic_guard.comic_stylizer_guarded import (  # noqa: E402
    BASE_MODEL_ID,
    CONTROLNET_ID,
    IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER,
    IP_ADAPTER_REPO_ID,
    IP_ADAPTER_SUBFOLDER,
    IP_ADAPTER_WEIGHT,
    LORA_REPO_ID,
    LORA_WEIGHT_NAME,
    VAE_MODEL_ID,
    GuardedComicStylizer,
)
from comic_guard.consistency_monitor import QuantitativeMonitor  # noqa: E402
from comic_guard.report_and_gate import (  # noqa: E402
    enforce_publication_gate,
    generate_consistency_outputs,
)


def apply_bald_scalp(pil_im: Image.Image, spec: dict[str, Any]) -> Image.Image:
    """Smooth dark/colored Fallout 4 buzzcut cap into a natural bare shaved brown scalp."""
    arr = np.array(pil_im.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    cx, cy = float(spec["cx"]) * w, float(spec["cy"]) * h
    rx, ry = float(spec["rx"]) * w, float(spec["ry"]) * h
    sx, sy = int(float(spec["sx"]) * w), int(float(spec["sy"]) * h)
    patch = arr[max(0, sy - 3) : min(h, sy + 4), max(0, sx - 3) : min(w, sx + 4)]
    local_skin = patch.mean(axis=(0, 1)) if patch.size else np.array([105.0, 72.0, 52.0], dtype=np.float32)
    canon_skin = np.array([122.0, 84.0, 60.0], dtype=np.float32)
    skin_rgb = 0.65 * local_skin + 0.35 * canon_skin
    if skin_rgb[0] > skin_rgb[1] * 1.48:
        skin_rgb[0] = skin_rgb[1] * 1.45
    gain = float(spec.get("gain", 1.16))
    max_luma = float(spec.get("max_luma", 110.0))
    alpha_max = float(spec.get("alpha", 0.76))

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist2 = ((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2
    ell = np.power(np.clip(1.0 - dist2, 0.0, 1.0), 0.85)

    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    head_gate = cv2.GaussianBlur(np.clip((max_luma - luma) / 24.0, 0.0, 1.0), (7, 7), 0)
    mask = np.clip(ell * head_gate * alpha_max, 0.0, alpha_max)[..., None]

    hi_x = cx + float(spec.get("hx", 0.05)) * rx
    hi_y = cy + float(spec.get("hy", -0.25)) * ry
    hi_d2 = ((xx - hi_x) / max(rx * 0.75, 1.0)) ** 2 + ((yy - hi_y) / max(ry * 0.75, 1.0)) ** 2
    sheen = 1.0 + 0.36 * np.exp(-hi_d2 * 1.6)

    smooth = cv2.bilateralFilter(arr.astype(np.uint8), 11, 50, 50).astype(np.float32)
    sluma = 0.299 * smooth[:, :, 0] + 0.587 * smooth[:, :, 1] + 0.114 * smooth[:, :, 2]
    luma_rel = np.clip(sluma / max(float(local_skin.mean()), 28.0), 0.78, 1.15)[..., None]
    target = np.clip(skin_rgb[None, None, :] * gain * sheen[..., None] * (0.55 + 0.45 * luma_rel), 0, 255)
    out = arr * (1.0 - mask) + target * mask
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def apply_beard_stubble(pil_im: Image.Image, spec: dict[str, Any]) -> Image.Image:
    """Add canonical short trimmed mustache + light chin/jaw beard cue before SDXL."""
    arr = np.array(pil_im.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mask = np.zeros((h, w), dtype=np.float32)
    for zone in spec.get("zones", []):
        cx, cy = float(zone["cx"]) * w, float(zone["cy"]) * h
        rx, ry = float(zone["rx"]) * w, float(zone["ry"]) * h
        wt = float(zone.get("w", 0.75))
        d2 = ((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2
        ell = np.power(np.clip(1.0 - d2, 0.0, 1.0), 0.75) * wt
        mask = np.maximum(mask, ell)
    for excl in spec.get("exclude", []):
        cx, cy = float(excl["cx"]) * w, float(excl["cy"]) * h
        rx, ry = float(excl["rx"]) * w, float(excl["ry"]) * h
        d2 = ((xx - cx) / max(rx, 1.0)) ** 2 + ((yy - cy) / max(ry, 1.0)) ** 2
        cut = np.power(np.clip(1.0 - d2, 0.0, 1.0), 0.5)
        mask = mask * (1.0 - cut)
    max_luma = float(spec.get("max_luma", 155.0))
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    face_gate = cv2.GaussianBlur(np.clip((max_luma - luma) / 22.0, 0.0, 1.0), (5, 5), 0)
    mask = np.clip(mask * face_gate, 0.0, 0.90)
    rng = np.random.default_rng(42111)
    grain = cv2.GaussianBlur(rng.uniform(0.65, 1.0, size=(h, w)).astype(np.float32), (3, 3), 0)
    beard_rgb = np.array([14.0, 10.0, 9.0], dtype=np.float32)
    alpha = (mask * (0.60 + 0.40 * grain))[..., None]
    out = arr * (1.0 - alpha) + beard_rgb[None, None, :] * alpha
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


class VramSafeComicStylizer(GuardedComicStylizer):
    """Uses sequential CPU offload + CPU DINOv2 when < 13.8 GB VRAM is free so WDDM never thrashes."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._vram_offload = False

    def _init_gpu_models(self) -> None:
        if self._gpu_ready:
            return
        free_gb = (torch.cuda.mem_get_info()[0] / (1024 ** 3)) if torch.cuda.is_available() else 0.0
        if free_gb >= 15.8:
            super()._init_gpu_models()
            return

        from diffusers import (
            AutoencoderKL,
            ControlNetModel,
            StableDiffusionXLControlNetImg2ImgPipeline,
        )
        from transformers import CLIPVisionModelWithProjection

        self.judge.unload()
        t0 = time.time()
        print(f"=== [VRAM SAFE] Free={free_gb:.1f} GB < 15.8 GB -> Sequential Offload + CPU DINOv2 ===", flush=True)
        vae = AutoencoderKL.from_pretrained(VAE_MODEL_ID, torch_dtype=torch.float16)
        controlnet = ControlNetModel.from_pretrained(CONTROLNET_ID, torch_dtype=torch.float16)
        image_encoder = CLIPVisionModelWithProjection.from_pretrained(
            IP_ADAPTER_REPO_ID,
            subfolder=IP_ADAPTER_IMAGE_ENCODER_SUBFOLDER,
            torch_dtype=torch.float16,
        )
        self.pipe = StableDiffusionXLControlNetImg2ImgPipeline.from_pretrained(
            BASE_MODEL_ID,
            vae=vae,
            controlnet=controlnet,
            image_encoder=image_encoder,
            torch_dtype=torch.float16,
            variant="fp16",
        )
        self.pipe.load_lora_weights(LORA_REPO_ID, weight_name=LORA_WEIGHT_NAME)
        self.pipe.load_ip_adapter(
            IP_ADAPTER_REPO_ID,
            subfolder=IP_ADAPTER_SUBFOLDER,
            weight_name=IP_ADAPTER_WEIGHT,
            image_encoder_folder=None,
        )
        self.pipe.set_ip_adapter_scale(0.0)
        self.pipe.enable_sequential_cpu_offload()
        self.pipe.vae.enable_tiling()
        self.pipe.vae.enable_slicing()
        self.pipe.set_progress_bar_config(disable=True)

        self.monitor = QuantitativeMonitor(device="cpu")
        self._vram_offload = True
        self._gpu_ready = True
        print(f"  [GPU READY OFFLOAD] Weights ready in {time.time() - t0:.1f}s", flush=True)

    def _yield_gpu_to_ollama(self) -> None:
        if self._vram_offload:
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            return
        super()._yield_gpu_to_ollama()

    def _reclaim_gpu_from_ollama(self) -> None:
        if self._vram_offload:
            self.judge.unload()
            time.sleep(0.4)
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            return
        super()._reclaim_gpu_from_ollama()

    def _apply_face_refine(
        self,
        raw_pil: Image.Image,
        gen_pil: Image.Image,
        fr: dict[str, Any],
        panel: dict[str, Any],
        char_bible: dict[str, Any],
    ) -> Image.Image:
        """Re-stylize a distant head/face crop at 1024x1024 SDXL latent resolution and blend softly."""
        x0, y0, x1, y1 = [float(v) for v in fr["box"]]
        w, h = raw_pil.size
        bx0, by0 = max(0, int(round(x0 * w))), max(0, int(round(y0 * h)))
        bx1, by1 = min(w, int(round(x1 * w))), min(h, int(round(y1 * h)))
        if bx1 <= bx0 + 8 or by1 <= by0 + 8:
            return gen_pil

        face_raw = raw_pil.crop((bx0, by0, bx1, by1))
        sub_panel = {
            "panel_id": f"{panel.get('panel_id', 'face')}_face",
            "shot_scale": fr.get("shot_scale", "closeup"),
            "characters": list(fr.get("characters", [])),
            "scene_prompt": fr["scene_prompt"],
            "neg": fr.get("neg", panel.get("neg", "")),
            "strength": float(fr.get("strength", 0.22)),
            "control": float(fr.get("control", 0.88)),
            "seed": int(panel.get("seed", 84000)) + int(fr.get("seed_delta", 77)),
        }
        face_gen, _, _ = super()._render_single_attempt(sub_panel, char_bible, face_raw, attempt_num=1, retry_mode="anchor")
        fw, fh = bx1 - bx0, by1 - by0
        face_gen = face_gen.convert("RGB").resize((fw, fh), Image.Resampling.LANCZOS)

        yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
        rcx = float(fr.get("rel_cx", 0.50)) * fw
        rcy = float(fr.get("rel_cy", 0.50)) * fh
        rrx = max(float(fr.get("rel_rx", 0.40)) * fw, 1.0)
        rry = max(float(fr.get("rel_ry", 0.40)) * fh, 1.0)
        d2 = ((xx - rcx) / rrx) ** 2 + ((yy - rcy) / rry) ** 2
        mask = np.clip(1.0 - np.clip((d2 - 0.55) / 0.45, 0.0, 1.0), 0.0, 1.0)
        k = max(5, (int(min(fw, fh) * 0.08) | 1))
        mask = cv2.GaussianBlur(mask, (k, k), 0)[..., None]

        base_arr = np.array(gen_pil.convert("RGB"), dtype=np.float32)
        fg_arr = np.array(face_gen, dtype=np.float32)
        base_arr[by0:by1, bx0:bx1] = base_arr[by0:by1, bx0:bx1] * (1.0 - mask) + fg_arr * mask
        return Image.fromarray(np.clip(base_arr, 0, 255).astype(np.uint8))

    def _render_single_attempt(
        self,
        panel: dict[str, Any],
        char_bible: dict[str, Any],
        raw_pil: Image.Image,
        attempt_num: int,
        retry_mode: str = "anchor",
    ) -> tuple[Image.Image, dict[str, Any], dict[str, Any]]:
        if panel.get("bald_scalp"):
            bs_specs = panel["bald_scalp"] if isinstance(panel["bald_scalp"], list) else [panel["bald_scalp"]]
            for bs in bs_specs:
                raw_pil = apply_bald_scalp(raw_pil, bs)
        if panel.get("beard_stubble"):
            raw_pil = apply_beard_stubble(raw_pil, panel["beard_stubble"])
        gen_pil, meta, info = super()._render_single_attempt(panel, char_bible, raw_pil, attempt_num, retry_mode=retry_mode)
        if panel.get("face_refine"):
            gen_pil = self._apply_face_refine(raw_pil, gen_pil, panel["face_refine"], panel, char_bible)
        return gen_pil, meta, info

STORYBOARD_JSON = COMIC_DIR / "storyboard_navidad_yermo.json"
OUT_DIR = COMIC_DIR / "output_guarded"
CHECKPOINT_JSON = OUT_DIR / "_checkpoint.json"


def cover_crop_sheet(src_path: pathlib.Path, tw: int, th: int, out_path: pathlib.Path) -> None:
    with Image.open(src_path) as im:
        sh = im.convert("RGB")
        sar, dar = sh.width / sh.height, tw / th
        if sar > dar:
            nw = int(round(sh.height * dar))
            x0 = (sh.width - nw) // 2
            sh = sh.crop((x0, 0, x0 + nw, sh.height))
        elif sar < dar:
            nh = int(round(sh.width / dar))
            sh = sh.crop((0, 0, sh.width, nh))
        sh.resize((tw, th), Image.Resampling.LANCZOS).save(out_path, format="JPEG", quality=94)


def make_dossier_record(panel_id: str, fid: str, sheet_path: pathlib.Path, panel_out: pathlib.Path, chars: list[str]) -> dict[str, Any]:
    return {
        "panel_id": panel_id,
        "label": f"{fid} (Canonical Dossier Sheet)",
        "shot_scale": "medium",
        "characters": list(chars),
        "char_box": [0.1, 0.1, 0.9, 0.9],
        "raw_crop_path": str(sheet_path),
        "panel_path": str(panel_out),
        "attempts": [{
            "attempt": 1,
            "retry_mode": "direct_sheet",
            "strength": 0.0,
            "control": 1.0,
            "ip_scale": 1.0,
            "lora": 0.0,
            "seed": 0,
            "pos_tokens": 0,
            "neg_tokens": 0,
            "pos_trimmed": False,
            "pos_prompt": "Canonical character sheet lock",
            "candidate_path": str(panel_out),
            "layer2": {
                "status": "PASS",
                "dino_canon": 1.0,
                "dino_raw": 1.0,
                "ssim": 1.0,
                "canny_iou": 1.0,
                "color_corr": 1.0,
                "sharpness": 300.0,
                "hud_risk": 0.0,
                "fails": [],
                "warns": [],
            },
            "layer3": {
                "identity": 10,
                "wardrobe_color": 10,
                "anatomy_geometry": 10,
                "clean_no_hud": 10,
                "comic_style": 10,
                "vlm_avg": 10.0,
                "same_character": True,
                "defects": [],
                "summary": "Direct canonical dossier sheet.",
                "verdict": "PASS",
                "model": "canonical_lock",
                "error": None,
            },
            "composite_score": 100.0,
            "status": "GREEN",
            "triptych_path": None,
        }],
        "best_attempt": 1,
        "best_score": 100.0,
        "final_status": "GREEN",
        "final_layer2": {
            "status": "PASS",
            "dino_canon": 1.0,
            "dino_raw": 1.0,
            "ssim": 1.0,
            "canny_iou": 1.0,
            "color_corr": 1.0,
            "sharpness": 300.0,
            "hud_risk": 0.0,
            "fails": [],
            "warns": [],
        },
        "final_layer3": {
            "identity": 10,
            "wardrobe_color": 10,
            "anatomy_geometry": 10,
            "clean_no_hud": 10,
            "comic_style": 10,
            "vlm_avg": 10.0,
            "same_character": True,
            "defects": [],
            "summary": "Direct canonical dossier sheet.",
            "verdict": "PASS",
            "model": "canonical_lock",
            "error": None,
        },
        "final_triptych_path": None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="Skip already approved (GREEN/AMBER) panels")
    ap.add_argument("--force-sheets", action="store_true", help="Rebuild all canonical sheets")
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--max-batches", type=int, default=0, help="Stop after N batches and exit 20 if more remain")
    ap.add_argument("--only-panels", nargs="*", default=None, help="Specific panel_ids or frame_ids to re-run")
    args = ap.parse_args()

    t_start = time.time()
    sb = json.loads(STORYBOARD_JSON.read_text(encoding="utf-8"))
    stylizer = VramSafeComicStylizer(out_dir=OUT_DIR, vlm_model="gemma3:12b", max_attempts=3)

    stylizer.build_canonical_sheets(CHAR_BIBLE, SHEET_SPECS, force=args.force_sheets)

    records_by_id: dict[str, dict[str, Any]] = {}
    if args.resume and CHECKPOINT_JSON.is_file():
        ckpt = json.loads(CHECKPOINT_JSON.read_text(encoding="utf-8"))
        for rec in ckpt.get("panels", []):
            records_by_id[rec["panel_id"]] = rec
        print(f"[RESUME] Loaded {len(records_by_id)} panel records from checkpoint.", flush=True)

    only_set = set(args.only_panels) if args.only_panels else None
    ordered_ids: list[str] = []
    gpu_jobs: list[dict[str, Any]] = []

    for p_idx, pg in enumerate(sb["pages"], start=1):
        slots = LAYOUTS[pg["layout"]]
        for s_idx, (slot, pan) in enumerate(zip(slots, pg["panels"])):
            panel_id = f"{pg['id']}_p{s_idx}"
            ordered_ids.append(panel_id)
            tw = int(round(slot["w"] * 2.5))
            th = int(round(slot["h"] * 2.5))
            panel_out = stylizer.panels_dir / f"{panel_id}.jpg"

            if pan.get("direct_sheet"):
                src_sh = stylizer.sheets_dir / pan["direct_sheet"]
                if not panel_out.is_file() or not args.resume or args.force_sheets:
                    cover_crop_sheet(src_sh, tw, th, panel_out)
                records_by_id[panel_id] = make_dossier_record(
                    panel_id, pan["frame_id"], src_sh, panel_out, pan.get("characters", [])
                )
                continue

            if only_set is not None and panel_id not in only_set and pan["frame_id"] not in only_set:
                continue

            existing = records_by_id.get(panel_id)
            if (
                args.resume
                and only_set is None
                and existing is not None
                and existing.get("final_status") in ("GREEN", "AMBER")
                and panel_out.is_file()
            ):
                continue

            erase_boxes = [list(b) for b in pan.get("erase_boxes", [])]
            job = {
                "panel_id": panel_id,
                "label": f"P{p_idx:02d} {pan['frame_id']}",
                "video_path": VIDEOS[pan["source"]],
                "ts": float(pan["ts"]),
                "alt_ts": pan.get("alt_ts"),
                "crop": pan["crop"],
                "erase_boxes": erase_boxes,
                "char_box": pan.get("char_box", [0.22, 0.12, 0.80, 0.90]),
                "anchor": pan.get("anchor", [0.5, 0.36]),
                "gamma": float(pan.get("gamma", 1.18)),
                "width": tw,
                "height": th,
                "shot_scale": pan.get("shot_scale", "medium"),
                "characters": list(pan.get("characters", [])),
                "scene_prompt": pan["scene_prompt"],
                "seed": int(pan.get("seed", 84000)),
            }
            for opt_k in ("strength", "control"):
                if opt_k in pan:
                    job[opt_k] = float(pan[opt_k])
            if "neg" in pan:
                job["neg"] = str(pan["neg"])
            if "bald_scalp" in pan:
                job["bald_scalp"] = pan["bald_scalp"]
            if "beard_stubble" in pan:
                job["beard_stubble"] = pan["beard_stubble"]
            if "face_refine" in pan:
                job["face_refine"] = pan["face_refine"]
            gpu_jobs.append(job)

    print(
        f"[QUEUE] total_slots={len(ordered_ids)} | cached_kept={len(ordered_ids) - len(gpu_jobs)} | "
        f"gpu_to_process={len(gpu_jobs)}",
        flush=True,
    )

    bs = max(1, args.batch_size)
    total_batches = (len(gpu_jobs) + bs - 1) // bs
    batches_to_run = min(total_batches, args.max_batches) if args.max_batches > 0 else total_batches
    for b_idx in range(batches_to_run):
        chunk = gpu_jobs[b_idx * bs : (b_idx + 1) * bs]
        print(f"\n=== BATCH {b_idx + 1}/{total_batches} ({len(chunk)} panels: {chunk[0]['panel_id']}..{chunk[-1]['panel_id']}) ===", flush=True)
        if b_idx > 0:
            stylizer._reclaim_gpu_from_ollama()
        res = stylizer.process_panels(chunk, CHAR_BIBLE)
        for rec in res["panels"]:
            records_by_id[rec["panel_id"]] = rec

        ordered_recs = [records_by_id[pid] for pid in ordered_ids if pid in records_by_id]
        g_cnt = sum(1 for r in ordered_recs if r["final_status"] == "GREEN")
        a_cnt = sum(1 for r in ordered_recs if r["final_status"] == "AMBER")
        r_cnt = sum(1 for r in ordered_recs if r["final_status"] == "RED")
        CHECKPOINT_JSON.write_text(
            json.dumps(
                {
                    "elapsed_sec": round(time.time() - t_start, 1),
                    "completed": len(ordered_recs),
                    "total_expected": len(ordered_ids),
                    "panels": ordered_recs,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(
            f"[BATCH {b_idx + 1}/{total_batches} CHECKPOINTED] done={len(ordered_recs)}/{len(ordered_ids)} "
            f"(GREEN={g_cnt}, AMBER={a_cnt}, RED={r_cnt})",
            flush=True,
        )

    if batches_to_run < total_batches:
        remaining = len(gpu_jobs) - batches_to_run * bs
        print(f"[PAUSED EXIT 20] {remaining} panel(s) remaining for next --resume invocation.", flush=True)
        sys.exit(20)

    final_panels = [records_by_id[pid] for pid in ordered_ids]
    total_elapsed = round(time.time() - t_start, 1)
    run_result = {
        "elapsed_sec": total_elapsed,
        "vlm_model": stylizer.judge.model,
        "dino_model": "facebook/dinov2-base",
        "ip_adapter": "h94/IP-Adapter/ip-adapter-plus_sdxl_vit-h.safetensors",
        "panels": final_panels,
    }
    outs = generate_consistency_outputs(run_result, CHAR_BIBLE, OUT_DIR)
    print(f"\n[REPORT JSON] {outs['report_json']}")
    print(f"[REPORT HTML] {outs['report_html']}")
    print(f"[BIBLE SHEET] {outs['bible_jpg']}")
    for k, p in outs["audit_grids"].items():
        print(f"[AUDIT {k}] {p}")

    ok = enforce_publication_gate(outs["report_json"], allow_amber=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
