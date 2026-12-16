# Plan Maestro de Producción — UN CUMPLEAÑOS FUERA DEL TIEMPO

## 1. Análisis del Entorno de Trabajo
- **Sistema operativo**: Windows (`d:\cumpleanacho`).
- **Motor 3D verificado**: **Blender 5.2.2 LTS** (`D:\BLENDER\blender.exe`), ejecutado y validado en modo `--background --python` con soporte completo para:
  - Motor de render `BLENDER_EEVEE` en modo headless para control de calidad visual (QA en PNG).
  - Exportador oficial `glTF 2.0` (`bpy.ops.export_scene.gltf`) con soporte de `ActionSlot` (Blender 5.x), pistas `NLA_TRACKS`, `export_shared_accessors` y optimización de claves de animación.
- **Python del sistema**: Python `3.12.10` para servidor HTTP local, validación estructural de binarios GLB y herramientas de inspección.

---

## 2. Estructura del Proyecto
```text
d:\cumpleanacho\
├── config\
│   └── project_config.json          # Configuración central de escala, paleta, rutas y presupuestos
├── production_plan.md               # Plan maestro de producción y catálogo de assets
├── blender\
│   ├── scripts\                     # Scripts Python reproducibles para Blender 5.2 LTS
│   ├── files\                       # Archivos .blend editables por etapa
│   └── renders\                     # Renders PNG de verificación visual por etapa
├── game\                            # Videojuego web Three.js completo y publicable
│   ├── index.html
│   ├── config.js                    # Nombre del protagonista y dedicatoria editables
│   ├── css\styles.css
│   ├── js\                          # Módulos ES6 (escenas, animaciones, audio WebAudio, UI)
│   ├── vendor\                      # Three.js + GLTFLoader locales
│   └── assets\models\               # Modelos y escenarios exportados en .glb
└── README.md                        # Instrucciones de uso, edición y despliegue
```

---

## 3. Dimensiones, Escala y Dirección Visual
- **Sistema métrico**: `1 unidad = 1.0 metro`. Eje `+Z` arriba en Blender (convertido automáticamente a `+Y` en glTF 2.0 / Three.js).
- **Escalas de referencia**:
  - **Protagonista**: `1.65 m` de altura (proporción estilizada 5.5 cabezas, expresiva y cálida).
  - **Visitante del futuro (Personaje A)**: `0.95 m` (pequeño, flotante, cabezón y curioso).
  - **Inventor imposible (Personaje B)**: `1.78 m` (silueta asimétrica con abrigo de taller, gafas múltiples y herramientas).
  - **Guardián del tiempo (Personaje C)**: `2.35 m` (figura mística esbelta con corona/astrolabio flotante y manto astral).
  - **Máquina del tiempo**: `2.55 m` alto × `1.95 m` ancho × `1.50 m` fondo (arco retrofuturista de latón, madera noble, bobinas turquesa y portal central).
  - **Escenarios**: plataformas circulares/octogonales escénicas de `6.0 m` a `7.5 m` de radio con envolvente arquitectónica o paisajística propia para evitar horizontes vacíos.
- **Estilo visual**: Fantasía retrofuturista artesanal inspirada en el cine de aventuras temporales de los años 80. Superficies biseladas tipo maqueta/stop-motion estilizado (madera barnizada, latón envejecido, cobre cálido, cristal emisivo turquesa y energía violeta).
- **Paleta oficial**:
  - Azul noche (`#0E162B`, `#192646`)
  - Turquesa luminoso (`#1FE0C8`, `#5EF2FF`)
  - Naranja retro (`#F26A2E`, `#FF9E44`)
  - Dorado / latón (`#E5B44B`, `#C49238`)
  - Violeta temporal (`#7A3EF0`, `#B85CFF`)
  - Maderas cálidas (`#5A351E`, `#965E37`)

---

## 4. Lista Completa de Assets a Producir

### Etapa 1 — Biblioteca de Materiales (`base_materials.blend`)
1. `Mat_NightBlue_Wall` (azul noche satinado arquitectónico)
2. `Mat_DeepNavy_Metal` (acero azulado retro 80s)
3. `Mat_WarmWood_Dark` (nogal artesanal con rugosidad cálida)
4. `Mat_WarmWood_Light` (cedro/roble claro para mesas y marcos)
5. `Mat_AntiqueGold_Brass` (latón dorado metálico artesanal)
6. `Mat_Copper_Aged` (cobre anaranjado para tuberías y bobinas)
7. `Mat_RetroOrange_Paint` (esmalte naranja años 80 para paneles y ropa)
8. `Mat_Turquoise_Glow` (emisión turquesa para núcleos, bobinas y cristales)
9. `Mat_Violet_Portal` (emisión violeta mística para vórtices y magia temporal)
10. `Mat_Gold_Glow` (emisión cálida dorada para velas, filamentos y lámparas)
11. `Mat_Glass_Tinted` (vidrio translúcido para frascos, diales y bulbos)
12. `Mat_Skin_Warm` / `Mat_Alien_TealSkin` / `Mat_Fabric_Navy` / `Mat_Fabric_Coat` / `Mat_Cake_Frosting` / `Mat_Stone_Dimension` (materiales específicos de personajes, terreno y repostería)

### Etapa 2 — Protagonista (`protagonist.blend` / `protagonist.glb`)
- **Geometría individual modelada**: cabeza esculpida/subdividida, cabello estilizado por mechones, cuello, torso con chaqueta retro años 80 (naranja/azul noche), camiseta interior y cuello/solapas, brazos articulados, manos simplificadas con pulgar definido, pantalones, calzado deportivo retro con suela y lengüeta, ojos expresivos con iris/pupila/brillo, cejas móviles, nariz estilizada y boca con sonrisa cálida + pin/insignia de cumpleaños.
- **Rig Armature**: columna, cabeza, hombros/brazos/antebrazos/manos, caderas/muslos/piernas/pies, cejas/mandíbula.
- **Animaciones (5 clips NLA)**: `Idle`, `Walk`, `ArmsMove`, `Surprise`, `Celebrate`.

### Etapa 3 — Personajes Secundarios
1. **Personaje A — Visitante del futuro** (`visitor_future.blend` / `visitor_future.glb`):
   - Cabeza bulbosa estilizada con antenas luminosas, cuerpo compacto con traje espacial artesanal dorado/turquesa, grandes ojos expresivos con párpados para parpadeo, brazos flotantes/articulados, piernas cortas, mochila/núcleo dorsal.
   - Animaciones: `Idle_Float`, `Blink_Gesture` (flotar, parpadear y gesticular).
2. **Personaje B — Inventor imposible** (`impossible_inventor.blend` / `impossible_inventor.glb`):
   - Cabeza alargada expresiva, bigote y cabello alborotado blanco/plateado, gafas de relojero multi-lente en la frente, camisa, chaleco, abrigo largo de inventor con faldones y cinturón de herramientas, llave cronométrica en bolsillo/mano, botas, ojos/cejas/nariz/boca.
   - Animaciones: `Idle_Tinker`, `Gesture_React` (gesticular y reaccionar).
3. **Personaje C — Guardián del tiempo** (`time_guardian.blend` / `time_guardian.glb`):
   - Silueta alta y etérea sin piernas convencionales (túnica astral flotante en capas azul noche/violeta), máscara/rostro místico dorado con ojos luminosos, hombreras de reloj solar, halo/astrolabio giratorio tras la espalda, manos rituales y ornamentos rúnicos flotantes.
   - Animaciones: `Appear`, `Idle_Mystic`, `Final_Blessing` (aparición, movimiento suave y gesto final).

### Etapa 4 — Objetos y Biblioteca de Props (`props_library.blend` + `.glb`)
- **Máquina del tiempo**: chasis octogonal de madera y acero azul, arco/pórtico de latón, panel frontal inclinado, 3 relojes analógicos con agujas, indicadores luminosos, hilera de botones cromados/naranjas, 2 palancas con pomo esférico, faros/bulbos superiores, par de bobinas Tesla laterales con anillos turquesa y anillo de portal central con vórtice interior.
- **Objetos interactivos**: pieza temporal (núcleo crono-cristal engarzado en anillos de latón), artefacto de activación (pedestal con gran botón mecánico naranja, bobina y medidor), engranajes dentados (3 tamaños), cristales temporales facetados, pequeños mecanismos de relojería.
- **Taller del inventor**: mesa robusta de carpintero/relojero, estanterías altas de madera y hierro, herramientas (llave inglesa, destornillador, martillo de latón, pinzas), relojes de pared y de mesa, engranajes colgantes, frascos de vidrio con esencia luminosa, libros encuadernados apilados, lámparas articuladas cálidas y mazos de cables trenzados.
- **Escena final**: torta de cumpleaños de dos pisos con glaseado crema y decoración naranja/turquesa, plato/pedestal dorado, velas encendidas con llama cálida, piezas geométricas 3D de confeti multicolor y decoración festiva (guirnaldas de banderines, globos estilizados y cajas de regalo).

### Etapa 5 y 6 — Los Cuatro Escenarios + Animaciones de Escena
1. **Escenario 1 — El cumpleaños** (`scene1_birthday.blend` / `.glb`): salón/ático cálido de madera y paredes azul noche, alfombra tejida, guirnaldas y regalos discretos, lámparas cálidas y la Máquina del Tiempo apareciendo/activando luces y portal.
2. **Escenario 2 — Dimensión desconocida** (`scene2_dimension.blend` / `.glb`): isla flotante violeta/azul noche, formaciones rocosas facetadas, flora alienígena curva, hongos bioluminiscentes turquesa/naranja, rocas/anillos flotantes animados, portal dimensional activo y la **Pieza Temporal** interactiva levitando.
3. **Escenario 3 — Taller del inventor** (`scene3_workshop.blend` / `.glb`): taller circular repleto de estanterías, mesa de trabajo, relojes gigantes con péndulos y engranajes giratorios, frascos brillantes, lámparas cálidas, cables conectados a la máquina/conducto y el **Artefacto de Activación** central con su botón interactivo.
4. **Escenario 4 — Regreso** (`scene4_return.blend` / `.glb`): plataforma festiva iluminada con guirnaldas luminosas, máquina del tiempo estabilizada en modo celebración, mesa central con torta, plato, velas parpadeantes, regalos, globos y lluvia de confeti 3D animado.

---

## 5. Estrategia de Optimización Web
- **Geometría**: modelado procedural limpio con cilindros de 12–24 lados y esferas de 12–16 segmentos + suavizado de normales (`shade_smooth`) y biseles controlados: aspecto artesanal rico con <18k triángulos por escena y <6.5k por personaje.
- **Materiales compartidos**: paleta unificada de materiales `Principled BSDF` exportables a PBR glTF 2.0 estándar sin texturas bitmap redundantes de varios megabytes.
- **Animaciones**: keyframes horneados limpiamente a 24 FPS en pistas NLA independientes, sin simulaciones de física ni sistemas de partículas pesados.
- **Carga y render Three.js**:
  - `devicePixelRatio` limitado a `Math.min(window.devicePixelRatio, 2)` para fluidez en móviles Retina.
  - Iluminación económica: `HemisphereLight` + `DirectionalLight` cálida principal + `PointLight` puntual de acento (máximo 3 luces dinámicas).
  - Carga progresiva: prioridad inmediata a Escena 1 + Protagonista, precarga asíncrona en segundo plano de Escenas 2, 3 y 4.
  - Audio 100% procedural con `Web Audio API` (sintetizador retro años 80 + efectos de portal, clic, recogida, mecanismo y melodía de cumpleaños), peso de audio: `0 KB`.
