# -*- coding: utf-8 -*-
"""
ney_data_en.py -- Narrative data, texts, EDG dialogues (GREE/SCEN/GLOB/CTDA)
and English metadata for "Christmas in the Wasteland" (NavidadEnElYermo.esp).

Strictly preserves 1:1 FormID, CTDA, phase, and structural parity with ney_data_es.py:
  - 14 isolated SCEN records (1 SCEN = 1 Encounter, each ending in PH_EXIT).
  - Zero fall-through across phases: every variant defines explicit loop_phase.
  - Epistemic CTDA gates (Stage / GlobalValue / ItemCount) on variants.
  - Complete [0, inf) partition in GREETING_INFOS with zero gaps or overlaps.
  - Zero spoilers in Beat 0 and objectives free of undiscovered names.
"""

from __future__ import annotations

MOD_NAME = "NavidadEnElYermo.esp"
MOD_DESC = (
    "Non-violent Christmas adventure across the Commonwealth: help Clara Buci and "
    "Nicholas bring hope and Christmas back to Diamond City. "
    "100% compatible with Fallout 4 1.10.163 and Next-Gen (0 Creation Club)."
)

QUEST_EDID = "NEY_MainQuest"
QUEST_FULL = "Christmas in the Wasteland"

# Shared FormIDs with build_navidad_en_el_yermo.py
FID_QUST_MAIN = 0x01000860
FID_DIAL_GREE = 0x01000861

# 14 Independent Scenes (1 SCEN = 1 Encounter)
FID_SCEN_CLARA_PREP = 0x01000862
FID_SCEN_SANTA_INTRO = 0x01000863
FID_SCEN_TOMAS_INTRO = 0x01000864
FID_SCEN_MATEO_INTRO = 0x01000865
FID_SCEN_MATEO_ENTREGA = 0x0100088E
FID_SCEN_CALEB_TREGUA = 0x01000866
FID_SCEN_MARTA_TREGUA = 0x01000867
FID_SCEN_CLARA_RESPUESTA = 0x01000883
FID_SCEN_CLARA_INTRO = 0x01000884
FID_SCEN_SANTA_CHISPAS = 0x01000885
FID_SCEN_SANTA_TREGUA = 0x0100088A
FID_SCEN_CLARA_AVISODC = 0x0100088B
FID_SCEN_CLARA_FINDC = 0x0100088C
FID_SCEN_SANTA_FINDC = 0x0100088D

# Epistemic Global Variables (GLOB)
FID_GLOB_CLARA_RADIO_REPAIRED = 0x01000890
FID_GLOB_CLARA_TREE_LIT = 0x01000891
FID_GLOB_CLARA_REPLY_HEARD = 0x01000892
FID_GLOB_CHISPA1_STATE = 0x01000893
FID_GLOB_CHISPA2_STATE = 0x01000894
FID_GLOB_CHISPAS_DONE = 0x01000895
FID_GLOB_CALEB_HEARD = 0x01000896
FID_GLOB_MARTA_HEARD = 0x01000897
FID_GLOB_PROVISIONS_GIVEN = 0x01000898
FID_GLOB_DC_CHRISTMAS_ACTIVE = 0x01000899

# Diamond City citizen Christmas greetings (Fixed FormIDs outside _alloc_fid)
FID_FLST_DC_VOICES_MALE = 0x0100089A
FID_FLST_DC_VOICES_FEMALE = 0x0100089B
FID_FLST_DC_VOICES_ALL = 0x0100089C
FID_QUST_DC_CHRISTMAS_HELLO = 0x01001800
FID_DIAL_DC_CHRISTMAS_HELLO = 0x01001801

# Items referenced in CTDA GetItemCount
FID_MISC_VALVULA = 0x01000830
FID_MISC_BOMBILLA = 0x01000831
FID_MISC_MECANISMO = 0x01000833
FID_MISC_PROVISIONES = 0x01000835

FID_NPC_CLARA = 0x01000820
FID_NPC_SANTA = 0x01000821
FID_NPC_TOMAS = 0x01000822
FID_NPC_MATEO = 0x01000823
FID_NPC_CALEB = 0x01000824
FID_NPC_MARTA = 0x01000825

# Alias indices inside NEY_MainQuest (ANAM)
ALIAS_CLARA = 0
ALIAS_SANTA = 1
ALIAS_TOMAS = 2
ALIAS_MATEO = 3
ALIAS_CALEB = 4
ALIAS_MARTA = 5
ALIAS_RADIO_CLARA = 6
ALIAS_TREE_CLARA = 7
ALIAS_BOMB_TOMAS = 8
ALIAS_COOLER_TOMAS = 9
ALIAS_FAROL_DC = 10
ALIAS_RADIO_BEACON_CLARA = 11
ALIAS_RADIO_BEACON_SANTA = 12
ALIAS_ZONA_SENAL_CLARA = 13
ALIAS_VALVULA_CLARA = 14
ALIAS_BOMBILLA_CLARA = 15
ALIAS_MECANISMO_MATEO = 16

# Verified Fallout4.esm CTDA operators
OP_EQ = 0x00
OP_NE = 0x20
OP_GT = 0x40
OP_GE = 0x60
OP_LT = 0x80
OP_LE = 0xA0

ITEMS_ES = {
    "clara_name": "Clara Buci",
    "clara_short": "Clara",
    "santa_name": "Nicholas",
    "santa_short": "Nicholas",
    "tomas_name": "Thomas",
    "tomas_short": "Thomas",
    "mateo_name": "Matthew",
    "mateo_short": "Matthew",
    "caleb_name": "Caleb",
    "caleb_short": "Caleb",
    "marta_name": "Martha",
    "marta_short": "Martha",
    "valvula_name": "Intact Transmitter Tube",
    "bombilla_name": "Warm Ornament Bulb",
    "regalo_tomas_name": "Thomas's Scarf and Thermos",
    "mecanismo_name": "Intact Wind-Up Mechanism",
    "caja_musica_name": "Starlight Music Box",
    "provisiones_name": "Nicholas's Warm Supplies",
    "campana_name": "Truce Bell",
    "cuento_madre_name": "The Tale of the Man in Red",
    "holo_nana_name": "Mom's Tape for Clara",
    "anotaciones_santa_name": "Nicholas's Notes",
    "cartel_agua_name": "Note Beside the Cooler",
    "carta_caleb_name": "Unsigned Note Under the Tree",
    "despedida_arbol_name": "Farewell Note Under the Tree",
    "despedida_santa_name": "For When the Cold Returns",
    "radio_clara_name": "Clara's Ham Radio",
    "tree_clara_name": "Clara's Mother's Tree",
    "libro_lista_name": "The Wasteland List",
    "bomba_tomas_name": "Thomas's Water Pump",
    "nevera_camino_name": "Roadside Cooler",
    "farol_dc_name": "Diamond City Lights Lantern",
    "farol_recuerdo_name": "Lantern of Hope (Nicholas's Keepsake)",
    "farol_esperanza_name": "Nicholas's Lantern of Hope",
    "farol_esperanza_desc": "Warm settlement lantern gifted by Nicholas (+5 Happiness).",
    "radio_clara_title": "Faint Winter Signal (104.7 MHz)",
    "radio_santa_title": "Northern Melody (106.3 MHz)",
}

BOOK_TEXTS_ES = {
    "cuento_madre": (
        "THE TALE OF THE MAN IN RED\n\n"
        "For when you grow up, my little Clara:\n\n"
        "\"If winter ever grows too dark, find a branch that never loses its color, "
        "light a warm glow on the coldest night, and send our song out through the air. "
        "That is how he will know where to find you, even if the whole world sits in shadow, "
        "and he will come carrying a sack full of gifts.\"\n\n"
        "Don't lose the tape. - Mom."
    ),
    "holo_nana": (
        "[TAPE TRANSCRIPT - CLARA'S MOTHER'S VOICE]\n\n"
        "\"Hello, my little Clara... If you are listening to this at night, I want you to know "
        "that you don't have to be afraid of the dark. I know this world is no longer the one I wished "
        "to leave you; sometimes people forget how to look upward when they are only fighting to reach "
        "tomorrow. But never let the cold out there turn your heart to stone. "
        "Light one small lamp even if you think nobody sees it, play our song... and remember that as "
        "long as even one person can still hope for something good, Christmas has not died completely. "
        "Merry Christmas, sweetheart... listen.\"\n\n"
        "[A soft, nostalgic Silent Night melody plays through gentle tape static.]"
    ),
    "anotaciones_santa": (
        "NICHOLAS'S NOTES\n\n"
        "Traveler:\n"
        "I am not looking for saints among the ruins. I only need to see if anyone is still capable "
        "of giving when they barely have enough for themselves:\n\n"
        "1) A loner to the west of here (near the crossroads south of Oberland) who leaves clean water "
        "out before dawn without expecting thanks.\n"
        "2) An old clockmaker to the southwest who mends broken toys out in the scrapyard so children "
        "don't forget how to dream.\n\n"
        "Come back to my campfire once you know their stories. Keep the Truce Bell close: its chime "
        "reminds people they can always talk before shooting. - Nicholas"
    ),
    "cartel_agua": (
        "TAKE ONLY WHAT YOU NEED.\n\n"
        "A clean drink costs little to share and saves a whole day on the road."
    ),
    "carta_caleb": (
        "To the old man in the red coat and the one walking with him:\n\n"
        "The kid broke his fever thanks to that medicine, and the caravan crossed the valley at dawn "
        "without a scratch. I won't promise tomorrow's Wasteland will be easy, but tonight we slept "
        "without blood on our hands. No need to look for who wrote this.\n\n"
        "Merry Christmas."
    ),
    "despedida_arbol": (
        "Thank you for reminding me I was not too late.\n\n"
        "As long as someone in the Wasteland quietly tends a spark, there will always be a road "
        "back home.\n\n"
        "- N."
    ),
    "despedida_santa": (
        "FOR WHEN THE COLD RETURNS - NICHOLAS'S RECORDING\n\n"
        "\"I have not forgotten where you come from, traveler. I know you watched your whole world fall "
        "in a single morning and woke up in a land where every day demands thicker armor.\n\n"
        "Remember this when gray days return: having hope does not mean closing your eyes and pretending "
        "darkness does not exist. It means being brave enough to light a small flame inside it, even if "
        "it only lasts one night. - Nicholas\""
    ),
}

MESSAGES_ES = {
    "radio_clara_found": (
        "Winter Signal Detected (104.7 MHz)",
        "Your Pip-Boy has picked up a faint winter broadcast on 104.7 MHz.\n\n"
        "Open your Pip-Boy, tune into \"Faint Winter Signal (104.7 MHz)\", and close the Pip-Boy to hear the full message and discover where it comes from.",
    ),
    "clara_area_marked": (
        "Area Marked: Winter Hills",
        "\"Winter Hills\" has been marked on your map. Head toward the area and keep 104.7 MHz tuned in to follow the homing beep.",
    ),
    "radio_santa_found": (
        "New Signal Detected (106.3 MHz)",
        "Your Pip-Boy has picked up a warm new reply broadcasting from the hills to the northwest.\n\n"
        "Talk to Clara in her shelter about the reply on \"Northern Melody (106.3 MHz)\" before heading out to investigate its source.",
    ),
    "sig_clara_too_far": ("Winter Signal (104.7 MHz)", "Winter signal very distant - head closer to Winter Hills (marked on your map) to track the source."),
    "sig_clara_far": ("Winter Signal (104.7 MHz)", "Winter Signal: %.0f%% - Keep moving until you reach 100%%."),
    "sig_clara_near": ("Winter Signal (104.7 MHz)", "Winter Signal: %.0f%% - You are right beside Clara's shelter hatch."),
    "sig_santa_far": ("Northern Melody (106.3 MHz)", "Northern Melody: %.0f%% - Someone is replying from the hills to the northwest."),
    "sig_santa_near": ("Northern Melody (106.3 MHz)", "Northern Melody: %.0f%% - A warm campfire glows nearby."),
    "radio_need_valve": ("Clara's Ham Radio", "The radio has a blown tube. Pick up the intact transmitter tube from the spare parts table in the shelter."),
    "radio_repaired": ("Clara's Ham Radio", "You repaired the transmitter with the intact tube. Now place the warm ornament bulb on Clara's tree before broadcasting the tape."),
    "radio_emitted": ("The Call", "Clara's mother's tape goes out over the air beside the lit tree... yet only static remains when it ends."),
    "tree_need_bulb": ("Clara's Tree", "The warm ornament bulb is missing. Pick it up from the spare parts table in the shelter."),
    "tree_lit": ("Clara's Tree", "The tree lights up with a warm glow. You can now broadcast the tape from the ham radio."),
    "lista_before": (
        "The Wasteland List",
        "Yellowed pages packed with names from 2076 in two columns: Good and Bad.\n\n"
        "In the 2287 margins, dozens of pencil cross-outs and doubts are scribbled: "
        "\"How do you judge someone who steals just to keep from starving?\"",
    ),
    "lista_after": (
        "The Wasteland List",
        "The entire \"Bad\" column has been crossed out with one firm pencil stroke.\n\n"
        "At the bottom of the page sits a fresh note: \"This world deserves Christmas.\"",
    ),
    "pump_repaired": ("Thomas's Pump", "You repaired the water pump. Thomas can share clean water once again."),
    "gift_delivered": ("Silent Delivery", "You placed Nicholas's handcrafted gift inside the roadside cooler without disturbing Thomas."),
    "bell_calm": ("Truce Bell", "The bell's steady chime calms nearby tempers for 20 seconds."),
    "bell_cooldown": ("Truce Bell", "The bell is still echoing. Wait a few seconds before ringing it again."),
    "dc_lights_on": ("Diamond City Christmas Lights", "Diamond City's Christmas lights and festive spirit shine over the market."),
    "dc_lights_off": ("Diamond City Christmas Lights", "You temporarily turned off Diamond City's Christmas lights and festive spirit."),
    "reward_unlocked": (
        "Christmas Legacy",
        "You received the \"Lantern of Hope\" in your inventory (and unlocked it for building in any settlement workshop: Power > Lights, +5 Happiness), the holotape \"For When the Cold Returns\", and the permanent Truce Bell.\n\n"
        "The lantern beside the Diamond City tree lets you toggle the market's Christmas lights and festive atmosphere whenever you wish.",
    ),
}

# Stages (stage_id, qsdt_flags, cnam_text)
QUEST_STAGES_ES = [
    (0, 0, "I picked up a faint winter broadcast on 104.7 MHz northwest of Diamond City."),
    (10, 0, "Clara Buci asked me for help repairing her ham radio and lighting the tree from her mother's story."),
    (20, 0, "I have everything needed to prepare The Call ritual inside Clara's shelter."),
    (30, 0, "We lit the tree and broadcast her mother's tape, but nobody answered when the song ended."),
    (40, 0, "A warm reply melody just broke through on 106.3 MHz from the hills to the northwest."),
    (50, 0, "I agreed with Clara to investigate who is broadcasting Northern Melody from the northwestern hills."),
    (60, 0, "I reached Winter Clearing following the 106.3 MHz signal and found a stranger beside a campfire."),
    (80, 0, "Nicholas gave me the Truce Bell and his notes to see whether kindness still survives in the Commonwealth."),
    (100, 0, "Spark 1: I spoke with Thomas, the ghoul who gives away clean water at the western crossroads."),
    (110, 0, "Spark 1: I repaired Thomas's hand pump. I should tell Nicholas about it."),
    (120, 0, "Spark 1: Nicholas gave me a knitted scarf and thermos to leave inside Thomas's cooler."),
    (130, 0, "Spark 1 complete: The gift was left in the cooler without spoiling Thomas's quiet generosity."),
    (140, 0, "Spark 2: I met Matthew, an old clockmaker repairing broken toys in his workshop."),
    (150, 0, "Spark 2: I found an intact wind-up mechanism for Matthew's music box."),
    (160, 0, "Spark 2: Matthew finished the starlight music box. I should tell Nicholas."),
    (170, 0, "Spark 2 complete: Nicholas realized that music box will be the gift for Clara Buci."),
    (180, 0, "With both sparks complete, Nicholas heads with me toward a southwestern overpass where gunfire threatens."),
    (190, 0, "Nicholas walked unarmed between Caleb's gang and Martha's caravan to seek a truce."),
    (200, 0, "I need to mediate the midnight truce without shedding blood."),
    (202, 0, "Caleb admitted one of his young men is burning with fever and they have been starving for days."),
    (204, 0, "Martha fears lowering their shotguns will cost them their cargo and leave them to freeze."),
    (206, 0, "I delivered Nicholas's medicine and food to Caleb's sick boy; now I must convince Martha at the eastern caravan."),
    (210, 0, "Both sides lowered their weapons around the same fire."),
    (220, 0, "Nicholas crossed out the \"Bad\" column in his book and invited Clara Buci and me to Diamond City tonight."),
    (230, 0, "I should return to Clara Buci's shelter to tell her what happened and meet in Diamond City."),
    (235, 0, "I let Clara Buci know Nicholas is waiting for us in Diamond City at nightfall."),
    (240, 0, "As I stepped through the gates, all of Diamond City lit up for Christmas."),
    (250, 0, "Clara Buci received the music box beneath the market tree and understood what \"lots of gifts\" meant."),
    (260, 0, "Nicholas handed me the last package from his sack: a lantern of hope and his parting words."),
    (280, 0, "Nicholas departed at dawn, leaving a note beneath the tree and a lantern to control the lights."),
    (300, 1, "Christmas has returned to the Wasteland. (Quest Completed)"),
]

# Objectives: (obj_id, text, target_alias_index) -- 100% spoiler-free
QUEST_OBJECTIVES_ES = [
    (5, "Tune to \"Faint Winter Signal (104.7 MHz)\" on your Pip-Boy and listen to the message", None),
    (10, "Head to the marked area on your map (Winter Hills)", ALIAS_ZONA_SENAL_CLARA),
    (15, "Keep 104.7 MHz tuned and follow the beep until you reach 100% at the hatch", None),
    (20, "Enter Clara Buci's Shelter and speak with her", ALIAS_CLARA),
    (30, "Pick up the intact transmitter tube inside the shelter", ALIAS_VALVULA_CLARA),
    (35, "Pick up the warm ornament bulb inside the shelter", ALIAS_BOMBILLA_CLARA),
    (40, "Repair Clara's ham radio with the tube", ALIAS_RADIO_CLARA),
    (45, "Place the warm ornament bulb on Clara's tree", ALIAS_TREE_CLARA),
    (48, "Broadcast her mother's tape from Clara's ham radio", ALIAS_RADIO_CLARA),
    (50, "Talk to Clara about the reply signal (106.3 MHz)", ALIAS_CLARA),
    (60, "Follow \"Northern Melody (106.3 MHz)\" to Winter Clearing in the northwestern hills", ALIAS_SANTA),
    (70, "Speak with the stranger in the red coat beside the campfire", ALIAS_SANTA),
    (100, "Spark 1: Visit the roadside stand to the west and speak with Thomas", ALIAS_TOMAS),
    (110, "Spark 1: Repair Thomas's broken water pump", ALIAS_BOMB_TOMAS),
    (120, "Spark 1: Tell Nicholas Thomas's story", ALIAS_SANTA),
    (130, "Spark 1: Place Thomas's gift inside his roadside cooler", ALIAS_COOLER_TOMAS),
    (140, "Spark 2: Visit the lonely workshop southwest of the clearing", ALIAS_MATEO),
    (150, "Spark 2: Search for the intact wind-up mechanism in the abandoned camp northeast of the workshop", ALIAS_MECANISMO_MATEO),
    (155, "Spark 2: Deliver the wind-up mechanism to Matthew", ALIAS_MATEO),
    (160, "Spark 2: Tell Nicholas Matthew's story", ALIAS_SANTA),
    (180, "Meet Nicholas at Winter Clearing", ALIAS_SANTA),
    (190, "Walk with Nicholas to the southwestern overpass (Midnight Truce)", ALIAS_CALEB),
    (195, "Speak with Caleb at the western raider camp", ALIAS_CALEB),
    (196, "Speak with Martha at the eastern caravan camp", ALIAS_MARTA),
    (200, "Mediate between both camps to forge a peaceful truce (or ring the Bell)", None),
    (220, "Speak with Nicholas beside the truce fire", ALIAS_SANTA),
    (230, "Notify Clara Buci in her shelter and head to Diamond City", ALIAS_CLARA),
    (240, "Enter Diamond City and approach the market tree", ALIAS_SANTA),
    (250, "Speak with Clara Buci beside the Diamond City tree", ALIAS_CLARA),
    (260, "Claim Nicholas's final gift beside the tree", ALIAS_SANTA),
    (280, "Return to Diamond City later to see Nicholas's legacy", None),
]

# Deterministic FormID allocation for DIAL/INFO (>= 0x01000900, skipping 0x01000AF0..0x01000FFF)
_NEXT_FID = 0x01000900


def _alloc_fid() -> int:
    global _NEXT_FID
    if _NEXT_FID == 0x01000AF0:
        _NEXT_FID = 0x01001000
    val = _NEXT_FID
    _NEXT_FID += 1
    return val


def _make_gree(npc_fid, conds, nam0_phase, responses, tsce_fid=None, intv_phase=None, tiqs_stage=None):
    return {
        "info_fid": _alloc_fid(),
        "prev_fid": 0,
        "npc_base_fid": npc_fid,
        "conds": conds,
        "nam0_phase": nam0_phase,
        "responses": responses,
        "tsce_fid": tsce_fid,
        "intv_phase": intv_phase,
        "tiqs_stage": tiqs_stage,
    }


def _make_var(p_sub, rnam, n_responses, loop_phase, tiqs_stage=None, conds=None):
    res = {
        "p_info": _alloc_fid(),
        "n_info": _alloc_fid(),
        "p_sub": p_sub,
        "rnam": rnam,
        "n_responses": n_responses,
        "loop_phase": loop_phase,
        "conds": list(conds or []),
    }
    if tiqs_stage is not None:
        res["tiqs_stage"] = tiqs_stage
    return res


def _make_opt(p_sub, rnam, n_responses, loop_phase, tiqs_stage=None, conds=None):
    v = _make_var(p_sub, rnam, n_responses, loop_phase, tiqs_stage=tiqs_stage, conds=conds)
    return {
        "p_dial": _alloc_fid(),
        "n_dial": _alloc_fid(),
        "variants": [v],
    }


def _make_slot(variants):
    assert len(variants) >= 1
    return {
        "p_dial": _alloc_fid(),
        "n_dial": _alloc_fid(),
        "variants": list(variants),
    }


# ==============================================================================
# GREE GREETINGS -- Complete [0, inf) partition per NPC (evaluated top -> bottom)
# ==============================================================================
GREETING_INFOS = [
    # --- 1. CLARA BUCI ---
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 260.0)],
        "",
        [("I still stare at all the garlands around the square every night and can't believe it. Thank you for not laughing at an old story.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 250.0), ("stage", OP_LT, 260.0)],
        "",
        [("Nicholas says he is keeping the last package for you beside the tree. Talk to him before he leaves.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 240.0), ("stage", OP_LT, 250.0)],
        "PH_CFIN_0",
        [("Look at the whole market! I have never seen this many lights shining across Diamond City.", "")],
        tsce_fid=FID_SCEN_CLARA_FINDC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 235.0), ("stage", OP_LT, 240.0)],
        "",
        [("I already packed my things. I'll meet you by the Diamond City market tree.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
        "PH_CAV_0",
        [("You're back... Did something happen out there? I thought that broadcast had vanished for good.", "")],
        tsce_fid=FID_SCEN_CLARA_AVISODC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 50.0), ("stage", OP_LT, 230.0)],
        "",
        [("Be careful tracking that 106.3 MHz signal. I'll wait right here in case you find out who answered us.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
        "PH_CRESP_B0",
        [("Wait, don't move! Do you hear that on the receiver? Someone is answering on another frequency...", "")],
        tsce_fid=FID_SCEN_CLARA_RESPUESTA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 30.0), ("stage", OP_LT, 40.0)],
        "",
        [("Only static remained when the tape ended... Still, the light on the tree looked lovely for a moment.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 10.0), ("stage", OP_LT, 30.0)],
        "PH_CPREP_HUB",
        [("Still here. How are the transmitter and the little tree coming along?", "")],
        tsce_fid=FID_SCEN_CLARA_PREP,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_LT, 10.0)],
        "PH_CINT_B0",
        [("Hey... easy, I'm unarmed. Did you really follow my signal all the way down here? I'm Clara Buci.", "")],
        tsce_fid=FID_SCEN_CLARA_INTRO,
        intv_phase=0,
    ),

    # --- 2. NICHOLAS / SANTA ---
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 260.0)],
        "",
        [("Keep that lantern close when the cold bites again, traveler. We'll cross paths wherever a light needs tending.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 240.0), ("stage", OP_LT, 260.0)],
        "PH_SFIN_0",
        [("Look at them all beneath the market lights. There is still one last package left in the sack before I go.", "")],
        tsce_fid=FID_SCEN_SANTA_FINDC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 220.0), ("stage", OP_LT, 240.0)],
        "",
        [("I'll meet you at dusk beside the tree in Diamond City. Don't forget to let Clara Buci know first.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 190.0), ("stage", OP_LT, 220.0)],
        "PH_STREG_HUB",
        [("Stay calm and offer a hand before reaching for iron. Tonight nobody here needs to bleed.", "")],
        tsce_fid=FID_SCEN_SANTA_TREGUA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 180.0), ("stage", OP_LT, 190.0)],
        "",
        [("Let's head toward the southwestern overpass. There isn't much time before night falls over that caravan.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0)],
        "PH_SCHIS_HUB",
        [("The fire is still burning, traveler. What have you seen out there in the Commonwealth?", "")],
        tsce_fid=FID_SCEN_SANTA_CHISPAS,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_LT, 80.0)],
        "PH_SINT_B0",
        [("You can lower your weapon, traveler. Up here you'll only find an old man by a fire staring at a map he barely recognizes anymore.", "")],
        tsce_fid=FID_SCEN_SANTA_INTRO,
        intv_phase=0,
    ),

    # --- 3. THOMAS (Spark 1 -- strict disjoint partition) ---
    _make_gree(
        FID_NPC_TOMAS,
        [("glob", OP_EQ, 4.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("This scarf and thermos turned up inside the cooler without a note... Thank you, whichever angel passed by.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("glob", OP_GE, 2.0, FID_GLOB_CHISPA1_STATE), ("glob", OP_LT, 4.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("The pump is drawing clean water like before. Thanks for lending a hand without asking a thing; tell your friend in the clearing when you head back.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "PH_TOM_B0",
        [("Don't step too close if the face bothers you... If you came for water from the cooler, I'm afraid the pump's been broken for two days.", "")],
        tsce_fid=FID_SCEN_TOMAS_INTRO,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_LT, 80.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("Evenin', traveler. If you're thirsty, take a bottle from the cooler; once the pump works again I'll keep it stocked.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_GE, 180.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("Evenin', traveler. If you're thirsty, take a bottle from the cooler; once the pump works again I'll keep it stocked.", "")],
    ),

    # --- 4. MATTHEW (Spark 2 -- strict disjoint partition) ---
    _make_gree(
        FID_NPC_MATEO,
        [("glob", OP_GE, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("The music box plays clear again. Tell your friend in the red coat never to stop remembering that tune.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 0.0, FID_GLOB_CHISPA2_STATE)],
        "PH_MAT_B0",
        [("Folks usually walk in expecting ammo and end up staring at stitched bears and busted toys. Come on in and take a look.", "")],
        tsce_fid=FID_SCEN_MATEO_INTRO,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 1.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("The abandoned scavenger camp sits a short ways northeast of the workshop, beside a lantern and an old table. Bring me that intact wind-up mechanism as soon as you find it.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 2.0, FID_GLOB_CHISPA2_STATE)],
        "PH_MAT_ENT_B0",
        [("You made it back! Tell me you managed to salvage that intact wind-up mechanism for the star box.", "")],
        tsce_fid=FID_SCEN_MATEO_ENTREGA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_LT, 80.0), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("I'm just an old tinkerer patching up old toys, traveler. Safe roads to you.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 180.0), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("I'm just an old tinkerer patching up old toys, traveler. Safe roads to you.", "")],
    ),

    # --- 5. CALEB (Spark 3) ---
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_GE, 210.0)],
        "",
        [("Just for tonight, the rifles stay on the ground. The kid's already warming up with those meds.", "")],
    ),
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_LT, 210.0), ("glob", OP_GE, 1.0, FID_GLOB_PROVISIONS_GIVEN)],
        "",
        [("The kid's already taking the antibiotics in the tent. Head east to Martha's caravan and tell her we've lowered our guns.", "")],
    ),
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_LT, 210.0), ("glob", OP_EQ, 0.0, FID_GLOB_PROVISIONS_GIVEN)],
        "PH_CAL_B0",
        [("Not one step closer! What kind of trick is walking up here with an old man in a red coat and empty hands?", "")],
        tsce_fid=FID_SCEN_CALEB_TREGUA,
        intv_phase=0,
    ),

    # --- 6. MARTHA (Spark 3) ---
    _make_gree(
        FID_NPC_MARTA,
        [("stage", OP_GE, 210.0)],
        "",
        [("Come dawn we move out for Diamond City. Who would have guessed we'd share a campfire with raiders.", "")],
    ),
    _make_gree(
        FID_NPC_MARTA,
        [("stage", OP_LT, 210.0)],
        "PH_MAR_B0",
        [("Those are raiders! If we drop our shotguns for even one second they'll strip the wagon clean before midnight.", "")],
        tsce_fid=FID_SCEN_MARTA_TREGUA,
        intv_phase=0,
    ),
]

for _i in range(1, len(GREETING_INFOS)):
    GREETING_INFOS[_i]["prev_fid"] = GREETING_INFOS[_i - 1]["info_fid"]


# ==============================================================================
# 14 ISOLATED EDG SCENES (Every SCEN ends in empty PH_EXIT)
# ==============================================================================
SCENE_DEFINITIONS = [
    # --------------------------------------------------------------------------
    # SCENE 1 -- NEY_Scen_Clara_Intro (Stage < 10, 3 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_INTRO,
        "edid": "NEY_Scen_Clara_Intro",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CINT_B0", "PH_CINT_B1", "PH_CINT_B2", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Discovery (zero spoilers: no nicholas/santa/bulb)
                "options": [
                    _make_opt(
                        "I picked up your signal on 104.7 MHz nearby. Do you need help, or why were you broadcasting from a cellar?",
                        "Why were you broadcasting?",
                        [(
                            "I'm just glad you're not a raider... I've been trying for weeks to get this old transmitter running. "
                            "It isn't a normal distress call - I was reaching out for something specific, a story from when I was a little girl.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "I see a bare tree in the corner and a bench covered in wires. Are you setting up some kind of shop down here?",
                        "What's with that tree?",
                        [(
                            "I wish it were that practical. I'm trying to recreate a memory my mother left me before she died. "
                            "In a place as dark as this it sounds foolish... yet I had to try once.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "It looks like a quiet shelter, well hidden too. Have you been living down here alone for long?",
                        "Do you live here alone?",
                        [(
                            "Ever since I lost my mother out on the roads. I don't own much - just an old radio, her notes, "
                            "and these four walls - but nobody bothers me down here.",
                            "",
                        )],
                        loop_phase=(0, "PH_CINT_B0"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "I was just scouting the area. Talk to you soon, Clara.",
                        "I'll be right back.",
                        [("All right... If you wander around down here, don't touch the wires on the desk.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- Story and parts
                "options": [
                    _make_opt(
                        "What story did your mother tell you, exactly? I'm curious what you're hoping to reach with that radio.",
                        "Tell me that story.",
                        [(
                            "She told me that if winter ever grew too dark, I should light a glow on a branch that never "
                            "lost its color and send our song out over the air. That way an old traveler in a red coat "
                            "- Santa Claus, she called him - would know how to find us and bring lots of gifts. "
                            "I know it sounds like a child's bedtime tale, yet I still have her tape.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "I've walked a lot of miles across the Commonwealth, Clara. Out here nobody answers a song over the radio.",
                        "It's just a bedtime story.",
                        [(
                            "I know that better than anyone. I don't expect a sleigh dropping out of the sky... I just need "
                            "to hear my mother's tape go out through that antenna once and see that light shining, even if nobody replies.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "If you really want to get the rig running to try that tape, tell me exactly what parts you're missing.",
                        "What parts do you need?",
                        [(
                            "The radio's transmitter tube burned out, and the little tree needs a light bulb that won't blow "
                            "the second we plug it in. I stashed some spares on the table in the back of the cellar, "
                            "but my nerves got the better of me and I never managed to wire them up.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Let me think it over for a moment, Clara. I'll be back.",
                        "Let's talk shortly.",
                        [("I'll be right here. Not going anywhere.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 3,
                "phase_idx": 2,  # Beat 2 -- Commitment
                "options": [
                    _make_opt(
                        "What's recorded on that tape you keep so carefully?",
                        "What did your mother record?",
                        [(
                            "Her voice saying goodbye to me... and an old Christmas tune she used to hum at bedtime. "
                            "I left the transcript and her story on the radio desk if you want to read them.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "How did you find the tree and spare parts to build this corner down in a cellar?",
                        "About your shelter...",
                        [(
                            "Scavenging whatever survived in old warehouses before winter hit. My mother always said "
                            "keeping one green branch means refusing to give up.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Count me in. I'll grab the tube and bulb from the back table, fix the radio, and light the tree.",
                        "I'll help set it up.",
                        [(
                            "Thank you for not laughing at me. Both parts should be sitting on that table in the back; "
                            "once the radio works and the bulb glows, play my mother's tape.",
                            "",
                        )],
                        loop_phase=(3, "PH_EXIT"),
                        tiqs_stage=10,
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "I'll get on it shortly or check back in a minute.",
                        "I'll be right back.",
                        [("Waiting right here.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 2 -- NEY_Scen_Clara_Prep (Stage 10..29, CTDA Hub + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_PREP,
        "edid": "NEY_Scen_Clara_Prep",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CPREP_HUB", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_slot([
                        _make_var(
                            "I can't find the tube for the ham radio. Where did you say you put it?",
                            "Where's the tube?",
                            [("On the spare parts table against the back wall of the cellar. Grab it and slot it right into the radio.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("item", OP_EQ, 0.0, FID_MISC_VALVULA)],
                        ),
                        _make_var(
                            "I have the tube in hand. Do I just walk up to the radio?",
                            "How do I fix the radio?",
                            [("Yes, step up to the ham radio on my desk and swap it in. Once it's fixed, we'll only need the tree lit to broadcast.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("item", OP_GE, 1.0, FID_MISC_VALVULA)],
                        ),
                        _make_var(
                            "The radio is humming smoothly now. Should I play the tape or is something missing?",
                            "Broadcast the tape now?",
                            [("Wait! We still need to light the little tree in the corner with its bulb. Without a warm glow beside the tape, my mother's ritual wouldn't be complete.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                        _make_var(
                            "The radio is fixed and the tree is glowing. Are we ready to broadcast the tape?",
                            "Ready to broadcast?",
                            [("Yes, please. Walk up to the ham radio and hit transmit whenever you're ready.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                    ]),
                    _make_slot([
                        _make_var(
                            "Where is the light bulb for the tree? I don't want to grab the wrong thing.",
                            "Where's the bulb?",
                            [("Right next to the tube on the back spare parts table. Pick it up and take it to the little tree in the corner.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT), ("item", OP_EQ, 0.0, FID_MISC_BOMBILLA)],
                        ),
                        _make_var(
                            "I've got the bulb with me. Do I attach it straight onto the tree?",
                            "Where do I put the bulb?",
                            [("Yes, mount it right among the branches of the little tree in the corner. You'll see how much it changes the cellar.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT), ("item", OP_GE, 1.0, FID_MISC_BOMBILLA)],
                        ),
                        _make_var(
                            "It's been ages since I saw a tree lit up like that down here. Changes the whole room.",
                            "The tree lights up the cellar.",
                            [("Doesn't it? For one second it almost feels like the world outside isn't all ruins.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                    ]),
                    _make_opt(
                        "Did your mother ever truly think someone might hear this tape one day?",
                        "About your mother...",
                        [("She used to say what mattered wasn't knowing who was listening, just daring to light a small spark even when you feel completely alone.", "")],
                        loop_phase=(0, "PH_CPREP_HUB"),
                        conds=[("stage", OP_LT, 30.0)],
                    ),
                    _make_opt(
                        "Let's get to it. Back in a second.",
                        "I'll finish setting up.",
                        [("I'll watch from here, traveler.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 3 -- NEY_Scen_Clara_Respuesta (Stage 40..59, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_RESPUESTA,
        "edid": "NEY_Scen_Clara_Respuesta",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CRESP_B0", "PH_CRESP_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Wonder without spoilers (no nicholas)
                "options": [
                    _make_opt(
                        "Hold on... that reply melody on 106.3 MHz started right after our tape cut off. Any idea who could be broadcasting from the hills?",
                        "Who's on 106.3 MHz?",
                        [(
                            "I've never heard that frequency in my life! And it isn't some random looping tape... "
                            "it cut in the instant my mother's voice ended. It's coming from a specific spot northwest of here.",
                            "",
                        )],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Don't get your hopes up too fast, Clara. The Wasteland is full of old distress beacons or raider traps looping music.",
                        "It might be a trap.",
                        [(
                            "I know, and that's exactly why I'm scared to go up there alone... yet the signal is clean and warm. "
                            "If someone out there actually answered us, I can't spend the rest of my life wondering.",
                            "",
                        )],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "My Pip-Boy locked onto 106.3 MHz too. I can triangulate the signal strength the exact same way I found your shelter.",
                        "My Pip-Boy has the bearing.",
                        [("Then the answer is up there somewhere, in a clearing among the northwestern hills.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Let me check the frequency on my Pip-Boy for a second.",
                        "Talk in a moment.",
                        [("Let me know before you head out if you decide to look.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- Realistic decision to go investigate
                "options": [
                    _make_opt(
                        "If by some wild chance there really is a man in a red coat waiting by that antenna... what should I tell him?",
                        "What if it's from the story?",
                        [("Tell him Clara Buci kept lighting the tree every winter. Keep your eyes open out there, traveler.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Whoever has working radio gear in these hills can't be too far. Ever hear rumors of another operator nearby?",
                        "Another ham operator?",
                        [("Never on this band. If someone fired up a station just to answer us, they must be new here or camped way up high.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Don't go up alone: I'll head into the northwestern hills and find out who's playing that tune on 106.3 MHz. Stay safe down here.",
                        "I'll go check it out.",
                        [(
                            "Thank you, truly. Whether it's some lonely old radio operator or what's left of an old relay tower, "
                            "come tell me what you find.",
                            "",
                        )],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=50,
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "I'll head out as soon as I check my gear.",
                        "Heading out soon.",
                        [("Be very careful up in the hills.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 4 -- NEY_Scen_Santa_Intro (Stage < 80, 3 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_SANTA_INTRO,
        "edid": "NEY_Scen_Santa_Intro",
        "actor_idx": ALIAS_SANTA,
        "phases": ["PH_SINT_B0", "PH_SINT_B1", "PH_SINT_B2", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Stranger (no nicholas/the list/thomas/matthew)
                "options": [
                    _make_opt(
                        "I followed that 106.3 MHz tune from a cellar nearby. Who are you, and why did you answer a stranger's tape?",
                        "Who are you and why here?",
                        [(
                            "They call me Nicholas... though centuries ago folks gave me longer names. I felt one small light "
                            "flicker on in the mud and heard an old song cross the airwaves. Somebody had to answer it, "
                            "even if this world no longer feels made for me.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "That red coat, the beard... I've seen plenty of strange sights in the Commonwealth, never a man dressed like this by a campfire. What are you reading at that table?",
                        "How did you end up here?",
                        [(
                            "My name is Nicholas. And this is a ledger far too old for this soil. Ever since the bombs fell "
                            "I've watched this world, unsure where I belong anymore. Tonight I finally heard a clear call... "
                            "yet I still don't know if I can open this sack.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "The girl who broadcast the tape on 104.7 MHz sent me - Clara Buci. She just wanted to know if whoever replied was trouble or a friend.",
                        "Clara sent me.",
                        [(
                            "I am Nicholas, my friend, and there is no danger beside this fire. Pull up a seat if the cold "
                            "caught you. Still, before I promise Clara anything, I have a reckoning to settle with myself.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Give me a minute by the fire to catch my breath.",
                        "Just looking around.",
                        [("The fire isn't going anywhere, traveler.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- The doubt and The Wasteland List
                "options": [
                    _make_opt(
                        "If you came all the way out here for Clara, what's stopping you now? What's in that book weighing on you?",
                        "Why doubt opening your sack?",
                        [(
                            "It's called The Wasteland List. Back in 2076 dividing the world into Good and Bad was easy: food "
                            "was plentiful and laws stood tall. Today I watch people steal tin cans to keep from starving and "
                            "clutch rifles out of sheer panic. If I apply my old rules here, I have to cross out the whole world "
                            "and leave the sack tied shut forever.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Out here the folks who survive learn to suspect everyone first, Nicholas. People do awful things just to see another sunrise.",
                        "The Wasteland isn't gentle.",
                        [(
                            "I know, and I don't blame them for fighting to stay alive. Yet Christmas was never about pretending "
                            "the world is spotless: it's about knowing whether among all these ashes anyone still gives when they "
                            "barely have anything left.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Clara lit her little tree knowing full well what kind of world she lives in. She wasn't asking for perfection - just one spark proving it's still worth hoping for something good.",
                        "Clara believed without proof.",
                        [(
                            "That's right where you disarm me, traveler... I need to see with my own eyes whether those sparks "
                            "truly exist down here, or if Clara is the last ember fading out.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Let me take all of this in for a moment.",
                        "I need a moment to think.",
                        [("I'll wait right here by the fire.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 3,
                "phase_idx": 2,  # Beat 2 -- The Sparks assignment
                "options": [
                    _make_opt(
                        "A handbell out in the Commonwealth? How is that going to help me?",
                        "What is the Bell for?",
                        [(
                            "When tempers are about to flare into an argument or a firefight, ring it once. "
                            "Its calm chime settles nearby hostility for a few moments so words have a chance.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "If you really are the man from the old stories... how have all these winters treated you?",
                        "Are you really Santa?",
                        [(
                            "Winters wear on everyone, my friend. What keeps us standing isn't magic - it's every time "
                            "someone chooses to reach out a hand when nobody is watching.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Don't sit staring at a ledger from last century, Nicholas. Tell me where to find real proof and I'll bring you facts, not speeches.",
                        "I'll prove there's good left.",
                        [(
                            "Take my notes and this Truce Bell. It isn't for harming anyone - only a reminder that folks can always "
                            "talk for a few seconds before pulling a trigger. West of here near a crossroads, someone leaves clean "
                            "water out at dawn expecting no thanks; to the southwest, an old man mends broken toys out in the scrapyard. "
                            "Learn their stories and bring them back to the fire.",
                            "",
                        )],
                        loop_phase=(3, "PH_EXIT"),
                        tiqs_stage=80,
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Give me a moment before I head down the trail.",
                        "I'll be right back.",
                        [("Whenever you're ready, traveler.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 5 -- NEY_Scen_Santa_Chispas (Stage 80..179, CTDA Hub + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_SANTA_CHISPAS,
        "edid": "NEY_Scen_Santa_Chispas",
        "actor_idx": ALIAS_SANTA,
        "phases": ["PH_SCHIS_HUB", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    # PTOP -- West Branch / Thomas
                    _make_slot([
                        _make_var(
                            "What do you actually know about the traveler out west who shares clean water?",
                            "About the western crossroads",
                            [("Only what caravan runners whisper - he camps by a crossroads west of here, south of Oberland. Go see what he offers and find out why he does it.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "I met Thomas, a ghoul who gives free water to anyone passing through without caps... but his hand pump is broken.",
                            "I met Thomas (Spark 1)",
                            [("A ghoul whom half the world won't even look in the eye, yet he still leaves clean water for strangers... Help him fix that pump so he doesn't have to ration his own supply, then come back to me.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 1.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "Thomas has his water pump working again. Says he doesn't expect even a thank-you for sharing.",
                            "Pump repaired (Spark 1)",
                            [("Giving when you have nothing to spare outweighs all the charity of wealth. Take this knitted scarf and warm thermos from my sack; leave them inside his cooler quietly, without hurting his pride.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            tiqs_stage=120,
                            conds=[("glob", OP_EQ, 2.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "Where exactly should I leave the scarf and thermos for Thomas?",
                            "Where do I leave the gift?",
                            [("Inside the free roadside cooler beside his stand, so he doesn't feel indebted to anyone.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 3.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "I slipped the scarf and thermos into Thomas's cooler without him seeing me.",
                            "Gift delivered to Thomas",
                            [("That is how sparks like these are tended - quietly. One fewer mark on the cold side of my book.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 4.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                    ]),
                    # NTOP -- Southwest Branch / Matthew
                    _make_slot([
                        _make_var(
                            "Where is that toy workshop to the southwest?",
                            "About the southwest workshop",
                            [("Further southwest along the rail line, tucked among old scrap. Someone out there still repairs dolls and clockwork without charging a cap.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "A clockmaker named Matthew mends broken toys for caravan kids. He's missing an intact wind-up mechanism for a music box.",
                            "I met Matthew (Spark 2)",
                            [("As long as someone still patches together something lovely amidst all that rust, the world hasn't surrendered. Find an intact mechanism near his workshop and help him finish it.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CHISPA2_STATE), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Matthew fixed the starlight music box with an intact wind-up mechanism. It plays crystal clear again and he asked me to tell you.",
                            "Music box fixed (Spark 2)",
                            [("Surviving keeps the body breathing, traveler, yet protecting beauty is what keeps a soul alive. That music box already has an owner: it will be our gift for Clara Buci once we finish here.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            tiqs_stage=170,
                            conds=[("glob", OP_EQ, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Clara is going to love that starlight music box.",
                            "Clara's gift is ready",
                            [("And it will carry Matthew's whole story inside its spring.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 4.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                    ]),
                    # NETO -- 3rd Spark Branch (locked until ChispasDone == 2)
                    _make_slot([
                        _make_var(
                            "Do you think what I've seen already is enough to prove hope is still alive?",
                            "Are these sparks enough?",
                            [("Don't rush, traveler. You still need to look into one of the two stories in my notes before we open the sack for good.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_LT, 2.0, FID_GLOB_CHISPAS_DONE)],
                        ),
                        _make_var(
                            "Both Thomas and Matthew prove real kindness still exists in quiet corners. Is that enough to open your sack?",
                            "Ready for Spark 3",
                            [(
                                "Those two lights steady my pulse... yet the hardest test remains. To the southwest, starving raiders "
                                "have a caravan cornered on an overpass. Take these warm supplies and medicine from my sack; "
                                "I'll walk there unarmed beside you to prove even bitter enemies can lower their guns for one night.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=180,
                            conds=[("glob", OP_GE, 2.0, FID_GLOB_CHISPAS_DONE)],
                        ),
                    ]),
                    _make_opt(
                        "I'll check back as soon as I learn more out on the roads.",
                        "Back to exploring.",
                        [("You'll find me right here by the fire.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 6 -- NEY_Scen_Tomas_Intro (Stage 80..179 with Chispa1State < 2, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_TOMAS_INTRO,
        "edid": "NEY_Scen_Tomas_Intro",
        "actor_idx": ALIAS_TOMAS,
        "phases": ["PH_TOM_B0", "PH_TOM_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Signs and meeting
                "options": [
                    _make_opt(
                        "I read the sign on your stand and the note by the cooler. If you're Thomas, why give clean water away to strangers out here?",
                        "I saw your water signs.",
                        [(
                            "Because somebody has to, even if the hand holding the pitcher belongs to a ghoul half the world "
                            "crosses the street to avoid. If a traveler doesn't go thirsty today, maybe tomorrow they won't "
                            "pull a trigger quite so fast.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "I didn't expect such a neat stand out at this crossroads. Don't raiders or caravans give you trouble?",
                        "How do you manage out here?",
                        [(
                            "Folks used to squint at me suspiciously, yet a clean drink at the right moment softens even the most "
                            "hardened wanderer. While the pump was drawing, there was always a cold bottle in the cooler for "
                            "anyone arriving without a single cap.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "That sign reads \"no questions, no debts.\" Do you really never charge for the water in the cooler?",
                        "Not even one cap?",
                        [(
                            "Folks who can pay or trade something useful settle up at the counter. Folks who stumble up parched "
                            "with empty pockets open the cooler and keep walking.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "Just passing by to check out the stand. Take care, Thomas.",
                        "Good day, Thomas.",
                        [("Safe roads, traveler.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- Broken pump
                "options": [
                    _make_opt(
                        "What part or jam broke on the hand pump?",
                        "What broke on the pump?",
                        [("The upper piston seized from rust and blew its pressure seal. With steady hands it can be stripped down and primed again in a minute.", "")],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "Did you try asking any traders passing Oberland for help fixing it?",
                        "Nobody helped you?",
                        [("Most hurry right past when they spot a ghoul by the road. I don't hold it against them, though I sure miss hearing water run.", "")],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "If it's just the hand pump, let me take a look. I know how to fix old piping.",
                        "I'll fix your pump.",
                        [("You'd really do that without asking caps for it? It's right there beside me by the barrels. Soon as water flows again, I'll fill the cooler straight away.", "")],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=100,
                    ),
                    _make_opt(
                        "I'll swing back to check that pump later, Thomas.",
                        "Be right back.",
                        [("I'll be right here by the counter.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 7 -- NEY_Scen_Mateo_Intro (Stage 80..179 with Chispa2State == 0, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_MATEO_INTRO,
        "edid": "NEY_Scen_Mateo_Intro",
        "actor_idx": ALIAS_MATEO,
        "phases": ["PH_MAT_B0", "PH_MAT_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Introduction (zero spoilers: no music box/mechanism/spring/stars)
                "options": [
                    _make_opt(
                        "Not every day you see a workshop full of teddy bears and toy cars out in the Commonwealth. Are you Matthew? Who do you fix them for?",
                        "Who are the toys for?",
                        [(
                            "Yes, I'm Matthew. I mend them for kids who grow up thinking the world is nothing but rust and fear. "
                            "Still, I've been stuck for days on the most special piece: an old star-painted music box with a "
                            "snapped wind-up mechanism.",
                            "",
                        )],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "Nicholas told me about you. Said you leave mended toys near the caravans at daybreak.",
                        "Nicholas told me about you.",
                        [(
                            "That man in the red coat has been talking about me? Sharp eyes he's got. Nearly every toy is done, "
                            "except an old star-painted music box: its wind-up mechanism is broken and I can't make it turn.",
                            "",
                        )],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "Where do you find thread, paint, and tiny gears among all these ruins?",
                        "Where do you get parts?",
                        [(
                            "From old alarm clocks, tape decks, and odds and ends everybody else tosses aside. "
                            "Almost anything can be fixed if you bring patience and steady hands.",
                            "",
                        )],
                        loop_phase=(0, "PH_MAT_B0"),
                    ),
                    _make_opt(
                        "Keep at your work, Matthew. Talk soon.",
                        "Just looking around.",
                        [("Watch your step out there, traveler.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- The music box and camp assignment
                "options": [
                    _make_opt(
                        "What tune does that starlight music box play when it turns properly?",
                        "What song does it play?",
                        [("A very old lullaby about quiet nights beneath the stars. God willing it'll play all the way through tonight.", "")],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "Did you have a specific child in mind for that starlight box?",
                        "Does it have an owner?",
                        [("Not yet... Feels like it's waiting for someone who never quite lost the habit of looking up at the sky.", "")],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "I can track down an intact wind-up mechanism for you. Where around here should I look?",
                        "I'll find the mechanism.",
                        [(
                            "Follow the ridge a short ways northeast of the workshop to a small abandoned scavenger camp; you'll spot a lit "
                            "lantern sitting on an old table. There used to be an antique alarm clock there with its spring intact, and I can't "
                            "leave the workshop unattended with all these toys out.",
                            "",
                        )],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=140,
                    ),
                    _make_opt(
                        "I can't wander off right now, Matthew. I'll come back later.",
                        "Talk to you later.",
                        [("No rush, traveler. The star box isn't going anywhere.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 7b -- NEY_Scen_Mateo_Entrega (Stage 80..179 with Chispa2State == 2, Turn-in)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_MATEO_ENTREGA,
        "edid": "NEY_Scen_Mateo_Entrega",
        "actor_idx": ALIAS_MATEO,
        "phases": ["PH_MAT_ENT_B0", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Turn-in after picking up mechanism
                "options": [
                    _make_slot([
                        _make_var(
                            "Here is the intact wind-up mechanism from the abandoned camp. Try fitting it into the box.",
                            "Here's the mechanism.",
                            [(
                                "Fits to the millimeter! Listen to it chime again... What a pure melody. Take it with you and carry "
                                "this story back to that friend of yours looking for good in the Wasteland; he'll know who it belongs to.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=160,
                            conds=[("item", OP_GE, 1.0, FID_MISC_MECANISMO)],
                        ),
                    ]),
                    _make_opt(
                        "What tune did you say that starlight box plays?",
                        "What song does it play?",
                        [("A very old lullaby about quiet nights beneath the stars. You'll hear how sweet it sounds the second we wind it up.", "")],
                        loop_phase=(0, "PH_MAT_ENT_B0"),
                    ),
                    _make_opt(
                        "Who did you mean to give this box to once it played again?",
                        "Who is it for?",
                        [("No name on it yet... Feels like it's waiting for someone who never quite lost the habit of looking up at the sky.", "")],
                        loop_phase=(0, "PH_MAT_ENT_B0"),
                    ),
                    _make_opt(
                        "Give me a second before handing it over, Matthew.",
                        "One moment.",
                        [("Waiting right here with my tweezers ready.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 8 -- NEY_Scen_Caleb_Tregua (Stage < 210, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CALEB_TREGUA,
        "edid": "NEY_Scen_Caleb_Tregua",
        "actor_idx": ALIAS_CALEB,
        "phases": ["PH_CAL_B0", "PH_CAL_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 -- Tension & reveal (no prior mention of fever)
                "options": [
                    _make_opt(
                        "Look at our hands, Caleb: neither the old man nor I raised a weapon. What's really going on to leave you cornered like this?",
                        "Nicholas is unarmed.",
                        [(
                            "What's going on? We haven't had a decent bite to eat in four days, and one of my boys is burning up "
                            "back there in the tent. If we don't get food and medicine before daybreak, he won't make it through "
                            "tonight. That's why we're aiming at that caravan!",
                            "",
                        )],
                        loop_phase=(1, "PH_CAL_B1"),
                        tiqs_stage=202,
                    ),
                    _make_opt(
                        "If you open fire on that wagon, both sides drop in the same dirt. Talk to me before squeezing the trigger.",
                        "Shooting kills everyone.",
                        [(
                            "Talking doesn't break a kid's sickness or fill an empty gut! Give me one reason I should trust you "
                            "or those caravan folks.",
                            "",
                        )],
                        loop_phase=(1, "PH_CAL_B1"),
                        tiqs_stage=202,
                    ),
                    _make_opt(
                        "How many of you are up on this overpass, and who's calling the shots?",
                        "Who's with you?",
                        [("I answer for my crew, and we're folks who haven't seen a hot meal in days. Don't take one step closer to the fire.", "")],
                        loop_phase=(0, "PH_CAL_B0"),
                    ),
                    _make_opt(
                        "Hold steady a second - let me see what everybody here actually needs.",
                        "Stay put.",
                        [("No sudden moves. We're right on the edge.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- Listen first, then medicine or mediation
                "options": [
                    _make_slot([
                        _make_var(
                            "I already spoke with Martha at the eastern caravan: she'll share clean water if you lower your guns, and I brought Nicholas's medicine for your kid.",
                            "Martha agreed + give meds.",
                            [("Clean water and antibiotics without asking a damn thing in return? Boys, drop the rifles right now. Nobody touches that caravan tonight.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_MARTA_HEARD), ("item", OP_GE, 1.0, FID_MISC_PROVISIONES)],
                        ),
                        _make_var(
                            "Nicholas packed hot food and antibiotics for exactly this. Get them to the kid in the tent now; then I'll walk east and talk Martha down.",
                            "Give medicine to the kid now.",
                            [(
                                "You're handing over antibiotics asking nothing back? Thank you... I'm taking them straight to the kid's tent. "
                                "Still, no deal closes until you convince Martha over at the eastern caravan not to shoot us.",
                                "",
                            )],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=206,
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_MARTA_HEARD), ("item", OP_GE, 1.0, FID_MISC_PROVISIONES)],
                        ),
                        _make_var(
                            "How's the boy holding up inside that tent?",
                            "How's the kid doing?",
                            [("Shivering inside his sleeping bag... Without clean water and medicine he won't last till sunrise.", "")],
                            loop_phase=(1, "PH_CAL_B1"),
                            conds=[("item", OP_EQ, 0.0, FID_MISC_PROVISIONES)],
                        ),
                    ]),
                    _make_slot([
                        _make_var(
                            "I just came from Martha's caravan to the east: she agrees to share clean water and the fire till dawn if you leave her wagon alone.",
                            "Martha agrees to share water.",
                            [("That caravan would really share water without a trick...? Alright: drop the rifles, boys. One night of truce around the fire until sunrise.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_MARTA_HEARD)],
                        ),
                        _make_var(
                            "Keep your rifles lowered for a few minutes - I'll cross over to the eastern camp and speak with the caravan leader.",
                            "I'll talk to Martha.",
                            [("Make it fast. Night's closing in and the kid's fever climbs every hour.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_MARTA_HEARD)],
                        ),
                    ]),
                    _make_opt(
                        "Why trust talking to me at all if you've been cornered out here for days?",
                        "Why listen to me?",
                        [("Because that old man in the red coat walked unarmed into the middle of the clearing. You don't see that twice in the Commonwealth.", "")],
                        loop_phase=(1, "PH_CAL_B1"),
                    ),
                    _make_opt(
                        "Wait here with your crew; I'll check on the other camp.",
                        "Back in a minute.",
                        [("No funny business. We're waiting.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 9 -- NEY_Scen_Marta_Tregua (Stage < 210, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_MARTA_TREGUA,
        "edid": "NEY_Scen_Marta_Tregua",
        "actor_idx": ALIAS_MARTA,
        "phases": ["PH_MAR_B0", "PH_MAR_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_opt(
                        "Easy, Martha. The man in the red coat came unarmed to mediate before anyone shoots. Why won't you even hear them out?",
                        "We're here to stop a shootout.",
                        [("They're armed raiders to the teeth. If we lower our shotguns for one minute they'll take our cargo and leave us freezing with no water or supplies.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                        tiqs_stage=204,
                    ),
                    _make_opt(
                        "What are you hauling in that wagon that's worth risking this overpass at night?",
                        "What's in your wagon?",
                        [("Food bound for Diamond City and clean water. If they jump us up here, half a week's haul goes up in smoke.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                        tiqs_stage=204,
                    ),
                    _make_opt(
                        "Nobody wants a bloodbath here, Martha. Just take a breath for one second.",
                        "Stay calm.",
                        [("Easy to say with your finger off a trigger all day... fine, I'm listening.", "")],
                        loop_phase=(0, "PH_MAR_B0"),
                    ),
                    _make_opt(
                        "Stay calm a minute - I'm going to talk to them.",
                        "Stay in cover.",
                        [("Don't wander too far, please.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 -- Requires learning Caleb's reason before closing truce
                "options": [
                    _make_slot([
                        _make_var(
                            "Caleb already lowered his rifle: I gave Nicholas's medicine to his fever-struck kid in the western tent. All they want is clean water and peace by the fire till dawn.",
                            "Meds given; close the truce.",
                            [(
                                "You already gave them your medicine and they lowered their rifles...? Damn it, if they were just trying "
                                "to save a sick kid, we have a deal. We'll share clean water around Nicholas's fire until dawn.",
                                "",
                            )],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CALEB_HEARD), ("glob", OP_GE, 1.0, FID_GLOB_PROVISIONS_GIVEN)],
                        ),
                        _make_var(
                            "They aren't attacking for sport, Martha: one of their boys is burning with fever in the western tent. If you share clean water and sit with Nicholas, Caleb swears not to touch your wagon.",
                            "Their kid is dying of fever.",
                            [("Damn it... if they're just trying to save a sick kid, fine. I'll share clean water if Caleb keeps his crew away from our cargo until dawn.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CALEB_HEARD), ("glob", OP_EQ, 0.0, FID_GLOB_PROVISIONS_GIVEN)],
                        ),
                        _make_var(
                            "I don't think they're picking a fight just for fun. I'll cross over to the western camp and find out what Caleb needs.",
                            "I'll talk to Caleb.",
                            [("I don't trust raiders sight unseen. If they really have another reason besides looting our wagon, go talk to Caleb out west and come tell me.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CALEB_HEARD)],
                        ),
                    ]),
                    _make_opt(
                        "If I get Caleb to put his gun down first, would you sit by the center fire until the sun comes up?",
                        "What if they yield first?",
                        [("If I see those rifles hit the dirt and they respect our wagon, I'll sling my own shotgun out of sight.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                    ),
                    _make_opt(
                        "Nicholas brought supplies in his sack and is waiting in the clearing between both camps.",
                        "About Nicholas's plan.",
                        [("That old man has more guts than any of us, yet first I need to know what Caleb over to the west is really after.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                    ),
                    _make_opt(
                        "I'll be right back, Martha.",
                        "Back shortly.",
                        [("Let me know as soon as you speak with them.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 10 -- NEY_Scen_Santa_Tregua (Stage 190..219, CTDA Hub + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_SANTA_TREGUA,
        "edid": "NEY_Scen_Santa_Tregua",
        "actor_idx": ALIAS_SANTA,
        "phases": ["PH_STREG_HUB", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_slot([
                        _make_var(
                            "Caleb and Martha put their guns down and are sharing the fire till dawn. Not a single shot was fired.",
                            "The truce worked.",
                            [(
                                "Look at this page: it used to say \"Bad.\" I am crossing it out forever. If two enemies can share bread "
                                "without shooting at the edge of the world's end, this world deserves Christmas. Go to Clara Buci's cellar "
                                "and tell her whoever heard her song is waiting for you both tonight in Diamond City.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=220,
                            conds=[("stage", OP_GE, 210.0)],
                        ),
                        _make_var(
                            "They still have fingers on triggers, Nicholas. Talking them down won't be simple.",
                            "Still plenty of tension.",
                            [("Start by listening to what each side fears. Fear roars loud, yet nearly always whispers a plea for help.", "")],
                            loop_phase=(0, "PH_STREG_HUB"),
                            conds=[("stage", OP_LT, 210.0)],
                        ),
                    ]),
                    _make_opt(
                        "They're seconds from opening fire, Nicholas. What's the best way to cool things down?",
                        "How do I stop a shootout?",
                        [(
                            "Caleb is in the western camp and Martha is with her caravan to the east. Hear them both out first: "
                            "you can bring medicine from my sack to Caleb's sick boy and convince Martha next, mediate between them, "
                            "or ring the Truce Bell.",
                            "",
                        )],
                        loop_phase=(0, "PH_STREG_HUB"),
                    ),
                    _make_opt(
                        "You don't have a single weapon on you in front of jittery raiders. Aren't you afraid they'll shoot anyway?",
                        "You're completely unarmed...",
                        [("If somebody kept a rifle hidden behind his back, this wouldn't be a truce anymore, traveler.", "")],
                        loop_phase=(0, "PH_STREG_HUB"),
                    ),
                    _make_opt(
                        "I'm heading over to talk to them right now.",
                        "Going to mediate.",
                        [("Easy does it, and keep iron holstered.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 11 -- NEY_Scen_Clara_AvisoDC (Stage 230..234, 1 Phase + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_AVISODC,
        "edid": "NEY_Scen_Clara_AvisoDC",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CAV_0", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_opt(
                        "The man broadcasting on 106.3 MHz is named Nicholas... and he heard every word of your mother's tape.",
                        "Who answered us?",
                        [("I can't believe it... So he really heard us out in the hills. Why did he ask you to come get me?", "")],
                        loop_phase=(0, "PH_CAV_0"),
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "I saw things out on those roads I never expected to find in the Commonwealth: free water, mended toys, and a truce in the dead of night.",
                        "What I saw on the roads.",
                        [("And you thought nobody would answer a song... I knew my mother was right never to give up.", "")],
                        loop_phase=(0, "PH_CAV_0"),
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "Clara, whoever answered on 106.3 MHz is real: his name is Nicholas, he heard your mother's tape, and he's found faith in this world again from what he saw out there. He's waiting tonight by the Diamond City tree.",
                        "He's waiting in Diamond City.",
                        [(
                            "Truly...? So it wasn't a recording or some cruel joke... I don't even know what to say. "
                            "I'll grab my things and head straight to Diamond City right now.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=235,
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "Give me a second, Clara, I'll be right with you.",
                        "One moment.",
                        [("Waiting right here, traveler.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 12a -- NEY_Scen_Clara_FinDC (Stage 240..259, 1 Phase + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_FINDC,
        "edid": "NEY_Scen_Clara_FinDC",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CFIN_0", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_opt(
                        "What do you think of Diamond City's market, Clara? Someone heard your song after all.",
                        "What do you think of the square?",
                        [(
                            "Look at all these lights in Diamond City! As a little girl I thought \"lots of gifts\" meant parcels "
                            "just for me... yet he brought Christmas to a whole city.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=250,
                        conds=[("stage", OP_GE, 240.0), ("stage", OP_LT, 250.0)],
                    ),
                    _make_slot([
                        _make_var(
                            "Do you recognize the tune inside that music box Nicholas brought you?",
                            "The music box",
                            [("It's our exact song... I can't stop smiling. Go talk to Nicholas beside the tree.", "")],
                            loop_phase=(0, "PH_CFIN_0"),
                            conds=[("glob", OP_GE, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Had you ever seen this market tree lit up like this before?",
                            "The market tree",
                            [("Never with this much joy around it. Talk to Nicholas beside the tree before he slips away.", "")],
                            loop_phase=(0, "PH_CFIN_0"),
                            conds=[("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                    ]),
                    _make_opt(
                        "Merry Christmas, Clara.",
                        "Merry Christmas.",
                        [("Merry Christmas, traveler. Thank you for believing with me.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                    _make_opt(
                        "I'm going to speak with Nicholas.",
                        "Talk shortly.",
                        [("I'll stay right here watching the lights.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # SCENE 12b -- NEY_Scen_Santa_FinDC (Stage 240..259, 1 Phase + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_SANTA_FINDC,
        "edid": "NEY_Scen_Santa_FinDC",
        "actor_idx": ALIAS_SANTA,
        "phases": ["PH_SFIN_0", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,
                "options": [
                    _make_opt(
                        "Thank you for bringing light back to Diamond City and Clara.",
                        "The final gift",
                        [(
                            "Only you remained, traveler. I know you lost your entire world in a single morning and that this "
                            "Wasteland demands thick armor. Always remember this: having hope isn't pretending there is no darkness, "
                            "it's being brave enough to kindle a light inside it. Keep this lantern for your settlements, and play "
                            "my tape whenever the cold returns.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=260,
                    ),
                    _make_opt(
                        "How long will the market lights stay lit?",
                        "About the lights",
                        [("I'm leaving Nicholas's Lantern right beside the tree so you can decide whenever to turn them on or off.", "")],
                        loop_phase=(0, "PH_SFIN_0"),
                    ),
                    _make_opt(
                        "Merry Christmas, Nicholas.",
                        "Merry Christmas.",
                        [("Merry Christmas, my friend. Never let your light go out.", "")],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=260,
                    ),
                    _make_opt(
                        "See you beside the tree.",
                        "See you later.",
                        [("May your road ahead stay peaceful.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },
]

# ==============================================================================
# DIAMOND CITY CITIZEN CHRISTMAS GREETINGS (HELO, Fixed FormIDs >= 0x01001800)
# ==============================================================================
DC_CITIZEN_VTYPS_MALE = [
    (0x000AA8D3, "GuardMaleDiamondCity01"),
    (0x000F61BB, "GuardMaleDiamondCity02"),
    (0x00013AD2, "MaleEvenToned"),
    (0x00023323, "MaleBoston"),
    (0x0000002D, "MaleRough"),
    (0x000CEAA3, "MaleOld"),
    (0x00023321, "MaleGhoul"),
    (0x0001A051, "NPCMAbbot"),
    (0x0001A050, "NPCMArturo"),
    (0x00056365, "NPCMClarenceCodman"),
    (0x00022D41, "NPCMDannySullivan"),
    (0x0001A052, "NPCMDocCrocker"),
    (0x00020B8F, "NPCMDoctorSun"),
    (0x00023822, "NPCMHawthorne"),
    (0x00039A35, "NPCMHenryCooke"),
    (0x0001A056, "NPCMJohn"),
    (0x0002FCD9, "NPCMMalcolmLatimer"),
    (0x0001A055, "NPCMMoeCronin"),
    (0x00023337, "NPCMNelsonLatimer"),
    (0x0001A04F, "NPCMPastorClements"),
    (0x0002333B, "NPCMPaulPembroke"),
    (0x0002333C, "NPCMPetePembroke"),
    (0x0002333E, "NPCMSheffield"),
    (0x0002333F, "NPCMShengKawolski"),
    (0x0001A053, "NPCMSolomon"),
    (0x000224DD, "NPCMTravisMiles"),
    (0x00023342, "NPCMVadimBobrov"),
    (0x00023344, "NPCMYefimBobrov"),
]

DC_CITIZEN_VTYPS_FEMALE = [
    (0x00013ADD, "FemaleEvenToned"),
    (0x00023324, "FemaleBoston"),
    (0x0000002E, "FemaleRough"),
    (0x000CEAA2, "FemaleOld"),
    (0x00023322, "FemaleGhoul"),
    (0x0001A058, "NPCFAnnCodman"),
    (0x0001F64C, "NPCFBeckyFallon"),
    (0x00023330, "NPCFDarcyPembroke"),
    (0x0001A054, "NPCFMyrna"),
    (0x0002333D, "NPCFPolly"),
    (0x0004B241, "NPCFScarlett"),
]

DC_CHRISTMAS_HELLOS_ES = [
    {"info_fid": 0x01001810, "sex": "M", "voice_slot": "M1", "text": "Merry Christmas, friend! Haven't seen the square look this alive in years."},
    {"info_fid": 0x01001811, "sex": "M", "voice_slot": "M2", "text": "Look at those lights strung across the market... Tonight even the Wasteland feels at peace."},
    {"info_fid": 0x01001812, "sex": "M", "voice_slot": "M1", "text": "Nobody's arguing over caps today. Merry Christmas, and safe travels."},
    {"info_fid": 0x01001813, "sex": "M", "voice_slot": "M2", "text": "See that tree glowing? Makes you want to believe in a better tomorrow again."},
    {"info_fid": 0x01001814, "sex": "M", "voice_slot": "M1", "text": "Good to see Diamond City shining like this. Have a merry Christmas, traveler."},
    {"info_fid": 0x01001815, "sex": "M", "voice_slot": "M2", "text": "For one night we can forget the dangers outside the wall. Merry Christmas!"},
    {"info_fid": 0x01001820, "sex": "F", "voice_slot": "F1", "text": "Merry Christmas! I never thought I'd see Diamond City lit up like this again."},
    {"info_fid": 0x01001821, "sex": "F", "voice_slot": "F2", "text": "Look how pretty the tree is tonight... Feels wonderful walking the market in such peace."},
    {"info_fid": 0x01001822, "sex": "F", "voice_slot": "F1", "text": "Merry Christmas, traveler. Everyone around here seems to smile a little wider today."},
    {"info_fid": 0x01001823, "sex": "F", "voice_slot": "F2", "text": "They say an old man in a red coat brought these lights... Whoever he is, bless him."},
    {"info_fid": 0x01001824, "sex": "F", "voice_slot": "F1", "text": "No rush and no hard stares tonight. Enjoy Christmas out on the square."},
    {"info_fid": 0x01001825, "sex": "F", "voice_slot": "F2", "text": "Been a long time since my chest felt this warm. Merry Christmas!"},
]

EXTRA_STRINGS = {
    "fact_peace": "Winter Peace",
    "fact_raider": "Caleb's Crew",
    "fact_caravan": "Martha's Caravan",
    "santa_suit_name": "Nicholas's Christmas Coat",
    "santa_suit_desc": "Crimson red coat with white fur trim and Nicholas's wide leather belt.",
    "santa_hat_name": "Nicholas's Christmas Hat",
    "santa_hat_desc": "Nicholas's red Christmas hat with white fur trim and pom-pom.",
    "bell_mgef_dnam": "Calms nearby tempers for 20 seconds without causing harm.",
    "bell_spel_desc": "Pacifying chime of the Truce Bell (20 s).",
    "bell_alch_desc": "Reusable peaceful relic: calms nearby hostiles for 20 s (45 s cooldown).",
    "npc_chico_full": "Feverish Young Raider",
    "npc_chico_shrt": "Kid",
    "npc_raider1_full": "Caleb's Raider",
    "npc_raider1_shrt": "Raider",
    "npc_raider2_full": "Caleb's Raider",
    "npc_raider2_shrt": "Raider",
    "npc_guard1_full": "Caravan Guard",
    "npc_guard1_shrt": "Guard",
    "npc_guard2_full": "Caravan Guard",
    "npc_guard2_shrt": "Guard",
    "rnam_music_box": "Listen to melody",
    "rnam_take": "Take",
    "rnam_dc_lights": "Toggle Christmas lights on / off",
    "btn_ok": "OK",
    "cooler_msg_title": "Thomas's Roadside Cooler",
    "cooler_msg_body": "You are carrying Nicholas's knitted scarf and warm thermos. Slip them inside quietly?",
    "cooler_msg_buttons": ["Leave Nicholas's gift", "Open cooler", "Cancel"],
    "dc_hello_quest_full": "Diamond City Christmas Greetings",
    "clara_refuge_cell_full": "Clara Buci's Shelter",
    "map_winter_hills": "Winter Hills",
    "map_winter_clearing": "Winter Clearing",
    "papyrus_notifications": {
        "La caja de música de estrellas toca una dulce melodía de nana.": "The starlight music box plays a gentle lullaby.",
        "La caja de música pintada con estrellas tiene el mecanismo de cuerda partido.": "The star-painted music box has a broken wind-up mechanism.",
        "Has reparado el transmisor. Todo está listo: activa de nuevo el radioaficionado para emitir la cinta.": "You repaired the transmitter. Everything is ready: activate the ham radio again to broadcast the tape.",
        "Emitiendo la cinta de la madre de Clara al aire... Escucha hasta el final.": "Broadcasting Clara's mother's tape over the air... Listen until the end.",
        "La cinta de la madre de Clara ya se está emitiendo...": "Clara's mother's tape is already broadcasting...",
        "Has encendido el árbol de Clara. Ahora repara el radioaficionado con la válvula intacta.": "You lit Clara's tree. Now repair the ham radio with the intact transmitter tube.",
        "Zona marcada en el mapa: Colinas del Invierno.": "Area marked on map: Winter Hills.",
        "Nueva emisora detectada: Melodía del Norte (106.3 MHz)": "New radio station detected: Northern Melody (106.3 MHz)",
        "Has entregado las medicinas de Nicolás al chico enfermo. Ahora habla con Marta en la caravana del este.": "You gave Nicholas's medicine to the sick kid. Now talk to Martha at the eastern caravan.",
        "Nueva emisora detectada: Señal invernal débil (104.7 MHz)": "New radio station detected: Faint Winter Signal (104.7 MHz)",
        "Has entrado en la zona de la señal: sintoniza 104.7 MHz para localizar el transmisor.": "You entered the signal zone: tune to 104.7 MHz to track down the transmitter.",
        "La caja de música de estrellas vuelve a sonar con una suave melodía de nana.": "The starlight music box plays a soft lullaby once more.",
    },
}
