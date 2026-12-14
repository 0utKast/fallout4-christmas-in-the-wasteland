# -*- coding: utf-8 -*-
"""
generar_keyframes_ney_16x9.py — Exportador determinista de Keyframes 16:9 (1920x1080)
y Hojas de Contacto QA para los 4 Actos de «NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND».

Exporta directamente las viñetas limpias aprobadas bajo ComicGuard (comic_production/output_guarded/panels/)
sin necesidad de GPU, aplicando recorte focal a 16:9 con anchor_y para no cortar rostros ni gorros,
limpia keyframes huérfanos antiguos y genera las 5 hojas de contacto QA.

Uso:
  python corto_animado_production\\generar_keyframes_ney_16x9.py --act all --force
  python corto_animado_production\\generar_keyframes_ney_16x9.py --only S09 S32 --force
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import COMIC_PANELS_DIR, CORTO_DIR  # noqa: E402

MASTER_JSON = CORTO_DIR / "storyboard_corto_ney_master.json"
CHARS_DIR = CORTO_DIR / "00_CHARACTER_INGREDIENTS"
KEYFRAMES_DIR = CORTO_DIR / "01_KEYFRAMES_16x9"
QA_DIR = CORTO_DIR / "02_QA_SHEETS"

TARGET_W = 1920
TARGET_H = 1080
TARGET_AR = TARGET_W / TARGET_H


def export_comic_panel_to_16x9(
    src_panel: Path,
    out_path: Path,
    anchor_y: float = 0.50,
    anchor_x: float = 0.50,
) -> None:
    """Focal-anchored aspect crop of an approved comic panel to crisp 1920x1080 PNG."""
    if not src_panel.is_file():
        raise FileNotFoundError(f"Approved comic panel not found: {src_panel}")
    with Image.open(src_panel) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        sar = w / max(h, 1)
        if abs(sar - TARGET_AR) < 0.01:
            cropped = rgb
        elif sar > TARGET_AR:
            nw = int(round(h * TARGET_AR))
            cx = float(anchor_x) * w
            x0 = int(round(cx - nw / 2.0))
            x0 = max(0, min(w - nw, x0))
            cropped = rgb.crop((x0, 0, x0 + nw, h))
        else:
            nh = int(round(w / TARGET_AR))
            cy = float(anchor_y) * h
            y0 = int(round(cy - nh / 2.0))
            y0 = max(0, min(h - nh, y0))
            cropped = rgb.crop((0, y0, w, y0 + nh))
        out_im = cropped.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_im.save(out_path, format="PNG")
    print(f"  [16:9 OK] {out_path.name} <- {src_panel.name} (src={w}x{h}, ax={anchor_x:.2f}, ay={anchor_y:.2f})")


def build_qa_sheets(master: dict[str, Any]) -> None:
    """Create QA contact sheets: canonical 1024x1024 ingredients + per-act 16:9 keyframes."""
    QA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 20)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    # 1. Canonical Ingredients Grid (3x3)
    chars = master["characters"]
    cols, cw, ch, hdr = 3, 520, 520, 56
    rows = math.ceil(len(chars) / cols)
    cgrid = Image.new("RGB", (cols * cw, hdr + rows * ch), (14, 14, 20))
    cdraw = ImageDraw.Draw(cgrid)
    cdraw.rectangle([0, 0, cols * cw, hdr], fill=(32, 22, 18))
    cdraw.text(
        (18, 16),
        "NAVIDAD EN EL YERMO 4K — RETRATOS CANONICOS DEL COMIC (1024x1024)",
        fill=(242, 198, 92),
        font=font,
    )
    for idx, c in enumerate(chars):
        r, col = divmod(idx, cols)
        x0, y0 = col * cw, hdr + r * ch
        p = CHARS_DIR / c["filename"]
        if p.is_file():
            with Image.open(p) as im:
                cgrid.paste(im.convert("RGB").resize((cw - 14, ch - 48), Image.Resampling.LANCZOS), (x0 + 7, y0 + 7))
        cdraw.rectangle([x0 + 7, y0 + ch - 38, x0 + cw - 7, y0 + ch - 6], fill=(22, 18, 16))
        cdraw.text((x0 + 14, y0 + ch - 30), f"{c['filename']}  |  {c['name']}", fill=(242, 198, 92), font=font_sm)
    qa_ing = QA_DIR / "qa_ingredients_canon.jpg"
    cgrid.save(qa_ing, quality=92)
    print(f"[QA] {qa_ing}")

    # 2. Per-Act 16:9 Keyframes Contact Sheets
    for act_num in (1, 2, 3, 4):
        act_shots = [s for s in master["shots"] if s["act_num"] == act_num]
        kf_entries: list[tuple[str, Path]] = []
        for s in act_shots:
            sid = s["shot_id"]
            p1 = KEYFRAMES_DIR / f"{sid}.png"
            if p1.is_file():
                kf_entries.append((f"{sid}.png [{s['comic_panel']}]", p1))
            if s.get("end_comic_panel"):
                p2 = KEYFRAMES_DIR / f"{sid}_end.png"
                if p2.is_file():
                    kf_entries.append((f"{sid}_end.png [{s['end_comic_panel']}]", p2))
        if not kf_entries:
            continue
        kcols, kw, kh = 4, 480, 270
        krows = math.ceil(len(kf_entries) / kcols)
        kgrid = Image.new("RGB", (kcols * kw, hdr + krows * kh), (14, 14, 20))
        kdraw = ImageDraw.Draw(kgrid)
        kdraw.rectangle([0, 0, kcols * kw, hdr], fill=(32, 22, 18))
        act_title = master["acts"][str(act_num)]["title_es"]
        kdraw.text(
            (18, 16),
            f"{act_title} — {len(kf_entries)} KEYFRAMES 16:9 ({TARGET_W}x{TARGET_H})",
            fill=(242, 198, 92),
            font=font,
        )
        for idx, (label, kp) in enumerate(kf_entries):
            r, col = divmod(idx, kcols)
            x0, y0 = col * kw, hdr + r * kh
            with Image.open(kp) as im:
                kgrid.paste(im.convert("RGB").resize((kw - 6, kh - 6), Image.Resampling.LANCZOS), (x0 + 3, y0 + 3))
            kdraw.rectangle([x0 + 6, y0 + 6, x0 + 230, y0 + 28], fill=(14, 14, 20))
            kdraw.text((x0 + 11, y0 + 10), label, fill=(242, 198, 92), font=font_sm)
        qa_kf = QA_DIR / f"qa_keyframes_acto{act_num}.jpg"
        kgrid.save(qa_kf, quality=90)
        print(f"[QA] {qa_kf}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--act", default="all", choices=["1", "2", "3", "4", "all"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    panels_dir = Path(master.get("comic_panels_dir", str(COMIC_PANELS_DIR)))
    only_set = set(args.only) if args.only else None
    target_acts = {1, 2, 3, 4} if args.act == "all" else {int(args.act)}

    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # Prune stale orphan keyframes from old storyboards when exporting full --act all
    expected_names: set[str] = set()
    for sh in master["shots"]:
        expected_names.add(f"{sh['shot_id']}.png")
        if sh.get("end_comic_panel"):
            expected_names.add(f"{sh['shot_id']}_end.png")

    if args.act == "all" and only_set is None:
        for old_f in KEYFRAMES_DIR.glob("*.png"):
            if old_f.name not in expected_names:
                old_f.unlink()
                print(f"  [PRUNED STALE] {old_f.name}")

    for sh in master["shots"]:
        if sh["act_num"] not in target_acts:
            continue
        sid = sh["shot_id"]

        start_name = f"{sid}.png"
        start_p = KEYFRAMES_DIR / start_name
        if not only_set or sid in only_set or start_name in only_set:
            if args.force or not start_p.is_file():
                src_p = panels_dir / f"{sh['comic_panel']}.jpg"
                export_comic_panel_to_16x9(
                    src_p,
                    start_p,
                    anchor_y=float(sh.get("comic_anchor_y", 0.50)),
                    anchor_x=float(sh.get("comic_anchor_x", 0.50)),
                )
            else:
                print(f"  [CACHED] {start_p.name}")

        if sh.get("end_comic_panel"):
            end_stem = f"{sid}_end"
            end_name = f"{end_stem}.png"
            end_p = KEYFRAMES_DIR / end_name
            if not only_set or sid in only_set or end_stem in only_set or end_name in only_set:
                if args.force or not end_p.is_file():
                    src_ep = panels_dir / f"{sh['end_comic_panel']}.jpg"
                    export_comic_panel_to_16x9(
                        src_ep,
                        end_p,
                        anchor_y=float(sh.get("end_comic_anchor_y", 0.50)),
                        anchor_x=float(sh.get("end_comic_anchor_x", 0.50)),
                    )
                else:
                    print(f"  [CACHED] {end_p.name}")

    build_qa_sheets(master)
    print(f"\n[DONE] Keyframes 16:9 ({len(expected_names)} activos) y hojas QA completados.")


if __name__ == "__main__":
    main()
