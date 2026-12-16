# Arquitectura y alcance del rediseño

## Estado auditado

- Juego web estático: Three.js r160, módulos ES, GLTFLoader local y modelos GLB; no hay framework de interfaz ni paso de compilación.
- Producción 3D: Blender 5.2.2 LTS y scripts Python reproducibles en `blender/scripts/`.
- Flujo: `game/js/main.js` coordina cuatro escenas; `sceneManager.js` carga GLB, mezcla animaciones, aplica cámaras/luces y dispara interacciones; `config.js` contiene los diálogos; `audioManager.js` genera música y efectos con Web Audio.
- Assets: `protagonist.glb` tiene skin y los clips `Idle`, `Walk`, `ArmsMove`, `Surprise` y `Celebrate`. `visitor_future.glb` es el visitante teal original (skin y dos clips); se conserva sin editar. Los humanos secundarios anteriores eran `impossible_inventor.glb` y `time_guardian.glb`.
- Mecánicas existentes: apertura/activación de la máquina y portal; recogida táctil de pieza temporal; botón del taller; viaje de regreso, torta, confeti, pantalla final y reinicio.
- Los personajes se construyen como partes de malla unidas con pesos rígidos por hueso. No son rigs faciales de deformación; el gesto facial actual se limita a huesos de cejas y boca.

## Cambios de diseño acordados

1. Conservar el nombre del asset y los clips del protagonista para no romper la coreografía actual; rehacer su silueta, cara y vestimenta en el script Blender.
2. Añadir un asset humano independiente para la mujer, con rig y acciones exportadas a GLB. Aparecerá junto al visitante en la dimensión y acompañará al protagonista en el taller.
3. Mantener intactos el GLB, geometría, materiales y clips del visitante del futuro.
4. Conservar escenas, puzzles, interacción táctil, audio y tiempos; cambiar la presentación y el texto para que la aventura temporal sea un paréntesis del cumpleaños.
5. Reutilizar el escenario de cumpleaños original en el regreso, incorporando torta y confeti en vez de reemplazarlo por una sala nueva.

## Límites de esta iteración

- El pipeline procedural del proyecto crea una malla multimaterial con pesos rígidos por partes; no equivale a un rig de deformación orgánica ni a captura de movimiento.
- No hay rig facial de blendshapes. La expresividad seguirá siendo mediante articulación facial existente y clips de cuerpo.
- Los archivos Blender de personajes anteriores se conservan como fuentes históricas del proyecto, pero dejan de cargarse en el recorrido del juego.
- La verificación visual debe distinguir entre renders generados localmente y recorrido interactivo probado en navegador; no se afirmará una prueba que no se haya ejecutado.

