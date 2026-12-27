# -*- coding: utf-8 -*-
"""
build_navidad_en_el_yermo.py — Generador binario determinista de «Navidad en el Yermo»
(NavidadEnElYermo.esp + NavidadEnElYermo - Main.ba2 v1).

Uso:
  python build_navidad_en_el_yermo.py           # Compila .pex, .esp y .ba2 en build_out/
  python build_navidad_en_el_yermo.py --deploy  # Además despliega a Fallout 4\\Data y habilita Plugins.txt
"""

from __future__ import annotations

import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

import pathlib

sys.stdout.reconfigure(encoding="utf-8")

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
for p_ins in (THIS_DIR, ROOT_DIR):
    if p_ins not in sys.path:
        sys.path.insert(0, p_ins)

import ney_data_en
import ney_data_es
DATA_ES = ney_data_es
from project_astro_cosmos.package_astro_release import build_dx10_ba2, verify_ba2_with_archive2

PAPYRUS_SRC_DIR = os.path.join(THIS_DIR, "papyrus_src")
PAPYRUS_SRC_EN_DIR = os.path.join(THIS_DIR, "papyrus_src_en")
PAPYRUS_OUT_DIR = os.path.join(THIS_DIR, "papyrus_out")
PAPYRUS_OUT_EN_DIR = os.path.join(THIS_DIR, "papyrus_out_en")
ASSETS_DIR = os.path.join(THIS_DIR, "assets")
VOICES_DIR = os.path.join(ASSETS_DIR, "voices_es")
SFX_DIR = os.path.join(ASSETS_DIR, "sound", "FX", "NEY")
SFX_EN_DIR = os.path.join(ASSETS_DIR, "sound", "FX", "NEY_en")
TEX_EN_DIR = os.path.join(ASSETS_DIR, "textures", "NEY_en")
BUILD_OUT_DIR = os.path.join(THIS_DIR, "build_out")

FO4_ROOT = r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4"
FO4_DATA_DIR = os.path.join(FO4_ROOT, "Data")
FO4_ESM_PATH = os.path.join(FO4_DATA_DIR, "Fallout4.esm")
PAPYRUS_COMPILER = os.path.join(FO4_ROOT, "Papyrus Compiler", "PapyrusCompiler.exe")
ARCHIVE2_BIN = os.path.join(FO4_ROOT, "Tools", "Archive2", "Archive2.exe")

ESP_NAME = DATA_ES.MOD_NAME
BA2_NAME = "NavidadEnElYermo - Main.ba2"
BA2_TEX_NAME = "NavidadEnElYermo - Textures.ba2"

# ==============================================================================
# FormIDs Propios del Mod (>= 0x01000800)
# ==============================================================================
# VTYP
FID_VTYP_CLARA = 0x01000801
FID_VTYP_MADRE = 0x01000802
FID_VTYP_SANTA = 0x01000803
FID_VTYP_TOMAS = 0x01000804
FID_VTYP_MATEO = 0x01000805
FID_VTYP_CALEB = 0x01000806
FID_VTYP_MARTA = 0x01000807

# FACT
FID_FACT_SANTA_PEACE = 0x0100080A
FID_FACT_TRUCE_RAIDER = 0x0100080B
FID_FACT_TRUCE_CARAVAN = 0x0100080C

# OTFT + MSWP/ARMA/ARMO (Abrigo PBR de Santa)
FID_OTFT_CLARA = 0x01000810
FID_OTFT_SANTA = 0x01000811
FID_OTFT_TOMAS = 0x01000812
FID_OTFT_MATEO = 0x01000813
FID_OTFT_CALEB = 0x01000814
FID_OTFT_MARTA = 0x01000815
FID_OTFT_CHICO_FIEBRE = 0x010008A0
FID_OTFT_RAIDER1 = 0x010008A1
FID_OTFT_RAIDER2 = 0x010008A2
FID_OTFT_GUARD1 = 0x010008A3
FID_OTFT_GUARD2 = 0x010008A4

FID_MSWP_ABRIGO_SANTA = 0x01000818
FID_ARMA_ABRIGO_SANTA = 0x01000819
FID_ARMO_ABRIGO_SANTA = 0x0100081A
FID_ARMA_GORRO_SANTA = 0x0100081B
FID_ARMO_GORRO_SANTA = 0x0100081C
FID_STAT_PUESTO_TOMAS = 0x0100081D
FID_STAT_CARTEL_TOMAS_MAIN = 0x0100081E
FID_STAT_CARTEL_TOMAS_COOLER = 0x0100081F
FID_STAT_CARTEL_MATEO_MAIN = 0x01000826
FID_STAT_TOY_BEAR = 0x01000827
FID_STAT_TOY_CAR = 0x01000828
FID_STAT_TOY_ROCKET = 0x01000829

# NPC_
FID_NPC_CLARA = DATA_ES.FID_NPC_CLARA
FID_NPC_SANTA = DATA_ES.FID_NPC_SANTA
FID_NPC_TOMAS = DATA_ES.FID_NPC_TOMAS
FID_NPC_MATEO = DATA_ES.FID_NPC_MATEO
FID_NPC_CALEB = DATA_ES.FID_NPC_CALEB
FID_NPC_MARTA = DATA_ES.FID_NPC_MARTA
FID_NPC_CHICO_FIEBRE = 0x0100082A
FID_NPC_SAQUEADOR_TREGUA = 0x0100082B
FID_NPC_GUARDIA_CARAVANA = 0x0100082C
FID_NPC_SAQUEADOR_TREGUA_2 = 0x0100082D
FID_NPC_GUARDIA_CARAVANA_2 = 0x0100082E

# MISC
FID_MISC_VALVULA = 0x01000830
FID_MISC_BOMBILLA = 0x01000831
FID_MISC_REGALO_TOMAS = 0x01000832
FID_MISC_MECANISMO = 0x01000833
FID_MISC_CAJA_MUSICA = 0x01000834
FID_MISC_PROVISIONES = 0x01000835
FID_MISC_FAROL_ESPERANZA = 0x01000836

FID_GLOB_DC_CHRISTMAS_ACTIVE = DATA_ES.FID_GLOB_DC_CHRISTMAS_ACTIVE
FID_FLST_DC_VOICES_MALE = DATA_ES.FID_FLST_DC_VOICES_MALE
FID_FLST_DC_VOICES_FEMALE = DATA_ES.FID_FLST_DC_VOICES_FEMALE
FID_FLST_DC_VOICES_ALL = DATA_ES.FID_FLST_DC_VOICES_ALL

# BOOK (Notas / Registros)
FID_NOTE_CUENTO_MADRE = 0x01000838
FID_NOTE_HOLO_NANA = 0x01000839
FID_NOTE_ANOTACIONES_SANTA = 0x0100083A
FID_NOTE_CARTEL_AGUA = 0x0100083B
FID_NOTE_CARTA_CALEB = 0x0100083C
FID_NOTE_DESPEDIDA_ARBOL = 0x0100083D
FID_NOTE_DESPEDIDA_SANTA = 0x0100083E

# Campana de Tregua (MGEF + SPEL + ALCH reutilizable)
FID_MGEF_CALMA_TREGUA = 0x01000840
FID_SPEL_CALMA_TREGUA = 0x01000841
FID_ITEM_CAMPANA_TREGUA = 0x01000842

# ACTI / CONT / COBJ
FID_ACTI_CAJA_MUSICA_TALLER = 0x01000846
FID_ACTI_MECANISMO_CUERDA = 0x01000847
FID_ACTI_CLARA_RADIO = 0x01000848
FID_ACTI_CLARA_TREE = 0x01000849
FID_ACTI_LIBRO_LISTA = 0x0100084A
FID_ACTI_BOMBA_TOMAS = 0x0100084B
FID_ACTI_FAROL_DC = 0x0100084C
FID_CONT_NEVERA_TOMAS = 0x0100084D
FID_ACTI_FAROL_ESPERANZA = 0x0100084E
FID_COBJ_FAROL_ESPERANZA = 0x0100084F

# MESG
FID_MSG_SIG_CLARA_FAR = 0x01000850
FID_MSG_SIG_CLARA_NEAR = 0x01000851
FID_MSG_SIG_SANTA_FAR = 0x01000852
FID_MSG_SIG_SANTA_NEAR = 0x01000853
FID_MSG_RADIO_NEED_VALVE = 0x01000854
FID_MSG_RADIO_REPAIRED = 0x01000855
FID_MSG_RADIO_EMITTED = 0x01000856
FID_MSG_TREE_NEED_BULB = 0x01000857
FID_MSG_TREE_LIT = 0x01000858
FID_MSG_LISTA_BEFORE = 0x01000859
FID_MSG_LISTA_AFTER = 0x0100085A
FID_MSG_PUMP_REPAIRED = 0x0100085B
FID_MSG_GIFT_DELIVERED = 0x0100085C
FID_MSG_BELL_CALM = 0x0100085D
FID_MSG_BELL_COOLDOWN = 0x0100085E
FID_MSG_DC_LIGHTS_ON = 0x0100085F
FID_MSG_DC_LIGHTS_OFF = 0x01000870
FID_MSG_REWARD_UNLOCKED = 0x01000871
FID_MSG_RADIO_CLARA_FOUND = 0x01000872
FID_MSG_RADIO_SANTA_FOUND = 0x01000873
FID_MSG_SIG_CLARA_TOO_FAR = 0x01000874
FID_MSG_RADIO_CLARA_NAME = 0x0100087D
FID_MSG_RADIO_SANTA_NAME = 0x0100087E
FID_MSG_COOLER_DEPOSIT = 0x0100087F
FID_MSG_CLARA_AREA_MARKED = 0x01000881

# QUST / DIAL / SCEN / SNDR / SOUN / Radio Quests
FID_QUST_MAIN = DATA_ES.FID_QUST_MAIN
FID_DIAL_GREE = DATA_ES.FID_DIAL_GREE
FID_QUST_DC_CHRISTMAS_HELLO = DATA_ES.FID_QUST_DC_CHRISTMAS_HELLO
FID_DIAL_DC_CHRISTMAS_HELLO = DATA_ES.FID_DIAL_DC_CHRISTMAS_HELLO

FID_QUST_RADIO_CLARA = 0x01000868
FID_SCEN_RADIO_CLARA = 0x01000869
FID_QUST_RADIO_SANTA = 0x0100086A
FID_SCEN_RADIO_SANTA = 0x0100086B
FID_DIAL_RADIO_CLARA = 0x0100086C
FID_INFO_RADIO_CLARA = 0x0100086D
FID_DIAL_RADIO_SANTA = 0x0100086E
FID_INFO_RADIO_SANTA = 0x0100086F

FID_SNDR_HOLOCINTA_MADRE = 0x01000875
FID_SNDR_RADIO_CLARA = 0x01000876
FID_SNDR_RADIO_SANTA = 0x01000877
FID_SNDR_CAMPANA_TREGUA = 0x01000878
FID_SNDR_MILAGRO_DC = 0x01000879
FID_SNDR_RADIO_STATIC = 0x01000882
FID_SNDR_CAJA_MUSICA = 0x01000886
FID_SNDR_DC_NOCHE_PAZ = 0x01000888

FID_SOUN_HOLOCINTA_MADRE = 0x0100087A
FID_SOUN_CAMPANA_TREGUA = 0x0100087B
FID_SOUN_MILAGRO_DC = 0x0100087C
FID_SOUN_CAJA_MUSICA = 0x01000887
FID_SOUN_DC_NOCHE_PAZ = 0x01000889

# Referencias Persistentes (0x01000B00..)
FID_REF_F0_LIT_MARKER = 0x01000B00
FID_REF_F1_CAMP_MARKER = 0x01000B01
FID_REF_F2C3_TRUCE_MARKER = 0x01000B02
FID_REF_F3_DC_FINALE_MARKER = 0x01000B03
FID_REF_F0_EXT_LIGHT = 0x01000B04

FID_REF_RADIO_BEACON_CLARA = 0x01000B06
FID_REF_RADIO_BEACON_SANTA = 0x01000B07
FID_REF_F0_MAP_MARKER = 0x01000B08
FID_REF_F0_TRAVEL_HEADING = 0x01000B09
FID_REF_F1_MAP_MARKER = 0x01000B0A
FID_REF_F1_TRAVEL_HEADING = 0x01000B0B
FID_REF_F0_DOOR_EXT = 0x01000B0C
FID_REF_F0_DOOR_INT = 0x01000B0D
FID_REF_F0_EXT_LAMP = 0x01000B0E
FID_REF_F0_EXT_TREE = 0x01000B0F

FID_CELL_CLARA_REFUGE = 0x01000880
FID_NAVM_CLARA_REFUGE = 0x01000CFE

FID_REF_CLARA = 0x01000B10
FID_REF_SANTA = 0x01000B11
FID_REF_TOMAS = 0x01000B12
FID_REF_MATEO = 0x01000B13
FID_REF_CALEB = 0x01000B14
FID_REF_MARTA = 0x01000B15

FID_REF_CLARA_CAMP_MARKER = 0x01000B18
FID_REF_SANTA_CLEAR_MARKER = 0x01000B19
FID_REF_SANTA_TRUCE_MARKER = 0x01000B1A
FID_REF_SANTA_DC_MARKER = 0x01000B1B
FID_REF_CLARA_DC_MARKER = 0x01000B1C
FID_REF_TOMAS_DC_MARKER = 0x01000B1D
FID_REF_MATEO_DC_MARKER = 0x01000B1E

# Fase 0: Mirador de Clara Buci
FID_REF_F0_CLARA_RADIO = 0x01000B20
FID_REF_F0_CLARA_TREE = 0x01000B21
FID_REF_F0_NOTE_CUENTO = 0x01000B22
FID_REF_F0_NOTE_HOLO = 0x01000B23
FID_REF_F0_VALVULA = 0x01000B24
FID_REF_F0_BOMBILLA = 0x01000B25
FID_REF_F0_TABLE = 0x01000B26
FID_REF_F0_CAMPFIRE = 0x01000B27
FID_REF_F0_SLEEPBAG = 0x01000B28
FID_REF_F0_TOOLBOX = 0x01000B29
FID_REF_F0_LIGHT_LINE = 0x01000B2A
FID_REF_F0_LIGHT_LAMP = 0x01000B2B
FID_REF_F0_LIGHT_ORANGE = 0x01000B2C
FID_REF_F0_LIGHT_WHITE = 0x01000B2D
FID_REF_F0_SPARE_LAMP = 0x01000B2E
FID_REF_F0_BACK_TABLE = 0x01000BB1

# Campamento de chatarrero abandonado (Mecanismo V3 al noreste del taller de Mateo)
FID_REF_F2C2_STASH_TABLE = 0x01000BB2
FID_REF_F2C2_MECANISMO_V3 = 0x01000BB3
FID_REF_F2C2_STASH_LAMP = 0x01000BB4
FID_REF_F2C2_STASH_LIGHT = 0x01000BB5
FID_REF_F2C2_STASH_TOOLBOX = 0x01000BB6
FID_REF_F2C2_STASH_CRATE = 0x01000BB7
FID_REF_F2C2_STASH_CAMP = 0x01000BB8

# Fase 1: Claro del Invierno
FID_REF_F1_TABLE = 0x01000B40
FID_REF_F1_LIBRO_LISTA = 0x01000B41
FID_REF_F1_CAMPFIRE = 0x01000B42
FID_REF_F1_SACK = 0x01000B43
FID_REF_F1_LAMP1 = 0x01000B44
FID_REF_F1_LIGHT1 = 0x01000B45
FID_REF_F1_WAGON = 0x01000B46
FID_REF_F1_FIRE_FX = 0x01000B47
FID_REF_F1_FIRE_LIGHT = 0x01000B48
FID_REF_F1_BENCH = 0x01000B49
FID_REF_F1_CHAIR = 0x01000B4A
FID_REF_F1_BARREL1 = 0x01000B4B
FID_REF_F1_CRATE1 = 0x01000B4C
FID_REF_F1_CRATE2 = 0x01000B4D

# Fase 2 Chispa 1: Tomas
FID_REF_F2C1_COOLER = 0x01000B50
FID_REF_F2C1_PUMP = 0x01000B51
FID_REF_F2C1_NOTE_AGUA = 0x01000B52
FID_REF_F2C1_CAMPFIRE = 0x01000B53
FID_REF_F2C1_SLEEPBAG = 0x01000B54
FID_REF_F2C1_STALL = 0x01000B55
FID_REF_F2C1_TENT = 0x01000B56
FID_REF_F2C1_BARREL1 = 0x01000B57
FID_REF_F2C1_BARREL2 = 0x01000B58
FID_REF_F2C1_CRATE1 = 0x01000B59
FID_REF_F2C1_STOOL = 0x01000B5A
FID_REF_F2C1_LAMP = 0x01000B5B
FID_REF_F2C1_LIGHT = 0x01000B5C
FID_REF_F2C1_FIRE_FX = 0x01000B5D
FID_REF_F2C1_FIRE_LIGHT = 0x01000B5E
FID_REF_F2C1_SIGN_MAIN = 0x01000B5F
FID_REF_F2C1_COOLER_STAND = 0x01000B6E
FID_REF_F2C1_SIGN_COOLER = 0x01000B6F

# Fase 2 Chispa 2: Mateo (0x0B60..0B65 legados inicialmente deshabilitados)
FID_REF_F2C2_WORKBENCH = 0x01000B60
FID_REF_F2C2_TOY_BEAR = 0x01000B61
FID_REF_F2C2_TOY_CAR = 0x01000B62
FID_REF_F2C2_TOOLBOX = 0x01000B63
FID_REF_F2C2_MECANISMO = 0x01000B64
FID_REF_F2C2_LAMP = 0x01000B65

# Tomás V2 (refs vírgenes save-safe)
FID_REF_F2C1_COOLER_V2 = 0x01000B90
FID_REF_F2C1_PUMP_V2 = 0x01000B91
FID_REF_F2C1_NOTE_V2 = 0x01000B92

# Mateo V2 (taller amplio verificado en (-50500, -15750))
FID_REF_F2C2_MECANISMO_V2 = 0x01000B93
FID_REF_F2C2_STALL_V2 = 0x01000B94
FID_REF_F2C2_WORKBENCH_V2 = 0x01000B95
FID_REF_F2C2_SIGN_V2 = 0x01000B96
FID_REF_F2C2_TABLE1_V2 = 0x01000B97
FID_REF_F2C2_TABLE2_V2 = 0x01000B98
FID_REF_F2C2_SHELF_V2 = 0x01000B99
FID_REF_F2C2_CRATE_OBJ_V2 = 0x01000B9A
FID_REF_F2C2_TOOLBOX_V2 = 0x01000B9B
FID_REF_F2C2_LAMP1_V2 = 0x01000B9C
FID_REF_F2C2_LAMP2_V2 = 0x01000B9D
FID_REF_F2C2_LIGHT_V2 = 0x01000B9E
FID_REF_F2C2_CAMPFIRE_V2 = 0x01000B9F
FID_REF_F2C2_FIRE_FX_V2 = 0x01000BA0
FID_REF_F2C2_FIRE_LIGHT_V2 = 0x01000BA1
FID_REF_F2C2_STOOL_V2 = 0x01000BA2
FID_REF_F2C2_TENT_V2 = 0x01000BA3
FID_REF_F2C2_SLEEPBAG_V2 = 0x01000BA4
FID_REF_F2C2_BARREL1_V2 = 0x01000BA5
FID_REF_F2C2_CRATE1_V2 = 0x01000BA6
FID_REF_F2C2_TOY1 = 0x01000BA7
FID_REF_F2C2_TOY2 = 0x01000BA8
FID_REF_F2C2_TOY3 = 0x01000BA9
FID_REF_F2C2_TOY4 = 0x01000BAA
FID_REF_F2C2_TOY5 = 0x01000BAB
FID_REF_F2C2_TOY6 = 0x01000BAC
FID_REF_F2C2_TOY7 = 0x01000BAD
FID_REF_F2C2_TOY8 = 0x01000BAE
FID_REF_F2C2_TOY9 = 0x01000BAF
FID_REF_F2C2_TOY10 = 0x01000BB0
FID_REF_F2C2_MUSICBOX = 0x01000BE0

# Fase 2 Chispa 3: Tregua (0x0B70..0x0B76 legados deshabilitados; V2 dos campamentos 0x0BC0..0x0BDF)
FID_REF_F2C3_CAMPFIRE = 0x01000B70
FID_REF_F2C3_NOODLES = 0x01000B71
FID_REF_F2C3_LAMP = 0x01000B72
FID_REF_F2C3_LIGHT = 0x01000B73
FID_REF_F2C3_WAGON = 0x01000B74
FID_REF_F2C3_FIRE_FX = 0x01000B75
FID_REF_F2C3_FIRE_LIGHT = 0x01000B76

FID_REF_F2C3_CTR_CAMPFIRE = 0x01000BC0
FID_REF_F2C3_CTR_FIRE_FX = 0x01000BC1
FID_REF_F2C3_CTR_FIRE_LIGHT = 0x01000BC2
FID_REF_F2C3_CTR_CRATE = 0x01000BC3
FID_REF_F2C3_CTR_LAMP = 0x01000BC4
FID_REF_F2C3_CTR_LIGHT = 0x01000BC5
FID_REF_F2C3_CHICO_FIEBRE = 0x01000BC6
FID_REF_F2C3_RAIDER1 = 0x01000BC7
FID_REF_F2C3_RAIDER2 = 0x01000BC8
FID_REF_F2C3_CAL_TENT = 0x01000BC9
FID_REF_F2C3_CAL_BED = 0x01000BCA
FID_REF_F2C3_CAL_LAMP_CRATE = 0x01000BCB
FID_REF_F2C3_CAL_LAMP = 0x01000BCC
FID_REF_F2C3_CAL_CRATE1 = 0x01000BCD
FID_REF_F2C3_CAL_BARREL = 0x01000BCE
FID_REF_F2C3_CAL_FIRE = 0x01000BCF
FID_REF_F2C3_CAL_FIRE_FX = 0x01000BD0
FID_REF_F2C3_CAL_FIRE_LIGHT = 0x01000BD1
FID_REF_F2C3_GUARD1 = 0x01000BD2
FID_REF_F2C3_GUARD2 = 0x01000BD3
FID_REF_F2C3_MAR_WAGON = 0x01000BD4
FID_REF_F2C3_MAR_TENT = 0x01000BD5
FID_REF_F2C3_MAR_CRATE1 = 0x01000BD6
FID_REF_F2C3_MAR_LAMP = 0x01000BD7
FID_REF_F2C3_MAR_BARREL = 0x01000BD8
FID_REF_F2C3_MAR_CRATE2 = 0x01000BD9
FID_REF_F2C3_MAR_FIRE = 0x01000BDA
FID_REF_F2C3_MAR_FIRE_FX = 0x01000BDB
FID_REF_F2C3_MAR_FIRE_LIGHT = 0x01000BDC
FID_REF_F2C3_MAR_NOODLES = 0x01000BDD
FID_REF_F2C3_CAL_LIGHT = 0x01000BDE
FID_REF_F2C3_MAR_LIGHT = 0x01000BDF

# Fase 3: Diamond City Finale
FID_REF_F3_FAROL_DC = 0x01000B80
FID_REF_F3_CARTA_CALEB = 0x01000B81
FID_REF_F3_DESPEDIDA_ARBOL = 0x01000B82
FID_REF_F3_LIGHT_TREE = 0x01000B83

# ==============================================================================
# FormIDs Vanilla Verificados en Fallout4.esm
# ==============================================================================
VANILLA_WRLD_COMMONWEALTH = 0x0000003C
VANILLA_CELL_COMMONWEALTH_PERS = 0x00018AA2
VANILLA_WRLD_DIAMONDCITY = 0x00000F94
VANILLA_CELL_DC_PERS = 0x00000FEF
VANILLA_CELL_CLARA_TPL = 0x00001E52  # DmndJohnsHouse01
VANILLA_LOC_DIAMONDCITY = 0x00002CEF
VANILLA_REFR_DMND_XMAS_MARKER = 0x0004408C
VANILLA_DOOR_ROOF_HATCH = 0x0001F65A
VANILLA_DOOR_TRAPDOOR_LADDER = 0x000787C5  # MetalTrapdoorLadder01
VANILLA_REFR_JOHN_LADDER = 0x00002176
VANILLA_REFR_JOHN_SKIP = {0x00002176, 0x00002178, 0x00139D9A, 0x00139D9B}
VANILLA_PACK_SANDBOX_CUR_LOC = 0x00089605

VANILLA_HOSTILE_FACTIONS_PEACE = [
    0x00058305,  # SuperMutantFaction
    0x0001CBED,  # RaiderFaction
    0x00077C6C,  # FeralGhoulFaction
    0x00058303,  # GunnerFaction
    0x00022B31,  # CreatureFaction
    0x0001D15B,  # ViciousDogFaction
    0x00028670,  # BugFaction
]

VANILLA_STAT_XMARKER = 0x0000003B
VANILLA_STAT_MAP_MARKER = 0x00000010
VANILLA_STAT_XMARKER_HEADING = 0x00000034
VANILLA_ACTI_RADIO_MARKER = 0x0003C62C
VANILLA_ACTI_RADIO_TRANSMITTER = 0x0001FA5A
RADIO_XPRM = bytes.fromhex("000080420000804200008042cecc4c3f9998983ececc4c3e9a99993e01000000")
VANILLA_ACTI_HAM_RADIO = 0x001E5FB6
VANILLA_STAT_XMAS_TREE_01 = 0x0008BE74
VANILLA_STAT_XMAS_LIGHTS_HALF = 0x00065345
VANILLA_LIGH_XMAS_ORANGE = 0x00090CBE
VANILLA_LIGH_XMAS_WHITE = 0x00090CD2
VANILLA_ACTI_OIL_LAMP_ON = 0x00046662
VANILLA_STAT_OIL_LAMP_ON = 0x0008E7C5
VANILLA_ACTI_OIL_LAMP_SW = 0x000A3ABE
VANILLA_ACTI_LIGHTBULB_ONOFF = 0x000560E1
VANILLA_ACTI_TOY_BEAR = 0x000F4A9B
VANILLA_ACTI_TOY_CAR = 0x000F4A9A
VANILLA_ACTI_BOOK_SINGLE = 0x000F75CD
VANILLA_FURN_WATER_PUMP = 0x000DB83B
VANILLA_CONT_COOLER_EMPTY = 0x0022B4A2
VANILLA_CONT_TOOLBOX = 0x0022B17D
VANILLA_STAT_CAMPFIRE_OFF = 0x00060D53
VANILLA_MSTT_FIRE_MED = 0x001DA025
VANILLA_MSTT_FIRE_SMALL = 0x001DA027
VANILLA_LIGH_FIRE_MED = 0x001EB2DB
VANILLA_LIGH_FIRE_SMALL = 0x0023859D
VANILLA_FURN_BENCH_PARK = 0x000DF45A
VANILLA_FURN_CHAIR_PATIO = 0x00083907
VANILLA_FURN_STOOL_WOOD = 0x0001F93B
VANILLA_STAT_TENT_FOREST = 0x00064130
VANILLA_STAT_WOOD_BARREL = 0x000211F4
VANILLA_STAT_WOOD_CRATE1 = 0x000211F5
VANILLA_STAT_WOOD_CRATE2 = 0x000211F6
VANILLA_STAT_SLEEPINGBAG = 0x000EE9EF
VANILLA_FURN_SLEEPBAG_SLEEP = 0x000D75BC
VANILLA_STAT_WAGON = 0x0021DBB5
VANILLA_STAT_NOODLE_PILE = 0x00023C3A
VANILLA_ACTI_WORKBENCH_NO_CONT = 0x0024A2FB
VANILLA_STAT_TABLE = 0x000978C6  # FancyTableCircle01 (Z top = 56.0)
VANILLA_STAT_METAL_SHELF = 0x001ABE38
VANILLA_STAT_BUTTERCUP = 0x0022CC0E
VANILLA_STAT_BUTTERCUP_HEAD = 0x0022CC0D
VANILLA_STAT_BUTTERCUP_BODY = 0x0022CC0B
VANILLA_STAT_BUTTERCUP_LEG = 0x0022CC0C
VANILLA_ALCH_WATER_PURIFIED = 0x000366C0

# Ropa, apariencia y efectos vanilla
VANILLA_ARMO_RESIDENT3 = 0x000E5084
VANILLA_ARMO_RESIDENT4 = 0x000A36BE
VANILLA_ARMO_RESIDENT5 = 0x000B3F4C
VANILLA_ARMO_RESIDENT6 = 0x000B3F4E
VANILLA_ARMO_RESIDENT7 = 0x000A740B
VANILLA_ARMO_MAXSON_COAT = 0x001FE1A6
VANILLA_ARMA_MAXSON_COAT = 0x001FE1A5
VANILLA_ARMO_HANCOCK_OUTFIT = 0x00116806
VANILLA_ARMA_HANCOCK_OUTFIT = 0x00116805
VANILLA_ARMO_KNITCAP = 0x000F6D84
VANILLA_ARMA_KNITCAP = 0x000F6D8E
VANILLA_ARMO_EYEGLASSES = 0x001C4BE8
VANILLA_ARMO_WASTELAND_COMMON = 0x001942D6
VANILLA_ARMO_RAIDER_SUIT1 = 0x000732B1
VANILLA_ARMO_RAIDER_SUIT2 = 0x000732B5
VANILLA_ARMO_MINUTEMAN_OUTFIT = 0x000E517B

VANILLA_HDPT_BIGBEARD16 = 0x001ED508
VANILLA_HDPT_BIGBEARD16_H = 0x001ED507
VANILLA_HDPT_BIGBEARD21 = 0x001ED513
VANILLA_HDPT_BIGBEARD21_H1 = 0x001ED511
VANILLA_HDPT_BIGBEARD21_H2 = 0x001ED512
VANILLA_HDPT_BEARD01 = 0x000E12A4
VANILLA_HDPT_BEARD13 = 0x00135A99
VANILLA_CLFM_HAIR_WHITE = 0x0019EE5A

VANILLA_RACE_HUMAN = 0x00013746
VANILLA_RACE_GHOUL = 0x000EAFB6

VANILLA_NPC_LUCY_ABERNATHY = 0x0006B4D2
VANILLA_NPC_DR_CARRINGTON = 0x00045ACD
VANILLA_NPC_MAYOR_MCDONOUGH = 0x00002F08
VANILLA_NPC_WISEMAN = 0x0003F234
VANILLA_NPC_BLAKE_ABERNATHY = 0x0006B4D3
VANILLA_NPC_PROCTOR_QUINLAN = 0x000642B6
VANILLA_NPC_LUCAS_MILLER = 0x01000000 + 0x00130B78  # fix below: 0x00130B78
VANILLA_NPC_LUCAS_MILLER = 0x00130B78
VANILLA_NPC_CONNIE_ABERNATHY = 0x0006B4D1
VANILLA_NPC_PATRICK = 0x001069FE
VANILLA_NPC_WOLFGANG = 0x00106A04
VANILLA_NPC_SIMONE = 0x00106A08
VANILLA_NPC_ROGER_WARWICK = 0x0003F23C
VANILLA_NPC_DEB = 0x00019978

VANILLA_MISC_GLASS = 0x0023CD67
VANILLA_MISC_CHIP = 0x00154AD2
VANILLA_MISC_LIGHTBULB = 0x0005A0D3
VANILLA_MISC_VACUUMTUBE = 0x00060AA3
VANILLA_ACTI_ALARM_CLOCK = 0x000B104C
VANILLA_MISC_ALARM_CLOCK = 0x001C9E92
VANILLA_ACTI_LUNCHBOX = 0x0024922B
VANILLA_MISC_LUNCHBOX = 0x001E55E5
VANILLA_BOOK_NOTE = 0x000727F0
VANILLA_MGEF_ARENA_CALM = 0x00020754
VANILLA_SPEL_ARENA_PACIFY = 0x00020755
VANILLA_COBJ_WORKSHOP_LIGHT = 0x00238448
VANILLA_FACT_PLAYER = 0x0001C21C
VANILLA_AVIF_HAPPINESS = 0x0000033B
VANILLA_KWDA_WORKSHOP_LIGHT = 0x0003037E
VANILLA_KYWD_WORKSHOP_FILTER_LIGHTS = 0x001D2A91
VANILLA_WORKSHOP_MENU_BNAM = 0x0005A0CA
VANILLA_SNDR_RADIO_TPL = 0x000AB8CC
VANILLA_SNDR_FX_TPL = 0x0024A0D0
VANILLA_SOUN_TPL = 0x00248D37
VANILLA_SNDR_PING_LOW = 0x00036E09
VANILLA_SNDR_PING_MID = 0x00036E0A
VANILLA_SNDR_PING_HIGH = 0x00036DFC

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


# ==============================================================================
# Utilidades binarias ESP y BA2
# ==============================================================================
def pack_sub(st: str, val_bytes: bytes) -> bytes:
    return st.encode("ascii") + struct.pack("<H", len(val_bytes)) + val_bytes


def pack_zstr(st: str, text: str) -> bytes:
    return pack_sub(st, text.encode("utf-8") + b"\x00")


def pack_record(rt: str, fid: int, payload: bytes, flags: int = 0, fver: int = 131, v2: int = 0) -> bytes:
    return rt.encode("ascii") + struct.pack("<IIIIHH", len(payload), flags, fid, 0, fver, v2) + payload


def pack_grup_top(label: bytes, records_bytes: bytes) -> bytes:
    return b"GRUP" + struct.pack("<I4sIII", 24 + len(records_bytes), label, 0, 0, 0) + records_bytes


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


def build_simple_vmad(script_name: str, props: list[tuple[str, int]] | None = None) -> bytes:
    """Construye VMAD v6 (Papyrus Object properties Type 1)."""
    sname = script_name.encode("ascii")
    props = props or []
    prop_bytes = bytearray()
    for pname, pfid in props:
        pb = pname.encode("ascii")
        prop_bytes.extend(struct.pack("<H", len(pb)) + pb)
        prop_bytes.extend(struct.pack("<BBHHI", 1, 1, 0, 0xFFFF, pfid))
    return (
        struct.pack("<HHHH", 6, 2, 1, len(sname))
        + sname
        + struct.pack("<BH", 0, len(props))
        + bytes(prop_bytes)
    )


def make_ctda_getstage(op_byte: int, stage_val: float, quest_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", op_byte, b"\x00\x00\x00", stage_val, 0x003A, b"\x00\x00", quest_fid, 0, 0, 0, -1)


def make_ctda_getglobal(op_byte: int, val: float, glob_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", op_byte, b"\x00\x00\x00", val, 0x004A, b"\x00\x00", glob_fid, 0, 0, 0, -1)


def make_ctda_getitemcount(op_byte: int, val: float, item_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", op_byte, b"\x00\x00\x00", val, 0x002F, b"\x00\x00", item_fid, 0, 2, 0x00000014, -1)


def pack_cond_ctda(cond: tuple) -> bytes:
    kind = cond[0]
    if kind == "stage":
        _, op_b, stg_f = cond
        return make_ctda_getstage(op_b, stg_f, FID_QUST_MAIN)
    if kind == "glob":
        _, op_b, val_f, glob_fid = cond
        return make_ctda_getglobal(op_b, val_f, glob_fid)
    if kind == "item":
        _, op_b, cnt_f, item_fid = cond
        return make_ctda_getitemcount(op_b, cnt_f, item_fid)
    raise ValueError(f"Tipo de condición CTDA desconocido: {cond!r}")


def make_ctda_getisid(npc_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", 0x00, b"\x00\x00\x00", 1.0, 0x0048, b"\x00\x00", npc_fid, 0, 0, 0, -1)


def make_ctda_getincurrentloc(loc_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", 0x00, b"\x00\x00\x00", 1.0, 0x0167, b"\x00\x00", loc_fid, 0, 0, 0, -1)


def make_ctda_getinfaction(op_byte: int, val: float, fact_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", op_byte, b"\x00\x00\x00", val, 0x0047, b"\x00\x00", fact_fid, 0, 0, 0, -1)


def make_ctda_getisvoicetype(vtyp_or_flst_fid: int) -> bytes:
    return struct.pack("<B3sfH2sIIIIi", 0x00, b"\x00\x00\x00", 1.0, 0x01AA, b"\x00\x00", vtyp_or_flst_fid, 0, 0, 0, -1)


def make_refr(
    fid: int,
    base_fid: int,
    pos_rot: tuple[float, float, float, float, float, float],
    flags: int = 0x00000400,
    scale: float | None = None,
    enable_parent: int | None = None,
    enable_flags: int = 0,
    xprm: bytes | None = None,
    xrdo: tuple[float, float, float, int] | None = None,
    vmad: bytes | None = None,
    edid: str | None = None,
) -> bytes:
    subs = bytearray()
    if edid is not None:
        subs.extend(pack_zstr("EDID", edid))
    if vmad is not None:
        subs.extend(pack_sub("VMAD", vmad))
    subs.extend(pack_sub("NAME", struct.pack("<I", base_fid)))
    if xprm is not None:
        subs.extend(pack_sub("XPRM", xprm))
    if xrdo is not None:
        subs.extend(pack_sub("XRDO", struct.pack("<fffI", *xrdo)))
    if enable_parent is not None:
        subs.extend(pack_sub("XESP", struct.pack("<II", enable_parent, enable_flags)))
    if scale is not None:
        subs.extend(pack_sub("XSCL", struct.pack("<f", scale)))
    subs.extend(pack_sub("DATA", struct.pack("<6f", *pos_rot)))
    return pack_record("REFR", fid, bytes(subs), flags=flags)


def make_achr(
    fid: int,
    npc_fid: int,
    pos_rot: tuple[float, float, float, float, float, float],
    flags: int = 0x00000400,
    enable_parent: int | None = None,
) -> bytes:
    subs = bytearray()
    subs.extend(pack_sub("NAME", struct.pack("<I", npc_fid)))
    if enable_parent is not None:
        subs.extend(pack_sub("XESP", struct.pack("<II", enable_parent, 0)))
    subs.extend(pack_sub("DATA", struct.pack("<6f", *pos_rot)))
    return pack_record("ACHR", fid, bytes(subs), flags=flags)


def make_map_marker(
    fid: int,
    edid: str,
    full_name: str,
    pos_rot: tuple[float, float, float, float, float, float],
    tnam_icon: int,
    fnam_flags: int,
    travel_heading_fid: int,
) -> bytes:
    subs = bytearray()
    subs.extend(pack_zstr("EDID", edid))
    subs.extend(pack_sub("NAME", struct.pack("<I", VANILLA_STAT_MAP_MARKER)))
    subs.extend(pack_sub("XMRK", b""))
    subs.extend(pack_sub("FNAM", struct.pack("<B", fnam_flags)))
    subs.extend(pack_zstr("FULL", full_name))
    subs.extend(pack_sub("TNAM", struct.pack("<H", tnam_icon)))
    subs.extend(pack_sub("XLKR", struct.pack("<II", 0, travel_heading_fid)))
    subs.extend(pack_sub("DATA", struct.pack("<6f", *pos_rot)))
    return pack_record("REFR", fid, bytes(subs), flags=0x00000400)


def make_door_refr(
    fid: int,
    edid: str,
    base_fid: int,
    pos_rot: tuple[float, float, float, float, float, float],
    dest_door_fid: int,
    dest_pos_rot: tuple[float, float, float, float, float, float],
) -> bytes:
    subs = bytearray()
    subs.extend(pack_zstr("EDID", edid))
    subs.extend(pack_sub("NAME", struct.pack("<I", base_fid)))
    subs.extend(pack_sub("XTEL", struct.pack("<I6fII", dest_door_fid, *dest_pos_rot, 0, 0)))
    subs.extend(pack_sub("DATA", struct.pack("<6f", *pos_rot)))
    return pack_record("REFR", fid, bytes(subs), flags=0x00000400)


def compile_papyrus_scripts(lang: str = "es") -> str:
    base_scripts = os.path.join(FO4_DATA_DIR, "Scripts", "Source", "Base")
    env = os.environ.copy()
    env["COMPLUS_OnlyUseLatestCLR"] = "1"
    if lang == "en":
        src_dir = PAPYRUS_SRC_EN_DIR
        out_dir = PAPYRUS_OUT_EN_DIR
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)
        notif_map = DATA_ES.EXTRA_STRINGS["papyrus_notifications"]
        matched: set[str] = set()
        for fn in sorted(os.listdir(PAPYRUS_SRC_DIR)):
            if not fn.lower().endswith(".psc"):
                continue
            txt = pathlib.Path(PAPYRUS_SRC_DIR, fn).read_text(encoding="utf-8")
            for es_s, en_s in notif_map.items():
                if es_s in txt:
                    matched.add(es_s)
                    txt = txt.replace(es_s, en_s)
            for ln, line in enumerate(txt.splitlines(), 1):
                if "Debug.Notification(" in line or "MessageBox(" in line:
                    bad_ch = [c for c in line if ord(c) > 127]
                    assert not bad_ch, f"Non-ASCII Spanish leak in {fn}:{ln}: {line}"
            pathlib.Path(src_dir, fn).write_text(txt, encoding="utf-8")
        assert len(matched) == len(notif_map), f"Missing Papyrus EN replacements: {set(notif_map) - matched}"
    else:
        src_dir = PAPYRUS_SRC_DIR
        out_dir = PAPYRUS_OUT_DIR
        os.makedirs(out_dir, exist_ok=True)

    cmd = [
        PAPYRUS_COMPILER,
        src_dir,
        "-f=Institute_Papyrus_Flags.flg",
        f"-i={base_scripts};{src_dir}",
        f"-o={out_dir}",
        "-a",
    ]
    subprocess.run(cmd, check=True, env=env)
    print(f"[Papyrus {lang.upper()}] Todos los scripts compilados correctamente en {os.path.basename(out_dir)}/.")
    return out_dir


def extract_esm_data() -> tuple[dict, dict[tuple[int, int], list[list[float]]]]:
    """Extrae plantillas exactas y grids LAND VHGT de las 5 celdas exteriores usadas."""
    needed = {
        (b"WRLD", VANILLA_WRLD_COMMONWEALTH): "wrld_cw",
        (b"CELL", VANILLA_CELL_COMMONWEALTH_PERS): "cell_cw_pers",
        (b"WRLD", VANILLA_WRLD_DIAMONDCITY): "wrld_dc",
        (b"CELL", VANILLA_CELL_DC_PERS): "cell_dc_pers",
        (b"CELL", VANILLA_CELL_CLARA_TPL): "cell_clara_tpl",
        (b"FACT", VANILLA_FACT_PLAYER): "fact_tpl",
        (b"NPC_", VANILLA_NPC_LUCY_ABERNATHY): "npc_clara_tpl",
        (b"NPC_", VANILLA_NPC_MAYOR_MCDONOUGH): "npc_santa_tpl",
        (b"NPC_", VANILLA_NPC_WISEMAN): "npc_tomas_tpl",
        (b"NPC_", VANILLA_NPC_PROCTOR_QUINLAN): "npc_mateo_tpl",
        (b"NPC_", VANILLA_NPC_LUCAS_MILLER): "npc_caleb_tpl",
        (b"NPC_", VANILLA_NPC_CONNIE_ABERNATHY): "npc_marta_tpl",
        (b"NPC_", VANILLA_NPC_PATRICK): "npc_chico_tpl",
        (b"NPC_", VANILLA_NPC_WOLFGANG): "npc_raider1_tpl",
        (b"NPC_", VANILLA_NPC_SIMONE): "npc_raider2_tpl",
        (b"NPC_", VANILLA_NPC_ROGER_WARWICK): "npc_guard1_tpl",
        (b"NPC_", VANILLA_NPC_DEB): "npc_guard2_tpl",
        (b"MISC", VANILLA_MISC_GLASS): "misc_tpl1",
        (b"MISC", VANILLA_MISC_CHIP): "misc_tpl2",
        (b"MISC", VANILLA_MISC_LIGHTBULB): "misc_lightbulb_tpl",
        (b"MISC", VANILLA_MISC_VACUUMTUBE): "misc_vacuumtube_tpl",
        (b"MISC", VANILLA_MISC_ALARM_CLOCK): "misc_alarmclock_tpl",
        (b"MISC", VANILLA_MISC_LUNCHBOX): "misc_lunchbox_tpl",
        (b"BOOK", VANILLA_BOOK_NOTE): "book_tpl",
        (b"MGEF", VANILLA_MGEF_ARENA_CALM): "mgef_calm_tpl",
        (b"SPEL", VANILLA_SPEL_ARENA_PACIFY): "spel_calm_tpl",
        (b"ALCH", VANILLA_ALCH_WATER_PURIFIED): "alch_tpl",
        (b"ACTI", VANILLA_ACTI_HAM_RADIO): "acti_radio_tpl",
        (b"ACTI", VANILLA_ACTI_OIL_LAMP_SW): "acti_lamp_tpl",
        (b"ACTI", VANILLA_ACTI_BOOK_SINGLE): "acti_book_tpl",
        (b"ACTI", VANILLA_ACTI_TOY_BEAR): "acti_generic_tpl",
        (b"ACTI", VANILLA_ACTI_ALARM_CLOCK): "acti_alarmclock_tpl",
        (b"ACTI", VANILLA_ACTI_LUNCHBOX): "acti_lunchbox_tpl",
        (b"CONT", VANILLA_CONT_COOLER_EMPTY): "cont_cooler_tpl",
        (b"COBJ", VANILLA_COBJ_WORKSHOP_LIGHT): "cobj_tpl",
        (b"ARMO", VANILLA_ARMO_MAXSON_COAT): "armo_maxson_tpl",
        (b"ARMA", VANILLA_ARMA_MAXSON_COAT): "arma_maxson_tpl",
        (b"ARMO", VANILLA_ARMO_HANCOCK_OUTFIT): "armo_hancock_tpl",
        (b"ARMA", VANILLA_ARMA_HANCOCK_OUTFIT): "arma_hancock_tpl",
        (b"ARMO", VANILLA_ARMO_KNITCAP): "armo_hat_tpl",
        (b"ARMA", VANILLA_ARMA_KNITCAP): "arma_hat_tpl",
        (b"SNDR", VANILLA_SNDR_RADIO_TPL): "sndr_radio_tpl",
        (b"SNDR", VANILLA_SNDR_FX_TPL): "sndr_fx_tpl",
        (b"SNDR", VANILLA_SNDR_PING_MID): "sndr_pipboy2d_tpl",
        (b"SOUN", VANILLA_SOUN_TPL): "soun_tpl",
    }
    target_land_cells = {(-8, -4), (-10, -3), (-12, -3), (-13, -4), (-9, -10)}
    found: dict = {}
    lands: dict[tuple[int, int], list[list[float]]] = {}
    cellar_raw_children: list[tuple[bytes, int, int, int, int, bytes]] = []
    base_rt_map: dict[int, bytes] = {}
    cell6_end = 0

    with open(FO4_ESM_PATH, "rb") as f:
        data = f.read()

    p = 0
    n = len(data)
    in_cw = False
    cur_cell_xy = None

    while p + 24 <= n:
        rt = data[p : p + 4]
        sz = struct.unpack_from("<I", data, p + 4)[0]
        if rt == b"GRUP":
            gl, gt = struct.unpack_from("<II", data, p + 8)
            if gt == 1:
                in_cw = (gl == VANILLA_WRLD_COMMONWEALTH)
            elif gt == 6 and gl == VANILLA_CELL_CLARA_TPL:
                cell6_end = p + sz
            p += 24
            continue
        fl, fid = struct.unpack_from("<II", data, p + 8)
        fver, v2 = struct.unpack_from("<HH", data, p + 20)

        if rt in (b"STAT", b"TXST", b"SOUN", b"LIGH", b"FURN", b"BNDS", b"ALCH", b"MISC", b"AMMO", b"CONT", b"MSTT", b"ACTI", b"DOOR"):
            base_rt_map[fid] = rt

        if p < cell6_end and rt in (b"REFR", b"NAVM"):
            cbody = data[p + 24 : p + 24 + sz]
            if fl & 0x00040000:
                cbody = zlib.decompress(cbody[4:])
            cellar_raw_children.append((rt, fl & ~0x00040000, fid, fver, v2, cbody))

        if (rt, fid) in needed:
            body = data[p + 24 : p + 24 + sz]
            if fl & 0x00040000:
                body = zlib.decompress(body[4:])
            found[needed[(rt, fid)]] = (fl & ~0x00040000, fver, v2, body)

        if in_cw and rt == b"CELL":
            pay = data[p + 24 : p + 24 + sz]
            if fl & 0x00040000:
                pay = zlib.decompress(pay[4:])
            cur_cell_xy = None
            for st, sd in iter_subrecords(pay):
                if st == "XCLC" and len(sd) >= 8:
                    cur_cell_xy = struct.unpack_from("<ii", sd, 0)
                    break
        elif in_cw and rt == b"LAND" and cur_cell_xy in target_land_cells:
            pay = data[p + 24 : p + 24 + sz]
            if fl & 0x00040000:
                pay = zlib.decompress(pay[4:])
            for st, sd in iter_subrecords(pay):
                if st == "VHGT" and len(sd) >= 1093:
                    off = struct.unpack_from("<f", sd, 0)[0]
                    deltas = struct.unpack_from("<1089b", sd, 4)
                    grid = [[0.0] * 33 for _ in range(33)]
                    row_h = off * 8.0
                    for r in range(33):
                        row_h += deltas[r * 33] * 8.0
                        h = row_h
                        grid[r][0] = h
                        for c in range(1, 33):
                            h += deltas[r * 33 + c] * 8.0
                            grid[r][c] = h
                    lands[cur_cell_xy] = grid
                    break

        p += 24 + sz

    missing = [v for v in needed.values() if v not in found]
    if missing:
        raise RuntimeError(f"Faltan plantillas en Fallout4.esm: {missing}")
    if len(lands) != len(target_land_cells):
        raise RuntimeError(f"Faltan LAND VHGT de celdas: {target_land_cells - set(lands.keys())}")

    keep_base_rts = {b"STAT", b"TXST", b"SOUN", b"LIGH", b"FURN", b"BNDS", b"MSTT"}
    cellar_props: list[tuple[int, int, int, bytes]] = []
    cellar_navms: list[tuple[int, int, int, bytes]] = []
    for crt, cfl, cfid, cfver, cv2, cbody in cellar_raw_children:
        if crt == b"NAVM":
            cellar_navms.append((cfl, cfver, cv2, cbody))
        elif crt == b"REFR":
            if cfid in VANILLA_REFR_JOHN_SKIP:
                continue
            nm = next((struct.unpack("<I", sd)[0] for st, sd in iter_subrecords(cbody) if st == "NAME" and len(sd) == 4), 0)
            if base_rt_map.get(nm) in keep_base_rts:
                cellar_props.append((cfl, cfver, cv2, cbody))
    if not cellar_props or not cellar_navms:
        raise RuntimeError("No se pudo extraer la geometria o NAVM de DmndJohnsHouse01 (0x00001E52)")
    found["cellar_props"] = cellar_props
    found["cellar_navms"] = cellar_navms
    return found, lands


def sample_land_z(lands: dict[tuple[int, int], list[list[float]]], wx: float, wy: float) -> float:
    """Interpolación bilineal exacta de la cota Z del terreno Fallout4.esm en (wx, wy)."""
    cx = int(wx // 4096.0)
    cy = int(wy // 4096.0)
    grid = lands[(cx, cy)]
    lx = (wx - cx * 4096.0) / 128.0
    ly = (wy - cy * 4096.0) / 128.0
    c0 = max(0, min(31, int(lx)))
    r0 = max(0, min(31, int(ly)))
    fx = max(0.0, min(1.0, lx - c0))
    fy = max(0.0, min(1.0, ly - r0))
    z00 = grid[r0][c0]
    z10 = grid[r0][c0 + 1]
    z01 = grid[r0 + 1][c0]
    z11 = grid[r0 + 1][c0 + 1]
    z0 = z00 * (1.0 - fx) + z10 * fx
    z1 = z01 * (1.0 - fx) + z11 * fx
    return z0 * (1.0 - fy) + z1 * fy


def audit_no_raw_lstrings(esp_bytes: bytes) -> None:
    """Auditoría obligatoria anti-lstrings (fo4-lstring-audit.md)."""
    bad = []
    tes4_sz = struct.unpack_from("<I", esp_bytes, 4)[0]

    def walk(s: int, e: int):
        pos = s
        while pos < e:
            rt = esp_bytes[pos : pos + 4].decode("ascii", "ignore")
            sz = struct.unpack_from("<I", esp_bytes, pos + 4)[0]
            if rt == "GRUP":
                walk(pos + 24, pos + sz)
                pos += sz
            else:
                fl, fid = struct.unpack_from("<II", esp_bytes, pos + 8)
                raw = esp_bytes[pos + 24 : pos + 24 + sz]
                if fl & 0x00040000:
                    raw = zlib.decompress(raw[4:])
                txt_tags = TEXT_SUBRECORDS_BY_RT.get(rt, set())
                if txt_tags:
                    for st, sd in iter_subrecords(raw):
                        if st in txt_tags:
                            if len(sd) == 0 or sd[-1] != 0:
                                bad.append((rt, hex(fid), st, sd[:16].hex()))
                            else:
                                for b in sd[:-1]:
                                    if b < 0x20 and b not in (9, 10, 13):
                                        bad.append((rt, hex(fid), st, sd[:16].hex()))
                                        break
                pos += 24 + sz

    walk(24 + tes4_sz, len(esp_bytes))
    if bad:
        raise RuntimeError(f"Auditoría anti-lstrings fallida ({len(bad)} errores): {bad[:5]}")
    print("[QA] Auditoría anti-lstrings OK: 0 lstrings crudos de 32 bits detectados.")


def build_esp_file(tpl: dict, lands: dict[tuple[int, int], list[list[float]]], dst_esp: str) -> None:
    # 1. VTYP (0x01000801..0x01000807)
    vtyp_defs = [
        (FID_VTYP_CLARA, "NEY_VTYP_ClaraBuci", 1),
        (FID_VTYP_MADRE, "NEY_VTYP_MadreClara", 1),
        (FID_VTYP_SANTA, "NEY_VTYP_Santa", 0),
        (FID_VTYP_TOMAS, "NEY_VTYP_Tomas", 0),
        (FID_VTYP_MATEO, "NEY_VTYP_Mateo", 0),
        (FID_VTYP_CALEB, "NEY_VTYP_Caleb", 0),
        (FID_VTYP_MARTA, "NEY_VTYP_Marta", 1),
    ]
    vtyp_recs = bytearray()
    for vfid, vedid, female_bit in vtyp_defs:
        vtyp_recs.extend(
            pack_record("VTYP", vfid, pack_zstr("EDID", vedid) + pack_sub("DNAM", struct.pack("<B", female_bit)), fver=16)
        )
    grup_vtyp = pack_grup_top(b"VTYP", bytes(vtyp_recs))

    # 1b. GLOB (0x01000890..0x01000897) — Variables globales epistémicas EDG
    glob_defs = [
        (DATA_ES.FID_GLOB_CLARA_RADIO_REPAIRED, "NEY_Glob_ClaraRadioRepaired"),
        (DATA_ES.FID_GLOB_CLARA_TREE_LIT, "NEY_Glob_ClaraTreeLit"),
        (DATA_ES.FID_GLOB_CLARA_REPLY_HEARD, "NEY_Glob_ClaraReplyHeard"),
        (DATA_ES.FID_GLOB_CHISPA1_STATE, "NEY_Glob_Chispa1State"),
        (DATA_ES.FID_GLOB_CHISPA2_STATE, "NEY_Glob_Chispa2State"),
        (DATA_ES.FID_GLOB_CHISPAS_DONE, "NEY_Glob_ChispasDone"),
        (DATA_ES.FID_GLOB_CALEB_HEARD, "NEY_Glob_CalebHeard"),
        (DATA_ES.FID_GLOB_MARTA_HEARD, "NEY_Glob_MartaHeard"),
        (DATA_ES.FID_GLOB_PROVISIONS_GIVEN, "NEY_Glob_ProvisionsGiven"),
        (FID_GLOB_DC_CHRISTMAS_ACTIVE, "NEY_Glob_DCChristmasActive"),
    ]
    glob_recs = b"".join(
        pack_record("GLOB", gfid, pack_zstr("EDID", gedid) + pack_sub("FLTV", struct.pack("<f", 0.0)), fver=131)
        for gfid, gedid in glob_defs
    )
    grup_glob = pack_grup_top(b"GLOB", glob_recs)

    # 2. FACT (0x0100080A..0x0100080C) — Facciones pacíficas / aisladas (FO4-EP-001)
    _, _, _, fact_raw = tpl["fact_tpl"]

    def make_fact(fid: int, edid: str, full_name: str, ally_fids: list[int], friend_fids: list[int] | None = None) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        subs.extend(pack_zstr("FULL", full_name))
        for af in ally_fids:
            # XNAM: faction_fid, mod=0, reaction=2 (Ally)
            subs.extend(pack_sub("XNAM", struct.pack("<IiI", af, 0, 2)))
        for ff in (friend_fids or []):
            # XNAM: faction_fid, mod=0, reaction=3 (Friend)
            subs.extend(pack_sub("XNAM", struct.pack("<IiI", ff, 0, 3)))
        for st, sd in iter_subrecords(fact_raw):
            if st in ("EDID", "FULL", "XNAM"):
                continue
            elif st == "DATA":
                subs.extend(pack_sub("DATA", struct.pack("<I", 0)))
            else:
                subs.extend(pack_sub(st, sd))
        return pack_record("FACT", fid, bytes(subs))

    ex = DATA_ES.EXTRA_STRINGS
    grup_fact = pack_grup_top(
        b"FACT",
        make_fact(FID_FACT_SANTA_PEACE, "NEY_SantaPeaceFaction", ex["fact_peace"], [VANILLA_FACT_PLAYER], VANILLA_HOSTILE_FACTIONS_PEACE)
        + make_fact(FID_FACT_TRUCE_RAIDER, "NEY_TruceRaiderFaction", ex["fact_raider"], [VANILLA_FACT_PLAYER])
        + make_fact(FID_FACT_TRUCE_CARAVAN, "NEY_TruceCaravanFaction", ex["fact_caravan"], [VANILLA_FACT_PLAYER]),
    )

    # 2b. FLST (Listas de tipos de voz de ciudadanos de Diamond City)
    def make_flst(fid: int, edid: str, items: list[int]) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        for it in items:
            subs.extend(pack_sub("LNAM", struct.pack("<I", it)))
        return pack_record("FLST", fid, bytes(subs))

    dc_male_vids = [vfid for vfid, _ed in DATA_ES.DC_CITIZEN_VTYPS_MALE]
    dc_female_vids = [vfid for vfid, _ed in DATA_ES.DC_CITIZEN_VTYPS_FEMALE]
    grup_flst = pack_grup_top(
        b"FLST",
        make_flst(FID_FLST_DC_VOICES_MALE, "NEY_FLST_DCVoicesMale", dc_male_vids)
        + make_flst(FID_FLST_DC_VOICES_FEMALE, "NEY_FLST_DCVoicesFemale", dc_female_vids)
        + make_flst(FID_FLST_DC_VOICES_ALL, "NEY_FLST_DCVoicesAll", dc_male_vids + dc_female_vids),
    )

    # 3. MSWP + ARMA + ARMO (Traje y Gorro 3D de Nicolás) + OTFT
    mswp_subs = (
        pack_zstr("EDID", "NEY_MSWP_AbrigoSanta")
        + pack_zstr("BNAM", r"Clothes\VaultTecSalesman\VTSalesman.BGSM")
        + pack_zstr("SNAM", r"NEY\SantaSuit.bgsm")
    )
    grup_mswp = pack_grup_top(b"MSWP", pack_record("MSWP", FID_MSWP_ABRIGO_SANTA, mswp_subs))

    _, _, _, arma_raw = tpl["arma_hancock_tpl"]
    arma_subs = bytearray()
    arma_subs.extend(pack_zstr("EDID", "NEY_ARMA_AbrigoSanta"))
    for st, sd in iter_subrecords(arma_raw):
        if st in ("EDID", "MOD4", "MOD5", "MO4T", "MO5T", "MO2S", "MO3S", "MO4S", "MO5S"):
            continue
        elif st == "BOD2" and len(sd) >= 4:
            bod2 = bytearray(sd)
            val = struct.unpack_from("<I", bod2, 0)[0] | 0x00000030
            struct.pack_into("<I", bod2, 0, val)
            arma_subs.extend(pack_sub("BOD2", bytes(bod2)))
        elif st in ("MOD2", "MOD3"):
            arma_subs.extend(pack_zstr(st, r"NEY\SantaSuitM.nif"))
        else:
            arma_subs.extend(pack_sub(st, sd))

    _, _, _, arma_hat_raw = tpl["arma_hat_tpl"]
    arma_hat_subs = bytearray()
    arma_hat_subs.extend(pack_zstr("EDID", "NEY_ARMA_GorroSanta"))
    for st, sd in iter_subrecords(arma_hat_raw):
        if st in ("EDID", "MOD4", "MOD5", "MO4T", "MO5T", "MO2S", "MO3S", "MO4S", "MO5S"):
            continue
        elif st == "BOD2" and len(sd) >= 4:
            bod2 = bytearray(sd)
            struct.pack_into("<I", bod2, 0, 0x00000001)  # Hair Top solamente
            arma_hat_subs.extend(pack_sub("BOD2", bytes(bod2)))
        elif st in ("MOD2", "MOD3"):
            arma_hat_subs.extend(pack_zstr(st, r"NEY\SantaHat.nif"))
        else:
            arma_hat_subs.extend(pack_sub(st, sd))

    grup_arma = pack_grup_top(
        b"ARMA",
        pack_record("ARMA", FID_ARMA_ABRIGO_SANTA, bytes(arma_subs))
        + pack_record("ARMA", FID_ARMA_GORRO_SANTA, bytes(arma_hat_subs)),
    )

    _, _, _, armo_raw = tpl["armo_hancock_tpl"]
    armo_subs = bytearray()
    armo_subs.extend(pack_zstr("EDID", "NEY_ARMO_AbrigoSanta"))
    for st, sd in iter_subrecords(armo_raw):
        if st in ("EDID", "PTRN", "ONAM", "ATTX"):
            continue
        elif st == "BOD2" and len(sd) >= 4:
            bod2 = bytearray(sd)
            val = struct.unpack_from("<I", bod2, 0)[0] | 0x00000030
            struct.pack_into("<I", bod2, 0, val)
            armo_subs.extend(pack_sub("BOD2", bytes(bod2)))
        elif st == "FULL":
            armo_subs.extend(pack_zstr("FULL", ex["santa_suit_name"]))
        elif st == "DESC":
            armo_subs.extend(pack_zstr("DESC", ex["santa_suit_desc"]))
        elif st == "MODL" and len(sd) == 4 and struct.unpack("<I", sd)[0] == VANILLA_ARMA_HANCOCK_OUTFIT:
            armo_subs.extend(pack_sub("MODL", struct.pack("<I", FID_ARMA_ABRIGO_SANTA)))
        else:
            armo_subs.extend(pack_sub(st, sd))

    _, _, _, armo_hat_raw = tpl["armo_hat_tpl"]
    armo_hat_subs = bytearray()
    armo_hat_subs.extend(pack_zstr("EDID", "NEY_ARMO_GorroSanta"))
    for st, sd in iter_subrecords(armo_hat_raw):
        if st in ("EDID", "PTRN", "ONAM", "ATTX"):
            continue
        elif st == "BOD2" and len(sd) >= 4:
            bod2 = bytearray(sd)
            struct.pack_into("<I", bod2, 0, 0x00000001)  # Preserva barba, pelo lateral y gafas
            armo_hat_subs.extend(pack_sub("BOD2", bytes(bod2)))
        elif st == "FULL":
            armo_hat_subs.extend(pack_zstr("FULL", ex["santa_hat_name"]))
        elif st == "DESC":
            armo_hat_subs.extend(pack_zstr("DESC", ex["santa_hat_desc"]))
        elif st == "MODL" and len(sd) == 4 and struct.unpack("<I", sd)[0] == VANILLA_ARMA_KNITCAP:
            armo_hat_subs.extend(pack_sub("MODL", struct.pack("<I", FID_ARMA_GORRO_SANTA)))
        else:
            armo_hat_subs.extend(pack_sub(st, sd))

    grup_armo = pack_grup_top(
        b"ARMO",
        pack_record("ARMO", FID_ARMO_ABRIGO_SANTA, bytes(armo_subs))
        + pack_record("ARMO", FID_ARMO_GORRO_SANTA, bytes(armo_hat_subs)),
    )

    otft_defs = [
        (FID_OTFT_CLARA, "NEY_OTFT_ClaraBuci", [VANILLA_ARMO_RESIDENT7]),
        (FID_OTFT_SANTA, "NEY_OTFT_Santa", [FID_ARMO_ABRIGO_SANTA, FID_ARMO_GORRO_SANTA]),
        (FID_OTFT_TOMAS, "NEY_OTFT_Tomas", [VANILLA_ARMO_RESIDENT4]),
        (FID_OTFT_MATEO, "NEY_OTFT_Mateo", [VANILLA_ARMO_RESIDENT4, VANILLA_ARMO_EYEGLASSES]),
        (FID_OTFT_CALEB, "NEY_OTFT_Caleb", [VANILLA_ARMO_RESIDENT3]),
        (FID_OTFT_MARTA, "NEY_OTFT_Marta", [VANILLA_ARMO_RESIDENT6]),
        (FID_OTFT_CHICO_FIEBRE, "NEY_OTFT_ChicoFiebre", [VANILLA_ARMO_WASTELAND_COMMON]),
        (FID_OTFT_RAIDER1, "NEY_OTFT_RaiderTregua1", [VANILLA_ARMO_RAIDER_SUIT1]),
        (FID_OTFT_RAIDER2, "NEY_OTFT_RaiderTregua2", [VANILLA_ARMO_RAIDER_SUIT2]),
        (FID_OTFT_GUARD1, "NEY_OTFT_GuardiaCaravana1", [VANILLA_ARMO_MINUTEMAN_OUTFIT]),
        (FID_OTFT_GUARD2, "NEY_OTFT_GuardiaCaravana2", [VANILLA_ARMO_RESIDENT5]),
    ]
    otft_recs = bytearray()
    for ofid, oedid, items in otft_defs:
        inams = b"".join(struct.pack("<I", it) for it in items)
        otft_recs.extend(pack_record("OTFT", ofid, pack_zstr("EDID", oedid) + pack_sub("INAM", inams)))
    grup_otft = pack_grup_top(b"OTFT", bytes(otft_recs))

    # 3b. STAT propios (Puesto y Carteles de Tomás)
    def make_stat(fid: int, edid: str, obnd: tuple[int, int, int, int, int, int], modl: str) -> bytes:
        subs = (
            pack_zstr("EDID", edid)
            + pack_sub("OBND", struct.pack("<6h", *obnd))
            + pack_zstr("MODL", modl)
            + pack_sub("DNAM", bytes.fromhex("0000b442000000000000803f0000803f"))
        )
        return pack_record("STAT", fid, subs)

    stat_recs = (
        make_stat(FID_STAT_PUESTO_TOMAS, "NEY_STAT_PuestoTomas", (-65, -45, 0, 65, 47, 200), r"Furniture\Workshop\WorkshopVendors\WorkshopVendorGeneral01.nif")
        + make_stat(FID_STAT_CARTEL_TOMAS_MAIN, "NEY_STAT_CartelTomasMain", (-70, -15, -25, 70, 15, 145), r"NEY\TomasSignMain.nif")
        + make_stat(FID_STAT_CARTEL_TOMAS_COOLER, "NEY_STAT_CartelTomasCooler", (-42, -12, -20, 42, 12, 95), r"NEY\TomasSignCooler.nif")
        + make_stat(FID_STAT_CARTEL_MATEO_MAIN, "NEY_STAT_CartelMateoMain", (-70, -15, -25, 70, 15, 145), r"NEY\MateoSignMain.nif")
        + make_stat(FID_STAT_TOY_BEAR, "NEY_STAT_ToyBear", (-13, -6, -10, 13, 6, 13), r"SetDressing\TeddyBear\ToyTeddyBearClean01.nif")
        + make_stat(FID_STAT_TOY_CAR, "NEY_STAT_ToyCar", (-11, -4, 0, 11, 4, 6), r"Props\ToyCar.nif")
        + make_stat(FID_STAT_TOY_ROCKET, "NEY_STAT_ToyRocket", (-7, -7, 0, 7, 7, 23), r"Props\ToyRocket01.nif")
    )
    grup_stat = pack_grup_top(b"STAT", stat_recs)

    # 4. MISC (0x01000830..0x01000835)
    pickup_vmad = build_simple_vmad("NEY_QuestItemPickupScript", [("MainQuest", FID_QUST_MAIN)])
    _, _, _, misc1_raw = tpl["misc_tpl1"]
    _, _, _, misc2_raw = tpl["misc_tpl2"]
    _, _, _, misc_bulb_raw = tpl["misc_lightbulb_tpl"]
    _, _, _, misc_tube_raw = tpl["misc_vacuumtube_tpl"]
    _, _, _, misc_clock_raw = tpl["misc_alarmclock_tpl"]
    _, _, _, misc_lunchbox_raw = tpl["misc_lunchbox_tpl"]

    oil_lamp_modl = next(
        (sd.rstrip(b"\x00").decode("utf-8") for st, sd in iter_subrecords(tpl["acti_lamp_tpl"][3]) if st == "MODL"),
        r"SetDressing\LightFixtures\LightOilLampOnOffSwitch.nif",
    )

    def make_misc(
        fid: int,
        edid: str,
        full_name: str,
        raw_tpl: bytes,
        caps: int,
        weight: float,
        with_vmad: bool = False,
        model_override: str | None = None,
    ) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        if with_vmad:
            subs.extend(pack_sub("VMAD", pickup_vmad))
        for st, sd in iter_subrecords(raw_tpl):
            if st in ("EDID", "VMAD", "CVPA", "PTRN", "DEST", "DSTD", "DMDL", "DMDT", "DSTF"):
                continue
            elif st == "FULL":
                subs.extend(pack_zstr("FULL", full_name))
            elif st == "MODL" and model_override is not None:
                subs.extend(pack_zstr("MODL", model_override))
            elif st == "MODT" and model_override is not None:
                continue
            elif st == "DATA":
                subs.extend(pack_sub("DATA", struct.pack("<If", caps, weight)))
            else:
                subs.extend(pack_sub(st, sd))
        return pack_record("MISC", fid, bytes(subs))

    grup_misc = pack_grup_top(
        b"MISC",
        make_misc(FID_MISC_VALVULA, "NEY_MISC_ValvulaTransmisor", DATA_ES.ITEMS_ES["valvula_name"], misc_tube_raw, 15, 0.2, True)
        + make_misc(FID_MISC_BOMBILLA, "NEY_MISC_BombillaColor", DATA_ES.ITEMS_ES["bombilla_name"], misc_bulb_raw, 10, 0.1, True)
        + make_misc(FID_MISC_REGALO_TOMAS, "NEY_MISC_RegaloTomas", DATA_ES.ITEMS_ES["regalo_tomas_name"], misc1_raw, 25, 0.5, False)
        + make_misc(FID_MISC_MECANISMO, "NEY_MISC_MecanismoCuerda", DATA_ES.ITEMS_ES["mecanismo_name"], misc_clock_raw, 20, 0.2, True)
        + make_misc(FID_MISC_CAJA_MUSICA, "NEY_MISC_CajaMusicaClara", DATA_ES.ITEMS_ES["caja_musica_name"], misc_lunchbox_raw, 60, 0.5, False)
        + make_misc(FID_MISC_PROVISIONES, "NEY_MISC_ProvisionesSanta", DATA_ES.ITEMS_ES["provisiones_name"], misc1_raw, 30, 1.0, False)
        + make_misc(FID_MISC_FAROL_ESPERANZA, "NEY_MISC_FarolEsperanza", DATA_ES.ITEMS_ES["farol_recuerdo_name"], misc1_raw, 120, 1.0, False, model_override=oil_lamp_modl),
    )

    # 5. BOOK (0x01000838..0x0100083E)
    _, _, _, book_raw = tpl["book_tpl"]

    def make_book(fid: int, edid: str, full_name: str, desc_txt: str) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        for st, sd in iter_subrecords(book_raw):
            if st in ("EDID", "VMAD", "PTRN"):
                continue
            elif st == "FULL":
                subs.extend(pack_zstr("FULL", full_name))
            elif st == "DESC":
                subs.extend(pack_zstr("DESC", desc_txt))
            else:
                subs.extend(pack_sub(st, sd))
        return pack_record("BOOK", fid, bytes(subs))

    grup_book = pack_grup_top(
        b"BOOK",
        make_book(FID_NOTE_CUENTO_MADRE, "NEY_NOTE_CuentoMadre", DATA_ES.ITEMS_ES["cuento_madre_name"], DATA_ES.BOOK_TEXTS_ES["cuento_madre"])
        + make_book(FID_NOTE_HOLO_NANA, "NEY_NOTE_HOLO_NanaInvierno", DATA_ES.ITEMS_ES["holo_nana_name"], DATA_ES.BOOK_TEXTS_ES["holo_nana"])
        + make_book(FID_NOTE_ANOTACIONES_SANTA, "NEY_NOTE_AnotacionesSanta", DATA_ES.ITEMS_ES["anotaciones_santa_name"], DATA_ES.BOOK_TEXTS_ES["anotaciones_santa"])
        + make_book(FID_NOTE_CARTEL_AGUA, "NEY_NOTE_CartelAgua", DATA_ES.ITEMS_ES["cartel_agua_name"], DATA_ES.BOOK_TEXTS_ES["cartel_agua"])
        + make_book(FID_NOTE_CARTA_CALEB, "NEY_NOTE_CartaCaleb", DATA_ES.ITEMS_ES["carta_caleb_name"], DATA_ES.BOOK_TEXTS_ES["carta_caleb"])
        + make_book(FID_NOTE_DESPEDIDA_ARBOL, "NEY_NOTE_DespedidaArbol", DATA_ES.ITEMS_ES["despedida_arbol_name"], DATA_ES.BOOK_TEXTS_ES["despedida_arbol"])
        + make_book(FID_NOTE_DESPEDIDA_SANTA, "NEY_NOTE_DespedidaSanta", DATA_ES.ITEMS_ES["despedida_santa_name"], DATA_ES.BOOK_TEXTS_ES["despedida_santa"]),
    )

    # 6. MGEF + SPEL + ALCH (Campana de Tregua reutilizable y pacifista)
    _, _, _, mgef_raw = tpl["mgef_calm_tpl"]
    mgef_subs = bytearray()
    mgef_subs.extend(pack_zstr("EDID", "NEY_MGEF_CalmaTregua"))
    bell_vmad = build_simple_vmad(
        "NEY_CampanaTreguaScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("CampanaTreguaItem", FID_ITEM_CAMPANA_TREGUA),
            ("CalmaTreguaSpell", FID_SPEL_CALMA_TREGUA),
            ("MsgBellCalm", FID_MSG_BELL_CALM),
            ("MsgBellCooldown", FID_MSG_BELL_COOLDOWN),
            ("SoundBell", FID_SNDR_CAMPANA_TREGUA),
        ],
    )
    mgef_subs.extend(pack_sub("VMAD", bell_vmad))
    for st, sd in iter_subrecords(mgef_raw):
        if st in ("EDID", "VMAD", "CTDA"):
            continue
        elif st == "FULL":
            mgef_subs.extend(pack_zstr("FULL", DATA_ES.ITEMS_ES["campana_name"]))
        elif st == "DNAM":
            mgef_subs.extend(pack_zstr("DNAM", ex["bell_mgef_dnam"]))
        else:
            mgef_subs.extend(pack_sub(st, sd))
    grup_mgef = pack_grup_top(b"MGEF", pack_record("MGEF", FID_MGEF_CALMA_TREGUA, bytes(mgef_subs)))

    _, _, _, spel_raw = tpl["spel_calm_tpl"]
    spel_subs = bytearray()
    spel_subs.extend(pack_zstr("EDID", "NEY_SPEL_CalmaTregua"))
    wrote_ef = False
    for st, sd in iter_subrecords(spel_raw):
        if st in ("EDID", "CTDA"):
            continue
        elif st == "FULL":
            spel_subs.extend(pack_zstr("FULL", DATA_ES.ITEMS_ES["campana_name"]))
        elif st == "DESC":
            spel_subs.extend(pack_zstr("DESC", ex["bell_spel_desc"]))
        elif st in ("EFID", "EFIT"):
            if not wrote_ef:
                wrote_ef = True
                spel_subs.extend(pack_sub("EFID", struct.pack("<I", VANILLA_MGEF_ARENA_CALM)))
                spel_subs.extend(pack_sub("EFIT", struct.pack("<fII", 100.0, 0, 20)))
        else:
            spel_subs.extend(pack_sub(st, sd))
    grup_spel = pack_grup_top(b"SPEL", pack_record("SPEL", FID_SPEL_CALMA_TREGUA, bytes(spel_subs)))

    _, _, _, alch_raw = tpl["alch_tpl"]
    alch_subs = bytearray()
    alch_subs.extend(pack_zstr("EDID", "NEY_ITEM_CampanaTregua"))
    wrote_alch_ef = False
    for st, sd in iter_subrecords(alch_raw):
        if st in ("EDID", "PTRN"):
            continue
        elif st == "FULL":
            alch_subs.extend(pack_zstr("FULL", DATA_ES.ITEMS_ES["campana_name"]))
        elif st == "DESC":
            alch_subs.extend(pack_zstr("DESC", ex["bell_alch_desc"]))
        elif st == "MODL":
            alch_subs.extend(pack_zstr("MODL", r"SetDressing\Boats\Bell_01.nif"))
        elif st == "MODT":
            continue
        elif st == "DATA":
            alch_subs.extend(pack_sub("DATA", struct.pack("<f", 0.5)))
        elif st in ("EFID", "EFIT"):
            if not wrote_alch_ef:
                wrote_alch_ef = True
                alch_subs.extend(pack_sub("EFID", struct.pack("<I", FID_MGEF_CALMA_TREGUA)))
                alch_subs.extend(pack_sub("EFIT", struct.pack("<fII", 1.0, 0, 1)))
        else:
            alch_subs.extend(pack_sub(st, sd))
    grup_alch = pack_grup_top(b"ALCH", pack_record("ALCH", FID_ITEM_CAMPANA_TREGUA, bytes(alch_subs)))

    # 7. NPC_ (0x01000820..0x01000825)
    def make_npc(
        fid: int,
        edid: str,
        full_name: str,
        short_name: str,
        raw_tpl: bytes,
        vtyp_fid: int | None,
        otft_fid: int,
        acbs_flags: int,
        faction_fid: int,
        race_fid: int = VANILLA_RACE_HUMAN,
        is_santa: bool = False,
    ) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        wrote_snam = False
        wrote_hclf = False
        wrote_beard = False
        wrote_mwgt = False
        for st, sd in iter_subrecords(raw_tpl):
            if st in ("EDID", "VMAD", "CRIF", "PKID", "KSIZ", "KWDA", "TPLT", "TPTA", "COCT", "CNTO"):
                continue
            elif st == "ACBS" and len(sd) >= 20:
                acbs = bytearray(sd)
                struct.pack_into("<I", acbs, 0, acbs_flags)
                subs.extend(pack_sub("ACBS", bytes(acbs)))
            elif st == "SNAM":
                if not wrote_snam:
                    wrote_snam = True
                    subs.extend(pack_sub("SNAM", struct.pack("<IB", faction_fid, 0)))
            elif st == "VTCK":
                if vtyp_fid is not None:
                    subs.extend(pack_sub("VTCK", struct.pack("<I", vtyp_fid)))
                else:
                    subs.extend(pack_sub("VTCK", sd))
            elif st == "RNAM":
                subs.extend(pack_sub("RNAM", struct.pack("<I", race_fid)))
            elif st == "DOFT":
                subs.extend(pack_sub("DOFT", struct.pack("<I", otft_fid)))
            elif st == "FULL":
                subs.extend(pack_zstr("FULL", full_name))
            elif st == "SHRT":
                subs.extend(pack_zstr("SHRT", short_name))
            elif st == "AIDT" and len(sd) >= 24:
                # Aggression = 0 (Unaggressive), Confidence = 3 (Foolhardy/Brave) o 2, Mood=0
                aidt = bytearray(sd)
                aidt[0] = 0  # Unaggressive
                aidt[1] = 2  # Confident
                aidt[2] = 0  # Helps Nobody
                subs.extend(pack_sub("AIDT", bytes(aidt)))
            elif st == "MWGT" and is_santa:
                wrote_mwgt = True
                subs.extend(pack_sub("MWGT", struct.pack("<3f", 0.0, 0.0, 0.78)))
            elif st == "PNAM" and len(sd) == 4 and is_santa:
                part_id = struct.unpack("<I", sd)[0]
                if part_id in (VANILLA_HDPT_BEARD01, VANILLA_HDPT_BEARD13):
                    # Omitir barbas cortas vanilla para que luzca SantaBeard:0 + SantaMustache:0 sin solapes
                    wrote_beard = True
                else:
                    subs.extend(pack_sub("PNAM", sd))
            elif st == "HCLF" and is_santa:
                wrote_hclf = True
                subs.extend(pack_sub("HCLF", struct.pack("<I", VANILLA_CLFM_HAIR_WHITE)))
            else:
                subs.extend(pack_sub(st, sd))

        if not wrote_snam:
            subs.extend(pack_sub("SNAM", struct.pack("<IB", faction_fid, 0)))
        if is_santa and not wrote_mwgt:
            subs.extend(pack_sub("MWGT", struct.pack("<3f", 0.0, 0.0, 0.78)))
        if is_santa and not wrote_hclf:
            subs.extend(pack_sub("HCLF", struct.pack("<I", VANILLA_CLFM_HAIR_WHITE)))
        subs.extend(pack_sub("PKID", struct.pack("<I", VANILLA_PACK_SANDBOX_CUR_LOC)))
        # Cero armas en inventario (COCT = 0)
        subs.extend(pack_sub("COCT", struct.pack("<I", 0)))

        comp = zlib.compress(bytes(subs))
        return pack_record("NPC_", fid, struct.pack("<I", len(subs)) + comp, flags=0x00040000)

    # ACBS flags: Female=0x01, Essential=0x02, Unique=0x20
    npc_recs = (
        make_npc(FID_NPC_CLARA, "NEY_NPC_ClaraBuci", DATA_ES.ITEMS_ES["clara_name"], DATA_ES.ITEMS_ES["clara_short"], tpl["npc_clara_tpl"][3], FID_VTYP_CLARA, FID_OTFT_CLARA, 0x00000023, FID_FACT_SANTA_PEACE)
        + make_npc(FID_NPC_SANTA, "NEY_NPC_Santa", DATA_ES.ITEMS_ES["santa_name"], DATA_ES.ITEMS_ES["santa_short"], tpl["npc_santa_tpl"][3], FID_VTYP_SANTA, FID_OTFT_SANTA, 0x00000022, FID_FACT_SANTA_PEACE, is_santa=True)
        + make_npc(FID_NPC_TOMAS, "NEY_NPC_Tomas", DATA_ES.ITEMS_ES["tomas_name"], DATA_ES.ITEMS_ES["tomas_short"], tpl["npc_tomas_tpl"][3], FID_VTYP_TOMAS, FID_OTFT_TOMAS, 0x00000022, FID_FACT_SANTA_PEACE, race_fid=VANILLA_RACE_GHOUL)
        + make_npc(FID_NPC_MATEO, "NEY_NPC_Mateo", DATA_ES.ITEMS_ES["mateo_name"], DATA_ES.ITEMS_ES["mateo_short"], tpl["npc_mateo_tpl"][3], FID_VTYP_MATEO, FID_OTFT_MATEO, 0x00000022, FID_FACT_SANTA_PEACE)
        + make_npc(FID_NPC_CALEB, "NEY_NPC_Caleb", DATA_ES.ITEMS_ES["caleb_name"], DATA_ES.ITEMS_ES["caleb_short"], tpl["npc_caleb_tpl"][3], FID_VTYP_CALEB, FID_OTFT_CALEB, 0x00000022, FID_FACT_TRUCE_RAIDER)
        + make_npc(FID_NPC_MARTA, "NEY_NPC_Marta", DATA_ES.ITEMS_ES["marta_name"], DATA_ES.ITEMS_ES["marta_short"], tpl["npc_marta_tpl"][3], FID_VTYP_MARTA, FID_OTFT_MARTA, 0x00000023, FID_FACT_TRUCE_CARAVAN)
        + make_npc(FID_NPC_CHICO_FIEBRE, "NEY_NPC_ChicoFiebre", ex["npc_chico_full"], ex["npc_chico_shrt"], tpl["npc_chico_tpl"][3], None, FID_OTFT_CHICO_FIEBRE, 0x00000022, FID_FACT_TRUCE_RAIDER)
        + make_npc(FID_NPC_SAQUEADOR_TREGUA, "NEY_NPC_SaqueadorTregua", ex["npc_raider1_full"], ex["npc_raider1_shrt"], tpl["npc_raider1_tpl"][3], None, FID_OTFT_RAIDER1, 0x00000002, FID_FACT_TRUCE_RAIDER)
        + make_npc(FID_NPC_SAQUEADOR_TREGUA_2, "NEY_NPC_SaqueadorTregua2", ex["npc_raider2_full"], ex["npc_raider2_shrt"], tpl["npc_raider2_tpl"][3], None, FID_OTFT_RAIDER2, 0x00000003, FID_FACT_TRUCE_RAIDER)
        + make_npc(FID_NPC_GUARDIA_CARAVANA, "NEY_NPC_GuardiaCaravana", ex["npc_guard1_full"], ex["npc_guard1_shrt"], tpl["npc_guard1_tpl"][3], None, FID_OTFT_GUARD1, 0x00000002, FID_FACT_TRUCE_CARAVAN)
        + make_npc(FID_NPC_GUARDIA_CARAVANA_2, "NEY_NPC_GuardiaCaravana2", ex["npc_guard2_full"], ex["npc_guard2_shrt"], tpl["npc_guard2_tpl"][3], None, FID_OTFT_GUARD2, 0x00000003, FID_FACT_TRUCE_CARAVAN)
    )
    grup_npc = pack_grup_top(b"NPC_", npc_recs)

    # 8. ACTI + CONT + COBJ (Activadores interactivos, nevera, farol de asentamiento)
    def make_acti(
        fid: int,
        edid: str,
        full_name: str,
        raw_tpl: bytes,
        vmad: bytes | None = None,
        model_override: str | None = None,
        extra_prps_happy: bool = False,
        rnam_text: str | None = None,
    ) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        if vmad is not None:
            subs.extend(pack_sub("VMAD", vmad))
        wrote_full = False
        for st, sd in iter_subrecords(raw_tpl):
            if st in ("EDID", "VMAD", "RADR", "PTRN", "ONAM", "ATTX", "RNAM", "DEST", "DSTD", "DMDL", "DMDT", "DSTF"):
                continue
            elif st == "FULL":
                wrote_full = True
                subs.extend(pack_zstr("FULL", full_name))
            elif st == "MODL" and model_override is not None:
                subs.extend(pack_zstr("MODL", model_override))
            elif st == "MODT" and model_override is not None:
                continue
            else:
                subs.extend(pack_sub(st, sd))
        if not wrote_full:
            subs.extend(pack_zstr("FULL", full_name))
        if rnam_text:
            subs.extend(pack_zstr("RNAM", rnam_text))
        if extra_prps_happy:
            subs.extend(pack_sub("KSIZ", struct.pack("<I", 1)))
            subs.extend(pack_sub("KWDA", struct.pack("<I", VANILLA_KWDA_WORKSHOP_LIGHT)))
            subs.extend(pack_sub("PRPS", struct.pack("<If", VANILLA_AVIF_HAPPINESS, 5.0)))
        return pack_record("ACTI", fid, bytes(subs))

    radio_vmad = build_simple_vmad(
        "NEY_ClaraRadioScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("ValvulaItem", FID_MISC_VALVULA),
            ("MsgNeedValve", FID_MSG_RADIO_NEED_VALVE),
            ("MsgRepaired", FID_MSG_RADIO_REPAIRED),
            ("MsgEmitted", FID_MSG_RADIO_EMITTED),
            ("SoundNanaRef", FID_SNDR_HOLOCINTA_MADRE),
        ],
    )
    tree_vmad = build_simple_vmad(
        "NEY_ClaraTreeScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("BombillaItem", FID_MISC_BOMBILLA),
            ("MsgNeedBulb", FID_MSG_TREE_NEED_BULB),
            ("MsgTreeLit", FID_MSG_TREE_LIT),
        ],
    )
    lista_vmad = build_simple_vmad(
        "NEY_LibroListaScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("MsgListaBefore", FID_MSG_LISTA_BEFORE),
            ("MsgListaAfter", FID_MSG_LISTA_AFTER),
        ],
    )
    pump_vmad = build_simple_vmad(
        "NEY_TomasPumpScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("MsgPumpRepaired", FID_MSG_PUMP_REPAIRED),
        ],
    )
    farol_dc_vmad = build_simple_vmad("NEY_FarolDCScript", [("MainQuest", FID_QUST_MAIN)])
    mecanismo_acti_vmad = build_simple_vmad(
        "NEY_MecanismoActiScript",
        [("MainQuest", FID_QUST_MAIN), ("MecanismoItem", FID_MISC_MECANISMO)],
    )
    cajamusica_vmad = build_simple_vmad(
        "NEY_CajaMusicaScript",
        [("MainQuest", FID_QUST_MAIN), ("SoundCajaMusica", FID_SNDR_CAJA_MUSICA)],
    )

    acti_recs = (
        make_acti(FID_ACTI_CAJA_MUSICA_TALLER, "NEY_ACTI_CajaMusicaTaller", DATA_ES.ITEMS_ES["caja_musica_name"], tpl["acti_lunchbox_tpl"][3], vmad=cajamusica_vmad, rnam_text=ex["rnam_music_box"])
        + make_acti(FID_ACTI_MECANISMO_CUERDA, "NEY_ACTI_MecanismoCuerda", DATA_ES.ITEMS_ES["mecanismo_name"], tpl["acti_alarmclock_tpl"][3], vmad=mecanismo_acti_vmad, rnam_text=ex["rnam_take"])
        + make_acti(FID_ACTI_CLARA_RADIO, "NEY_ACTI_ClaraRadio", DATA_ES.ITEMS_ES["radio_clara_name"], tpl["acti_radio_tpl"][3], vmad=radio_vmad)
        + make_acti(FID_ACTI_CLARA_TREE, "NEY_ACTI_ClaraTreeLight", DATA_ES.ITEMS_ES["tree_clara_name"], tpl["acti_generic_tpl"][3], vmad=tree_vmad, model_override=r"Interiors\Vault\SetDressing\VltXmasTree01.nif")
        + make_acti(FID_ACTI_LIBRO_LISTA, "NEY_ACTI_LibroLista", DATA_ES.ITEMS_ES["libro_lista_name"], tpl["acti_book_tpl"][3], vmad=lista_vmad)
        + make_acti(FID_ACTI_BOMBA_TOMAS, "NEY_ACTI_BombaTomas", DATA_ES.ITEMS_ES["bomba_tomas_name"], tpl["acti_generic_tpl"][3], vmad=pump_vmad, model_override=r"SetDressing\WaterPump\WaterPump01.nif")
        + make_acti(FID_ACTI_FAROL_DC, "NEY_ACTI_FarolNavidadDC", DATA_ES.ITEMS_ES["farol_dc_name"], tpl["acti_lamp_tpl"][3], vmad=farol_dc_vmad, model_override=r"NEY\DCChristmasLanternStatic.nif", rnam_text=ex["rnam_dc_lights"])
        + make_acti(FID_ACTI_FAROL_ESPERANZA, "NEY_ACTI_FarolEsperanza", DATA_ES.ITEMS_ES["farol_esperanza_name"], tpl["acti_lamp_tpl"][3], extra_prps_happy=True)
    )
    grup_acti = pack_grup_top(b"ACTI", acti_recs)

    # CONT: Nevera del camino (0x0100084D) con 2 Agua Purificada + Nota cartel
    _, _, _, cooler_raw = tpl["cont_cooler_tpl"]
    cooler_vmad = build_simple_vmad(
        "NEY_TomasCoolerScript",
        [
            ("MainQuest", FID_QUST_MAIN),
            ("RegaloTomasItem", FID_MISC_REGALO_TOMAS),
            ("MsgGiftDelivered", FID_MSG_GIFT_DELIVERED),
            ("MsgCoolerDeposit", FID_MSG_COOLER_DEPOSIT),
        ],
    )
    cooler_subs = bytearray()
    cooler_subs.extend(pack_zstr("EDID", "NEY_CONT_NeveraCamino"))
    cooler_subs.extend(pack_sub("VMAD", cooler_vmad))
    for st, sd in iter_subrecords(cooler_raw):
        if st in ("EDID", "VMAD", "PTRN", "COCT", "CNTO", "ONAM"):
            continue
        elif st == "FULL":
            cooler_subs.extend(pack_zstr("FULL", DATA_ES.ITEMS_ES["nevera_camino_name"]))
        else:
            cooler_subs.extend(pack_sub(st, sd))
    cooler_subs.extend(pack_sub("COCT", struct.pack("<I", 2)))
    cooler_subs.extend(pack_sub("CNTO", struct.pack("<II", VANILLA_ALCH_WATER_PURIFIED, 2)))
    cooler_subs.extend(pack_sub("CNTO", struct.pack("<II", FID_NOTE_CARTEL_AGUA, 1)))
    grup_cont = pack_grup_top(b"CONT", pack_record("CONT", FID_CONT_NEVERA_TOMAS, bytes(cooler_subs)))

    # COBJ: Receta Workshop Farol de la Esperanza (0x0100084F)
    _, _, _, cobj_raw = tpl["cobj_tpl"]
    cobj_subs = bytearray()
    cobj_subs.extend(pack_zstr("EDID", "NEY_COBJ_FarolEsperanza"))
    for st, sd in iter_subrecords(cobj_raw):
        if st in ("EDID", "CTDA"):
            continue
        elif st == "DESC":
            cobj_subs.extend(pack_zstr("DESC", DATA_ES.ITEMS_ES["farol_esperanza_desc"]))
        elif st == "CNAM":
            cobj_subs.extend(pack_sub("CNAM", struct.pack("<I", FID_ACTI_FAROL_ESPERANZA)))
        elif st == "BNAM":
            cobj_subs.extend(pack_sub("BNAM", struct.pack("<I", VANILLA_WORKSHOP_MENU_BNAM)))
        elif st == "FNAM":
            cobj_subs.extend(pack_sub("FNAM", struct.pack("<I", VANILLA_KYWD_WORKSHOP_FILTER_LIGHTS)))
        else:
            cobj_subs.extend(pack_sub(st, sd))
    cobj_subs.extend(pack_sub("CTDA", make_ctda_getstage(0x60, 260.0, FID_QUST_MAIN)))
    grup_cobj = pack_grup_top(b"COBJ", pack_record("COBJ", FID_COBJ_FAROL_ESPERANZA, bytes(cobj_subs)))

    # 9. MESG
    def make_mesg(fid: int, edid: str, title: str, body: str, is_box: bool = False, buttons: list[str] | None = None) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        subs.extend(pack_zstr("DESC", body))
        subs.extend(pack_zstr("FULL", title))
        subs.extend(pack_sub("INAM", struct.pack("<I", 0)))
        if buttons:
            subs.extend(pack_sub("DNAM", struct.pack("<I", 1)))
            for btxt in buttons:
                subs.extend(pack_zstr("ITXT", btxt))
        elif is_box:
            subs.extend(pack_sub("DNAM", struct.pack("<I", 1)))
            subs.extend(pack_zstr("ITXT", ex["btn_ok"]))
        else:
            subs.extend(pack_sub("DNAM", struct.pack("<I", 0)))
            subs.extend(pack_sub("TNAM", struct.pack("<I", 3)))
        return pack_record("MESG", fid, bytes(subs))

    def make_radio_display_mesg(fid: int, edid: str, station_name: str) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        subs.extend(pack_zstr("DESC", ""))
        subs.extend(pack_zstr("FULL", station_name))
        subs.extend(pack_sub("INAM", struct.pack("<I", 0)))
        subs.extend(pack_sub("DNAM", struct.pack("<I", 1)))
        return pack_record("MESG", fid, bytes(subs))

    mesg_defs = [
        (FID_MSG_SIG_CLARA_TOO_FAR, "NEY_Msg_SigClaraTooFar", *DATA_ES.MESSAGES_ES["sig_clara_too_far"], False),
        (FID_MSG_SIG_CLARA_FAR, "NEY_Msg_SigClaraFar", *DATA_ES.MESSAGES_ES["sig_clara_far"], False),
        (FID_MSG_SIG_CLARA_NEAR, "NEY_Msg_SigClaraNear", *DATA_ES.MESSAGES_ES["sig_clara_near"], False),
        (FID_MSG_SIG_SANTA_FAR, "NEY_Msg_SigSantaFar", *DATA_ES.MESSAGES_ES["sig_santa_far"], False),
        (FID_MSG_SIG_SANTA_NEAR, "NEY_Msg_SigSantaNear", *DATA_ES.MESSAGES_ES["sig_santa_near"], False),
        (FID_MSG_RADIO_CLARA_FOUND, "NEY_Msg_RadioClaraFound", *DATA_ES.MESSAGES_ES["radio_clara_found"], True),
        (FID_MSG_CLARA_AREA_MARKED, "NEY_Msg_ClaraAreaMarked", *DATA_ES.MESSAGES_ES["clara_area_marked"], False),
        (FID_MSG_RADIO_SANTA_FOUND, "NEY_Msg_RadioSantaFound", *DATA_ES.MESSAGES_ES["radio_santa_found"], True),
        (FID_MSG_RADIO_NEED_VALVE, "NEY_Msg_RadioNeedValve", *DATA_ES.MESSAGES_ES["radio_need_valve"], True),
        (FID_MSG_RADIO_REPAIRED, "NEY_Msg_RadioRepaired", *DATA_ES.MESSAGES_ES["radio_repaired"], True),
        (FID_MSG_RADIO_EMITTED, "NEY_Msg_RadioEmitted", *DATA_ES.MESSAGES_ES["radio_emitted"], True),
        (FID_MSG_TREE_NEED_BULB, "NEY_Msg_TreeNeedBulb", *DATA_ES.MESSAGES_ES["tree_need_bulb"], True),
        (FID_MSG_TREE_LIT, "NEY_Msg_TreeLit", *DATA_ES.MESSAGES_ES["tree_lit"], True),
        (FID_MSG_LISTA_BEFORE, "NEY_Msg_ListaBefore", *DATA_ES.MESSAGES_ES["lista_before"], True),
        (FID_MSG_LISTA_AFTER, "NEY_Msg_ListaAfter", *DATA_ES.MESSAGES_ES["lista_after"], True),
        (FID_MSG_PUMP_REPAIRED, "NEY_Msg_PumpRepaired", *DATA_ES.MESSAGES_ES["pump_repaired"], True),
        (FID_MSG_GIFT_DELIVERED, "NEY_Msg_GiftDelivered", *DATA_ES.MESSAGES_ES["gift_delivered"], True),
        (FID_MSG_BELL_CALM, "NEY_Msg_BellCalm", *DATA_ES.MESSAGES_ES["bell_calm"], False),
        (FID_MSG_BELL_COOLDOWN, "NEY_Msg_BellCooldown", *DATA_ES.MESSAGES_ES["bell_cooldown"], False),
        (FID_MSG_DC_LIGHTS_ON, "NEY_Msg_DCLightsOn", *DATA_ES.MESSAGES_ES["dc_lights_on"], False),
        (FID_MSG_DC_LIGHTS_OFF, "NEY_Msg_DCLightsOff", *DATA_ES.MESSAGES_ES["dc_lights_off"], False),
        (FID_MSG_REWARD_UNLOCKED, "NEY_Msg_RewardUnlocked", *DATA_ES.MESSAGES_ES["reward_unlocked"], True),
    ]
    radio_disp_recs = (
        make_radio_display_mesg(FID_MSG_RADIO_CLARA_NAME, "NEY_RadioDisplayClara", DATA_ES.ITEMS_ES["radio_clara_title"])
        + make_radio_display_mesg(FID_MSG_RADIO_SANTA_NAME, "NEY_RadioDisplaySanta", DATA_ES.ITEMS_ES["radio_santa_title"])
        + make_mesg(
            FID_MSG_COOLER_DEPOSIT,
            "NEY_Msg_CoolerDeposit",
            ex["cooler_msg_title"],
            ex["cooler_msg_body"],
            buttons=ex["cooler_msg_buttons"],
        )
    )
    grup_mesg = pack_grup_top(b"MESG", b"".join(make_mesg(*m) for m in mesg_defs) + radio_disp_recs)

    # 10. QUST (0x01000860) + GREE + 6 SCEN
    def make_trda_block(resp_idx: int, sub_txt: str) -> bytes:
        trda_bytes = bytearray.fromhex("ffffffff0100000000010000ffffffffffffffff")
        trda_bytes[4] = resp_idx
        return (
            pack_sub("TRDA", bytes(trda_bytes))
            + pack_zstr("NAM1", sub_txt)
            + pack_sub("NAM2", b"\x00")
            + pack_sub("NAM3", b"\x00")
            + pack_sub("NAM4", b"\x00")
            + pack_sub("NAM9", bytes.fromhex("40b4b8279d68d801"))
        )

    q_props = [
        ("RadioClaraBeacon", FID_REF_RADIO_BEACON_CLARA),
        ("RadioSantaBeacon", FID_REF_RADIO_BEACON_SANTA),
        ("ClaraRadioRef", FID_REF_F0_CLARA_RADIO),
        ("ClaraTreeRef", FID_REF_F0_CLARA_TREE),
        ("TomasPumpRef", FID_REF_F2C1_PUMP_V2),
        ("TomasCoolerRef", FID_REF_F2C1_COOLER_V2),
        ("MecanismoMateoRef", FID_REF_F2C2_MECANISMO_V3),
        ("F0LitEnableMarker", FID_REF_F0_LIT_MARKER),
        ("F1CampEnableMarker", FID_REF_F1_CAMP_MARKER),
        ("F2C3TruceEnableMarker", FID_REF_F2C3_TRUCE_MARKER),
        ("F3DCFinaleEnableMarker", FID_REF_F3_DC_FINALE_MARKER),
        ("DmndChristmasEnableMarker", VANILLA_REFR_DMND_XMAS_MARKER),
        ("FarolNavidadDCRef", FID_REF_F3_FAROL_DC),
        ("CartaCalebRef", FID_REF_F3_CARTA_CALEB),
        ("DespedidaArbolRef", FID_REF_F3_DESPEDIDA_ARBOL),
        ("SantaClearMarker", FID_REF_SANTA_CLEAR_MARKER),
        ("SantaTruceMarker", FID_REF_SANTA_TRUCE_MARKER),
        ("SantaDCMarker", FID_REF_SANTA_DC_MARKER),
        ("ClaraCampMarker", FID_REF_CLARA_CAMP_MARKER),
        ("ClaraDCMarker", FID_REF_CLARA_DC_MARKER),
        ("TomasDCMarker", FID_REF_TOMAS_DC_MARKER),
        ("MateoDCMarker", FID_REF_MATEO_DC_MARKER),
        ("ClaraRef", FID_REF_CLARA),
        ("SantaRef", FID_REF_SANTA),
        ("TomasRef", FID_REF_TOMAS),
        ("MateoRef", FID_REF_MATEO),
        ("CalebRef", FID_REF_CALEB),
        ("MartaRef", FID_REF_MARTA),
        ("TruceRaiderFaction", FID_FACT_TRUCE_RAIDER),
        ("TruceCaravanFaction", FID_FACT_TRUCE_CARAVAN),
        ("SantaSuitArmor", FID_ARMO_ABRIGO_SANTA),
        ("SantaHatArmor", FID_ARMO_GORRO_SANTA),
        ("GlobClaraRadioRepaired", DATA_ES.FID_GLOB_CLARA_RADIO_REPAIRED),
        ("GlobClaraTreeLit", DATA_ES.FID_GLOB_CLARA_TREE_LIT),
        ("GlobClaraReplyHeard", DATA_ES.FID_GLOB_CLARA_REPLY_HEARD),
        ("GlobChispa1State", DATA_ES.FID_GLOB_CHISPA1_STATE),
        ("GlobChispa2State", DATA_ES.FID_GLOB_CHISPA2_STATE),
        ("GlobChispasDone", DATA_ES.FID_GLOB_CHISPAS_DONE),
        ("GlobCalebHeard", DATA_ES.FID_GLOB_CALEB_HEARD),
        ("GlobMartaHeard", DATA_ES.FID_GLOB_MARTA_HEARD),
        ("GlobProvisionsGiven", DATA_ES.FID_GLOB_PROVISIONS_GIVEN),
        ("GlobDCChristmasActive", FID_GLOB_DC_CHRISTMAS_ACTIVE),
        ("ValvulaItem", FID_MISC_VALVULA),
        ("BombillaItem", FID_MISC_BOMBILLA),
        ("RegaloTomasItem", FID_MISC_REGALO_TOMAS),
        ("MecanismoCuerdaItem", FID_MISC_MECANISMO),
        ("CajaMusicaClaraItem", FID_MISC_CAJA_MUSICA),
        ("ProvisionesSantaItem", FID_MISC_PROVISIONES),
        ("FarolEsperanzaItem", FID_MISC_FAROL_ESPERANZA),
        ("AnotacionesSantaNote", FID_NOTE_ANOTACIONES_SANTA),
        ("DespedidaSantaNote", FID_NOTE_DESPEDIDA_SANTA),
        ("CampanaTreguaItem", FID_ITEM_CAMPANA_TREGUA),
        ("MsgSigClaraTooFar", FID_MSG_SIG_CLARA_TOO_FAR),
        ("MsgSigClaraFar", FID_MSG_SIG_CLARA_FAR),
        ("MsgSigClaraNear", FID_MSG_SIG_CLARA_NEAR),
        ("MsgSigSantaFar", FID_MSG_SIG_SANTA_FAR),
        ("MsgSigSantaNear", FID_MSG_SIG_SANTA_NEAR),
        ("MsgRadioClaraFound", FID_MSG_RADIO_CLARA_FOUND),
        ("MsgClaraAreaMarked", FID_MSG_CLARA_AREA_MARKED),
        ("MsgRadioSantaFound", FID_MSG_RADIO_SANTA_FOUND),
        ("ZonaSenalMapMarker", FID_REF_F0_MAP_MARKER),
        ("ZonaSenalTargetRef", FID_REF_F0_TRAVEL_HEADING),
        ("ClaroInviernoMapMarker", FID_REF_F1_MAP_MARKER),
        ("ValvulaRef", FID_REF_F0_VALVULA),
        ("BombillaRef", FID_REF_F0_BOMBILLA),
        ("MsgDCLightsOn", FID_MSG_DC_LIGHTS_ON),
        ("MsgDCLightsOff", FID_MSG_DC_LIGHTS_OFF),
        ("MsgRewardUnlocked", FID_MSG_REWARD_UNLOCKED),
        ("DiamondCityLoc", VANILLA_LOC_DIAMONDCITY),
        ("CommonwealthWorld", VANILLA_WRLD_COMMONWEALTH),
        ("RadioClaraQuest", FID_QUST_RADIO_CLARA),
        ("RadioSantaQuest", FID_QUST_RADIO_SANTA),
        ("RadioClaraScene", FID_SCEN_RADIO_CLARA),
        ("RadioSantaScene", FID_SCEN_RADIO_SANTA),
        ("SoundMilagroDC", FID_SNDR_MILAGRO_DC),
        ("SoundRadioClaraVoice", FID_SNDR_RADIO_CLARA),
        ("SoundCajaMusica", FID_SNDR_CAJA_MUSICA),
        ("SoundDCNochePaz", FID_SNDR_DC_NOCHE_PAZ),
        ("SoundPingLow", VANILLA_SNDR_PING_LOW),
        ("SoundPingMid", VANILLA_SNDR_PING_MID),
        ("SoundPingHigh", VANILLA_SNDR_PING_HIGH),
    ]
    q_subs = bytearray()
    q_subs.extend(pack_zstr("EDID", DATA_ES.QUEST_EDID))
    q_subs.extend(pack_sub("VMAD", build_simple_vmad("NEY_MainQuestScript", q_props)))
    q_subs.extend(pack_zstr("FULL", DATA_ES.QUEST_FULL))
    q_subs.extend(pack_sub("DNAM", bytes.fromhex("110146000000000007000000")))
    q_subs.extend(pack_sub("XNAM", bytes.fromhex("588d1700")))
    q_subs.extend(pack_sub("NEXT", b""))

    for stg_id, qsdt_fl, cnam_txt in DATA_ES.QUEST_STAGES_ES:
        q_subs.extend(pack_sub("INDX", struct.pack("<HBB", stg_id, 0x02 if stg_id == 0 else 0, 0)))
        q_subs.extend(pack_sub("QSDT", struct.pack("<B", qsdt_fl)))
        q_subs.extend(pack_zstr("CNAM", cnam_txt))

    for obj_id, obj_txt, obj_alias in DATA_ES.QUEST_OBJECTIVES_ES:
        q_subs.extend(pack_sub("QOBJ", struct.pack("<H", obj_id)))
        q_subs.extend(pack_sub("FNAM", struct.pack("<I", 0)))
        q_subs.extend(pack_zstr("NNAM", obj_txt))
        if obj_alias is not None:
            q_subs.extend(pack_sub("QSTA", struct.pack("<III", obj_alias, 0, 0)))

    aliases_list = [
        (DATA_ES.ALIAS_CLARA, "ClaraAlias", FID_REF_CLARA),
        (DATA_ES.ALIAS_SANTA, "SantaAlias", FID_REF_SANTA),
        (DATA_ES.ALIAS_TOMAS, "TomasAlias", FID_REF_TOMAS),
        (DATA_ES.ALIAS_MATEO, "MateoAlias", FID_REF_MATEO),
        (DATA_ES.ALIAS_CALEB, "CalebAlias", FID_REF_CALEB),
        (DATA_ES.ALIAS_MARTA, "MartaAlias", FID_REF_MARTA),
        (DATA_ES.ALIAS_RADIO_CLARA, "ClaraRadioAlias", FID_REF_F0_CLARA_RADIO),
        (DATA_ES.ALIAS_TREE_CLARA, "ClaraTreeAlias", FID_REF_F0_CLARA_TREE),
        (DATA_ES.ALIAS_BOMB_TOMAS, "TomasPumpAlias", FID_REF_F2C1_PUMP_V2),
        (DATA_ES.ALIAS_COOLER_TOMAS, "TomasCoolerAlias", FID_REF_F2C1_COOLER_V2),
        (DATA_ES.ALIAS_FAROL_DC, "FarolDCAlias", FID_REF_F3_FAROL_DC),
        (DATA_ES.ALIAS_RADIO_BEACON_CLARA, "RadioBeaconClaraAlias", FID_REF_RADIO_BEACON_CLARA),
        (DATA_ES.ALIAS_RADIO_BEACON_SANTA, "RadioBeaconSantaAlias", FID_REF_RADIO_BEACON_SANTA),
        (DATA_ES.ALIAS_ZONA_SENAL_CLARA, "ZonaSenalClaraAlias", FID_REF_F0_TRAVEL_HEADING),
        (DATA_ES.ALIAS_VALVULA_CLARA, "ValvulaClaraAlias", FID_REF_F0_VALVULA),
        (DATA_ES.ALIAS_BOMBILLA_CLARA, "BombillaClaraAlias", FID_REF_F0_BOMBILLA),
        (DATA_ES.ALIAS_MECANISMO_MATEO, "MecanismoMateoAlias", FID_REF_F2C2_MECANISMO_V3),
    ]
    q_subs.extend(pack_sub("ANAM", struct.pack("<I", len(aliases_list))))
    for al_idx, al_name, al_refr in aliases_list:
        q_subs.extend(pack_sub("ALST", struct.pack("<I", al_idx)))
        q_subs.extend(pack_zstr("ALID", al_name))
        q_subs.extend(pack_sub("FNAM", struct.pack("<I", 0x0000000A)))
        q_subs.extend(pack_sub("ALFR", struct.pack("<I", al_refr)))
        q_subs.extend(pack_sub("VTCK", struct.pack("<I", 0)))
        q_subs.extend(pack_sub("ALED", b""))

    q_rec = pack_record("QUST", FID_QUST_MAIN, bytes(q_subs))

    # GREE DIAL + INFOs
    g_dial_subs = (
        pack_zstr("EDID", "NEY_MainQuest_Greetings")
        + pack_zstr("FULL", "Greetings")
        + pack_sub("PNAM", struct.pack("<f", 75.0))
        + pack_sub("QNAM", struct.pack("<I", FID_QUST_MAIN))
        + pack_sub("DATA", bytes.fromhex("01077600"))
        + pack_sub("SNAM", b"GREE")
        + pack_sub("TIFC", struct.pack("<I", len(DATA_ES.GREETING_INFOS)))
    )
    g_dial_rec = pack_record("DIAL", FID_DIAL_GREE, g_dial_subs)

    g_info_recs = bytearray()
    for gdef in DATA_ES.GREETING_INFOS:
        isubs = bytearray()
        isubs.extend(pack_sub("ENAM", struct.pack("<I", 0)))
        isubs.extend(pack_sub("PNAM", struct.pack("<I", gdef["prev_fid"])))
        for r_idx, (sub_txt, _tts_txt) in enumerate(gdef["responses"], 1):
            isubs.extend(make_trda_block(r_idx, sub_txt))
        for cond in gdef["conds"]:
            isubs.extend(pack_sub("CTDA", pack_cond_ctda(cond)))
        isubs.extend(pack_sub("CTDA", make_ctda_getisid(gdef["npc_base_fid"])))
        isubs.extend(pack_sub("ANAM", struct.pack("<I", gdef["npc_base_fid"])))
        if gdef["tsce_fid"] is not None:
            isubs.extend(pack_sub("TSCE", struct.pack("<I", gdef["tsce_fid"])))
        if gdef["intv_phase"] is not None and gdef["intv_phase"] > 0:
            isubs.extend(pack_sub("INTV", struct.pack("<I", gdef["intv_phase"])))
        if gdef["tiqs_stage"] is not None:
            isubs.extend(pack_sub("TIQS", struct.pack("<HH", 0xFFFF, gdef["tiqs_stage"])))
        isubs.extend(pack_zstr("NAM0", gdef["nam0_phase"]))
        isubs.extend(pack_sub("INAM", struct.pack("<I", 1)))
        g_info_recs.extend(pack_record("INFO", gdef["info_fid"], bytes(isubs)))

    g_dial_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(g_info_recs), FID_DIAL_GREE, 7, 0, 0) + bytes(g_info_recs)

    def make_scene_dial_and_grup(dial_fid: int, info_rec_bytes: bytes, tifc: int = 1) -> bytes:
        d_subs = (
            pack_sub("PNAM", struct.pack("<f", 50.0))
            + pack_sub("QNAM", struct.pack("<I", FID_QUST_MAIN))
            + pack_sub("DATA", bytes.fromhex("00020e00"))
            + pack_sub("SNAM", b"SCEN")
            + pack_sub("TIFC", struct.pack("<I", tifc))
        )
        d_rec = pack_record("DIAL", dial_fid, d_subs, fver=48)
        d_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(info_rec_bytes), dial_fid, 7, 0, 0) + info_rec_bytes
        return d_rec + d_grup

    s_dials_bytes = bytearray()
    s_recs_bytes = bytearray()
    for sdef in DATA_ES.SCENE_DEFINITIONS:
        scen_fid = sdef["scen_fid"]
        actor_idx = sdef["actor_idx"]
        scen_subs = bytearray()
        scen_subs.extend(pack_zstr("EDID", sdef["edid"]))
        scen_subs.extend(pack_sub("FNAM", bytes.fromhex("24100000")))

        for ph_name in sdef["phases"]:
            scen_subs.extend(pack_sub("HNAM", b""))
            scen_subs.extend(pack_zstr("NAM0", ph_name))
            scen_subs.extend(pack_sub("NEXT", b""))
            scen_subs.extend(pack_sub("NEXT", b""))
            scen_subs.extend(pack_sub("WNAM", struct.pack("<I", 450)))
            scen_subs.extend(pack_sub("HNAM", b""))

        scen_subs.extend(pack_sub("ALID", struct.pack("<I", actor_idx)))
        scen_subs.extend(pack_sub("LNAM", struct.pack("<I", 0x00000004)))
        scen_subs.extend(pack_sub("DNAM", struct.pack("<I", 0x0000000A)))

        max_act_idx = 1
        for act in sdef["actions"]:
            a_idx = act["action_idx"]
            max_act_idx = max(max_act_idx, a_idx)
            ph_idx = act["phase_idx"]
            opts = act["options"]

            scen_subs.extend(pack_sub("ANAM", struct.pack("<H", 3)))
            scen_subs.extend(pack_sub("NAM0", b"\x00"))
            scen_subs.extend(pack_sub("ALID", struct.pack("<I", actor_idx)))
            scen_subs.extend(pack_sub("INAM", struct.pack("<I", a_idx)))
            scen_subs.extend(pack_sub("FNAM", bytes.fromhex("00802200")))
            scen_subs.extend(pack_sub("SNAM", struct.pack("<I", ph_idx)))
            scen_subs.extend(pack_sub("ENAM", struct.pack("<I", ph_idx)))
            scen_subs.extend(pack_sub("PTOP", struct.pack("<I", opts[0]["p_dial"])))
            scen_subs.extend(pack_sub("NTOP", struct.pack("<I", opts[1]["p_dial"])))
            scen_subs.extend(pack_sub("NETO", struct.pack("<I", opts[2]["p_dial"])))
            scen_subs.extend(pack_sub("QTOP", struct.pack("<I", opts[3]["p_dial"])))
            scen_subs.extend(pack_sub("NPOT", struct.pack("<I", opts[0]["n_dial"])))
            scen_subs.extend(pack_sub("NNGT", struct.pack("<I", opts[1]["n_dial"])))
            scen_subs.extend(pack_sub("NNUT", struct.pack("<I", opts[2]["n_dial"])))
            scen_subs.extend(pack_sub("NQUT", struct.pack("<I", opts[3]["n_dial"])))
            scen_subs.extend(pack_sub("DTGT", struct.pack("<I", actor_idx)))
            scen_subs.extend(pack_sub("ANAM", b""))

            for slot in opts:
                variants = slot["variants"]
                p_recs = bytearray()
                n_recs = bytearray()
                prev_p = 0
                prev_n = 0
                for var in variants:
                    p_isubs = bytearray()
                    p_isubs.extend(pack_sub("ENAM", struct.pack("<I", 0)))
                    p_isubs.extend(pack_sub("PNAM", struct.pack("<I", prev_p)))
                    p_isubs.extend(make_trda_block(1, var["p_sub"]))
                    for cond in var.get("conds", []):
                        p_isubs.extend(pack_sub("CTDA", pack_cond_ctda(cond)))
                    p_isubs.extend(pack_zstr("RNAM", var["rnam"]))
                    p_isubs.extend(pack_sub("NAM0", b"\x00"))
                    p_isubs.extend(pack_sub("INAM", struct.pack("<I", 1)))
                    p_recs.extend(pack_record("INFO", var["p_info"], bytes(p_isubs)))
                    prev_p = var["p_info"]

                    n_isubs = bytearray()
                    n_isubs.extend(pack_sub("ENAM", struct.pack("<I", 0)))
                    n_isubs.extend(pack_sub("PNAM", struct.pack("<I", prev_n)))
                    for r_idx, (sub_txt, _tts_txt) in enumerate(var["n_responses"], 1):
                        n_isubs.extend(make_trda_block(r_idx, sub_txt))
                    for cond in var.get("conds", []):
                        n_isubs.extend(pack_sub("CTDA", pack_cond_ctda(cond)))
                    if "loop_phase" in var:
                        l_idx, l_name = var["loop_phase"]
                        n_isubs.extend(pack_sub("TSCE", struct.pack("<I", scen_fid)))
                        if l_idx > 0:
                            n_isubs.extend(pack_sub("INTV", struct.pack("<I", l_idx)))
                        if "tiqs_stage" in var:
                            n_isubs.extend(pack_sub("TIQS", struct.pack("<HH", 0xFFFF, var["tiqs_stage"])))
                        n_isubs.extend(pack_zstr("NAM0", l_name))
                    else:
                        if "tiqs_stage" in var:
                            n_isubs.extend(pack_sub("TIQS", struct.pack("<HH", 0xFFFF, var["tiqs_stage"])))
                        n_isubs.extend(pack_sub("NAM0", b"\x00"))
                    n_isubs.extend(pack_sub("INAM", struct.pack("<I", 1)))
                    n_recs.extend(pack_record("INFO", var["n_info"], bytes(n_isubs)))
                    prev_n = var["n_info"]

                s_dials_bytes.extend(make_scene_dial_and_grup(slot["p_dial"], bytes(p_recs), len(variants)))
                s_dials_bytes.extend(make_scene_dial_and_grup(slot["n_dial"], bytes(n_recs), len(variants)))

        scen_subs.extend(pack_sub("PNAM", struct.pack("<I", FID_QUST_MAIN)))
        scen_subs.extend(pack_sub("INAM", struct.pack("<I", max_act_idx)))
        scen_subs.extend(pack_sub("VNAM", struct.pack("<4I", 3, 3, 3, 3)))
        scen_subs.extend(pack_sub("XNAM", struct.pack("<I", 0)))
        s_recs_bytes.extend(pack_record("SCEN", scen_fid, bytes(scen_subs), fver=119, v2=9))

    q_children = g_dial_rec + g_dial_grup + bytes(s_dials_bytes) + bytes(s_recs_bytes)
    q_children_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(q_children), FID_QUST_MAIN, 10, 0, 0) + q_children

    # 10b. SNDR + SOUN + 2 Emisoras de Radio Pip-Boy (104.7 MHz y 106.3 MHz)
    def make_sndr(fid: int, edid: str, raw_tpl: bytes, wav_rel: str) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        wrote_anam = False
        for st, sd in iter_subrecords(raw_tpl):
            if st == "EDID":
                continue
            elif st == "ANAM":
                if not wrote_anam:
                    wrote_anam = True
                    subs.extend(pack_zstr("ANAM", wav_rel))
            else:
                subs.extend(pack_sub(st, sd))
        if not wrote_anam:
            subs.extend(pack_zstr("ANAM", wav_rel))
        return pack_record("SNDR", fid, bytes(subs))

    sndr_fx_raw = tpl["sndr_fx_tpl"][3]
    sndr_rad_raw = tpl["sndr_radio_tpl"][3]
    sndr_pipboy2d_raw = tpl["sndr_pipboy2d_tpl"][3]
    grup_sndr = pack_grup_top(
        b"SNDR",
        make_sndr(FID_SNDR_HOLOCINTA_MADRE, "NEY_SNDR_HolocintaMadre", sndr_pipboy2d_raw, r"Data\Sound\FX\NEY\NEY_Holocinta_Madre.wav")
        + make_sndr(FID_SNDR_RADIO_CLARA, "NEY_SNDR_RadioClara", sndr_pipboy2d_raw, r"Data\Sound\FX\NEY\NEY_Radio_Clara_1047.wav")
        + make_sndr(FID_SNDR_RADIO_SANTA, "NEY_SNDR_RadioSanta", sndr_rad_raw, r"Data\Sound\FX\NEY\NEY_Radio_Santa_1063.wav")
        + make_sndr(FID_SNDR_CAMPANA_TREGUA, "NEY_SNDR_CampanaTregua", sndr_fx_raw, r"Data\Sound\FX\NEY\NEY_Campana_Tregua.wav")
        + make_sndr(FID_SNDR_MILAGRO_DC, "NEY_SNDR_MilagroDC", sndr_fx_raw, r"Data\Sound\FX\NEY\NEY_Milagro_DC.wav")
        + make_sndr(FID_SNDR_RADIO_STATIC, "NEY_SNDR_RadioStatic", sndr_rad_raw, r"Data\Sound\FX\NEY\NEY_Radio_Static.wav")
        + make_sndr(FID_SNDR_CAJA_MUSICA, "NEY_SNDR_CajaMusica", sndr_pipboy2d_raw, r"Data\Sound\FX\NEY\NEY_CajaMusica_Nana.wav")
        + make_sndr(FID_SNDR_DC_NOCHE_PAZ, "NEY_SNDR_DCNochePaz", sndr_pipboy2d_raw, r"Data\Sound\FX\NEY\NEY_DiamondCity_NocheDePaz.wav"),
    )

    _, _, _, soun_raw = tpl["soun_tpl"]

    def make_soun(fid: int, edid: str, sndr_fid: int) -> bytes:
        subs = bytearray()
        subs.extend(pack_zstr("EDID", edid))
        for st, sd in iter_subrecords(soun_raw):
            if st == "EDID":
                continue
            elif st == "SDSC":
                subs.extend(pack_sub("SDSC", struct.pack("<I", sndr_fid)))
            else:
                subs.extend(pack_sub(st, sd))
        return pack_record("SOUN", fid, bytes(subs))

    grup_soun = pack_grup_top(
        b"SOUN",
        make_soun(FID_SOUN_HOLOCINTA_MADRE, "NEY_SOUN_HolocintaMadre", FID_SNDR_HOLOCINTA_MADRE)
        + make_soun(FID_SOUN_CAMPANA_TREGUA, "NEY_SOUN_CampanaTregua", FID_SNDR_CAMPANA_TREGUA)
        + make_soun(FID_SOUN_MILAGRO_DC, "NEY_SOUN_MilagroDC", FID_SNDR_MILAGRO_DC)
        + make_soun(FID_SOUN_CAJA_MUSICA, "NEY_SOUN_CajaMusica", FID_SNDR_CAJA_MUSICA)
        + make_soun(FID_SOUN_DC_NOCHE_PAZ, "NEY_SOUN_DCNochePaz", FID_SNDR_DC_NOCHE_PAZ),
    )

    def make_radio_quest(
        rqust_fid: int,
        edid: str,
        full_title: str,
        beacon_fid: int,
        display_mesg_fid: int,
        scen_fid: int,
        scen_edid: str,
        sndr_fid: int,
        start_enabled: bool,
        pause_sec: float = 3.0,
    ) -> bytes:
        dnam_hex = "11001e000000000000000000" if start_enabled else "00001e000000000000000000"
        rq_subs = (
            pack_zstr("EDID", edid)
            + pack_zstr("FULL", full_title)
            + pack_sub("DNAM", bytes.fromhex(dnam_hex))
            + pack_sub("INDX", struct.pack("<HBB", 10, 0x02, 0))
            + pack_sub("QSDT", struct.pack("<B", 0))
            + pack_sub("NEXT", b"")
            + pack_sub("ANAM", struct.pack("<I", 1))
            + pack_sub("ALST", struct.pack("<I", 0))
            + pack_zstr("ALID", "TransmitterRef")
            + pack_sub("FNAM", struct.pack("<I", 0x0000400E))
            + pack_sub("ALFR", struct.pack("<I", beacon_fid))
            + pack_sub("ALDN", struct.pack("<I", display_mesg_fid))
            + pack_sub("VTCK", struct.pack("<I", 0))
            + pack_sub("ALED", b"")
        )
        rq_rec = pack_record("QUST", rqust_fid, rq_subs)

        sc_subs = bytearray()
        sc_subs.extend(pack_zstr("EDID", scen_edid))
        sc_subs.extend(pack_sub("FNAM", bytes.fromhex("05010000")))
        for ph_name in ("RadioStart", "RadioPause", "RadioLoop"):
            sc_subs.extend(pack_sub("HNAM", b""))
            sc_subs.extend(pack_zstr("NAM0", ph_name))
            sc_subs.extend(pack_sub("NEXT", b""))
            sc_subs.extend(pack_sub("NEXT", b""))
            sc_subs.extend(pack_sub("WNAM", struct.pack("<I", 200)))
            sc_subs.extend(pack_sub("HNAM", b""))

        sc_subs.extend(pack_sub("ALID", struct.pack("<I", 0)))
        sc_subs.extend(pack_sub("LNAM", struct.pack("<I", 0)))
        sc_subs.extend(pack_sub("DNAM", struct.pack("<I", 0)))

        # Acción 1 (ANAM=6 Radio): DATA=0 + HTID=SNDR
        sc_subs.extend(
            pack_sub("ANAM", struct.pack("<H", 6))
            + pack_sub("NAM0", b"\x00")
            + pack_sub("ALID", struct.pack("<I", 0))
            + pack_sub("INAM", struct.pack("<I", 1))
            + pack_sub("SNAM", struct.pack("<I", 0))
            + pack_sub("ENAM", struct.pack("<I", 0))
            + pack_sub("DATA", struct.pack("<I", 0))
            + pack_sub("HTID", struct.pack("<I", sndr_fid))
            + pack_sub("DMAX", struct.pack("<I", 0))
            + pack_sub("ANAM", b"")
        )
        # Acción 2 (ANAM=2 Timer): pausa de 3.0 s entre bucles
        sc_subs.extend(
            pack_sub("ANAM", struct.pack("<H", 2))
            + pack_sub("NAM0", b"\x00")
            + pack_sub("ALID", struct.pack("<I", 0))
            + pack_sub("INAM", struct.pack("<I", 2))
            + pack_sub("SNAM", struct.pack("<I", 1))
            + pack_sub("ENAM", struct.pack("<I", 1))
            + pack_sub("SNAM", struct.pack("<f", pause_sec))
            + pack_sub("ANAM", b"")
        )
        # Acción 3 (ANAM=4 StartScene): reinicio en bucle hacia RadioStart
        sc_subs.extend(
            pack_sub("ANAM", struct.pack("<H", 4))
            + pack_sub("NAM0", b"\x00")
            + pack_sub("ALID", struct.pack("<I", 0))
            + pack_sub("INAM", struct.pack("<I", 3))
            + pack_sub("SNAM", struct.pack("<I", 2))
            + pack_sub("ENAM", struct.pack("<I", 2))
            + pack_sub("LCEP", struct.pack("<I", scen_fid))
            + pack_sub("INTT", struct.pack("<H", 0))
            + pack_zstr("SSPN", "RadioStart")
            + pack_sub("CITC", struct.pack("<I", 0))
            + pack_sub("ANAM", b"")
        )

        sc_subs.extend(pack_sub("PNAM", struct.pack("<I", rqust_fid)))
        sc_subs.extend(pack_sub("INAM", struct.pack("<I", 3)))
        sc_subs.extend(pack_sub("VNAM", struct.pack("<4I", 3, 3, 3, 3)))
        sc_subs.extend(pack_sub("XNAM", struct.pack("<I", 0)))

        sc_rec = pack_record("SCEN", scen_fid, bytes(sc_subs), fver=131, v2=0)
        rq_ch = sc_rec
        rq_g10 = b"GRUP" + struct.pack("<IIIII", 24 + len(rq_ch), rqust_fid, 10, 0, 0) + rq_ch
        return rq_rec + rq_g10

    r_clara_blk = make_radio_quest(
        FID_QUST_RADIO_CLARA,
        "NEY_RadioClaraQuest",
        DATA_ES.ITEMS_ES["radio_clara_title"],
        FID_REF_RADIO_BEACON_CLARA,
        FID_MSG_RADIO_CLARA_NAME,
        FID_SCEN_RADIO_CLARA,
        "NEY_RadioClaraScene",
        FID_SNDR_RADIO_STATIC,
        True,
        pause_sec=0.2,
    )
    r_santa_blk = make_radio_quest(
        FID_QUST_RADIO_SANTA,
        "NEY_RadioSantaQuest",
        DATA_ES.ITEMS_ES["radio_santa_title"],
        FID_REF_RADIO_BEACON_SANTA,
        FID_MSG_RADIO_SANTA_NAME,
        FID_SCEN_RADIO_SANTA,
        "NEY_RadioSantaScene",
        FID_SNDR_RADIO_SANTA,
        False,
    )

    # Quest dedicada de saludos navideños (HELO) para habitantes de Diamond City (Prioridad 60 > 35/25/10 vanilla)
    dc_hello_q_subs = (
        pack_zstr("EDID", "NEY_DCChristmasHelloQuest")
        + pack_zstr("FULL", ex["dc_hello_quest_full"])
        + pack_sub("DNAM", bytes.fromhex("11013c000000000000000000"))
        + pack_sub("NEXT", b"")
        + pack_sub("INDX", struct.pack("<HBB", 0, 0x02, 0))
        + pack_sub("QSDT", struct.pack("<B", 0))
        + pack_sub("ANAM", struct.pack("<I", 0))
    )
    dc_hello_q_rec = pack_record("QUST", FID_QUST_DC_CHRISTMAS_HELLO, dc_hello_q_subs)

    dc_hello_dial_subs = (
        pack_zstr("EDID", "NEY_DCChristmasHello_HELO")
        + pack_sub("PNAM", struct.pack("<f", 50.0))
        + pack_sub("QNAM", struct.pack("<I", FID_QUST_DC_CHRISTMAS_HELLO))
        + pack_sub("DATA", bytes.fromhex("00074900"))
        + pack_sub("SNAM", b"HELO")
        + pack_sub("TIFC", struct.pack("<I", len(DATA_ES.DC_CHRISTMAS_HELLOS_ES)))
    )
    dc_hello_dial_rec = pack_record("DIAL", FID_DIAL_DC_CHRISTMAS_HELLO, dc_hello_dial_subs, fver=48)

    dc_hello_infos = bytearray()
    prev_h_fid = 0
    for h_item in DATA_ES.DC_CHRISTMAS_HELLOS_ES:
        flst_sex = FID_FLST_DC_VOICES_MALE if h_item["sex"] == "M" else FID_FLST_DC_VOICES_FEMALE
        h_subs = (
            pack_sub("ENAM", struct.pack("<I", 0x00000004))
            + pack_sub("PNAM", struct.pack("<I", prev_h_fid))
            + make_trda_block(1, h_item["text"])
            + pack_sub("CTDA", make_ctda_getglobal(DATA_ES.OP_GE, 1.0, FID_GLOB_DC_CHRISTMAS_ACTIVE))
            + pack_sub("CTDA", make_ctda_getincurrentloc(VANILLA_LOC_DIAMONDCITY))
            + pack_sub("CTDA", make_ctda_getinfaction(DATA_ES.OP_EQ, 0.0, FID_FACT_SANTA_PEACE))
            + pack_sub("CTDA", make_ctda_getisvoicetype(flst_sex))
            + pack_sub("NAM0", b"\x00")
            + pack_sub("INAM", struct.pack("<I", 1))
        )
        dc_hello_infos.extend(pack_record("INFO", h_item["info_fid"], h_subs))
        prev_h_fid = h_item["info_fid"]

    dc_hello_dial_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(dc_hello_infos), FID_DIAL_DC_CHRISTMAS_HELLO, 7, 0, 0) + bytes(dc_hello_infos)
    dc_hello_children = dc_hello_dial_rec + dc_hello_dial_grup
    dc_hello_children_grup = b"GRUP" + struct.pack("<IIIII", 24 + len(dc_hello_children), FID_QUST_DC_CHRISTMAS_HELLO, 10, 0, 0) + dc_hello_children
    dc_hello_qust_block = dc_hello_q_rec + dc_hello_children_grup

    grup_qust = pack_grup_top(b"QUST", r_clara_blk + r_santa_blk + q_rec + q_children_grup + dc_hello_qust_block)

    # 11. CELL Interior (NEY_ClaraRefugeInt) + WRLD Commonwealth (0x0000003C) y DiamondCity (0x00000F94)
    def gz(x: float, y: float, dz: float = 0.0) -> float:
        return sample_land_z(lands, x, y) + dz

    # Coordenadas maestras verificadas en Fallout4.esm
    f0_x, f0_y = -30800.0, -13800.0
    f1_x, f1_y = -37888.0, -11264.0
    c1_x, c1_y = -46336.0, -10240.0
    c2_x, c2_y = -51200.0, -15872.0
    tc_x, tc_y = -34700.0, -39500.0
    cal_x, cal_y = tc_x - 420.0, tc_y
    mar_x, mar_y = tc_x + 420.0, tc_y

    # --- 11a. Celda interior NEY_ClaraRefugeInt (0x01000880) basada en DmndJohnsHouse01 ---
    c_int_fl, c_int_fver, c_int_v2, c_int_raw = tpl["cell_clara_tpl"]
    c_int_subs = bytearray()
    c_int_subs.extend(pack_zstr("EDID", "NEY_ClaraRefugeInt"))
    c_int_subs.extend(pack_zstr("FULL", ex["clara_refuge_cell_full"]))
    c_int_subs.extend(pack_sub("DATA", struct.pack("<H", 0x0021)))
    for st, sd in iter_subrecords(c_int_raw):
        if st in ("EDID", "FULL", "DATA", "PCMB", "XCRI", "XLCN", "XOWN", "XRNK", "XILL"):
            continue
        c_int_subs.extend(pack_sub(st, sd))
    c_int_comp = zlib.compress(bytes(c_int_subs))
    c_int_rec = pack_record(
        "CELL",
        FID_CELL_CLARA_REFUGE,
        struct.pack("<I", len(c_int_subs)) + c_int_comp,
        flags=(c_int_fl & ~0x00040080) | 0x00040000,
        fver=c_int_fver,
        v2=c_int_v2,
    )

    int_pers = bytearray()
    int_pers.extend(
        make_door_refr(
            FID_REF_F0_DOOR_INT,
            "NEY_Door_ClaraInt",
            VANILLA_DOOR_TRAPDOOR_LADDER,
            (1174.8, -104.2, 308.8, 0.0, 0.0, 3.14159),
            FID_REF_F0_DOOR_EXT,
            (f0_x + 70.0, f0_y + 100.0, gz(f0_x + 70.0, f0_y + 100.0, 10.0), 0.0, 0.0, 0.0),
        )
    )
    int_pers.extend(make_refr(FID_REF_F0_LIT_MARKER, VANILLA_STAT_XMARKER, (1515.0, -105.0, 72.0, 0.0, 0.0, 0.0), flags=0x00000C00))
    int_pers.extend(make_refr(FID_REF_CLARA_CAMP_MARKER, VANILLA_STAT_XMARKER, (1445.0, -185.0, 72.0, 0.0, 0.0, 4.71)))
    int_pers.extend(make_achr(FID_REF_CLARA, FID_NPC_CLARA, (1445.0, -185.0, 72.0, 0.0, 0.0, 4.71)))
    int_pers.extend(make_refr(FID_REF_F0_TABLE, VANILLA_STAT_TABLE, (1165.0, -255.0, 72.0, 0.0, 0.0, 1.57)))
    int_pers.extend(make_refr(FID_REF_F0_CLARA_RADIO, FID_ACTI_CLARA_RADIO, (1165.0, -255.0, 128.5, 0.0, 0.0, 1.57)))
    int_pers.extend(make_refr(FID_REF_F0_NOTE_CUENTO, FID_NOTE_CUENTO_MADRE, (1162.0, -236.0, 128.5, 0.0, 0.0, 1.2)))
    int_pers.extend(make_refr(FID_REF_F0_NOTE_HOLO, FID_NOTE_HOLO_NANA, (1168.0, -274.0, 128.5, 0.0, 0.0, 1.9)))
    int_pers.extend(make_refr(FID_REF_F0_CLARA_TREE, FID_ACTI_CLARA_TREE, (1515.0, -105.0, 72.0, 0.0, 0.0, 0.0), scale=0.82))
    int_pers.extend(make_refr(FID_REF_F0_BACK_TABLE, VANILLA_STAT_TABLE, (1505.0, -375.0, 67.5, 0.0, 0.0, 0.0)))
    int_pers.extend(make_refr(FID_REF_F0_SPARE_LAMP, VANILLA_STAT_OIL_LAMP_ON, (1505.0, -388.0, 123.8, 0.0, 0.0, 0.0)))
    int_pers.extend(make_refr(FID_REF_F0_VALVULA, FID_MISC_VALVULA, (1492.0, -370.0, 131.5, 0.0, 0.0, 0.3), scale=1.25))
    int_pers.extend(make_refr(FID_REF_F0_BOMBILLA, FID_MISC_BOMBILLA, (1516.0, -370.0, 131.5, 0.0, 0.0, 0.0), scale=1.25))
    # Luces encendibles interiores de Fase 0
    int_pers.extend(make_refr(FID_REF_F0_LIGHT_LINE, VANILLA_STAT_XMAS_LIGHTS_HALF, (1515.0, -105.0, 177.0, 0.0, 0.0, 0.0), enable_parent=FID_REF_F0_LIT_MARKER))
    int_pers.extend(make_refr(FID_REF_F0_LIGHT_LAMP, VANILLA_ACTI_OIL_LAMP_ON, (1165.0, -225.0, 142.0, 0.0, 0.0, 0.0), enable_parent=FID_REF_F0_LIT_MARKER))
    int_pers.extend(make_refr(FID_REF_F0_LIGHT_ORANGE, VANILLA_LIGH_XMAS_ORANGE, (1515.0, -105.0, 165.0, 0.0, 0.0, 0.0), enable_parent=FID_REF_F0_LIT_MARKER))
    int_pers.extend(make_refr(FID_REF_F0_LIGHT_WHITE, VANILLA_LIGH_XMAS_WHITE, (1420.0, -155.0, 195.0, 0.0, 0.0, 0.0), enable_parent=FID_REF_F0_LIT_MARKER))

    int_temp = bytearray()
    next_prop_fid = 0x01000D00
    for p_fl, p_fver, p_v2, p_raw in tpl["cellar_props"]:
        psubs = bytearray()
        for st, sd in iter_subrecords(p_raw):
            if st in ("NAME", "DATA", "XSCL", "XPRM", "XLIG"):
                psubs.extend(pack_sub(st, sd))
        int_temp.extend(pack_record("REFR", next_prop_fid, bytes(psubs), flags=0, fver=p_fver, v2=p_v2))
        next_prop_fid += 1

    old_door_le = struct.pack("<I", VANILLA_REFR_JOHN_LADDER)
    new_door_le = struct.pack("<I", FID_REF_F0_DOOR_INT)
    for idx_n, (n_fl, n_fver, n_v2, n_raw) in enumerate(tpl["cellar_navms"]):
        nfid = FID_NAVM_CLARA_REFUGE if idx_n == 0 else (FID_NAVM_CLARA_REFUGE - idx_n)
        nsubs = bytearray()
        for st, sd in iter_subrecords(n_raw):
            if st == "NVNM" and len(sd) >= 16:
                nv = bytearray(sd)
                struct.pack_into("<I", nv, 12, FID_CELL_CLARA_REFUGE)
                # Strip the vanilla door link cleanly (count 1 -> 0, remove 10-byte <HII entry)
                # so Clara cannot exit the refuge AND FO4Dump reports 0 NULL Door Link warnings.
                _dl_pos = nv.find(old_door_le)
                if _dl_pos >= 10 and struct.unpack_from("<I", nv, _dl_pos - 10)[0] == 1:
                    struct.pack_into("<I", nv, _dl_pos - 10, 0)
                    del nv[_dl_pos - 6 : _dl_pos + 4]
                nv_bytes = bytes(nv)
                nsubs.extend(pack_sub("NVNM", nv_bytes))
            else:
                nsubs.extend(pack_sub(st, sd))
        int_temp.extend(pack_record("NAVM", nfid, bytes(nsubs), flags=0, fver=n_fver, v2=n_v2))

    int_g8 = b"GRUP" + struct.pack("<IIIII", 24 + len(int_pers), FID_CELL_CLARA_REFUGE, 8, 0, 0) + bytes(int_pers)
    int_g9 = b"GRUP" + struct.pack("<IIIII", 24 + len(int_temp), FID_CELL_CLARA_REFUGE, 9, 0, 0) + bytes(int_temp)
    int_g6 = b"GRUP" + struct.pack("<IIIII", 24 + len(int_g8) + len(int_g9), FID_CELL_CLARA_REFUGE, 6, 0, 0) + int_g8 + int_g9
    blk_num = FID_CELL_CLARA_REFUGE % 10
    sub_num = (FID_CELL_CLARA_REFUGE // 10) % 10
    int_g3 = b"GRUP" + struct.pack("<IIIII", 24 + len(c_int_rec) + len(int_g6), sub_num, 3, 0, 0) + c_int_rec + int_g6
    int_g2 = b"GRUP" + struct.pack("<IIIII", 24 + len(int_g3), blk_num, 2, 0, 0) + int_g3
    grup_cell = pack_grup_top(b"CELL", int_g2)

    # --- 11b. Exterior Commonwealth ---
    cw_pers = bytearray()
    # EnableParents (Initially Disabled = 0x00000800 | Persistent = 0x00000400 = 0x00000C00)
    cw_pers.extend(make_refr(FID_REF_F1_CAMP_MARKER, VANILLA_STAT_XMARKER, (f1_x, f1_y, gz(f1_x, f1_y), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_TRUCE_MARKER, VANILLA_STAT_XMARKER, (tc_x, tc_y, gz(tc_x, tc_y), 0.0, 0.0, 0.0), flags=0x00000C00))

    # Marcadores de viaje / posición
    cw_pers.extend(make_refr(FID_REF_SANTA_CLEAR_MARKER, VANILLA_STAT_XMARKER, (f1_x - 204.0, f1_y - 95.0, gz(f1_x - 204.0, f1_y - 95.0), 0.0, 0.0, 1.1)))
    cw_pers.extend(make_refr(FID_REF_SANTA_TRUCE_MARKER, VANILLA_STAT_XMARKER, (tc_x, tc_y - 90.0, gz(tc_x, tc_y - 90.0), 0.0, 0.0, 0.0)))

    # Marcadores de mapa (MapMarker 0x00000010 + XMarkerHeading 0x00000034)
    mm_f0_x, mm_f0_y = -29200.0, -14200.0
    mm_f0_z = gz(mm_f0_x, mm_f0_y)
    cw_pers.extend(make_refr(FID_REF_F0_TRAVEL_HEADING, VANILLA_STAT_XMARKER_HEADING, (mm_f0_x, mm_f0_y, mm_f0_z, 0.0, 0.0, 3.8), edid="NEY_ZonaSenalTravelHeading"))
    cw_pers.extend(make_map_marker(FID_REF_F0_MAP_MARKER, "NEY_ZonaSenalMapMarker", ex["map_winter_hills"], (mm_f0_x, mm_f0_y, mm_f0_z + 16.0, 0.0, 0.0, 0.0), tnam_icon=0x0036, fnam_flags=0x00, travel_heading_fid=FID_REF_F0_TRAVEL_HEADING))

    mm_f1_x, mm_f1_y = f1_x + 260.0, f1_y + 180.0
    mm_f1_z = gz(mm_f1_x, mm_f1_y)
    cw_pers.extend(make_refr(FID_REF_F1_TRAVEL_HEADING, VANILLA_STAT_XMARKER_HEADING, (mm_f1_x, mm_f1_y, mm_f1_z, 0.0, 0.0, 3.7), edid="NEY_ClaroInviernoTravelHeading"))
    cw_pers.extend(make_map_marker(FID_REF_F1_MAP_MARKER, "NEY_ClaroInviernoMapMarker", ex["map_winter_clearing"], (mm_f1_x, mm_f1_y, mm_f1_z + 16.0, 0.0, 0.0, 0.0), tnam_icon=0x000B, fnam_flags=0x00, travel_heading_fid=FID_REF_F1_TRAVEL_HEADING))

    # Balizas de radio (RadioTransmitter + XPRM + XRDO flags=1 emisión global Commonwealth)
    cw_pers.extend(make_refr(FID_REF_RADIO_BEACON_CLARA, VANILLA_ACTI_RADIO_TRANSMITTER, (f0_x, f0_y, gz(f0_x, f0_y, 70.0), 0.0, 0.0, 0.0), xprm=RADIO_XPRM, xrdo=(104.7, 50.0, 99999997952.0, 1), edid="NEY_RadioClaraTransmitterRef"))
    cw_pers.extend(make_refr(FID_REF_RADIO_BEACON_SANTA, VANILLA_ACTI_RADIO_TRANSMITTER, (f1_x, f1_y, gz(f1_x, f1_y, 70.0), 0.0, 0.0, 0.0), flags=0x00000C00, enable_parent=FID_REF_F1_CAMP_MARKER, xprm=RADIO_XPRM, xrdo=(106.3, 50.0, 99999997952.0, 1), edid="NEY_RadioSantaTransmitterRef"))

    # FASE 0 (Exterior): Escotilla de entrada al refugio de Clara + señalización cálida
    cw_pers.extend(
        make_door_refr(
            FID_REF_F0_DOOR_EXT,
            "NEY_Door_ClaraExt",
            VANILLA_DOOR_ROOF_HATCH,
            (f0_x, f0_y, gz(f0_x, f0_y, -24.0), 0.0, 0.0, 0.4),
            FID_REF_F0_DOOR_INT,
            (1207.9, -154.4, 71.6, 0.0, 0.0, 2.35),
        )
    )
    cw_pers.extend(make_refr(FID_REF_F0_EXT_LAMP, VANILLA_ACTI_OIL_LAMP_ON, (f0_x + 95.0, f0_y + 45.0, gz(f0_x + 95.0, f0_y + 45.0, 14.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F0_EXT_TREE, VANILLA_STAT_XMAS_TREE_01, (f0_x - 135.0, f0_y - 95.0, gz(f0_x - 135.0, f0_y - 95.0), 0.0, 0.0, 0.2), scale=1.0))
    cw_pers.extend(make_refr(FID_REF_F0_EXT_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (f0_x - 70.0, f0_y - 45.0, gz(f0_x, f0_y, 145.0), 0.0, 0.0, 0.0)))

    # FASE 1: El Claro del Invierno — Campamento circular amplio R=225..385u (todo bajo FID_REF_F1_CAMP_MARKER)
    # Hoguera central en (f1_x, f1_y) y arco de estancia en un solo lado (Oeste -> Suroeste -> Sur-Sureste)
    # para que Santa nunca atraviese las llamas al caminar entre la mesa, su puesto, la silla y el banco.
    cw_pers.extend(make_refr(FID_REF_F1_CAMPFIRE, VANILLA_STAT_CAMPFIRE_OFF, (f1_x, f1_y, gz(f1_x, f1_y), 0.0, 0.0, 0.0), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_FIRE_FX, VANILLA_MSTT_FIRE_MED, (f1_x, f1_y, gz(f1_x, f1_y, 6.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_FIRE_LIGHT, VANILLA_LIGH_FIRE_MED, (f1_x, f1_y, gz(f1_x, f1_y, 30.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_LIGHT1, VANILLA_LIGH_XMAS_ORANGE, (f1_x, f1_y, gz(f1_x, f1_y, 165.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F1_CAMP_MARKER))

    # Arco interactivo y de descanso (R ~ 225..265u) orientado hacia el fuego central
    cw_pers.extend(make_refr(FID_REF_F1_TABLE, VANILLA_STAT_TABLE, (f1_x - 249.0, f1_y + 22.0, gz(f1_x - 249.0, f1_y + 22.0), 0.0, 0.0, 1.5), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_LIBRO_LISTA, FID_ACTI_LIBRO_LISTA, (f1_x - 249.0, f1_y + 22.0, gz(f1_x - 249.0, f1_y + 22.0, 56.5), 0.0, 0.0, 1.5), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_LAMP1, VANILLA_STAT_OIL_LAMP_ON, (f1_x - 235.0, f1_y + 34.0, gz(f1_x - 249.0, f1_y + 22.0, 69.5), 0.0, 0.0, 0.0), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_achr(FID_REF_SANTA, FID_NPC_SANTA, (f1_x - 204.0, f1_y - 95.0, gz(f1_x - 204.0, f1_y - 95.0), 0.0, 0.0, 1.1), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_CHAIR, VANILLA_FURN_CHAIR_PATIO, (f1_x - 146.0, f1_y - 209.0, gz(f1_x - 146.0, f1_y - 209.0), 0.0, 0.0, 0.65), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_BENCH, VANILLA_FURN_BENCH_PARK, (f1_x + 68.0, f1_y - 256.0, gz(f1_x + 68.0, f1_y - 256.0), 0.0, 0.0, 6.0), enable_parent=FID_REF_F1_CAMP_MARKER))

    # Perímetro escénico amplio y atrezo alrededor del claro (sin invadir asientos ni hoguera)
    cw_pers.extend(make_refr(FID_REF_F1_BARREL1, VANILLA_STAT_WOOD_BARREL, (f1_x + 150.0, f1_y + 105.0, gz(f1_x + 150.0, f1_y + 105.0), 0.0, 0.0, 0.7), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_CRATE1, VANILLA_STAT_WOOD_CRATE1, (f1_x + 175.0, f1_y + 55.0, gz(f1_x + 175.0, f1_y + 55.0), 0.0, 0.0, 0.3), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_WAGON, VANILLA_STAT_WAGON, (f1_x - 220.0, f1_y + 315.0, gz(f1_x - 220.0, f1_y + 315.0), 0.0, 0.0, 2.35), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_SACK, 0x0000000E, (f1_x - 155.0, f1_y + 255.0, gz(f1_x - 155.0, f1_y + 255.0), 0.0, 0.0, 0.9), enable_parent=FID_REF_F1_CAMP_MARKER))
    cw_pers.extend(make_refr(FID_REF_F1_CRATE2, VANILLA_STAT_WOOD_CRATE1, (f1_x - 270.0, f1_y + 240.0, gz(f1_x - 270.0, f1_y + 240.0), 0.0, 0.0, 1.1), enable_parent=FID_REF_F1_CAMP_MARKER))

    # FASE 2 CHISPA 1: Puesto de Agua de Tomás (Plano 2D verificado en explanada oeste despejada, mirando al Este +X)
    t_x, t_y = -46765.0, -9990.0
    cw_pers.extend(make_refr(FID_REF_F2C1_STALL, FID_STAT_PUESTO_TOMAS, (t_x - 45.0, t_y + 20.0, gz(t_x - 45.0, t_y + 20.0), 0.0, 0.0, 4.7124)))
    cw_pers.extend(make_achr(FID_REF_TOMAS, FID_NPC_TOMAS, (t_x + 50.0, t_y + 20.0, gz(t_x + 50.0, t_y + 20.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_SIGN_MAIN, FID_STAT_CARTEL_TOMAS_MAIN, (t_x + 130.0, t_y + 165.0, gz(t_x + 130.0, t_y + 165.0), 0.0, 0.0, 1.57)))
    # Referencias legadas deshabilitadas (save-safe) + referencias vírgenes V2 sobre peana y explanada
    cw_pers.extend(make_refr(FID_REF_F2C1_PUMP, FID_ACTI_BOMBA_TOMAS, (t_x - 25.0, t_y + 195.0, gz(t_x - 25.0, t_y + 195.0), 0.0, 0.0, 1.57), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C1_PUMP_V2, FID_ACTI_BOMBA_TOMAS, (t_x - 25.0, t_y + 195.0, gz(t_x - 25.0, t_y + 195.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_BARREL1, VANILLA_STAT_WOOD_BARREL, (t_x - 115.0, t_y + 235.0, gz(t_x - 115.0, t_y + 235.0), 0.0, 0.0, 0.6)))
    cw_pers.extend(make_refr(FID_REF_F2C1_BARREL2, VANILLA_STAT_WOOD_BARREL, (t_x - 115.0, t_y + 145.0, gz(t_x - 115.0, t_y + 145.0), 0.0, 0.0, 1.8)))
    cw_pers.extend(make_refr(FID_REF_F2C1_CRATE1, VANILLA_STAT_WOOD_CRATE1, (t_x - 55.0, t_y - 95.0, gz(t_x - 55.0, t_y - 95.0), 0.0, 0.0, 0.25)))
    # Hero Object V2: Nevera elevada sobre peana sólida WoodCrate02 (OBND z_max=38) en frente despejado
    cw_pers.extend(make_refr(FID_REF_F2C1_COOLER_STAND, VANILLA_STAT_WOOD_CRATE2, (t_x + 125.0, t_y - 105.0, gz(t_x + 125.0, t_y - 105.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_COOLER, FID_CONT_NEVERA_TOMAS, (t_x + 125.0, t_y - 105.0, gz(t_x + 125.0, t_y - 105.0, 38.5), 0.0, 0.0, 1.57), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C1_NOTE_AGUA, FID_NOTE_CARTEL_AGUA, (t_x + 125.0, t_y - 85.0, gz(t_x + 125.0, t_y - 105.0, 38.8), 0.0, 0.0, 1.57), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C1_COOLER_V2, FID_CONT_NEVERA_TOMAS, (t_x + 125.0, t_y - 105.0, gz(t_x + 125.0, t_y - 105.0, 38.5), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_NOTE_V2, FID_NOTE_CARTEL_AGUA, (t_x + 125.0, t_y - 85.0, gz(t_x + 125.0, t_y - 105.0, 38.8), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_SIGN_COOLER, FID_STAT_CARTEL_TOMAS_COOLER, (t_x + 130.0, t_y - 195.0, gz(t_x + 130.0, t_y - 195.0), 0.0, 0.0, 1.57)))
    # Zona fuego + descanso separada (>=120u libre alrededor)
    cw_pers.extend(make_refr(FID_REF_F2C1_CAMPFIRE, VANILLA_STAT_CAMPFIRE_OFF, (t_x - 95.0, t_y - 265.0, gz(t_x - 95.0, t_y - 265.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C1_FIRE_FX, VANILLA_MSTT_FIRE_SMALL, (t_x - 95.0, t_y - 265.0, gz(t_x - 95.0, t_y - 265.0, 6.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C1_FIRE_LIGHT, VANILLA_LIGH_FIRE_SMALL, (t_x - 95.0, t_y - 265.0, gz(t_x - 95.0, t_y - 265.0, 24.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C1_STOOL, VANILLA_FURN_STOOL_WOOD, (t_x + 30.0, t_y - 295.0, gz(t_x + 30.0, t_y - 295.0), 0.0, 0.0, 4.95)))
    # Farola estática vertical sobre mostrador + luz cálida
    cw_pers.extend(make_refr(FID_REF_F2C1_LAMP, VANILLA_STAT_OIL_LAMP_ON, (t_x - 20.0, t_y + 8.0, gz(t_x - 20.0, t_y + 8.0, 82.25), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C1_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (t_x + 15.0, t_y + 20.0, gz(t_x + 15.0, t_y + 20.0, 140.0), 0.0, 0.0, 0.0)))
    # Retaguardia holgada Oeste (Tienda y saco)
    cw_pers.extend(make_refr(FID_REF_F2C1_TENT, VANILLA_STAT_TENT_FOREST, (t_x - 305.0, t_y + 45.0, gz(t_x - 305.0, t_y + 45.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C1_SLEEPBAG, VANILLA_STAT_SLEEPINGBAG, (t_x - 295.0, t_y + 45.0, gz(t_x - 295.0, t_y + 45.0), 0.0, 0.0, 1.57)))

    # FASE 2 CHISPA 2: Taller de Juguetes de Mateo (Plano 2D verificado en (-50500, -15750), mirando al Este +X)
    m_x, m_y = -50500.0, -15750.0
    # Legados antiguos deshabilitados (save-safe)
    cw_pers.extend(make_refr(FID_REF_F2C2_WORKBENCH, VANILLA_ACTI_WORKBENCH_NO_CONT, (c2_x - 30.0, c2_y + 30.0, gz(c2_x - 30.0, c2_y + 30.0), 0.0, 0.0, 0.4), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY_BEAR, VANILLA_ACTI_TOY_BEAR, (c2_x - 30.0, c2_y + 30.0, gz(c2_x - 30.0, c2_y + 30.0, 86.0), 0.0, 0.0, 0.5), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY_CAR, VANILLA_ACTI_TOY_CAR, (c2_x - 10.0, c2_y + 30.0, gz(c2_x - 30.0, c2_y + 30.0, 86.0), 0.0, 0.0, 1.2), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOOLBOX, VANILLA_CONT_TOOLBOX, (c2_x + 170.0, c2_y + 110.0, gz(c2_x + 170.0, c2_y + 110.0), 0.0, 0.0, 0.6), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_MECANISMO, FID_MISC_MECANISMO, (c2_x + 195.0, c2_y + 115.0, gz(c2_x + 195.0, c2_y + 115.0, 16.0), 0.0, 0.0, 0.0), flags=0x00000C00, scale=1.45))
    cw_pers.extend(make_refr(FID_REF_F2C2_LAMP, VANILLA_ACTI_OIL_LAMP_ON, (c2_x - 45.0, c2_y + 20.0, gz(c2_x - 30.0, c2_y + 30.0, 99.0), 0.0, 0.0, 0.0), flags=0x00000C00))

    # Nuevo Taller de Juguetes amplio, asentado en cota llana y lleno de juguetes estáticos reparados
    cw_pers.extend(make_achr(FID_REF_MATEO, FID_NPC_MATEO, (m_x + 55.0, m_y, gz(m_x + 55.0, m_y), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STALL_V2, FID_STAT_PUESTO_TOMAS, (m_x - 85.0, m_y + 15.0, gz(m_x - 85.0, m_y + 15.0), 0.0, 0.0, 4.7124)))
    cw_pers.extend(make_refr(FID_REF_F2C2_WORKBENCH_V2, VANILLA_ACTI_WORKBENCH_NO_CONT, (m_x - 35.0, m_y + 145.0, gz(m_x - 35.0, m_y + 145.0), 0.0, 0.0, 2.35)))
    cw_pers.extend(make_refr(FID_REF_F2C2_MUSICBOX, FID_ACTI_CAJA_MUSICA_TALLER, (m_x - 45.0, m_y + 155.0, gz(m_x - 35.0, m_y + 145.0, 86.2), 0.0, 0.0, 2.35), scale=1.25))
    cw_pers.extend(make_refr(FID_REF_F2C2_SIGN_V2, FID_STAT_CARTEL_MATEO_MAIN, (m_x + 205.0, m_y - 100.0, gz(m_x + 205.0, m_y - 100.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C2_TABLE1_V2, VANILLA_STAT_TABLE, (m_x + 115.0, m_y + 145.0, gz(m_x + 115.0, m_y + 145.0), 0.0, 0.0, 0.2)))
    cw_pers.extend(make_refr(FID_REF_F2C2_TABLE2_V2, VANILLA_STAT_TABLE, (m_x + 115.0, m_y - 125.0, gz(m_x + 115.0, m_y - 125.0), 0.0, 0.0, 0.8)))
    cw_pers.extend(make_refr(FID_REF_F2C2_SHELF_V2, VANILLA_STAT_METAL_SHELF, (m_x - 95.0, m_y - 135.0, gz(m_x - 95.0, m_y - 135.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C2_CRATE_OBJ_V2, VANILLA_STAT_WOOD_CRATE2, (m_x + 225.0, m_y + 205.0, gz(m_x + 225.0, m_y + 205.0), 0.0, 0.0, 1.57), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_MECANISMO_V2, FID_MISC_MECANISMO, (m_x + 225.0, m_y + 205.0, gz(m_x + 225.0, m_y + 205.0, 39.8), 0.0, 0.0, 0.3), flags=0x00000C00, scale=1.60))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOOLBOX_V2, VANILLA_CONT_TOOLBOX, (m_x + 135.0, m_y + 245.0, gz(m_x + 135.0, m_y + 245.0), 0.0, 0.0, 0.5), flags=0x00000C00))
    # Farolas estáticas verticales sobre mostrador y luz cálida
    cw_pers.extend(make_refr(FID_REF_F2C2_LAMP1_V2, VANILLA_STAT_OIL_LAMP_ON, (m_x - 60.0, m_y + 5.0, gz(m_x - 85.0, m_y + 15.0, 82.25), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_LAMP2_V2, VANILLA_STAT_OIL_LAMP_ON, (m_x + 225.0, m_y + 222.0, gz(m_x + 225.0, m_y + 205.0, 38.5), 0.0, 0.0, 0.4), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C2_LIGHT_V2, VANILLA_LIGH_XMAS_ORANGE, (m_x + 20.0, m_y + 10.0, gz(m_x + 20.0, m_y + 10.0, 145.0), 0.0, 0.0, 0.0)))
    # Campamento de chatarrero abandonado al noreste del taller (1400u NE, cota llana verificada)
    sx, sy = -49288.0, -15050.0
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_TABLE, VANILLA_STAT_TABLE, (sx, sy, gz(sx, sy), 0.0, 0.0, 0.4)))
    cw_pers.extend(make_refr(FID_REF_F2C2_MECANISMO_V3, FID_ACTI_MECANISMO_CUERDA, (sx - 8.0, sy, gz(sx, sy, 56.5), 0.0, 0.0, 0.2), scale=1.45))
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_LAMP, VANILLA_STAT_OIL_LAMP_ON, (sx + 16.0, sy + 6.0, gz(sx, sy, 56.3), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (sx, sy, gz(sx, sy, 120.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_TOOLBOX, VANILLA_CONT_TOOLBOX, (sx - 75.0, sy - 55.0, gz(sx - 75.0, sy - 55.0), 0.0, 0.0, 0.6)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_CRATE, VANILLA_STAT_WOOD_CRATE2, (sx + 80.0, sy - 45.0, gz(sx + 80.0, sy - 45.0), 0.0, 0.0, 1.2)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STASH_CAMP, VANILLA_STAT_SLEEPINGBAG, (sx - 75.0, sy + 110.0, gz(sx - 75.0, sy + 110.0), 0.0, 0.0, 0.9)))
    # Fuego y descanso seguros + tienda y saco
    cw_pers.extend(make_refr(FID_REF_F2C2_CAMPFIRE_V2, VANILLA_STAT_CAMPFIRE_OFF, (m_x - 25.0, m_y - 265.0, gz(m_x - 25.0, m_y - 265.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_FIRE_FX_V2, VANILLA_MSTT_FIRE_SMALL, (m_x - 25.0, m_y - 265.0, gz(m_x - 25.0, m_y - 265.0, 6.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_FIRE_LIGHT_V2, VANILLA_LIGH_FIRE_SMALL, (m_x - 25.0, m_y - 265.0, gz(m_x - 25.0, m_y - 265.0, 24.0), 0.0, 0.0, 0.0)))
    cw_pers.extend(make_refr(FID_REF_F2C2_STOOL_V2, VANILLA_FURN_STOOL_WOOD, (m_x + 110.0, m_y - 295.0, gz(m_x + 110.0, m_y - 295.0), 0.0, 0.0, 4.95)))
    cw_pers.extend(make_refr(FID_REF_F2C2_TENT_V2, VANILLA_STAT_TENT_FOREST, (m_x - 300.0, m_y + 35.0, gz(m_x - 300.0, m_y + 35.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C2_SLEEPBAG_V2, VANILLA_STAT_SLEEPINGBAG, (m_x - 290.0, m_y + 35.0, gz(m_x - 290.0, m_y + 35.0), 0.0, 0.0, 1.57)))
    cw_pers.extend(make_refr(FID_REF_F2C2_BARREL1_V2, VANILLA_STAT_WOOD_BARREL, (m_x - 85.0, m_y + 245.0, gz(m_x - 85.0, m_y + 245.0), 0.0, 0.0, 0.7)))
    cw_pers.extend(make_refr(FID_REF_F2C2_CRATE1_V2, VANILLA_STAT_WOOD_CRATE1, (m_x - 35.0, m_y - 125.0, gz(m_x - 35.0, m_y - 125.0), 0.0, 0.0, 0.4)))
    # 10 Juguetes estáticos reparados en exposición (mesas + suelo + caja + mostrador, 0 Havok)
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY1, FID_STAT_TOY_BEAR, (m_x + 110.0, m_y + 150.0, gz(m_x + 115.0, m_y + 145.0, 66.2), 0.0, 0.0, 1.2), scale=1.25))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY2, FID_STAT_TOY_CAR, (m_x + 126.0, m_y + 135.0, gz(m_x + 115.0, m_y + 145.0, 56.3), 0.0, 0.0, 0.6), scale=1.20))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY3, FID_STAT_TOY_ROCKET, (m_x + 102.0, m_y + 134.0, gz(m_x + 115.0, m_y + 145.0, 56.3), 0.0, 0.0, 0.3), scale=1.15))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY4, VANILLA_STAT_BUTTERCUP, (m_x + 115.0, m_y - 125.0, gz(m_x + 115.0, m_y - 125.0, 56.3), 0.0, 0.0, 1.4), scale=0.72))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY5, FID_STAT_TOY_BEAR, (m_x - 62.0, m_y + 32.0, gz(m_x - 85.0, m_y + 15.0, 92.2), 0.0, 0.0, 1.5), scale=1.20))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY6, FID_STAT_TOY_ROCKET, (m_x - 62.0, m_y - 12.0, gz(m_x - 85.0, m_y + 15.0, 82.2), 0.0, 0.0, 0.0), scale=1.15))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY7, FID_STAT_TOY_CAR, (m_x - 35.0, m_y - 125.0, gz(m_x - 35.0, m_y - 125.0, 29.0), 0.0, 0.0, 0.9), scale=1.25))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY8, VANILLA_STAT_BUTTERCUP_HEAD, (m_x - 25.0, m_y + 135.0, gz(m_x - 35.0, m_y + 145.0, 86.2), 0.0, 0.0, 2.1)))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY9, VANILLA_STAT_BUTTERCUP, (m_x + 70.0, m_y - 95.0, gz(m_x + 70.0, m_y - 95.0), 0.0, 0.0, 1.1)))
    cw_pers.extend(make_refr(FID_REF_F2C2_TOY10, FID_STAT_TOY_BEAR, (m_x - 95.0, m_y - 135.0, gz(m_x - 95.0, m_y - 135.0, 44.0), 0.0, 0.0, 1.57), scale=1.25))

    # FASE 2 CHISPA 3: La tregua de medianoche — Dos campamentos separados 840u en explanada (-34700, -39500)
    # Legados cramped sobre vías deshabilitados (save-safe)
    cw_pers.extend(make_refr(FID_REF_F2C3_CAMPFIRE, VANILLA_STAT_CAMPFIRE_OFF, (tc_x, tc_y, gz(tc_x, tc_y), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_NOODLES, VANILLA_STAT_NOODLE_PILE, (tc_x + 20.0, tc_y + 20.0, gz(tc_x + 20.0, tc_y + 20.0), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_LAMP, VANILLA_ACTI_OIL_LAMP_ON, (tc_x, tc_y + 15.0, gz(tc_x, tc_y + 15.0, 14.0), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (tc_x, tc_y, gz(tc_x, tc_y, 110.0), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_WAGON, VANILLA_STAT_WAGON, (tc_x + 240.0, tc_y - 60.0, gz(tc_x + 240.0, tc_y - 60.0), 0.0, 0.0, 1.2), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_FIRE_FX, VANILLA_MSTT_FIRE_SMALL, (tc_x, tc_y, gz(tc_x, tc_y, 6.0), 0.0, 0.0, 0.0), flags=0x00000C00))
    cw_pers.extend(make_refr(FID_REF_F2C3_FIRE_LIGHT, VANILLA_LIGH_FIRE_SMALL, (tc_x, tc_y, gz(tc_x, tc_y, 24.0), 0.0, 0.0, 0.0), flags=0x00000C00))

    # Punto neutral central (Nicolás + hoguera neutral + caja con farol)
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_CAMPFIRE, VANILLA_STAT_CAMPFIRE_OFF, (tc_x, tc_y + 70.0, gz(tc_x, tc_y + 70.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_FIRE_FX, VANILLA_MSTT_FIRE_SMALL, (tc_x, tc_y + 70.0, gz(tc_x, tc_y + 70.0, 6.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_FIRE_LIGHT, VANILLA_LIGH_FIRE_SMALL, (tc_x, tc_y + 70.0, gz(tc_x, tc_y + 70.0, 24.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_CRATE, VANILLA_STAT_WOOD_CRATE2, (tc_x + 95.0, tc_y - 80.0, gz(tc_x + 95.0, tc_y - 80.0), 0.0, 0.0, 0.2), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_LAMP, VANILLA_STAT_OIL_LAMP_ON, (tc_x + 95.0, tc_y - 80.0, gz(tc_x + 95.0, tc_y - 80.0, 38.5), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CTR_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (tc_x, tc_y, gz(tc_x, tc_y, 135.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))

    # Campamento Oeste (-420 u): Caleb, joven enfermo en saco dentro de tienda, 2 saqueadores y hoguera propia
    cw_pers.extend(make_achr(FID_REF_CALEB, FID_NPC_CALEB, (cal_x + 95.0, cal_y + 10.0, gz(cal_x + 95.0, cal_y + 10.0), 0.0, 0.0, 1.57), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_achr(FID_REF_F2C3_CHICO_FIEBRE, FID_NPC_CHICO_FIEBRE, (cal_x - 85.0, cal_y + 35.0, gz(cal_x - 85.0, cal_y + 35.0), 0.0, 0.0, 1.57), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_achr(FID_REF_F2C3_RAIDER1, FID_NPC_SAQUEADOR_TREGUA, (cal_x + 60.0, cal_y - 135.0, gz(cal_x + 60.0, cal_y - 135.0), 0.0, 0.0, 1.31), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_achr(FID_REF_F2C3_RAIDER2, FID_NPC_SAQUEADOR_TREGUA_2, (cal_x - 45.0, cal_y - 145.0, gz(cal_x - 45.0, cal_y - 145.0), 0.0, 0.0, 1.40), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_TENT, VANILLA_STAT_TENT_FOREST, (cal_x - 155.0, cal_y + 95.0, gz(cal_x - 155.0, cal_y + 95.0), 0.0, 0.0, 1.57), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_BED, VANILLA_STAT_SLEEPINGBAG, (cal_x - 85.0, cal_y + 95.0, gz(cal_x - 85.0, cal_y + 95.0), 0.0, 0.0, 1.57), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_LAMP_CRATE, VANILLA_STAT_WOOD_CRATE2, (cal_x + 45.0, cal_y + 160.0, gz(cal_x + 45.0, cal_y + 160.0), 0.0, 0.0, 0.4), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_LAMP, VANILLA_STAT_OIL_LAMP_ON, (cal_x + 45.0, cal_y + 160.0, gz(cal_x + 45.0, cal_y + 160.0, 38.5), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_CRATE1, VANILLA_STAT_WOOD_CRATE1, (cal_x + 135.0, cal_y - 70.0, gz(cal_x + 135.0, cal_y - 70.0), 0.0, 0.0, 0.7), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_BARREL, VANILLA_STAT_WOOD_BARREL, (cal_x + 135.0, cal_y + 165.0, gz(cal_x + 135.0, cal_y + 165.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_FIRE, VANILLA_STAT_CAMPFIRE_OFF, (cal_x - 25.0, cal_y - 295.0, gz(cal_x - 25.0, cal_y - 295.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_FIRE_FX, VANILLA_MSTT_FIRE_SMALL, (cal_x - 25.0, cal_y - 295.0, gz(cal_x - 25.0, cal_y - 295.0, 6.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_FIRE_LIGHT, VANILLA_LIGH_FIRE_SMALL, (cal_x - 25.0, cal_y - 295.0, gz(cal_x - 25.0, cal_y - 295.0, 24.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_CAL_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (cal_x + 45.0, cal_y + 140.0, gz(cal_x + 45.0, cal_y + 140.0, 135.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))

    # Campamento Este (+420 u): Marta, 2 guardias de caravana, carromato, tienda, víveres y hoguera propia
    cw_pers.extend(make_achr(FID_REF_MARTA, FID_NPC_MARTA, (mar_x - 95.0, mar_y + 10.0, gz(mar_x - 95.0, mar_y + 10.0), 0.0, 0.0, 4.71), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_achr(FID_REF_F2C3_GUARD1, FID_NPC_GUARDIA_CARAVANA, (mar_x - 35.0, mar_y - 120.0, gz(mar_x - 35.0, mar_y - 120.0), 0.0, 0.0, 4.88), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_achr(FID_REF_F2C3_GUARD2, FID_NPC_GUARDIA_CARAVANA_2, (mar_x - 65.0, mar_y + 145.0, gz(mar_x - 65.0, mar_y + 145.0), 0.0, 0.0, 4.62), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_WAGON, VANILLA_STAT_WAGON, (mar_x + 145.0, mar_y + 30.0, gz(mar_x + 145.0, mar_y + 30.0), 0.0, 0.0, 1.57), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_TENT, VANILLA_STAT_TENT_FOREST, (mar_x + 195.0, mar_y - 220.0, gz(mar_x + 195.0, mar_y - 220.0), 0.0, 0.0, 4.71), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_CRATE1, VANILLA_STAT_WOOD_CRATE2, (mar_x + 25.0, mar_y + 185.0, gz(mar_x + 25.0, mar_y + 185.0), 0.0, 0.0, 0.3), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_LAMP, VANILLA_STAT_OIL_LAMP_ON, (mar_x + 25.0, mar_y + 185.0, gz(mar_x + 25.0, mar_y + 185.0, 38.5), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_BARREL, VANILLA_STAT_WOOD_BARREL, (mar_x + 115.0, mar_y + 185.0, gz(mar_x + 115.0, mar_y + 185.0), 0.0, 0.0, 0.5), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_CRATE2, VANILLA_STAT_WOOD_CRATE1, (mar_x - 135.0, mar_y - 75.0, gz(mar_x - 135.0, mar_y - 75.0), 0.0, 0.0, 0.8), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_FIRE, VANILLA_STAT_CAMPFIRE_OFF, (mar_x - 25.0, mar_y - 295.0, gz(mar_x - 25.0, mar_y - 295.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_FIRE_FX, VANILLA_MSTT_FIRE_SMALL, (mar_x - 25.0, mar_y - 295.0, gz(mar_x - 25.0, mar_y - 295.0, 6.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_FIRE_LIGHT, VANILLA_LIGH_FIRE_SMALL, (mar_x - 25.0, mar_y - 295.0, gz(mar_x - 25.0, mar_y - 295.0, 24.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_NOODLES, VANILLA_STAT_NOODLE_PILE, (mar_x + 55.0, mar_y + 195.0, gz(mar_x + 55.0, mar_y + 195.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))
    cw_pers.extend(make_refr(FID_REF_F2C3_MAR_LIGHT, VANILLA_LIGH_XMAS_ORANGE, (mar_x + 25.0, mar_y + 165.0, gz(mar_x + 25.0, mar_y + 165.0, 135.0), 0.0, 0.0, 0.0), enable_parent=FID_REF_F2C3_TRUCE_MARKER))

    # FASE 3: Diamond City Finale en CELL 0x00000FEF junto al árbol principal (1968.9, 1497.2, -1568.0)
    dc_x, dc_y, dc_z = 1968.9, 1497.2, -1568.0
    dc_pers = bytearray()
    dc_pers.extend(make_refr(FID_REF_F3_DC_FINALE_MARKER, VANILLA_STAT_XMARKER, (dc_x, dc_y, dc_z, 0.0, 0.0, 0.0), flags=0x00000C00))
    dc_pers.extend(make_refr(FID_REF_SANTA_DC_MARKER, VANILLA_STAT_XMARKER, (dc_x - 75.0, dc_y - 45.0, dc_z, 0.0, 0.0, 2.5)))
    dc_pers.extend(make_refr(FID_REF_CLARA_DC_MARKER, VANILLA_STAT_XMARKER, (dc_x - 35.0, dc_y - 90.0, dc_z, 0.0, 0.0, 0.4)))
    dc_pers.extend(make_refr(FID_REF_TOMAS_DC_MARKER, VANILLA_STAT_XMARKER, (dc_x + 150.0, dc_y - 110.0, dc_z, 0.0, 0.0, 3.7)))
    dc_pers.extend(make_refr(FID_REF_MATEO_DC_MARKER, VANILLA_STAT_XMARKER, (dc_x + 115.0, dc_y - 65.0, dc_z, 0.0, 0.0, 3.4)))
    dc_pers.extend(make_refr(FID_REF_F3_FAROL_DC, FID_ACTI_FAROL_DC, (dc_x - 88.0, dc_y - 68.0, dc_z + 2.0, 0.0, 0.0, 0.0), flags=0x20000C00))
    dc_pers.extend(make_refr(FID_REF_F3_CARTA_CALEB, FID_NOTE_CARTA_CALEB, (dc_x - 25.0, dc_y - 30.0, dc_z + 2.0, 0.0, 0.0, 0.6), flags=0x00000C00))
    dc_pers.extend(make_refr(FID_REF_F3_DESPEDIDA_ARBOL, FID_NOTE_DESPEDIDA_ARBOL, (dc_x - 50.0, dc_y - 25.0, dc_z + 2.0, 0.0, 0.0, 1.1), flags=0x00000C00))
    dc_pers.extend(make_refr(FID_REF_F3_LIGHT_TREE, VANILLA_LIGH_XMAS_ORANGE, (dc_x, dc_y, dc_z + 140.0, 0.0, 0.0, 0.0), enable_parent=FID_REF_F3_DC_FINALE_MARKER))

    def build_wrld_block(wrld_fid: int, wrld_full: str, wrld_tpl: tuple, cell_fid: int, cell_tpl: tuple, pers_bytes: bytes) -> bytes:
        w_fl, w_fver, w_v2, w_raw = wrld_tpl
        c_fl, c_fver, c_v2, c_raw = cell_tpl

        w_subs = bytearray()
        for st, sd in iter_subrecords(w_raw):
            if st in ("OFST", "RNAM", "MHDT", "CLSZ"):
                continue
            elif st == "FULL":
                w_subs.extend(pack_zstr("FULL", wrld_full))
            else:
                w_subs.extend(pack_sub(st, sd))
        w_rec = pack_record("WRLD", wrld_fid, bytes(w_subs), flags=w_fl, fver=w_fver, v2=w_v2)

        c_subs = bytearray()
        for st, sd in iter_subrecords(c_raw):
            if st == "FULL":
                c_subs.extend(pack_zstr("FULL", wrld_full))
            else:
                c_subs.extend(pack_sub(st, sd))
        c_comp = zlib.compress(bytes(c_subs))
        c_rec = pack_record("CELL", cell_fid, struct.pack("<I", len(c_subs)) + c_comp, flags=c_fl | 0x00040000, fver=c_fver, v2=c_v2)

        g8 = b"GRUP" + struct.pack("<IIIII", 24 + len(pers_bytes), cell_fid, 8, 0, 0) + pers_bytes
        g6 = b"GRUP" + struct.pack("<IIIII", 24 + len(g8), cell_fid, 6, 0, 0) + g8
        g1 = b"GRUP" + struct.pack("<IIIII", 24 + len(c_rec) + len(g6), wrld_fid, 1, 0, 0) + c_rec + g6
        return w_rec + g1

    wrld_cw_block = build_wrld_block(VANILLA_WRLD_COMMONWEALTH, "Commonwealth", tpl["wrld_cw"], VANILLA_CELL_COMMONWEALTH_PERS, tpl["cell_cw_pers"], bytes(cw_pers))
    wrld_dc_block = build_wrld_block(VANILLA_WRLD_DIAMONDCITY, "Diamond City", tpl["wrld_dc"], VANILLA_CELL_DC_PERS, tpl["cell_dc_pers"], bytes(dc_pers))
    grup_wrld = pack_grup_top(b"WRLD", wrld_cw_block + wrld_dc_block)

    all_grups = (
        grup_vtyp
        + grup_glob
        + grup_fact
        + grup_flst
        + grup_mswp
        + grup_arma
        + grup_armo
        + grup_otft
        + grup_stat
        + grup_misc
        + grup_book
        + grup_mgef
        + grup_spel
        + grup_alch
        + grup_npc
        + grup_acti
        + grup_cont
        + grup_cobj
        + grup_sndr
        + grup_soun
        + grup_mesg
        + grup_cell
        + grup_wrld
        + grup_qust
    )

    seen_fids: dict[int, str] = {}

    def count_esp_items(buf: bytes, s: int, e: int) -> int:
        cnt = 0
        q = s
        while q < e:
            rt_b = buf[q : q + 4]
            sz_b = struct.unpack_from("<I", buf, q + 4)[0]
            cnt += 1
            if rt_b == b"GRUP":
                cnt += count_esp_items(buf, q + 24, q + sz_b)
                q += sz_b
            else:
                fid_b = struct.unpack_from("<I", buf, q + 12)[0]
                if fid_b in seen_fids:
                    raise RuntimeError(f"Colisión de FormID: 0x{fid_b:08X} ({seen_fids[fid_b]} vs {rt_b.decode('ascii', 'ignore')})")
                seen_fids[fid_b] = rt_b.decode("ascii", "ignore")
                q += 24 + sz_b
        return cnt

    total_items = count_esp_items(all_grups, 0, len(all_grups))
    tes4_subs = (
        pack_sub("HEDR", struct.pack("<fII", 1.0, total_items, 0x00002000))
        + pack_zstr("CNAM", "OutKast & Antigravity")
        + pack_zstr("SNAM", DATA_ES.MOD_DESC)
        + pack_zstr("MAST", "Fallout4.esm")
        + pack_sub("DATA", struct.pack("<Q", 0))
    )
    tes4_rec = pack_record("TES4", 0, tes4_subs)
    esp_bytes = tes4_rec + all_grups

    audit_no_raw_lstrings(esp_bytes)

    os.makedirs(os.path.dirname(dst_esp), exist_ok=True)
    with open(dst_esp, "wb") as wf:
        wf.write(esp_bytes)

    print(f"[ESP] {ESP_NAME} generado con éxito: {dst_esp} ({len(esp_bytes)} bytes, {total_items} registros/grupos)")


def _ba2_crc32(data: bytes) -> int:
    crc = 0
    for b in data:
        c = (crc ^ b) & 0xFF
        for _ in range(8):
            c = (c >> 1) ^ 0xEDB88320 if (c & 1) else (c >> 1)
        crc = (crc >> 8) ^ c
    return crc


def build_ba2_archive(dst_ba2: str, file_map: dict[str, str]) -> None:
    entries = []
    names = []
    payloads = []

    for norm_key in sorted(file_map.keys()):
        src_path = file_map[norm_key]
        with open(src_path, "rb") as rf:
            raw_bytes = rf.read()
        norm_bs = norm_key.replace("/", "\\")
        dir_part, base_part = norm_bs.rsplit("\\", 1)
        stem_part, ext_part = base_part.rsplit(".", 1)
        ext_bytes = ext_part.lower().encode("ascii")[:4].ljust(4, b"\x00")
        assert ext_bytes == ext_bytes.lower(), f"Extensión en mayúsculas prohibida en BA2: {ext_bytes!r}"
        entries.append([
            _ba2_crc32(stem_part.lower().encode("ascii")),
            ext_bytes,
            _ba2_crc32(dir_part.lower().encode("ascii")),
            1048832,  # 0x00100100 obligatorio (FO4-EP-018)
            0,
            0,
            len(raw_bytes),
            0xBAADF00D,
        ])
        names.append(norm_bs)
        payloads.append(raw_bytes)

    cur_offset = 24 + 36 * len(entries)
    for i in range(len(entries)):
        entries[i][4] = cur_offset
        cur_offset += len(payloads[i])
    name_tbl_offset = cur_offset

    with open(dst_ba2, "wb") as wf:
        wf.write(b"BTDX")
        wf.write(struct.pack("<I4sIQ", 1, b"GNRL", len(entries), name_tbl_offset))
        for e in entries:
            wf.write(struct.pack("<I4sIIQIII", *e))
        for p in payloads:
            wf.write(p)
        for name in names:
            nb = name.encode("utf-8")
            wf.write(struct.pack("<H", len(nb)) + nb)

    print(f"[BA2] {BA2_NAME} generado con éxito: {dst_ba2} ({len(entries)} archivos empaquetados)")

    if os.path.exists(ARCHIVE2_BIN):
        with tempfile.TemporaryDirectory() as tmp_dir:
            res = subprocess.run([ARCHIVE2_BIN, dst_ba2, f"-e={tmp_dir}", "-q"], capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f"Archive2.exe rechazó {dst_ba2}: rc={res.returncode} {res.stdout} {res.stderr}")
        print("[BA2] Verificado con Archive2.exe -e (exit code 0).")


def ensure_plugin_enabled() -> None:
    plugins_path = os.path.expandvars(r"%LOCALAPPDATA%\Fallout4\Plugins.txt")
    if not os.path.exists(plugins_path):
        return
    with open(plugins_path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    entry = f"*{ESP_NAME}"
    if entry not in lines:
        lines.append(entry)
        with open(plugins_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"[Deploy] {entry} activado en {plugins_path}")


def main() -> None:
    global DATA_ES, BUILD_OUT_DIR, VOICES_DIR
    parser = argparse.ArgumentParser(description="Compila «Navidad en el Yermo» (.pex, .esp, .ba2 v1)")
    parser.add_argument("--lang", choices=["es", "en"], default="es", help="Idioma de compilación (es | en)")
    parser.add_argument("--deploy", action="store_true", help="Despliega el .esp y .ba2 a Fallout 4\\Data")
    args = parser.parse_args()

    if args.lang == "en":
        DATA_ES = ney_data_en
        BUILD_OUT_DIR = os.path.join(THIS_DIR, "build_out_en")
        VOICES_DIR = os.path.join(ASSETS_DIR, "voices_en")
    else:
        DATA_ES = ney_data_es
        BUILD_OUT_DIR = os.path.join(THIS_DIR, "build_out")
        VOICES_DIR = os.path.join(ASSETS_DIR, "voices_es")

    papyrus_out = compile_papyrus_scripts(args.lang)
    tpl, lands = extract_esm_data()

    os.makedirs(BUILD_OUT_DIR, exist_ok=True)
    dst_esp = os.path.join(BUILD_OUT_DIR, ESP_NAME)
    dst_ba2 = os.path.join(BUILD_OUT_DIR, BA2_NAME)
    dst_tex_ba2 = os.path.join(BUILD_OUT_DIR, BA2_TEX_NAME)

    build_esp_file(tpl, lands, dst_esp)
    import sys as _sys
    _ws_root = os.path.dirname(THIS_DIR)
    if _ws_root not in _sys.path:
        _sys.path.insert(0, _ws_root)
    from fo4_esp_sanitizer import sanitize_esp as _sanitize_esp
    _san_stats = _sanitize_esp(dst_esp)
    print(f"[Sanitizer] {ESP_NAME} ({args.lang.upper()}): {_san_stats}")

    file_map: dict[str, str] = {}
    for fn in sorted(os.listdir(papyrus_out)):
        if fn.lower().endswith(".pex"):
            file_map[f"Scripts\\{fn}"] = os.path.join(papyrus_out, fn)

    santa_main_assets = [
        (r"Meshes\NEY\SantaSuitM.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "SantaSuitM.nif")),
        (r"Meshes\NEY\SantaHat.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "SantaHat.nif")),
        (r"Meshes\Actors\Character\FaceGenData\FaceGeom\NavidadEnElYermo.esp\00000821.NIF", os.path.join(ASSETS_DIR, "meshes", "Actors", "Character", "FaceGenData", "FaceGeom", "NavidadEnElYermo.esp", "00000821.NIF")),
        (r"Meshes\Actors\Character\FaceGenData\FaceGeom\NavidadEnElYermo.esp\00000823.NIF", os.path.join(ASSETS_DIR, "meshes", "Actors", "Character", "FaceGenData", "FaceGeom", "NavidadEnElYermo.esp", "00000823.NIF")),
        (r"Materials\NEY\SantaSuit.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "SantaSuit.bgsm")),
        (r"Materials\NEY\SantaSuit2sided.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "SantaSuit2sided.bgsm")),
        (r"Materials\NEY\SantaCloth.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "SantaCloth.bgsm")),
        (r"Materials\NEY\SantaBeard_1bit.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "SantaBeard_1bit.bgsm")),
        (r"Materials\NEY\SantaBeard_Hairline.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "SantaBeard_Hairline.bgsm")),
        (r"Meshes\NEY\TomasSignMain.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "TomasSignMain.nif")),
        (r"Meshes\NEY\TomasSignCooler.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "TomasSignCooler.nif")),
        (r"Meshes\NEY\MateoSignMain.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "MateoSignMain.nif")),
        (r"Meshes\NEY\DCChristmasLanternStatic.nif", os.path.join(ASSETS_DIR, "meshes", "NEY", "DCChristmasLanternStatic.nif")),
        (r"Materials\NEY\TomasSignMain.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "TomasSignMain.bgsm")),
        (r"Materials\NEY\TomasSignCooler.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "TomasSignCooler.bgsm")),
        (r"Materials\NEY\MateoSignMain.bgsm", os.path.join(ASSETS_DIR, "materials", "NEY", "MateoSignMain.bgsm")),
    ]
    for arc_key, asset_path in santa_main_assets:
        if not os.path.exists(asset_path):
            raise FileNotFoundError(f"Falta {asset_path}; ejecuta build_santa_3d_assets.py / build_tomas_signs_3d.py primero.")
        file_map[arc_key] = asset_path

    # Voces ES (.xwm) + FonixData.cdf
    fonix_path = os.path.join(VOICES_DIR, "FonixData.cdf")
    if not os.path.exists(fonix_path):
        raise FileNotFoundError(f"Falta {fonix_path}; ejecuta sintetizar_audio_ney_es.py primero.")
    file_map[r"Sound\Voice\Processing\FonixData.cdf"] = fonix_path

    voice_count = 0
    for root, _dirs, files in os.walk(VOICES_DIR):
        rel_dir = os.path.relpath(root, VOICES_DIR)
        if rel_dir == ".":
            continue
        vtyp_low = rel_dir.lower()
        for fn in sorted(files):
            if fn.lower().endswith(".xwm"):
                arc_key = f"sound\\voice\\{ESP_NAME.lower()}\\{vtyp_low}\\{fn.lower()}"
                file_map[arc_key] = os.path.join(root, fn)
                voice_count += 1

    # SFX y Emisoras de Radio (.xwm)
    sfx_map: dict[str, str] = {}
    if os.path.isdir(SFX_DIR):
        for fn in sorted(os.listdir(SFX_DIR)):
            if fn.lower().endswith(".xwm"):
                sfx_map[f"sound\\fx\\ney\\{fn.lower()}"] = os.path.join(SFX_DIR, fn)
    if args.lang == "en" and os.path.isdir(SFX_EN_DIR):
        for fn in sorted(os.listdir(SFX_EN_DIR)):
            if fn.lower().endswith(".xwm"):
                sfx_map[f"sound\\fx\\ney\\{fn.lower()}"] = os.path.join(SFX_EN_DIR, fn)
    file_map.update(sfx_map)
    sfx_count = len(sfx_map)
    print(f"[Audio Pack {args.lang.upper()}] Empaquetando {voice_count} voces .xwm + {sfx_count} SFX/Radio .xwm + FonixData.cdf.")

    build_ba2_archive(dst_ba2, file_map)

    en_sign_overrides = {"TomasSignMain_d.dds", "TomasSignCooler_d.dds", "MateoSignMain_d.dds"}
    tex_assets = [
        ("SantaCoatBase_d.dds", "santacoatbase_d.dds"),
        ("SantaCloth_d.dds", "santacloth_d.dds"),
        ("SantaCloth_n.dds", "santacloth_n.dds"),
        ("SantaCloth_s.dds", "santacloth_s.dds"),
        ("SantaBeard_d.dds", "santabeard_d.dds"),
        ("SantaBeard_n.dds", "santabeard_n.dds"),
        ("SantaBeard_s.dds", "santabeard_s.dds"),
        ("TomasSignMain_d.dds", "tomassignmain_d.dds"),
        ("TomasSignCooler_d.dds", "tomassigncooler_d.dds"),
        ("MateoSignMain_d.dds", "mateosignmain_d.dds"),
        ("TomasSign_n.dds", "tomassign_n.dds"),
        ("TomasSign_s.dds", "tomassign_s.dds"),
    ]
    tex_map = {}
    for orig_name, low_name in tex_assets:
        if args.lang == "en" and orig_name in en_sign_overrides:
            dds_path = pathlib.Path(TEX_EN_DIR) / orig_name
        else:
            dds_path = pathlib.Path(ASSETS_DIR) / "textures" / "NEY" / orig_name
        if not dds_path.exists():
            raise FileNotFoundError(f"Falta {dds_path}; ejecuta build_santa_3d_assets.py / build_tomas_signs_3d.py primero.")
        tex_map[f"textures\\ney\\{low_name}"] = (f"Textures\\NEY\\{orig_name}", dds_path)
    for fid8 in ("00000821", "00000823"):
        for suf in ("_d.dds", "_msn.dds", "_s.dds"):
            fn = f"{fid8}{suf}"
            dds_path = pathlib.Path(ASSETS_DIR) / "textures" / "Actors" / "Character" / "FaceCustomization" / "NavidadEnElYermo.esp" / fn
            if not dds_path.exists():
                raise FileNotFoundError(f"Falta {dds_path}; ejecuta build_npc_facegen_and_beard.py primero.")
            tex_map[f"textures\\actors\\character\\facecustomization\\navidadenelyermo.esp\\{fn.lower()}"] = (
                f"Textures\\Actors\\Character\\FaceCustomization\\NavidadEnElYermo.esp\\{fn}",
                dds_path,
            )
    n_tex = build_dx10_ba2(pathlib.Path(dst_tex_ba2), tex_map)
    verify_ba2_with_archive2(pathlib.Path(dst_tex_ba2), "DX10", n_tex)
    print(f"[BA2] {BA2_TEX_NAME} generado y verificado con Archive2.exe ({n_tex} texturas DX10 v1).")

    if args.deploy:
        shutil.copy2(dst_esp, os.path.join(FO4_DATA_DIR, ESP_NAME))
        shutil.copy2(dst_ba2, os.path.join(FO4_DATA_DIR, BA2_NAME))
        shutil.copy2(dst_tex_ba2, os.path.join(FO4_DATA_DIR, BA2_TEX_NAME))
        ensure_plugin_enabled()
        print(f"[Deploy] Copiados {ESP_NAME}, {BA2_NAME} y {BA2_TEX_NAME} a {FO4_DATA_DIR}")


if __name__ == "__main__":
    main()
