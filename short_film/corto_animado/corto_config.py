# -*- coding: utf-8 -*-
"""
corto_config.py — Configuración compartida para el Corto Animado 4K UHD (4 Actos, ES & EN)
de «NAVIDAD EN EL YERMO / CHRISTMAS IN THE WASTELAND».

Centraliza rutas, voces ElevenLabs ES/EN, música/SFX del tráiler y del mod,
y bloqueos de identidad visual coherentes con comic_production/.
"""

from __future__ import annotations

import pathlib

CORTO_DIR = pathlib.Path(__file__).resolve().parent
MOD_ROOT = CORTO_DIR.parent
COMIC_SHEETS_DIR = MOD_ROOT / "comic_production" / "output_guarded" / "00_CHARACTER_SHEETS"
COMIC_PANELS_DIR = MOD_ROOT / "comic_production" / "output_guarded" / "panels"
TRAILER_STEMS_DIR = MOD_ROOT / "KIT_CAMTASIA_TRAILER_NAVIDAD_EN_EL_YERMO_EN" / "01_AUDIO" / "stems_individuales"
MUSIC_DIR = TRAILER_STEMS_DIR / "music_elevenlabs"
SFX_DIR = TRAILER_STEMS_DIR / "sfx_elevenlabs"
MOD_SFX_ES_DIR = MOD_ROOT / "assets" / "sound" / "FX" / "NEY"
MOD_SFX_EN_DIR = MOD_ROOT / "assets" / "sound" / "FX" / "NEY_en"

STARFIELD_ROOT = pathlib.Path(r"C:\Users\educa\Documents\Mods_Starfield")
VIDEO_MAIN = pathlib.Path(r"C:\Users\educa\Documents\Bandicam\Fallout4 2026-12-13 07-58-47-613.mp4")

SUBDIRS = (
    "00_CHARACTER_INGREDIENTS",
    "01_KEYFRAMES_16x9",
    "02_QA_SHEETS",
    "03_CLIPS_FLOW",
    "03_CLIPS_FLOW_4K",
    "04_AUDIO_MASTER",
    "05_RENDER_4K",
    "06_YOUTUBE_SHORTS",
)

PORTAL_URL = "https://videotutoriales.com/"
ELEVENLABS_MODEL = "eleven_v4"

# Voces oficiales verificadas del mod (sintetizar_audio_ney_es.py & sintetizar_audio_ney_en.py)
CAST_ES = {
    "nicholas": "vtOhokMROwacrIBBnIF1",   # NEY_Nicolas_Santa_ES (barítono cálido ~65 años)
    "clara": "GHYS3HIs8vi9pLMLta61",      # NEY_Clara_Buci_ES
    "player": "cjVigY5qzO86Huf0OWal",     # Eric (Viajero del Refugio 111)
    "thomas": "jxPbOtuKZgt42RKNOewV",     # Tomas (viejo rasposo)
    "matthew": "IQRmPIfl49zVNIgrBwTN",    # Mateo el juguetero
    "caleb": "nMvZRihyU408YNgNXHuX",      # Gaspar ES (raspy rugged Peninsular character voice)
    "martha": "VPwLhpPlxU9YXcBVpokJ",     # Marta
}

CAST_EN = {
    "nicholas": "pqHfZKP75CvOlQylNhV4",   # Bill - Wise, Mature, Balanced (EN elder storyteller)
    "clara": "cgSgspJ2msm6clMCkdW9",      # Jessica (Clara Buci EN)
    "player": "nPczCjzI2devNBz1zQrb",     # Brian (Sole Survivor EN)
    "thomas": "N2lVS1w4EtoT3dr4eOWO",     # Callum (Thomas EN)
    "matthew": "JBFqnCBsd6RMkjVDRZzb",    # George - Warm, Captivating Storyteller (Matthew EN)
    "caleb": "SOYHLrjzK2X1ezoPC6cr",      # Harry - Fierce Warrior (Caleb EN)
    "martha": "XrExE9yKIg1WjnnlVkGX",     # Matilda (Martha EN)
}

# Mapeo a retratos canónicos 1024x1024 validados en comic_production/
# Formato: (src_spec, dst_name, label, lock_txt)
# src_spec: "sheet:<archivo>" o "panel:<panel_id>:<x0>:<y0>:<x1>:<y1>"
CANONICAL_SHEETS = [
    ("sheet:char_nicholas_santa.png", "char_nicholas_santa.png", "Nicolás / Santa Claus (Primer Plano)",
     "jolly elderly Santa Claus Nicholas with round warm cheeks, voluminous pure snowy white beard and mustache, NO glasses, crimson red fur-trimmed Santa cap and plush red coat"),
    ("panel:p27_p0:0.00:0.06:0.48:0.39", "char_nicholas_santa_medium.png", "Nicolás / Santa Claus (Plano Medio)",
     "jolly wide Santa Claus Nicholas in plush crimson red fur-trimmed Santa coat, wide black leather belt, gold buckle, white fur trim, full snowy white beard, red Santa hat, no glasses"),
    ("panel:p18_p0:0.00:0.00:0.501:1.00", "char_player_vault111.png", "Viajero del Refugio 111 (Primer Plano)",
     "completely bald shaved-head Black man with smooth bare brown scalp (zero hair, zero sideburns), thin neat dark mustache and light short trimmed chin beard, natural brown eyes, blue-and-yellow Vault 111 jumpsuit collar"),
    ("sheet:char_player_vault111_medium.png", "char_player_vault111_medium.png", "Viajero del Refugio 111 (Plano Medio / Espalda 111)",
     "completely bald shaved-head Black Vault 111 survivor seen in blue-and-yellow Vault jumpsuit with crisp yellow 111 emblem on back and wrist Pip-Boy, no hair, no hat"),
    ("sheet:char_clara_buci.png", "char_clara_buci.png", "Clara Buci (Sótano 104.7 MHz)",
     "young woman Clara Buci with neat short auburn-brown hair, olive-tan wasteland jacket over light knit scarf"),
    ("flowframe:S12_4k.mp4:3.0:100:40:1540:1480", "char_thomas_ghoul.png", "Tomás (Auténtico Ghoul · Puesto de Agua)",
     "authentic scarred elderly Fallout wasteland ghoul man Thomas with deeply wrinkled weathered gray-brown skin, sunken noseless ghoul nasal bridge, warm amber eyes, kind gentle expression, worn tan-brown trench coat"),
    ("sheet:char_matthew_toymaker.png", "char_matthew_toymaker.png", "Mateo el Juguetero",
     "gentle elderly toymaker Matthew with neat silver-gray hair, round eyeglasses, khaki-olive jacket over yellow shirt"),
    ("sheet:char_caleb_raider.png", "char_caleb_raider.png", "Caleb (Saqueador en Tregua)",
     "hardened wasteland leader Caleb with receding dark hair, beard stubble, worn tan duster coat over dark shirt"),
    ("sheet:char_martha_caravan.png", "char_martha_caravan.png", "Marta (Jefa de Caravana)",
     "weathered caravan leader Martha wearing olive knit cap inside golden-tan desert hood and scarf"),
]

# Locks visuales para los prompts de Google Flow Veo 3.1
FLOW_STYLE_PREFIX = (
    "High-budget theatrical 1990s graphic-novel cel-shaded animation blending winter wasteland solitude "
    "with warm golden holiday candlelight, crisp black ink outlines, painterly brushwork, subtle 35mm film grain, "
    "24fps cinematic anime motion."
)

NICHOLAS_LOCK = (
    "CANONICAL IDENTITY LOCK: Use char_nicholas_santa.png strictly for Nicholas (Santa Claus)—wide jolly elderly man, "
    "voluminous snowy white beard and mustache, plush crimson red fur-trimmed Santa coat with wide black belt and gold buckle, "
    "red Santa hat with white fur trim, NEVER wearing glasses."
)
PLAYER_LOCK = (
    "CANONICAL IDENTITY LOCK: Match char_player_vault111.png / char_player_vault111_medium.png strictly for the Vault 111 traveler—"
    "completely bald shaved-head Black man with smooth bare scalp (ZERO hair, ZERO hat), thin neat dark mustache and light short trimmed chin beard, "
    "natural brown eyes, blue-and-yellow Vault 111 jumpsuit with crisp yellow '111' on back."
)
CLARA_LOCK = (
    "IDENTITY LOCK: Match char_clara_buci.png for Clara Buci (young woman, short neat auburn-brown hair, olive-tan jacket and light scarf)."
)
THOMAS_LOCK = (
    "CANONICAL IDENTITY LOCK: Match char_thomas_ghoul.png strictly for Thomas—authentic Fallout wasteland ghoul man with heavily scarred deeply wrinkled weathered gray-brown skin, sunken noseless ghoul nasal bridge, warm amber eyes, kind gentle expression, worn tan-brown trench coat over gray shirt (authentic Fallout ghoul, NOT a smooth-skinned human and NOT a bare white skeleton)."
)
MATTHEW_LOCK = (
    "IDENTITY LOCK: Match char_matthew_toymaker.png for Matthew (gentle elderly toymaker with silver hair, round glasses, khaki jacket)."
)

AUDIO_TEXT_GUARD = (
    "No spoken dialogue, no voiceover, no text, no subtitles, no UI or HUD overlays. "
    "Pure atmospheric ambient soundscape only."
)
LIPSYNC_TEXT_GUARD = (
    "Strictly NO burned-in subtitles, NO captions, NO text overlays, NO speech bubbles, NO UI or HUD overlays."
)

ACT_META = {
    1: {
        "code": "Acto1",
        "en_code": "Act1",
        "title_es": "ACTO I · LA SEÑAL DE INVIERNO Y EL SÓTANO",
        "title_en": "ACT I · THE WINTER SIGNAL & THE CELLAR",
        "subtitle_es": "104.7 MHz · Chestnut Hillock y la cinta de una madre",
        "subtitle_en": "104.7 MHz · Chestnut Hillock & a Mother's Cassette",
        "music_track": "01_NEY_Winter_Signal_And_Hope.mp3",
    },
    2: {
        "code": "Acto2",
        "en_code": "Act2",
        "title_es": "ACTO II · EL VIEJO JUNTO AL FUEGO Y EL PUESTO DE TOMÁS",
        "title_en": "ACT II · THE FIRE IN THE HILLS & THOMAS'S STAND",
        "subtitle_es": "106.3 MHz · La Campana de Tregua y la primera chispa",
        "subtitle_en": "106.3 MHz · The Truce Bell & the First Spark",
        "music_track": "02_NEY_Sparks_Of_Kindness.mp3",
    },
    3: {
        "code": "Acto3",
        "en_code": "Act3",
        "title_es": "ACTO III · EL TALLER DE MATEO Y LA TREGUA DE MEDIANOCHE",
        "title_en": "ACT III · MATTHEW'S TOYSHOP & THE MIDNIGHT TRUCE",
        "subtitle_es": "Chispas 2 y 3 · Cuando la música detuvo los rifles",
        "subtitle_en": "Sparks 2 & 3 · When Music Silenced the Rifles",
        "music_track": "02_NEY_Sparks_Of_Kindness.mp3",
    },
    4: {
        "code": "Acto4",
        "en_code": "Act4",
        "title_es": "ACTO IV · NAVIDAD EN DIAMOND CITY",
        "title_en": "ACT IV · CHRISTMAS IN DIAMOND CITY",
        "subtitle_es": "El Farol de la Esperanza y un yermo reconciliado",
        "subtitle_en": "The Lantern of Hope & a Reconciled Wasteland",
        "music_track": "03_NEY_Truce_And_Diamond_City_Miracle.mp3",
    },
}
