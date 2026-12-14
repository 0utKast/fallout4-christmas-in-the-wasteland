# Mod Source & Deterministic Compiler (`mod_src/`)

> **Central Hub:** [https://videotutoriales.com/](https://videotutoriales.com/)

Complete source code that deterministically builds **both** the Spanish (`build_out/`) and English (`build_out_en/`) editions of *Christmas in the Wasteland / Navidad en el Yermo* (`NavidadEnElYermo.esp` + `Main.ba2` + `Textures.ba2`), without Creation Kit manual clicking.

## Key Files
- `build_navidad_en_el_yermo.py`: Programmatic `.esp` (`HEDR v1.0`, FormIDs `>= 0x01000800`), `.pex` Papyrus compilation, and `.ba2` v1 (`GNRL` + `DX10`) packager (`--lang es` | `--lang en`).
- `ney_data_es.py` & `ney_data_en.py`: 1:1 parity narrative data, 14 isolated `SCEN` records ending in `PH_EXIT`, epistemic `GLOB` & `CTDA` gates, and complete `[0, inf)` `GREE` partitions.
- `verify_navidad_en_el_yermo.py`: Independent binary QA verifier (`--lang es` | `--lang en`) checking `HEDR v1.0`, zero raw 32-bit `lstrings`, 23 End-Only `TIQS`, and official `Archive2.exe` validation.
- `papyrus_src/` & `papyrus_src_en/`: 11 localized Papyrus (`.psc`) scripts per language (`NEY_MainQuestScript.psc`, `NEY_CampanaTreguaScript.psc`, `NEY_FarolDCScript.psc`, etc.).
- `santa_3d_lab/`: Four-iteration R&D pipeline converting MPFB2 (CC0) + Microsoft TRELLIS.2-4B (MIT) meshes into playable, multi-part Fallout 4 `.nif` + `.tri` head/beard/coat/boots geometry.

> **Note:** `build_navidad_en_el_yermo.py` imports `build_dx10_ba2` / `verify_ba2_with_archive2` from the sibling workspace helper `project_astro_cosmos.package_astro_release` when compiling `.ba2` archives from scratch; ready-to-play compiled packages (`EN` and `ES`) are provided directly in [Releases](https://github.com/0utKast/fallout4-christmas-in-the-wasteland/releases).
