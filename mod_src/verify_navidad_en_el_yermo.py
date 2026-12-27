# -*- coding: utf-8 -*-
"""
verify_navidad_en_el_yermo.py — Verificador QA binario independiente para
build_out/NavidadEnElYermo.esp y build_out/NavidadEnElYermo - Main.ba2.
"""

from __future__ import annotations

import argparse
import os
import struct
import subprocess
import sys
import tempfile
import zlib

sys.stdout.reconfigure(encoding="utf-8")

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

import ney_data_en
import ney_data_es
DATA_ES = ney_data_es

ESP_PATH = os.path.join(THIS_DIR, "build_out", DATA_ES.MOD_NAME)
BA2_PATH = os.path.join(THIS_DIR, "build_out", "NavidadEnElYermo - Main.ba2")
BA2_TEX_PATH = os.path.join(THIS_DIR, "build_out", "NavidadEnElYermo - Textures.ba2")
ARCHIVE2_BIN = r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Tools\Archive2\Archive2.exe"

VANILLA_OVERRIDES = {
    ("WRLD", 0x0000003C),
    ("CELL", 0x00018AA2),
    ("WRLD", 0x00000F94),
    ("CELL", 0x00000FEF),
}

TEXT_SUBRECORDS_BY_RT: dict[str, set[str]] = {
    "WRLD": {"FULL"},
    "CELL": {"FULL"},
    "FACT": {"FULL"},
    "NPC_": {"FULL", "SHRT"},
    "MISC": {"FULL"},
    "BOOK": {"FULL", "DESC"},
    "MGEF": {"FULL", "DNAM"},
    "SPEL": {"FULL", "DESC"},
    "ALCH": {"FULL", "DESC"},
    "ACTI": {"FULL", "ATTX", "ONAM", "RNAM"},
    "CONT": {"FULL", "ONAM"},
    "MSWP": {"BNAM", "SNAM"},
    "ARMO": {"FULL", "DESC"},
    "COBJ": {"DESC"},
    "SNDR": {"ANAM"},
    "MESG": {"FULL", "DESC", "ITXT"},
    "QUST": {"FULL", "CNAM", "NNAM"},
    "INFO": {"NAM1", "RNAM"},
    "REFR": {"FULL"},
}


def iter_subrecords(body: bytes):
    i = 0
    n = len(body)
    while i + 6 <= n:
        st = body[i : i + 4].decode("ascii", "ignore")
        sl = struct.unpack_from("<H", body, i + 4)[0]
        i += 6
        if st == "XXXX" and sl == 4:
            real_len = struct.unpack_from("<I", body, i)[0]
            i += 4
            st = body[i : i + 4].decode("ascii", "ignore")
            i += 6
            sl = real_len
        yield st, body[i : i + sl]
        i += sl


def parse_esp(path: str):
    with open(path, "rb") as f:
        buf = f.read()
    assert buf[:4] == b"TES4", "Falta cabecera TES4"
    tes4_sz, tes4_fl = struct.unpack_from("<II", buf, 4)
    assert (tes4_fl & 0x00000080) == 0, f"TES4 no debe ser Localized: flags=0x{tes4_fl:08X}"

    tes4_subs = list(iter_subrecords(buf[24 : 24 + tes4_sz]))
    hedr = next((sd for st, sd in tes4_subs if st == "HEDR"), None)
    assert hedr is not None and len(hedr) == 12
    ver, num_recs, next_oid = struct.unpack("<fII", hedr)
    assert abs(ver - 1.0) < 1e-4, f"HEDR version debe ser 1.0, encontrado {ver}"

    masters = [sd.rstrip(b"\x00").decode("utf-8") for st, sd in tes4_subs if st == "MAST"]
    assert masters == ["Fallout4.esm"], f"Masters inválidos: {masters}"

    records: list[tuple[str, int, int, bytes, list[tuple[int, int]]]] = []
    seen: dict[int, str] = {}

    def walk(s: int, e: int, parents: list[tuple[int, int]]):
        pos = s
        while pos < e:
            rt = buf[pos : pos + 4].decode("ascii", "ignore")
            sz = struct.unpack_from("<I", buf, pos + 4)[0]
            if rt == "GRUP":
                lbl = struct.unpack_from("<I", buf, pos + 8)[0]
                gtype = struct.unpack_from("<I", buf, pos + 12)[0]
                walk(pos + 24, pos + sz, parents + [(gtype, lbl)])
                pos += sz
            else:
                fl = struct.unpack_from("<I", buf, pos + 8)[0]
                fid = struct.unpack_from("<I", buf, pos + 12)[0]
                assert fid not in seen, f"FormID duplicado 0x{fid:08X}: {seen[fid]} vs {rt}"
                seen[fid] = rt
                raw = buf[pos + 24 : pos + 24 + sz]
                if fl & 0x00040000:
                    raw = zlib.decompress(raw[4:])
                records.append((rt, fid, fl, raw, parents))
                pos += 24 + sz

    walk(24 + tes4_sz, len(buf), [])
    return num_recs, records


def main() -> None:
    global DATA_ES, ESP_PATH, BA2_PATH, BA2_TEX_PATH
    parser = argparse.ArgumentParser(description="Verifica binario ESP/BA2 de Navidad en el Yermo")
    parser.add_argument("--lang", choices=["es", "en"], default="es", help="Edición a verificar (es | en)")
    args = parser.parse_args()
    lang = args.lang

    DATA_ES = ney_data_en if lang == "en" else ney_data_es
    out_folder = "build_out_en" if lang == "en" else "build_out"
    ESP_PATH = os.path.join(THIS_DIR, out_folder, DATA_ES.MOD_NAME)
    BA2_PATH = os.path.join(THIS_DIR, out_folder, "NavidadEnElYermo - Main.ba2")
    BA2_TEX_PATH = os.path.join(THIS_DIR, out_folder, "NavidadEnElYermo - Textures.ba2")

    assert os.path.exists(ESP_PATH), f"No existe {ESP_PATH}"
    assert os.path.exists(BA2_PATH), f"No existe {BA2_PATH}"

    num_recs, records = parse_esp(ESP_PATH)
    by_fid = {fid: (rt, fl, raw, parents) for rt, fid, fl, raw, parents in records}

    # 1. Todos los registros nuevos >= 0x01000800 y 0 lstrings crudos
    lstring_errs = []
    for rt, fid, _fl, raw, _parents in records:
        if (rt, fid) not in VANILLA_OVERRIDES:
            assert (fid & 0x00FFFFFF) >= 0x800, f"FormID propio < 0x800: {rt} 0x{fid:08X}"
        txt_tags = TEXT_SUBRECORDS_BY_RT.get(rt, set())
        for st, sd in iter_subrecords(raw):
            if st in txt_tags:
                if len(sd) == 0 or sd[-1] != 0:
                    lstring_errs.append((rt, hex(fid), st, sd[:12].hex()))
                elif any(b < 0x20 and b not in (9, 10, 13) for b in sd[:-1]):
                    lstring_errs.append((rt, hex(fid), st, sd[:12].hex()))
    assert not lstring_errs, f"Detectados lstrings crudos: {lstring_errs[:5]}"

    # 1b. CELL y WRLD deben ir antes de QUST en el ESP, y RadioSantaQuest antes de NEY_MainQuest
    first_cell = next(i for i, (rt, *_r) in enumerate(records) if rt == "CELL")
    first_wrld = next(i for i, (rt, *_r) in enumerate(records) if rt == "WRLD")
    first_qust = next(i for i, (rt, *_r) in enumerate(records) if rt == "QUST")
    assert first_cell < first_qust, f"GRUP CELL ({first_cell}) debe preceder a GRUP QUST ({first_qust})"
    assert first_wrld < first_qust, f"GRUP WRLD ({first_wrld}) debe preceder a GRUP QUST ({first_qust})"
    idx_rsanta = next(i for i, (rt, fid, *_r) in enumerate(records) if fid == 0x0100086A)
    idx_mainq = next(i for i, (rt, fid, *_r) in enumerate(records) if fid == 0x01000860)
    assert idx_rsanta < idx_mainq, "NEY_RadioSantaQuest debe preceder a NEY_MainQuest en GRUP QUST"

    # 1d. Verificar celda interior NEY_ClaraRefugeInt (0x01000880), NAVM (0x01000CFE), puertas XTEL cruzadas y Clara dentro
    assert 0x01000880 in by_fid and by_fid[0x01000880][0] == "CELL", "Falta CELL NEY_ClaraRefugeInt (0x01000880)"
    c_int_subs = list(iter_subrecords(by_fid[0x01000880][2]))
    c_int_tags = {st for st, _sd in c_int_subs}
    assert not (c_int_tags & {"PCMB", "XCRI", "XLCN"}), f"CELL interior no debe conservar PCMB/XCRI/XLCN: {c_int_tags & {'PCMB', 'XCRI', 'XLCN'}}"
    c_data = next(sd for st, sd in c_int_subs if st == "DATA")
    assert (struct.unpack("<H", c_data[:2])[0] & 1) == 1, "NEY_ClaraRefugeInt debe tener flag Interior (DATA & 1)"
    assert 0x01000CFE in by_fid and by_fid[0x01000CFE][0] == "NAVM", "Falta NAVM NEY_ClaraRefugeInt (0x01000CFE)"
    nvnm = next(sd for st, sd in iter_subrecords(by_fid[0x01000CFE][2]) if st == "NVNM")
    assert struct.unpack_from("<I", nvnm, 12)[0] == 0x01000880, "NVNM[12:16] debe apuntar a 0x01000880"
    assert (
        b"\x0d\x0b\x00\x01" not in nvnm
        and b"\x01\x37\x0a\x00" not in nvnm
        and b"\x76\x21\x00\x00" not in nvnm
    ), "NAVM interior no debe contener enlaces de puerta para que Clara no pueda salir"
    for door_fid, partner_fid in ((0x01000B0C, 0x01000B0D), (0x01000B0D, 0x01000B0C)):
        assert door_fid in by_fid and by_fid[door_fid][0] == "REFR", f"Falta puerta 0x{door_fid:08X}"
        xtel = next((sd for st, sd in iter_subrecords(by_fid[door_fid][2]) if st == "XTEL"), None)
        assert xtel is not None and len(xtel) == 36, f"XTEL invalido en puerta 0x{door_fid:08X}"
        assert struct.unpack_from("<I", xtel, 0)[0] == partner_fid, f"Puerta 0x{door_fid:08X} XTEL != 0x{partner_fid:08X}"
    assert (6, 0x01000880) in by_fid[DATA_ES.FID_REF_CLARA if hasattr(DATA_ES, "FID_REF_CLARA") else 0x01000B10][3], "ClaraRef debe residir en 0x01000880"

    # 1c. Verificar que todos los MESG de notificacion (DNAM=0) tienen TNAM > 0 y no existe DNAM=2
    for rt, fid, _fl, raw, _parents in records:
        if rt == "MESG":
            msubs = list(iter_subrecords(raw))
            dnam = next((struct.unpack("<I", sd)[0] for st, sd in msubs if st == "DNAM"), None)
            tnam = next((struct.unpack("<I", sd)[0] for st, sd in msubs if st == "TNAM"), None)
            assert dnam in (0, 1), f"MESG 0x{fid:08X} tiene DNAM={dnam} invalido (debe ser 0 o 1)"
            if dnam == 0:
                assert tnam is not None and tnam > 0, f"MESG 0x{fid:08X} con DNAM=0 requiere TNAM > 0"

    # 2. Verificar 6 NPCs únicos, Santa Essential + BigBeard21 + HairColor07White + 0 armas
    for npc_fid in (
        DATA_ES.FID_NPC_CLARA,
        DATA_ES.FID_NPC_SANTA,
        DATA_ES.FID_NPC_TOMAS,
        DATA_ES.FID_NPC_MATEO,
        DATA_ES.FID_NPC_CALEB,
        DATA_ES.FID_NPC_MARTA,
        0x0100082A,
        0x0100082B,
        0x0100082C,
    ):
        assert npc_fid in by_fid and by_fid[npc_fid][0] == "NPC_", f"Falta NPC 0x{npc_fid:08X}"
        subs = list(iter_subrecords(by_fid[npc_fid][2]))
        coct = next((struct.unpack("<I", sd)[0] for st, sd in subs if st == "COCT"), None)
        assert coct == 0, f"NPC 0x{npc_fid:08X} debe tener 0 armas/inventario inicial (COCT={coct})"
        pkids = [struct.unpack("<I", sd)[0] for st, sd in subs if st == "PKID"]
        assert 0x00089605 in pkids, f"NPC 0x{npc_fid:08X} debe incluir PKID DefaultSandboxCurrentLocation (0x00089605)"
        if npc_fid == DATA_ES.FID_NPC_SANTA:
            acbs_fl = next(struct.unpack("<I", sd[:4])[0] for st, sd in subs if st == "ACBS")
            assert (acbs_fl & 0x22) == 0x22, f"Santa debe ser Unique+Essential: ACBS=0x{acbs_fl:08X}"
            pnams = [struct.unpack("<I", sd)[0] for st, sd in subs if st == "PNAM" and len(sd) == 4]
            assert 0x00135A99 not in pnams and 0x000E12A4 not in pnams, "Santa no debe llevar barbas cortas vanilla encima de SantaBeard:0"
            mwgt = next((struct.unpack("<3f", sd) for st, sd in subs if st == "MWGT"), None)
            assert mwgt is not None and abs(mwgt[2] - 0.78) < 0.01, f"MWGT de Santa debe ser (0.0, 0.0, 0.78), recibido {mwgt}"
            hclf = next((struct.unpack("<I", sd)[0] for st, sd in subs if st == "HCLF"), None)
            assert hclf == 0x0019EE5A, f"Color pelo Santa incorrecto: {hclf}"

    # 3. Verificar QUST 0x01000860, stages, objetivos, aliases, VMAD (DmndChristmasEnableMarker) y TIQS End-Only
    assert DATA_ES.FID_QUST_MAIN in by_fid and by_fid[DATA_ES.FID_QUST_MAIN][0] == "QUST"
    q_subs = list(iter_subrecords(by_fid[DATA_ES.FID_QUST_MAIN][2]))
    indxs = [struct.unpack("<H", sd[:2])[0] for st, sd in q_subs if st == "INDX"]
    expected_stages = [s[0] for s in DATA_ES.QUEST_STAGES_ES]
    assert indxs == expected_stages, f"Stages QUST no coinciden: {indxs} vs {expected_stages}"
    qobjs = [struct.unpack("<H", sd)[0] for st, sd in q_subs if st == "QOBJ"]
    expected_objs = [o[0] for o in DATA_ES.QUEST_OBJECTIVES_ES]
    assert qobjs == expected_objs, f"Objetivos QUST no coinciden: {qobjs} vs {expected_objs}"
    # Verificar asignacion QSTA de Objetivos 250 (ALIAS_CLARA) y 280 (sin marcador QSTA)
    obj_qsta: dict[int, int | None] = {}
    cur_obj: int | None = None
    for st, sd in q_subs:
        if st == "QOBJ":
            cur_obj = struct.unpack("<H", sd)[0]
            obj_qsta[cur_obj] = None
        elif st == "QSTA" and cur_obj is not None:
            obj_qsta[cur_obj] = struct.unpack_from("<I", sd, 0)[0]
        elif st == "ALST":
            cur_obj = None
    assert obj_qsta.get(250) == DATA_ES.ALIAS_CLARA, f"Obj 250 debe apuntar a ALIAS_CLARA (0), encontrado {obj_qsta.get(250)}"
    assert obj_qsta.get(280) is None, f"Obj 280 no debe tener QSTA (no apuntar al interruptor DC), encontrado {obj_qsta.get(280)}"
    vmad_q = next(sd for st, sd in q_subs if st == "VMAD")
    assert b"\x8c\x40\x04\x00" in vmad_q, "DmndChristmasEnableMarker (0x0004408C) no enlazado en VMAD de QUST"

    tiqs_cnt = 0
    valid_ctda_ops = {0x00, 0x20, 0x40, 0x60, 0x80, 0xA0}
    scen_phases_by_fid: dict[int, list[str]] = {}
    for rt, fid, _fl, raw, _p in records:
        if rt == "SCEN":
            phs = []
            in_phase = False
            for st, sd in iter_subrecords(raw):
                if st == "HNAM":
                    in_phase = not in_phase
                elif st == "NAM0" and in_phase and len(sd) > 1:
                    phs.append(sd.rstrip(b"\x00").decode("utf-8"))
            scen_phases_by_fid[fid] = phs
    for rt, fid, _fl, raw, _p in records:
        for st, sd in iter_subrecords(raw):
            if st == "CTDA":
                op_b = sd[0]
                assert op_b in valid_ctda_ops and (op_b & 0xE0) in valid_ctda_ops, (
                    f"CTDA operador invalido 0x{op_b:02X} en {rt} 0x{fid:08X}"
                )
        if rt == "INFO":
            isubs = list(iter_subrecords(raw))
            tsce = None
            intv = 0
            nam0 = ""
            for st, sd in isubs:
                if st == "TIQS":
                    tiqs_cnt += 1
                    phase_val, stg_val = struct.unpack("<HH", sd)
                    assert phase_val == 0xFFFF, f"TIQS en INFO 0x{fid:08X} no es End-Only (0xFFFF): 0x{phase_val:04X}"
                elif st == "TSCE":
                    tsce = struct.unpack("<I", sd)[0]
                elif st == "INTV":
                    intv = struct.unpack("<I", sd)[0]
                elif st == "NAM0":
                    nam0 = sd.rstrip(b"\x00").decode("utf-8")
            if tsce is not None:
                assert tsce in scen_phases_by_fid, f"INFO 0x{fid:08X} apunta a SCEN inexistente 0x{tsce:08X}"
                phs = scen_phases_by_fid[tsce]
                assert nam0 in phs, f"INFO 0x{fid:08X} NAM0={nam0!r} no existe en SCEN 0x{tsce:08X}: {phs}"
                exp_idx = phs.index(nam0)
                assert intv == exp_idx, f"INFO 0x{fid:08X} INTV={intv} != indice 0-based {exp_idx} para {nam0!r}"
    assert tiqs_cnt > 0, "No se encontraron TIQS de transición"

    # 3b. LINTER EPISTÉMICO EDG (Ley 5): 10 GLOBs, 14 SCEN aislados, PH_EXIT, 0 fall-through,
    #     partición completa [0, ∞) en GREE, compuertas CTDA y 0 spoilers en Beat 0
    for gfid in range(0x01000890, 0x0100089A):
        assert gfid in by_fid and by_fid[gfid][0] == "GLOB", f"Falta GLOB epistémico 0x{gfid:08X}"

    dialogue_scen_fids = [s["scen_fid"] for s in DATA_ES.SCENE_DEFINITIONS]
    assert len(dialogue_scen_fids) == 14, f"Se esperaban 14 SCEN aislados EDG, encontrados {len(dialogue_scen_fids)}"
    for sfid in dialogue_scen_fids:
        assert sfid in by_fid and by_fid[sfid][0] == "SCEN", f"Falta SCEN 0x{sfid:08X}"
        phs = scen_phases_by_fid[sfid]
        assert phs and phs[-1] == "PH_EXIT", f"SCEN 0x{sfid:08X} debe terminar en PH_EXIT: {phs}"
        exit_idx = len(phs) - 1
        # Verificar ninguna acción ANAM=3 habita en PH_EXIT
        ssubs = list(iter_subrecords(by_fid[sfid][2]))
        in_act = False
        for idx_s, (st, sd) in enumerate(ssubs):
            if st == "ANAM" and len(sd) == 2 and struct.unpack("<H", sd)[0] == 3:
                in_act = True
            elif st == "ANAM" and len(sd) == 0:
                in_act = False
            elif in_act and st == "SNAM" and len(sd) == 4:
                act_ph = struct.unpack("<I", sd)[0]
                assert act_ph != exit_idx, f"SCEN 0x{sfid:08X} tiene acción dentro de PH_EXIT ({exit_idx})"

    def get_info_ctdas(info_fid: int) -> list[bytes]:
        assert info_fid in by_fid and by_fid[info_fid][0] == "INFO", f"Falta INFO 0x{info_fid:08X}"
        return [sd for st, sd in iter_subrecords(by_fid[info_fid][2]) if st == "CTDA"]

    # Verificar simetría CTDA p_info == n_info y prohibición total de fall-through (todo n_info tiene TSCE -> scen_fid)
    for sdef in DATA_ES.SCENE_DEFINITIONS:
        sfid = sdef["scen_fid"]
        phs = scen_phases_by_fid[sfid]
        for act in sdef["actions"]:
            for slot in act["options"]:
                for var in slot["variants"]:
                    p_ctdas = get_info_ctdas(var["p_info"])
                    n_ctdas = get_info_ctdas(var["n_info"])
                    assert p_ctdas == n_ctdas, (
                        f"Asimetría CTDA entre p_info 0x{var['p_info']:08X} y n_info 0x{var['n_info']:08X}"
                    )
                    n_subs = list(iter_subrecords(by_fid[var["n_info"]][2]))
                    n_tsce = next((struct.unpack("<I", sd)[0] for st, sd in n_subs if st == "TSCE"), None)
                    n_nam0 = next((sd.rstrip(b"\x00").decode("utf-8") for st, sd in n_subs if st == "NAM0"), "")
                    assert n_tsce == sfid and n_nam0 in phs, (
                        f"Riesgo de Phase Fall-Through en n_info 0x{var['n_info']:08X}: TSCE={n_tsce}, NAM0={n_nam0!r}"
                    )

    # Verificar compuertas CTDA clave en el binario del ESP
    def has_ctda_fn(ctdas: list[bytes], fn_code: int, param1: int | None = None, op_b: int | None = None, val: float | None = None) -> bool:
        for sd in ctdas:
            op, _, v, fn, _, p1, _p2, _ro, _ref, _unk = struct.unpack("<B3sfH2sIIIIi", sd)
            if fn == fn_code:
                if param1 is not None and p1 != param1:
                    continue
                if op_b is not None and op != op_b:
                    continue
                if val is not None and abs(v - val) > 1e-4:
                    continue
                return True
        return False

    by_sc_fid = {s["scen_fid"]: s for s in DATA_ES.SCENE_DEFINITIONS}
    # Clara_Prep -> GlobClaraRadioRepaired (0x0890) y GlobClaraTreeLit (0x0891)
    clara_prep_ctdas = [c for a in by_sc_fid[DATA_ES.FID_SCEN_CLARA_PREP]["actions"] for sl in a["options"] for v in sl["variants"] for c in get_info_ctdas(v["p_info"])]
    assert has_ctda_fn(clara_prep_ctdas, 0x004A, DATA_ES.FID_GLOB_CLARA_RADIO_REPAIRED), "Falta CTDA GlobClaraRadioRepaired en Clara_Prep"
    assert has_ctda_fn(clara_prep_ctdas, 0x004A, DATA_ES.FID_GLOB_CLARA_TREE_LIT), "Falta CTDA GlobClaraTreeLit en Clara_Prep"
    # Santa_Chispas -> Chispa1, Chispa2 y bloqueo ChispasDone >= 2 en TIQS=180
    santa_ch_vars = [v for a in by_sc_fid[DATA_ES.FID_SCEN_SANTA_CHISPAS]["actions"] for sl in a["options"] for v in sl["variants"]]
    santa_ch_ctdas = [c for v in santa_ch_vars for c in get_info_ctdas(v["p_info"])]
    assert has_ctda_fn(santa_ch_ctdas, 0x004A, DATA_ES.FID_GLOB_CHISPA1_STATE), "Falta CTDA GlobChispa1State en Santa_Chispas"
    assert has_ctda_fn(santa_ch_ctdas, 0x004A, DATA_ES.FID_GLOB_CHISPA2_STATE), "Falta CTDA GlobChispa2State en Santa_Chispas"
    var_180 = next((v for v in santa_ch_vars if v.get("tiqs_stage") == 180), None)
    assert var_180 is not None and has_ctda_fn(get_info_ctdas(var_180["p_info"]), 0x004A, DATA_ES.FID_GLOB_CHISPAS_DONE, 0x60, 2.0), (
        "La 3.ª Chispa (TIQS=180) debe exigir CTDA GlobChispasDone >= 2"
    )
    # Mateo_Entrega -> entrega mecanismo GetItemCount (0x01000833) >= 1
    mateo_160 = next((v for a in by_sc_fid[DATA_ES.FID_SCEN_MATEO_ENTREGA]["actions"] for sl in a["options"] for v in sl["variants"] if v.get("tiqs_stage") == 160), None)
    assert mateo_160 is not None and has_ctda_fn(get_info_ctdas(mateo_160["p_info"]), 0x002F, DATA_ES.FID_MISC_MECANISMO, 0x60, 1.0), (
        "Entrega de mecanismo en Mateo debe exigir CTDA GetItemCount(Mecanismo) >= 1"
    )
    # Caleb_Tregua -> entrega provisiones GetItemCount (0x01000835) >= 1
    caleb_prov = next((v for a in by_sc_fid[DATA_ES.FID_SCEN_CALEB_TREGUA]["actions"] for sl in a["options"] for v in sl["variants"] if v.get("conds") and any(c[0] == "item" for c in v["conds"])), None)
    assert caleb_prov is not None and has_ctda_fn(get_info_ctdas(caleb_prov["p_info"]), 0x002F, DATA_ES.FID_MISC_PROVISIONES, 0x60, 1.0), (
        "Entrega de provisiones en Caleb debe exigir CTDA GetItemCount(Provisiones) >= 1"
    )
    # Marta_Tregua -> mención a fiebre exige GlobCalebHeard >= 1
    marta_ctdas = [c for a in by_sc_fid[DATA_ES.FID_SCEN_MARTA_TREGUA]["actions"] for sl in a["options"] for v in sl["variants"] for c in get_info_ctdas(v["p_info"])]
    assert has_ctda_fn(marta_ctdas, 0x004A, DATA_ES.FID_GLOB_CALEB_HEARD, 0x60, 1.0), (
        "Mención a fiebre en Marta debe exigir CTDA GlobCalebHeard >= 1"
    )
    # Santa_Tregua -> reportar tregua (TIQS=220) exige GetStage >= 210
    santa_220 = next((v for a in by_sc_fid[DATA_ES.FID_SCEN_SANTA_TREGUA]["actions"] for sl in a["options"] for v in sl["variants"] if v.get("tiqs_stage") == 220), None)
    assert santa_220 is not None and has_ctda_fn(get_info_ctdas(santa_220["p_info"]), 0x003A, DATA_ES.FID_QUST_MAIN, 0x60, 210.0), (
        "Cierre de tregua en Santa_Tregua (TIQS=220) debe exigir GetStage >= 210"
    )

    # Anti-spoilers en Beat 0 (Ley 2)
    if lang == "en":
        beat0_forbidden = {
            DATA_ES.FID_SCEN_CLARA_INTRO: ("nicholas", "santa", "bulb"),
            DATA_ES.FID_SCEN_CLARA_RESPUESTA: ("nicholas",),
            DATA_ES.FID_SCEN_SANTA_INTRO: ("nicholas", "the list", "thomas", "matthew"),
            DATA_ES.FID_SCEN_MATEO_INTRO: ("music box", "mechanism", "spring", "stars"),
            DATA_ES.FID_SCEN_CALEB_TREGUA: ("fever",),
        }
    else:
        beat0_forbidden = {
            DATA_ES.FID_SCEN_CLARA_INTRO: ("nicolás", "santa", "bombilla"),
            DATA_ES.FID_SCEN_CLARA_RESPUESTA: ("nicolás",),
            DATA_ES.FID_SCEN_SANTA_INTRO: ("nicolás", "la lista", "tomás", "mateo"),
            DATA_ES.FID_SCEN_MATEO_INTRO: ("caja de música", "mecanismo", "resorte", "estrellas"),
            DATA_ES.FID_SCEN_CALEB_TREGUA: ("fiebre",),
        }
    for sfid, banned in beat0_forbidden.items():
        b0_act = next(a for a in by_sc_fid[sfid]["actions"] if a["phase_idx"] == 0)
        for sl in b0_act["options"]:
            for v in sl["variants"]:
                txt_l = f"{v['p_sub']} {v['rnam']}".lower()
                for bw in banned:
                    assert bw not in txt_l, f"Spoiler epistémico '{bw}' en Beat 0 de SCEN 0x{sfid:08X}: {txt_l}"

    # Partición completa [0, 350] de GREETING_INFOS en el ESP binario para los 6 NPCs
    gree_records = [
        (fid, raw) for rt, fid, _fl, raw, parents in records
        if rt == "INFO" and (7, DATA_ES.FID_DIAL_GREE) in parents
    ]
    def eval_gree_match(raw: bytes, npc_fid: int, stg: float, gvals: dict[int, float]) -> bool:
        for st, sd in iter_subrecords(raw):
            if st != "CTDA":
                continue
            op, _, v, fn, _, p1, _p2, _ro, _ref, _unk = struct.unpack("<B3sfH2sIIIIi", sd)
            if fn == 0x0048:  # GetIsID
                lhs = 1.0 if p1 == npc_fid else 0.0
            elif fn == 0x003A:  # GetStage
                lhs = stg
            elif fn == 0x004A:  # GetGlobalValue
                lhs = gvals.get(p1, 0.0)
            else:
                return False
            if op == 0x00 and not (lhs == v): return False
            if op == 0x20 and not (lhs != v): return False
            if op == 0x40 and not (lhs > v): return False
            if op == 0x60 and not (lhs >= v): return False
            if op == 0x80 and not (lhs < v): return False
            if op == 0xA0 and not (lhs <= v): return False
        return True

    all_npcs = (
        DATA_ES.FID_NPC_CLARA, DATA_ES.FID_NPC_SANTA, DATA_ES.FID_NPC_TOMAS,
        DATA_ES.FID_NPC_MATEO, DATA_ES.FID_NPC_CALEB, DATA_ES.FID_NPC_MARTA,
    )
    for npc_fid in all_npcs:
        for stg in range(0, 351):
            if npc_fid in (DATA_ES.FID_NPC_TOMAS, DATA_ES.FID_NPC_MATEO):
                combos = [
                    {DATA_ES.FID_GLOB_CHISPA1_STATE: float(c1), DATA_ES.FID_GLOB_CHISPA2_STATE: float(c2)}
                    for c1 in (0, 1, 2, 3, 4) for c2 in (0, 1, 2, 3, 4)
                ]
            elif npc_fid == DATA_ES.FID_NPC_CALEB:
                combos = [{DATA_ES.FID_GLOB_PROVISIONS_GIVEN: float(pg)} for pg in (0, 1)]
            else:
                combos = [{}]
            for gvals in combos:
                hits = [gf for gf, graw in gree_records if eval_gree_match(graw, npc_fid, float(stg), gvals)]
                assert len(hits) == 1, (
                    f"Solape o hueco GREE (esperado 1 match exacto, obtenidos {len(hits)}: {[hex(x) for x in hits]}) "
                    f"para NPC 0x{npc_fid:08X} stage={stg} globs={gvals}"
                )

    # Verificar no-reentrada de GREE tras completar cada escena (tiqs_stage)
    gree_tsce_by_fid = {
        gf: next((struct.unpack("<I", sd)[0] for st, sd in iter_subrecords(graw) if st == "TSCE"), None)
        for gf, graw in gree_records
    }
    non_reentry_checks = [
        (DATA_ES.FID_NPC_CLARA, DATA_ES.FID_SCEN_CLARA_INTRO, 10.0),
        (DATA_ES.FID_NPC_CLARA, DATA_ES.FID_SCEN_CLARA_RESPUESTA, 50.0),
        (DATA_ES.FID_NPC_CLARA, DATA_ES.FID_SCEN_CLARA_AVISODC, 235.0),
        (DATA_ES.FID_NPC_CLARA, DATA_ES.FID_SCEN_CLARA_FINDC, 250.0),
        (DATA_ES.FID_NPC_SANTA, DATA_ES.FID_SCEN_SANTA_INTRO, 80.0),
        (DATA_ES.FID_NPC_SANTA, DATA_ES.FID_SCEN_SANTA_CHISPAS, 180.0),
        (DATA_ES.FID_NPC_SANTA, DATA_ES.FID_SCEN_SANTA_TREGUA, 220.0),
        (DATA_ES.FID_NPC_SANTA, DATA_ES.FID_SCEN_SANTA_FINDC, 260.0),
    ]
    for npc_fid, sc_fid, exit_stg in non_reentry_checks:
        sc_grees = [
            (gf, graw) for gf, graw in gree_records
            if gree_tsce_by_fid.get(gf) == sc_fid
        ]
        assert sc_grees, f"Falta GREE que dispare SCEN 0x{sc_fid:08X}"
        for gf, graw in sc_grees:
            assert not eval_gree_match(graw, npc_fid, exit_stg, {}), (
                f"Reentrada ilegal en GREE 0x{gf:08X} -> SCEN 0x{sc_fid:08X} para stage={exit_stg}"
            )

    # Verificar que Clara en stage=250 dispara aviso hacia Nicolás y en stage=260 dispara celebración final
    clara_hits_250 = [(gf, graw) for gf, graw in gree_records if eval_gree_match(graw, DATA_ES.FID_NPC_CLARA, 250.0, {})]
    assert len(clara_hits_250) == 1
    clara_txt_250 = next(sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(clara_hits_250[0][1]) if st == "NAM1")
    exp_250_sub = "last package" if lang == "en" else "último paquete"
    assert exp_250_sub in clara_txt_250 and gree_tsce_by_fid.get(clara_hits_250[0][0]) is None, (
        f"Clara stage=250 debe avisar hacia Nicolás sin lanzar escena: {clara_txt_250!r}"
    )
    clara_hits_260 = [(gf, graw) for gf, graw in gree_records if eval_gree_match(graw, DATA_ES.FID_NPC_CLARA, 260.0, {})]
    assert len(clara_hits_260) == 1
    clara_txt_260 = next(sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(clara_hits_260[0][1]) if st == "NAM1")
    exp_260_sub = "garlands around the square" if lang == "en" else "guirnaldas de la plaza"
    assert exp_260_sub in clara_txt_260 and gree_tsce_by_fid.get(clara_hits_260[0][0]) is None, (
        f"Clara stage=260 debe mostrar celebración final: {clara_txt_260!r}"
    )

    # Verificar techo CTDA GetStage en todas las opciones no-salida de escenas de Clara
    clara_stage_ceilings = [
        (DATA_ES.FID_SCEN_CLARA_INTRO, [(0x80, 10.0)]),
        (DATA_ES.FID_SCEN_CLARA_PREP, [(0x80, 30.0)]),
        (DATA_ES.FID_SCEN_CLARA_RESPUESTA, [(0x60, 40.0), (0x80, 50.0)]),
    ]
    for sfid, reqs in clara_stage_ceilings:
        sdef = by_sc_fid[sfid]
        phs = sdef["phases"]
        exit_idx = phs.index("PH_EXIT")
        for act in sdef["actions"]:
            for sl in act["options"]:
                for var in sl["variants"]:
                    is_pure_exit = var.get("loop_phase", (0, ""))[0] == exit_idx and "tiqs_stage" not in var
                    if is_pure_exit:
                        continue
                    v_ctdas = get_info_ctdas(var["p_info"])
                    for op_b, stg_val in reqs:
                        assert has_ctda_fn(v_ctdas, 0x003A, DATA_ES.FID_QUST_MAIN, op_b, stg_val), (
                            f"Falta techo CTDA GetStage(op=0x{op_b:02X}, {stg_val}) en p_info 0x{var['p_info']:08X} de {sdef['edid']}"
                        )

    # 4. Verificar frecuencias de radio 104.7 y 106.3 en XRDO con flags=1 (alcance Commonwealth) y rmax > 1e9
    for ref_fid, exp_freq in ((0x01000B06, 104.7), (0x01000B07, 106.3)):
        assert ref_fid in by_fid and by_fid[ref_fid][0] == "REFR"
        xrdo = next((sd for st, sd in iter_subrecords(by_fid[ref_fid][2]) if st == "XRDO"), None)
        assert xrdo is not None and len(xrdo) == 16
        freq_val, _rmin, rmax, rflags = struct.unpack("<fffI", xrdo)
        assert abs(freq_val - exp_freq) < 0.05, f"Frecuencia XRDO en 0x{ref_fid:08X}: {freq_val} != {exp_freq}"
        assert rflags == 1, f"XRDO flags en 0x{ref_fid:08X} debe ser 1 (toda la Commonwealth), encontrado {rflags}"
        assert rmax > 1e9, f"XRDO rmax en 0x{ref_fid:08X} debe ser > 1e9 (99999997952.0), encontrado {rmax}"

    # 4b. Verificar MSWP (0x01000818), ARMA/ARMO traje (0x01000819/1A), ARMA/ARMO gorro (0x0100081B/1C) y NEY_OTFT_Santa (0x01000811)
    assert 0x01000818 in by_fid and by_fid[0x01000818][0] == "MSWP"
    assert 0x01000819 in by_fid and by_fid[0x01000819][0] == "ARMA"
    assert 0x0100081A in by_fid and by_fid[0x0100081A][0] == "ARMO"
    assert 0x0100081B in by_fid and by_fid[0x0100081B][0] == "ARMA"
    assert 0x0100081C in by_fid and by_fid[0x0100081C][0] == "ARMO"
    assert 0x01000811 in by_fid and by_fid[0x01000811][0] == "OTFT"
    otft_inam = next(sd for st, sd in iter_subrecords(by_fid[0x01000811][2]) if st == "INAM")
    assert struct.unpack("<II", otft_inam) == (0x0100081A, 0x0100081C), "NEY_OTFT_Santa debe equipar traje + gorro sin gafas"
    # Verificar ACTI CajaMusica (0x01000846), Mecanismo (0x01000847), Obj 150/190 y refs vírgenes
    assert 0x01000846 in by_fid and by_fid[0x01000846][0] == "ACTI", "Falta ACTI NEY_ACTI_CajaMusicaTaller (0x01000846)"
    assert 0x01000847 in by_fid and by_fid[0x01000847][0] == "ACTI", "Falta ACTI NEY_ACTI_MecanismoCuerda (0x01000847)"
    assert any(o[0] == 150 and o[2] == DATA_ES.ALIAS_MECANISMO_MATEO for o in DATA_ES.QUEST_OBJECTIVES_ES), "Obj 150 debe apuntar a ALIAS_MECANISMO_MATEO"
    assert any(o[0] == 190 and o[2] == DATA_ES.ALIAS_CALEB for o in DATA_ES.QUEST_OBJECTIVES_ES), "Obj 190 debe apuntar a ALIAS_CALEB"
    door_ext_data = next(sd for st, sd in iter_subrecords(by_fid[0x01000B0C][2]) if st == "DATA")
    door_ext_z = struct.unpack_from("<fff", door_ext_data, 0)[2]
    assert door_ext_z < 1032.0, f"Escotilla exterior de Clara (0x01000B0C) sigue flotando: Z={door_ext_z:.2f}"
    al_pairs = [
        (struct.unpack("<I", sd)[0], struct.unpack("<I", next(s2[1] for s2 in q_subs[i + 1 :] if s2[0] == "ALFR"))[0])
        for i, (st, sd) in enumerate(q_subs)
        if st == "ALST"
    ]
    assert (DATA_ES.ALIAS_MECANISMO_MATEO, 0x01000BB3) in al_pairs, "Alias 16 (MecanismoMateoAlias) debe apuntar a 0x01000BB3"
    for v2_fid in range(0x01000B90, 0x01000BB9):
        assert v2_fid in by_fid and by_fid[v2_fid][0] == "REFR", f"Falta ref V2/V3 0x{v2_fid:08X}"
    for tc_fid in range(0x01000BC0, 0x01000BE1):
        assert tc_fid in by_fid and by_fid[tc_fid][0] in ("REFR", "ACHR"), f"Falta ref tregua V2 / caja música 0x{tc_fid:08X}"

    # 4b2. Verificar STAT de Tomás, Mateo y Juguetes Estáticos (0x0100081D..0x0100081F, 0x01000826..0x01000829)
    for st_fid in (0x0100081D, 0x0100081E, 0x0100081F, 0x01000826, 0x01000827, 0x01000828, 0x01000829):
        assert st_fid in by_fid and by_fid[st_fid][0] == "STAT", f"Falta STAT 0x{st_fid:08X}"

    # 4b3. Verificar anti-gemelos en campamentos de Tregua (7 ACHR -> 7 NPC_ distintos -> 7 OTFT distintos)
    truce_achrs = (0x01000B14, 0x01000B15, 0x01000BC6, 0x01000BC7, 0x01000BC8, 0x01000BD2, 0x01000BD3)
    truce_npcs: list[int] = []
    truce_otfts: list[int] = []
    for afid in truce_achrs:
        assert afid in by_fid and by_fid[afid][0] == "ACHR", f"Falta ACHR Tregua 0x{afid:08X}"
        base_npc = struct.unpack("<I", next(sd for st, sd in iter_subrecords(by_fid[afid][2]) if st == "NAME"))[0]
        assert base_npc in by_fid and by_fid[base_npc][0] == "NPC_", f"Falta NPC_ 0x{base_npc:08X} de ACHR 0x{afid:08X}"
        doft = struct.unpack("<I", next(sd for st, sd in iter_subrecords(by_fid[base_npc][2]) if st == "DOFT"))[0]
        assert doft in by_fid and by_fid[doft][0] == "OTFT", f"Falta OTFT 0x{doft:08X} de NPC_ 0x{base_npc:08X}"
        truce_npcs.append(base_npc)
        truce_otfts.append(doft)
    assert len(set(truce_npcs)) == 7, f"NPCs repetidos en Tregua (gemelos): {[hex(x) for x in truce_npcs]}"
    assert len(set(truce_otfts)) == 7, f"Atuendos OTFT repetidos en Tregua: {[hex(x) for x in truce_otfts]}"

    # 4b4. Verificar Final Diamond City: MISC Farol coleccionable, RNAM de ACTI DC, FLSTs de voz y QUST/DIAL/INFO HELO
    assert 0x01000836 in by_fid and by_fid[0x01000836][0] == "MISC", "Falta MISC Farol coleccionable (0x01000836)"
    farol_misc_modl = next((sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(by_fid[0x01000836][2]) if st == "MODL"), "")
    assert farol_misc_modl.lower().endswith(".nif"), f"MODL inválido en FID_MISC_FAROL_ESPERANZA: {farol_misc_modl!r}"
    assert 0x0100084C in by_fid and by_fid[0x0100084C][0] == "ACTI", "Falta ACTI Farol DC (0x0100084C)"
    farol_dc_modl = next((sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(by_fid[0x0100084C][2]) if st == "MODL"), "")
    assert farol_dc_modl.replace("/", "\\").lower() == r"ney\dcchristmaslanternstatic.nif", f"MODL no estático en Farol DC: {farol_dc_modl!r}"
    _dc_nif_p = os.path.join(THIS_DIR, "assets", "meshes", "NEY", "DCChristmasLanternStatic.nif")
    assert os.path.isfile(_dc_nif_p), f"Falta {_dc_nif_p}"
    _dc_nif_b = open(_dc_nif_p, "rb").read()
    if THIS_DIR not in sys.path:
        sys.path.insert(0, THIS_DIR)
    from build_dc_lantern_static_nif import parse_nif_layout as _pnl
    _dc_lay = _pnl(_dc_nif_b)
    _dc_bsx = struct.unpack_from("<I", next(b for t, b in _dc_lay["blocks"] if t == "BSXFlags"), 4)[0]
    assert (_dc_bsx & 0x40) == 0, f"DCChristmasLanternStatic.nif tiene bit Dynamic (0x40): BSX=0x{_dc_bsx:X}"
    farol_dc_rnam = next((sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(by_fid[0x0100084C][2]) if st == "ATTX"), "")
    exp_rnam = DATA_ES.EXTRA_STRINGS["rnam_dc_lights"]
    assert farol_dc_rnam == exp_rnam, f"ATTX inesperado en Farol DC: {farol_dc_rnam!r} != {exp_rnam!r}"
    for fl_fid, exp_cnt in ((0x0100089A, 28), (0x0100089B, 11), (0x0100089C, 39)):
        assert fl_fid in by_fid and by_fid[fl_fid][0] == "FLST", f"Falta FLST 0x{fl_fid:08X}"
        lnam_cnt = sum(1 for st, _sd in iter_subrecords(by_fid[fl_fid][2]) if st == "LNAM")
        assert lnam_cnt == exp_cnt, f"FLST 0x{fl_fid:08X} esperaba {exp_cnt} LNAMs, encontrados {lnam_cnt}"
    assert DATA_ES.FID_QUST_DC_CHRISTMAS_HELLO in by_fid and by_fid[DATA_ES.FID_QUST_DC_CHRISTMAS_HELLO][0] == "QUST"
    dc_q_dnam = next(sd for st, sd in iter_subrecords(by_fid[DATA_ES.FID_QUST_DC_CHRISTMAS_HELLO][2]) if st == "DNAM")
    assert dc_q_dnam[2] == 60, f"Prioridad de NEY_DCChristmasHelloQuest debe ser 60, encontrada {dc_q_dnam[2]}"
    assert DATA_ES.FID_DIAL_DC_CHRISTMAS_HELLO in by_fid and by_fid[DATA_ES.FID_DIAL_DC_CHRISTMAS_HELLO][0] == "DIAL"
    dc_d_subs = list(iter_subrecords(by_fid[DATA_ES.FID_DIAL_DC_CHRISTMAS_HELLO][2]))
    assert next((sd for st, sd in dc_d_subs if st == "SNAM"), b"") == b"HELO"
    assert struct.unpack("<I", next(sd for st, sd in dc_d_subs if st == "TIFC"))[0] == 12
    for h_item in DATA_ES.DC_CHRISTMAS_HELLOS_ES:
        hfid = h_item["info_fid"]
        assert hfid in by_fid and by_fid[hfid][0] == "INFO", f"Falta INFO DC HELO 0x{hfid:08X}"
        hsubs = list(iter_subrecords(by_fid[hfid][2]))
        henam = struct.unpack("<I", next(sd for st, sd in hsubs if st == "ENAM"))[0]
        assert henam == 4, f"INFO 0x{hfid:08X} ENAM={henam} != 4 (Random)"
        hctdas = [sd for st, sd in hsubs if st == "CTDA"]
        assert has_ctda_fn(hctdas, 0x004A, DATA_ES.FID_GLOB_DC_CHRISTMAS_ACTIVE, 0x60, 1.0), f"Falta CTDA GlobDCChristmasActive en 0x{hfid:08X}"
        assert has_ctda_fn(hctdas, 0x0167, 0x00002CEF, 0x00, 1.0), f"Falta CTDA GetInCurrentLoc(DiamondCity) en 0x{hfid:08X}"
        assert has_ctda_fn(hctdas, 0x0047, 0x0100080A, 0x00, 0.0), f"Falta CTDA GetInFaction(SantaPeace)==0 en 0x{hfid:08X}"
        exp_flst = DATA_ES.FID_FLST_DC_VOICES_MALE if h_item["sex"] == "M" else DATA_ES.FID_FLST_DC_VOICES_FEMALE
        assert has_ctda_fn(hctdas, 0x01AA, exp_flst, 0x00, 1.0), f"Falta CTDA GetIsVoiceType(FLST) en 0x{hfid:08X}"

    # 4c. Verificar SNDR (con ANAM .wav), salida 2D de Holocinta Madre y Caja de Música, SOUN, mensajes de señal y Radio Quests
    for sfid in list(range(0x01000875, 0x0100087A)) + [0x01000882, 0x01000886, 0x01000888]:
        assert sfid in by_fid and by_fid[sfid][0] == "SNDR", f"Falta SNDR 0x{sfid:08X}"
        anams = [sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(by_fid[sfid][2]) if st == "ANAM"]
        assert anams and all(a.lower().endswith(".wav") for a in anams), f"SNDR 0x{sfid:08X} debe usar .wav en ANAM: {anams}"
    holo_snd_profile = [(st, sd) for st, sd in iter_subrecords(by_fid[0x01000875][2]) if st not in ("EDID", "ANAM")]
    clara_2d_profile = [(st, sd) for st, sd in iter_subrecords(by_fid[0x01000876][2]) if st not in ("EDID", "ANAM")]
    assert holo_snd_profile == clara_2d_profile, "FID_SNDR_HOLOCINTA_MADRE debe usar salida 2D Pip-Boy idéntica a RadioClara"
    for sofid in list(range(0x0100087A, 0x0100087D)) + [0x01000887, 0x01000889]:
        assert sofid in by_fid and by_fid[sofid][0] == "SOUN", f"Falta SOUN 0x{sofid:08X}"
    for mfid in (0x01000872, 0x01000873, 0x01000874, 0x0100087D, 0x0100087E, 0x01000881):
        assert mfid in by_fid and by_fid[mfid][0] == "MESG", f"Falta MESG 0x{mfid:08X}"
    for mm_fid, exp_heading in ((0x01000B08, 0x01000B09), (0x01000B0A, 0x01000B0B)):
        assert mm_fid in by_fid and by_fid[mm_fid][0] == "REFR", f"Falta MapMarker REFR 0x{mm_fid:08X}"
        mm_subs = dict((st, sd) for st, sd in iter_subrecords(by_fid[mm_fid][2]))
        assert "XMRK" in mm_subs and "FULL" in mm_subs and "TNAM" in mm_subs and "XLKR" in mm_subs, f"MapMarker 0x{mm_fid:08X} incompleto"
        assert struct.unpack("<II", mm_subs["XLKR"]) == (0, exp_heading), f"MapMarker 0x{mm_fid:08X} XLKR != 0x{exp_heading:08X}"
        if mm_fid == 0x01000B08:
            assert mm_subs["FNAM"] == b"\x00", "NEY_ZonaSenalMapMarker debe nacer oculto (FNAM=0x00) hasta terminar la voz de Clara"
            mmx, mmy, _mmz = struct.unpack_from("<fff", mm_subs["DATA"], 0)
            assert -32768.0 <= mmx < -28672.0 and -16384.0 <= mmy < -12288.0, (
                f"NEY_ZonaSenalMapMarker debe ubicarse en celda (-8,-4), encontrado ({mmx:.1f}, {mmy:.1f})"
            )
    assert b"\x72\x08\x00\x01" in vmad_q and b"\x81\x08\x00\x01" in vmad_q and b"\x73\x08\x00\x01" in vmad_q and b"\x74\x08\x00\x01" in vmad_q, "Faltan mensajes de radio/zona en VMAD"
    assert b"\x08\x0b\x00\x01" in vmad_q and b"\x09\x0b\x00\x01" in vmad_q and b"\x0a\x0b\x00\x01" in vmad_q, "Faltan ZonaSenalMapMarker / ZonaSenalTargetRef / ClaroInviernoMapMarker en VMAD"
    assert b"\x24\x0b\x00\x01" in vmad_q and b"\x25\x0b\x00\x01" in vmad_q, "Faltan ValvulaRef (0x01000B24) / BombillaRef (0x01000B25) en VMAD"
    valvula_modl = next((sd.rstrip(b"\x00").decode("utf-8").lower() for st, sd in iter_subrecords(by_fid[0x01000830][2]) if st == "MODL"), "")
    bombilla_modl = next((sd.rstrip(b"\x00").decode("utf-8").lower() for st, sd in iter_subrecords(by_fid[0x01000831][2]) if st == "MODL"), "")
    assert valvula_modl == r"props\vacuumtube01.nif", f"FID_MISC_VALVULA MODL inesperado: {valvula_modl}"
    assert bombilla_modl == r"setdressing\lightfixtures\lightbulboff.nif", f"FID_MISC_BOMBILLA MODL inesperado: {bombilla_modl}"
    assert b"\x69\x08\x00\x01" in vmad_q and b"\x6b\x08\x00\x01" in vmad_q, "Faltan RadioClaraScene / RadioSantaScene en VMAD"
    assert b"\x79\x08\x00\x01" in vmad_q and b"\x76\x08\x00\x01" in vmad_q and b"\x88\x08\x00\x01" in vmad_q, "SoundMilagroDC (0x01000879), SoundRadioClaraVoice (0x01000876) o SoundDCNochePaz (0x01000888) no enlazado en VMAD"
    assert b"\x09\x6e\x03\x00" in vmad_q and b"\x0a\x6e\x03\x00" in vmad_q and b"\xfc\x6d\x03\x00" in vmad_q, "Faltan SoundPingLow/Mid/High en VMAD"
    for rqfid, exp_aldn, exp_scen, exp_sndr in (
        (0x01000868, 0x0100087D, 0x01000869, 0x01000882),
        (0x0100086A, 0x0100087E, 0x0100086B, 0x01000877),
    ):
        assert rqfid in by_fid and by_fid[rqfid][0] == "QUST", f"Falta Radio Quest 0x{rqfid:08X}"
        rq_subs = list(iter_subrecords(by_fid[rqfid][2]))
        rq_indx = [struct.unpack("<H", sd[:2])[0] for st, sd in rq_subs if st == "INDX"]
        assert 10 in rq_indx, f"Radio Quest 0x{rqfid:08X} debe incluir INDX 10: {rq_indx}"
        al_fnam = next((struct.unpack("<I", sd)[0] for st, sd in rq_subs if st == "FNAM"), None)
        assert al_fnam == 0x0000400E, f"Radio Quest 0x{rqfid:08X} alias FNAM=0x{al_fnam:08X} != 0x0000400E"
        aldn = next((struct.unpack("<I", sd)[0] for st, sd in rq_subs if st == "ALDN"), None)
        assert aldn == exp_aldn, f"Radio Quest 0x{rqfid:08X} ALDN={aldn} != 0x{exp_aldn:08X}"
        assert exp_scen in by_fid and by_fid[exp_scen][0] == "SCEN", f"Falta SCEN 0x{exp_scen:08X}"
        sc_subs = list(iter_subrecords(by_fid[exp_scen][2]))
        sc_fnam = next((struct.unpack("<I", sd)[0] for st, sd in sc_subs if st == "FNAM"), None)
        assert sc_fnam == 0x00000105, f"SCEN 0x{exp_scen:08X} FNAM=0x{sc_fnam:08X} != 0x00000105"
        sc_data = next((struct.unpack("<I", sd)[0] for st, sd in sc_subs if st == "DATA"), None)
        sc_htid = next((struct.unpack("<I", sd)[0] for st, sd in sc_subs if st == "HTID"), None)
        assert sc_data == 0, f"SCEN 0x{exp_scen:08X} con HTID debe tener DATA=0, encontrado {sc_data}"
        assert sc_htid == exp_sndr, f"SCEN 0x{exp_scen:08X} HTID={sc_htid} != 0x{exp_sndr:08X}"

    # 5. Verificar BA2 v1 GNRL, flags 0x00100100, extensiones minúsculas (pex+bgsm+xwm+cdf) y Textures.ba2 DX10 v1
    with open(BA2_PATH, "rb") as bf:
        bdata = bf.read()
    assert bdata[:4] == b"BTDX", "BA2 sin firma BTDX"
    bver, btype, bcount, name_off = struct.unpack_from("<I4sIQ", bdata, 4)
    assert bver == 1 and btype == b"GNRL", f"BA2 debe ser v1 GNRL: ver={bver} type={btype}"
    exts_found = []
    for idx in range(bcount):
        off = 24 + idx * 36
        _nh, ext, _dh, fl, _doff, _psz, _usz, _end = struct.unpack_from("<I4sIIQIII", bdata, off)
        assert ext == ext.lower(), f"Extensión en mayúsculas prohibida en BA2: {ext!r}"
        assert ext in (b"pex\x00", b"bgsm", b"nif\x00", b"xwm\x00", b"cdf\x00"), f"Extensión inesperada en BA2: {ext!r}"
        assert fl == 0x00100100, f"Flag BA2 inválido: 0x{fl:08X}"
        exts_found.append(ext)
    n_pex = exts_found.count(b"pex\x00")
    n_bgsm = exts_found.count(b"bgsm")
    n_nif = exts_found.count(b"nif\x00")
    n_xwm = exts_found.count(b"xwm\x00")
    n_cdf = exts_found.count(b"cdf\x00")
    assert n_pex == 11 and n_bgsm == 8 and n_nif == 8 and n_cdf == 1 and n_xwm >= 70, (
        f"Conteo BA2 inesperado: pex={n_pex}, bgsm={n_bgsm}, nif={n_nif}, cdf={n_cdf}, xwm={n_xwm}"
    )
    main_names_raw = bdata[name_off:]
    pos_nm = 0
    packed_names_set: set[str] = set()
    for _ in range(bcount):
        nlen = struct.unpack_from("<H", main_names_raw, pos_nm)[0]
        pos_nm += 2
        packed_names_set.add(main_names_raw[pos_nm : pos_nm + nlen].decode("utf-8", "ignore").lower())
        pos_nm += nlen
    for req_asset in (
        b"ney_radio_static.xwm",
        b"ney_cajamusica_nana.xwm",
        b"ney_diamondcity_nochedepaz.xwm",
        b"santasuitm.nif",
        b"santahat.nif",
        b"00000821.nif",
        b"00000823.nif",
        b"santasuit.bgsm",
        b"santasuit2sided.bgsm",
        b"santacloth.bgsm",
        b"santabeard_1bit.bgsm",
        b"santabeard_hairline.bgsm",
        b"tomassignmain.nif",
        b"tomassigncooler.nif",
        b"mateosignmain.nif",
        b"dcchristmaslanternstatic.nif",
        b"tomassignmain.bgsm",
        b"tomassigncooler.bgsm",
        b"mateosignmain.bgsm",
    ):
        assert req_asset in main_names_raw.lower(), f"Falta {req_asset!r} en Main.ba2"

    # Auditoría de cobertura de audio 100 % en Main.ba2 para todos los INFO de GREE y SCEN
    npc_vtyp_map = {
        DATA_ES.FID_NPC_CLARA: "ney_vtyp_clarabuci",
        DATA_ES.FID_NPC_SANTA: "ney_vtyp_santa",
        DATA_ES.FID_NPC_TOMAS: "ney_vtyp_tomas",
        DATA_ES.FID_NPC_MATEO: "ney_vtyp_mateo",
        DATA_ES.FID_NPC_CALEB: "ney_vtyp_caleb",
        DATA_ES.FID_NPC_MARTA: "ney_vtyp_marta",
    }
    alias_vtyp_map = {
        DATA_ES.ALIAS_CLARA: "ney_vtyp_clarabuci",
        DATA_ES.ALIAS_SANTA: "ney_vtyp_santa",
        DATA_ES.ALIAS_TOMAS: "ney_vtyp_tomas",
        DATA_ES.ALIAS_MATEO: "ney_vtyp_mateo",
        DATA_ES.ALIAS_CALEB: "ney_vtyp_caleb",
        DATA_ES.ALIAS_MARTA: "ney_vtyp_marta",
    }
    for gdef in DATA_ES.GREETING_INFOS:
        v_key = f"sound\\voice\\{DATA_ES.MOD_NAME.lower()}\\{npc_vtyp_map[gdef['npc_base_fid']]}\\{gdef['info_fid'] & 0xFFFFFF:08x}_1.xwm"
        assert v_key in packed_names_set, f"Falta audio GREE en Main.ba2: {v_key}"
    for sdef in DATA_ES.SCENE_DEFINITIONS:
        npc_v = alias_vtyp_map[sdef["actor_idx"]]
        for act in sdef["actions"]:
            for sl in act["options"]:
                for v in sl["variants"]:
                    for pv in ("playervoicemale01", "playervoicefemale01"):
                        pk = f"sound\\voice\\{DATA_ES.MOD_NAME.lower()}\\{pv}\\{v['p_info'] & 0xFFFFFF:08x}_1.xwm"
                        assert pk in packed_names_set, f"Falta audio jugador en Main.ba2: {pk}"
                    nk = f"sound\\voice\\{DATA_ES.MOD_NAME.lower()}\\{npc_v}\\{v['n_info'] & 0xFFFFFF:08x}_1.xwm"
                    assert nk in packed_names_set, f"Falta audio NPC en Main.ba2: {nk}"

    dc_hello_packed = 0
    for h_item in DATA_ES.DC_CHRISTMAS_HELLOS_ES:
        hf_low = h_item["info_fid"] & 0xFFFFFF
        vlist = DATA_ES.DC_CITIZEN_VTYPS_MALE if h_item["sex"] == "M" else DATA_ES.DC_CITIZEN_VTYPS_FEMALE
        for _vfid, vedid in vlist:
            hk = f"sound\\voice\\{DATA_ES.MOD_NAME.lower()}\\{vedid.lower()}\\{hf_low:08x}_1.xwm"
            assert hk in packed_names_set, f"Falta audio DC HELO en Main.ba2: {hk}"
            dc_hello_packed += 1
    assert dc_hello_packed == 234, f"Esperados 234 .xwm DC HELO en Main.ba2, encontrados {dc_hello_packed}"

    assert os.path.exists(BA2_TEX_PATH), f"No existe {BA2_TEX_PATH}"
    with open(BA2_TEX_PATH, "rb") as tf:
        t_all = tf.read()
    tver, ttype, tcount, toff = struct.unpack_from("<I4sIQ", t_all, 4)
    assert t_all[:4] == b"BTDX" and tver == 1 and ttype == b"DX10" and tcount == 18, (
        f"Textures.ba2 debe ser BTDX v1 DX10 con 18 texturas, encontrado {tcount}"
    )
    tp = 24
    tfmts = []
    for _ in range(tcount):
        _nh, _ext, _dh, _unk, nch, _chsz, _h2, _w2, _m2, fmt2, _tile = struct.unpack_from("<I4sIBBHHHBBH", t_all, tp)
        tfmts.append(fmt2)
        tp += 24 + nch * 24
    np_t = toff
    tnames = []
    for _ in range(tcount):
        nl = struct.unpack_from("<H", t_all, np_t)[0]
        np_t += 2
        tnames.append(t_all[np_t : np_t + nl].decode("utf-8", "ignore").lower())
        np_t += nl
    tmap = dict(zip(tnames, tfmts))
    for fid8 in ("00000821", "00000823"):
        fk = f"textures\\actors\\character\\facecustomization\\navidadenelyermo.esp\\{fid8}_d.dds"
        assert tmap.get(fk) == 71, f"{fk} debe usar DXGI 71 (BC1_UNORM / DXT1), encontrado {tmap.get(fk)}"

    if os.path.exists(ARCHIVE2_BIN):
        for arc in (BA2_PATH, BA2_TEX_PATH):
            with tempfile.TemporaryDirectory() as tmp_dir:
                res = subprocess.run([ARCHIVE2_BIN, arc, f"-e={tmp_dir}", "-q"], capture_output=True, text=True)
                assert res.returncode == 0, f"Archive2 falló al extraer {arc}: {res.stdout} {res.stderr}"

    if lang == "en":
        # Auditoría anti-fugas de español en todos los subregistros textuales del ESP y en papyrus_src_en
        spanish_accents = set("áéíóúñÁÉÍÓÚÑ¿¡")
        spanish_keywords = (
            "navidad", "yermo", "colinas del invierno", "claro del invierno",
            "refugio de clara", "farol de", "aceptar", "campana de tregua",
        )
        audit_tags = {"FULL", "DESC", "SHRT", "NAM1", "RNAM", "CNAM", "NNAM", "ITXT"}
        leaks: list[str] = []
        for rt, fid, _fl, raw, _parents in records:
            if (rt, fid) in VANILLA_OVERRIDES:
                continue
            for st, sd in iter_subrecords(raw):
                if st in audit_tags or (rt == "MGEF" and st == "DNAM"):
                    txt = sd.rstrip(b"\x00").decode("utf-8", "replace")
                    txt_l = txt.lower()
                    if any(ch in spanish_accents for ch in txt) or any(kw in txt_l for kw in spanish_keywords):
                        leaks.append(f"{rt} 0x{fid:08X} {st}: {txt[:80]!r}")
        assert not leaks, f"Fugas de español detectadas en ESP EN: {leaks[:5]}"

        psc_en_dir = os.path.join(THIS_DIR, "papyrus_src_en")
        assert os.path.isdir(psc_en_dir), "Falta papyrus_src_en/"
        for fn in sorted(os.listdir(psc_en_dir)):
            if not fn.lower().endswith(".psc"):
                continue
            with open(os.path.join(psc_en_dir, fn), encoding="utf-8") as pf:
                for ln, line in enumerate(pf, 1):
                    if "Debug.Notification(" in line or "MessageBox(" in line:
                        assert not any(ch in spanish_accents for ch in line), (
                            f"Fuga de español en {fn}:{ln}: {line.strip()}"
                        )

    print(
        f"ALL CHECKS PASSED ({lang.upper()}): {DATA_ES.MOD_NAME} ({len(records)} registros, {num_recs} items HEDR v1.0, "
        f"0 lstrings crudos, {tiqs_cnt} TIQS End-Only, Main.ba2 v1 GNRL ({n_pex} .pex, {n_bgsm} .bgsm, {n_nif} .nif, {n_cdf} .cdf, {n_xwm} .xwm) + Textures.ba2 v1 DX10 ({tcount} .dds) OK)."
    )


if __name__ == "__main__":
    main()
