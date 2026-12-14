# -*- coding: utf-8 -*-
"""
ney_data_es.py — Datos narrativos, textos, diálogos EDG (GREE/SCEN/GLOB/CTDA)
y metadatos en Español para «Navidad en el Yermo» (NavidadEnElYermo.esp).

Cumple estrictamente las 5 Leyes del Grafo Epistémico de Diálogos (EDG):
  - 13 SCEN aislados (1 SCEN = 1 Encuentro, cada uno terminado en PH_EXIT).
  - Cero fall-through entre fases: toda variante lleva loop_phase explícito.
  - Compuertas CTDA (Stage / GlobalValue / ItemCount) sobre variantes.
  - Partición completa [0, ∞) en GREETING_INFOS sin huecos.
  - Cero spoilers en Beat 0 y objetivos libres de nombres aún no descubiertos.
"""

from __future__ import annotations

MOD_NAME = "NavidadEnElYermo.esp"
MOD_DESC = (
    "Aventura navideña no violenta en la Commonwealth: ayuda a Clara Buci y a "
    "Nicolás a devolver la esperanza y la Navidad a Diamond City. "
    "100% compatible con Fallout 4 1.10.163 y Next-Gen (0 Creation Club)."
)

QUEST_EDID = "NEY_MainQuest"
QUEST_FULL = "Navidad en el Yermo"

# FormIDs compartidos con build_navidad_en_el_yermo.py
FID_QUST_MAIN = 0x01000860
FID_DIAL_GREE = 0x01000861

# 13 Escenas independientes (1 SCEN = 1 Encuentro)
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

# 8 Variables Globales Epistémicas (GLOB)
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

# Saludos navideños de ciudadanos de Diamond City (FormIDs fijos fuera de _alloc_fid)
FID_FLST_DC_VOICES_MALE = 0x0100089A
FID_FLST_DC_VOICES_FEMALE = 0x0100089B
FID_FLST_DC_VOICES_ALL = 0x0100089C
FID_QUST_DC_CHRISTMAS_HELLO = 0x01001800
FID_DIAL_DC_CHRISTMAS_HELLO = 0x01001801

# Objetos referenciados en CTDA GetItemCount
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

# Índices de alias dentro de NEY_MainQuest (ANAM)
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

# Operadores CTDA verificados en Fallout4.esm
OP_EQ = 0x00
OP_NE = 0x20
OP_GT = 0x40
OP_GE = 0x60
OP_LT = 0x80
OP_LE = 0xA0

ITEMS_ES = {
    "clara_name": "Clara Buci",
    "clara_short": "Clara",
    "santa_name": "Nicolás",
    "santa_short": "Nicolás",
    "tomas_name": "Tomás",
    "tomas_short": "Tomás",
    "mateo_name": "Mateo",
    "mateo_short": "Mateo",
    "caleb_name": "Caleb",
    "caleb_short": "Caleb",
    "marta_name": "Marta",
    "marta_short": "Marta",
    "valvula_name": "Válvula de transmisión intacta",
    "bombilla_name": "Bombilla cálida de adorno",
    "regalo_tomas_name": "Bufanda y termo de Tomás",
    "mecanismo_name": "Mecanismo de cuerda intacto",
    "caja_musica_name": "Caja de música de estrellas",
    "provisiones_name": "Provisiones cálidas de Nicolás",
    "campana_name": "Campana de Tregua",
    "cuento_madre_name": "El cuento del hombre de rojo",
    "holo_nana_name": "Cinta de mamá para Clara",
    "anotaciones_santa_name": "Anotaciones de Nicolás",
    "cartel_agua_name": "Nota junto a la nevera",
    "carta_caleb_name": "Nota sin firma junto al árbol",
    "despedida_arbol_name": "Nota de despedida bajo el árbol",
    "despedida_santa_name": "Para cuando vuelva el frío",
    "radio_clara_name": "Radioaficionado de Clara",
    "tree_clara_name": "Árbol de la madre de Clara",
    "libro_lista_name": "La Lista del Yermo",
    "bomba_tomas_name": "Bomba manual de Tomás",
    "nevera_camino_name": "Nevera del camino",
    "farol_dc_name": "Farol de las luces de Diamond City",
    "farol_recuerdo_name": "Farol de la Esperanza (Recuerdo de Nicolás)",
    "farol_esperanza_name": "Farol de la Esperanza de Nicolás",
    "farol_esperanza_desc": "Farol cálido de asentamiento entregado por Nicolás (+5 de Felicidad).",
    "radio_clara_title": "Señal invernal débil (104.7 MHz)",
    "radio_santa_title": "Melodía del Norte (106.3 MHz)",
}

BOOK_TEXTS_ES = {
    "cuento_madre": (
        "EL CUENTO DEL HOMBRE DE ROJO\n\n"
        "Para cuando crezcas, mi pequeña Clara:\n\n"
        "\"Si alguna vez el invierno se vuelve demasiado oscuro, busca una rama que no pierda "
        "su color, enciende una luz en la noche más fría y haz sonar nuestra canción por el aire. "
        "Así sabrá encontrarte aunque el mundo entero esté a oscuras, y vendrá con un saco lleno "
        "de muchos regalos.\"\n\n"
        "No pierdas la cinta. — Mamá."
    ),
    "holo_nana": (
        "[TRANSCRIPCIÓN DE CINTA — VOZ DE LA MADRE DE CLARA]\n\n"
        "\"Hola, mi pequeña Clara... Si estás escuchando esto de noche, quiero que sepas que no "
        "tienes por qué tener miedo de la oscuridad. Sé que este mundo ya no es el que me hubiera "
        "gustado dejarte; a veces la gente olvida cómo mirar hacia arriba cuando solo lucha por "
        "llegar a mañana. Pero nunca dejes que el frío de ahí fuera te vuelva el corazón de piedra. "
        "Enciende una luz pequeña aunque creas que nadie la ve, pon nuestra canción... y recuerda "
        "que mientras quede una sola persona capaz de esperar algo bueno, la Navidad no ha muerto "
        "del todo. Feliz Navidad, cariño... escucha.\"\n\n"
        "[Suena una melodía suave y nostálgica de Noche de Paz entre leve estática de cinta.]"
    ),
    "anotaciones_santa": (
        "ANOTACIONES DE NICOLÁS\n\n"
        "Viajero:\n"
        "No busco santos entre las ruinas. Solo necesito comprobar si todavía queda alguien capaz "
        "de dar algo cuando apenas tiene para sí mismo:\n\n"
        "1) Un solitario al oeste de aquí (cerca del cruce al sur de Oberland) que deja agua limpia "
        "antes del alba sin esperar las gracias.\n"
        "2) Un viejo relojero al suroeste que repara juguetes rotos entre la chatarra para que los "
        "niños no olviden cómo soñar.\n\n"
        "Vuelve junto a mi hoguera cuando hayas conocido sus historias. Conserva la Campana de "
        "Tregua: su sonido recuerda que siempre se puede hablar antes de disparar. — Nicolás"
    ),
    "cartel_agua": (
        "COGE SOLO SI LO NECESITAS.\n\n"
        "Un trago limpio cuesta poco compartirlo y salva un día entero de camino."
    ),
    "carta_caleb": (
        "Para el viejo del abrigo rojo y quien venía con él:\n\n"
        "El chico aguantó la fiebre gracias a esas medicinas y la caravana cruzó el valle al alba "
        "sin un rasguño. No te prometo que mañana el Yermo sea fácil, pero esta noche dormimos sin "
        "sangre en las manos. No hace falta que busquéis quién escribe esto.\n\n"
        "Feliz Navidad."
    ),
    "despedida_arbol": (
        "Gracias por recordarme que no llegué tarde.\n\n"
        "Mientras alguien en el Yermo siga cuidando una chispa en silencio, siempre habrá un camino "
        "de vuelta a casa.\n\n"
        "— N."
    ),
    "despedida_santa": (
        "PARA CUANDO VUELVA EL FRÍO — REGISTRO DE NICOLÁS\n\n"
        "\"No he olvidado de dónde vienes, viajero. Sé que viste caer tu mundo entero en una sola "
        "mañana y que despertaste en una tierra donde cada día exige una armadura más gruesa.\n\n"
        "Recuérdalo cuando vuelvan los días grises: tener esperanza no es cerrar los ojos y fingir "
        "que no existe la oscuridad. Es ser lo bastante valiente como para encender una luz pequeña "
        "dentro de ella, aunque solo dure una noche. — Nicolás\""
    ),
}

MESSAGES_ES = {
    "radio_clara_found": (
        "Señal invernal detectada (104.7 MHz)",
        "Tu Pip-Boy ha captado una débil transmisión invernal en 104.7 MHz.\n\n"
        "Abre el Pip-Boy, sintoniza «Señal invernal débil (104.7 MHz)» y cierra el Pip-Boy para escuchar el mensaje completo y descubrir de dónde procede.",
    ),
    "clara_area_marked": (
        "Zona marcada: Colinas del Invierno",
        "Se ha marcado «Colinas del Invierno» en tu mapa. Acércate hasta la zona y mantén sintonizada 104.7 MHz para seguir el pitido de localización.",
    ),
    "radio_santa_found": (
        "Nueva señal detectada (106.3 MHz)",
        "Tu Pip-Boy ha captado una nueva señal cálida que responde desde las colinas al noroeste.\n\n"
        "Habla con Clara en su refugio sobre la respuesta en «Melodía del Norte (106.3 MHz)» antes de salir a investigar su origen.",
    ),
    "sig_clara_too_far": ("Señal invernal (104.7 MHz)", "Señal invernal muy lejana — acércate a Colinas del Invierno (marcado en el mapa) para rastrear su origen."),
    "sig_clara_far": ("Señal invernal (104.7 MHz)", "Señal invernal: %.0f%% — Sigue moviéndote hasta acercarte al 100%%."),
    "sig_clara_near": ("Señal invernal (104.7 MHz)", "Señal invernal: %.0f%% — Estás junto a la escotilla del refugio de Clara."),
    "sig_santa_far": ("Melodía del Norte (106.3 MHz)", "Melodía del Norte: %.0f%% — Alguien responde desde las colinas al noroeste."),
    "sig_santa_near": ("Melodía del Norte (106.3 MHz)", "Melodía del Norte: %.0f%% — Una hoguera cálida brilla cerca."),
    "radio_need_valve": ("Radioaficionado de Clara", "La radio tiene una válvula fundida. Recoge la válvula de transmisión intacta en la mesa de repuestos del refugio."),
    "radio_repaired": ("Radioaficionado de Clara", "Has reparado el transmisor con la válvula intacta. Coloca ahora la bombilla cálida en el árbol de Clara antes de emitir la cinta."),
    "radio_emitted": ("La Llamada", "La cinta de la madre de Clara suena al aire entre las luces del árbol... pero al terminar solo queda estática."),
    "tree_need_bulb": ("Árbol de Clara", "Falta la bombilla cálida de adorno. Recógela en la mesa de repuestos del refugio."),
    "tree_lit": ("Árbol de Clara", "El árbol se enciende con una luz cálida. Ya puedes emitir la cinta desde el radioaficionado."),
    "lista_before": (
        "La Lista del Yermo",
        "Páginas amarillentas llenas de nombres de 2076 en dos columnas: Buenos y Malos.\n\n"
        "En los márgenes de 2287 hay docenas de tachones y dudas escritas a lápiz: "
        "\"¿Cómo juzgar al que roba para no morir de hambre?\"",
    ),
    "lista_after": (
        "La Lista del Yermo",
        "La columna entera de «Malos» ha sido tachada con un trazo firme de lápiz.\n\n"
        "Al pie de la página aparece una nota reciente: \"Este mundo merece la Navidad.\"",
    ),
    "pump_repaired": ("Bomba de Tomás", "Has reparado la bomba manual. Tomás ya vuelve a tener agua limpia para compartir."),
    "gift_delivered": ("Entrega en sigilo", "Has dejado el regalo artesanal de Nicolás dentro de la nevera del camino sin molestar a Tomás."),
    "bell_calm": ("Campana de Tregua", "El tañido sereno de la campana apacigua los ánimos cercanos durante 20 segundos."),
    "bell_cooldown": ("Campana de Tregua", "La campana aún resuena. Espera unos segundos antes de volver a tañerla."),
    "dc_lights_on": ("Luces navideñas de Diamond City", "Las luces y el ambiente navideño de Diamond City brillan sobre el mercado."),
    "dc_lights_off": ("Luces navideñas de Diamond City", "Has apagado temporalmente las luces y el ambiente navideño de Diamond City."),
    "reward_unlocked": (
        "Legado de Navidad",
        "Has recibido el «Farol de la Esperanza» en tu inventario (y desbloqueado para construir en cualquier taller de asentamiento: Energía > Luces, +5 de Felicidad), la holocinta «Para cuando vuelva el frío» y la Campana de Tregua permanente.\n\n"
        "El farol colocado junto al árbol de Diamond City sirve para encender o apagar las luces y el ambiente navideño del mercado cuando quieras.",
    ),
}

# Stages (stage_id, qsdt_flags, cnam_text)
QUEST_STAGES_ES = [
    (0, 0, "He captado una débil emisión invernal en 104.7 MHz al noroeste de Diamond City."),
    (10, 0, "Clara Buci me ha pedido ayuda para reparar su radioaficionado y encender el árbol del cuento de su madre."),
    (20, 0, "Ya tengo lo necesario para preparar el ritual de La Llamada en el refugio de Clara."),
    (30, 0, "Encendimos el árbol y emitimos la cinta de su madre, pero nadie respondió al terminar la canción."),
    (40, 0, "Una cálida melodía de respuesta ha saltado en 106.3 MHz desde las colinas al noroeste."),
    (50, 0, "He acordado con Clara investigar quién transmite la Melodía del Norte desde las colinas del noroeste."),
    (60, 0, "He llegado al Claro del Invierno siguiendo la señal 106.3 MHz hasta un desconocido junto a una hoguera."),
    (80, 0, "Nicolás me ha entregado la Campana de Tregua y sus anotaciones para comprobar si aún queda bondad en la Commonwealth."),
    (100, 0, "Chispa 1: He hablado con Tomás, el necrófago que regala agua limpia en el cruce del oeste."),
    (110, 0, "Chispa 1: He reparado la bomba manual de Tomás. Debo volver a contárselo a Nicolás."),
    (120, 0, "Chispa 1: Nicolás me ha entregado una bufanda y un termo para dejarlos dentro de la nevera de Tomás."),
    (130, 0, "Chispa 1 completada: El regalo quedó en la nevera sin romper el anonimato generoso de Tomás."),
    (140, 0, "Chispa 2: He conocido a Mateo, un viejo relojero que repara juguetes rotos en su taller."),
    (150, 0, "Chispa 2: He encontrado un mecanismo de cuerda intacto para la caja de música de Mateo."),
    (160, 0, "Chispa 2: Mateo ha terminado la caja de música de estrellas. Debo contárselo a Nicolás."),
    (170, 0, "Chispa 2 completada: Nicolás ha reconocido que esa caja de música será el regalo para Clara Buci."),
    (180, 0, "Con ambas chispas completas, Nicolás parte conmigo hacia un paso elevado del suroeste donde amenaza un tiroteo."),
    (190, 0, "Nicolás ha entrado desarmado entre el grupo de Caleb y la caravana de Marta para intentar una tregua."),
    (200, 0, "Debo mediar en la tregua de medianoche sin derramar sangre."),
    (202, 0, "Caleb me ha confesado que tienen a un joven ardiendo en fiebre y llevan días sin comida."),
    (204, 0, "Marta teme que si bajan las escopetas pierdan su carga y mueran congelados."),
    (206, 0, "He entregado las medicinas y provisiones de Nicolás al chico enfermo de Caleb; ahora debo convencer a Marta en la caravana del este."),
    (210, 0, "Ambos bandos han bajado las armas alrededor del mismo fuego."),
    (220, 0, "Nicolás ha tachado la columna de «Malos» de su libro y nos cita con Clara Buci esta noche en Diamond City."),
    (230, 0, "Debo volver al refugio de Clara Buci para contarle lo sucedido y acudir a Diamond City."),
    (235, 0, "He avisado a Clara Buci de que Nicolás nos espera en Diamond City al caer la noche."),
    (240, 0, "Al cruzar las puertas, toda Diamond City ha amanecido iluminada por Navidad."),
    (250, 0, "Clara Buci ha recibido la caja de música bajo el árbol del mercado y ha comprendido qué eran los «muchos regalos»."),
    (260, 0, "Nicolás me ha entregado el último paquete del saco: un farol de esperanza y sus palabras de despedida."),
    (280, 0, "Nicolás se ha marchado al amanecer dejando una nota bajo el árbol y un farol para controlar las luces."),
    (300, 1, "La Navidad ha vuelto al Yermo. (Misión completada)"),
]

# Objectives: (obj_id, text, target_alias_index) — 100% libres de spoilers previos
QUEST_OBJECTIVES_ES = [
    (5, "Sintoniza «Señal invernal débil (104.7 MHz)» en tu Pip-Boy y escucha el mensaje", None),
    (10, "Dirígete a la zona marcada en el mapa (Colinas del Invierno)", ALIAS_ZONA_SENAL_CLARA),
    (15, "Sintoniza 104.7 MHz y sigue el pitido hasta alcanzar el 100% junto a la escotilla", None),
    (20, "Entra en el Refugio de Clara Buci y habla con ella", ALIAS_CLARA),
    (30, "Recoge la válvula de transmisión intacta en el refugio", ALIAS_VALVULA_CLARA),
    (35, "Recoge la bombilla cálida de adorno en el refugio", ALIAS_BOMBILLA_CLARA),
    (40, "Repara el radioaficionado de Clara con la válvula", ALIAS_RADIO_CLARA),
    (45, "Coloca la bombilla cálida en el árbol de Clara", ALIAS_TREE_CLARA),
    (48, "Emite la cinta de la madre desde el radioaficionado de Clara", ALIAS_RADIO_CLARA),
    (50, "Habla con Clara sobre la señal de respuesta (106.3 MHz)", ALIAS_CLARA),
    (60, "Sintoniza «Melodía del Norte (106.3 MHz)» y sigue la señal hasta su origen en las colinas", ALIAS_SANTA),
    (70, "Habla con el desconocido junto a la hoguera", ALIAS_SANTA),
    (100, "Chispa 1: Sigue la pista del oeste y habla con el responsable del puesto de agua", ALIAS_TOMAS),
    (110, "Chispa 1: Repara la bomba manual de Tomás", ALIAS_BOMB_TOMAS),
    (120, "Chispa 1: Cuéntale a Nicolás la historia de Tomás", ALIAS_SANTA),
    (130, "Chispa 1: Deposita el regalo de Tomás dentro de su nevera del camino", ALIAS_COOLER_TOMAS),
    (140, "Chispa 2: Visita el taller solitario al suroeste del claro", ALIAS_MATEO),
    (150, "Chispa 2: Busca el mecanismo de cuerda intacto en el campamento abandonado al noreste del taller", ALIAS_MECANISMO_MATEO),
    (155, "Chispa 2: Entrega el mecanismo de cuerda a Mateo", ALIAS_MATEO),
    (160, "Chispa 2: Cuéntale a Nicolás la historia de Mateo", ALIAS_SANTA),
    (180, "Reúnete con Nicolás en el Claro del Invierno", ALIAS_SANTA),
    (190, "Acude con Nicolás al paso del suroeste (Tregua de medianoche)", ALIAS_CALEB),
    (195, "Habla con Caleb en el campamento oeste de los saqueadores", ALIAS_CALEB),
    (196, "Habla con Marta en el campamento este de la caravana", ALIAS_MARTA),
    (200, "Media entre ambos campamentos para cerrar una tregua pacífica (o usa la Campana)", None),
    (220, "Habla con Nicolás junto al fuego de la tregua", ALIAS_SANTA),
    (230, "Avisa a Clara Buci en su refugio y acude a Diamond City", ALIAS_CLARA),
    (240, "Entra en Diamond City y acércate al árbol del mercado", ALIAS_SANTA),
    (250, "Habla con Clara Buci junto al árbol de Diamond City", ALIAS_CLARA),
    (260, "Recoge el último regalo de Nicolás junto al árbol", ALIAS_SANTA),
    (280, "Regresa más tarde a Diamond City para ver el legado de Nicolás", None),
]

# Asignación determinista de FormIDs para DIAL/INFO (>= 0x01000900, saltando 0x01000AF0..0x01000FFF)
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
# SALUTACIONES GREE — Partición completa [0, ∞) por PNJ (evaluadas arriba -> abajo)
# ==============================================================================
GREETING_INFOS = [
    # --- 1. CLARA BUCI ---
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 260.0)],
        "",
        [("Todavía miro las guirnaldas de la plaza cada noche y no me lo creo. Gracias por no reírte de un cuento viejo.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 250.0), ("stage", OP_LT, 260.0)],
        "",
        [("Nicolás dice que guarda el último paquete para ti junto al árbol. Habla con él antes de que se marche.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 240.0), ("stage", OP_LT, 250.0)],
        "PH_CFIN_0",
        [("¡Mira todo el mercado! Nunca había visto tantas luces encendidas en Diamond City.", "")],
        tsce_fid=FID_SCEN_CLARA_FINDC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 235.0), ("stage", OP_LT, 240.0)],
        "",
        [("Ya he recogido mis cosas. Nos vemos junto al árbol del mercado de Diamond City.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
        "PH_CAV_0",
        [("Has vuelto... ¿Ocurre algo ahí fuera? Creía que aquella emisión se había perdido para siempre.", "")],
        tsce_fid=FID_SCEN_CLARA_AVISODC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 50.0), ("stage", OP_LT, 230.0)],
        "",
        [("Ten cuidado buscando el origen de esa señal en 106.3 MHz. Aquí te esperaré por si descubres quién nos respondió.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
        "PH_CRESP_B0",
        [("¡Espera, no te muevas! ¿Estás oyendo eso en el receptor? Alguien está contestando en otra frecuencia...", "")],
        tsce_fid=FID_SCEN_CLARA_RESPUESTA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 30.0), ("stage", OP_LT, 40.0)],
        "",
        [("Solo ha quedado estática al terminar la cinta... Al menos la luz del árbol quedó bonita un rato.", "")],
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_GE, 10.0), ("stage", OP_LT, 30.0)],
        "PH_CPREP_HUB",
        [("Aquí seguimos. ¿Cómo va el transmisor y la luz del arbolito?", "")],
        tsce_fid=FID_SCEN_CLARA_PREP,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_CLARA,
        [("stage", OP_LT, 10.0)],
        "PH_CINT_B0",
        [("Ey... despacio, no llevo armas. ¿De verdad has seguido mi señal hasta aquí abajo? Soy Clara Buci.", "")],
        tsce_fid=FID_SCEN_CLARA_INTRO,
        intv_phase=0,
    ),

    # --- 2. NICOLÁS / SANTA ---
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 260.0)],
        "",
        [("Guarda ese farol para cuando el frío vuelva a apretar, viajero. Nos veremos donde haga falta encender una luz.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 240.0), ("stage", OP_LT, 260.0)],
        "PH_SFIN_0",
        [("Míralos a todos bajo las luces del mercado. Aún queda un último paquete en el saco antes de marcharme.", "")],
        tsce_fid=FID_SCEN_SANTA_FINDC,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 220.0), ("stage", OP_LT, 240.0)],
        "",
        [("Te espero al caer la noche junto al árbol de Diamond City. No olvides avisar primero a Clara Buci.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 190.0), ("stage", OP_LT, 220.0)],
        "PH_STREG_HUB",
        [("Mantén la calma y tiende la mano antes que el hierro. Esta noche nadie tiene por qué sangrar aquí.", "")],
        tsce_fid=FID_SCEN_SANTA_TREGUA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 180.0), ("stage", OP_LT, 190.0)],
        "",
        [("Vamos hacia el paso elevado del suroeste. Queda poco antes de que caiga la noche sobre esa caravana.", "")],
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0)],
        "PH_SCHIS_HUB",
        [("El fuego sigue encendido, viajero. ¿Qué has visto ahí fuera en la Commonwealth?", "")],
        tsce_fid=FID_SCEN_SANTA_CHISPAS,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_SANTA,
        [("stage", OP_LT, 80.0)],
        "PH_SINT_B0",
        [("Puedes bajar el arma, viajero. Aquí arriba solo hay un viejo junto a una hoguera mirando un mapa que ya no reconoce.", "")],
        tsce_fid=FID_SCEN_SANTA_INTRO,
        intv_phase=0,
    ),

    # --- 3. TOMÁS (Chispa 1 — partición disjunta estricta sin solapes) ---
    _make_gree(
        FID_NPC_TOMAS,
        [("glob", OP_EQ, 4.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("Esta bufanda y el termo aparecieron dentro de la nevera sin una nota... Gracias, sea quien sea el ángel que pasó por aquí.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("glob", OP_GE, 2.0, FID_GLOB_CHISPA1_STATE), ("glob", OP_LT, 4.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("La bomba vuelve a sacar agua limpia como antes. Gracias por echarme una mano sin pedir nada a cambio; cuéntaselo a tu amigo del claro cuando vuelvas.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "PH_TOM_B0",
        [("No te acerques demasiado si te impresiona la cara... Si vienes por agua de la nevera, me temo que la bomba lleva dos días rota.", "")],
        tsce_fid=FID_SCEN_TOMAS_INTRO,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_LT, 80.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("Buenas, viajero. Si tienes sed, coge una botella de la nevera; cuando la bomba funcione volveré a llenarla.", "")],
    ),
    _make_gree(
        FID_NPC_TOMAS,
        [("stage", OP_GE, 180.0), ("glob", OP_LT, 2.0, FID_GLOB_CHISPA1_STATE)],
        "",
        [("Buenas, viajero. Si tienes sed, coge una botella de la nevera; cuando la bomba funcione volveré a llenarla.", "")],
    ),

    # --- 4. MATEO (Chispa 2 — partición disjunta estricta sin solapes) ---
    _make_gree(
        FID_NPC_MATEO,
        [("glob", OP_GE, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("La caja de música vuelve a sonar limpia. Dile a tu amigo del abrigo rojo que no deje de recordar esa melodía.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 0.0, FID_GLOB_CHISPA2_STATE)],
        "PH_MAT_B0",
        [("La gente suele entrar aquí esperando munición y se queda mirando ositos cosidos y juguetes rotos. Pasa y mira.", "")],
        tsce_fid=FID_SCEN_MATEO_INTRO,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 1.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("El campamento de chatarrero abandonado está un trecho al noreste del taller, junto a un farol y una mesa vieja. En cuanto tengas el mecanismo de cuerda intacto, tráemelo.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 80.0), ("stage", OP_LT, 180.0), ("glob", OP_EQ, 2.0, FID_GLOB_CHISPA2_STATE)],
        "PH_MAT_ENT_B0",
        [("¡Has vuelto! Dime que lograste rescatar ese mecanismo de cuerda intacto para la caja de estrellas.", "")],
        tsce_fid=FID_SCEN_MATEO_ENTREGA,
        intv_phase=0,
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_LT, 80.0), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("Solo soy un viejo chapucero recomponiendo juguetes viejos, viajero. Ten buen camino.", "")],
    ),
    _make_gree(
        FID_NPC_MATEO,
        [("stage", OP_GE, 180.0), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
        "",
        [("Solo soy un viejo chapucero recomponiendo juguetes viejos, viajero. Ten buen camino.", "")],
    ),

    # --- 5. CALEB (Chispa 3) ---
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_GE, 210.0)],
        "",
        [("Solo por esta noche, los rifles se quedan en el suelo. El chico ya está entrando en calor con esas medicinas.", "")],
    ),
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_LT, 210.0), ("glob", OP_GE, 1.0, FID_GLOB_PROVISIONS_GIVEN)],
        "",
        [("El chico ya está tomando los antibióticos en la tienda. Ve a la caravana de Marta al este y dile que hemos bajado las armas.", "")],
    ),
    _make_gree(
        FID_NPC_CALEB,
        [("stage", OP_LT, 210.0), ("glob", OP_EQ, 0.0, FID_GLOB_PROVISIONS_GIVEN)],
        "PH_CAL_B0",
        [("¡Ni un paso más! ¿Qué clase de trampa es aparecer con un viejo de abrigo rojo y las manos vacías?", "")],
        tsce_fid=FID_SCEN_CALEB_TREGUA,
        intv_phase=0,
    ),

    # --- 6. MARTA (Chispa 3) ---
    _make_gree(
        FID_NPC_MARTA,
        [("stage", OP_GE, 210.0)],
        "",
        [("Al amanecer seguiremos hacia Diamond City. Quién nos iba a decir que compartiríamos fuego con saqueadores.", "")],
    ),
    _make_gree(
        FID_NPC_MARTA,
        [("stage", OP_LT, 210.0)],
        "PH_MAR_B0",
        [("¡Son saqueadores! Si bajamos las escopetas un solo segundo nos vaciarán la caravana antes de medianoche.", "")],
        tsce_fid=FID_SCEN_MARTA_TREGUA,
        intv_phase=0,
    ),
]

for _i in range(1, len(GREETING_INFOS)):
    GREETING_INFOS[_i]["prev_fid"] = GREETING_INFOS[_i - 1]["info_fid"]


# ==============================================================================
# 13 ESCENAS AISLADAS EDG (Cada SCEN termina en PH_EXIT vacía)
# ==============================================================================
SCENE_DEFINITIONS = [
    # --------------------------------------------------------------------------
    # ESCENA 1 — NEY_Scen_Clara_Intro (Stage < 10, 3 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_INTRO,
        "edid": "NEY_Scen_Clara_Intro",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CINT_B0", "PH_CINT_B1", "PH_CINT_B2", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Descubrimiento (cero spoilers)
                "options": [
                    _make_opt(
                        "Capté tu emisión en 104.7 MHz cerca de aquí. ¿Necesitas ayuda, o por qué transmitías desde un sótano?",
                        "¿Por qué emitías?",
                        [(
                            "Me alivia que no seas un saqueador... Llevo semanas intentando poner a punto este transmisor viejo. "
                            "No es una llamada de socorro normal, buscaba algo muy concreto... una historia de cuando era niña.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Veo un árbol seco en el rincón y una mesa con cables. ¿Estás montando algún puesto aquí abajo?",
                        "¿Qué es ese árbol?",
                        [(
                            "Ojalá fuera tan práctico. Estoy intentando recrear un recuerdo que me dejó mi madre antes de morir. "
                            "En un lugar tan oscuro como este, suena absurdo... pero necesitaba intentarlo una vez.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Parece un refugio tranquilo, aunque bastante escondido. ¿Llevas mucho tiempo viviendo sola aquí?",
                        "¿Vives sola aquí?",
                        [(
                            "Desde que perdí a mi madre en los caminos. No tengo mucho, apenas una radio vieja, sus notas "
                            "y estas cuatro paredes, pero aquí nadie me molesta.",
                            "",
                        )],
                        loop_phase=(0, "PH_CINT_B0"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Solo estaba explorando la zona. Luego hablamos, Clara.",
                        "Ahora vuelvo.",
                        [("Está bien... Si te quedas por aquí abajo, no toques los cables de la mesa.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — Historia y piezas
                "options": [
                    _make_opt(
                        "¿Qué historia te contaba tu madre exactamente? Tengo curiosidad por saber qué buscas con esa radio.",
                        "Cuéntame esa historia.",
                        [(
                            "Me decía que si alguna vez el invierno se volvía demasiado oscuro, encendiera una luz en una rama "
                            "que no perdiera su color y emitiera nuestra canción por el aire. Así, un viejo viajero de abrigo "
                            "rojo —Santa Claus, decía ella— sabría encontrarnos y traería muchos regalos. Sé que suena a cuento "
                            "infantil, pero me queda su cinta.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Llevo tiempo recorriendo la Commonwealth, Clara. En el Yermo nadie acude por escuchar una canción por radio.",
                        "Es solo un cuento.",
                        [(
                            "Lo sé mejor que nadie. No espero un trineo bajando del cielo... solo necesito oír la cinta de mi "
                            "madre una vez por esa antena y ver esa luz encendida, aunque nadie responda.",
                            "",
                        )],
                        loop_phase=(1, "PH_CINT_B1"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Si de verdad quieres poner en marcha el equipo para probar esa cinta, dime exactamente qué necesitas.",
                        "¿Qué piezas te faltan?",
                        [(
                            "La radio tiene la válvula de transmisión quemada, y al arbolito le falta una bombilla que no estalle "
                            "al enchufarla. Tenía unos repuestos guardados en la mesa del fondo del sótano, pero con los nervios "
                            "ni he tenido fuerzas de instalarlos.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Déjame pensarlo un momento, Clara. Ahora vuelvo.",
                        "Luego seguimos.",
                        [("Aquí estaré. No voy a ninguna parte.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 3,
                "phase_idx": 2,  # Beat 2 — Compromiso
                "options": [
                    _make_opt(
                        "¿Qué hay grabado en esa cinta que guardas con tanto cuidado?",
                        "¿Qué cinta grabó tu madre?",
                        [(
                            "Su voz despidiéndose de mí... y una vieja melodía navideña que tarareaba antes de dormir. "
                            "Dejé la transcripción y su cuento sobre la mesa de la radio, por si quieres leerlos.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "¿Cómo encontraste el árbol y las piezas para montar este rincón en un sótano?",
                        "Sobre tu refugio...",
                        [(
                            "Recogiendo lo poco que sobrevivió en viejos almacenes antes del invierno. Mi madre siempre decía "
                            "que guardar una rama verde es no rendirse.",
                            "",
                        )],
                        loop_phase=(2, "PH_CINT_B2"),
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Cuenta conmigo. Buscaré la válvula y la bombilla en la mesa del fondo, repararé la radio y encenderemos el árbol.",
                        "Te ayudaré a montarlo.",
                        [(
                            "Gracias de verdad por no reírte de mí. Las piezas deberían estar justo en aquella mesa del fondo; "
                            "cuando la radio funcione y la bombilla luzca, pon la cinta de mi madre.",
                            "",
                        )],
                        loop_phase=(3, "PH_EXIT"),
                        tiqs_stage=10,
                        conds=[("stage", OP_LT, 10.0)],
                    ),
                    _make_opt(
                        "Ahora mismo me pongo con ello o vuelvo en un minuto.",
                        "Ahora vuelvo.",
                        [("Aquí te espero.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 2 — NEY_Scen_Clara_Prep (Stage 10..29, Hub CTDA + PH_EXIT)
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
                            "No encuentro la válvula para el radioaficionado. ¿Dónde dijiste que estaba?",
                            "¿Dónde está la válvula?",
                            [("En la mesa de repuestos, junto a la pared del fondo del sótano. Cógela y colócala directamente en la radio.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("item", OP_EQ, 0.0, FID_MISC_VALVULA)],
                        ),
                        _make_var(
                            "Ya tengo la válvula en la mano. ¿Solo tengo que acercarme a la radio?",
                            "¿Cómo arreglo la radio?",
                            [("Sí, acércate al radioaficionado de mi mesa y cámbiala. En cuanto quede lista, solo faltará el árbol para poder emitir.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("item", OP_GE, 1.0, FID_MISC_VALVULA)],
                        ),
                        _make_var(
                            "La radio ya zumba perfectamente. ¿Emito la cinta ahora o falta algo?",
                            "¿Emitimos ya la cinta?",
                            [("¡Espera! Falta encender el arbolito del rincón con su bombilla. Sin luz verde que acompañe a la cinta, el ritual de mi madre estaría incompleto.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                        _make_var(
                            "La radio está lista y el árbol encendido. ¿Ponemos ya la cinta al aire?",
                            "¿Todo listo para emitir?",
                            [("Sí, por favor. Acércate al radioaficionado y pulsa emitir cuando quieras.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_RADIO_REPAIRED), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                    ]),
                    _make_slot([
                        _make_var(
                            "¿Dónde está la bombilla para el árbol? No quiero tocar nada que no deba.",
                            "¿Dónde está la bombilla?",
                            [("Está junto a la válvula en la mesa de repuestos del fondo. Cógela y acércate al arbolito del rincón.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT), ("item", OP_EQ, 0.0, FID_MISC_BOMBILLA)],
                        ),
                        _make_var(
                            "Ya tengo la bombilla conmigo. ¿La coloco directamente en el árbol?",
                            "¿Dónde pongo la bombilla?",
                            [("Sí, colócala en las ramas del arbolito junto a la esquina. Verás qué distinto se ve el sótano.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_EQ, 0.0, FID_GLOB_CLARA_TREE_LIT), ("item", OP_GE, 1.0, FID_MISC_BOMBILLA)],
                        ),
                        _make_var(
                            "Hace mucho que no veía un árbol iluminado así aquí abajo. Le da otra cara al refugio.",
                            "El árbol ilumina el sótano.",
                            [("Verdad que sí... Por un segundo casi parece que ahí fuera no todo esté en ruinas.", "")],
                            loop_phase=(0, "PH_CPREP_HUB"),
                            conds=[("stage", OP_LT, 30.0), ("glob", OP_GE, 1.0, FID_GLOB_CLARA_TREE_LIT)],
                        ),
                    ]),
                    _make_opt(
                        "¿Crees que tu madre llegó a pensar alguna vez que alguien oiría esta cinta?",
                        "Sobre tu madre...",
                        [("Ella decía que lo importante no era saber quién escucha, sino atreverse a encender una luz pequeña aunque creas que estás sola.", "")],
                        loop_phase=(0, "PH_CPREP_HUB"),
                        conds=[("stage", OP_LT, 30.0)],
                    ),
                    _make_opt(
                        "Manos a la obra. Ahora vuelvo.",
                        "Voy a prepararlo.",
                        [("Aquí te miro, viajero.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 3 — NEY_Scen_Clara_Respuesta (Stage 40..59, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CLARA_RESPUESTA,
        "edid": "NEY_Scen_Clara_Respuesta",
        "actor_idx": ALIAS_CLARA,
        "phases": ["PH_CRESP_B0", "PH_CRESP_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Asombro sin spoilers
                "options": [
                    _make_opt(
                        "Espera... esa melodía de respuesta en 106.3 MHz viene justo después de cortar nuestra cinta. ¿Tienes idea de quién puede transmitir desde las colinas?",
                        "¿Quién emite en 106.3 MHz?",
                        [(
                            "¡Yo no había oído esa frecuencia en la vida! Y no es una grabación en bucle cualquiera... "
                            "ha saltado justo al terminar la voz de mi madre. Viene de un punto muy concreto al noroeste de aquí.",
                            "",
                        )],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "No te hagas ilusiones tan rápido, Clara. En el Yermo hay transmisores de socorro viejos o trampas de saqueadores que repiten música.",
                        "Puede ser una trampa.",
                        [(
                            "Lo sé, y justo por eso no me atrevo a subir sola... pero la señal es limpia y cálida. "
                            "Si hubiera alguien ahí fuera que de verdad nos ha respondido, no puedo quedarme con la duda toda la vida.",
                            "",
                        )],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Mi Pip-Boy también ha captado el canal 106.3 MHz. Puedo triangular la potencia exactamente igual que hice con tu refugio.",
                        "El Pip-Boy marca el rumbo.",
                        [("Entonces la respuesta está ahí arriba, en algún claro de las colinas del noroeste.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Déjame revisar la frecuencia en mi Pip-Boy un momento.",
                        "Luego hablamos.",
                        [("Avísame antes de salir si decides subir a mirar.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — Decisión realista de salir a investigar
                "options": [
                    _make_opt(
                        "Si por pura casualidad hubiera un hombre de abrigo rojo esperando junto a esa antena... ¿qué quieres que le diga?",
                        "¿Y si es del cuento?",
                        [("Dile que Clara Buci siguió encendiendo la luz cada invierno. Pero ten los ojos bien abiertos ahí fuera, viajero.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Debería estar muy lejos alguien con equipo operativo en estas colinas. ¿Nunca oíste rumores de otro radioaficionado por aquí?",
                        "¿Otro radioaficionado?",
                        [("Nunca en esta banda. Si alguien encendió una emisora para contestarnos, debe de llevar poco tiempo o escondido muy arriba.", "")],
                        loop_phase=(1, "PH_CRESP_B1"),
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "No vayas tú sola: iré yo a las colinas del noroeste para averiguar quién está emitiendo esa melodía en 106.3 MHz. Quédate a salvo aquí abajo.",
                        "Iré a comprobar quién es.",
                        [(
                            "Gracias, de corazón. Sea un viejo radioaficionado solitario o lo que quede de una baliza antigua, "
                            "vuelve a contármelo cuando lo descubras.",
                            "",
                        )],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=50,
                        conds=[("stage", OP_GE, 40.0), ("stage", OP_LT, 50.0)],
                    ),
                    _make_opt(
                        "Salgo en cuanto revise mi equipo.",
                        "Ahora salgo.",
                        [("Ten muchísimo cuidado en las colinas.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 4 — NEY_Scen_Santa_Intro (Stage < 80, 3 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_SANTA_INTRO,
        "edid": "NEY_Scen_Santa_Intro",
        "actor_idx": ALIAS_SANTA,
        "phases": ["PH_SINT_B0", "PH_SINT_B1", "PH_SINT_B2", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Desconocido (prohibido decir Nicolás, Lista, Tomás, Mateo)
                "options": [
                    _make_opt(
                        "He seguido esa melodía en 106.3 MHz desde un sótano cerca de aquí. ¿Quién eres tú y por qué respondiste a la cinta de una desconocida?",
                        "¿Quién eres y qué haces aquí?",
                        [(
                            "Me llaman Nicolás... aunque hace siglos la gente me daba nombres más largos. Oí encenderse una pequeña "
                            "luz en medio del barro y sonar una vieja canción por la radio. Alguien tenía que acudir a responderle, "
                            "aunque este mundo ya no parezca lugar para mí.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Ese abrigo rojo, la barba... Llevo años viendo de todo en la Commonwealth, pero no un hombre vestido así junto a una fogata. ¿Qué estás mirando en esa mesa?",
                        "¿Cómo terminaste aquí?",
                        [(
                            "Me llamo Nicolás. Y esto es un libro demasiado viejo para esta tierra. Desde que cayeron las bombas "
                            "observo este mundo sin saber dónde encajo ya. Hoy por fin oí una llamada limpia... y aun así no estoy "
                            "seguro de poder abrir este saco.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Me envía la chica que emitió la cinta en 104.7 MHz, Clara Buci. Solo quería saber si quien respondía era un peligro o alguien de fiar.",
                        "Vengo de parte de Clara.",
                        [(
                            "Soy Nicolás, amigo mío, y no hay peligro junto a este fuego. Puedes sentarte si traes frío. "
                            "Pero antes de prometerle nada a Clara, necesito aclararme conmigo mismo.",
                            "",
                        )],
                        loop_phase=(1, "PH_SINT_B1"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Dame un minuto junto al fuego para respirar.",
                        "Solo estaba mirando.",
                        [("La hoguera no se apaga, viajero.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — La duda y La Lista del Yermo
                "options": [
                    _make_opt(
                        "Si has bajado hasta aquí por Clara, ¿qué te detiene ahora? ¿Qué tiene ese libro que te pesa tanto?",
                        "¿Por qué dudas con ese saco?",
                        [(
                            "Se llama La Lista del Yermo. En 2076 era muy fácil dividir el mundo en Buenos y Malos: sobraba comida "
                            "y había leyes. Hoy veo a gente robar latas para no morir de hambre y empuñar un rifle por puro pánico. "
                            "Si aplico mis viejas normas aquí, tengo que tachar al mundo entero y dejar el saco cerrado para siempre.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Aquí fuera sobrevive quien aprende a desconfiar primero, Nicolás. La gente hace cosas terribles solo para ver otro amanecer.",
                        "El Yermo no es bonito.",
                        [(
                            "Lo sé, y no les reprocho luchar por seguir vivos. Pero la Navidad no consiste en fingir que el mundo "
                            "es perfecto: consiste en saber si entre tantas cenizas todavía queda gente capaz de dar sin tener apenas nada.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Clara encendió su pequeño árbol sabiendo perfectamente dónde vive. No buscaba perfección; solo buscaba una chispa que demostrara que aún vale la pena esperar algo bueno.",
                        "Clara creyó sin pruebas.",
                        [(
                            "Ahí es donde me desarmas, viajero... Necesito comprobar con mis propios ojos si esas chispas existen "
                            "de verdad aquí abajo, o si Clara es el último rescoldo apagándose.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Déjame asimilar todo esto un momento.",
                        "Necesito pensarlo.",
                        [("Aquí aguardo junto al fuego.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 3,
                "phase_idx": 2,  # Beat 2 — El encargo de las Chispas
                "options": [
                    _make_opt(
                        "¿Una campana de mano en la Commonwealth? ¿En qué me va a ayudar exactamente?",
                        "¿Para qué sirve la Campana?",
                        [(
                            "Cuando la tensión esté a punto de estallar en una discusión o un encuentro armado, hazla sonar una vez. "
                            "Su tañido sereno calma los ánimos cercanos durante unos instantes para poder dialogar.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Si de verdad eres aquel hombre de los cuentos antiguos... ¿cómo te ha tratado el paso de tantos inviernos?",
                        "¿De verdad eres Santa?",
                        [(
                            "Los inviernos pasan para todos, amigo. Lo único que nos mantiene en pie no es la magia, sino las veces "
                            "que alguien elige tender la mano cuando nadie mira.",
                            "",
                        )],
                        loop_phase=(2, "PH_SINT_B2"),
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "No te quedes mirando un libro del siglo pasado, Nicolás. Dime dónde buscar esas pruebas reales y te traeré hechos, no discursos.",
                        "Te demostraré la bondad.",
                        [(
                            "Toma mis anotaciones y esta Campana de Tregua. No sirve para herir, solo para recordar que siempre "
                            "se puede hablar unos segundos antes de disparar. Al oeste, cerca de un cruce de caminos, hay alguien "
                            "que deja agua limpia al alba sin esperar gracias; al suroeste, un viejo repara juguetes rotos entre "
                            "la chatarra. Conoce sus historias y vuelve al fuego.",
                            "",
                        )],
                        loop_phase=(3, "PH_EXIT"),
                        tiqs_stage=80,
                        conds=[("stage", OP_LT, 80.0)],
                    ),
                    _make_opt(
                        "Dame un momento antes de ponerme en marcha.",
                        "Volveré enseguida.",
                        [("Cuando estés listo, viajero.", "")],
                        loop_phase=(3, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 5 — NEY_Scen_Santa_Chispas (Stage 80..179, Hub CTDA + PH_EXIT)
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
                    # PTOP — Rama Oeste / Tomás
                    _make_slot([
                        _make_var(
                            "¿Qué sabes exactamente del viajero del oeste que compartía agua limpia?",
                            "Sobre el cruce del oeste",
                            [("Solo sé por las rutas que acampa junto a un cruce al oeste de aquí, al sur de Oberland. Acércate, lee lo que ofrece y dime por qué lo hace.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "He conocido a Tomás, un necrófago que regala agua a cualquiera que pase sin chapas... pero su bomba manual está averiada.",
                            "Conocí a Tomás (Chispa 1)",
                            [("Un necrófago al que muchos apartan la vista, y aun así deja agua limpia para desconocidos... Ayúdale a reparar esa bomba para que no tenga que racionar su propia ración, y regresa conmigo.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 1.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "Tomás ya tiene su bomba funcionando otra vez. Dice que no espera ni las gracias por compartir el agua.",
                            "Bomba arreglada (Chispa 1)",
                            [("Dar cuando no te sobra nada vale mil veces más que la caridad de la abundancia. Toma esta bufanda tejida y este termo caliente de mi saco; déjalos dentro de su nevera en silencio, sin romper su pudor.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            tiqs_stage=120,
                            conds=[("glob", OP_EQ, 2.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "¿Dónde debo dejar exactamente la bufanda y el termo para Tomás?",
                            "¿Dónde dejo el regalo?",
                            [("Dentro de la nevera gratuita junto a su puesto, sin que se sienta en deuda con nadie.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 3.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                        _make_var(
                            "La bufanda y el termo quedaron en la nevera de Tomás sin que me viera.",
                            "Regalo entregado a Tomás",
                            [("Así es como se cuidan estas chispas, en voz baja. Uno menos en la columna fría de mi libro.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 4.0, FID_GLOB_CHISPA1_STATE)],
                        ),
                    ]),
                    # NTOP — Rama Suroeste / Mateo
                    _make_slot([
                        _make_var(
                            "¿Dónde queda el taller de juguetes del suroeste?",
                            "Sobre el taller del suroeste",
                            [("Más al suroeste de la vía, entre chatarra antigua. Alguien allí sigue arreglando muñecos y mecanismos viejos sin cobrar un céntimo.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Un relojero llamado Mateo repara juguetes rotos para los niños de las caravanas. Le falta un mecanismo de cuerda sano para una caja de música.",
                            "Conocí a Mateo (Chispa 2)",
                            [("Mientras alguien siga remendando cosas hermosas en medio del óxido, el mundo no se ha rendido. Busca un mecanismo intacto cerca de su taller y ayúdale a terminarla.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CHISPA2_STATE), ("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Mateo ha arreglado la caja de música de estrellas con un mecanismo intacto. Suena limpia otra vez y me pidió que te contara su historia.",
                            "Caja reparada (Chispa 2)",
                            [("Sobrevivir mantiene vivo el cuerpo, viajero, pero solo proteger algo hermoso mantiene viva el alma. Esa caja de música ya tiene dueña: será el regalo para Clara Buci cuando acabemos aquí.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            tiqs_stage=170,
                            conds=[("glob", OP_EQ, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "Esa caja de música de estrellas le va a encantar a Clara.",
                            "Regalo de Clara listo",
                            [("Y llevará la historia entera de Mateo dentro de su cuerda.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_GE, 4.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                    ]),
                    # NETO — Rama 3.ª Chispa (bloqueada hasta ChispasDone == 2)
                    _make_slot([
                        _make_var(
                            "¿Crees que con lo que he visto ya basta para demostrar que queda esperanza?",
                            "¿Son suficientes chispas?",
                            [("No tengas prisa, viajero. Aún te falta comprobar una de las dos historias de mis notas antes de sacar el saco adelante.", "")],
                            loop_phase=(0, "PH_SCHIS_HUB"),
                            conds=[("glob", OP_LT, 2.0, FID_GLOB_CHISPAS_DONE)],
                        ),
                        _make_var(
                            "Tanto Tomás como Mateo demuestran que aún hay bondad real en silencio. ¿Basta para abrir tu saco por completo?",
                            "Listos para la 3.ª Chispa",
                            [(
                                "Esas dos luces me devuelven el pulso... pero queda la prueba más difícil. Al suroeste, unos saqueadores "
                                "hambrientos tienen acorralada una caravana en un paso elevado. Toma estas provisiones y medicinas de mi saco; "
                                "caminaré contigo desarmado hasta allí para demostrar que incluso dos enemigos pueden bajar las armas una noche.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=180,
                            conds=[("glob", OP_GE, 2.0, FID_GLOB_CHISPAS_DONE)],
                        ),
                    ]),
                    _make_opt(
                        "Vuelvo en cuanto tenga novedades de los caminos.",
                        "Sigo explorando.",
                        [("Aquí me encontrarás junto al fuego.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 6 — NEY_Scen_Tomas_Intro (Stage 80..179 con Chispa1State < 2, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_TOMAS_INTRO,
        "edid": "NEY_Scen_Tomas_Intro",
        "actor_idx": ALIAS_TOMAS,
        "phases": ["PH_TOM_B0", "PH_TOM_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Carteles y encuentro
                "options": [
                    _make_opt(
                        "He leído el cartel de tu puesto y la nota de la nevera. Si eres Tomás, ¿por qué regalas agua limpia a desconocidos en mitad del camino?",
                        "Vi tus carteles de agua.",
                        [(
                            "Porque alguien tiene que hacerlo, aunque quien sujete la jarra sea un necrófago al que medio mundo "
                            "le aparta la mirada. Si un viajero no pasa sed hoy, quizá mañana tampoco apriete el gatillo tan rápido.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "No esperaba encontrar un puesto tan ordenado en este cruce. ¿No te dan problemas los saqueadores o las caravanas?",
                        "¿Cómo llevas este cruce?",
                        [(
                            "Antes me miraban con recelo, pero un trago limpio a tiempo amansa hasta al más desconfiado. Mientras la "
                            "bomba sacaba agua, nunca faltaba una botella fría en la nevera para quien llegara sin una chapa.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "Ese cartel dice «sin preguntas, sin deudas». ¿De verdad nunca cobras por el agua de la nevera?",
                        "¿Ni una chapa?",
                        [(
                            "Quien puede pagar o cambiar algo útil lo hace en el mostrador. Quien llega muerto de sed y sin nada "
                            "en los bolsillos abre la nevera y sigue andando.",
                            "",
                        )],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "Solo pasaba a ver el puesto. Cuídate, Tomás.",
                        "Buen día, Tomás.",
                        [("Buen camino, viajero.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — La bomba averiada
                "options": [
                    _make_opt(
                        "¿Qué pieza o avería tiene la bomba manual?",
                        "¿Qué le falló a la bomba?",
                        [("El pistón superior se quedó atrancado por el óxido y perdió la junta de presión. Con buena mano se puede desmontar y volver a cebar en un minuto.", "")],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "¿Has probado a pedir ayuda a algún comerciante de Oberland para repararla?",
                        "¿Nadie te ayudó antes?",
                        [("Algunos pasan deprisa cuando ven a un necrófago junto al camino. No les guardo rencor, pero ya echaba de menos oír el agua correr.", "")],
                        loop_phase=(1, "PH_TOM_B1"),
                    ),
                    _make_opt(
                        "Si el problema es la bomba manual, déjame echarle un vistazo. Sé arreglar conducciones viejas.",
                        "Arreglaré tu bomba.",
                        [("¿De verdad harías eso sin pedir chapas a cambio? Está justo ahí a mi lado, junto a los barriles. Si vuelve a sacar agua, llenaré la nevera enseguida.", "")],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=100,
                    ),
                    _make_opt(
                        "Luego me paso a ver la bomba, Tomás.",
                        "Ahora vuelvo.",
                        [("Aquí sigo, junto al mostrador.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 7 — NEY_Scen_Mateo_Intro (Stage 80..179 con Chispa2State == 0, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_MATEO_INTRO,
        "edid": "NEY_Scen_Mateo_Intro",
        "actor_idx": ALIAS_MATEO,
        "phases": ["PH_MAT_B0", "PH_MAT_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Presentación y descubrimiento (cero spoilers de caja/mecanismo/estrellas)
                "options": [
                    _make_opt(
                        "No es normal ver un taller lleno de ositos y cochecitos en mitad de la Commonwealth. ¿Eres Mateo? ¿Para quién los reparas?",
                        "¿Para quién arreglas juguetes?",
                        [(
                            "Sí, soy Mateo. Los arreglo para los críos que nacen creyendo que el mundo solo consiste en óxido y miedo. "
                            "Pero llevo días atascado con lo más especial: una vieja caja de música pintada con estrellas que tiene el "
                            "mecanismo de cuerda partido.",
                            "",
                        )],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "Nicolás me habló de ti. Dice que dejas juguetes reparados cerca de las caravanas al amanecer.",
                        "Nicolás me habló de ti.",
                        [(
                            "¿Ese hombre del abrigo rojo anda hablando de mí? Qué buen ojo tiene. Casi todos los juguetes están listos, "
                            "salvo una antigua caja de música con estrellas pintadas: tiene el mecanismo de cuerda roto y no consigo hacerla girar.",
                            "",
                        )],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "¿De dónde sacas hilos, pintura y piezas pequeñas entre tanta ruina?",
                        "¿Dónde consigues piezas?",
                        [(
                            "De despertadores viejos, grabadoras y cacharros que otros desprecian. "
                            "Casi todo tiene arreglo si le dedicas paciencia y buen pulso.",
                            "",
                        )],
                        loop_phase=(0, "PH_MAT_B0"),
                    ),
                    _make_opt(
                        "Sigue con tu trabajo, Mateo. Luego hablamos.",
                        "Solo estaba mirando.",
                        [("Ten cuidado ahí fuera, viajero.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — La caja de música y el encargo del mecanismo en el campamento
                "options": [
                    _make_opt(
                        "¿Qué melodía tiene esa caja de música de estrellas cuando logra girar?",
                        "¿Qué canción toca?",
                        [("Una canción de cuna muy antigua sobre noches tranquilas bajo las estrellas. Ojalá vuelva a sonar entera hoy.", "")],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "¿Para algún niño en concreto pensabas terminar esta caja de estrellas?",
                        "¿Tiene dueño ya?",
                        [("Aún no... Siento que está esperando a alguien que nunca perdió del todo la costumbre de mirar al cielo.", "")],
                        loop_phase=(1, "PH_MAT_B1"),
                    ),
                    _make_opt(
                        "Puedo buscarte un mecanismo de cuerda intacto. ¿Dónde debería mirar por esta zona?",
                        "Buscaré el mecanismo.",
                        [(
                            "Sigue la loma un trecho al noreste del taller hasta un pequeño campamento de chatarrero abandonado; verás un farol "
                            "encendido sobre una mesa vieja. Allí había un despertador antiguo con la cuerda intacta, y yo no puedo dejar el taller "
                            "solo con tantos juguetes fuera.",
                            "",
                        )],
                        loop_phase=(2, "PH_EXIT"),
                        tiqs_stage=140,
                    ),
                    _make_opt(
                        "Ahora mismo no puedo alejarme, Mateo. Volveré luego.",
                        "Hablamos más tarde.",
                        [("Sin prisa, viajero. La caja de estrellas seguirá esperando aquí.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 7b — NEY_Scen_Mateo_Entrega (Stage 80..179 con Chispa2State == 2, Entrega dedicada)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_MATEO_ENTREGA,
        "edid": "NEY_Scen_Mateo_Entrega",
        "actor_idx": ALIAS_MATEO,
        "phases": ["PH_MAT_ENT_B0", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Entrega dedicada tras recoger el mecanismo
                "options": [
                    _make_slot([
                        _make_var(
                            "Aquí tienes el mecanismo de cuerda intacto del campamento abandonado. Pruébalo en la caja.",
                            "Toma el mecanismo.",
                            [(
                                "¡Encaja al milímetro! Escucha cómo vuelve a sonar... Qué melodía tan limpia. Quédatela y llévale esta "
                                "historia a ese amigo tuyo que busca cosas buenas en el Yermo; sabrá a quién entregársela.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=160,
                            conds=[("item", OP_GE, 1.0, FID_MISC_MECANISMO)],
                        ),
                    ]),
                    _make_opt(
                        "¿Qué melodía dijiste que tocaba esa caja de estrellas?",
                        "¿Qué canción toca?",
                        [("Una canción de cuna muy antigua sobre noches tranquilas bajo las estrellas. Ya verás qué limpia suena en cuanto le pongamos la cuerda.", "")],
                        loop_phase=(0, "PH_MAT_ENT_B0"),
                    ),
                    _make_opt(
                        "¿Para quién pensabas guardar esta caja cuando terminara de sonar?",
                        "¿Para quién es?",
                        [("Aún no tiene nombre... Siento que está esperando a alguien que nunca perdió del todo la costumbre de mirar al cielo.", "")],
                        loop_phase=(0, "PH_MAT_ENT_B0"),
                    ),
                    _make_opt(
                        "Dame un momento antes de entregártelo, Mateo.",
                        "Un momento.",
                        [("Aquí te espero con las pinzas listas.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 8 — NEY_Scen_Caleb_Tregua (Stage < 210, 2 Beats + PH_EXIT)
    # --------------------------------------------------------------------------
    {
        "scen_fid": FID_SCEN_CALEB_TREGUA,
        "edid": "NEY_Scen_Caleb_Tregua",
        "actor_idx": ALIAS_CALEB,
        "phases": ["PH_CAL_B0", "PH_CAL_B1", "PH_EXIT"],
        "actions": [
            {
                "action_idx": 1,
                "phase_idx": 0,  # Beat 0 — Tensión y revelación de fiebre/hambre (cero menciones previas)
                "options": [
                    _make_opt(
                        "Mira nuestras manos, Caleb: ni el viejo ni yo hemos levantado un arma. ¿Qué está pasando exactamente para estar tan acorralados aquí?",
                        "Nicolás viene desarmado.",
                        [(
                            "¿Que qué pasa? Llevamos cuatro días sin probar bocado limpio y uno de mis chicos está ardiendo de fiebre "
                            "ahí detrás. Si no conseguimos comida y medicinas antes del amanecer, no pasa de esta noche. "
                            "¡Por eso estamos apuntando a esa caravana!",
                            "",
                        )],
                        loop_phase=(1, "PH_CAL_B1"),
                        tiqs_stage=202,
                    ),
                    _make_opt(
                        "Si abres fuego contra ese carro, ambos bandos vais a caer en el mismo barro. Habla conmigo antes de jalar el gatillo.",
                        "Si disparas morirán todos.",
                        [(
                            "¡Hablar no quita la fiebre a un chaval ni llena un estómago vacío! Dime por qué tendría que fiarme "
                            "de vosotros y de esa caravana.",
                            "",
                        )],
                        loop_phase=(1, "PH_CAL_B1"),
                        tiqs_stage=202,
                    ),
                    _make_opt(
                        "¿Cuántos sois exactamente en el paso y quién manda aquí?",
                        "¿Quién está contigo?",
                        [("Yo respondo por los míos, y somos gente que no ha comido caliente en días. No des un paso más hacia el fuego.", "")],
                        loop_phase=(0, "PH_CAL_B0"),
                    ),
                    _make_opt(
                        "Quieto un segundo, voy a mirar primero qué necesita todo el mundo aquí.",
                        "No te muevas.",
                        [("Sin movimientos bruscos. Estamos al límite.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — Escuchar primero y decidir medicinas o mediación entre ambos campamentos
                "options": [
                    _make_slot([
                        _make_var(
                            "Hablé ya con Marta en la caravana del este: compartirá agua limpia si bajáis las armas, y además traigo las medicinas de Nicolás para tu chico.",
                            "Marta acepta + dar medicinas.",
                            [("¿Agua limpia y antibióticos sin pedir nada a cambio? Chicos, bajad los rifles ahora mismo. Esta noche nadie toca esa caravana.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_MARTA_HEARD), ("item", OP_GE, 1.0, FID_MISC_PROVISIONES)],
                        ),
                        _make_var(
                            "Nicolás trajo comida caliente y antibióticos justo para esto. Dáselos ya al chico en la tienda; después iré al este a convencer a Marta.",
                            "Dar medicinas al chico ahora.",
                            [(
                                "¿Nos das los antibióticos sin esperar nada? Gracias... se los llevo al chico a la tienda ahora mismo. "
                                "Pero el trato no cierra hasta que convenzas a Marta en la caravana del este de que no nos disparen.",
                                "",
                            )],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=206,
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_MARTA_HEARD), ("item", OP_GE, 1.0, FID_MISC_PROVISIONES)],
                        ),
                        _make_var(
                            "¿Cómo aguanta el chico ahí dentro de la tienda?",
                            "¿Cómo está el chico?",
                            [("Tiritando en el saco de dormir... Sin agua limpia ni medicinas no llega al amanecer.", "")],
                            loop_phase=(1, "PH_CAL_B1"),
                            conds=[("item", OP_EQ, 0.0, FID_MISC_PROVISIONES)],
                        ),
                    ]),
                    _make_slot([
                        _make_var(
                            "Vengo de la caravana de Marta al este: acepta compartir agua limpia y el fuego hasta el amanecer si dejáis su carro en paz.",
                            "Marta acepta compartir agua.",
                            [("¿De verdad esa caravana compartiría agua sin trampa...? Vale: bajad los rifles, chicos. Una noche de tregua junto al fuego hasta que salga el sol.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_MARTA_HEARD)],
                        ),
                        _make_var(
                            "Mantén los rifles bajos unos minutos: voy a cruzar al campamento del este para hablar con la líder de la caravana.",
                            "Iré a hablar con Marta.",
                            [("Hazlo rápido. La noche se cierra y la fiebre del chico sube cada hora.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_MARTA_HEARD)],
                        ),
                    ]),
                    _make_opt(
                        "¿Por qué te fías de hablar conmigo si lleváis días acorralados?",
                        "¿Por qué me escuchas?",
                        [("Porque ese viejo del abrigo rojo ha venido desarmado al medio del claro. Eso no se ve dos veces en la Commonwealth.", "")],
                        loop_phase=(1, "PH_CAL_B1"),
                    ),
                    _make_opt(
                        "Espera aquí con tu gente; voy a revisar el otro campamento.",
                        "Vuelvo enseguida.",
                        [("Sin movimientos bruscos. Aquí esperamos.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 9 — NEY_Scen_Marta_Tregua (Stage < 210, 2 Beats + PH_EXIT)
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
                        "Tranquila, Marta. El hombre del abrigo rojo ha venido desarmado para mediar antes de que nadie dispare. ¿Por qué no queréis ni oírlos?",
                        "Venimos a evitar un tiroteo.",
                        [("Son saqueadores armados hasta los dientes. Si bajamos las escopetas un minuto nos robarán la carga y nos dejarán congelarnos sin agua ni suministros.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                        tiqs_stage=204,
                    ),
                    _make_opt(
                        "¿Qué transportáis en ese carro para arriesgaros a cruzar este paso de noche?",
                        "¿Qué lleváis en el carro?",
                        [("Víveres para Diamond City y agua limpia. Si nos asaltan aquí arriba, media semana de camino se habrá ido al traste.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                        tiqs_stage=204,
                    ),
                    _make_opt(
                        "Nadie quiere un baño de sangre aquí, Marta. Respira hondo un segundo.",
                        "Mantén la calma.",
                        [("Con el dedo en el gatillo todo el día es fácil decirlo... pero te escucho.", "")],
                        loop_phase=(0, "PH_MAR_B0"),
                    ),
                    _make_opt(
                        "Mantén la calma un momento, voy a hablar con ellos.",
                        "Quédate a cubierto.",
                        [("No te alejes mucho, por favor.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
            {
                "action_idx": 2,
                "phase_idx": 1,  # Beat 1 — Requiere conocer el motivo de Caleb antes de cerrar la tregua
                "options": [
                    _make_slot([
                        _make_var(
                            "Caleb ya ha bajado el rifle: entregué las medicinas de Nicolás a su chico con fiebre en la tienda del oeste. Solo piden agua limpia y paz junto al fuego hasta el amanecer.",
                            "Ya di medicinas; cierra tregua.",
                            [(
                                "¿Que ya les diste tus medicinas y han bajado los rifles...? Maldita sea, si solo intentaban salvar a un chaval, trato hecho. "
                                "Compartiremos agua limpia junto al fuego de Nicolás hasta el alba.",
                                "",
                            )],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CALEB_HEARD), ("glob", OP_GE, 1.0, FID_GLOB_PROVISIONS_GIVEN)],
                        ),
                        _make_var(
                            "No atacan por gusto, Marta: uno de sus chicos arde en fiebre en la tienda del oeste. Si compartes agua limpia y te sientas con Nicolás, Caleb promete no tocar tu carro.",
                            "Su chico muere de fiebre.",
                            [("Maldita sea... si solo buscan salvar a un chaval con fiebre, está bien. Compartiré agua limpia si Caleb aparta a su gente de la carga hasta el alba.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            tiqs_stage=210,
                            conds=[("glob", OP_GE, 1.0, FID_GLOB_CALEB_HEARD), ("glob", OP_EQ, 0.0, FID_GLOB_PROVISIONS_GIVEN)],
                        ),
                        _make_var(
                            "No creo que ataquen por capricho. Voy a cruzar al campamento del oeste para averiguar qué necesita Caleb.",
                            "Iré a hablar con Caleb.",
                            [("No me fío de un saqueador a ciegas. Si de verdad tienen otra razón además de robarnos el carro, ve a hablar con Caleb al oeste y vuelve a contármelo.", "")],
                            loop_phase=(2, "PH_EXIT"),
                            conds=[("glob", OP_EQ, 0.0, FID_GLOB_CALEB_HEARD)],
                        ),
                    ]),
                    _make_opt(
                        "Si consigo que Caleb baje el arma primero, ¿te sentarías junto al fuego central hasta que salga el sol?",
                        "¿Si ellos ceden primero?",
                        [("Si veo caer esos rifles al suelo y respetan la carga del carro, yo misma aparto la escopeta de la vista.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                    ),
                    _make_opt(
                        "Nicolás ha traído provisiones en su saco y espera en el centro del claro entre ambos campamentos.",
                        "Sobre el plan de Nicolás.",
                        [("Ese viejo tiene más valor que cualquiera de nosotros, pero primero necesito saber qué pretende Caleb ahí al oeste.", "")],
                        loop_phase=(1, "PH_MAR_B1"),
                    ),
                    _make_opt(
                        "Vuelvo enseguida, Marta.",
                        "Ahora vuelvo.",
                        [("Avísame en cuanto hables con ellos.", "")],
                        loop_phase=(2, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 10 — NEY_Scen_Santa_Tregua (Stage 190..219, Hub CTDA + PH_EXIT)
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
                            "Caleb y Marta han bajado las armas y comparten el fuego hasta el amanecer. Nadie ha disparado ni una bala.",
                            "La tregua funcionó.",
                            [(
                                "Mira esta página: aquí ponía «Malos». La tacho para siempre. Si dos enemigos pueden compartir pan "
                                "sin disparar en mitad del fin del mundo, este mundo merece la Navidad. Ve al sótano de Clara Buci, "
                                "dile que quien oyó su canción os espera esta noche en Diamond City.",
                                "",
                            )],
                            loop_phase=(1, "PH_EXIT"),
                            tiqs_stage=220,
                            conds=[("stage", OP_GE, 210.0)],
                        ),
                        _make_var(
                            "Todavía nos apuntan con los dedos en el gatillo, Nicolás. No va a ser fácil convencerlos.",
                            "Aún hay mucha tensión.",
                            [("Empieza por escuchar qué teme cada uno. El miedo ruge fuerte, pero casi siempre pide ayuda en voz baja.", "")],
                            loop_phase=(0, "PH_STREG_HUB"),
                            conds=[("stage", OP_LT, 210.0)],
                        ),
                    ]),
                    _make_opt(
                        "Están a punto de dispararse, Nicolás. ¿Cuál es la mejor manera de rebajar la tensión?",
                        "¿Cómo mediar sin sangre?",
                        [(
                            "Caleb está en el campamento del oeste y Marta con su caravana al este. Escucha primero a ambos: "
                            "puedes llevar las medicinas de mi saco al chico enfermo de Caleb y convencer luego a Marta, mediar entre "
                            "los dos o hacer sonar la Campana de Tregua.",
                            "",
                        )],
                        loop_phase=(0, "PH_STREG_HUB"),
                    ),
                    _make_opt(
                        "No llevas ni un arma encima delante de saqueadores nerviosos. ¿No temes que disparen igual?",
                        "Vienes desarmado...",
                        [("Si alguien trajera un rifle detrás de la espalda, esto ya no sería una tregua, viajero.", "")],
                        loop_phase=(0, "PH_STREG_HUB"),
                    ),
                    _make_opt(
                        "Voy con ellos ahora mismo.",
                        "Voy a mediar.",
                        [("Con calma y sin empuñar hierro.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 11 — NEY_Scen_Clara_AvisoDC (Stage 230..234, 1 Fase + PH_EXIT)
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
                        "El hombre que transmitía en 106.3 MHz se llama Nicolás... y oyó la cinta de tu madre entera.",
                        "¿Quién nos respondió?",
                        [("No puedo creerlo... Entonces de verdad nos oyó desde las colinas. ¿Por qué quería que vinieras a buscarme?", "")],
                        loop_phase=(0, "PH_CAV_0"),
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "He visto cosas por estos caminos que no esperaba encontrar en la Commonwealth: agua sin precio, juguetes reparados y una tregua en mitad de la noche.",
                        "Lo que vi en los caminos.",
                        [("Y pensabas que nadie acudiría por una canción... Sabía que mi madre tenía razón en no rendirse.", "")],
                        loop_phase=(0, "PH_CAV_0"),
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "Clara, quien respondió en 106.3 MHz es real: se llama Nicolás, oyó la cinta de tu madre y ha recuperado la fe en este mundo gracias a lo que vio en los caminos. Te espera esta noche junto al árbol de Diamond City.",
                        "Nos espera en Diamond City.",
                        [(
                            "¿De verdad...? Así que no era una grabación ni una broma cruel... No sé ni qué decir. "
                            "Cogeré mis cosas y salgo ahora mismo hacia Diamond City.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=235,
                        conds=[("stage", OP_GE, 230.0), ("stage", OP_LT, 235.0)],
                    ),
                    _make_opt(
                        "Dame un momento, Clara, ahora sigo contigo.",
                        "Un momento.",
                        [("Aquí sigo, viajero.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 12a — NEY_Scen_Clara_FinDC (Stage 240..259, 1 Fase + PH_EXIT)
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
                        "¿Qué te parece el mercado de Diamond City, Clara? Alguien escuchó tu canción.",
                        "¿Qué te parece la plaza?",
                        [(
                            "¡Mira todas estas luces en Diamond City! De niña creía que 'muchos regalos' eran paquetes solo para mí... "
                            "pero ha traído la Navidad a toda una ciudad.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=250,
                        conds=[("stage", OP_GE, 240.0), ("stage", OP_LT, 250.0)],
                    ),
                    _make_slot([
                        _make_var(
                            "¿Reconoces la melodía de esa caja de música que te trajo Nicolás?",
                            "La caja de música",
                            [("Es exactamente nuestra canción... No puedo dejar de sonreír. Habla con Nicolás junto al árbol.", "")],
                            loop_phase=(0, "PH_CFIN_0"),
                            conds=[("glob", OP_GE, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                        _make_var(
                            "¿Habías visto antes este árbol del mercado iluminado así?",
                            "El árbol de la plaza",
                            [("Nunca con tanta alegría alrededor. Habla con Nicolás junto al árbol antes de que se vaya.", "")],
                            loop_phase=(0, "PH_CFIN_0"),
                            conds=[("glob", OP_LT, 3.0, FID_GLOB_CHISPA2_STATE)],
                        ),
                    ]),
                    _make_opt(
                        "Feliz Navidad, Clara.",
                        "Feliz Navidad.",
                        [("Feliz Navidad, viajero. Gracias por creer conmigo.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                    _make_opt(
                        "Voy a hablar con Nicolás.",
                        "Luego seguimos.",
                        [("Aquí me quedo mirando las luces.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },

    # --------------------------------------------------------------------------
    # ESCENA 12b — NEY_Scen_Santa_FinDC (Stage 240..259, 1 Fase + PH_EXIT)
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
                        "Gracias por devolverle la luz a Diamond City y a Clara.",
                        "El último regalo",
                        [(
                            "Faltabas tú, viajero. Sé que perdiste tu mundo entero en una mañana y que este Yermo exige una "
                            "armadura gruesa. Recuerda siempre esto: tener esperanza no es fingir que no hay oscuridad, sino "
                            "ser valiente para encender una luz dentro de ella. Guarda este farol para tus asentamientos y "
                            "escucha mi cinta cuando vuelva el frío.",
                            "",
                        )],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=260,
                    ),
                    _make_opt(
                        "¿Cuánto tiempo seguirán encendidas las luces del mercado?",
                        "Sobre las luces",
                        [("Dejo el Farol de Nicolás junto al árbol para que tú decidas cuándo encenderlas o apagarlas.", "")],
                        loop_phase=(0, "PH_SFIN_0"),
                    ),
                    _make_opt(
                        "Feliz Navidad, Nicolás.",
                        "Feliz Navidad.",
                        [("Feliz Navidad, amigo mío. No apagues tu luz.", "")],
                        loop_phase=(1, "PH_EXIT"),
                        tiqs_stage=260,
                    ),
                    _make_opt(
                        "Nos vemos junto al árbol.",
                        "Hasta luego.",
                        [("Que tengas un camino sereno.", "")],
                        loop_phase=(1, "PH_EXIT"),
                    ),
                ],
            },
        ],
    },
]

# ==============================================================================
# SALUDOS NAVIDEÑOS DE HABITANTES DE DIAMOND CITY (HELO, FormIDs fijos >= 0x01001800)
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
    {"info_fid": 0x01001810, "sex": "M", "voice_slot": "M1", "text": "¡Feliz Navidad, amigo! Hacía años que no veía la plaza tan viva."},
    {"info_fid": 0x01001811, "sex": "M", "voice_slot": "M2", "text": "Mira qué luces han puesto en el mercado... Esta noche hasta el Yermo parece en paz."},
    {"info_fid": 0x01001812, "sex": "M", "voice_slot": "M1", "text": "Hoy nadie discute por chapas. Feliz Navidad y que tengas buen camino."},
    {"info_fid": 0x01001813, "sex": "M", "voice_slot": "M2", "text": "¿Ves ese árbol encendido? Te devuelve las ganas de creer en un mañana mejor."},
    {"info_fid": 0x01001814, "sex": "M", "voice_slot": "M1", "text": "Qué alegría ver Diamond City así. Pasa una feliz Navidad, viajero."},
    {"info_fid": 0x01001815, "sex": "M", "voice_slot": "M2", "text": "Por una noche nos olvidamos de los peligros de ahí fuera. ¡Feliz Navidad!"},
    {"info_fid": 0x01001820, "sex": "F", "voice_slot": "F1", "text": "¡Feliz Navidad! Nunca pensé que volvería a ver Diamond City iluminada así."},
    {"info_fid": 0x01001821, "sex": "F", "voice_slot": "F2", "text": "Qué bonito está el árbol esta noche... Da gusto pasear por el mercado con tanta paz."},
    {"info_fid": 0x01001822, "sex": "F", "voice_slot": "F1", "text": "Feliz Navidad, viajero. Hoy todo el mundo parece sonreír un poco más."},
    {"info_fid": 0x01001823, "sex": "F", "voice_slot": "F2", "text": "Dicen que un viejo de abrigo rojo trajo estas luces... Sea quien sea, bendito sea."},
    {"info_fid": 0x01001824, "sex": "F", "voice_slot": "F1", "text": "Esta noche no hay prisa ni malas caras. Disfruta de la Navidad en la plaza."},
    {"info_fid": 0x01001825, "sex": "F", "voice_slot": "F2", "text": "Hacía mucho que no sentía este calor en el pecho. ¡Feliz Navidad!"},
]

EXTRA_STRINGS = {
    "fact_peace": "Paz de Invierno",
    "fact_raider": "Grupo de Caleb",
    "fact_caravan": "Caravana de Marta",
    "santa_suit_name": "Traje navideño de Nicolás",
    "santa_suit_desc": "Abrigo rojo carmesí con cuello de piel blanca y cinturón ancho de Nicolás.",
    "santa_hat_name": "Gorro navideño de Nicolás",
    "santa_hat_desc": "Gorro rojo navideño con ribete y pompón blanco de Nicolás.",
    "bell_mgef_dnam": "Apacigua animos cercanos durante 20 segundos sin causar dano.",
    "bell_spel_desc": "Tañido pacificador de la Campana de Tregua (20 s).",
    "bell_alch_desc": "Reliquia pacífica reutilizable: calma a hostiles cercanos durante 20 s (reutilización 45 s).",
    "npc_chico_full": "Joven saqueador con fiebre",
    "npc_chico_shrt": "Chico",
    "npc_raider1_full": "Saqueador de Caleb",
    "npc_raider1_shrt": "Saqueador",
    "npc_raider2_full": "Saqueadora de Caleb",
    "npc_raider2_shrt": "Saqueadora",
    "npc_guard1_full": "Guardia de la caravana",
    "npc_guard1_shrt": "Guardia",
    "npc_guard2_full": "Guardia de la caravana",
    "npc_guard2_shrt": "Guardia",
    "rnam_music_box": "Escuchar melodía",
    "rnam_take": "Coger",
    "rnam_dc_lights": "Encender / apagar luces navideñas",
    "btn_ok": "Aceptar",
    "cooler_msg_title": "Nevera del camino de Tomás",
    "cooler_msg_body": "Llevas la bufanda tejida y el termo caliente de Nicolás. ¿Quieres dejarlos dentro en silencio?",
    "cooler_msg_buttons": ["Dejar el regalo de Nicolás", "Abrir la nevera", "Cancelar"],
    "dc_hello_quest_full": "Saludos navideños de Diamond City",
    "clara_refuge_cell_full": "Refugio de Clara Buci",
    "map_winter_hills": "Colinas del Invierno",
    "map_winter_clearing": "Claro del Invierno",
    "papyrus_notifications": {},
}
