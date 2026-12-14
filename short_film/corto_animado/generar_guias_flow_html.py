# -*- coding: utf-8 -*-
"""
generar_guias_flow_html.py — Consolas Interactivas HTML de Producción para Google Flow (Veo 3.1)
de los 4 Actos de «NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND» (4K):
  - GUIA_PRODUCCION_FLOW_INDEX.html
  - GUIA_PRODUCCION_FLOW_ACTO1.html .. ACTO4.html

100 % modo "Ingredients to Video" (1 único keyframe inicial 16:9 + retratos canónicos),
1 toma por prompt y duración explícita destacada en cada ficha (8s, 10s, 12s o 15s máx.).
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from typing import Any

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import CORTO_DIR, PORTAL_URL  # noqa: E402

MASTER_JSON = CORTO_DIR / "storyboard_corto_ney_master.json"


def _dur_badge(dur_sec: int) -> tuple[str, str]:
    if dur_sec >= 15:
        return "dur-max", f"⏱️ {dur_sec}s (MÁX)"
    if dur_sec >= 12:
        return "dur-std", f"⏱️ {dur_sec}s (ESTÁNDAR)"
    if dur_sec >= 10:
        return "dur-mid", f"⏱️ {dur_sec}s (MEDIO)"
    return "dur-short", f"⏱️ {dur_sec}s (CORTO)"


def _dur_summary(shots: list[dict[str, Any]]) -> str:
    counts: dict[int, int] = {}
    for s in shots:
        d = int(s["duration_gen_sec"])
        counts[d] = counts.get(d, 0) + 1
    return " · ".join(f"{cnt}×{d}s" for d, cnt in sorted(counts.items()))


def _build_act_html(act_num: int, master: dict[str, Any]) -> str:
    meta = master["acts"][str(act_num)]
    shots = [s for s in master["shots"] if s["act_num"] == act_num]
    chars = master["characters"]
    dir_chars = str((CORTO_DIR / "00_CHARACTER_INGREDIENTS").resolve())
    dir_kf = str((CORTO_DIR / "01_KEYFRAMES_16x9").resolve())
    dir_out = str((CORTO_DIR / "03_CLIPS_FLOW").resolve())
    dir_out_4k = str((CORTO_DIR / "03_CLIPS_FLOW_4K").resolve())

    char_cards: list[str] = []
    for ch in chars:
        rel_img = f"00_CHARACTER_INGREDIENTS/{ch['filename']}"
        abs_img = str((CORTO_DIR / rel_img).resolve())
        exists = (CORTO_DIR / rel_img).is_file()
        img_tag = f'<img src="{rel_img}" alt="{html.escape(ch["name"])}" />' if exists else '<div class="missing">Pendiente</div>'
        lock_desc = ch.get("char_lock", "")
        char_cards.append(f"""
        <article class="char-card">
          <div class="char-thumb">{img_tag}</div>
          <div class="char-meta">
            <h4>{html.escape(ch['name'])}</h4>
            <div class="path-copy-row">
              <code>{html.escape(rel_img)}</code>
              <button type="button" class="mini-copy" data-copy="{html.escape(abs_img)}">Copiar ruta</button>
            </div>
            <p class="char-desc">{html.escape(lock_desc)}</p>
          </div>
        </article>""")

    shot_cards: list[str] = []
    for sh in shots:
        sid = sh["shot_id"]
        start_rel = f"01_KEYFRAMES_16x9/{sid}.png"
        start_abs = str((CORTO_DIR / start_rel).resolve())
        has_start = (CORTO_DIR / start_rel).is_file()
        start_img = f'<img src="{start_rel}" alt="{sid}" />' if has_start else f'<div class="missing-16x9">{sid}.png</div>'

        upload_chips = [
            f'<span class="ing-chip"><strong>Keyframe 16:9:</strong> <code>{html.escape(start_rel)}</code> <button type="button" class="mini-copy" data-copy="{html.escape(start_abs)}">Copiar</button></span>'
        ]
        for ing in sh.get("ingredients", []):
            if ing:
                ing_rel = f"00_CHARACTER_INGREDIENTS/{ing}"
                ing_abs = str((CORTO_DIR / ing_rel).resolve())
                upload_chips.append(
                    f'<span class="ing-chip"><code>{html.escape(ing_rel)}</code> <button type="button" class="mini-copy" data-copy="{html.escape(ing_abs)}">Copiar</button></span>'
                )

        clip_single = f"{sid}.mp4"
        clip_alt_a = f"{sid}a.mp4"
        clip_4k = f"{sid}_4k.mp4"
        has_clip = (
            (CORTO_DIR / "03_CLIPS_FLOW" / clip_single).is_file()
            or (CORTO_DIR / "03_CLIPS_FLOW" / clip_alt_a).is_file()
            or (CORTO_DIR / "03_CLIPS_FLOW" / f"A{act_num}_{sid.lower()}.mp4").is_file()
        )
        has_clip_4k = (CORTO_DIR / "03_CLIPS_FLOW_4K" / clip_4k).is_file()

        dur_sec = int(sh["duration_gen_sec"])
        dur_cls, dur_txt = _dur_badge(dur_sec)
        dur_reason = sh.get("duration_reason_es", "")
        lip_badge = '<span class="badge lip">LIP-SYNC / DIÁLOGO</span>' if sh.get("lip_sync") else '<span class="badge quiet">AMBIENTE + NARRADOR OFF</span>'
        comic_src = sh.get("comic_panel", "")
        cam_lbl = sh.get("cam_motion", "push_in")

        extra_rows: list[str] = [
            f'<div class="dur-row"><span class="badge {dur_cls}">{dur_txt}</span> <span>{html.escape(dur_reason)}</span></div>'
        ]
        if sh.get("sfx"):
            extra_rows.append(
                f'<div class="voices-row"><strong>&#128266; SFX Sincronizado:</strong> <code>{html.escape(sh["sfx"])}</code> (offset +{sh.get("sfx_offset_s", 0.4):.1f}s)</div>'
            )
        if sh.get("gameplay"):
            gp = sh["gameplay"]
            extra_rows.append(
                f'<div class="voices-row"><strong>&#127918; Inserto Gameplay 4K (opcional/apoyo):</strong> <code>t={gp["start_s"]}s ({gp["dur_s"]}s) — {html.escape(gp["label_es"])} / {html.escape(gp["label_en"])}</code></div>'
            )

        shot_cards.append(f"""
        <article class="shot-card {'is-done' if (has_clip or has_clip_4k) else ''}" data-shot="{sid}">
          <div class="shot-head">
            <div class="shot-title-grp">
              <span class="badge id">{sid}</span>
              <span class="badge">{html.escape(sh['speaker'].upper())}</span>
              {lip_badge}
              <span class="badge comic">Viñeta: {html.escape(comic_src)}</span>
              <h3>{html.escape(sh['title_es'])} / <em>{html.escape(sh['title_en'])}</em></h3>
            </div>
            <div class="shot-meta-grp">
              <span class="badge {dur_cls}">{dur_txt}</span>
              <span class="badge cyan">Ingredients to Video</span>
              <span class="badge amber">{cam_lbl} &middot; 1 toma ({sh['credits']} cr.)</span>
            </div>
          </div>
          <div class="kf-grid">
            <div class="kf-col">
              <div class="kf-head-row">
                <span class="kf-lbl">KEYFRAME 16:9 ÚNICO &rarr; {html.escape(start_rel)} <em>[{html.escape(comic_src)}]</em></span>
                <button type="button" class="mini-copy" data-copy="{html.escape(start_abs)}">Copiar ruta Keyframe</button>
              </div>
              {start_img}
            </div>
          </div>
          <div class="upload-row"><strong>&#128228; Ingredientes en Google Flow:</strong><div class="chip-wrap">{' '.join(upload_chips)}</div></div>
          <div class="save-row">
            <strong>&#128190; Guardar descarga (1 toma):</strong>
            <label class="done-chk"><input type="checkbox" class="chk-shot" data-shot="{sid}_flow" {'checked data-disk="1"' if has_clip else ''} /> <code>03_CLIPS_FLOW/{clip_single}</code></label>
            <label class="done-chk"><input type="checkbox" class="chk-shot" data-shot="{sid}_4k" {'checked data-disk="1"' if has_clip_4k else ''} /> <code>03_CLIPS_FLOW_4K/{clip_4k}</code></label>
          </div>
          <div class="prompt-wrap">
            <div class="prompt-bar">
              <span>Prompt Google Flow (Veo 3.1 &middot; Ingredients to Video &middot; {dur_sec}s)</span>
              <button type="button" class="copy-btn" data-copy="{html.escape(sh['prompt'])}">&#128203; Copiar Prompt</button>
            </div>
            <pre class="prompt-txt">{html.escape(sh['prompt'])}</pre>
          </div>
          <div class="narr-box">
            <strong>&#127897;&#65039; Voz ({html.escape(sh['speaker'].upper())}):</strong><br>
            <span class="lang-tag">ES:</span> {html.escape(sh['line_es'])}<br>
            <span class="lang-tag">EN:</span> <em>{html.escape(sh['line_en'])}</em>
          </div>
          {''.join(extra_rows)}
        </article>""")

    nav_links = " ".join(
        f'<a class="nav-pill {"active" if i == act_num else ""}" href="GUIA_PRODUCCION_FLOW_ACTO{i}.html">Acto {i}</a>'
        for i in (1, 2, 3, 4)
    )
    act_dur_txt = _dur_summary(shots)
    act_total_s = sum(int(s["duration_gen_sec"]) for s in shots)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Acto {act_num} — Consola Google Flow | Navidad en el Yermo 4K</title>
  <style>
    :root {{ --bg:#0d0e14; --panel:#171923; --border:#352c26; --text:#f3eee6; --muted:#b8ab99; --gold:#f0b94a; --crimson:#c83e37; --green:#22c55e; --cyan:#4fd1ff; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:"Segoe UI",system-ui,sans-serif; background:var(--bg); color:var(--text); line-height:1.45; }}
    header {{ position:sticky; top:0; z-index:40; background:rgba(13,14,20,0.94); border-bottom:1px solid var(--border); padding:14px 24px; backdrop-filter:blur(8px); }}
    .hdr-top {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; max-width:1440px; margin:0 auto; }}
    h1 {{ margin:0; font-size:1.15rem; color:var(--gold); }}
    .nav-bar {{ display:flex; gap:8px; flex-wrap:wrap; }}
    .nav-pill {{ color:var(--muted); text-decoration:none; border:1px solid var(--border); border-radius:999px; padding:5px 12px; font-size:0.82rem; }}
    .nav-pill.active, .nav-pill:hover {{ border-color:var(--gold); color:var(--gold); }}
    main {{ max-width:1440px; margin:0 auto; padding:20px 24px 60px; }}
    .mode-banner {{ background:#111726; border:1px solid #2b4466; border-radius:10px; padding:11px 16px; margin-bottom:16px; font-size:0.88rem; color:#dbeafe; display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; }}
    .folder-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:12px; margin-bottom:22px; }}
    .folder-box {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:12px; }}
    .path-copy-row {{ display:flex; align-items:center; justify-content:space-between; gap:8px; margin-top:6px; }}
    code {{ background:#090b10; padding:2px 6px; border-radius:5px; color:#f8d27a; font-size:0.8rem; word-break:break-all; }}
    button {{ cursor:pointer; background:#291f1b; color:var(--gold); border:1px solid var(--gold); border-radius:6px; padding:4px 9px; font-size:0.76rem; font-weight:600; white-space:nowrap; }}
    button:hover {{ background:var(--gold); color:#120f0c; }}
    .char-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:12px; margin-bottom:28px; }}
    .char-card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; overflow:hidden; display:flex; flex-direction:column; }}
    .char-thumb img {{ width:100%; aspect-ratio:1/1; object-fit:cover; display:block; }}
    .char-meta {{ padding:10px; }}
    .char-meta h4 {{ margin:0 0 6px; font-size:0.88rem; color:var(--gold); }}
    .char-desc {{ margin:8px 0 0; font-size:0.77rem; color:var(--muted); }}
    .shot-card {{ background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:16px; margin-bottom:20px; }}
    .shot-card.is-done {{ border-color:var(--green); }}
    .shot-head {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:12px; }}
    .shot-title-grp, .shot-meta-grp {{ display:flex; align-items:center; flex-wrap:wrap; gap:8px; }}
    .shot-title-grp h3 {{ margin:0; font-size:1rem; }}
    .badge {{ font-size:0.74rem; font-weight:700; padding:4px 9px; border-radius:6px; background:#232635; color:var(--text); }}
    .badge.id {{ background:var(--crimson); color:#fff; }}
    .badge.amber {{ background:#3a2b10; color:var(--gold); }}
    .badge.cyan {{ background:#0e3345; color:var(--cyan); border:1px solid #286a88; }}
    .badge.lip {{ background:#163826; color:#7ce8a6; }}
    .badge.comic {{ background:#27213a; color:#d8c4ff; }}
    .badge.dur-max {{ background:#631c22; color:#ffd6d6; border:1px solid #f87171; font-size:0.82rem; }}
    .badge.dur-std {{ background:#3d2f0e; color:#fde68a; border:1px solid #f0b94a; font-size:0.82rem; }}
    .badge.dur-mid {{ background:#213447; color:#bae6fd; border:1px solid #38bdf8; font-size:0.82rem; }}
    .badge.dur-short {{ background:#14383b; color:#99f6e4; border:1px solid #2dd4bf; font-size:0.82rem; }}
    .kf-grid {{ display:grid; grid-template-columns:1fr; gap:12px; margin-bottom:12px; max-width:960px; }}
    .kf-head-row {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:5px; flex-wrap:wrap; }}
    .kf-col img {{ width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:8px; border:1px solid var(--border); display:block; }}
    .kf-lbl {{ font-size:0.76rem; color:var(--muted); }}
    .upload-row, .save-row, .narr-box, .voices-row, .dur-row {{ margin-top:10px; padding:9px 12px; background:#11131b; border-radius:8px; font-size:0.86rem; }}
    .dur-row {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; border-left:3px solid var(--gold); }}
    .chip-wrap {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:6px; }}
    .ing-chip {{ display:inline-flex; align-items:center; gap:6px; background:#171a24; border:1px solid #2b2f3e; padding:4px 7px; border-radius:7px; }}
    .save-row {{ display:flex; flex-wrap:wrap; align-items:center; gap:14px; }}
    .done-chk {{ display:inline-flex; align-items:center; gap:6px; cursor:pointer; }}
    .prompt-wrap {{ margin-top:10px; border:1px solid var(--border); border-radius:8px; overflow:hidden; }}
    .prompt-bar {{ display:flex; justify-content:space-between; align-items:center; padding:8px 12px; background:#1f1b19; font-size:0.8rem; color:var(--gold); }}
    .prompt-txt {{ margin:0; padding:12px; white-space:pre-wrap; word-break:break-word; font-size:0.82rem; color:#e9eef7; background:#090b10; }}
    .lang-tag {{ font-weight:700; color:var(--gold); }}
    footer {{ text-align:center; padding:24px; color:var(--muted); font-size:0.84rem; border-top:1px solid var(--border); }}
    footer a {{ color:var(--gold); }}
  </style>
</head>
<body>
  <header>
    <div class="hdr-top">
      <div>
        <h1>{html.escape(meta['title_es'])}</h1>
        <div style="font-size:0.82rem;color:var(--muted)">{html.escape(meta['subtitle_es'])} &middot; <span id="progLbl">0 / {len(shots)} tomas completadas</span></div>
      </div>
      <div class="nav-bar">
        <a class="nav-pill" href="GUIA_PRODUCCION_FLOW_INDEX.html">Índice</a>
        <a class="nav-pill" href="02_QA_SHEETS/qa_keyframes_acto{act_num}.jpg" target="_blank">Hoja QA Acto {act_num}</a>
        {nav_links}
      </div>
    </div>
  </header>
  <main>
    <div class="mode-banner">
      <span><strong>Modo único Google Flow:</strong> <code>Ingredients to Video</code> (1 solo Keyframe 16:9 + retratos canónicos; sin Start-to-End).</span>
      <span><strong>Duración Acto {act_num}:</strong> {len(shots)} tomas ({act_dur_txt}) &middot; {act_total_s}s totales &middot; {len(shots)*120} cr.</span>
    </div>
    <section class="folder-grid">
      <div class="folder-box"><strong>Retratos Canónicos (1024x1024)</strong><div class="path-copy-row"><code>{html.escape(dir_chars)}</code><button class="mini-copy" data-copy="{html.escape(dir_chars)}">Copiar</button></div></div>
      <div class="folder-box"><strong>Keyframes 16:9 (1920x1080)</strong><div class="path-copy-row"><code>{html.escape(dir_kf)}</code><button class="mini-copy" data-copy="{html.escape(dir_kf)}">Copiar</button></div></div>
      <div class="folder-box"><strong>Salida Tomas Flow (1 toma)</strong><div class="path-copy-row"><code>{html.escape(dir_out)}</code><button class="mini-copy" data-copy="{html.escape(dir_out)}">Copiar</button></div></div>
      <div class="folder-box"><strong>Salida Clips 4K Master</strong><div class="path-copy-row"><code>{html.escape(dir_out_4k)}</code><button class="mini-copy" data-copy="{html.escape(dir_out_4k)}">Copiar</button></div></div>
    </section>
    <h2>1. Ingredientes Canónicos del Cómic Aprobado (9 Retratos 1024x1024)</h2>
    <section class="char-grid">{''.join(char_cards)}</section>
    <h2>2. Planos del Acto {act_num} ({len(shots)} Tomas &middot; 1 Toma por Prompt)</h2>
    <section>{''.join(shot_cards)}</section>
  </main>
  <footer>Navidad en el Yermo / Christmas in the Wasteland &middot; <a href="{PORTAL_URL}" target="_blank">{PORTAL_URL}</a> &middot; 100% Open Permissions</footer>
  <script>
    const key = "ney_flow_act{act_num}_v3";
    const saved = JSON.parse(localStorage.getItem(key) || "{{}}");
    function refresh() {{
      document.querySelectorAll(".chk-shot").forEach(b => {{
        if (b.dataset.disk !== "1" && saved[b.dataset.shot] !== undefined) b.checked = !!saved[b.dataset.shot];
      }});
      const cards = [...document.querySelectorAll(".shot-card")];
      let done = 0;
      cards.forEach(c => {{
        const anyChecked = [...c.querySelectorAll(".chk-shot")].some(b => b.checked);
        if (anyChecked) {{ done++; c.classList.add("is-done"); }}
        else c.classList.remove("is-done");
      }});
      document.getElementById("progLbl").textContent = done + " / " + cards.length + " tomas completadas";
    }}
    document.querySelectorAll(".chk-shot").forEach(b => b.addEventListener("change", () => {{ saved[b.dataset.shot] = b.checked; localStorage.setItem(key, JSON.stringify(saved)); refresh(); }}));
    document.querySelectorAll("button[data-copy]").forEach(btn => btn.addEventListener("click", async () => {{
      await navigator.clipboard.writeText(btn.dataset.copy);
      const old = btn.textContent; btn.textContent = "Copiado"; setTimeout(() => btn.textContent = old, 1200);
    }}));
    refresh();
  </script>
</body>
</html>"""


def _build_index_html(master: dict[str, Any]) -> str:
    cards: list[str] = []
    for act_num in (1, 2, 3, 4):
        meta = master["acts"][str(act_num)]
        act_shots = [s for s in master["shots"] if s["act_num"] == act_num]
        gp_cnt = sum(1 for s in act_shots if s.get("gameplay"))
        dur_txt = _dur_summary(act_shots)
        sec_tot = sum(int(s["duration_gen_sec"]) for s in act_shots)
        cards.append(f"""
        <a class="act-card" href="GUIA_PRODUCCION_FLOW_ACTO{act_num}.html">
          <div class="act-tag">ACTO {act_num}</div>
          <h3>{html.escape(meta['title_es'])}</h3>
          <p>{html.escape(meta['subtitle_es'])}</p>
          <div class="act-stats">{len(act_shots)} tomas ({dur_txt}) &middot; {sec_tot}s &middot; {gp_cnt} insertos 4K</div>
        </a>""")

    dur_global = _dur_summary(master["shots"])
    tot_sec = master["summary"].get("total_flow_sec", sum(int(s["duration_gen_sec"]) for s in master["shots"]))
    tot_cr = master["summary"].get("total_credits", len(master["shots"]) * 120)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Estudio de Producción 4K — Navidad en el Yermo</title>
  <style>
    body {{ margin:0; font-family:"Segoe UI",system-ui,sans-serif; background:#0d0e14; color:#f3eee6; display:flex; min-height:100vh; align-items:center; justify-content:center; padding:24px; }}
    .wrap {{ max-width:1100px; width:100%; }}
    h1 {{ color:#f0b94a; margin:0 0 8px; }}
    p.sub {{ color:#b8ab99; margin:0 0 14px; }}
    .rule-pill {{ background:#111726; border:1px solid #2b4466; border-radius:10px; padding:10px 14px; margin-bottom:20px; font-size:0.88rem; color:#dbeafe; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(400px,1fr)); gap:16px; }}
    .act-card {{ display:block; text-decoration:none; color:inherit; background:#171923; border:1px solid #352c26; border-radius:14px; padding:20px; transition:transform .15s, border-color .15s; }}
    .act-card:hover {{ transform:translateY(-2px); border-color:#f0b94a; }}
    .act-tag {{ display:inline-block; font-size:0.74rem; font-weight:700; color:#fff; background:#c83e37; padding:3px 9px; border-radius:6px; margin-bottom:8px; }}
    .act-card h3 {{ margin:0 0 6px; color:#f0b94a; font-size:1.05rem; }}
    .act-card p {{ margin:0 0 12px; color:#d2c8b8; font-size:0.88rem; }}
    .act-stats {{ font-size:0.8rem; color:#4fd1ff; }}
    .qa-bar {{ margin-top:22px; display:flex; flex-wrap:wrap; gap:10px; justify-content:center; }}
    .qa-link {{ color:#f0b94a; text-decoration:none; background:#171923; border:1px solid #352c26; border-radius:8px; padding:7px 12px; font-size:0.82rem; }}
    .qa-link:hover {{ border-color:#f0b94a; }}
    .foot {{ margin-top:24px; color:#b8ab99; font-size:0.84rem; text-align:center; }}
    .foot a {{ color:#f0b94a; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Navidad en el Yermo / Christmas in the Wasteland — Corto Animado 4K</h1>
    <p class="sub">{master['summary']['total_shots']} tomas cinematográficas &middot; {master['summary']['total_keyframes_16x9']} keyframes 16:9 desde viñetas aprobadas &middot; {master['summary']['canonical_ingredients']} retratos canónicos &middot; {tot_sec}s Flow &middot; {tot_cr} créditos est.</p>
    <div class="rule-pill"><strong>Modo único Google Flow (Veo 3.1):</strong> <code>Ingredients to Video</code> (1 solo Keyframe 16:9 + retratos canónicos; sin Start-to-End) &middot; <strong>1 toma por prompt</strong> &middot; <strong>Duraciones:</strong> {dur_global}</div>
    <div class="grid">{''.join(cards)}</div>
    <div class="qa-bar">
      <a class="qa-link" href="02_QA_SHEETS/qa_ingredients_canon.jpg" target="_blank">QA 9 Retratos Canónicos</a>
      <a class="qa-link" href="02_QA_SHEETS/qa_keyframes_acto1.jpg" target="_blank">QA Keyframes Acto 1</a>
      <a class="qa-link" href="02_QA_SHEETS/qa_keyframes_acto2.jpg" target="_blank">QA Keyframes Acto 2</a>
      <a class="qa-link" href="02_QA_SHEETS/qa_keyframes_acto3.jpg" target="_blank">QA Keyframes Acto 3</a>
      <a class="qa-link" href="02_QA_SHEETS/qa_keyframes_acto4.jpg" target="_blank">QA Keyframes Acto 4</a>
      <a class="qa-link" href="../comic_production/output_final/Navidad_en_el_Yermo_Comic_Completo_ES.html" target="_blank">Cómic Completo ES</a>
      <a class="qa-link" href="../comic_production/output_final/Christmas_in_the_Wasteland_Full_Comic_EN.html" target="_blank">Full Comic EN</a>
    </div>
    <div class="foot">Portal Central: <a href="{PORTAL_URL}" target="_blank">{PORTAL_URL}</a> &middot; Fallout 4 1.10.163 + Next-Gen &middot; 0 CC &middot; Open Permissions</div>
  </div>
</body>
</html>"""


def main() -> None:
    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    for act_num in (1, 2, 3, 4):
        out_p = CORTO_DIR / f"GUIA_PRODUCCION_FLOW_ACTO{act_num}.html"
        out_p.write_text(_build_act_html(act_num, master), encoding="utf-8")
        print(f"[HTML OK] {out_p.name}")
    idx_p = CORTO_DIR / "GUIA_PRODUCCION_FLOW_INDEX.html"
    idx_p.write_text(_build_index_html(master), encoding="utf-8")
    print(f"[HTML INDEX OK] {idx_p.name}")


if __name__ == "__main__":
    main()
