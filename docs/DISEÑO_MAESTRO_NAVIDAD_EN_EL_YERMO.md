# Diseño Maestro — «Navidad en el Yermo» (`NavidadEnElYermo.esp`)

> **Documento Vivo de Diseño (Fuente Única de Verdad).** Todo el guion, diseño de personajes, escenografía vanilla, arquitectura `.esp`, máquina de estados Papyrus y reparto de voces se diseña y verifica aquí antes de compilar registros o producir audio. Se desarrolla primero íntegramente en **Español (`ES`)** y con datos desacoplados para su futura localización al **Inglés (`EN`)** en `english_version/`.

---

## 1. Ficha Técnica, Compatibilidad y Estándares del Repositorio

| Campo | Especificación Obligatoria |
| :--- | :--- |
| **Plugin principal** | `NavidadEnElYermo.esp` (prefijo interno de EDIDs: `NEY_`) |
| **Dependencia maestra única** | `Fallout4.esm` (**0 Creation Club / Creations**, **0 DLCs**, **0 dependencias externas**) |
| **Compatibilidad de motor** | Universal **`1.10.163` + Next-Gen / Anniversary** |
| **Licencia y permisos** | **100 % Open Permissions** (modificación, uso de activos y redistribución libre con atribución en `CREDITS.md`) |
| **Cabecera binaria `.esp`** | **`HEDR v1.0`** con todos los FormIDs propios **`>= 0x000800`** |
| **Empaquetado `.ba2`** | **`Versión 1`** (`GNRL` con extensiones en minúsculas `b'bgsm'`/`b'fuz'` y `flags=0x00100100`, más `DX10 v1` si hubiera texturas), jamás `v7`/`v8` |
| **Idioma inicial y localización** | Español (`ES`) con módulo de datos desacoplado (`ney_data_es.py` en fase de compilación) y futura versión `EN` en `english_version/` |
| **Tono y jugabilidad** | **Aventura no violenta, serena y esperanzadora** (100 % completable sin combates ni bajas obligatorias) |

### 1.1 Estándares Técnicos Obligatorios (`Mods_Fallout`)
1. **Arranque limpio en partidas vivas (`FO4-EP-007`):** El controlador de `NEY_MainQuest` comprobará `If !NEY_MainQuest.IsRunning() -> NEY_MainQuest.Start()` en `OnPlayerLoadGame()` y `OnInit()` antes de llamar a `SetStage()`, garantizando que la aventura arranque igual en partidas nuevas y partidas ya avanzadas (`.fos`).
2. **Coherencia `GREE` / `SCEN` y `TIQS` (`FO4-EP-006`):** Toda escena de transición de etapa marcará `TIQS` como **End-Only** `(0xFFFF, stg)` para no cortar el audio ni bloquear diálogos posteriores. Los NPCs clave conservarán sus alias tras concluir cada fase para mantener respuestas contextuales.
3. **Identidad visual única de cada `NPC_` (`FO4-EP-002`):** Todos los personajes nuevos (Clara, Santa, Tomás, Mateo, etc.) llevarán plantilla facial propia de `Fallout4.esm` (`FTST`, `PNAM`, `HCLF`, `FMRS` diferenciados) y rostro despejado. Al equipar ropa por script en partidas vivas, se añadirá y equipará la prenda nueva antes de retirar la antigua.
4. **Físicas Havok y colocación en exteriores (`FO4-EP-003` / `FO4-EP-004`):**
   - Todo objeto suelto sobre mesas o cajas (nota, piezas, radio, tazas, regalos) se anclará con `Motion_Keyframed` o como `STAT`/`ACTI` fijo para impedir que atraviese muebles o salga volando por Havok.
   - Cada asentamiento o campamento exterior se calculará tras escanear `LAND` de la celda exacta (`Z_ref = min_corners(LAND) - min_z_nif - sink`), verificando el eje frontal real de cada `.nif` y descartando colisiones cruzadas.
5. **Encendido limpio de Diamond City en el Gran Final:** En la Fase 3 activaremos directamente el marcador maestro vanilla **`DmndChristmasEnableMarker` (`0x0004408C`)** con `Enable(true)` cuando corresponda, **sin modificar `GameMonth` ni `GameDay`** (protegiendo Supervivencia, cultivos y cronología del jugador) y **sin sobrescribir `DmndHolidayHandlerScript.psc`** (nuestro script vigilará la entrada a `DiamondCity` para sostener el encendido mientras el jugador lo desee, con interruptor opcional para volver al estado normal).

### 1.2 FormIDs Vanilla Verificados en `Fallout4.esm`
*(Comprobados directamente sobre `Fallout4.esm` en esta sesión).*

| Categoría | Record / FormID | EditorID | Uso previsto en el mod |
| :--- | :---: | :--- | :--- |
| **Controlador Ciudad** | `REFR 0x0004408C` | `DmndChristmasEnableMarker` | Encendido navideño integral de Diamond City en la Fase 3 |
| **Árboles navideños** | `STAT 0x0008BE73` | `ChristmasTreeFull` | Árbol completo decorado (uso contenido en clímax / referencias) |
| **Árboles modestos** | `STAT 0x0008BE74` / `0x0008BE78` | `VltXmasTree01` / `VltXmasTree02` | Árbol modesto inicial del campamento de Clara (Fase 0) |
| **Guirnaldas de luces** | `STAT 0x0006533C`, `0x0006533B`, `0x0006533A`, `0x00065345` | `VltXmasLightsLine01`..`04Half` | Línea corta de luces (`04Half`) para la escena encendida de Fase 0 |
| **Puntos de luz** | `LIGH 0x0008BE85`, `0x0008BE83`, `0x00090CBE`, `0x00090CD2`, `0x00090CE1`, `0x00090CEF` | `Xmas_Red/Orange/White/Blue/Green_*_FU` | Iluminación cálida navideña activable por `EnableParent` |
| **Radioaficionado** | `ACTI 0x001E5FB6` *(modelo)* | `HamRadio.nif` | Emisor de radioaficionado que Clara y el jugador reparan en Fase 0 |
| **Lámparas y bombilla** | `ACTI 0x001346B9`, `0x00046662`, `0x000560E1` | `LightOilLampOnOffSwitch.nif`, `LightOilLampOn.nif`, `lightbulbonoff.nif` | Faroles de campamento y bombilla de encendido en el árbol |
| **Juguetes / detalles** | `ACTI 0x000F4A9B` *(modelo)* | `ToyTeddyBearClean01.nif` | Detalles de recuerdo / futuros regalos hechos a mano |
| **Abrigo de Santa (base)** | `ARMO 0x001FE1A6` | `ClothesMaxsonCoat` | Base de malla para el abrigo largo rojo carmesí con cuello de piel blanca (`NEY_ARMO_AbrigoSanta`) |
| **Levita roja (respaldo)** | `ARMO 0x00116806` | `ClothesHancocksOutfit` | Referencia secundaria / alternativa de levita roja vanilla |
| **Gafas de Santa** | `ARMO 0x001C4BE8` | `ClothesEyeGlasses` | Gafas finas redondas dejando ojos despejados para Canny / Flow |
| **Barba y color de pelo** | `HDPT 0x001ED513` / `0x001ED510`, `CLFM 0x0019EE5A` | `BigBeard21`, `BigBeard20`, `HairColor07White` | Barba tupida y cabello blanco natural para `NEY_NPC_Santa` |
| **Campana, saco y libro** | `ACTI 0x001244BA`, `CONT 0x0000000E`, `ACTI 0x000F75CD` | `Bell_Free` (`Bell_01.nif`), `LootBag` (`Sack01.NIF`), `SanctACT_PrewarBookSingle01` | Malla de la Campana de Tregua, saco de arpillera y libro abierto de *La Lista* |
| **Referencia Calm** | `MGEF 0x000644DA` | `DamageCalmPoisonEffect` | Arquetipo vanilla de efecto `Calm` para diseñar el efecto pacífico temporal de la campana |
| **Razas de reparto** | `RACE 0x000EAFB6`, `0x00013746` | `GhoulRace`, `HumanRace` | Raza necrófago no feral para Tomás y raza humana para el resto del reparto |
| **Bomba de agua y nevera** | `FURN 0x000DB83B`, `CONT 0x0022B4A2` | `WaterPump01Furn`, `Prewar_Cooler_Empty` | Bomba manual averiada de Tomás y nevera del camino (`Cooler01.nif`) para dejar agua/regalo en sigilo |
| **Juguetes y raciones** | `ACTI 0x000F4A9A`, `STAT 0x00023C3A` | `SanctACT_ToyCar` (`ToyCar_PreWar.nif`), `NoodleBowlPile` | Juguetes del taller de Mateo y raciones calientes de la tregua |
| **Diamond City (mundo/celda)** | `WRLD 0x00000F94`, `CELL 0x00000FEE` | `DiamondCity` *(mercado principal)* | Worldspace y celda principal del mercado donde residen las decoraciones navideñas |
| **Árboles de Diamond City** | `REFR 0x00070099` (`0x00070097`, `0x00070098`) | `VltXmasTree01` *(mercado)* | Árbol principal en `(1968.9, 1497.2, -1568.0)` dentro de las **68 referencias navideñas** bajo `DmndChristmasEnableMarker` (`0x0004408C`) |

---

## 2. Visión Global del Arco Completo (5 Fases)

| Fase | Título | Corazón narrativo y objetivo |
| :--- | :--- | :--- |
| **FASE 0** | **«La Llamada»** | **Clara Buci** recuerda el cuento de su madre: poner una rama, una luz y una vieja canción por la radio para que Santa Claus la oiga y le traiga muchos regalos. Tras localizar su señal en el Pip-Boy por proximidad, reparamos su radio y encendemos la luz; al principio solo hay silencio y tristeza, hasta que minutos después suena una melodía cálida respondiendo desde la colina. |
| **FASE 1** | **«El Hombre de la Lista»** | Seguimos la melodía hasta un claro tranquilo donde acaba de llegar **Nicolás (Santa)**. Está abrumado ante las ruinas: con su vieja *Lista* de 2077, casi nadie en el Yermo está limpio y teme haber llegado 210 años tarde. Nos pide demostrarle con **tres pruebas reales** que la bondad sigue viva y nos entrega la **Campana de Tregua** (herramienta pacifista). |
| **FASE 2** | **«Las Tres Chispas»** | Tres historias humanas y no violentas: **1)** *El agua del extraño* (Tomás, necrófago solitario que deja agua gratis de madrugada; entrega navideña en sigilo); **2)** *El taller de los juguetes rotos* (Mateo, viejo chatarrero que repara juguetes en silencio para niños del Yermo); **3)** *La tregua de medianoche* (Santa entra desarmado entre saqueadores hambrientos y una caravana para lograr una noche de paz sin disparos). |
| **FASE 3** | **«Navidad en Diamond City»** | Santa tacha definitivamente la columna de «malos» y convoca a Clara y al jugador en Diamond City al anochecer. Al entrar, **toda la ciudad se ilumina con `DmndChristmasEnableMarker`** (sin cambiar la fecha). Clara comprende el verdadero significado de los «muchos regalos», y Santa entrega un último regalo personal al Único Superviviente antes de desaparecer al amanecer. |

### Aclaración sobre los dos regalos del desenlace (Fase 3)
1. **El regalo para Clara Buci:** Empezó deseando que Santa trajera «muchos regalos» como en el cuento de su madre. En Diamond City recibe un objeto íntimo y sencillo reparado con el chatarrero Mateo (un detalle ligado al recuerdo de su madre, no lujo material) mientras ve toda la plaza encendida para cientos de vecinos: entiende que el mayor regalo fue **compartir la luz con toda una ciudad**.
2. **El regalo personal para el jugador (el Único Superviviente):** Al final del todo, cuando el saco ya parece vacío, Santa saca un último paquete **para ti**, reconociendo tu propia pérdida (tu familia, tu mundo de 2077) y dejándote una recompensa con sentido tanto emocional como jugable: una **carta/holocinta de Santa** con el mensaje central de la aventura y un **Farol / Estrella de Santa** desbloqueable para construir en tus asentamientos (con luz cálida propia y un pequeño bono pasivo de moral/felicidad).

---

## 3. Diseño Detallado — FASE 0: «La Llamada»

### 3.1 Personaje — Clara Buci (`NEY_NPC_ClaraBuci`)

- **Edad y perfil:** Joven de ~21 años, voz serena pero algo cansada, con una mezcla muy creíble de pragmatismo de superviviente y apego por el único cuento luminoso que le dejó su madre antes de morir.
- **Por qué encaja en el tono de Fallout:** No es ingenua ni infantil de caricatura; sabe perfectamente que en el Yermo la gente pasa hambre y miedo. Precisamente por eso siente vergüenza de admitir que sigue guardando la cinta y la historia de su madre: sabe que en Diamond City se reirían de ella, pero necesita comprobar aunque sea una vez si había algo de verdad en aquella promesa.
- **Biblia visual (`CHARACTER_BIBLE`):**
  - **Rostro:** Plantilla facial única femenina de `Fallout4.esm`, rostro limpio y despejado (sin máscaras, cascos ni gafas oscuras) con expresión cálida y ojos expresivos.
  - **Cabello:** Media melena recogida o peinado práctico natural (tono castaño oscuro / cálido).
  - **Vestuario (`NEY_OTFT_Clara`):** Prenda civil abrigada de superviviente de `Fallout4.esm` (abrigo/chaqueta de cuero o ropa de viajera abrigada, sin armadura militar ni armas pesadas a la vista; en todo caso un simple cuchillo o nada, coherente con el tono pacífico).
- **Perfil de voz (`ES` para ElevenLabs):** Mujer joven adulta (20–24 años), español peninsular neutro y natural, timbre cálido y cercano, dicción clara sin exageración teatral; capaz de sonar tímida al contar el cuento, ilusionada al encender la luz y sinceramente abatida cuando nadie responde al principio.

### 3.2 Escenario y Coordenadas Verificadas (`Fallout4.esm`) — «El Mirador de Clara Buci»

- **Emplazamiento exacto de FASE 0 (verificado sobre `LAND` y referencias de `Fallout4.esm`):**
  - **Celda exterior:** `(-8, -5)` (`0x0000E4AD`, `Wilderness`), loma tranquila al norte de *Chestnut Hillock Reservoir* y al oeste/noroeste de *Diamond City*.
  - **Coordenadas maestras del campamento:** **`XYZ = (-30720.0, -18176.0, 1032.0)`**.
  - **Métricas de seguridad y terreno:** Pendiente suave de **`40 u`** en un parche `5x5`, **`454 u` libres** sin ningún `REFR` vanilla alrededor y a **`> 2.500 u`** de cualquier actor (`ACHR`) vanilla del juego base, permitiendo al jugador llegar desde nivel 1 en un ambiente sereno y sin sobresaltos de combate.
- **Reserva de enlace geográfico para FASE 1 («El Claro del Invierno» — llegada de Santa):**
  - **Celda exterior:** `(-10, -3)` (`0x0000E46D`, `Wilderness`).
  - **Coordenadas reservadas:** **`XYZ = (-37888.0, -11264.0, 1456.0)`** (`607 u` libres sin ningún `REFR`, pendiente suave **`32 u`**, a **`> 5.000 u`** de cualquier actor vanilla y a exactamente **`9.958 u`** cuesta arriba respecto al Mirador de Clara).
- **Composición física del campamento de Clara:**
  - Un pequeño refugio improvisado (techo de lona/chapa modesto, un catre, hoguera pequeña con cazuela) sobre la terraza nivelada en `(-30720.0, -18176.0, 1032.0)`.
  - Una mesa de madera con el **transmisor de radioaficionado averiado (`NEY_ACTI_ClaraRadio`)** basado en `HamRadio.nif` y la nota del cuento apoyada encima (bloqueada con Havok estático `Motion_Keyframed`).
  - Junto al borde del campamento, un **pequeño árbol navideño apagado (`NEY_STAT_ClaraTree`)** (`VltXmasTree01` / `VltXmasTree02`) con un casquillo/portalámparas vacío listo para activarse.
- **Arquitectura de dos estados (`EnableParent` propio):**
  - **Estado A — Inicio (Apagado):** Árbol sin luces activas, radio emitiendo con chisporroteo débil intermitente, iluminación discreta de campamento.
  - **Estado B — Ritual encendido (`NEY_F0_LitEnableMarker.Enable(true)`):** Al reparar la radio y activar la luz del árbol, se encienden suavemente la guirnalda corta (`VltXmasLightsLine04Half`), puntos de luz cálida (`Xmas_Orange_tight_FU`, `Xmas_White_tight_FU`) y el farol de aceite (`LightOilLampOn.nif`).

### 3.3 Objetos Clave y Mecánica de Rastreo de Señal (`NEY_SignalTrackerScript`)

#### Rastreo por Proximidad en Pip-Boy (Patrón `MQ205SignalStrengthScript.psc`)
En lugar de mostrar una flecha directa fría desde el minuto uno, la Fase 0 arranca con una **mecánica de rastreo radiofónico no violento** al estilo de *Cazador / Cazado* (*Hunter/Hunted*) o *La Patrulla Perdida*:

1. **Señal de Fase 0 — `104.7 MHz` (`NEY_RadioClaraFreq` — *«Señal invernal débil»*):**
   - Al cargar el mod en cualquier partida viva, el jugador capta una emisión entrecortada de Clara Buci probando su transmisor roto.
   - Al sintonizar `104.7 MHz` en la Commonwealth exterior, `NEY_SignalTrackerScript` calcula en bucle la distancia real `Game.GetPlayer().GetDistance(Transmisor)` frente a `fMaxDistance = 24000.0` (cubriendo todo el entorno de Diamond City / centro-oeste).
   - Muestra notificaciones de proximidad (`Señal invernal: XX %`) con cadencia progresiva según te acercas (`3.0 s` lejos -> `1.8 s` media distancia -> `1.0 s` cerca) y mensajes cortos de orientación (*«Señal muy débil entre la estática»* -> *«La transmisión de Clara gana nitidez hacia el noroeste»* -> *«Señal al 90 %: alguien emite muy cerca»*).
2. **Señal Puente Fase 0 → Fase 1 — `106.3 MHz` (`NEY_RadioSantaFreq` — *«Melodía del Norte»*):**
   - Al dispararse `Stage 40`, arranca un segundo rastreador con `fMaxDistance = 16000.0` centrado en `(-37888.0, -11264.0, 1456.0)`.
   - Como el Claro de Santa está a exactamente **`9.958 u`** del Mirador de Clara, al sintonizarla en el propio campamento marca **`~38 %`** (`(16000 - 9958) / 16000`), guiando paso a paso al jugador cuesta arriba hasta alcanzar el **100 %** ante Santa.

#### Inventario y Activadores de FASE 0

| EDID | Tipo | Nombre visible | Función narrativa y mecánica |
| :--- | :--- | :--- | :--- |
| `NEY_NOTE_CuentoMadre` | `BOOK` (Nota) | *«El cuento del hombre de rojo»* | Nota manuscrita gastada con las instrucciones exactas que la madre contaba a Clara: *«Una rama que no pierda el color, una luz en la noche más fría y nuestra canción viajando por el aire. Así sabrá encontrarte aunque el mundo entero esté a oscuras.»* |
| `NEY_HOLO_NanaInvierno` | `NOTE` (Holocinta) | *«Cinta de mamá para Clara»* | Holocinta con un **mensaje hablado emotivo de su madre dirigido directamente a Clara**, seguido de una melodía navideña cálida generada con **Suno / ElevenLabs** (inspirada en *Noche de Paz*, Dominio Público). |
| `NEY_MISC_ValvulaTransmisor` | `MISC` | *«Válvula de transmisión intacta»* | Pieza de repuesto cercana (en una caja de herramientas / vehículo oxidado junto al sendero cercano, sin enemigos) para arreglar el transmisor `HamRadio`. |
| `NEY_MISC_BombillaColor` | `MISC` | *«Bombilla cálida de adorno»* | Vieja bombilla resistente encontrada en un buzón o caseta abandonada a pocos metros del campamento para que el árbol vuelva a dar luz. |
| `NEY_ACTI_ClaraRadio` | `ACTI` | *«Radioaficionado de Clara»* | Activador interactivo en mesa. Acepta la reparación (con la válvula **o** mediante prueba de Inteligencia `>= 4` sin gastar pieza adicional) y posteriormente emite la holocinta `NEY_HOLO_NanaInvierno` al aire. |
| `NEY_ACTI_ClaraTreeLight` | `ACTI` | *«Árbol de la madre de Clara»* | Activador sobre el árbol. Coloca la bombilla y enciende `NEY_F0_LitEnableMarker` con fundido suave. |

*(Nota de diseño: permitir tanto localizar las dos piezas en exploración pacífica guiada como reparar la radio por Inteligencia mantiene el ritmo fluido y 100 % libre de combates obligatorios).*

### 3.4 Máquina de Estados (`NEY_MainQuest` — Stages `0` a `40`)

| Stage | Nombre interno | Disparador | Comportamiento, objetivos y escenas |
| :---: | :--- | :--- | :--- |
| **`0`** | `F0_GanchoInicial` | `OnPlayerLoadGame()` / `OnInit()` | Arranca la quest de forma segura en cualquier partida. El jugador recibe el aviso de una nueva emisión en **`104.7 MHz` (*Señal invernal débil*)**. -> Objetivo: *«Sintoniza la Señal invernal débil (104.7 MHz) y localiza su origen»*. `NEY_SignalTrackerScript` guía por porcentaje de proximidad hasta `(-30720.0, -18176.0, 1032.0)`. |
| **`10`** | `F0_EncuentroClara` | Al llegar al mirador y hablar con `NEY_NPC_ClaraBuci` | Clara te recibe con cautela amable (sin hostilidad). Te explica el cuento que le contaba su madre de niña: si encendía una luz bajo una rama verde y hacía sonar su vieja canción por la radio, Santa Claus la oiría desde el otro lado del mundo y le traería muchos regalos. Puedes responder con empatía, curiosidad o escepticismo respetuoso. -> Objetivos: *«Consigue una válvula de transmisión y una bombilla cálida»* (o repara la radio directamente si tienes Inteligencia `>= 4`). |
| **`20`** | `F0_PrepararRitual` | Al reparar la radio y/o colocar la bombilla en el árbol | El jugador coloca la bombilla en el árbol (`NEY_ACTI_ClaraTreeLight` -> se enciende `NEY_F0_LitEnableMarker`) e introduce la holocinta `NEY_HOLO_NanaInvierno` en el radioaficionado (`NEY_ACTI_ClaraRadio`). |
| **`30`** | `F0_SilencioYDecepcion` | Justo al activar la emisión con el árbol encendido | **Escena clave (`NEY_Scene_F0_Emision`):** Suena por el altavoz la voz emotiva de la madre seguida de la melodía cálida mientras las luces del árbol brillan sobre la mesa. Clara escucha conteniendo la respiración. Cuando la melodía termina, solo queda **estática vacía**. Nadie responde. Clara agacha la cabeza, suspira con tristeza digna reconociendo que los demás tenían razón y se sienta junto al fuego. -> Objetivo opcional: *«Habla con Clara antes de marcharte»*. |
| **`40`** | `F0_LaRespuesta` | Timer automático (`8–10 s` tras terminar `Stage 30`, o al alejarse ~25 m) | **El giro mágico de cierre de Fase 0:** Cuando parece que la llamada cayó en el vacío, el Pip-Boy detecta una **segunda señal limpia y cálida en `106.3 MHz` (*Melodía del Norte*)** que responde a la canción desde las colinas al noroeste (arrancando al **~38 %** en el campamento). Clara levanta la mirada incrédula si estás junto a ella. -> **Objetivo puente hacia FASE 1:** *«Sintoniza Melodía del Norte (106.3 MHz) y sigue la señal hasta el 100 %»*. |

### 3.5 Borrador del Guion y Libreto — FASE 0 («La Llamada»)

> *Textos listos para revisión de tono antes de generar los maestros `.wav` en ElevenLabs / Suno y pasar al diseño de la FASE 1.*

#### A) Transmisión de prueba en `104.7 MHz` (`Stage 0`, en bucle con estática suave)
- **Clara Buci *(por radio, entrecortada)*:** «¿Hola? ¿Hay alguien en esta frecuencia? No… no es ninguna llamada de socorro, disculpad si asusté a alguien. Soy Clara, estoy en el viejo mirador al noroeste de Diamond City. Solo intento poner en marcha un transmisor viejo y me falta una válvula que no se haya fundido… Si alguien me oye cerca y tiene un minuto, por favor, pasaros. No tengo chapas de sobra, pero puedo compartir algo de comida caliente junto al fuego.»

#### B) Diálogo inicial con Clara Buci (`Stage 10`)
- **Saludo de Clara (`GREE`):** «Ey… despacio, no llevo armas. ¿De verdad me oíste por esa chatarra? Pensaba que el transmisor ni siquiera salía de la colina. Soy Clara… Clara Buci. Ven, acércate un momento al fuego.»
- **Jugador *(Opciones)*:**
  1. *(Empática)* «Tu señal llegaba débil pero clara. ¿Para qué necesitas reparar la radio?»
  2. *(Curiosa)* «Veo un árbol seco ahí al lado… ¿qué estás preparando aquí arriba?»
  3. *(Pragmática)* «Si no es una emergencia, ¿qué buscas exactamente?»
- **Respuesta de Clara (el cuento de su madre):**
  > «Suena absurdo dicho en voz alta, lo sé. Si alguien de Diamond City me oyera pensaría que he tragado demasiada radiación… Cuando yo era pequeña, antes de que mi madre se pusiera enferma, me sentaba sobre sus rodillas las noches de invierno y me contaba un cuento del mundo antiguo. Decía que existía un hombre vestido de rojo que viajaba por la noche más fría del año. Y me hacía prometerle una cosa: *"Clara, si alguna vez el invierno se vuelve demasiado oscuro, busca una rama que no pierda su color, enciende una luz para que no se pierda y haz sonar nuestra canción por la radio. Si lo haces con fe, Santa Claus te oirá desde el otro lado del mundo y vendrá a traerte muchos regalos."*
  >
  > Llevo años guardando esta cinta suya. No espero milagros… solo quería encender la luz una sola vez, escucharla entera sin estática y comprobar si alguien al otro lado seguía recordando qué era la Navidad. ¿Me echas una mano a conseguir una válvula intacta y una bombilla que funcione?»

#### C) Guion íntegro de la Holocinta de la Madre (`NEY_HOLO_NanaInvierno`)
- **Voz de la madre de Clara *(grabación cálida, algo gastada por los años, con leve crujido de cinta)*:**
  > «Hola, mi pequeña Clara… Si estás escuchando esto de noche, quiero que sepas que no tienes por qué tener miedo de la oscuridad. Sé que este mundo ya no es el que me hubiera gustado dejarte; a veces la gente olvida cómo mirar hacia arriba cuando solo lucha por llegar a mañana. Pero nunca dejes que el frío de ahí fuera te vuelva el corazón de piedra. Enciende una luz pequeña aunque creas que nadie la ve, pon nuestra canción… y recuerda que mientras quede una sola persona capaz de esperar algo bueno, la Navidad no ha muerto del todo. Feliz Navidad, cariño… escucha.»
- *(Pausa de 1 segundo → entra suave la melodía navideña de Suno / ElevenLabs con aire nostálgico de caja de música y radio antigua).*

#### D) Escena del Silencio y La Respuesta (`Stage 30` → `Stage 40`)
- **Al terminar la holocinta en la radio y quedar solo estática (`Stage 30`):**
  - **Clara Buci *(en voz baja, conteniendo el nudo en la garganta)*:** «…Se acabó. Solo ruido. Ya lo sabía… todos tenían razón, en este mundo nadie escucha canciones por la radio. Al menos… al menos la luz quedó bonita un rato. Gracias por no reírte de mí, de verdad. Voy a sentarme un momento.»
- **8–10 segundos después, al saltar la señal `106.3 MHz` (*Melodía del Norte*) (`Stage 40`):**
  - **Clara Buci *(levantándose despacio, mirando su propio altavoz y hacia las colinas del noroeste)*:** «Espera… ¿eso sale de tu Pip-Boy? No es mi cinta… alguien está contestando con la misma melodía desde lo alto de la loma. ¡Alguien nos ha oído!»

---

## 4. Diseño Detallado — FASE 1: «El Hombre de la Lista»

### 4.1 Personaje — Nicolás / Santa (`NEY_NPC_Santa`)

- **Psicología y aura intacta:** Nicolás no es una parodia cómica, un loco del Yermo con gorro de plástico ni un vigilante armado. Conserva intacta la dignidad, la calidez y la serenidad de Santa Claus, pero atraviesa **su mayor crisis moral**: al descender tras dos siglos sin oír una llamada verdadera, descubre un mundo roto donde la supervivencia cotidiana choca frontalmente con sus viejas normas de 2077.
- **Ambigüedad poética al estilo *Fallout*:** Nunca rompe el tono explicando mecánicas de fantasía ni negándose a sí mismo. Si el protagonista le pregunta directamente *«¿De verdad eres Santa Claus?»*, responde con calma enigmática que cuando alguien enciende una luz en la noche más oscura del mundo, alguien tiene que acudir a ella.
- **Comportamiento pacifista absoluto:** **Cero armas equipadas** en `OTFT` e inventario, marcado como `Essential` y asignado a una facción pacífica propia (`NEY_SantaPeaceFaction`) para que nunca inicie agresiones y jamás rompa la coherencia moral de su papel.
- **Biblia visual (`CHARACTER_BIBLE`):**
  - **Rostro:** Plantilla facial madura masculina única de `Fallout4.esm` (rostro despejado, arrugas serenas, cejas blancas y mirada cálida).
  - **Barba y cabello:** `BigBeard21` (`0x001ED513`, respaldo `BigBeard20` `0x001ED510`) y peinado maduro limpio teñidos con `HairColor07White` (`0x0019EE5A`).
  - **Gafas:** `ClothesEyeGlasses` (`0x001C4BE8`) de montura fina redonda, manteniendo los ojos completamente visibles para planos cercanos y Canny / Flow.
  - **Vestuario (`NEY_ARMO_AbrigoSanta`):** Abrigo largo de invierno con cuello de piel, construido sobre la malla sólida de `ClothesMaxsonCoat` (`0x001FE1A6`) con retextura PBR propia (`.bgsm`/`.dds` en `BA2 v1` con extensiones en minúsculas): paño **rojo carmesí profundo desgastado por los viajes** y cuello/ribetes en **piel color marfil cálido**, evitando el rojo plástico chillón.
- **Perfil de voz (`ES` para ElevenLabs):** Barítono maduro (60–70 años), timbre grave, cálido y algo cansado, dicción pausada y humana (referencia emocional cercana al tono sobrio de *Klaus*), huyendo por completo del «¡JO JO JO!» artificial de centro comercial.

### 4.2 Escenario — «El Claro del Invierno» (`Cell (-10, -3)`, `0x0000E46D`)

- **Coordenadas exactas verificadas en `Fallout4.esm`:**
  - **Celda exterior:** `(-10, -3)` (`0x0000E46D`, `Wilderness`), loma tranquila al noroeste de Chestnut Hillock Reservoir.
  - **Coordenadas maestras:** **`XYZ = (-37888.0, -11264.0, 1456.0)`**.
  - **Métricas de terreno y seguridad:** **`607 u` libres** sin ningún `REFR` vanilla alrededor, pendiente suave de **`32 u`**, a **`> 5.000 u`** de cualquier actor (`ACHR`) vanilla y a exactamente **`9.958 u`** cuesta arriba desde el Mirador de Clara Buci.
- **Activación limpia (`NEY_F1_CampEnableMarker`):**
  - Todo el campamento de Santa nace marcado como `Initially Disabled` bajo un único `EnableParent` (`NEY_F1_CampEnableMarker`).
  - Solo se habilita automáticamente al dispararse **`Stage 40`** (cuando salta la *Melodía del Norte* en `106.3 MHz`), impidiendo que el jugador encuentre a Santa por casualidad antes de completar la Fase 0.
- **Composición física sobria y creíble:**
  - **Hoguera encendida** en el centro del claro rodeada de piedras y un tocón/asiento donde Nicolás repasa su libro.
  - **Carro / trineo modesto cubierto con lona:** Estructura de carro/carga de madera semitapada bajo lonas viejas y faroles (`LightOilLampOn.nif` + luz puntual cálida `Xmas_Orange_tight_FU`), evocando su viaje sin romper la verosimilitud visual del Yermo.
  - **Saco de arpillera (`CONT 0x0000000E`, `Sack01.NIF`):** Apoyado junto al asiento de Santa, atado y aún lleno porque cree que no puede repartir nada.
  - **Mesa de campaña:** Con **La Lista abierta (`NEY_ACTI_LibroLista`)** bloqueada con `Motion_Keyframed` (Havok estático, `FO4-EP-003`) y un pequeño transmisor emitiendo la *Melodía del Norte* (`106.3 MHz`).

### 4.3 Objetos Clave y Diseño Técnico de la Campana de Tregua

| EDID | Tipo | Nombre visible | Función narrativa y técnica |
| :--- | :--- | :--- | :--- |
| `NEY_ACTI_LibroLista` | `ACTI` | *«La Lista del Yermo»* | Basado en `SanctACT_PrewarBookSingle01` (`PrewarBookSingle01ACT.nif`), fijo sobre la mesa. Al examinarlo muestra el contraste entre los viejos registros de 2077 (*«Boston, 24 de diciembre de 2076»*) y las páginas recientes de 2287 llenas de tachones y dudas de Nicolás. |
| `NEY_NOTE_AnotacionesSanta` | `BOOK` (Nota) | *«Anotaciones de Nicolás»* | Nota que te entrega Santa con las tres pistas o señales tenues que necesita comprender antes del amanecer (guía narrativa hacia las Tres Chispas de la Fase 2). |
| `NEY_ITEM_CampanaTregua` | `MISC` / `ALCH` reutilizable | *«Campana de Tregua»* | Basada en `Bell_01.nif` (`ACTI 0x001244BA`). Objeto no violento asignable a favoritos que el jugador conserva durante la aventura. |

#### Diseño Técnico Seguro de la Campana de Tregua (`NEY_CampanaTreguaScript`)
- **Activación y feedback:** Al usar la campana (desde inventario o acceso rápido), se reproduce un **tañido cálido y nítido de campana de bronce** (`NEY_SND_CampanaTregua`) acompañado de un destello suave dorado/cálido discreto.
- **Efecto pacífico temporal (`20 s`, radio `900 u`):**
  - Dispara un hechizo de área (`SPEL`) con un `MGEF` propio basado en el arquetipo `Calm` vanilla (referencia `0x000644DA`, **sin veneno, sin daño y sin marcar al jugador como agresor**).
  - Afecta a actores hostiles cercanos durante **`20 segundos`**, deteniendo el combate y permitiendo hablar, auxiliar, dejar un regalo en sigilo o retirarse sin disparar.
  - **Enfriamiento (`45 s`):** Controlado por tiempo real en Papyrus para evitar abusos infinitos.
  - **Integridad de partida (`.fos`):** Jamás modifica de forma permanente `Aggression` ni las facciones del actor en el `.fos`; al terminar los `20 s`, los actores recuperan su comportamiento natural si el jugador sigue provocándolos o invade su zona.

### 4.4 Máquina de Estados (`NEY_MainQuest` — Stages `50` a `80`)

| Stage | Nombre interno | Disparador | Comportamiento, objetivos y escenas |
| :---: | :--- | :--- | :--- |
| **`50`** | `F1_RastreoColina` | Tras saltar `Stage 40` y sintonizar `106.3 MHz` | El jugador sigue la **Melodía del Norte (`106.3 MHz`)** desde el **`~38 %`** en el Mirador de Clara hasta el **`100 %`** en `(-37888.0, -11264.0, 1456.0)`. Al entrar a `< 600 u` del Claro del Invierno, las notificaciones de porcentaje se apagan suavemente para dejar protagonismo al fuego y a la figura de Nicolás. |
| **`60`** | `F1_EncuentroSanta` | Al llegar al Claro del Invierno (`< 450 u`) o hablar con `NEY_NPC_Santa` | Diálogo principal con Nicolás. Descubre por qué bajó al Yermo al oír la canción de Clara y confiesa su crisis ante *La Lista*: en 2077 era fácil juzgar, pero en 2287 todos han robado o luchado para sobrevivir. El jugador puede responder desde el realismo duro del Yermo, la compasión o la esperanza. |
| **`70`** | `F1_EntregaCampanaYLista` | Al aceptar ayudar a Santa al final de la conversación de `Stage 60` | Santa te confía la **`Campana de Tregua` (`NEY_ITEM_CampanaTregua`)** y sus **`Anotaciones de Nicolás` (`NEY_NOTE_AnotacionesSanta`)**. Permite además inspeccionar opcionalmente `NEY_ACTI_LibroLista` sobre la mesa antes de partir y comentar con él la escena. |
| **`80`** | `F1_PuenteTresChispas` | Al concluir la entrega (`TIQS` End-Only `(0xFFFF, 80)` / cierre de diálogo) | Arranca el bloque de la **FASE 2 («Las Tres Chispas»)** con los tres objetivos paralelos de investigación no violenta. **Santa permanece en el Claro del Invierno** como campamento base donde regresar tras cada historia para contarle lo visto, fabricar cada regalo artesanal y ver cómo cambia su visión del Yermo. |

### 4.5 Borrador del Guion y Libreto — FASE 1 («El Hombre de la Lista»)

> *Textos listos para revisión de tono antes de pasar a la FASE 2 («Las Tres Chispas»).*

#### A) Primer saludo junto a la hoguera (`Stage 60`, `GREE`)
- **Nicolás / Santa *(sentado junto al fuego con el libro abierto; al oír tus pasos alza la vista sin alarma y con voz grave y serena)*:** «Puedes guardar el arma si llevas una, viajero. Aquí arriba no hay nada que merezca una bala… Solo un viejo mirando el mapa de un mundo que ya no reconoce. Acércate al fuego; hace demasiado frío fuera para quedarse en las sombras.»

#### B) Respuesta a «¿De verdad eres Santa Claus?»
- **Jugador:** «Espera… ese abrigo, esa barba, la melodía de la radio… ¿Quién eres exactamente? ¿De verdad eres Santa Claus?»
- **Nicolás *(con una sonrisa cansada pero luminosa)*:** «En doscientos años me han llamado de muchas maneras: cuento de invierno, superstición, fantasma del norte… Yo prefiero decirlo de un modo más sencillo: mientras alguien en mitad de la oscuridad encienda una luz pequeña y cante para un extraño esperando que el mundo vuelva a ser bueno, alguien tiene que acudir a responderle. Oí la canción de esa muchacha desde el otro lado de la noche… y bajé.»

#### C) Monólogo central — El dilema de *La Lista* ante el Yermo
- **Jugador:** «Si bajaste por Clara, ¿por qué te quedaste aquí arriba mirando el libro? Pareces… derrotado.»
- **Nicolás *(pasa despacio las páginas amarillentas de La Lista, mirando las ruinas de Boston a lo lejos)*:**
  > «Mira estas páginas. Antes… en 2076, todo cabía en dos columnas limpias: quién cuidaba de los suyos y quién hacía daño por egoísmo. Era fácil ser bueno cuando las casas tenían techo, los grifos daban agua limpia y ningún niño tenía que mirar detrás de una esquina antes de dormir.
  >
  > Luego bajé aquí… y abrí el libro. He visto chicos robar latas oxidadas para no morir de hambre. He visto madres apretar el gatillo temblando para proteger una choza de chapa. Tú mismo habrás tenido que mancharte las manos más veces de las que quisieras recordar solo para llegar vivo hasta esta hoguera. Si aplico mis viejas reglas… tengo que tachar a todo este mundo. Y mi saco sigue cerrado aquí a mi lado, porque no sé si vine doscientos años tarde… o si la bondad desapareció con el viejo mundo.»

#### D) Encargo de las Tres Chispas y entrega de la *Campana de Tregua* (`Stage 70` → `80`)
- **Jugador *(Opciones)*:**
  1. *(Esperanzadora)* «La gente aquí sobrevive como puede, pero todavía queda bondad en los rincones que nadie mira.»
  2. *(Realista)* «No somos santos, Nicolás. Si buscas perfección en el Yermo, vuelve por donde viniste.»
  3. *(Pragmática)* «Dime qué necesitas comprobar antes de cerrar ese libro.»
- **Nicolás:**
  > «No busco perfección; en un lugar tan roto como este, pedir perfección sería una crueldad. Solo necesito saber si todavía queda alguien capaz de dar algo cuando apenas tiene para sí mismo. No puedo pasearme por sus caminos sin levantar sospechas, pero tú conoces estas ruinas.
  >
  > Toma esta campana. No sirve para herir a nadie; su único propósito es recordar, durante unos segundos, que incluso bajo miedo se puede bajar la guardia y hablar sin sangre. Busca tres pequeñas historias que he sentido flotar entre las cenizas… y vuelve a contármelas junto al fuego. Si me demuestras que el Yermo todavía sabe guardar una chispa, abriremos el saco juntos.»

---

## 5. Diseño Detallado — FASE 2: «Las Tres Chispas»

### 5.1 Estructura y Orden de Juego

- **Paralelismo libre (Chispas 1 y 2):** Al activarse **`Stage 80`**, se habilitan simultáneamente **Chispa 1 (*El agua del extraño*)** y **Chispa 2 (*El taller de los juguetes rotos*)** mediante objetivos paralelos y dos banderas independientes en `NEY_MainQuestScript` (`bChispa1Done` y `bChispa2Done`), permitiendo al jugador explorar ambas historias en el orden que prefiera.
- **Clímax secuencial (Chispa 3):** Al completar tanto `bChispa1Done` como `bChispa2Done` y regresar con Nicolás al Claro del Invierno (`Stage 180`), se desbloquea **Chispa 3 (*La tregua de medianoche*)**. Por primera vez, **Santa abandona su campamento y acude en persona, completamente desarmado**, al paso donde dos bandos están a punto de matarse.
- **Arco geográfico natural:** Las coordenadas elegidas forman un recorrido fluido y seguro: desde el Claro de Santa (`(-10, -3)`) hacia el oeste a Tomás (`(-12, -3)`), bajando a Mateo (`(-13, -4)`), regresando con Santa y avanzando por el paso elevado del suroeste (`(-9, -10)`) que mira ya hacia **Diamond City**.

---

### 5.2 Chispa 1 — «El agua del extraño» *(Generosidad en la escasez)*

- **Ubicación verificada (`Fallout4.esm`):**
  - **Celda exterior:** `(-12, -3)` (`0x0000E46F`, `Wilderness`, al oeste del Claro del Invierno y al sur de *Oberland Station*).
  - **Coordenadas maestras:** **`XYZ = (-46336.0, -10240.0, 2056.0)`** (`717 u` libres sin `REFR` vanilla, pendiente suave `40 u`, a `4.627 u` del actor vanilla más cercano y a `8.510 u` de Santa).
- **Personaje — Tomás (`NEY_NPC_Tomas`):**
  - **Perfil y raza:** Necrófago viejo no feral (`GhoulRace 0x000EAFB6`), plantilla facial única, rostro despejado sin máscara, vestimenta humilde de colono vanilla.
  - **Personalidad y voz (`ES`):** Voz rasposa pero amable, pausada y humilde. No busca protagonismo ni lástima: simplemente asume que su aspecto asusta a la gente y prefiere hacer el bien sin que nadie tenga que mirarlo.
- **Escenografía y hallazgo (`Obj 100 → 130`):**
  - Junto al sendero de acceso hay una **nevera portátil prebélica (`NEY_CONT_NeveraCamino`**, basada en `Prewar_Cooler_Empty 0x0022B4A2`) con dos botellas de agua purificada y una nota clavada (`NEY_NOTE_CartelAgua`: *«Coge solo si lo necesitas»*).
  - A unos pasos, en una chabola sencilla sobre la terraza natural, vive Tomás junto a una **bomba de agua manual averiada (`NEY_ACTI_BombaTomas`**, sobre `WaterPump01Furn 0x000DB83B`).
- **Desarrollo 100 % no violento:**
  1. Al hablar con Tomás (`Stage 100`), al principio intenta disimular y disculparse por si su aspecto incomoda. Confiesa que llena la nevera antes del amanecer porque sabe lo duro que es cruzar el Yermo con sed, y admite que su bomba manual lleva días rota y se está privando de su propia reserva para no dejar la nevera vacía.
  2. El jugador repara la bomba manual (`NEY_ACTI_BombaTomas` con chatarra común —acero/engranajes o chequeo de Inteligencia `>= 4`—) y avisa a Tomás (`Stage 110`).
  3. Regresas al Claro del Invierno (`Stage 120`): le cuentas la historia a Nicolás. Santa saca de su saco el **primer regalo artesanal (`NEY_MISC_RegaloTomas` — *«Bufanda y termo grabados»*)** acompañado de la nota *«Para alguien que nunca pidió las gracias»*.
  4. **Entrega en sigilo navideño (`Stage 130`):** Vuelves al sendero de Tomás y depositas el regalo dentro de la propia nevera del camino (`NEY_CONT_NeveraCamino`) sin interrumpirle ni pedirle nada a cambio —devolviéndole exactamente el mismo anonimato generoso que él practica—. Si te acercas después, Tomás ya lleva la bufanda puesta (o la comenta conmovido junto a la bomba funcionando).
- **Lección de Santa:** *«Antes era fácil compartir cuando sobraba de todo. Dar cuando apenas tienes para ti… eso vale mil veces más.»*

---

### 5.3 Chispa 2 — «El taller de los juguetes rotos» *(Memoria, belleza e imaginación)*

- **Ubicación verificada (`Fallout4.esm`):**
  - **Celda exterior:** `(-13, -4)` (`0x0000E491`, `Wilderness`, loma serena al suroeste de Tomás).
  - **Coordenadas maestras:** **`XYZ = (-51200.0, -15872.0, 2464.0)`** (`554 u` libres sin `REFR` vanilla, pendiente `32 u`, a `4.119 u` de cualquier actor vanilla).
- **Personaje — Mateo (`NEY_NPC_Mateo`):**
  - **Perfil y raza:** Anciano chatarrero y antiguo relojero aficionado (`HumanRace 0x00013746`), rostro despejado con expresión cálida y algo nostálgica, delantal o ropa de taller vanilla.
  - **Personalidad y voz (`ES`):** Voz serena, artesanal y algo soñadora. Cree que si los niños del Yermo solo ven óxido y miedo, olvidarán para qué sirve seguir reconstruyendo nada.
- **Escenografía y hallazgo (`Obj 140 → 170`):**
  - Un pequeño cobertizo de madera muy ordenado lleno de luces de trabajo cálidas y estanterías con juguetes reparados y anclados con `Motion_Keyframed` (`ToyTeddyBearClean01.nif 0x000F4A9B`, `ToyCar_PreWar.nif 0x000F4A9A`, bloques de madera).
  - Sobre su banco descansa una **pequeña caja de música de estrellas (`NEY_MISC_CajaMusicaClara`)** casi terminada pero muda porque le falta un resorte de cuerda fino.
- **Desarrollo no violento y conexión directa con Clara Buci:**
  1. Mateo te explica que por las noches repara juguetes rotos que nadie paga y los deja cerca de caravanas y asentamientos para que algún niño sonría al encontrarlos (`Stage 140`). Te pide ayuda para recuperar un **mecanismo de cuerda intacto (`NEY_MISC_MecanismoCuerda`)** en un viejo vehículo/caja oxidada en un radio cercano tranquilo (cero combate obligatorio).
  2. Entregas el mecanismo a Mateo (`Stage 150`), quien ajusta los últimos engranajes en directo mientras comprueba que la cajita ya vuelve a sonar (`Stage 160`).
  3. Al llevar la noticia (y la pieza) de vuelta con Nicolás al Claro del Invierno (`Stage 170`), Santa reconoce la melodía y sonríe con ternura: **esa caja de música será el regalo perfecto para Clara Buci en el desenlace de Diamond City**, demostrando que alguien en el Yermo ya estaba guardando vivo el sueño de su madre sin saberlo.
- **Lección de Santa:** *«Sobrevivir mantiene vivo el cuerpo, pero solo proteger algo hermoso mantiene viva el alma.»*

---

### 5.4 Chispa 3 — «La tregua de medianoche» *(El perdón y el valor de no apretar el gatillo)*

- **Ubicación verificada (`Fallout4.esm`):**
  - **Celda exterior:** `(-9, -10)` (`0x0000E553`, `Wilderness`, paso elevado tranquilo al suroeste de *Diamond City*, en la ruta natural hacia el estadio).
  - **Coordenadas maestras:** **`XYZ = (-33280.0, -38144.0, 2704.0)`** (`483 u` libres sin `REFR` vanilla, pendiente `32 u`, a `2.776 u` de actores vanilla y a `15.790 u` al oeste de *Diamond City*).
- **Activación limpia y aislamiento estricto de facciones (`FO4-EP-001`):**
  - Toda la escena nace `Initially Disabled` bajo `NEY_F2C3_TruceEnableMarker` y se activa únicamente al entrar en **`Stage 180`** (tras completar Chispas 1 y 2).
  - Dos facciones propias aisladas —`NEY_TruceRaiderFaction` (**Caleb** + 2 compañeros hambrientos, uno sentado con fiebre junto a un bidón apagado) y `NEY_TruceCaravanFaction` (**Marta**, mercader, + 1 escolta herido junto a su carro)— arrancan en estado **tenso pero `Neutral`**, manteniendo posiciones enfrentadas por paquete AI para **no dispararse solos** antes de que lleguen Santa y el jugador.
- **Santa entra en escena (`Stage 190 → 210`):**
  - Al partir del Claro del Invierno (`Stage 180`), Nicolás te entrega provisiones y medicinas de su saco (`NEY_MISC_ProvisionesSanta`) y avanza contigo hasta el paso elevado (`NEY_NPC_Santa` con paquete de viaje/espera en tierra de nadie, siempre desarmado y protegido con `Essential`).
  - Nicolás camina despacio hasta plantarse en medio de ambos grupos sosteniendo solo su farol encendido. Su calma descoloca por completo a Caleb y detiene el dedo sobre el gatillo.
- **Tres vías 100 % pacíficas de resolución (`Stage 200`):**
  1. **Compartir del saco de Santa:** Entregas `NEY_MISC_ProvisionesSanta` (raciones calientes y medicinas para el compañero enfermo de Caleb) -> Caleb baja el rifle incrédulo ante un gesto gratuito sin trampa.
  2. **Mediación empática / Carisma:** Hablas con Marta y con Caleb para negociar el paso seguro de la caravana a Diamond City a cambio de compartir alimentos y tregua hasta el alba.
  3. **Tañer la Campana de Tregua (`NEY_ITEM_CampanaTregua`):** Si la tensión sube durante el careo y uno de los hombres de Caleb amaga con abrir fuego, usar la campana apacigua los ánimos en el acto y abre la salida pacífica sin una sola baja.
- **Salvaguarda anti-bloqueo:** Si el jugador abre fuego por decisión propia, Santa jamás empuña un arma ni colabora en el combate; la misión sigue siendo completable sin atascos, pero marca `bTreguaPura = false` (tono más amargo en la despedida), reservando el triunfo pleno de la historia para **`bTreguaPura = true`**.
- **Desenlace de la escena (`Stage 210 → 220`):**
  - Ambos bandos guardan las armas y se sientan alrededor del fuego compartido (`NoodleBowlPile 0x00023C3A`, luz cálida encendida).
  - Nicolás abre *La Lista* junto a la hoguera, **tacha por completo la columna de «malos»** y te convoca a ti y a Clara Buci en **Diamond City** al caer la noche para el último milagro (`Stage 230` — inicio de **FASE 3**).

---

### 5.5 Máquina de Estados Resumen (`NEY_MainQuest` — Stages `100` a `220`)

| Stage / Bandera | Nombre interno | Disparador | Comportamiento y objetivos |
| :---: | :--- | :--- | :--- |
| **`100`–`130`** *(paralela)* | `F2_Chispa1_Tomas` | Tras `Stage 80` (`bChispa1Done`) | Descubrir la nevera en `(-46336.0, -10240.0, 2056.0)` -> hablar con Tomás -> reparar `WaterPump01Furn` -> contar a Santa y recoger `NEY_MISC_RegaloTomas` -> depositarlo en sigilo en `NEY_CONT_NeveraCamino` (`bChispa1Done = true`). |
| **`140`–`170`** *(paralela)* | `F2_Chispa2_Mateo` | Tras `Stage 80` (`bChispa2Done`) | Visitar el taller en `(-51200.0, -15872.0, 2464.0)` -> escuchar a Mateo -> recuperar `NEY_MISC_MecanismoCuerda` -> reparar `NEY_MISC_CajaMusicaClara` -> informar a Santa (`bChispa2Done = true`). |
| **`180`** | `F2_DesbloqueoChispa3` | Al regresar con Santa con `bChispa1Done && bChispa2Done` | Santa recoge su saco, habilita `NEY_F2C3_TruceEnableMarker`, entrega `NEY_MISC_ProvisionesSanta` y parte hacia el paso elevado del suroeste `(-33280.0, -38144.0, 2704.0)`. |
| **`190`** | `F2_EncuentroTregua` | Al aproximarse al paso elevado | Escena automática: Nicolás avanza desarmado con su farol hasta tierra de nadie entre **Caleb** y **Marta**, frenando el tiroteo inminente. |
| **`200`** | `F2_MediacionPaz` | Inicio del diálogo de mediación | Tres vías pacíficas disponibles (provisiones de Santa, Carisma/empatía entre Caleb y Marta, o Campana de Tregua). |
| **`210`** | `F2_FuegoCompartido` | Al resolverse la tregua | Saqueadores y caravana bajan las armas alrededor del mismo fuego (`TIQS` End-Only `(0xFFFF, 210)`). |
| **`220`** | `F2_TacharLista` | Diálogo final de FASE 2 con Nicolás | Santa tacha la columna de «malos» en *La Lista*, te encarga avisar a Clara Buci y cita a ambos en Diamond City -> puente directo a **FASE 3 (`Stage 230`)**. |

---

### 5.6 Borrador del Guion y Libreto — FASE 2 («Las Tres Chispas»)

#### A) Chispa 1 — Tomás junto a su chabola (`Stage 100`)
- **Tomás *(dándose media vuelta despacio, manteniendo distancia por costumbre)*:** «No te acerques demasiado si te impresiona la cara… Sé lo que parezco a la luz de la tarde. ¿Venías por el agua de la nevera? Coge lo que necesites, de verdad, pero la bomba lleva dos días atascada y hoy solo pude llenar un par de botellas… con lo que tenía guardado para mí.»
- **Jugador *(Empático)*:** «No me asustas, Tomás. Y vengo a preguntarte por qué haces esto para extraños que ni siquiera saben tu nombre.»
- **Tomás:** «Porque alguien tiene que dejar algo limpio en el camino, aunque sea un necrófago viejo al que nadie quiere mirar a la cara. Si no tienen sed hoy, quizá mañana tampoco disparen tan rápido.»

#### B) Chispa 2 — Mateo en su taller (`Stage 140`)
- **Mateo *(limpiando con cuidado una rueda dentada diminuta bajo la lámpara)*:** «La gente entra aquí esperando encontrar munición o escopetas… y se ríe cuando ve ositos cosidos y coches sin óxido. Pero tú mira bien: un chico que aprende a cuidar un juguete recuerda que el mundo no nació roto. Solo me falta un resorte sano para terminar esta caja de música. Es antigua… suena a invierno de antes de la guerra.»

#### C) Chispa 3 — Nicolás en tierra de nadie frente a Caleb y Marta (`Stage 190 → 200`)
- **Caleb *(apuntando nervioso, con la voz rota por el hambre y el agotamiento)*:** «¡Ni un paso más, viejo! ¿Qué clase de trampa es esta? ¿Quién sale a caminar entre rifles con un abrigo rojo y un farol?»
- **Nicolás / Santa *(sin detenerse del todo, alzando ambas manos vacías con calma absoluta)*:** «Alguien que no trae nada que puedas quitarle a tiros, hijo. Tu compañero tiene fiebre y tus hombres tiemblan antes por hambre que por rabia. Y la mujer del carro solo intenta llegar viva antes de que cierre la noche.»
- **Marta *(desconfiada, sujetando su escopeta)*:** «¡Son saqueadores! Si bajamos la guardia nos abrirán el carro en cuanto oscurezca.»
- **Nicolás:** «No os pido que seáis hermanos mañana. Solo os pido una noche sin sangre. Tengo comida caliente y medicinas en este saco para ambos bandos. Bajad los hierros hasta el amanecer… y demostradle a este viejo cansado que todavía sabéis qué se siente al dormir sin miedo.»

#### D) Cierre de la Fase 2 — Santa tacha *La Lista* (`Stage 220`)
- **Nicolás *(alrededor del fuego compartido, saca La Lista, coge un lápiz gastado y traza una raya firme sobre toda la columna derecha)*:**
  > «Se acabó. Mira esto: aquí antes ponía *"malos"*. ¿Cómo voy a llamar malo a quien solo intentaba aguantar una noche más sin rendirse? Tomás daba lo poco que tenía; Mateo protegía la belleza entre la chatarra; y esta noche dos enemigos han compartido el pan sin apretar el gatillo.
  >
  > Ya no queda nadie en esa columna. Ven conmigo… aún me queda fuerza para un último milagro antes de que salga el sol. Busca a Clara Buci y venid esta noche a **Diamond City**.»

---

## 6. Diseño Detallado — Gran Final (Fase 3 / Acto IV): «Navidad en Diamond City»

### 6.1 Encendido Seguro de las 68 Decoraciones de Diamond City (`NEY_DiamondCityHolidayBridge`)

- **Activación limpia sin tocar el calendario:** Al cruzar las puertas de `DiamondCity` (`WRLD 0x00000F94`) en **`Stage 240`**, el puente `NEY_DiamondCityHolidayBridge` aguarda **`0.5 s`** (para ejecutarse siempre después de `DmndHolidayHandlerScript.OnLoad()`) y llama a `DmndChristmasEnableMarker.Enable(true)` (referencia `0x0004408C`).
- **Resultado visual instantáneo:** Se encienden con fundido suave las **68 referencias navideñas vanilla** oficiales (3 árboles —`0x00070099`, `0x00070097`, `0x00070098`— más 65 guirnaldas de luces y puntos de color por todo el mercado), **sin modificar jamás `GameMonth` ni `GameDay`**, sin tocar *Precombines/Previs* y sin sobrescribir el script original de Bethesda.
- **Persistencia y control del jugador (`NEY_ACTI_FarolNavidadDC`):** En cada carga o visita posterior a Diamond City, si `bDiamondCityChristmasActive == true`, el puente mantiene encendidas las 68 decoraciones automáticamente. Junto al árbol principal del mercado `(1968.9, 1497.2, -1568.0)` queda instalado discretamente **`NEY_ACTI_FarolNavidadDC` (*«Farol de Nicolás»*)**, que permite al jugador encender o apagar el ambiente navideño de Diamond City cuando lo desee tras acabar la misión.

### 6.2 Escenografía del Reencuentro en el Mercado (`CELL 0x00000FEE`, `Z = -1568.0`)

- **Punto focal exacto:** El **árbol navideño principal del mercado** (`REFR 0x00070099`, **`XYZ = (1968.9, 1497.2, -1568.0)`**), posicionando la escena de forma compacta en su perímetro inmediato para dejar completamente despejados los accesos a *Power Noodles*, los taburetes y las rutas de patrulla de los guardias y vecinos vanilla.
- **Reparto presente en la noche del desenlace (`NEY_F3_DCFinaleEnableMarker`):**
  - **Nicolás / Santa (`NEY_NPC_Santa`)** y **Clara Buci (`NEY_NPC_ClaraBuci`)** junto al árbol principal.
  - **Tomás (`NEY_NPC_Tomas`)**, luciendo su nueva bufanda y observando con sonrisa tranquila desde un borde discreto de la plaza sin interrumpir a nadie.
  - **Mateo (`NEY_NPC_Mateo`)** a pocos pasos, contemplando la plaza iluminada.
  - **Nota anónima de Caleb (`NEY_NOTE_CartaCaleb`):** Apoyada junto a la base del árbol únicamente si **`bTreguaPura == true`**, agradeciendo sin firma aquella noche de paz y confirmando que dejaron pasar la caravana al alba.

### 6.3 Máquina de Estados del Gran Final (`NEY_MainQuest` — Stages `230` a `300`)

| Stage | Nombre interno | Disparador | Comportamiento, objetivos y recompensas |
| :---: | :--- | :--- | :--- |
| **`230`** | `F3_AvisarClara` | Al completar `Stage 220` | Regresas al Mirador de Clara Buci (o activas su radio) para avisarle de que alguien sí escuchó su canción y darle cita en **Diamond City** al anochecer. Se habilita `NEY_F3_DCFinaleEnableMarker` sin obligar a escoltar a Clara por todo el mapa. |
| **`240`** | `F3_EntradaMilagroDC` | Al entrar en `DiamondCity` (`0x00000F94`) | `NEY_DiamondCityHolidayBridge` activa **`DmndChristmasEnableMarker.Enable(true)`** encendiendo las 68 decoraciones vanilla mientras suena el acorde cálido de cierre (`NEY_SND_MilagroDC`). Objetivo: *«Acércate al árbol del mercado con Nicolás y Clara»*. |
| **`250`** | `F3_RegaloParaClara` | Al acercarse al árbol (`0x00070099`) o iniciar diálogo | **Escena del primer regalo:** Nicolás entrega a Clara Buci la **Caja de Música de Estrellas (`NEY_MISC_CajaMusicaClara`)** reparada junto a Mateo. Al oír la melodía frente a cientos de luces en el mercado, Clara comprende por fin qué eran «los muchos regalos» del cuento de su madre (`TIQS` End-Only `(0xFFFF, 250)`). |
| **`260`** | `F3_UltimoRegaloJugador` | Justo tras cerrarse la escena de Clara | **El último paquete del saco (para el Único Superviviente):** Nicolás aparta unos pasos al protagonista para una conversación íntima que reconoce su pérdida (su mundo y su familia de 2077), con un matiz respetuoso según **`bTreguaPura`**. Entrega las recompensas finales:<br>• **`NEY_HOLO_DespedidaSanta`** (*«Para cuando vuelva el frío»*, holocinta de despedida).<br>• **`NEY_COBJ_FarolEsperanza`** (*«Farol de la Esperanza de Nicolás»*, construible en el Taller de Asentamientos con luz cálida y **`+5` de Felicidad**).<br>• Conservación permanente de **`NEY_ITEM_CampanaTregua`** y desbloqueo de **`NEY_ACTI_FarolNavidadDC`** para controlar las luces de la ciudad. |
| **`280` → `300`** | `F3_DespedidaYLegado` | Al salir de Diamond City y volver más tarde (o tras avanzar el día) | **`NEY_NPC_Santa` desaparece sin dejar rastro** (preservando intacto su misterio poético). Bajo el árbol queda una nota sencilla (**`NEY_NOTE_DespedidaArbol`**) junto al Farol de Nicolás. `CompleteQuest()` en `Stage 300`, manteniendo los alias de **Clara Buci, Tomás y Mateo** (`FO4-EP-006`) para conservar diálogos cálidos de epílogo. |

### 6.4 Borrador del Guion y Libreto — Gran Final en Diamond City

#### A) Clara Buci recibiendo la caja de música frente al árbol (`Stage 250`)
- **Clara Buci *(mirando alrededor boquiabierta bajo las guirnaldas de colores del mercado)*:** «No… no puede ser. ¡Mira el estadio, mira todas estas luces! Pensaba que nadie nos había oído allá arriba…»
- **Nicolás / Santa *(tendiéndole la pequeña caja de música reparada por Mateo)*:** «Tu madre te enseñó bien, Clara. Toma… creo que esta melodía te pertenece desde hace mucho tiempo.»
- **Clara Buci *(abre la tapa; la caja suena nítida mientras sonríe con lágrimas en los ojos)*:** «Es… es nuestra canción. De niña pensaba que "muchos regalos" quería decir montañas de paquetes para mí sola. Pero míralos a todos… has traído la Navidad a toda una ciudad.»

#### B) Discurso final de Nicolás al Único Superviviente (`Stage 260`)
- **Nicolás / Santa *(mete la mano en el saco ahora casi vacío y saca un último paquete sencillo con una holocinta y un pequeño farol de latón)*:**
  > «Todos creen que ya no queda nada dentro… pero faltabas tú. No he olvidado de dónde vienes, viajero. Sé que viste caer tu mundo entero en una sola mañana, que perdiste a quienes más querías y que despertaste en una tierra donde cada día exige una armadura más gruesa para no romperse por dentro.
  >
  > *(Variante si `bTreguaPura == true`: "Y aun así, cuando pudiste apretar el gatillo en lo alto de aquel paso, elegiste tender la mano." / Variante si `bTreguaPura == false`: "Sé que este Yermo te ha obligado muchas veces a luchar antes de poder escuchar… pero no dejes que la costumbre del hierro decida por ti.")*
  >
  > Escúchame bien cuando vuelvan los días grises: **tener esperanza no es cerrar los ojos y fingir que no existe la oscuridad. Es ser lo bastante valiente como para encender una luz pequeña dentro de ella**, aunque solo dure una noche. Guarda este farol… y cuando el frío apriete, recuerda esta plaza.»

#### C) Nota de despedida bajo el árbol al amanecer (`NEY_NOTE_DespedidaArbol`, `Stage 280`)
> *«Gracias por recordarme que no llegué tarde. Mientras alguien en el Yermo siga cuidando una chispa en silencio, siempre habrá un camino de vuelta a casa. — N.»*

---

## 7. Hoja de Ruta de Producción — Versión Español (`ES`)

1. **Hito 1 — Arquitectura `.esp` y Prototipo Jugable Base (`build_navidad_en_el_yermo.py` + `ney_data_es.py` + `papyrus_src/`):**
   - Construcción binaria `HEDR v1.0` (`FormID >= 0x000800`), quests, celdas/posiciones `LAND`, rastreadores `104.7 MHz` / `106.3 MHz`, Campana de Tregua, facciones aisladas de la Fase 2 y puente `DmndChristmasEnableMarker` de Diamond City.
   - Verificación integral de `Stage 0 → 300` en partida limpia (`coc`) y en partida guardada viva (`.fos`).
2. **Hito 2 — Vestuario PBR de Santa (`NEY_ARMO_AbrigoSanta`):**
   - Retextura limpia `.dds` + `.bgsm` sobre `ClothesMaxsonCoat` (`0x001FE1A6`): paño rojo carmesí desgastado con cuello de piel marfil cálido, empaquetada en `BA2 v1` (`DX10 v1` + `GNRL v1` con extensión `b'bgsm'` en minúsculas).
3. **Hito 3 — Producción de Audio de Estudio (`ES`) y Lip-Sync (`.fuz`):**
   - Diseño de las **7 voces originales** en *ElevenLabs Voice Design* (Clara Buci, Madre de Clara, Nicolás/Santa, Tomás, Mateo, Caleb y Marta) y generación de la melodía navideña de la cinta en **Suno / ElevenLabs** dentro de `assets/audio_master_es/`.
   - Compilación automática a `.lip` + `.fuz` y verificación de volumen/sincronía.
4. **Hito 4 — Auditoría QA, Empaquetado y Futuro Port `EN`:**
   - Suite de validación automática `verify_navidad_en_el_yermo.py` (cabeceras, lstrings, `BA2 v1`, Havok, colisiones y estados de misión).
   - Empaquetado final `release_nexus/` (con `CREDITS.md` y enlace a `https://videotutoriales.com/`) y posterior localización al inglés en `english_version/`.
