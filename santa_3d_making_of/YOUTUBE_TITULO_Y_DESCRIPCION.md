# Metadatos para YouTube Studio — De la Imagen de Referencia al NPC Jugable (Caso Santa Claus)

- **Portal Central:** https://videotutoriales.com/
- **Vídeo en YouTube (Oculto / Unlisted):** https://www.youtube.com/watch?v=9bDGdq8TVEQ (Studio: https://studio.youtube.com/video/9bDGdq8TVEQ/edit)
- **Repositorio de Cursos (GitHub):** https://github.com/0utKast
- **Mod de Referencia (*Navidad en el Yermo* / *Fallout 4*):** Disponible en https://videotutoriales.com/ y Nexus Mods (`jesusconde`)

---

## 1. Opciones de Título (hasta 100 caracteres, sin corchetes angulares)

**Título Final Elegido (89 caracteres):**
```text
Proyecto práctico: de la idea e imagen al render 3D en Blender y al NPC jugable en juegos
```

**Opción 1 (Enfoque problema real → solución de ingeniería):**
```text
De Blender e IA a NPC Jugable: Rigging Modular y Contratos de Motor (Caso Santa Claus)
```

**Opción 2 (Enfoque práctico y comparativo):**
```text
Por Qué un Render 3D No Es un NPC: Cómo Convertimos a Santa Claus en Personaje de Fallout 4
```

**Opción 3 (Técnica y directa):**
```text
Pipeline 3D Híbrido para NPCs (TRELLIS.2 + Blender + Creation Engine): Caso Santa Claus
```

---

## 2. Descripción completa para YouTube Studio (menos de 4.800 caracteres, 0 corchetes angulares, copiar y pegar)

```text
Un render espectacular en Blender o una malla 3D generada por IA funcionan como una estatua monolítica, pero un NPC jugable en un motor en tiempo real exige cuerpo, articulaciones, rostro animable y ropa independiente.

En este videotutorial analizamos toda la investigación en cinco fases detrás de Nicolás (Santa Claus) en Navidad en el Yermo: desde el primer kitbashing fallido y las iteraciones en MPFB2 + Hair Cards hasta el salto híbrido con Microsoft TRELLIS.2-4B (MIT) y su conversión determinista al motor de Fallout 4 (1.10.163 y Next-Gen).

🚀 QUÉ APRENDERÁS EN ESTE ANÁLISIS:
• Licencias abiertas (Open Modding Policy): por qué descartamos MetaHuman, DAZ, CC4 y Hunyuan3D frente a MPFB2 (CC0), Blender/PyNifly (GPLv3) y TRELLIS.2 (MIT).
• Fase 0 a Iteración 3: doble deformación abdominal, huesos colgantes, escultura facial de 1.696 vértices, atlas de 2.600 hebras y vestuario procedural.
• Puente IA → Motor en RTX 5070 Ti: parches para TRELLIS.2-4B (xatlas, nvdiffrast, cKDTree e inpainting) y cirugía modular.
• Los 6 contratos matemáticos del motor: paridad .tri para lip-sync, 42 rayos Fibonacci con BVH en mallas de doble pared, división en Z = 61.0 bajo techo uint16 (65.535), tangentes MikkTSpace con área UV positiva, ArmAlign cuaterniónico sin huesos *_skin y máscaras BOD2 (slots 34+35).
• Fundamentos verificados en el catálogo de O'Reilly Learning (Jason Gregory, Tomas Akenine-Möller, Matt Pharr, Fletcher Dunn, Michael Dunsky, Jason Osipa, Tina O'Hailey, Oliver Villar, Isabel Lupiani, Chip Huyen, Chris Fregly y Andrew St. Laurent).

🔗 PORTAL Y RECURSOS:
• Portal Central (noticias, cursos, mods y herramientas): https://videotutoriales.com/
• Perfil Nexus Mods (jesusconde): https://www.nexusmods.com/profile/jesusconde/mods

⏱️ CAPÍTULOS DEL VÍDEO (duración total 15:41 en Camtasia 4K @ 60 fps):
00:00 Introducción y planteamiento del caso
00:10 La trampa del render perfecto frente al NPC jugable
02:07 Auditoría legal y licencias abiertas antes del primer polígono
03:43 Fase 0 e Iteraciones 1, 2 y 3 en Blender (MPFB2, Hair Cards y pose sentada)
06:14 El salto híbrido con TRELLIS.2-4B y la realidad de hardware en Blackwell
07:36 Comparativa 3D en Blender: Concept Sheet frente a malla real (órbita 360° y wireframe)
08:06 Paridad facial .tri (1.696 vértices) y 42 rayos Fibonacci con BVH
10:14 Techo uint16 (split Z = 61.0) y puntos negros en tangentes MikkTSpace
12:20 ArmAlign cuaterniónico, purga de pesos *_skin y ranuras BOD2 en .esp
14:32 El cambio al NPC del juego: despiece modular 3D, Bip01 y lecciones transferibles

#DesarrolloVideojuegos #BlenderPython #Rigging3D #Fallout4Modding #IAGenerativa #OReilly
```
