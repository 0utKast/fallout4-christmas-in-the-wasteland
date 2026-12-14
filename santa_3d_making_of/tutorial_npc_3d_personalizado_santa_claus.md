# De la Imagen de Referencia al NPC Jugable en Tiempo Real: Ingeniería 3D, *Rigging* Modular y Pipeline Híbrido con IA (Caso Santa Claus)

**Categoría:** *Arquitectura de Motores 3D, Rigging Modular, Gráficos en Tiempo Real e Ingeniería de IA*  
**Laboratorio Verificado:** [laboratorio_npc_3d_santa_claus.py](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/laboratorio_npc_3d_santa_claus.py) · [telemetria_real_npc_santa_claus.json](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/telemetria_real_npc_santa_claus.json)  
**Visualizador Interactivo (*Code Spotlight*):** [visualizador_npc_3d_santa_claus.html](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/visualizador_npc_3d_santa_claus.html)  
**Edición Editorial PDF:** [tutorial_npc_3d_personalizado_santa_claus.pdf](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/tutorial_npc_3d_personalizado_santa_claus.pdf)  
**Evidencias Visuales:** [evidencias_visuales/](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales)

---

## 1. El Abismo entre un Render Hermoso y un NPC Jugable en un Motor 3D

Cuando ves una hoja de concepto multi-ángulo con iluminación de estudio —como nuestro *Concept Sheet* de Santa Claus en [00_concept_sheet.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/00_concept_sheet.png)— o un modelo fotorrealista girando en el visor de Blender, es fácil pensar que el trabajo duro ya está hecho. **En realidad, ahí empieza el verdadero problema de ingeniería.**

Una imagen generada, una escultura en alta poligonización o una malla salida de un modelo *Image-to-3D* se comportan como una **estatua monolítica**. Un NPC jugable dentro de un motor de videojuegos en tiempo real —en nuestro caso *Creation Engine* (*Fallout 4* `1.10.163` y *Next-Gen/AE*) dentro del mod *Navidad en el Yermo* (`NavidadEnElYermo.esp`)— exige exactamente lo contrario:

1. **Separación modular en subsistemas independientes:** la cabeza con morfología animable y ojos, el gorro con barba y cejas acoplados al cráneo, el cuerpo base subyacente y el vestuario articulado deben convivir como piezas distintas equipadas por ranuras (*slots* `BOD2`), no como un bloque rígido único.
2. **Contrato estricto de esqueleto y deformación (*Skinning*):** el traje debe obedecer la jerarquía exacta de huesos del juego (`Bip01`), respetar un máximo de 4 influencias normalizadas por vértice y moverse en sincronía al caminar, sentarse o sostener una taza sin estirar el vientre ni dejar manos desnudas flotando.
3. **Contrato estricto de animación facial (*Morph Targets*):** la cabeza debe conservar exactamente el mismo número y orden de vértices de la malla base para que el sistema de fonemas y *lip-sync* (`.tri`) siga funcionando al hablar.
4. **Restricciones binarias y de sombreado en GPU:** límite de índices `uint16` (`65.535` vértices por subforma), convenciones de mapa normal DirectX (`+X/-Y`) frente a OpenGL (`+X/+Y`), bases tangentes MikkTSpace no degeneradas, texturas comprimidas en bloques (`DXT1/BC1`, `ATI2/BC5`) y empaquetado `.ba2` versión 1.

Como explica **Jason Gregory** en [*Game Engine Architecture, 3rd Edition*](https://learning.oreilly.com/library/view/-/9781351974271/?orm_source=mcp), un personaje en tiempo real no es un objeto geométrico aislado, sino el punto de encuentro entre la jerarquía esquelética, la pose de enlace (*bind pose*), el *skinning* en paleta de matrices, las tablas de *morph targets* y el gestor de equipamiento del motor.

> [!IMPORTANT]
> Este estudio documenta la investigación completa en cinco fases reales que realizamos para construir a Nicolás (Santa Claus), incluyendo **cada callejón sin salida, cada hipótesis falsa y cada solución matemática verificada** sobre los archivos binarios definitivos.

---

## 2. Primera Barrera: Auditoría Legal y Técnica (*Open Modding Policy*)

Antes de abrir siquiera Blender, nos enfrentamos a una restricción arquitectónica y legal que descarta de raíz las soluciones comerciales más populares. Toda nuestra producción sigue la política estricta de **permisos abiertos** (*Open Modding Policy*): cero dependencias externas cerradas y redistribución 100 % libre con atribución.

Como analizan **Andrew M. St. Laurent** en [*Understanding Open Source and Free Software Licensing*](https://learning.oreilly.com/library/view/-/0596005814/?orm_source=mcp) y **Van Lindberg** en [*Intellectual Property and Open Source*](https://learning.oreilly.com/library/view/-/9780596517960/?orm_source=mcp), las licencias de activos 3D y pesos neuronales no son simples trámites administrativos: una sola cláusula restrictiva contamina la redistribución completa de una obra derivada.

| Herramienta / Base Evaluada | Licencia y Restricción Real | Compatibilidad Técnica con el Motor | Decisión Final |
| :--- | :--- | :--- | :--- |
| **Epic MetaHuman** | Prohíbe redistribuir activos reutilizables fuera de su ecosistema | Usa *RigLogic*, incompatible con `.tri` de `MaleHeadHuman` | **Descartado** |
| **DAZ Studio / Poser / CC4** | Mallas *Genesis* / comerciales no redistribuibles en abierto | Esqueletos y UVs propietarios | **Descartado** |
| **Hunyuan3D** | Licencia comunitaria excluye explícitamente UE, Reino Unido y Corea del Sur | Inviable para distribución abierta desde Europa | **Descartado** |
| **MPFB2 / MakeHuman** | Código `GPLv3`, mallas base, morfos y texturas **`CC0`** | Maniquí anatómico limpio y exportable en Blender | **Aprobado (Iter. 1)** |
| **Blender + PyNifly + Outfit Studio** | **`GPLv3`**, control total de `bmesh`, Cycles OptiX y exportación `.nif` | Acceso nativo a `Bip01`, `.tri` y `.bgsm` | **Aprobado (Core)** |
| **Microsoft TRELLIS.2-4B** | Licencia **`MIT`** sin restricciones territoriales ni de redistribución | Requiere ingeniería de conversión `.glb` $\rightarrow$ `.nif` | **Aprobado (Iter. 4)** |

---

## 3. De las Fases Fallidas al Salto Híbrido: Crónica Honesta del Desarrollo

Lejos de seguir una línea recta idealizada, el personaje atravesó **cinco etapas reales** que hoy se conservan como hojas de auditoría en [evidencias_visuales/](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales):

```mermaid
flowchart TB
    F0["Fase 0: Kitbash Vanilla (DrCarrington + Hancock Moutfit -> VTSalesman)"] -->|"Fallo: doble deformacion MWGT y barba opaca"| I1["Iteracion 1: Maniqui MPFB2 CC0 + Escultura High-Poly + FaceGeom 1696v"]
    I1 -->|"Bake Cycles _d / _msn / _s + Iris azul 512px"| I2["Iteracion 2: Atlas 2K desde 2600 hebras 3D + 6 capas Alpha Hair Cards"]
    I2 -->|"Barba realista sin bloques opacos"| I3["Iteracion 3: Vestuario procedural Blender + Test pose sentada -82/+82"]
    I3 -->|"Evaluacion visual: solido tecnicamente, lejos del Concept Sheet"| T2["Salto Hibrido: Concept Sheet -> TRELLIS.2-4B MIT en RTX 5070 Ti"]
    T2 -->|"Malla 88.508 caras y PBR 2K, pero estatua monolitica"| I4["Iteracion 4: Cirugia modular, 42 rayos Fibonacci, Split Z=61, ArmAlign y Bip01"]
    I4 -->|"Auditoria 6-Gates Cycles + Partida viva FO4"| OK["NPC Jugable Verificado: SantaSuitM + SantaHat + 00000821.NIF"]
```

### Fase 0 — El espejismo del *kitbashing* vanilla ([01_fase0_kitbash_audit.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/01_fase0_kitbash_audit.png))
Nuestro primer intento buscó reutilizar activos del juego base. El resultado en partida reveló cuatro fallos encadenados:
1. **Clonar sin `FaceGeom`:** aunque heredamos atributos de un NPC corpulento (`MayorMcDonough`, `0x00002F08`) o probamos `DrCarrington`, sin hornear `FaceGeom\NavidadEnElYermo.esp\00000821.NIF` el motor revertía al rostro delgado genérico.
2. **Doble deformación abdominal:** empujar vértices del abrigo hacia fuera mientras el registro `NPC_` mantenía `MWGT = (0.0, 0.0, 1.0)` multiplicaba dos veces el escalado de los huesos `Belly_skin`, generando un abultamiento antinatural.
3. **Mallas rotas y física colgante (`Cloth_*`):** el abrigo de Hancock (`Moutfit.nif`) presentaba cortes en el tejido y un fajín con huesos `Belt_Cloth_*` y `BSClothExtraData` que flotaba rígido cuando Nicolás se sentaba; migrar a `VaultTecSalesman\MCoat.nif` limpió los agujeros, pero seguía pareciendo un disfraz sobre un cuerpo delgado.
4. **Barba rígida opaca:** una barba modelada como bloque opaco sin canal alfa lucía como un postizo plástico bajo iluminación real.

### Iteraciones 1, 2 y 3 — Escultura MPFB2, *Hair Cards* y Vestuario Procedural
Aplicamos entonces un enfoque artesanal completo automatizado en Blender Python, siguiendo el paradigma que **Isabel Lupiani** describe en [*Procedural Content Generation for Games: Automate 3D Asset and Environment Creation with Blender Python and Geometry Nodes*](https://learning.oreilly.com/library/view/-/9798868817878/?orm_source=mcp):

* **Iteración 1 ([02_iter1_mpfb2_face.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/02_iter1_mpfb2_face.png)):** Generamos un maniquí corpulento completo en **MPFB2 (`CC0`)**, esculpimos una cabeza high-poly (45k–60k quads con arrugas, surcos nasolabiales y poros) y proyectamos de forma **no destructiva** esa forma sobre `MaleHeadHuman` respetando exactamente sus **`1.696` vértices** y horneando en Cycles OptiX los mapas `_d`, `_msn` (DirectX `+X/-Y`) y `_s`, además de un iris azul celeste (`512x512`).
* **Iteración 2 ([03_iter2_hair_cards.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/03_iter2_hair_cards.png)):** Horneamos un atlas 2K de 8 columnas en Cycles OptiX a partir de **~2.600 hebras 3D reales** y construimos 6 capas de *Layered Alpha Hair Cards* ancladas con `KDTree` (*hairline*, núcleo, ondas exteriores con *flyaways*, bigote, cejas y patillas).
* **Iteración 3 ([04_iter3_outfit_procedural.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/04_iter3_outfit_procedural.png)):** Modelamos abrigo, borreguillo con atlas propio, cinturón con hebilla de latón, botas y gorro caído, superando la prueba de pose sentada (`-82° / +82°`).

**El momento de honestidad técnica:** la Iteración 3 funcionaba bien en el motor, pero al compararla con [00_concept_sheet.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/00_concept_sheet.png), la distancia en riqueza de pliegues, caída orgánica de la lana y volumen del vestuario era evidente. Decidimos dar el salto híbrido: usar **Microsoft TRELLIS.2-4B (`MIT`)** para capturar esa fidelidad volumétrica y texturizada, y construir después un puente de ingeniería determinista para convertir esa estatua en un NPC jugable real.

---

## 4. Puente de Ingeniería IA $\rightarrow$ Motor: De `TRELLIS.2-4B` a `.NIF` Animable

Como señalan **Chip Huyen** en [*AI Engineering*](https://learning.oreilly.com/library/view/-/9781098166298/?orm_source=mcp) y **Chris Fregly** en [*AI Systems Performance Engineering*](https://learning.oreilly.com/library/view/-/9798341627772/?orm_source=mcp), la brecha crítica de los modelos generativos modernos no está en la inferencia inicial, sino en las tuberías deterministas de saneamiento, compatibilidad de hardware y validación posterior.

Al ejecutar `TRELLIS.2-4B` (`1024_cascade` con `low_vram=True`) localmente sobre nuestra GPU **RTX 5070 Ti (arquitectura Blackwell `sm_120`)** a partir del recorte frontal de [00_concept_sheet.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/00_concept_sheet.png), surgieron los primeros obstáculos antes incluso de abrir Blender:
- **Corrupción CUDA en `sm_120`:** la función nativa `cumesh.fill_holes()` corrompía vértices sobre Blackwell; fue necesario desactivarla (*monkey-patch* en `Mesh.fill_holes`) y sustituirla por un filtrado determinista en CPU (descartar caras no finitas, fuera de `[-0.505, 0.505]` o con aristas `> 0.025`).
- **Desfase de API en `transformers 5.x`:** el módulo de acondicionamiento `DINOv3ViTModel` había renombrado `rope_embeddings` a `rotary_emb`, exigiendo un adaptador de extracción de características en tiempo de ejecución.
- **Horneado PBR 2K estable:** parametriza con `xatlas` en Python (evitando *segfaults* de `cumesh.uv_unwrap`), rasteriza en GPU con `nvdiffrast`, muestrea el volumen de atributos con `grid_sample_3d`, rescata texels muertos en bordes de vóxeles mediante `cKDTree` y rellena márgenes con `cv2.inpaint(..., INPAINT_TELEA)`.

El resultado ([05_trellis2_raw_blender.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/05_trellis2_raw_blender.png)) tenía una fidelidad visual extraordinaria (**`88.508` caras** orientadas tras soldar costuras), pero seguía siendo una **estatua sólida sin huesos, con los brazos caídos a ~45 grados y la cara fusionada bajo la barba**.

---

## 5. Los 6 Obstáculos Técnicos al Convertir la Estatua en NPC y Sus Soluciones Matemáticas

Cada uno de estos seis problemas apareció al intentar llevar la malla de `TRELLIS.2` a un personaje vivo dentro de *Fallout 4*. Todos están reproducidos numéricamente en [laboratorio_npc_3d_santa_claus.py](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/laboratorio_npc_3d_santa_claus.py).

| # | Trampa Semántica Descubierta | Causa Raíz Real en el Motor / Geometría | Fundamento O'Reilly | Solución Determinista Aplicada |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Creer que se puede retopologizar o decimar la cabeza personalizada manteniendo diálogo | El sistema `.tri` indexa vértices por posición ordinal exacta; cambiar un vértice rompe el *lip-sync* | **Jason Osipa** (*Stop Staring*) · **Jason Gregory** (*Game Engine Architecture*) | Preservar `MaleHeadHuman` con **`1.696`** vértices intactos, retraer mandíbula `-2.0 u` (`z < -1.2`) y empaquetar `00000821.NIF` |
| **2** | Asumir que `normals_make_consistent` orienta bien una malla `TRELLIS.2` tras soldar | Las mallas generadas tienen **doble pared**; el cálculo topológico de volumen invierte parches exteriores y borrar caras ocluidas abre agujeros | **Matt Pharr et al.** (*Physically Based Rendering*) · **Akenine-Möller et al.** (*Real-Time Rendering*) | Reorientar por **balance de cielo abierto con 42 rayos Fibonacci** (`n_open_neg > n_open_pos`), **3 pasadas** de consenso local y `SLSF2_Double_Sided` |
| **3** | Decimar el traje completo para ahorrar triángulos o exportarlo en un solo `BSTriShape` | `DECIMATE` colapsa las dos paredes entre sí sacando triángulos negros interiores; un solo bloque roza el límite **`uint16` (`65.535`)** | **Jason Gregory** (*Game Engine Architecture*) | **Cero decimación** en el traje; dividir en **`Z = 61.0`**: `SantaSuitUpper:0` (`29.341` v) y `SantaSuitLower:0` (`35.044` v) |
| **4** | Asignar un único punto UV repetido a caras rellenadas o usar normales OpenGL crudas | Con $dU = dV = 0$, el determinante UV es cero y la tangente **MikkTSpace** colapsa a **negro puro**; OpenGL `+Y` invierte relieves en DirectX `-Y` | **Akenine-Möller et al.** (*Real-Time Rendering*) | Micro-cuadrado UV **`0.0015`** ($\det = 2.25 \times 10^{-6} > 0$), relleno **Voronoi** (`distance_transform_edt`) y conversión DirectX `Y_dx = 255 - Y_ogl` |
| **5** | Transferir pesos de un abrigo vanilla directamente sobre la pose de `TRELLIS.2` | Los brazos de IA cuelgan y los vanilla están en reposo `Bip01`; un `z_floor` lineal recorta dedos y los huesos `*_skin`/`Cloth_*` duplican `MWGT` | **Fletcher Dunn** (*3D Math Primer*) · **Michael Dunsky** · **Tina O'Hailey** · **Oliver Villar** | **`ArmAlign`** cuaterniónico (`rotation_difference`) + `z_floor` continuo (`84 -> 48`), **`SKIN_TO_CORE`** (top 4 huesos) + **`MWGT=(0,0,0.78)`** |
| **6** | Equipar el traje sobre slots estándar esperando que oculte el cuerpo vanilla | Sin los bits `34 + 35` (`0x30`), el juego dibuja `NakedHands` delante de las mangas y guantes | **Jason Gregory** (*Game Engine Architecture*) | `NEY_ARMA_AbrigoSanta` `BOD2 = 0x40000038` y `NEY_ARMO_AbrigoSanta` `BOD2 = 0x0000F838`; gorro `BOD2 = 0x00000001` |

### 5.1 Anatomía Matemática de las Cuatro Operaciones Críticas

1. **Balance de cielo abierto con 42 rayos Fibonacci (solución al dilema de doble pared):**  
   Para cada polígono con centro $\mathbf{c}$ y normal $\mathbf{n}$, lanzamos 42 direcciones de Fibonacci $\mathbf{d}_k$ sobre la esfera unitaria desde $\mathbf{c} + 0.03\,\mathbf{n}$ (lado positivo) y $\mathbf{c} - 0.03\,\mathbf{n}$ (lado negativo) contra el árbol **BVH** (*Bounding Volume Hierarchy*, Pharr et al.). Si los rayos libres hacia el cielo superan a los del lado supuesto exterior ($n_{\text{open}}^{-} > n_{\text{open}}^{+}$ y $n_{\text{open}}^{-} \ge 2$), invertimos la normal de esa cara sin borrar jamás ni un solo polígono.

2. **Tangente MikkTSpace y micro-cuadrado UV no degenerado:**  
   Para cada triángulo con vértices UV $(u_i, v_i)$, el cálculo de la base tangente en espacio textura (Akenine-Möller et al.) depende del determinante:
   $$\Delta_{\text{UV}} = (u_1 - u_0)(v_2 - v_0) - (u_2 - u_0)(v_1 - v_0)$$
   Cuando un script asigna la misma coordenada `(0.5, 0.5)` a los tres vértices de un forro interno o parche, $\Delta_{\text{UV}} = 0$, la inversión de matriz colapsa y el shader renderiza un punto negro puro. Desplazar el bucle en un micro-cuadrado de lado `0.0015` garantiza $\Delta_{\text{UV}} = 2.25 \times 10^{-6} > 0$, produciendo una tangente válida y un albedo limpio.

3. **Alineación cuaterniónica de brazos (`ArmAlign`) y *Linear Blend Skinning* limpio:**  
   Usando cuaterniones de rotación mínima entre vectores unitarios $\mathbf{q} = \text{rotation\_difference}(\hat{\mathbf{u}}_{\text{trellis}}, \hat{\mathbf{u}}_{\text{fo4}})$ (Fletcher Dunn), rotamos antebrazo y brazo hacia la pose de reposo exacta de `vtsalesman_m.nif` con un umbral vertical suave `z_floor` que desciende de `84.0` a `48.0` entre $|X| = 22$ y $25.5$ para no amputar los dedos. Luego cada vértice deformado obedece la mezcla lineal estándar (Michael Dunsky):
   $$\mathbf{v}' = \sum_{j=1}^{K \le 4} w_j \, \mathbf{M}_j \, \mathbf{v}, \qquad \sum_{j=1}^{K} w_j = 1$$
   tras purgar todo hueso `*_skin`, `Belly_skin` y `Cloth_*` mediante el mapa `SKIN_TO_CORE` y aislar los árboles `KDTree` por extremidad para evitar que un brazo herede pesos de la cadera.

4. **Cirugía de sellado facial y craneal (`00000821.NIF` + `SantaHat.nif`):**  
   Para que la cabeza animada `MaleHeadHuman` (`1.696` vértices) no asome por la barba ni deje rendijas hacia el cielo, aplicamos cuatro guardas geométricas combinadas: (a) clasificación por color y coordenadas conservando labios rosados en la barba sin filtro `is_red` en `112.0 \le Z < \text{mustache\_top}$, (b) suelo bucal `Y >= 7.65`, (c) holgura radial BVH positiva seguida de `shrinkwrap_rim_seal` solo en el perímetro de apertura, y (d) exclusión de la oreja izquierda en el gorro (`X <= -9.2`), inserción del casquete elipsoidal `bm_liner` **después** del *shrinkwrap* y retracción al `50 %` de la nuca `MaleHeadHumanRearTEMP` (`244` vértices) por encima de `Z = 116.5`.

---

## 6. Telemetría Real Auditada Sobre los Binarios Definitivos (`.NIF` y `.esp`)

Al ejecutar [laboratorio_npc_3d_santa_claus.py](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/laboratorio_npc_3d_santa_claus.py) directamente en lectura binaria sobre los artefactos finales de `NavidadEnElYermo.esp` (y tras validar la lámina de 6 puertas [06_iter4_fo4_rig_6gates.png](file:///c:/proyectos_python/DesarrolloCursos/video_npc_3d_personalizado_santa_claus/evidencias_visuales/06_iter4_fo4_rig_6gates.png) y la partida viva en Fallout 4), la telemetría confirma:

| Archivo Binario Auditado | Tamaño | Subformas (`BSTriShape`) | Vértices / Triángulos | Huesos | Invariante Crítica Verificada |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **`SantaSuitM.nif`** | `2.525.927 B` | `SantaSuitUpper:0` | `29.341` / `36.626` | `16` (`Bip01`) | `< 65.535`, `0 *_skin`/`Cloth_*`, `DoubleSided` |
| **`SantaSuitM.nif`** | *(mismo)* | `SantaSuitLower:0` | `35.044` / `40.045` | `10` (`Bip01`) | Partición limpia en `Z = 61.0` (`64.385` v totales) |
| **`SantaHat.nif`** | `401.826 B` | `SantaHat:0` / `SantaBeard:0` / `SantaEyebrows:0` | `7.798` / `2.437` / `160` | `1` (`HEAD`) | Cero calva trasera, `DoubleSided = True` |
| **`00000821.NIF`** | `131.203 B` | `MaleHeadHuman` (+ 8 auxiliares ojos/boca/nuca) | **`1.696`** / `3.231` | `3` | Paridad 1:1 con `BaseMaleHead.tri`, ojos `EyeBlue.dds` |

* **Validación `HandCheck` tras pose de reposo:** distancia media a `Arm_Hand.L = 5.55 u` y `Arm_Hand.R = 5.81 u` (ambas por debajo del umbral `6.0 u`), eliminando el fallo real de mangas/guantes colgando detrás de las manos vanilla.
* **Empaquetado final verificado:** `NavidadEnElYermo.esp` (`856` registros, `HEDR v1.0`), `Main.ba2` (`404` archivos `GNRL v1`) y `Textures.ba2` (`18` `.dds` en `DX10 v1`), 100 % compatible con `1.10.163` y *Next-Gen/AE* sin depender de Creation Club.

---

## 7. Lista de Verificación Transferible para Futuros NPCs Personalizados

La gran lección de Santa Claus es que **el arte 3D y la ingeniería de motores deben diseñarse como un único flujo verificable**:

1. **Audita licencias antes del primer polígono:** descarta cualquier generador o librería incompatible con tu modelo de distribución abierta.
2. **Separa las responsabilidades del actor:** cabeza animable (`.tri`), accesorios craneales (`HEAD`), cuerpo y vestuario (`Bip01`) con sus bits de equipamiento (`BOD2`).
3. **Nunca decimes ni remalles topologías con *morph targets*:** esculpe en copia alta, proyecta sin alterar índices y valida `len(verts)` contra la plantilla base.
4. **En mallas generadas por IA de doble pared, sustituye heurísticas ciegas por geometría robusta:** 42 rayos de cielo abierto en lugar de recálculo topológico de volumen, corte limpio en vez de decimación destructiva y área UV positiva mínima para MikkTSpace.
5. **Audita en multipose antes de abrir el juego:** valida *idle*, retrato cercano 3/4, perfil, espalda, caminar y sentarse con el `.NIF` ya exportado y reimportado; nunca confíes solo en la escena de trabajo previa a la exportación.

---

## 8. Bibliografía Oficial O'Reilly Learning (`oreilly` MCP)

1. **Jason Gregory** — [*Game Engine Architecture, 3rd Edition*](https://learning.oreilly.com/library/view/-/9781351974271/?orm_source=mcp) (`urn:orm:book:9781351974271`) — Esqueletos, *bind pose*, *skinning* (límite 4 influencias), *morph targets* y equipamiento modular.
2. **Tomas Akenine-Möller, Eric Haines & Naty Hoffman** — [*Real-Time Rendering, 4th Edition*](https://learning.oreilly.com/library/view/-/9781351816144/?orm_source=mcp) (`urn:orm:book:9781351816144`) — Espacio tangente MikkTSpace, normales DirectX vs OpenGL, *double-sided*, *alpha hair cards*, `BC1`/`BC5` y *gutter padding*.
3. **Matt Pharr, Wenzel Jakob & Greg Humphreys** — [*Physically Based Rendering, 3rd Edition*](https://learning.oreilly.com/library/view/-/9780128007099/?orm_source=mcp) (`urn:orm:book:9780128007099`) — Materiales PBR y estructuras de aceleración BVH para trazado de rayos.
4. **Fletcher Dunn** — [*3D Math Primer for Graphics and Game Development, 2nd Edition*](https://learning.oreilly.com/library/view/-/9781439869819/?orm_source=mcp) (`urn:orm:book:9781439869819`) — Cuaterniones, matrices y conversión entre sistemas de coordenadas.
5. **Michael Dunsky** — [*Mastering C++ Game Animation Programming*](https://learning.oreilly.com/library/view/-/9781835881927/?orm_source=mcp) (`urn:orm:book:9781835881927`) — *Linear Blend Skinning* y *retargeting* inverso de poses.
6. **Jason Osipa** — [*Stop Staring: Facial Modeling and Animation Done Right, 3rd Edition*](https://learning.oreilly.com/library/view/-/9780470609903/?orm_source=mcp) (`urn:orm:book:9780470609903`) — Topología facial fija y *lip-sync* sobre mallas base.
7. **Tina O'Hailey** — [*Rig it Right! Maya Animation Rigging Concepts*](https://learning.oreilly.com/library/view/-/9780240820798/?orm_source=mcp) (`urn:orm:book:9780240820798`) — Jerarquías limpias de *rigging* y control de deformaciones sin artefactos.
8. **Oliver Villar** — [*Learning Blender: A Hands-On Guide to Creating 3D Animated Characters, 2nd Edition*](https://learning.oreilly.com/library/view/-/9780134665184/?orm_source=mcp) (`urn:orm:book:9780134665184`) — Pintado de pesos, *UV unwrapping* y flujo completo de personajes en Blender.
9. **Isabel Lupiani** — [*Procedural Content Generation for Games: Automate 3D Asset and Environment Creation with Blender Python and Geometry Nodes*](https://learning.oreilly.com/library/view/-/9798868817878/?orm_source=mcp) (`urn:orm:book:9798868817878`) — Automatización *headless* con Blender Python (`bpy`, `bmesh`).
10. **Chip Huyen** — [*AI Engineering*](https://learning.oreilly.com/library/view/-/9781098166298/?orm_source=mcp) (`urn:orm:book:9781098166298`) & **Chris Fregly** — [*AI Systems Performance Engineering*](https://learning.oreilly.com/library/view/-/9798341627772/?orm_source=mcp) (`urn:orm:book:9798341627772`) — Ingeniería de tuberías deterministas e inferencia GPU sobre modelos generativos.
11. **Andrew M. St. Laurent** — [*Understanding Open Source and Free Software Licensing*](https://learning.oreilly.com/library/view/-/0596005814/?orm_source=mcp) (`urn:orm:book:0596005814`) & **Van Lindberg** — [*Intellectual Property and Open Source*](https://learning.oreilly.com/library/view/-/9780596517960/?orm_source=mcp) (`urn:orm:book:9780596517960`) — Auditoría de licencias abiertas y compatibilidad legal de redistribución.
