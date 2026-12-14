# Guión Maestro EDG (Epistemic Dialogue Graph) — «Navidad en el Yermo»

Documento de diseño y guionización completa escena por escena bajo las **5 Leyes del Grafo Epistémico de Diálogos (EDG)** ([`.agents/rules/dialogos-epistemicos-rpg.md`](.agents/rules/dialogos-epistemicos-rpg.md)) para revisar antes de modificar el binario del mod o resintetizar voces en ElevenLabs.

---

## 1. Diagnóstico de los fallos originales y solución estructural

Durante las pruebas reales en *Fallout 4* se detectaron 4 problemas críticos en el árbol de conversación anterior:
1. **Avance automático de fase (*Phase Fall-Through*) en Creation Engine:** las escenas anteriores agrupaban varios actos dentro de un mismo `SCEN` (p. ej. `PH_CLARA_INTRO` → `PH_CLARA_PREP` → `PH_CLARA_FIN`). En Creation Engine, cualquier respuesta (`n_info`) sin `TSCE` explícito hacia atrás avanza de forma natural a la fase `N+1` al terminar el diálogo, haciendo aparecer opciones de fases futuras (como preguntar por la bombilla antes de aceptar ayudar, o hablar con Nicolás en la plaza dentro de su refugio).
2. **Opciones con conocimiento futuro (*Spoilers epistémicos*):** el jugador podía nombrar a «Nicolás», «Tomás», «Mateo» o «La Lista» antes de que nadie le hubiera hablado de ellos, y los propios objetivos mostraban nombres propios antes de conocer a los personajes.
3. **Opciones ya completadas que seguían activas:** al haber un único `INFO` fijo en `PH_CLARA_PREP` o `PH_SANTA_CHISPAS`, el jugador podía volver a preguntar *"¿Dónde pongo la bombilla?"* tras haber iluminado el árbol, o elegir la 3.ª Chispa sin haber completado las dos primeras.
4. **Falta de puente narrativo creíble hacia Nicolás:** tras terminar la emisión de `104.7 MHz`, no existía una escena en la que Clara y el jugador reaccionaran con asombro realista a la respuesta en `106.3 MHz` antes de decidir salir a investigar quién emite desde las colinas al noroeste.

### Solución arquitectónica (12 `SCEN` aislados + 8 `GLOB` + `CTDA` + `PH_EXIT`)
- **Aislamiento estricto (`1 SCEN = 1 Encuentro`):** se divide el diálogo en **12 escenas `SCEN` independientes** (`0x01000862` + `0x01000883..0x0100088D`), cada una disparada exclusivamente por su `GREE`.
- **Salidas inmediatas sin fall-through (`PH_EXIT`):** en toda escena con más de un latido (*Beat*), la última fase es un **`PH_EXIT`** vacío. Toda opción de cierre o salida apunta a **`loop_phase=(N_exit, "PH_EXIT")`** (o en escenas de 1 fase útil + `PH_EXIT`, las opciones de salida saltan a `"PH_EXIT"` mientras las informativas hacen bucle sobre la propia fase `0`). Resultado: **nunca se salta involuntariamente de un Beat al siguiente**.
- **Sincronización epistémica en tiempo real (`8 GLOB` `0x01000890..0x01000897`):**

| FormID | EDID (`GLOB`) | Valores | Quién lo actualiza | Para qué sirve en `CTDA` |
| :--- | :--- | :--- | :--- | :--- |
| `0x01000890` | `NEY_Glob_ClaraRadioRepaired` | `0 / 1` | `NEY_MainQuestScript` (`NotifyRadioRepaired`) | Oculta *"¿Cómo arreglo la radio?"* cuando ya está reparada; confirma estado real al pedir ayuda |
| `0x01000891` | `NEY_Glob_ClaraTreeLit` | `0 / 1` | `NEY_MainQuestScript` (`NotifyTreeLit`) | Oculta *"¿Dónde pongo la bombilla?"* en cuanto el árbol brilla |
| `0x01000892` | `NEY_Glob_ClaraReplyHeard` | `0 / 1` | `TIQS=50` / `NEY_MainQuestScript` | Registra que el jugador habló con Clara sobre la respuesta `106.3 MHz` |
| `0x01000893` | `NEY_Glob_Chispa1State` | `0..4` | `NEY_MainQuestScript` (`Stage 100/110/120/130`) | `0`=no visto, `1`=conocido, `2`=bomba reparada, `3`=regalo dado, `4`=entregado en nevera |
| `0x01000894` | `NEY_Glob_Chispa2State` | `0..4` | `NEY_MainQuestScript` (`Stage 140/150/160/170`) | `0`=no visto, `1`=conocido, `2`=tiene mecanismo, `3`=caja reparada, `4`=contado a Nicolás |
| `0x01000895` | `NEY_Glob_ChispasDone` | `0..2` | `NEY_MainQuestScript` | Cuenta cuántas de las 2 chispas están resueltas; **bloquea** la 3.ª Chispa hasta `== 2` |
| `0x01000896` | `NEY_Glob_CalebHeard` | `0 / 1` | Beat 0 de `NEY_Scen_Caleb_Tregua` (Papyrus/Script) | Desbloquea en Marta la mención al chico con fiebre de Caleb solo tras oírlo |
| `0x01000897` | `NEY_Glob_MartaHeard` | `0 / 1` | Beat 0 de `NEY_Scen_Marta_Tregua` (Papyrus/Script) | Permite a Caleb saber que el jugador ya habló con la caravana |

- **Compuertas binarias `CTDA` verificadas en `Fallout4.esm`:**
  - `GetStage` (`fn=0x003A`), `GetGlobalValue` (`fn=0x004A`), `GetItemCount` (`fn=0x002F`, `runon=2`, `PlayerRef=0x14`).
- **Objetivos (`QUEST_OBJECTIVES_ES`) sin spoilers:**
  - `60`: *"Sintoniza «Melodía del Norte (106.3 MHz)» y sigue la señal hasta su origen en las colinas"* (sin decir "Claro del Invierno" ni "Nicolás" antes de llegar).
  - `70`: *"Habla con el desconocido junto a la hoguera"* (no *"con Nicolás"*).
  - `100`: *"Chispa 1: Sigue la pista del oeste y habla con el responsable de la nevera de agua"* (no *"Tomás"*).
  - `140`: *"Chispa 2: Visita el taller solitario al suroeste del claro"* (no *"Mateo"*).

---

## 2. Mapa Global del Grafo Epistémico (EDG)

```mermaid
flowchart TD
    S0["Radio 104.7 MHz + Escotilla Refugio"] --> C1["Escena 1: NEY_Scen_Clara_Intro (Stage < 10)<br/>Beat0 Descubrimiento -> Beat1 Historia -> Beat2 Aceptar (TIQS 10)"]
    C1 --> C2["Escena 2: NEY_Scen_Clara_Prep (Stage 10..29)<br/>Hub CTDA: RadioRepaired / TreeLit / PH_EXIT"]
    C2 -->|"Radio + Arbol + Cinta"| ST30["Stage 30: Silencio estatico (GREE 30..39)"]
    ST30 -->|"+9s Respuesta 106.3 MHz (Stage 40)"| C3["Escena 3: NEY_Scen_Clara_Respuesta (Stage 40..59)<br/>Beat0 Asombro -> Beat1 Salida esceptica (TIQS 50)"]
    C3 -->|"Seguir 106.3 MHz al Claro (Stage 60)"| N1["Escena 4: NEY_Scen_Santa_Intro (Stage 40..79)<br/>Beat0 Desconocido -> Beat1 Lista -> Beat2 Aceptar (TIQS 80)"]
    N1 -->|"Campana + Notas"| N2["Escena 5: NEY_Scen_Santa_Chispas (Stage 80..179)<br/>Hub CTDA Chispa1State / Chispa2State / ChispasDone == 2"]
    N2 --> T1["Escena 6: NEY_Scen_Tomas_Intro (Stage 80..109)<br/>Beat0 Carteles y rostro -> Beat1 Bomba (TIQS 100)"]
    N2 --> M1["Escena 7: NEY_Scen_Mateo_Intro (Stage 80..159)<br/>Beat0 Juguetes -> Beat1 Mecanismo CTDA Item >= 1 (TIQS 140/160)"]
    T1 & M1 -->|"ChispasDone == 2 -> TIQS 180"| TR["Stage 190..209: Paso elevado"]
    TR --> CA["Escena 8: NEY_Scen_Caleb_Tregua<br/>Beat0 Fiebre (CalebHeard=1) -> Beat1 Provisiones/Paz (TIQS 210)"]
    TR --> MA["Escena 9: NEY_Scen_Marta_Tregua<br/>Beat0 Miedo (MartaHeard=1) -> Beat1 Trato (CTDA CalebHeard)"]
    CA & MA -->|"Stage >= 210"| N3["Escena 10: NEY_Scen_Santa_Tregua<br/>Tachar Malos -> TIQS 220"]
    N3 --> C4["Escena 11: NEY_Scen_Clara_AvisoDC (Stage 230..234)<br/>Explicar a Nicolas y partir a DC (TIQS 235)"]
    C4 --> DC["Escena 12a/12b: Clara y Nicolas Finale DC (Stage 240..259 -> 260 -> 300)"]
```

---

## 3. Partición Completa de Saludos `GREE` en `[0, ∞)` (Ley 4)

Todos los saludos llevan `CTDA GetIsID(NPC)` y cubren **cada tramo desde `0` hasta `∞` sin huecos**:

| PNJ | Condición `GetStage` / `GLOB` | Texto de Saludo (`GREE`) | Escena y Fase destino (`TSCE` / `INTV`) | `TIQS` directo |
| :--- | :--- | :--- | :--- | :--- |
| **Clara Buci** | `>= 300` | *"Todavía miro las guirnaldas de la plaza cada noche y no me lo creo. Gracias por no reírte de un cuento viejo."* | *(Solo saludo)* | — |
| **Clara Buci** | `260..299` | *"Nicolás dice que guarda el último paquete para ti junto al árbol. Habla con él antes de que se marche."* | *(Solo saludo)* | — |
| **Clara Buci** | `240..259` | *"¡Mira todo el mercado! Nunca había visto tantas luces encendidas en Diamond City."* | `NEY_Scen_Clara_FinDC` (`0x0100088C`, fase `0`) | — |
| **Clara Buci** | `235..239` | *"Ya he recogido mis cosas. Nos vemos junto al árbol del mercado de Diamond City."* | *(Solo saludo)* | — |
| **Clara Buci** | `230..234` | *"Has vuelto... ¿Ocurre algo ahí fuera? Creía que aquella emisión se había perdido para siempre."* | `NEY_Scen_Clara_AvisoDC` (`0x0100088B`, fase `0`) | — |
| **Clara Buci** | `60..229` *(¡nuevo puente!)* | *"Ten cuidado buscando el origen de esa señal en 106.3 MHz. Aquí te esperaré por si descubres quién nos respondió."* | *(Solo saludo)* | — |
| **Clara Buci** | `40..59` *(¡nuevo puente!)* | *"¡Espera, no te muevas! ¿Estás oyendo eso en el receptor? Alguien está contestando en otra frecuencia..."* | `NEY_Scen_Clara_Respuesta` (`0x01000883`, fase `0`) | — |
| **Clara Buci** | `30..39` | *"Solo ha quedado estática al terminar la cinta... Al menos la luz del árbol quedó bonita un rato."* | *(Solo saludo)* | — |
| **Clara Buci** | `10..29` | *"Aquí seguimos. ¿Cómo va el transmisor y la luz del arbolito?"* | `NEY_Scen_Clara_Prep` (`0x01000862`, fase `0`) | — |
| **Clara Buci** | `< 10` | *"Ey... despacio, no llevo armas. ¿De verdad has seguido mi señal hasta aquí abajo? Soy Clara Buci."* | `NEY_Scen_Clara_Intro` (`0x01000884`, fase `0`) | — |
| **Nicolás** | `>= 260` | *"Guarda ese farol para cuando el frío vuelva a apretar, viajero. Nos veremos donde haga falta encender una luz."* | *(Solo saludo)* | — |
| **Nicolás** | `240..259` | *"Míralos a todos bajo las luces del mercado. Aún queda un último paquete en el saco antes de marcharme."* | `NEY_Scen_Santa_FinDC` (`0x0100088D`, fase `0`) | — |
| **Nicolás** | `220..239` | *"Te espero al caer la noche junto al árbol de Diamond City. No olvides avisar primero a Clara Buci."* | *(Solo saludo)* | — |
| **Nicolás** | `190..219` | *"Mantén la calma y tiende la mano antes que el hierro. Esta noche nadie tiene por qué sangrar aquí."* | `NEY_Scen_Santa_Tregua` (`0x0100088A`, fase `0`) | — |
| **Nicolás** | `180..189` | *"Vamos hacia el paso elevado del suroeste. Queda poco antes de que caiga la noche sobre esa caravana."* | *(Solo saludo)* | — |
| **Nicolás** | `80..179` | *"El fuego sigue encendido, viajero. ¿Qué has visto ahí fuera en la Commonwealth?"* | `NEY_Scen_Santa_Chispas` (`0x01000885`, fase `0`) | — |
| **Nicolás** | `< 80` | *"Puedes bajar el arma, viajero. Aquí arriba solo hay un viejo junto a una hoguera mirando un mapa que ya no reconoce."* | `NEY_Scen_Santa_Intro` (`0x01000863`, fase `0`) | — |
| **Tomás** | `Chispa1 == 4` *(>= 130 o GLOB)* | *"Esta bufanda y el termo aparecieron dentro de la nevera sin una nota... Gracias, sea quien sea el ángel que pasó por aquí."* | *(Solo saludo)* | — |
| **Tomás** | `110..299` *(y `Chispa1 < 4`)* | *"La bomba vuelve a sacar agua limpia como antes. Ahora ya no tendré que racionar ni una gota de la nevera."* | *(Solo saludo)* | — |
| **Tomás** | `80..109` | *"No te acerques demasiado si te impresiona la cara... Si vienes por agua de la nevera, me temo que la bomba lleva dos días rota."* | `NEY_Scen_Tomas_Intro` (`0x01000864`, fase `0`) | — |
| **Tomás** | `< 80` | *"Buenas, viajero. Si tienes sed, coge una botella de la nevera; cuando la bomba funcione volveré a llenarla."* | *(Solo saludo pacífico)* | — |
| **Mateo** | `>= 160` | *"La caja de música vuelve a sonar limpia. Dile a tu amigo del abrigo rojo que no deje de recordar esa melodía."* | *(Solo saludo)* | — |
| **Mateo** | `80..159` | *"La gente suele entrar aquí esperando munición y se queda mirando ositos cosidos y juguetes rotos. Pasa y mira."* | `NEY_Scen_Mateo_Intro` (`0x01000865`, fase `0`) | — |
| **Mateo** | `< 80` | *"Solo soy un viejo chapucero recomponiendo juguetes viejos, viajero. Ten buen camino."* | *(Solo saludo pacífico)* | — |
| **Caleb** | `>= 210` | *"Solo por esta noche, los rifles se quedan en el suelo. El chico ya está entrando en calor con esas medicinas."* | *(Solo saludo)* | — |
| **Caleb** | `< 210` | *"¡Ni un paso más! ¿Qué clase de trampa es aparecer con un viejo de abrigo rojo y las manos vacías?"* | `NEY_Scen_Caleb_Tregua` (`0x01000866`, fase `0`) | — |
| **Marta** | `>= 210` | *"Al amanecer seguiremos hacia Diamond City. Quién nos iba a decir que compartiríamos fuego con saqueadores."* | *(Solo saludo)* | — |
| **Marta** | `< 210` | *"¡Son saqueadores! Si bajamos las escopetas un solo segundo nos vaciarán la caravana antes de medianoche."* | `NEY_Scen_Marta_Tregua` (`0x01000867`, fase `0`) | — |

> *(Nota de verificación de partición `Tomás` tras `110`: en el juego real un jugador puede completar Chispa 1 antes de Chispa 2 (`Stage` sube a `120 -> 130`), o completar Chispa 2 primero (`Stage` sube a `160 -> 170`) y luego reparar la bomba de Tomás (`NotifyPumpRepaired` pone `iChispa1State = 2` sin retroceder `Stage`, quedando `Stage >= 160` aunque `Chispa1State == 2`). Por eso, en el `GREE` de Tomás usaremos `GetGlobalValue(NEY_Glob_Chispa1State)`: top `== 4` [bufanda/termo], siguiente `>= 2` [bomba arreglada], siguiente `Stage >= 80 && < 180` [`NEY_Scen_Tomas_Intro`], y fallback `< 80` o `>= 180`! Así jamás hay hueco ni desfase aunque el jugador visite a Mateo antes que a Tomás).*

---

## 4. Guión Completo Escena por Escena (`12 SCEN`)

Convención de botones en rueda de diálogo de Fallout 4:
- **Arriba (`PTOP`, Positivo):** Pregunta / Curiosidad / Profundización
- **Izquierda (`NTOP`, Negativo):** Matiz emocional / Escepticismo / Duda
- **Derecha (`NETO`, Neutral):** Decisión / Acción concreta / Compromiso
- **Abajo (`QTOP`, Pregunta/Salida):** Cierre natural (*«Ahora vuelvo»*) -> salta a `PH_EXIT`

---

### ESCENA 1 — `NEY_Scen_Clara_Intro` (`0x01000884`, `Stage < 10`)
**Contexto epistémico del jugador al entrar:** acaba de seguir la señal `104.7 MHz`, ha bajado por la escotilla a este sótano humilde y ve a una joven desconocida (Clara Buci), un radioaficionado antiguo sobre la mesa y un arbolito apagado en el rincón. **No sabe aún nada del cuento, de Santa Claus ni de qué piezas faltan.**

#### `Beat 0 — Descubrimiento (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «¿Por qué emitías?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Capté tu emisión en 104.7 MHz cerca de aquí. ¿Necesitas ayuda, o por qué transmitías desde un sótano?"*
   - **Clara:** *"Me alivia que no seas un saqueador... Llevo semanas intentando poner a punto este transmisor viejo. No es una llamada de socorro normal, buscaba algo muy concreto... una historia de cuando era niña."*
2. **`NTOP` (`RNAM`: «¿Qué es ese árbol?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Veo un árbol seco en el rincón y una mesa con cables. ¿Estás montando algún puesto aquí abajo?"*
   - **Clara:** *"Ojalá fuera tan práctico. Estoy intentando recrear un recuerdo que me dejó mi madre antes de morir. En un lugar tan oscuro como este, suena absurdo... pero necesitaba intentarlo una vez."*
3. **`NETO` (`RNAM`: «¿Vives sola aquí?») — [Bucle `-> Beat 0`]** *(Pregunta de ambiente segura sin saltar fase)*
   - **Jugador:** *"Parece un refugio tranquilo, aunque bastante escondido. ¿Llevas mucho tiempo viviendo sola aquí?"*
   - **Clara:** *"Desde que perdí a mi madre en los caminos. No tengo mucho, apenas una radio vieja, sus notas y estas cuatro paredes, pero aquí nadie me molesta."*
4. **`QTOP` (`RNAM`: «Ahora vuelvo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Solo estaba explorando la zona. Luego hablamos, Clara."*
   - **Clara:** *"Está bien... Si te quedas por aquí abajo, no toques los cables de la mesa."*

#### `Beat 1 — Historia y requisitos (phase_idx = 1)`
*(Solo alcanzable tras Beat 0; Clara ya mencionó el transmisor, el recuerdo de su madre y la historia de niña).*
1. **`PTOP` (`RNAM`: «Cuéntame esa historia.») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"¿Qué historia te contaba tu madre exactamente? Tengo curiosidad por saber qué buscas con esa radio."*
   - **Clara:** *"Me decía que si alguna vez el invierno se volvía demasiado oscuro, encendiera una luz en una rama que no perdiera su color y emitiera nuestra canción por el aire. Así, un viejo viajero de abrigo rojo —Santa Claus, decía ella— sabría encontrarnos y traería muchos regalos. Sé que suena a cuento infantil, pero me queda su cinta."*
2. **`NETO` (`RNAM`: «¿Qué piezas te faltan?») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"Si de verdad quieres poner en marcha el equipo para probar esa cinta, dime exactamente qué necesitas."*
   - **Clara:** *"La radio tiene la válvula de transmisión quemada, y al arbolito le falta una bombilla que no estalle al enchufarla. Tenía unos repuestos guardados en la mesa del fondo del sótano, pero con los nervios ni he tenido fuerzas de instalarlos."*
3. **`NTOP` (`RNAM`: «Es solo un cuento.») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"Llevo tiempo recorriendo la Commonwealth, Clara. En el Yermo nadie acude por escuchar una canción por radio."*
   - **Clara:** *"Lo sé mejor que nadie. No espero un trineo bajando del cielo... solo necesito oír la cinta de mi madre una vez por esa antena y ver esa luz encendida, aunque nadie responda."*
4. **`QTOP` (`RNAM`: «Luego seguimos.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Déjame pensarlo un momento, Clara. Ahora vuelvo."*
   - **Clara:** *"Aquí estaré. No voy a ninguna parte."*

#### `Beat 2 — Decisión / Compromiso (phase_idx = 2)`
1. **`NETO` (`RNAM`: «Te ayudaré a montarlo.») — [`TIQS = 10` -> Cierra hacia modo Prep]**
   - **Jugador:** *"Cuenta conmigo. Buscaré la válvula y la bombilla en la mesa del fondo, repararé la radio y encenderemos el árbol."*
   - **Clara:** *"Gracias de verdad por no reírte de mí. Las piezas deberían estar justo en aquella mesa del fondo; cuando la radio funcione y la bombilla luzca, pon la cinta de mi madre."*
2. **`PTOP` (`RNAM`: «¿Qué cinta grabó tu madre?») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"¿Qué hay grabado en esa cinta que guardas con tanto cuidado?"*
   - **Clara:** *"Su voz despidiéndose de mí... y una vieja melodía navideña que tarareaba antes de dormir. Dejé la transcripción y su cuento sobre la mesa de la radio, por si quieres leerlos."*
3. **`QTOP` (`RNAM`: «Ahora vuelvo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Ahora mismo me pongo con ello o vuelvo en un minuto."*
   - **Clara:** *"Aquí te espero."*

---

### ESCENA 2 — `NEY_Scen_Clara_Prep` (`0x01000862`, `Stage 10..29`)
**Objetivo:** Hub inteligente donde **cada duda desaparece en cuanto se completa**. Solo tiene `Beat 0 (Hub)` + `PH_EXIT`.

1. **`PTOP` (`RNAM`: «¿Qué hago con la radio?`) — [Bucle `-> Beat 0`]**
   - **Variante A (`CTDA ClaraRadioRepaired == 0 && GetItemCount(Valvula) == 0`):**
     - **Jugador:** *"No encuentro la válvula para el radioaficionado. ¿Dónde dijiste que estaba?"*
     - **Clara:** *"En la mesa de repuestos, junto a la pared del fondo del sótano. Cógela y colócala directamente en la radio."*
   - **Variante B (`CTDA ClaraRadioRepaired == 0 && GetItemCount(Valvula) >= 1`):**
     - **Jugador:** *"Ya tengo la válvula en la mano. ¿Solo tengo que acercarme a la radio?"*
     - **Clara:** *"Sí, acércate al radioaficionado de mi mesa y cámbiala. En cuanto quede lista, solo faltará el árbol para poder emitir."*
   - *(Cuando `ClaraRadioRepaired == 1`, `PTOP` cambia a variante de confirmación o pregunta alternativa:)*
   - **Variante C (`CTDA ClaraRadioRepaired == 1 && ClaraTreeLit == 0`):**
     - **Jugador:** *"La radio ya zumba perfectamente. ¿Emito la cinta ahora o falta algo?"*
     - **Clara:** *"¡Espera! Falta encender el arbolito del rincón con su bombilla. Sin luz verde que acompañe a la cinta, el ritual de mi madre estaría incompleto."*
   - **Variante D (`CTDA ClaraRadioRepaired == 1 && ClaraTreeLit == 1`):**
     - **Jugador:** *"La radio está lista y el árbol encendido. ¿Ponemos ya la cinta al aire?"*
     - **Clara:** *"Sí, por favor. Acércate al radioaficionado y pulsa emitir cuando quieras."*

2. **`NTOP` (`RNAM`: «¿Dónde pongo la bombilla?`) — [Bucle `-> Beat 0`]**
   - **Variante A (`CTDA ClaraTreeLit == 0 && GetItemCount(Bombilla) == 0`):**
     - **Jugador:** *"¿Dónde está la bombilla para el árbol? No quiero tocar nada que no deba."*
     - **Clara:** *"Está junto a la válvula en la mesa de repuestos del fondo. Cógela y acércate al arbolito del rincón."*
   - **Variante B (`CTDA ClaraTreeLit == 0 && GetItemCount(Bombilla) >= 1`):**
     - **Jugador:** *"Ya tengo la bombilla conmigo. ¿La coloco directamente en el árbol?"*
     - **Clara:** *"Sí, colócala en las ramas del arbolito junto a la esquina. Verás qué distinto se ve el sótano."*
   - **Variante C (`CTDA ClaraTreeLit == 1`):** *(¡Aquí ya desaparece por completo la pregunta redundante de dónde poner la bombilla!)*
     - **Jugador:** *"Hace mucho que no veía un árbol iluminado así aquí abajo. Le da otra cara al refugio."*
     - **Clara:** *"Verdad que sí... Por un segundo casi parece que ahí fuera no todo esté en ruinas."*

3. **`NETO` (`RNAM`: «Sobre tu madre...») — [Bucle `-> Beat 0`]**
   - **Jugador:** *"¿Crees que tu madre llegó a pensar alguna vez que alguien oiría esta cinta?"*
   - **Clara:** *"Ella decía que lo importante no era saber quién escucha, sino atreverse a encender una luz pequeña aunque creas que estás sola."*

4. **`QTOP` (`RNAM`: «Voy a prepararlo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Manos a la obra. Ahora vuelvo."*
   - **Clara:** *"Aquí te miro, viajero."*

---

### ESCENA 3 — `NEY_Scen_Clara_Respuesta` (`0x01000883`, `Stage 40..59`) **[NUEVO PUENTE NARRATIVO]**
**Contexto epistémico del jugador:** Emite la cinta; al principio solo hay estática (`Stage 30`), pero ~9 segundos después salta una nueva frecuencia cálida (**Melodía del Norte, `106.3 MHz`**) con origen en las colinas al noroeste. **Nadie sabe aún que sea Nicolás ni Santa Claus; parece una respuesta humana real o una vieja estación automática.**

#### `Beat 0 — Asombro compartido (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «¿Quién emite en 106.3 MHz?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Espera... esa melodía de respuesta en 106.3 MHz viene justo después de cortar nuestra cinta. ¿Tienes idea de quién puede transmitir desde las colinas?"*
   - **Clara:** *"¡Yo no había oído esa frecuencia en la vida! Y no es una grabación en bucle cualquiera... ha saltado justo al terminar la voz de mi madre. Viene de un punto muy concreto al noroeste de aquí."*
2. **`NTOP` (`RNAM`: «Puede ser una trampa o baliza.») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"No te hagas ilusiones tan rápido, Clara. En el Yermo hay transmisores de socorro viejos o trampas de saqueadores que repiten música."*
   - **Clara:** *"Lo sé, y justo por eso no me atrevo a subir sola... pero la señal es limpia y cálida. Si hubiera alguien ahí fuera que de verdad nos ha respondido, no puedo quedarme con la duda toda la vida."*
3. **`NETO` (`RNAM`: «El Pip-Boy marca el rumbo.») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Mi Pip-Boy también ha captado el canal 106.3 MHz. Puedo triangular la potencia exactamente igual que hice con tu refugio."*
   - **Clara:** *"Entonces la respuesta está ahí arriba, en algún claro de las colinas del noroeste."*
4. **`QTOP` (`RNAM`: «Luego hablamos.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Déjame revisar la frecuencia en mi Pip-Boy un momento."*
   - **Clara:** *"Avísame antes de salir si decides subir a mirar."*

#### `Beat 1 — Decisión de investigar (phase_idx = 1)`
1. **`NETO` (`RNAM`: «Iré a comprobar quién es.») — [`TIQS = 50`, fija `ClaraReplyHeard = 1`]**
   - **Jugador:** *"No vayas tú sola: iré yo a las colinas del noroeste para averiguar quién está emitiendo esa melodía en 106.3 MHz. Quédate a salvo aquí abajo."*
   - **Clara:** *"Gracias, de corazón. Sea un viejo radioaficionado solitario o lo que quede de una baliza antigua, vuelve a contármelo cuando lo descubras."*
2. **`PTOP` (`RNAM`: «¿Y si de verdad es alguien del cuento?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Si por pura casualidad hubiera un hombre de abrigo rojo esperando junto a esa antena... ¿qué quieres que le diga?"*
   - **Clara:** *"(Ríe nerviosa) Dile que Clara Buci siguió encendiendo la luz cada invierno. Pero ten los ojos bien abiertos ahí fuera, viajero."*
3. **`QTOP` (`RNAM`: «Ahora salgo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Salgo en cuanto revise mi equipo."*
   - **Clara:** *"Ten muchísimo cuidado en las colinas."*

---

### ESCENA 4 — `NEY_Scen_Santa_Intro` (`0x01000863`, `Stage 40..79`)
**Contexto epistémico del jugador:** Siguiendo `106.3 MHz` llega al Claro del Invierno. Ve a un hombre mayor corpulento con barba blanca, gafas, gorro y abrigo rojo largo sentado junto a una hoguera encendida, con un saco y un libro abierto sobre una mesa. **El jugador todavía no conoce su nombre ni qué contiene el libro.**

#### `Beat 0 — Encuentro con el desconocido (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «¿Quién eres y qué haces aquí?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"He seguido esa melodía en 106.3 MHz desde un sótano cerca de aquí. ¿Quién eres tú y por qué respondiste a la cinta de una desconocida?"*
   - **Nicolás:** *"Me llaman Nicolás... aunque hace siglos la gente me daba nombres más largos. Oí encenderse una pequeña luz en medio del barro y sonar una vieja canción por la radio. Alguien tenía que acudir a responderle, aunque este mundo ya no parezca lugar para mí."*
2. **`NTOP` (`RNAM`: «¿Cómo terminaste en el Yermo?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Ese abrigo rojo, la barba... Llevo años viendo de todo en la Commonwealth, pero no un hombre vestido así junto a una fogata. ¿Qué estás mirando en esa mesa?"*
   - **Nicolás:** *"Un libro demasiado viejo para esta tierra. Desde que cayeron las bombas observo este mundo sin saber dónde encajo ya. Hoy por fin oí una llamada limpia... y aun así no estoy seguro de poder abrir este saco."*
3. **`NETO` (`RNAM`: «Vengo de parte de Clara Buci.») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Me envía la chica que emitió la cinta en 104.7 MHz, Clara Buci. Solo quería saber si quien respondía era un peligro o alguien de fiar."*
   - **Nicolás:** *"Clara... No hay peligro junto a este fuego, viajero. Puedes sentarte si traes frío. Pero antes de prometerle nada a ella, necesito aclararme conmigo mismo."*
4. **`QTOP` (`RNAM`: «Solo estaba mirando.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Dame un minuto junto al fuego para respirar."*
   - **Nicolás:** *"La hoguera no se apaga, viajero."*

#### `Beat 1 — La duda y «La Lista del Yermo» (phase_idx = 1)`
*(Ahora el jugador sabe su nombre: Nicolás, que acudió por la llamada de Clara y que duda de abrir su saco por culpa de ese libro).*
1. **`PTOP` (`RNAM`: «¿Por qué dudas con ese saco?») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"Si has bajado hasta aquí por Clara, ¿qué te detiene ahora? ¿Qué tiene ese libro que te pesa tanto?"*
   - **Nicolás:** *"Se llama La Lista del Yermo. En 2076 era muy fácil dividir el mundo en Buenos y Malos: sobraba comida y había leyes. Hoy veo a gente robar latas para no morir de hambre y empuñar un rifle por puro pánico. Si aplico mis viejas normas aquí, tengo que tachar al mundo entero y dejar el saco cerrado para siempre."*
2. **`NTOP` (`RNAM`: «El Yermo no es bonito, Nicolás.») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"Aquí fuera sobrevive quien aprende a desconfiar primero, Nicolás. La gente hace cosas terribles solo para ver otro amanecer."*
   - **Nicolás:** *"Lo sé, y no les reprocho luchar por seguir vivos. Pero la Navidad no consiste en fingir que el mundo es perfecto: consiste en saber si entre tantas cenizas todavía queda gente capaz de dar sin tener apenas nada."*
3. **`NETO` (`RNAM`: «Clara creyó sin pedir pruebas.») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"Clara encendió su pequeño árbol sabiendo perfectamente dónde vive. No buscaba perfección; solo buscaba una chispa que demostrara que aún vale la pena esperar algo bueno."*
   - **Nicolás:** *"Ahí es donde me desarmas, viajero... Necesito comprobar con mis propios ojos si esas chispas existen de verdad aquí abajo, o si Clara es el último rescoldo apagándose."*
4. **`QTOP` (`RNAM`: «Necesito pensarlo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Déjame asimilar todo esto un momento."*
   - **Nicolás:** *"Aquí aguardo junto al fuego."*

#### `Beat 2 — El encargo de las Chispas (phase_idx = 2)`
1. **`NETO` (`RNAM`: «Te demostraré que queda bondad.») — [`TIQS = 80`]**
   - **Jugador:** *"No te quedes mirando un libro del siglo pasado, Nicolás. Dime dónde buscar esas pruebas reales y te traeré hechos, no discursos."*
   - **Nicolás:** *"Toma mis anotaciones y esta Campana de Tregua. No sirve para herir, solo para recordar que siempre se puede hablar unos segundos antes de disparar. Al oeste, cerca de un cruce de caminos, hay alguien que deja agua limpia al alba sin esperar gracias; al suroeste, un viejo repara juguetes rotos entre la chatarra. Conoce sus historias y vuelve al fuego."*
2. **`PTOP` (`RNAM`: «¿Para qué sirve esa Campana?») — [Bucle `-> Beat 2`]**
   - **Jugador:** *"¿Una campana de mano en la Commonwealth? ¿En qué me va a ayudar exactamente?"*
   - **Nicolás:** *"Cuando la tensión esté a punto de estallar en una discusión o un encuentro armado, hazla sonar una vez. Su tañido sereno calma los ánimos cercanos durante unos instantes para poder dialogar."*
3. **`QTOP` (`RNAM`: «Volveré enseguida.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Dame un momento antes de ponerme en marcha."*
   - **Nicolás:** *"Cuando estés listo, viajero."*

---

### ESCENA 5 — `NEY_Scen_Santa_Chispas` (`0x01000885`, `Stage 80..179`)
**Objetivo:** Hub controlado 100 % por `CTDA` sobre `Chispa1State`, `Chispa2State` y `ChispasDone`. **Imposible nombrar a Tomás o Mateo antes de conocerlos**, e imposible avanzar a la 3.ª Chispa hasta `ChispasDone == 2`.

1. **`PTOP` (`RNAM` dinámico / «Sobre el oeste / Tomás») — [Bucle `-> Beat 0`]**
   - **Variante A (`CTDA Chispa1State == 0`):** *(Aún no conoce a Tomás)*
     - **Jugador:** *"¿Qué sabes exactamente del viajero del oeste que compartía agua limpia?"*
     - **Nicolás:** *"Solo sé por las rutas que acampa junto a un cruce al oeste de aquí, al sur de Oberland. Acércate, lee lo que ofrece y dime por qué lo hace."*
   - **Variante B (`CTDA Chispa1State == 1`):** *(Habló con Tomás pero la bomba sigue rota)*
     - **Jugador:** *"He conocido a Tomás, un necrófago que regala agua a cualquiera que pase sin chapas... pero su bomba manual está averiada."*
     - **Nicolás:** *"Un necrófago al que muchos apartan la vista, y aun así deja agua limpia para desconocidos... Ayúdale a reparar esa bomba para que no tenga que racionar su propia ración, y regresa conmigo."*
   - **Variante C (`CTDA Chispa1State == 2`):** *(Bomba reparada -> entrega de bufanda y termo)*
     - **Jugador:** *"Tomás ya tiene su bomba funcionando otra vez. Dice que no espera ni las gracias por compartir el agua."*
     - **Nicolás:** *"Dar cuando no te sobra nada vale mil veces más que la caridad de la abundancia. Toma esta bufanda tejida y este termo caliente de mi saco; déjalos dentro de su nevera en silencio, sin romper su pudor. (Fija `Stage 120`, entrega `RegaloTomasItem`)"*
   - **Variante D (`CTDA Chispa1State == 3`):** *(Tiene regalo pero falta ponerlo en nevera)*
     - **Jugador:** *"¿Dónde debo dejar exactamente la bufanda y el termo para Tomás?"*
     - **Nicolás:** *"Dentro de la nevera gratuita junto a su puesto, sin que se sienta en deuda con nadie."*
   - **Variante E (`CTDA Chispa1State == 4`):** *(Chispa 1 completada)*
     - **Jugador:** *"La bufanda y el termo quedaron en la nevera de Tomás sin que me viera."*
     - **Nicolás:** *"Así es como se cuidan estas chispas, en voz baja. Uno menos en la columna fría de mi libro."*

2. **`NTOP` (`RNAM` dinámico / «Sobre el suroeste / Mateo») — [Bucle `-> Beat 0`]**
   - **Variante A (`CTDA Chispa2State == 0`):** *(Aún no conoce a Mateo)*
     - **Jugador:** *"¿Dónde queda el taller de juguetes del suroeste?"*
     - **Nicolás:** *"Más al suroeste de la vía, entre chatarra antigua. Alguien allí sigue arreglando muñecos y mecanismos viejos sin cobrar un céntimo."*
   - **Variante B (`CTDA Chispa2State == 1` o `2`):** *(Conoció a Mateo, aún sin entregar mecanismo)*
     - **Jugador:** *"Un relojero llamado Mateo repara juguetes rotos para los niños de las caravanas. Le falta un mecanismo de cuerda sano para una caja de música."*
     - **Nicolás:** *"Mientras alguien siga remendando cosas hermosas en medio del óxido, el mundo no se ha rendido. Busca un mecanismo intacto cerca de su taller y ayúdale a terminarla."*
   - **Variante C (`CTDA Chispa2State == 3`):** *(Mateo reparó la caja de música -> reportar a Nicolás)*
     - **Jugador:** *"Mateo ha arreglado la caja de música de estrellas con un mecanismo intacto. Suena limpia otra vez y me pidió que te contara su historia."*
     - **Nicolás:** *"Sobrevivir mantiene vivo el cuerpo, viajero, pero solo proteger algo hermoso mantiene viva el alma. Esa caja de música ya tiene dueña: será el regalo para Clara Buci cuando acabemos aquí. (Fija `Stage 170` -> `Chispa2State = 4`)"*
   - **Variante D (`CTDA Chispa2State == 4`):** *(Chispa 2 completada)*
     - **Jugador:** *"Esa caja de música de estrellas le va a encantar a Clara."*
     - **Nicolás:** *"Y llevará la historia entera de Mateo dentro de su cuerda."*

3. **`NETO` (`RNAM`: «Listos para la prueba.») — [Depende de `ChispasDone`]**
   - **Variante A (`CTDA ChispasDone < 2`):** *(Bloqueada epistémicamente hasta completar ambas)*
     - **Jugador:** *"¿Crees que con lo que he visto ya basta para demostrar que queda esperanza?"*
     - **Nicolás:** *"No tengas prisa, viajero. Aún te falta comprobar una de las dos historias de mis notas antes de sacar el saco adelante."*
   - **Variante B (`CTDA ChispasDone == 2`):** *(Solo tras completar ambas -> `TIQS = 180`)*
     - **Jugador:** *"Tanto Tomás como Mateo demuestran que aún hay bondad real en silencio. ¿Basta para abrir tu saco por completo?"*
     - **Nicolás:** *"Esas dos luces me devuelven el pulso... pero queda la prueba más difícil. Al suroeste, unos saqueadores hambrientos tienen acorralada una caravana en un paso elevado. Toma estas provisiones y medicinas de mi saco; caminaré contigo desarmado hasta allí para demostrar que incluso dos enemigos pueden bajar las armas una noche."*

4. **`QTOP` (`RNAM`: «Sigo explorando.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Vuelvo en cuanto tenga novedades de los caminos."*
   - **Nicolás:** *"Aquí me encontrarás junto al fuego."*

---

### ESCENA 6 — `NEY_Scen_Tomas_Intro` (`0x01000864`, `Stage 80..109`)
**Contexto epistémico del jugador:** Llega al cruce de Tomás, ve el puesto con los carteles de madera (*«PUESTO DE AGUA DE TOMÁS / AGUA LIMPIA · CAMBIO JUSTO»*, *«AGUA DEL CRUCE: SI TIENES SED Y NO TIENES CHAPAS...»*), la nevera y la bomba manual.

#### `Beat 0 — Conocer a Tomás (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «Vi tus carteles de agua limpia.») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"He leído el cartel de tu puesto y la nota de la nevera. Si eres Tomás, ¿por qué regalas agua limpia a desconocidos en mitad del camino?"*
   - **Tomás:** *"Porque alguien tiene que hacerlo, aunque quien sujete la jarra sea un necrófago al que medio mundo le aparta la mirada. Si un viajero no pasa sed hoy, quizá mañana tampoco apriete el gatillo tan rápido."*
2. **`NTOP` (`RNAM`: «¿Cuánto tiempo llevas aquí?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"No esperaba encontrar un puesto tan ordenado en este cruce. ¿No te dan problemas los saqueadores o las caravanas?"*
   - **Tomás:** *"Antes me miraban con recelo, pero un trago limpio a tiempo amansa hasta al más desconfiado. Mientras la bomba sacaba agua, nunca faltaba una botella fría en la nevera para quien llegara sin una chapa."*
3. **`QTOP` (`RNAM`: «Buen día, Tomás.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Solo pasaba a ver el puesto. Cuídate, Tomás."*
   - **Tomás:** *"Buen camino, viajero."*

#### `Beat 1 — La bomba averiada (phase_idx = 1)`
1. **`NETO` (`RNAM`: «Arreglaré tu bomba.») — [`TIQS = 100`]**
   - **Jugador:** *"Si el problema es la bomba manual, déjame echarle un vistazo. Sé arreglar conducciones viejas."*
   - **Tomás:** *"¿De verdad harías eso sin pedir chapas a cambio? Está justo ahí a mi lado, junto a los barriles. Si vuelve a sacar agua, llenaré la nevera enseguida."*
2. **`PTOP` (`RNAM`: «¿Qué le falló exactamente?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"¿Qué pieza o avería tiene la bomba manual?"*
   - **Tomás:** *"El pistón superior se quedó atrancado por el óxido y perdió la junta de presión. Con buena mano se puede desmontar y volver a cebar en un minuto."*
3. **`QTOP` (`RNAM`: «Ahora vuelvo.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Luego me paso a ver la bomba, Tomás."*
   - **Tomás:** *"Aquí sigo, junto al mostrador."*

---

### ESCENA 7 — `NEY_Scen_Mateo_Intro` (`0x01000865`, `Stage 80..159`)
**Contexto epistémico del jugador:** Encuentra el taller de Mateo con un banco de trabajo, un osito de peluche y un cochecito de juguete.

#### `Beat 0 — El taller de juguetes (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «¿Para quién arreglas juguetes?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"No es normal ver un banco lleno de ositos y cochecitos en mitad de la Commonwealth. ¿Eres Mateo? ¿Para quién los reparas?"*
   - **Mateo:** *"Sí, soy Mateo. Los arreglo para los críos que nacen creyendo que el mundo solo consiste en óxido y miedo. Cuando termino varios, los dejo cerca de las caravanas al amanecer para que no se olviden de jugar."*
2. **`NTOP` (`RNAM`: «¿Qué es esa caja metálica?») — [Bucle `-> Beat 1`]**
   - **Jugador:** *"Tienes una caja de música muy vieja abierta sobre el banco. ¿Todavía funciona?"*
   - **Mateo:** *"Casi... Tiene pintadas unas estrellas borradas por el tiempo, pero el mecanismo de cuerda interno está partido y no consigo hacerla girar sin un resorte intacto."*
3. **`QTOP` (`RNAM`: «Solo estaba mirando.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Sigue con tu trabajo, Mateo. Luego hablamos."*
   - **Mateo:** *"Ten cuidado ahí fuera, viajero."*

#### `Beat 1 — El mecanismo de cuerda (phase_idx = 1)`
1. **`NETO` (`RNAM dinámico` / Mecanismo) — [Compuerta obligatoria `CTDA GetItemCount(Mecanismo)`]**
   - **Variante A (`CTDA GetItemCount(MecanismoCuerdaItem) >= 1`):** — **[`TIQS = 160`]**
     - **Jugador:** *"Mira esto: encontré este mecanismo de cuerda intacto ahí al lado. ¿Te sirve para la caja de música?"*
     - **Mateo:** *"¡Encaja al milímetro! Escucha cómo vuelve a sonar... Qué melodía tan limpia. Quédatela y llévale esta historia a ese amigo tuyo que busca cosas buenas en el Yermo; sabrá a quién entregársela."*
   - **Variante B (`CTDA GetItemCount(MecanismoCuerdaItem) == 0`):** — **[`TIQS = 140`]**
     - **Jugador:** *"Si me dices dónde buscar chatarra fina por aquí cerca, intentaré encontrarte ese mecanismo de cuerda intacto."*
     - **Mateo:** *"Mira en la caja de herramientas junto a la loma de al lado; suele quedar alguna pieza de relojería antigua que todavía gira suave."*
2. **`QTOP` (`RNAM`: «Voy a buscarlo.» / «Hasta luego.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Ahora vuelvo, Mateo."*
   - **Mateo:** *"Suerte entre la chatarra."*

---

### ESCENA 8 — `NEY_Scen_Caleb_Tregua` (`0x01000866`, `Stage 190..209`)
**Contexto epistémico del jugador:** Llega con Nicolás al paso elevado. Caleb encañona nervioso; el jugador **todavía no sabe que tienen a un joven herido con fiebre ni hambre** hasta que escucha Beat 0.

#### `Beat 0 — Tensión y revelación (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «Nicolás viene desarmado.») — [Bucle `-> Beat 1`, fija `CalebHeard = 1`]**
   - **Jugador:** *"Mira nuestras manos, Caleb: ni el viejo ni yo hemos levantado un arma. ¿Qué está pasando exactamente para estar tan acorralados aquí?"*
   - **Caleb:** *"¿Que qué pasa? Llevamos cuatro días sin probar bocado limpio y uno de mis chicos está ardiendo de fiebre ahí detrás. Si no conseguimos comida y medicinas antes del amanecer, no pasa de esta noche. ¡Por eso estamos apuntando a esa caravana!"*
2. **`NTOP` (`RNAM`: «Si disparas morirán todos.») — [Bucle `-> Beat 1`, fija `CalebHeard = 1`]**
   - **Jugador:** *"Si abres fuego contra ese carro, ambos bandos vais a caer en el mismo barro. Habla conmigo antes de jalar el gatillo."*
   - **Caleb:** *"¡Hablar no quita la fiebre a un chaval ni llena un estómago vacío! Dime por qué tendría que fiarme de vosotros y de esa caravana."*
3. **`QTOP` (`RNAM`: «No te muevas.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Quieto un segundo, voy a mirar primero qué necesita todo el mundo aquí."*
   - **Caleb:** *"Sin movimientos bruscos. Estamos al límite."*

#### `Beat 1 — Salida pacífica (phase_idx = 1)`
1. **`NETO` (`RNAM`: «Dar provisiones y medicinas.») — [`CTDA GetItemCount(ProvisionesSantaItem) >= 1`, `TIQS = 210`]**
   - **Jugador:** *"Nicolás trajo provisiones calientes y medicinas justo para esto. Tómalas para tu chico con fiebre sin condiciones, y dejad pasar la caravana."*
   - **Caleb:** *"¿Comida caliente y antibióticos... sin pedir nada a cambio? Está bien... chicos, bajad los rifles. Si esta noche hay fuego y medicina, nadie toca ese carro."*
2. **`PTOP` (`RNAM`: «Propongo tregua hasta el alba.») — [`TIQS = 210`]**
   - **Jugador:** *"Hace un frío helador para todos en este paso. Pactad una tregua alrededor de la misma hoguera hasta el alba; todos salís vivos."*
   - **Caleb:** *"Tienes agallas para hablar así delante de varios cañones... Vale: una sola noche de tregua junto al fuego hasta que salga el sol."*
3. **`QTOP` (`RNAM`: «Hablaré con Marta primero.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Voy a hablar también con la líder de la caravana antes de cerrar nada."*
   - **Caleb:** *"Más vale que sea rápido."*

---

### ESCENA 9 — `NEY_Scen_Marta_Tregua` (`0x01000867`, `Stage 190..209`)
#### `Beat 0 — Miedo de la caravana (phase_idx = 0)`
1. **`PTOP` (`RNAM`: «Venimos a evitar un tiroteo.») — [Bucle `-> Beat 1`, fija `MartaHeard = 1`]**
   - **Jugador:** *"Tranquila, Marta. El hombre del abrigo rojo ha venido desarmado para mediar antes de que nadie dispare. ¿Por qué no queréis ni oírlos?"*
   - **Marta:** *"Son saqueadores armados hasta los dientes. Si bajamos las escopetas un minuto nos robarán la carga y nos dejarán congelarnos sin agua ni suministros."*
2. **`QTOP` (`RNAM`: «Quédate a cubierto.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Mantén la calma un momento, voy a hablar con ellos."*
   - **Marta:** *"No te alejes mucho, por favor."*

#### `Beat 1 — Decisión de Marta (phase_idx = 1)`
1. **`PTOP` (`RNAM`: «Su chico muere de fiebre.») — [`CTDA GetGlobalValue(CalebHeard) >= 1`, `TIQS = 210`]**
   - **Jugador:** *"No atacan por gusto, Marta: uno de sus chicos arde en fiebre y llevan cuatro días sin comer. Si cedemos un poco de agua y aceptas el saco de Nicolás, salvas varias vidas hoy."*
   - **Marta:** *"Maldita sea... si solo buscan salvar a un chaval con fiebre, está bien. Compartiré agua limpia si Caleb aparta a su gente de la carga hasta el alba."*
2. **`NETO` (`RNAM`: «Nicolás comparte su saco.») — [`TIQS = 210`]**
   - **Jugador:** *"Nicolás ha traído provisiones propias para ambos grupos. Solo os pide paz alrededor del mismo fuego hasta que amanezca."*
   - **Marta:** *"Si ese viejo logra que Caleb baje el rifle y se siente en paz al fuego, por mí queda trato hecho hasta el amanecer."*
3. **`QTOP` (`RNAM`: «Voy con Caleb.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Vuelvo enseguida, Marta."*
   - **Marta:** *"Avísame en cuanto bajen las armas."*

---

### ESCENA 10 — `NEY_Scen_Santa_Tregua` (`0x0100088A`, `Stage 190..219`)
1. **`PTOP` (`RNAM`: «La tregua funcionó.») — [`CTDA GetStage >= 210`, `TIQS = 220`]**
   - **Jugador:** *"Caleb y Marta han bajado las armas y comparten el fuego hasta el amanecer. Nadie ha disparado ni una bala."*
   - **Nicolás:** *"Mira esta página: aquí ponía «Malos». La tacho para siempre. Si dos enemigos pueden compartir pan sin disparar en mitad del fin del mundo, este mundo merece la Navidad. Ve al sótano de Clara Buci, dile que quien oyó su canción os espera esta noche en Diamond City."*
2. **`NTOP` (`RNAM`: «¿Cómo evito un tiroteo aquí?») — [`CTDA GetStage < 210`, Bucle `-> Beat 0`]**
   - **Jugador:** *"Están a punto de dispararse, Nicolás. ¿Cuál es la mejor manera de rebajar la tensión?"*
   - **Nicolás:** *"Escucha primero por qué están desesperados Caleb y Marta. Puedes entregar las provisiones de mi saco, negociar un acuerdo en calma o hacer sonar la Campana de Tregua si los nervios estallan."*
3. **`QTOP` (`RNAM`: «Voy a mediar.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Voy con ellos ahora mismo."*
   - **Nicolás:** *"Con calma y sin empuñar hierro."*

---

### ESCENA 11 — `NEY_Scen_Clara_AvisoDC` (`0x0100088B`, `Stage 230..234`)
1. **`NETO` (`RNAM`: «Alguien nos espera en Diamond City.») — [`TIQS = 235`]**
   - **Jugador:** *"Clara, quien respondió en 106.3 MHz es real: se llama Nicolás, oyó la cinta de tu madre y ha recuperado la fe en este mundo gracias a lo que vio en los caminos. Te espera esta noche junto al árbol de Diamond City."*
   - **Clara:** *"¿De verdad...? Así que no era una grabación ni una broma cruel... No sé ni qué decir. Cogeré mis cosas y salgo ahora mismo hacia Diamond City."*
2. **`QTOP` (`RNAM`: «Prepárate y salimos.») — [Salida `-> PH_EXIT`]**
   - **Jugador:** *"Recoge tranquilo lo que necesites y nos vemos en las puertas de Diamond City."*
   - **Clara:** *"No tardo ni un minuto."*

---

### ESCENA 12a y 12b — Gran Final en Diamond City (`Stage 240..259`)
- **`NEY_Scen_Clara_FinDC` (`0x0100088C`):**
  1. `PTOP` (`TIQS=250`): *"¿Qué te parece el mercado de Diamond City, Clara?"* → *"¡Mira todas estas luces! De niña creía que 'muchos regalos' eran paquetes solo para mí... pero ha traído la Navidad a toda una ciudad."*
  2. `NTOP` (`CTDA Chispa2State >= 3`, bucle): *"¿Reconoces la melodía de esa caja de música que te trajo Nicolás?"* → *"Es exactamente nuestra canción... No puedo dejar de sonreír. Habla con Nicolás junto al árbol."*
  3. `QTOP`: *"Feliz Navidad, Clara."* → *"Feliz Navidad, viajero. Gracias por creer conmigo."*
- **`NEY_Scen_Santa_FinDC` (`0x0100088D`):**
  1. `PTOP` (`TIQS=260`): *"Gracias por devolverle la luz a Diamond City y a Clara, Nicolás."* → *(Discurso completo de despedida + entrega del Farol de la Esperanza y la cinta «Para cuando vuelva el frío»).*
  2. `NTOP` (bucle): *"¿Cuánto tiempo seguirán encendidas las luces del mercado?"* → *"Dejo el Farol de Nicolás junto al árbol para que tú decidas cuándo encenderlas o apagarlas."*
  3. `NETO` (`TIQS=260`): *"Feliz Navidad, Nicolás."* → *"Feliz Navidad, amigo mío. No apagues tu luz."*
  4. `QTOP`: *"Nos vemos junto al árbol."* → *"Que tengas un camino sereno."*

---

## 5. Impacto en Audio (Reutilización vs Síntesis Selectiva en ElevenLabs)

Gracias a que muchos textos icónicos de Clara, Nicolás, Tomás, Mateo, Caleb y Marta se conservan o apenas requieren retoque puntual en las nuevas bifurcaciones:
- **Se conservan intactos (`0` gasto ElevenLabs):** la holocinta de la madre (`NEY_Holocinta_Madre.xwm`, ya subida a `-12.3 dB` en Bloque 3), las radios `104.7` y `106.3 MHz`, los SFX de campana/milagro DC, y buena parte de los `INFO` finales de `Stage 240..300` cuyos textos coincidan hash-a-hash en `.txt` (gracias al sistema de caché `v4|{voice_id}|{text}` de `sintetizar_audio_ney_es.py`).
- **Se sintetizan únicamente los archivos nuevos/modificados:** las nuevas respuestas por Beat (`Beat 0/1/2` de Clara Intro, Escena 3 `Clara_Respuesta`, `Beat 0/1/2` de Santa Intro, variantes dinámicas de `Clara_Prep` y `Santa_Chispas`, Beats de Tomás/Mateo/Caleb/Marta) y las preguntas correspondientes del jugador (`PlayerVoiceMale01` y `PlayerVoiceFemale01`).
- **QA Linter Epistémico en `verify_navidad_en_el_yermo.py`:** al implementar la Fase B, el script verificador auditará automáticamente las **5 Leyes EDG** (partición completa `[0, ∞)` de `GREE`, cero mezcla de actos en `SCEN`, presencia obligatoria de `CTDA` en opciones condicionales, y prohibición de spoilers propios en `Beat 0`).

---

### Siguiente paso tras tu revisión
Cuando confirmes este guión (o indiques cualquier ajuste de tono, frase o detalle en alguna escena), pasamos directamente a la **Fase B del Bloque 4**:
1. Implementar los `12 SCEN`, `8 GLOB`, compuertas `CTDA` y sincronización en `NEY_MainQuestScript.psc`, `ney_data_es.py` y `build_navidad_en_el_yermo.py`.
2. Añadir el **Linter Epistémico EDG** en `verify_navidad_en_el_yermo.py`.
3. Ejecutar la resíntesis selectiva en ElevenLabs, compilar, verificar `ALL CHECKS PASSED` y desplegar en `Fallout 4\Data\`.
