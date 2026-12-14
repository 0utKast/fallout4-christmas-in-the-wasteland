# -*- coding: utf-8 -*-
"""
storyboard_corto_ney.py — Storyboard Maestro en 4 Actos (S01..S32 + 10 insertos gameplay 4K)
para el Cortometraje Animado 4K UHD «NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND».

Usa EXCLUSIVAMENTE modo Google Flow Veo 3.1 "Ingredients to Video" (1 único keyframe
16:9 inicial + retratos canónicos 1024x1024; nunca interpolación Start-to-End).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

from corto_config import (  # noqa: E402
    ACT_META,
    AUDIO_TEXT_GUARD,
    CANONICAL_SHEETS,
    CLARA_LOCK,
    COMIC_PANELS_DIR,
    COMIC_SHEETS_DIR,
    CORTO_DIR,
    FLOW_STYLE_PREFIX,
    LIPSYNC_TEXT_GUARD,
    MATTHEW_LOCK,
    NICHOLAS_LOCK,
    PLAYER_LOCK,
    SUBDIRS,
    THOMAS_LOCK,
    VIDEO_MAIN,
)

DEFAULT_ERASE: list[list[float]] = []
WIDE_16X9_CROP = [0.08, 0.02, 0.92, 0.74]


def _shot(
    shot_id: str,
    act_num: int,
    title_es: str,
    title_en: str,
    ts: float,
    motion_prompt: str,
    *,
    comic_panel: str,
    comic_anchor_y: float = 0.50,
    comic_anchor_x: float = 0.50,
    duration_sec: int = 12,
    duration_reason_es: str = "",
    speaker: str = "nicholas",
    line_es: str,
    line_en: str,
    crop: list[float] | None = None,
    anchor: list[float] | None = None,
    erase_boxes: list[list[float]] | None = None,
    gamma: float = 1.16,
    strength: float = 0.36,
    control: float = 0.78,
    seed: int = 610100,
    scene_hint: str = "",
    ingredients: list[str] | None = None,
    gameplay: dict[str, Any] | None = None,
    cam_motion: str = "push_in",
    sfx: str | None = None,
    sfx_offset_s: float = 0.4,
    lip_sync: bool = False,
    lock_nicholas: bool = False,
    lock_player: bool = False,
    lock_clara: bool = False,
    lock_thomas: bool = False,
    lock_matthew: bool = False,
    notes_es: str = "",
) -> dict[str, Any]:
    locks = []
    if lock_nicholas:
        locks.append(NICHOLAS_LOCK)
    if lock_player:
        locks.append(PLAYER_LOCK)
    if lock_clara:
        locks.append(CLARA_LOCK)
    if lock_thomas:
        locks.append(THOMAS_LOCK)
    if lock_matthew:
        locks.append(MATTHEW_LOCK)
    guard = LIPSYNC_TEXT_GUARD if lip_sync else AUDIO_TEXT_GUARD
    return {
        "shot_id": shot_id,
        "act_num": int(act_num),
        "act_code": ACT_META[act_num]["code"],
        "title_es": title_es,
        "title_en": title_en,
        "comic_panel": comic_panel,
        "comic_anchor_y": float(comic_anchor_y),
        "comic_anchor_x": float(comic_anchor_x),
        "end_comic_panel": None,
        "end_comic_anchor_y": None,
        "end_comic_anchor_x": None,
        "ts": round(float(ts), 2),
        "crop": crop or list(WIDE_16X9_CROP),
        "anchor": anchor or [0.50, 0.45],
        "erase_boxes": erase_boxes if erase_boxes is not None else list(DEFAULT_ERASE),
        "gamma": float(gamma),
        "strength": float(strength),
        "control": float(control),
        "seed": int(seed),
        "scene_hint": scene_hint,
        "end_ts": None,
        "flow_mode": "Ingredients to Video",
        "duration_gen_sec": int(duration_sec),
        "duration_reason_es": duration_reason_es or "Ritmo narrativo estándar del diálogo/escena",
        "credits": 120,
        "ingredients": ingredients or [],
        "speaker": speaker,
        "line_es": line_es,
        "line_en": line_en,
        "gameplay": gameplay,
        "cam_motion": cam_motion,
        "sfx": sfx,
        "sfx_offset_s": float(sfx_offset_s),
        "lip_sync": lip_sync,
        "notes_es": notes_es,
        "prompt": " ".join(p for p in [FLOW_STYLE_PREFIX, *locks, motion_prompt, guard] if p),
    }


SHOTS: list[dict[str, Any]] = [
    # =========================================================================
    # ACTO I · LA SEÑAL DE INVIERNO Y EL SÓTANO (S01..S08)
    # =========================================================================
    _shot(
        "S01", 1,
        "Sanctuary bajo la escarcha y la radio olvidada",
        "Frostbound Sanctuary & the Forgotten Frequency",
        28.0,
        "Slow crane push-in across frozen ruined Sanctuary Hills houses under pale winter clouds as the lone bald Vault 111 traveler (showing crisp yellow 111 on back) walks silently up the cracked road. Sparse drifting snow motes catch dim dawn light.",
        comic_panel="p03_p0",
        comic_anchor_y=0.58,
        duration_sec=12,
        speaker="nicholas",
        line_es="Hace doscientos años que las bombas apagaron la nieve. Creí que nadie en la Commonwealth volvería a cantar en diciembre.",
        line_en="Two centuries after the bombs buried winter in ash, I believed nobody in the Commonwealth would ever sing in December again.",
        seed=610101,
        scene_hint="desolate frozen ruined Sanctuary Hills street overcast cold winter dawn wide shot",
        ingredients=["char_player_vault111_medium.png"],
        cam_motion="push_in",
        lock_player=True,
    ),
    _shot(
        "S02", 1,
        "104.7 MHz en el Pip-Boy · Chestnut Hillock",
        "104.7 MHz on the Pip-Boy · Chestnut Hillock",
        72.0,
        "Single continuous steady shot beside the weathered ruined house as the bald Vault 111 traveler slightly adjusts his wrist Pip-Boy tuned to 104.7 MHz and gazes thoughtfully across the overcast wasteland while subtle cold wind motes drift by.",
        comic_panel="p03_p1",
        comic_anchor_y=0.36,
        duration_sec=12,
        speaker="nicholas",
        line_es="Pero una tarde gris, entre estática muerta, su Pip-Boy captó un susurro antiguo en 104.7 MHz... y decidió buscar su origen sin sacar el arma.",
        line_en="Then one gray afternoon, through dead static, his Pip-Boy caught an old whisper at 104.7 MHz... and he chose to follow it without drawing a gun.",
        seed=610102,
        scene_hint="bald Vault 111 traveler tuning glowing green wrist Pip-Boy beside ruined house",
        ingredients=["char_player_vault111_medium.png"],
        gameplay={"start_s": 86.0, "dur_s": 5.5, "label_es": "104.7 MHz · Sintonía Pip-Boy", "label_en": "104.7 MHz · Pip-Boy Signal"},
        cam_motion="push_in",
        sfx="ney_sfx_radio_tune.mp3",
        sfx_offset_s=0.6,
        lock_player=True,
    ),
    _shot(
        "S03", 1,
        "El árbol encendido en el bosque oscuro",
        "The Lit Evergreen in the Dark Woods",
        184.0,
        "Slow smooth glide through frozen midnight pines toward a single decorated Christmas tree glowing softly with colorful holiday bulbs beside a hidden wooden trapdoor.",
        comic_panel="p04_p0",
        comic_anchor_y=0.50,
        duration_sec=8,
        duration_reason_es="Plano corto de atmósfera / establecimiento",
        speaker="nicholas",
        line_es="En mitad del bosque nocturno brillaba una luz imposible: un pequeño árbol encendido sobre una trampilla escondida.",
        line_en="Deep inside the frozen midnight woods glowed an impossible light: a single decorated Christmas tree above a hidden cellar hatch.",
        seed=610103,
        scene_hint="lonely decorated Christmas tree shining warmly in dark winter forest over hatch",
        ingredients=[],
        cam_motion="push_in",
    ),
    _shot(
        "S04", 1,
        "Clara Buci en el sótano de ladrillo",
        "Clara Buci in the Brick Cellar",
        224.5,
        "Warm lantern-lit close-up inside the humble brick underground cellar as young auburn-haired Clara Buci lowers her guard, smiles with gentle relief, and speaks softly to the traveler across the table.",
        comic_panel="p04_p3",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="clara",
        line_es="¡Quieto! Voy desarmada... Soy Clara Buci. Llevo semanas intentando emitir la vieja cinta de mi madre.",
        line_en="Wait! I'm unarmed... I'm Clara Buci. I've spent weeks trying to broadcast my mother's old cassette song.",
        seed=610104,
        scene_hint="warm brick cellar illuminated by lantern close-up of Clara Buci speaking with relief",
        ingredients=["char_clara_buci.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_clara=True,
    ),
    _shot(
        "S05", 1,
        "El cuento de la madre sobre el viajero de rojo",
        "Her Mother's Tale of the Traveler in Red",
        256.0,
        "Gentle slow push-in inside the warm brick shelter as the bald finely bearded Vault 111 traveler listens earnestly while golden lantern shadows flicker softly across aged mortar walls.",
        comic_panel="p05_p1",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="clara",
        line_es="Ella me decía que bastaba encender un árbol y lanzar «Noche de Paz» al aire... para que Santa Claus supiera encontrarnos.",
        line_en="She told me that lighting one evergreen and sending Silent Night across the dial was enough... for Santa Claus to find us.",
        seed=610105,
        scene_hint="bald Vault 111 traveler listening warmly beside oil lantern inside brick cellar",
        ingredients=["char_player_vault111.png"],
        cam_motion="push_in",
        lock_player=True,
    ),
    _shot(
        "S06", 1,
        "Reparar la radio y encender la bombilla",
        "Seating the Tube & Lighting the Tree",
        376.0,
        "Warm cellar wide shot as the decorated Christmas tree glows brightly with colorful holiday lights, subtly twinkling while Clara Buci and the bald Vault 111 traveler (crisp 111 on back) admire it peacefully.",
        comic_panel="p29_p0",
        comic_anchor_y=0.50,
        duration_sec=12,
        speaker="player",
        line_es="Una válvula intacta y una vieja bombilla bastaron. Cuando el árbol brilló, la nana de su madre volvió a cruzar la Commonwealth.",
        line_en="One intact vacuum tube and one warm bulb were enough. The moment the tree lit up, her mother's lullaby drifted back across the frozen air.",
        seed=610106,
        scene_hint="decorated cellar Christmas tree glowing brightly beside Clara and Vault 111 traveler",
        ingredients=["char_clara_buci.png", "char_player_vault111_medium.png"],
        gameplay={"start_s": 355.0, "dur_s": 6.5, "label_es": "Emisión 104.7 MHz activa", "label_en": "104.7 MHz Broadcast Online"},
        cam_motion="pull_out",
        sfx="ney_sfx_hearth_swell.mp3",
        sfx_offset_s=1.2,
        lock_clara=True,
        lock_player=True,
    ),
    _shot(
        "S07", 1,
        "Respuesta en 106.3 MHz desde el noroeste",
        "Incoming Reply on 106.3 MHz from the Hills",
        458.0,
        "Determined warm close shot in the brick cellar as the bald bearded Vault 111 traveler glances up thoughtfully and speaks earnestly to Clara off-camera about the 106.3 MHz signal from the northwest hills.",
        comic_panel="p07_p3",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="player",
        line_es="¡Clara! Alguien responde en 106.3 MHz con una melodía navideña antigua. Iré hasta las colinas del noroeste.",
        line_en="Clara! Someone just answered on 106.3 MHz with an old holiday melody. I'm heading into the northwest hills.",
        seed=610107,
        scene_hint="determined bald Vault 111 traveler speaking in warm brick cellar",
        ingredients=["char_player_vault111.png"],
        cam_motion="push_in",
        sfx="ney_sfx_radio_tune.mp3",
        sfx_offset_s=0.3,
        lip_sync=True,
        lock_player=True,
    ),
    _shot(
        "S08", 1,
        "La hoguera en la cresta helada",
        "The Campfire on the Frozen Ridge",
        534.0,
        "Atmospheric winter night pine-ridge shot as the bald Vault 111 traveler stands peacefully unarmed facing jolly white-bearded Santa Claus Nicholas in his crimson fur coat beside the warm glowing ridge campfire.",
        comic_panel="p08_p3",
        comic_anchor_y=0.48,
        duration_sec=12,
        speaker="nicholas",
        line_es="Baja el arma, viajero. Sentí una lucecita encenderse en el barro... y aquí arriba solo hallarás a un viejo frente a su fuego.",
        line_en="Lower your weapon, traveler. I felt one small spark kindle in the mud... and up here you'll only find an old man by his fire.",
        seed=610108,
        scene_hint="Vault traveler meeting Nicholas in crimson fur coat beside winter forest campfire",
        ingredients=["char_nicholas_santa_medium.png", "char_player_vault111_medium.png"],
        gameplay={"start_s": 514.0, "dur_s": 6.5, "label_es": "106.3 MHz · La hoguera de Nicolás", "label_en": "106.3 MHz · Nicholas's Campfire"},
        cam_motion="push_in",
        lock_nicholas=True,
        lock_player=True,
    ),

    # =========================================================================
    # ACTO II · EL VIEJO JUNTO AL FUEGO Y EL PUESTO DE TOMÁS (S09..S15)
    # =========================================================================
    _shot(
        "S09", 2,
        "Me llaman Nicolás",
        "They Call Me Nicholas",
        1096.0,
        "Intimate golden firelight portrait of Nicholas: wide jolly elderly man with billowing snowy-white beard and mustache, plush crimson coat trimmed in white fur, gentle eyes, embers drifting softly as he speaks calmly.",
        comic_panel="p09_p0",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="nicholas",
        line_es="Me llaman Nicolás... aunque hace siglos me daban nombres más largos. Dudaba si en estas ruinas quedaba alguien dispuesto a escuchar.",
        line_en="They call me Nicholas... though centuries ago folks gave me longer names. I wondered whether anyone left in these ruins still cared to listen.",
        seed=610209,
        scene_hint="jolly white-bearded Nicholas Santa Claus smiling warmly beside forest campfire",
        ingredients=["char_nicholas_santa.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_nicholas=True,
    ),
    _shot(
        "S10", 2,
        "Las tres chispas y la Campana de Tregua",
        "Three Sparks & the Bronze Truce Bell",
        536.0,
        "Steady firelight two-shot among dark winter pines as white-bearded Nicholas in his crimson Santa coat speaks calmly and gestures gently toward the valley below while the bald Vault 111 traveler listens attentively.",
        comic_panel="p10_p0",
        comic_anchor_y=0.48,
        comic_anchor_x=0.68,
        duration_sec=15,
        duration_reason_es="Monólogo largo de Nicolás + entrega de la Campana de Tregua",
        speaker="nicholas",
        line_es="Lo que nos sostiene no es la magia: es cada mano tendida cuando nadie mira. Lleva mis notas y esta Campana de Tregua, y comprueba si aún hay bondad ahí abajo.",
        line_en="What keeps us standing isn't magic—it's every hand reached out when nobody is watching. Take my notes and this Truce Bell, and see if kindness still breathes down there.",
        seed=610210,
        scene_hint="Nicholas beside roaring pine campfire speaking with bald Vault 111 traveler",
        ingredients=["char_nicholas_santa_medium.png", "char_player_vault111.png"],
        cam_motion="still_drift",
        sfx="ney_truce_bell_48k.wav",
        sfx_offset_s=5.5,
        lock_nicholas=True,
        lock_player=True,
    ),
    _shot(
        "S11", 2,
        "Las vías oxidadas al anochecer",
        "Rusted Railroad Tracks at Dusk",
        664.0,
        "Smooth tracking follow shot from behind the bald Vault 111 traveler (showing crisp yellow 111 on back) walking steadily along frost-covered railroad tracks into chilly blue twilight.",
        comic_panel="p11_p0",
        comic_anchor_y=0.50,
        duration_sec=8,
        duration_reason_es="Transición ágil de viaje por las vías",
        speaker="nicholas",
        line_es="La primera coordenada apuntaba al oeste, junto a unas vías muertas donde un solitario necrófago sostenía un puesto bajo un farol.",
        line_en="The first mark led west beside dead railroad tracks, where a lone ghoul tended a humble wooden stall beneath a single lantern.",
        seed=610211,
        scene_hint="bald Vault 111 traveler walking along twilight tracks toward lamplit stand",
        ingredients=["char_player_vault111_medium.png"],
        cam_motion="push_in",
        lock_player=True,
    ),
    _shot(
        "S12", 2,
        "Tomás y la bomba de agua averiada",
        "Thomas & the Broken Hand Pump",
        736.0,
        "Twilight medium shot beside Thomas's wooden roadside camp as scarred elderly ghoul Thomas in his tan coat speaks quietly with the bald Vault 111 traveler beside glowing oil lanterns and small campfire.",
        comic_panel="p12_p1",
        comic_anchor_y=0.48,
        duration_sec=12,
        speaker="thomas",
        line_es="No te acerques si te asusta mi cara... Dejo agua limpia en la nevera para quien pase, pero la bomba lleva dos días rota.",
        line_en="Don't step too close if this face bothers you... I leave clean water in that cooler for passersby, only the hand pump broke two days ago.",
        seed=610212,
        scene_hint="scarred ghoul Thomas in tan coat speaking beside twilight stand with traveler",
        ingredients=["char_thomas_ghoul.png", "char_player_vault111_medium.png"],
        gameplay={"start_s": 706.0, "dur_s": 6.5, "label_es": "Chispa 1 · El puesto de Tomás", "label_en": "Spark 1 · Thomas's Water Stand"},
        cam_motion="pan_left",
        lip_sync=True,
        lock_thomas=True,
        lock_player=True,
    ),
    _shot(
        "S13", 2,
        "El agua vuelve a correr al alba",
        "Clean Water Flows Before Dawn",
        728.0,
        "Twilight close-up beside the pine trees as the bald finely bearded Vault 111 traveler nods calmly with quiet resolve while chilly dusk wind moves the branches.",
        comic_panel="p12_p0",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="thomas",
        line_es="Sin pedir ni una sola chapa... Mientras corra el agua, volveré a llenar esta nevera cada mañana. Quizá mañana alguien tarde un segundo más en apretar el gatillo.",
        line_en="Without asking a single cap... As long as water runs, I'll fill that cooler every dawn. Maybe tomorrow someone won't pull a trigger quite so fast.",
        seed=610213,
        scene_hint="bald Vault 111 traveler nodding calmly beside twilight pine trees",
        ingredients=["char_player_vault111.png"],
        cam_motion="pull_out",
        lock_player=True,
    ),
    _shot(
        "S14", 2,
        "Una bufanda y un termo sobre la nevera",
        "A Wool Scarf & Thermos on the Cooler",
        738.0,
        "Quiet poetic drift: warm amber oil lantern glow softly illuminating Thomas's wooden roadside water stand, teal cooler, red hand pump, and twilight pine silhouettes beside the railroad tracks.",
        comic_panel="p12_p2",
        comic_anchor_y=0.50,
        duration_sec=10,
        duration_reason_es="Respiro poético sobre el puesto iluminado",
        speaker="nicholas",
        line_es="Deslizamos una bufanda tejida y un termo caliente junto a la tapa. A veces dar cuando no te sobra nada pesa más que toda la caridad del mundo.",
        line_en="We tucked a knitted scarf and a warm thermos onto the lid. Giving when you have nothing to spare outweighs all the charity of wealth.",
        seed=610214,
        scene_hint="illuminated roadside water stand with glowing lantern and teal cooler at dusk",
        ingredients=[],
        cam_motion="still_drift",
        sfx="ney_sfx_hearth_swell.mp3",
        sfx_offset_s=0.8,
    ),
    _shot(
        "S15", 2,
        "Camino al suroeste entre pinos helados",
        "Southwest Trail Through Frozen Pines",
        924.0,
        "Steady twilight arrival shot behind the bald Vault 111 traveler (showing crisp yellow 111 on back) approaching elderly Matthew's warm lamplit woodland workshop among winter pines.",
        comic_panel="p14_p0",
        comic_anchor_y=0.50,
        duration_sec=8,
        duration_reason_es="Transición corta de llegada al taller",
        speaker="nicholas",
        line_es="Quedaba la segunda chispa al suroeste: un viejo carpintero que seguía arreglando sonrisas donde todos los demás solo buscaban munición.",
        line_en="The second spark waited southwest: an old craftsman still mending smiles where everyone else scavenged only bullets.",
        seed=610215,
        scene_hint="bald Vault 111 traveler arriving at glowing woodland toy workshop at dusk",
        ingredients=["char_player_vault111_medium.png", "char_matthew_toymaker.png"],
        cam_motion="pan_right",
        lock_player=True,
        lock_matthew=True,
    ),

    # =========================================================================
    # ACTO III · EL TALLER DE MATEO Y LA TREGUA DE MEDIANOCHE (S16..S24)
    # =========================================================================
    _shot(
        "S16", 3,
        "El taller de juguetes de Mateo",
        "Matthew's Toyshop in the Ruins",
        912.0,
        "Warm close-up of gentle silver-haired bespectacled toymaker Matthew in his olive-khaki jacket speaking earnestly under amber hanging bulbs outside his pine workshop.",
        comic_panel="p14_p3",
        comic_anchor_y=0.46,
        duration_sec=12,
        speaker="matthew",
        line_es="La gente busca chatarra y acaba mirando ositos remendados... ¿Para niños que creen que el mundo es solo miedo? Por eso no cierro este banco.",
        line_en="Folks walk in expecting ammo and end up staring at stitched bears... For kids who grow up thinking the world is rust and fear? That's why I keep this bench lit.",
        seed=610316,
        scene_hint="elderly silver-haired bespectacled toymaker Matthew speaking in warm workshop light",
        ingredients=["char_matthew_toymaker.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_matthew=True,
    ),
    _shot(
        "S17", 3,
        "La caja de música sin resorte",
        "The Silent Music Box Missing Its Spring",
        968.0,
        "Warm dusk workshop shot: the bald finely bearded Vault 111 traveler stands beneath the hanging STORE sign and rusted chain, listening attentively beside Matthew's stall as firelight flickers gently.",
        comic_panel="p15_p0",
        comic_anchor_y=0.38,
        duration_sec=12,
        speaker="matthew",
        line_es="Solo una caja de música sigue muda sin su resorte. Si consigues el mecanismo intacto al noreste, volverá a sonar esta noche.",
        line_en="One music box still lacks its wind-up spring. Follow the ridge northeast to that lit lantern—there was an antique clock with its gear intact.",
        seed=610317,
        scene_hint="bald Vault 111 traveler listening beneath wooden STORE sign in warm dusk light",
        ingredients=["char_player_vault111.png"],
        gameplay={"start_s": 962.0, "dur_s": 6.0, "label_es": "Chispa 2 · El Taller de Mateo", "label_en": "Spark 2 · Matthew's Toyshop"},
        cam_motion="pan_left",
        lock_player=True,
    ),
    _shot(
        "S18", 3,
        "La nana entre los pinos",
        "A Lullaby Chimes Through the Pines",
        936.0,
        "Gentle warm pull-out over Matthew's lamplit wooden workbench beneath twilight pines as the restored music box glows beside the Vault 111 traveler and crystal notes drift through the quiet woods.",
        comic_panel="p15_p1",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="matthew",
        line_es="Encaja al milímetro... Qué melodía tan pura. Llévasela al hombre de rojo y dile que aquí nadie ha olvidado la Navidad.",
        line_en="Fits to the millimeter... What a pure lullaby. Carry it back to your friend in red and tell him nobody here has forgotten.",
        seed=610318,
        scene_hint="restored glowing music box on Matthew's workshop bench under pine silhouettes",
        ingredients=["char_matthew_toymaker.png", "char_player_vault111_medium.png"],
        cam_motion="pull_out",
        sfx="ney_sfx_musicbox_chime.mp3",
        sfx_offset_s=0.8,
        lock_matthew=True,
        lock_player=True,
    ),
    _shot(
        "S19", 3,
        "De vuelta al fuego: la tercera chispa",
        "Back by the Fire: Two Marks Crossed Out",
        1096.0,
        "Low warm campfire glow reflecting across Nicholas's rosy cheeks and snowy white beard as he nods thoughtfully in his crimson coat beside drifting twilight embers.",
        comic_panel="p16_p0",
        comic_anchor_y=0.46,
        duration_sec=12,
        speaker="nicholas",
        line_es="Dos marcas frías menos en mi libro... Pero queda la prueba más dura: saqueadores hambrientos frente a una caravana. Caminaré a tu lado desarmado.",
        line_en="Two fewer cold marks in my ledger... Yet the hardest test remains: starving raiders facing a guarded caravan. I'll walk beside you unarmed.",
        seed=610319,
        scene_hint="white-bearded Nicholas Santa Claus nodding warmly beside forest campfire",
        ingredients=["char_nicholas_santa.png"],
        cam_motion="push_in",
        lock_nicholas=True,
    ),
    _shot(
        "S20", 3,
        "Las dos barricadas sobre el paso elevado",
        "Two Armed Camps Fifty Paces Apart",
        1244.0,
        "Tense sunlit morning wide shot as armed raider Caleb in his weathered tan duster coat confronts the unarmed bald Vault 111 traveler calmly facing him beside the hillside tent camp.",
        comic_panel="p17_p3",
        comic_anchor_y=0.50,
        duration_sec=8,
        duration_reason_es="Establecimiento tenso de la barricada al amanecer",
        speaker="nicholas",
        line_es="El alba clareaba entre los vagones cuando oímos dos bandos cargando el acero a cincuenta pasos. Nadie había disparado aún.",
        line_en="Dawn broke crimson across the rusted boxcars as two armed camps locked sights barely fifty paces apart. Nobody had fired yet.",
        seed=610320,
        scene_hint="armed raider Caleb confronting unarmed bald Vault 111 traveler beside tent",
        ingredients=["char_caleb_raider.png", "char_player_vault111_medium.png"],
        gameplay={"start_s": 1152.0, "dur_s": 6.0, "label_es": "Chispa 3 · Tregua de Medianoche", "label_en": "Spark 3 · The Midnight Truce"},
        cam_motion="pan_right",
        lock_player=True,
    ),
    _shot(
        "S21", 3,
        "La fiebre en la tienda de Caleb",
        "Fever Inside Caleb's Tent",
        1296.0,
        "Golden sunrise medium shot beside the oak tree and hillside tents as hardened bearded raider Caleb lowers his shoulders in stunned gratitude while the bald Vault 111 traveler (111 visible on back) speaks softly offering medicine freely.",
        comic_panel="p18_p2",
        comic_anchor_y=0.46,
        duration_sec=12,
        speaker="player",
        line_es="Baja el rifle, Caleb. Sé que uno de tus chicos arde de fiebre ahí dentro. Toma estos antibióticos... sin condiciones y sin pedir nada a cambio.",
        line_en="Lower your rifle, Caleb. I know one of your boys is burning with fever inside that tent. Take these antibiotics... no strings attached, asking nothing in return.",
        seed=610321,
        scene_hint="Caleb listening stunned as bald Vault 111 traveler offers free medicine",
        ingredients=["char_caleb_raider.png", "char_player_vault111_medium.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_player=True,
    ),
    _shot(
        "S22", 3,
        "Antibióticos sin pedir nada y paso ante Marta",
        "Medicine Given Freely & Facing Martha",
        1308.0,
        "Steady golden sunrise ensemble shot across the hillside caravan camp as hooded caravan leader Martha speaks cautiously and agrees to a truce alongside white-bearded Nicholas and the bald Vault 111 traveler.",
        comic_panel="p20_p0",
        comic_anchor_y=0.48,
        duration_sec=15,
        duration_reason_es="Parlamento completo de Marta aceptando la tregua",
        speaker="martha",
        line_es="Dos días vigilando esta carretera sin dormir... Le diste tus medicinas sin pedir nada y Caleb bajó el rifle. Por una vez haremos un trato contigo y el anciano.",
        line_en="Two days watching this road with no sleep... You gave them medicine asking nothing back and Caleb lowered his rifle. Just this once, I'll make a deal with you and the old man.",
        seed=610322,
        scene_hint="caravan leader Martha speaking at dawn truce beside Nicholas and Vault traveler",
        ingredients=["char_martha_caravan.png", "char_nicholas_santa_medium.png", "char_player_vault111_medium.png"],
        cam_motion="still_drift",
        lip_sync=True,
        lock_nicholas=True,
        lock_player=True,
    ),
    _shot(
        "S23", 3,
        "¡DING! La Campana de Tregua y la página tachada",
        "DING! The Truce Bell & the Stricken Page",
        1404.0,
        "Golden sunrise triumph pull-out as jolly white-bearded Nicholas in his crimson Santa coat smiles warmly between caravan boss Martha and the bald Vault 111 traveler in morning peace.",
        comic_panel="p21_p0",
        comic_anchor_y=0.45,
        duration_sec=12,
        speaker="nicholas",
        line_es="Conserva la calma y tiende la mano antes de buscar pelea. Mira esta página: antes ponía «Malos». Hoy la tacho para siempre.",
        line_en="Keep calm and offer a hand before reaching for iron. Look at this page: it used to say 'Naughty'. Tonight I cross it out forever.",
        seed=610323,
        scene_hint="Nicholas Martha and Vault 111 traveler united in dawn campfire truce",
        ingredients=["char_nicholas_santa_medium.png", "char_martha_caravan.png", "char_player_vault111.png"],
        gameplay={"start_s": 1370.0, "dur_s": 7.0, "label_es": "Campana de Tregua · Paz al alba", "label_en": "Truce Bell · Peace at Dawn"},
        cam_motion="pull_out",
        sfx="ney_truce_bell_48k.wav",
        sfx_offset_s=0.3,
        lock_nicholas=True,
        lock_player=True,
    ),
    _shot(
        "S24", 3,
        "Regreso al sótano de Clara rumbo a Diamond City",
        "Calling Clara Home to Diamond City",
        1472.0,
        "Warm brick cellar lantern shot as young auburn-haired Clara Buci turns joyfully by the vintage wooden radio, speaking brightly to the bald Vault 111 traveler (111 visible on back) before heading to Diamond City.",
        comic_panel="p22_p1",
        comic_anchor_y=0.46,
        duration_sec=12,
        speaker="clara",
        line_es="¿De verdad...? Creí que aquella señal se había perdido para siempre. Voy a recoger mis cosas y salgo ahora mismo hacia Diamond City.",
        line_en="Truly...? I thought that broadcast had vanished into static. I'll grab my coat and head straight to Diamond City right now.",
        seed=610324,
        scene_hint="Clara Buci smiling brightly beside vintage radio facing bald Vault 111 traveler",
        ingredients=["char_clara_buci.png", "char_player_vault111_medium.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_clara=True,
        lock_player=True,
    ),

    # =========================================================================
    # ACTO IV · NAVIDAD EN DIAMOND CITY (S25..S32)
    # =========================================================================
    _shot(
        "S25", 4,
        "Rumbo a la joya verde de Boston",
        "The Road South to Diamond City",
        1488.0,
        "Subtle steady push-in on the glowing retro green Pip-Boy wasteland navigation screen pulsing softly onto the Diamond City market icon.",
        comic_panel="p23_p0",
        comic_anchor_y=0.50,
        duration_sec=8,
        duration_reason_es="Inserto rápido de navegación Pip-Boy",
        speaker="nicholas",
        line_es="El camino más frío de Boston nunca pareció tan cercano. Quien enciende una chispa en el barro acaba despertando toda una ciudad.",
        line_en="The coldest road across Boston had never felt closer. Whoever kindles one spark in the mud wakes an entire city.",
        seed=610425,
        scene_hint="glowing green Pip-Boy map locked onto Diamond City Market gate",
        ingredients=[],
        cam_motion="push_in",
    ),
    _shot(
        "S26", 4,
        "Diamond City engalanada de Navidad",
        "Diamond City Transformed with Garlands",
        1522.0,
        "Sweeping theatrical reveal across the festive Diamond City market square transformed with colorful Christmas string lights, decorated evergreen trees, red awnings, and the bald Vault 111 traveler (111 on back) admiring the scene.",
        comic_panel="p24_p0",
        comic_anchor_y=0.52,
        duration_sec=12,
        speaker="player",
        line_es="Mira los muros del estadio... ¡Están cubiertos de guirnaldas y luces! Hoy Diamond City no es una fortaleza triste: hoy vuelve a ser hogar.",
        line_en="Look at the stadium walls... They're wrapped in garlands and lights! Tonight Diamond City is no grim fortress—tonight it feels like home.",
        seed=610426,
        scene_hint="Diamond City square adorned with Christmas string lights garlands and tree",
        ingredients=["char_player_vault111_medium.png"],
        gameplay={"start_s": 1528.0, "dur_s": 6.5, "label_es": "Llegada a Diamond City", "label_en": "Entering Diamond City"},
        cam_motion="pan_right",
        sfx="ney_sfx_miracle_swell.mp3",
        sfx_offset_s=0.4,
        lock_player=True,
    ),
    _shot(
        "S27", 4,
        "Clara escucha la nana de su madre en la plaza",
        "Clara Hears Her Mother's Carol in the Square",
        1540.0,
        "Sunlit medium shot in festive Diamond City beside the crimson FALLON'S sign as young auburn-haired Clara Buci beams joyfully facing the bald Vault 111 traveler (111 on back) while warm holiday music echoes overhead.",
        comic_panel="p23_p3",
        comic_anchor_y=0.46,
        duration_sec=12,
        speaker="clara",
        line_es="De niña creía que «muchos regalos» eran paquetes solo para mí... ¡y nos ha traído la Navidad a toda la ciudad! Es la canción de mi madre.",
        line_en="As a child I thought 'lots of gifts' meant parcels just for me... yet he brought Christmas to a whole city! It's our exact song.",
        seed=610427,
        scene_hint="Clara Buci smiling joyfully by red FALLON'S sign facing bald Vault 111 traveler",
        ingredients=["char_clara_buci.png", "char_player_vault111_medium.png"],
        cam_motion="push_in",
        lip_sync=True,
        lock_clara=True,
        lock_player=True,
    ),
    _shot(
        "S28", 4,
        "Nicolás y el Farol de la Esperanza",
        "Nicholas & the Lantern of Hope",
        1588.0,
        "Radiant sunlit close-up beneath colorful market lanterns as white-bearded Santa Claus Nicholas in his crimson fur hat and velvet coat beams warmly and speaks heartfelt words to the traveler.",
        comic_panel="p25_p0",
        comic_anchor_y=0.46,
        comic_anchor_x=0.58,
        duration_sec=15,
        duration_reason_es="Clímax emocional: entrega del Farol de la Esperanza",
        speaker="nicholas",
        line_es="Solo quedabas tú, viajero. Tener esperanza es atreverse a encender una luz en la oscuridad. Dejo este Farol junto al árbol para tus propios asentamientos.",
        line_en="Only you remained, traveler. Having hope means being brave enough to kindle a light inside the dark. Keep this Lantern—a warm flame for your own settlements.",
        seed=610428,
        scene_hint="white-bearded Nicholas Santa smiling warmly beneath market lanterns",
        ingredients=["char_nicholas_santa.png"],
        gameplay={"start_s": 1586.0, "dur_s": 7.0, "label_es": "Farol de la Esperanza en la plaza", "label_en": "Lantern of Hope · Holiday Miracle"},
        cam_motion="push_in",
        lip_sync=True,
        lock_nicholas=True,
    ),
    _shot(
        "S29", 4,
        "Mateo, Tomás y los guardias sonriendo",
        "Matthew, Thomas & Smiling Stadium Guards",
        1636.0,
        (
            "STRICT CHARACTER SEPARATION BY POSITION IN THIS SHOT: "
            "(1) FAR LEFT ONLY: the elderly Santa Claus in crimson fur-trimmed coat already in the frame smiles warmly "
            "(ONLY Santa on the far left has a white beard). "
            "(2) CENTER-LEFT: the Diamond City stadium guard in padded catcher armor nods happily. "
            "(3) CENTER-RIGHT FOREGROUND: the bald shaved-head Black Vault 111 traveler in the blue-and-yellow '111' jumpsuit "
            "stays seen from behind / rear three-quarter angle facing the bench (ZERO white beard, ZERO white hair, "
            "smooth dark shaved head, never turning into an old bearded man). "
            "(4) FAR RIGHT ON THE WOODEN BENCH: strictly apply the uploaded reference portrait char_thomas_ghoul.png "
            "to the man seated on the wooden bench—authentic Fallout wasteland ghoul Thomas with deeply wrinkled "
            "scarred gray-brown ghoul skin, sunken noseless Fallout ghoul nasal cavity, warm amber eyes, kind gentle smile, "
            "worn tan-brown coat—gesturing warmly and chatting cheerfully. "
            "Gentle slow cinematic camera drift right across the sunlit plaza, floating holiday dust motes, joyful peaceful ambiance."
        ),
        comic_panel="p26_p2",
        comic_anchor_y=0.48,
        comic_anchor_x=0.35,
        duration_sec=12,
        speaker="thomas",
        line_es="¡Felices fiestas! Hoy hasta los guardias saludan con una sonrisa... y la caja de música sigue sonando limpia bajo el mismo cielo.",
        line_en="Happy holidays! Even the stadium guards are smiling today... and Matthew's music box plays clear under the same winter sky.",
        seed=610429,
        scene_hint="Nicholas guard bald Vault 111 traveler and authentic ghoul Thomas seated peacefully in Diamond City",
        ingredients=["char_thomas_ghoul.png"],
        cam_motion="pan_left",
        lock_thomas=True,
        lock_nicholas=False,
        lock_player=False,
        notes_es="Subir SOLO 2 imágenes a Flow (S29.png + char_thomas_ghoul.png) para evitar sangrado de la barba blanca de Santa sobre el Viajero.",
    ),
    _shot(
        "S30", 4,
        "Todos los hilos bajo el mismo techo",
        "Every Quiet Thread Under One Roof",
        1624.0,
        "Steady warm stroll along the bustling sunlit Diamond City boardwalk featuring silver-haired bespectacled Matthew, the bald Vault 111 traveler, floating Eyebot, and stadium security smiling beneath colorful holiday garlands.",
        comic_panel="p26_p1",
        comic_anchor_y=0.48,
        duration_sec=15,
        duration_reason_es="Monólogo recopilatorio de las 3 chispas en la plaza",
        speaker="nicholas",
        line_es="Todo empezó con una cinta gastada, siguió con agua limpia al alba, una nana reparada entre chatarra y dos enemigos bajando el rifle antes de matar.",
        line_en="It all began with one worn cassette, continued with clean water at dawn, a lullaby mended out of scrap, and two enemies lowering their rifles before sunrise.",
        seed=610430,
        scene_hint="Matthew, Vault 111 traveler, Eyebot and guards sharing peaceful festive boardwalk",
        ingredients=["char_matthew_toymaker.png", "char_player_vault111_medium.png"],
        cam_motion="still_drift",
        lock_matthew=True,
        lock_player=True,
    ),
    _shot(
        "S31", 4,
        "¿Qué harás cuando pase el invierno, Nicolás?",
        "What Will You Do When Winter Passes?",
        1714.0,
        "Heartfelt closing two-shot in sunlit Diamond City market as jolly white-bearded Nicholas in his crimson Santa coat stands beside the bald finely bearded Vault 111 traveler and holiday townsfolk near the glowing Christmas tree.",
        comic_panel="p30_p2",
        comic_anchor_y=0.46,
        comic_anchor_x=0.08,
        duration_sec=12,
        speaker="nicholas",
        line_es="Me preguntaron qué haría cuando pase el invierno... Seguir buscando chispas. Mientras alguien encienda una luz en el Yermo, nunca estaré lejos.",
        line_en="They asked what I'll do once winter passes... Keep looking for sparks. As long as someone kindles a light in the Wasteland, I'm never far.",
        seed=610431,
        scene_hint="white-bearded Nicholas and bald Vault 111 traveler standing warmly in sunlit square",
        ingredients=["char_nicholas_santa_medium.png", "char_player_vault111.png"],
        gameplay={"start_s": 1708.0, "dur_s": 7.5, "label_es": "Epílogo en Diamond City", "label_en": "Diamond City Epilogue"},
        cam_motion="pull_out",
        lock_nicholas=True,
        lock_player=True,
    ),
    _shot(
        "S32", 4,
        "Feliz Navidad, viajero",
        "Merry Christmas, Traveler",
        1720.0,
        "Final triumphant slow pull-back beneath the glowing decorated Diamond City Christmas tree and sunlit red canopies as white-bearded Nicholas in his crimson coat speaks his warm farewell beside the bald finely bearded Vault 111 traveler while soft golden snow sparkles descend.",
        comic_panel="p31_p0",
        comic_anchor_y=0.45,
        duration_sec=15,
        duration_reason_es="Cierre triunfal + saludo final y fundido",
        speaker="nicholas",
        line_es="Gracias por recordarme que no llegué demasiado tarde. Feliz Navidad, viajero. Nunca dejes que se apague tu luz.",
        line_en="Thank you for reminding me I was not too late. Merry Christmas, traveler. Never let your light go out.",
        seed=610432,
        scene_hint="white-bearded Nicholas and bald finely bearded Vault 111 traveler beside radiant Christmas tree",
        ingredients=["char_nicholas_santa.png", "char_player_vault111.png"],
        cam_motion="pull_out",
        sfx="ney_sfx_miracle_swell.mp3",
        sfx_offset_s=0.3,
        lip_sync=True,
        lock_nicholas=True,
        lock_player=True,
    ),
]


def _export_canonical_ingredients(chars_dir: Path) -> list[dict[str, Any]]:
    """Populate 00_CHARACTER_INGREDIENTS/ with 9 canonical 1024x1024 portraits from approved comic assets."""
    char_records: list[dict[str, Any]] = []
    for src_spec, dst_name, label, lock_txt in CANONICAL_SHEETS:
        dst = chars_dir / dst_name
        parts = src_spec.split(":")
        kind = parts[0]
        if kind == "sheet":
            src = COMIC_SHEETS_DIR / parts[1]
            if not src.is_file():
                raise FileNotFoundError(f"Canonical sheet not found: {src}")
            with Image.open(src) as im:
                out_im = im.convert("RGB")
                if out_im.size != (1024, 1024):
                    out_im = out_im.resize((1024, 1024), Image.Resampling.LANCZOS)
                out_im.save(dst, format="PNG")
            src_desc = str(src)
        elif kind == "panel":
            pid = parts[1]
            x0, y0, x1, y1 = (float(parts[2]), float(parts[3]), float(parts[4]), float(parts[5]))
            src = COMIC_PANELS_DIR / f"{pid}.jpg"
            if not src.is_file():
                raise FileNotFoundError(f"Approved comic panel not found: {src}")
            with Image.open(src) as im:
                rgb = im.convert("RGB")
                w, h = rgb.size
                px0, py0 = max(0, int(round(x0 * w))), max(0, int(round(y0 * h)))
                px1, py1 = min(w, int(round(x1 * w))), min(h, int(round(y1 * h)))
                crop_im = rgb.crop((px0, py0, px1, py1))
                cw, ch = crop_im.size
                side = min(cw, ch)
                ox = (cw - side) // 2
                oy = (ch - side) // 2
                sq = crop_im.crop((ox, oy, ox + side, oy + side)).resize((1024, 1024), Image.Resampling.LANCZOS)
                sq.save(dst, format="PNG")
            src_desc = f"{src} [{x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}]"
        elif kind == "flowframe":
            vname, ts_s, x0_s, y0_s, x1_s, y1_s = (
                parts[1], float(parts[2]), int(parts[3]), int(parts[4]), int(parts[5]), int(parts[6])
            )
            src = CORTO_DIR / "03_CLIPS_FLOW_4K" / vname
            if not src.is_file():
                src = CORTO_DIR / "03_CLIPS_FLOW" / vname.replace("_4k.mp4", ".mp4")
            if not src.is_file():
                raise FileNotFoundError(f"Flow video not found for canonical frame: {vname}")
            tmp_png = CORTO_DIR / "_build_4k_tmp" / f"_canon_{dst_name}"
            tmp_png.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts_s:.3f}", "-i", str(src), "-frames:v", "1", str(tmp_png)],
                check=True,
            )
            with Image.open(tmp_png) as im:
                rgb = im.convert("RGB")
                w, h = rgb.size
                cx0, cy0 = max(0, min(w - 1, x0_s)), max(0, min(h - 1, y0_s))
                cx1, cy1 = max(cx0 + 1, min(w, x1_s)), max(cy0 + 1, min(h, y1_s))
                sq = rgb.crop((cx0, cy0, cx1, cy1)).resize((1024, 1024), Image.Resampling.LANCZOS)
                sq.save(dst, format="PNG")
            tmp_png.unlink(missing_ok=True)
            src_desc = f"{src} @ t={ts_s:.2f}s [{cx0},{cy0},{cx1},{cy1}]"
        else:
            raise ValueError(f"Unknown CANONICAL_SHEETS src_spec: {src_spec}")

        char_records.append({
            "filename": dst_name,
            "name": label,
            "char_lock": lock_txt,
            "source_sheet": src_desc,
        })
        print(f"  [CHAR 1024x1024] {dst_name} <- {Path(src).name}")
    return char_records


def main() -> None:
    if not COMIC_SHEETS_DIR.is_dir():
        raise FileNotFoundError(f"Missing ComicGuard canonical sheets dir: {COMIC_SHEETS_DIR}")
    if not COMIC_PANELS_DIR.is_dir():
        raise FileNotFoundError(f"Missing approved comic panels dir: {COMIC_PANELS_DIR}")

    for sd in SUBDIRS:
        (CORTO_DIR / sd).mkdir(parents=True, exist_ok=True)
    (CORTO_DIR / "_raw_cache").mkdir(parents=True, exist_ok=True)

    chars_dir = CORTO_DIR / "00_CHARACTER_INGREDIENTS"
    char_records = _export_canonical_ingredients(chars_dir)

    for sh in SHOTS:
        pk = sh["comic_panel"]
        if not (COMIC_PANELS_DIR / f"{pk}.jpg").is_file():
            raise FileNotFoundError(f"Shot {sh['shot_id']} references missing comic panel: {pk}.jpg")

    by_act: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
    for sh in SHOTS:
        by_act[sh["act_num"]].append(sh)

    for act_num in (1, 2, 3, 4):
        act_shots = by_act[act_num]
        gp_count = sum(1 for s in act_shots if s.get("gameplay"))
        total_sec = sum(int(s["duration_gen_sec"]) for s in act_shots)
        payload = {
            "act_num": act_num,
            "meta": ACT_META[act_num],
            "video_main": str(VIDEO_MAIN),
            "comic_panels_dir": str(COMIC_PANELS_DIR),
            "characters": char_records,
            "shots": act_shots,
            "summary": {
                "shot_count": len(act_shots),
                "keyframes_16x9": len(act_shots),
                "gameplay_inserts": gp_count,
                "total_flow_sec": total_sec,
                "flow_credits": sum(int(s["credits"]) for s in act_shots),
            },
        }
        out_act = CORTO_DIR / f"storyboard_corto_ney_acto{act_num}.json"
        out_act.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[ACT {act_num}] {out_act.name}: {len(act_shots)} shots | {total_sec}s Flow | {gp_count} gameplay inserts")

    total_gp = sum(1 for s in SHOTS if s.get("gameplay"))
    total_sec = sum(int(s["duration_gen_sec"]) for s in SHOTS)
    dur_counts: dict[int, int] = {}
    for s in SHOTS:
        d = int(s["duration_gen_sec"])
        dur_counts[d] = dur_counts.get(d, 0) + 1
    master = {
        "project": "Navidad en el Yermo / Christmas in the Wasteland",
        "video_main": str(VIDEO_MAIN),
        "comic_panels_dir": str(COMIC_PANELS_DIR),
        "characters": char_records,
        "acts": ACT_META,
        "shots": SHOTS,
        "summary": {
            "total_shots": len(SHOTS),
            "total_keyframes_16x9": len(SHOTS),
            "total_gameplay_inserts": total_gp,
            "canonical_ingredients": len(char_records),
            "total_flow_sec": total_sec,
            "duration_breakdown": {str(k): v for k, v in sorted(dur_counts.items())},
            "total_credits": sum(int(s["credits"]) for s in SHOTS),
        },
    }
    out_master = CORTO_DIR / "storyboard_corto_ney_master.json"
    out_master.write_text(json.dumps(master, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[MASTER OK] {out_master.name}: {len(SHOTS)} shots (Ingredients ONLY) | "
        f"{total_sec}s total | breakdown={dur_counts} | {master['summary']['total_credits']} credits"
    )


if __name__ == "__main__":
    main()
