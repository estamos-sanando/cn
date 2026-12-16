# UN CUMPLEAÑOS FUERA DEL TIEMPO

Videojuego web 3D interactivo de fantasía retrofuturista artesanal inspirado en las aventuras temporales de los años 80, creado como regalo de cumpleaños para **NACHO** y producido íntegramente desde cero con **Blender 5.2 LTS (Python)** y **Three.js (ES Modules)**.

---

## 1. Ejecutar el Juego Localmente

Desde la raíz del proyecto (`d:\cumpleanacho`), ejecutá:

```powershell
python serve_game.py 8123
```

Luego abrí en cualquier navegador (computadora o celular en la misma red):

- `http://localhost:8123`

> `serve_game.py` sirve la carpeta `game/` con los tipos MIME exactos para módulos ES6 (`text/javascript`) y modelos binarios glTF 2.0 (`model/gltf-binary`). No requiere `npm install` ni pasos de compilación.

---

## 2. Un Juego Fijo para NACHO

Este es un regalo cerrado: el protagonista es siempre **NACHO** y la dedicatoria final está fijada en `game/config.js`. No hay panel para cambiar el nombre ni la dedicatoria, y tampoco se aceptan parámetros `?nombre` o `?dedicatoria`.

El nombre aparece en la pantalla de inicio, en los diálogos y en el cierre final.

---

## 2.1 El Mensaje Secreto del Sol

El recorrido nuevo es **cumpleaños → dimensión desconocida → regreso a la fiesta** (3 etapas en el HUD):

1. El protagonista viaja al paréntesis temporal.
2. La compañera señala un sol 3D; al tocarlo se abre **UN MENSAJE PARA VOS**.
3. La contraseña es `solazo` (se valida sin distinguir mayúsculas/minúsculas y recortando espacios).
4. Al desbloquearla se reproduce el **audio personal real** y, al terminar, el sol habilita el regreso.

El audio **no se genera ni se reemplaza**: tiene que ser un archivo real. Copialo en:

```text
game/assets/audio/mensaje_personal/mensaje.mp3   (o .wav / .ogg)
```

El archivo entregado ya está integrado y se normalizó a **-16 LUFS** (mismo contenido, sin TTS ni audio de reemplazo) para que la voz se escuche al nivel de una llamada. El reproductor se desbloquea en el mismo toque de la contraseña, así Safari/iOS no bloquea el inicio diferido. Si lo probás en iPhone, el interruptor de silencio del costado silencia el audio del navegador: ponelo en modo timbre y subí el volumen del dispositivo.

También podés fijar una ruta exacta en `game/config.js`:

```javascript
secretMessage: {
  audioFile: "./assets/audio/mensaje_personal/mensaje.mp3",
}
```

Si el archivo todavía no está, el juego **no marca el mensaje como reproducido** y solo en desarrollo muestra `CONTENIDO PENDIENTE` con la opción de continuar sin audio. En producción ese aviso no aparece.

---

## 3. Estructura Completa de Entregables

```text
d:\cumpleanacho\
├── README.md                              # Guía de ejecución, edición y publicación
├── production_plan.md                     # Plan maestro de producción y dirección visual
├── serve_game.py                          # Servidor HTTP local listo para usar
├── config\
│   ├── project_config.json                # Configuración central de escala, paleta y presupuestos
│   ├── materials_library.json             # Especificación de los 24 materiales artesanales
│   └── optimization_report.json           # Auditoría de peso, triángulos y draw calls
├── docs\
│   └── arquitectura-y-redisenio.md         # Auditoría y decisiones del rediseño
├── blender\
│   ├── files\                             # Proyectos Blender (.blend) 100% editables
│   │   ├── base_materials.blend           # Biblioteca base de materiales y paleta
│   │   ├── protagonist.blend              # Cumpleañero + rig + 5 animaciones NLA
│   │   ├── woman_temporal.blend           # Compañera temporal + rig + 7 animaciones NLA
│   │   ├── visitor_future.blend           # Asset legacy sin uso en el recorrido nuevo
│   │   ├── impossible_inventor.blend      # Doc Brown reutilizado en la escena de regreso
│   │   ├── time_guardian.blend            # Asset legacy, no aparece en el recorrido
│   │   ├── props_library.blend            # Máquina del tiempo, taller, interactivos y torta
│   │   ├── scene1_birthday.blend          # Escenario 1: El cumpleaños
│   │   ├── scene2_dimension.blend         # Escenario 2: Dimensión desconocida
│   │   ├── scene3_workshop.blend          # Escenario 3 legacy: Taller del inventor
│   │   └── scene4_return.blend            # Escenario 4: Regreso y celebración
│   ├── scripts\                           # Scripts Python reproducibles para Blender 5.2 LTS
│   │   ├── common_utils.py
│   │   ├── stage1_materials.py
│   │   ├── stage2_protagonist.py
│   │   ├── stage3_char_visitor.py
│   │   ├── stage3_char_inventor.py
│   │   ├── stage3_char_guardian.py         # Fuente legacy, no se carga en el juego
│   │   ├── stage3_char_temporal_companion.py
│   │   ├── stage4_props.py
│   │   ├── stage5_scenes.py
│   │   ├── stage6_animations.py
│   │   ├── stage9_optimization_audit.py
│   │   ├── stage10_qa_verifier.py
│   │   └── build_all.py                   # Regenera todo el pipeline 3D en un comando
│   └── renders\                           # Renders PNG de verificación visual por etapa
└── game\                                  # Carpeta estática lista para publicar en la web
    ├── index.html
    ├── config.js
    ├── css\styles.css
    ├── js\
    │   ├── main.js
    │   ├── sceneManager.js
    │   ├── animationDirector.js
    │   ├── audioManager.js
    │   ├── solarMessage.js
    │   ├── messageQuest.js
    │   ├── messageAudio.js
    │   └── uiController.js
    ├── vendor\                            # Three.js r160 + GLTFLoader locales (0 CDN externos)
    └── assets\models\                     # Modelos y escenarios exportados en .glb (2.71 MB runtime)
```

---

## 4. Regenerar o Editar Modelos en Blender

Podés abrir cualquiera de los archivos `.blend` en `blender/files/` directamente con Blender `5.2 LTS`, o regenerar todos los `.blend`, `.glb` y renders QA desde cero mediante CLI:

```powershell
D:\BLENDER\blender.exe --background --python blender/scripts/build_all.py
```

Para ejecutar la suite integral de control de calidad:

```powershell
python blender/scripts/stage10_qa_verifier.py
```

Las 13 capturas de los modelos y del recorrido validado están indexadas en `docs/capturas/README.md`. El detalle de las 13 pruebas obligatorias está en `docs/validacion_13_pruebas.md`.

---

## 5. Instrucciones de Publicación Web

La carpeta `game/` es **100% estática y autónoma** (incluye Three.js local en `game/vendor/`, modelos `.glb` optimizados, audio ambiental procedural y el reproductor del archivo real del mensaje en MP3/WAV/OGG).

- **Netlify / Cloudflare Pages**: arrastrá y soltá la carpeta `game/` directamente en Netlify Drop o configurá `Publish directory: game` (sin comando de build).
- **Vercel**: el repo incluye `vercel.json` en la raíz, que sirve `game/` como sitio raíz mediante rewrites. Solo con importar el repositorio en Vercel (sin build command) alcanza; también funciona `npx vercel game --prod` o `Root Directory: game` con `Framework Preset: Other`.
- **GitHub Pages**: subí el contenido de `game/` a la rama `gh-pages` (o configurá GitHub Actions para desplegar `./game`) y activá GitHub Pages en `Settings -> Pages`.
- **itch.io (HTML5 Game)**: comprimí el contenido interno de `game/` en un archivo `.zip` (de modo que `index.html` quede en la raíz del `.zip`), subilo como proyecto `HTML` y activá *This file will be played in the browser* + *Mobile friendly*.
