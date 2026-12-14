# Guía de Montaje Camtasia Segundo a Segundo — Christmas in the Wasteland (English 4K Trailer Kit)

## 1. Ajustes de Proyecto Camtasia (4K UHD Nativo)
- **Resolución del lienzo (*Canvas*):** `3840 × 2160` (4K UHD real sin reescalado).
- **Velocidad de fotogramas:** `30 fps` CFR (idéntica a la captura original de Bandicam).
- **Duración total exacta:** `2:30.00` (`150.00 s`).
- **Audio del proyecto:** `48 000 Hz`, estéreo.
- **Máster listo para YouTube ya generado:** [`Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4`](./Christmas_in_the_Wasteland_Trailer_EN_4K_Master.mp4) (`3840×2160`, `30.00 fps`, `150.00 s`, `1012.9 MB`, `56.6 Mbps`, `h264` / `aac`).

---

## 2. Estructura de las 3 Pistas (*Timeline*)

### Pista 1 (Audio Maestro): `01_AUDIO/` — Posición `0:00.00` (`0.00 s`)
Arrastra una sola pista continua desde `0:00.00` para todo el tráiler:
- **Principal recomendada (Mix Maestro Completo):** `01_AUDIO/00_MASTER_AUDIO_150S_CHRISTMAS_WASTELAND_EN.wav`
- **Solo voces aisladas (locutor John Doe Deep + Clara y Nicolás EN sin música/SFX):** `01_AUDIO/01_VOICES_ONLY_150S_CHRISTMAS_WASTELAND_EN.wav`
- **Solo banda sonora 3 actos (ElevenLabs Music):** `01_AUDIO/02_MUSIC_ONLY_150S_ELEVENLABS.wav`
- **Stems individuales por separado:** `01_AUDIO/stems_individuales/` (`music_elevenlabs/`, `sfx_elevenlabs/`, `narrator_john_doe_deep/`, `character_studio_lines/`).

---

### Pista 2 (Vídeo 4K sin audio): `02_CLIPS_VIDEO/`
| # | Archivo `.mp4` (4K @ 30 fps) | Inicio | Fin | Duración | Escena / Contenido |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 01 | `clip_01_[000s-010s]_cold_open_clara_tree.mp4` | `0:00.00` (`0.00s`) | `0:10.00` (`10.00s`) | `10.00s` | Night approach to the lone glowing Christmas tree above Clara's cellar |
| 02 | `clip_02_[010s-016s]_hero_diamond_city_xmas.mp4` | `0:10.00` (`10.00s`) | `0:16.00` (`16.00s`) | `6.00s` | Hero title reveal over Diamond City festive Christmas market |
| 03 | `clip_03_[016s-025s]_prologue_winter_signal.mp4` | `0:16.00` (`16.00s`) | `0:25.00` (`25.00s`) | `9.00s` | Sanctuary Hills & Pip-Boy tuning into the 104.7 MHz Winter Signal |
| 04 | `clip_04_[025s-035s]_act1_clara_cellar.mp4` | `0:25.00` (`25.00s`) | `0:35.00` (`35.00s`) | `10.00s` | Act I: Inside Clara Buci's cozy underground cellar |
| 05 | `clip_05_[035s-045s]_act1_tree_and_holotape.mp4` | `0:35.00` (`35.00s`) | `0:45.00` (`45.00s`) | `10.00s` | Act I: Repairing the ham radio, lighting Clara's tree & Mother's tape |
| 06 | `clip_06_[045s-055s]_act2_campfire_approach.mp4` | `0:45.00` (`45.00s`) | `0:55.00` (`55.00s`) | `10.00s` | Act II: Following 106.3 MHz through the dark hills to Nicholas's campfire |
| 07 | `clip_07_[055s-066s]_act2_nicholas_closeup.mp4` | `0:55.00` (`55.00s`) | `1:06.00` (`66.00s`) | `11.00s` | Act II: Close-up of Nicholas (Santa Claus) beside the campfire |
| 08 | `clip_08_[066s-076s]_spark1_thomas_stand.mp4` | `1:06.00` (`66.00s`) | `1:16.00` (`76.00s`) | `10.00s` | Spark 1: Approaching Thomas's lamplit roadside water stand |
| 09 | `clip_09_[076s-085s]_spark1_thomas_pump.mp4` | `1:16.00` (`76.00s`) | `1:25.00` (`85.00s`) | `9.00s` | Spark 1: Thomas's wooden sign & repaired water pump |
| 10 | `clip_10_[085s-095s]_spark2_matthew_workshop.mp4` | `1:25.00` (`85.00s`) | `1:35.00` (`95.00s`) | `10.00s` | Spark 2: Matthew's lamplit toy workshop and repaired stuffed toys |
| 11 | `clip_11_[095s-104s]_spark2_music_box.mp4` | `1:35.00` (`95.00s`) | `1:44.00` (`104.00s`) | `9.00s` | Spark 2: Restoring the starlight wind-up music box at Matthew's bench |
| 12 | `clip_12_[104s-113s]_spark3_dawn_overpass.mp4` | `1:44.00` (`104.00s`) | `1:53.00` (`113.00s`) | `9.00s` | Spark 3: Golden dawn run along the Commonwealth overpass |
| 13 | `clip_13_[113s-124s]_spark3_midnight_truce.mp4` | `1:53.00` (`113.00s`) | `2:04.00` (`124.00s`) | `11.00s` | Spark 3: Caleb, Martha, Nicholas & the Midnight Truce gathering |
| 14 | `clip_14_[124s-134s]_finale_dc_christmas_market.mp4` | `2:04.00` (`124.00s`) | `2:14.00` (`134.00s`) | `10.00s` | Finale: Diamond City Market transformed with Christmas lights and garlands |
| 15 | `clip_15_[134s-144s]_finale_santa_smile_gathering.mp4` | `2:14.00` (`134.00s`) | `2:24.00` (`144.00s`) | `10.00s` | Finale: Nicholas smiling close-up & reunited Wasteland companions |
| 16 | `clip_16_[144s-150s]_endcard_dc_panoramic.mp4` | `2:24.00` (`144.00s`) | `2:30.00` (`150.00s`) | `6.00s` | End Card: Panoramic Diamond City Christmas square with Santa |

*(Nota: en `02_CLIPS_VIDEO_CON_AUDIO_JUEGO/` dispones de los mismos 16 clips con el audio original del juego por si prefieres ajustar manualmente algún ambiente en Camtasia.)*

---

### Pista 3 (Gráficos 4K Transparentes RGBA): `03_ANIMACIONES_MOV/`
Estética **Lantern Gold × Crimson Coat × Evergreen Pine** en `3840 × 2160 @ 30 fps` (`PNG RGBA`, zona inferior despejada para subtítulos nativos de Fallout 4):

| # | Archivo `.mov` (Transparente RGBA) | Entrada | Salida | Duración | Elemento en pantalla |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 01 | `anim_01_SEG_010_(0m10s)_HERO_CHRISTMAS_WASTELAND_en.mov` | `0:09.80` (`9.80s`) | `0:15.80` (`15.80s`) | `6.00s` | HERO Title Reveal — CHRISTMAS IN THE WASTELAND (centro) |
| 02 | `anim_02_SEG_016_(0m16s)_ACT1_WINTER_SIGNAL_en.mov` | `0:16.20` (`16.20s`) | `0:24.80` (`24.80s`) | `8.60s` | Corner Slate + Lower Third Act I — Winter Signal 104.7 MHz |
| 03 | `anim_03_SEG_025_(0m25s)_LT02_600_VOICES_en.mov` | `0:25.50` (`25.50s`) | `0:34.50` (`34.50s`) | `9.00s` | Lower Third Audio Feature — 600+ Studio Voice Lines (EN & ES) |
| 04 | `anim_04_SEG_045_(0m45s)_ACT2_MEET_NICHOLAS_en.mov` | `0:45.50` (`45.50s`) | `0:54.50` (`54.50s`) | `9.00s` | Corner Slate + Lower Third Act II — 106.3 MHz & Meet Nicholas |
| 05 | `anim_05_SEG_067_(1m07s)_SPARK1_THOMAS_en.mov` | `1:06.80` (`66.80s`) | `1:15.50` (`75.50s`) | `8.70s` | Corner Slate + Lower Third Spark 1 — Thomas's Roadside Stand & Gift |
| 06 | `anim_06_SEG_085_(1m25s)_SPARK2_MATTHEW_en.mov` | `1:25.50` (`85.50s`) | `1:34.50` (`94.50s`) | `9.00s` | Corner Slate + Lower Third Spark 2 — Matthew's Toy Workshop |
| 07 | `anim_07_SEG_104_(1m44s)_SPARK3_MIDNIGHT_TRUCE_en.mov` | `1:44.40` (`104.40s`) | `1:52.40` (`112.40s`) | `8.00s` | Corner Slate + Lower Third Spark 3 — Overpass & Midnight Truce |
| 08 | `anim_08_SEG_113_(1m53s)_LT07_ZERO_VIOLENCE_en.mov` | `1:53.20` (`113.20s`) | `2:03.20` (`123.20s`) | `10.00s` | Lower Third Pacifist Gameplay — Zero Violence Required & Truce Bell |
| 09 | `anim_09_SEG_124_(2m04s)_FINALE_DIAMOND_CITY_en.mov` | `2:04.50` (`124.50s`) | `2:13.50` (`133.50s`) | `9.00s` | Corner Slate + Lower Third Finale — Christmas in Diamond City |
| 10 | `anim_10_SEG_134_(2m14s)_LT09_COMPATIBILITY_en.mov` | `2:14.20` (`134.20s`) | `2:23.40` (`143.40s`) | `9.20s` | Lower Third Compatibility — 1.10.163 & Next-Gen · Zero CC · Open Perms |
| 11 | `anim_11_SEG_144_(2m24s)_ENDCARD_PORTAL_en.mov` | `2:24.00` (`144.00s`) | `2:30.00` (`150.00s`) | `6.00s` | End Card Finale — CHRISTMAS IN THE WASTELAND + https://videotutoriales.com/ |
