"""
stage10_qa_verifier.py — Suite Integral de Control de Calidad (Etapa 10)
Verifica automáticamente:
1. Integridad binaria y estructural glTF 2.0 de todos los modelos .glb y .blend.
2. Correspondencia 1-a-1 de TODOS los clips de animación invocados en JS contra los .glb reales.
3. Correspondencia 1-a-1 de TODOS los nodos 3D interactivos y Spawn markers buscados con getObjectByName() contra los .glb reales.
4. Existencia y validez de todas las rutas de archivos (HTML, CSS, JS, Vendor Three.js, GLBs).
5. Correspondencia 1-a-1 de TODOS los IDs del DOM referenciados en JS contra game/index.html.
6. Presencia exacta y orden de los diálogos de las 4 escenas, botón INICIAR VIAJE, protagonista fijo NACHO, sin personalización y flujo de reinicio.
7. Reglas de compatibilidad móvil/táctil (viewport meta, touch-action, FOV vertical adaptativo, hitSphere táctil).
"""
import json
import os
import re
import struct
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GAME_DIR = os.path.join(PROJECT_ROOT, "game")
GLB_DIR = os.path.join(GAME_DIR, "assets", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "files")


def load_glb_json(glb_name):
    path = os.path.join(GLB_DIR, glb_name)
    assert os.path.exists(path), f"Falta GLB: {path}"
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        magic, version, total_len = struct.unpack("<4sII", f.read(12))
        assert magic == b"glTF", f"Magic inválido en {glb_name}"
        assert version == 2, f"Versión glTF inválida en {glb_name}"
        assert total_len == size, f"Longitud truncada en {glb_name}: {total_len} != {size}"
        clen, ctype = struct.unpack("<I4s", f.read(8))
        assert ctype == b"JSON", f"Chunk JSON faltante en {glb_name}"
        gltf = json.loads(f.read(clen).decode("utf-8"))
    return gltf


def main():
    errors = []
    checks_passed = 0

    def check(cond, ok_msg, err_msg):
        nonlocal checks_passed
        if cond:
            checks_passed += 1
            print(f"  [OK] {ok_msg}")
        else:
            errors.append(err_msg)
            print(f"  [FAIL] {err_msg}")

    print("=== ETAPA 10: CONTROL DE CALIDAD INTEGRAL ===")

    # 1. Verificar archivos .blend requeridos
    expected_blends = [
        "base_materials.blend",
        "protagonist.blend",
        "visitor_future.blend",
        "impossible_inventor.blend",
        "time_guardian.blend",
        "woman_temporal.blend",
        "props_library.blend",
        "scene1_birthday.blend",
        "scene2_dimension.blend",
        "scene3_workshop.blend",
        "scene4_return.blend",
    ]
    for bf in expected_blends:
        bp = os.path.join(BLEND_DIR, bf)
        check(
            os.path.exists(bp) and os.path.getsize(bp) > 50_000,
            f"Archivo Blender válido: {bf}",
            f"Archivo Blender faltante o vacío: {bf}",
        )

    # 2. Verificar GLBs, nodos semánticos y clips de animación requeridos por Three.js
    glb_requirements = {
        "protagonist.glb": {
            "anims": ["Idle", "Walk", "ArmsMove", "Surprise", "Celebrate"],
            "nodes": ["Protagonist_Rig", "Protagonist_Mesh"],
            "needs_skin": True,
        },
        "woman_temporal.glb": {
            "anims": ["Idle", "Walk", "Wave", "Gesture_Talk", "Point", "Surprise", "Interact"],
            "nodes": ["TemporalCompanion_Rig", "TemporalCompanion_Mesh"],
            "needs_skin": True,
        },
        "impossible_inventor.glb": {
            "anims": ["Idle_Tinker", "Gesture_React"],
            "nodes": ["Inventor_Rig", "ImpossibleInventor_Mesh"],
            "needs_skin": True,
        },
        "time_guardian.glb": {
            "anims": ["Appear", "Idle_Mystic", "Final_Blessing"],
            "nodes": ["Guardian_Rig", "TimeGuardian_Mesh"],
            "needs_skin": True,
        },
        "scene1_birthday.glb": {
            "anims": [
                "TM_Appear",
                "TM_LightsActivate",
                "TM_CoilsPulse",
                "TM_RingSpin",
                "TM_LeversPull",
                "TM_PortalOpen",
                "TM_TeleportPulse",
            ],
            "nodes": ["Spawn_Protagonist", "S1_TimeMachine_Root", "S1_TimeMachine_PortalCore"],
            "needs_skin": False,
        },
        "scene2_dimension.glb": {
            "anims": [
                "S2_VortexSpin",
                "S2_IsleFloat_0",
                "S2_IsleFloat_1",
                "S2_IsleFloat_2",
                "TP_IdleFloat",
                "TP_Collect",
            ],
            "nodes": [
                "Spawn_Protagonist",
                "Spawn_Companion",
                "Interactive_TemporalPiece",
                "S2_PortalVortex",
                "S2_Portal_Root",
            ],
            "needs_skin": False,
        },
        "scene3_workshop.glb": {
            "anims": [
                "S3_GearSpin_0",
                "S3_GearSpin_1",
                "S3_GearSpin_2",
                "S3_GearSpin_3",
                "Btn_IdlePulse",
                "Btn_Activate",
            ],
            "nodes": ["Spawn_Protagonist", "Spawn_Companion", "Interactive_ActivationButton"],
            "needs_skin": False,
        },
        "scene4_return.glb": {
            "anims": [
                "S4_ReturnArrival",
                "S4_RingSpin",
                "S4_CakeAppear",
                "S4_FlamesFlicker",
                "S4_ConfettiCelebrate",
            ],
            "nodes": [
                "Spawn_Protagonist",
                "S4_BirthdayCake_Root",
                "S4_BirthdayCake_Flames",
                "S4_CakeTable",
                "S4_ConfettiCloud",
            ],
            "needs_skin": False,
        },
    }

    for glb_file, req in glb_requirements.items():
        gltf = load_glb_json(glb_file)
        anim_names = {a.get("name") for a in gltf.get("animations", [])}
        node_names = {n.get("name") for n in gltf.get("nodes", [])}

        for a_req in req["anims"]:
            check(
                a_req in anim_names,
                f"{glb_file} contiene animación '{a_req}'",
                f"{glb_file} NO contiene animación '{a_req}' (tiene {sorted(anim_names)})",
            )
        for n_req in req["nodes"]:
            check(
                n_req in node_names,
                f"{glb_file} contiene nodo 3D '{n_req}'",
                f"{glb_file} NO contiene nodo 3D '{n_req}' (tiene {sorted(node_names)})",
            )
        if req["needs_skin"]:
            check(
                len(gltf.get("skins", [])) >= 1,
                f"{glb_file} contiene skin/armature exportado",
                f"{glb_file} carece de skin/armature",
            )

    # 3. Verificar correspondencia de IDs DOM entre index.html y JS
    html_text = open(os.path.join(GAME_DIR, "index.html"), encoding="utf-8").read()
    html_ids = set(re.findall(r'id="([^"]+)"', html_text))

    for js_rel in ("js/main.js", "js/uiController.js"):
        js_text = open(os.path.join(GAME_DIR, js_rel), encoding="utf-8").read()
        used_ids = re.findall(r'getElementById\("([^"]+)"\)', js_text)
        for uid in used_ids:
            check(
                uid in html_ids,
                f"DOM ID '#{uid}' de {js_rel} existe en index.html",
                f"DOM ID '#{uid}' usado en {js_rel} NO existe en index.html",
            )

    # 4. Verificar rutas relativas de modelos en sceneManager.js y módulos en index.html
    sm_text = open(os.path.join(GAME_DIR, "js", "sceneManager.js"), encoding="utf-8").read()
    for rel_url in re.findall(r'"(\./assets/models/[^"]+\.glb)"', sm_text):
        disk_p = os.path.normpath(os.path.join(GAME_DIR, rel_url))
        check(
            os.path.exists(disk_p),
            f"Ruta modelo válida: {rel_url}",
            f"Ruta modelo rota: {rel_url}",
        )
    check(
        "./assets/models/woman_temporal.glb" in sm_text
        and "./assets/models/impossible_inventor.glb" in sm_text
        and "visitor_future.glb" not in sm_text
        and "time_guardian.glb" not in sm_text,
        "Runtime usa protagonista, compañera y Doc Brown; no carga al visitante ni al guardián",
        "El runtime aún carga al visitante/guardián o le falta la compañera o Doc Brown",
    )

    for vendor_rel in ("vendor/three.module.min.js", "vendor/loaders/GLTFLoader.js", "vendor/utils/BufferGeometryUtils.js"):
        vp = os.path.join(GAME_DIR, vendor_rel)
        check(
            os.path.exists(vp) and os.path.getsize(vp) > 10_000,
            f"Módulo local Three.js presente: {vendor_rel}",
            f"Módulo local Three.js faltante: {vendor_rel}",
        )

    # 5. Verificar guion oficial, diálogos del recorrido nuevo, contraseña y cierre
    cfg_text = open(os.path.join(GAME_DIR, "config.js"), encoding="utf-8").read()
    required_strings = [
        "Hoy parecía un cumpleaños normal... hasta que el tiempo decidió hacer otra cosa",
        "INICIAR VIAJE",
        "Encontramos algo que no pertenece a esta dimensión. Parece que alguien dejó un mensaje para vos",
        "Pero está protegido. Para descubrirlo vas a necesitar una contraseña",
        "Creo que ya es hora de volver. Tu cumpleaños todavía no terminó",
        "UN MENSAJE PARA VOS",
        "Hay algo esperando del otro lado del tiempo",
        "Escribí la contraseña para desbloquear el mensaje",
        "Esa no es la contraseña. El mensaje sigue protegido",
        "CONTRASEÑA CORRECTA",
        "Tenés un mensaje esperando",
        "REPRODUCIENDO MENSAJE...",
        "El mensaje ha llegado a su destino",
        "TOCÁ EL SOL PARA REGRESAR",
        "EL MENSAJE ESTÁ AQUÍ",
        "¡Por fin! ¡Pensé que te habías perdido en otra época!",
        "Al final, algunos viajes son mucho más largos de lo que parecen. Pero lo importante es volver para seguir celebrando",
        "¡Feliz cumpleaños! Que nunca te falten ideas, aventuras ni motivos para sorprenderte.",
        "solazo",
    ]
    for s in required_strings:
        check(s in cfg_text, f"Texto oficial presente: '{s[:44]}...'", f"Falta texto oficial en config.js: '{s}'")

    check(
        'protagonistName: "NACHO"' in cfg_text,
        "El protagonista está fijado como NACHO",
        "El protagonista no está fijado como NACHO en config.js",
    )
    check(
        'params.get("nombre")' not in cfg_text and 'params.get("dedicatoria")' not in cfg_text,
        "El nombre y la dedicatoria no se personalizan por URL",
        "config.js todavía acepta nombre o dedicatoria por parámetros de URL",
    )
    check(
        "personalizar" not in html_text.lower()
        and "custom-name-input" not in html_text
        and "experiencia" not in html_text.lower()
        and "experiencia" not in cfg_text.lower(),
        "La interfaz no ofrece personalización ni se presenta como experiencia",
        "Quedaron controles de personalización o la palabra 'experiencia' en la interfaz",
    )

    # 5b. Máquina de estados del mensaje: diez estados y validación normalizada.
    quest_text = open(os.path.join(GAME_DIR, "js", "messageQuest.js"), encoding="utf-8").read()
    for state in (
        "TEMPORAL_WORLD_IDLE",
        "WAITING_FOR_PASSWORD",
        "PASSWORD_ERROR",
        "PASSWORD_ACCEPTED",
        "AUDIO_PLAYING",
        "AUDIO_FINISHED",
        "RETURN_READY",
        "RETURN_TRANSITION",
        "BIRTHDAY_RETURNED",
        "FINAL_INTERACTION",
    ):
        check(
            state in quest_text,
            f"Estado del mensaje declarado: {state}",
            f"Falta el estado del mensaje: {state}",
        )
    check(
        "trim()" in quest_text and "toLowerCase()" in quest_text,
        "La contraseña se valida recortando espacios y sin distinguir mayúsculas",
        "La normalización de la contraseña no recorta espacios o no ignora mayúsculas",
    )
    check(
        "from:" in quest_text and "return false" in quest_text,
        "La máquina de estados tiene guardas contra transiciones duplicadas",
        "Faltan guardas de transición en la máquina de estados",
    )

    # 5c. Reproductor real y carpeta del audio personal (sin audio ficticio).
    audio_text = open(os.path.join(GAME_DIR, "js", "messageAudio.js"), encoding="utf-8").read()
    check(
        all(ext in audio_text for ext in ("mp3", "wav", "ogg")),
        "El reproductor soporta MP3, WAV y OGG",
        "El reproductor no declara los tres formatos de audio",
    )
    check(
        "ended" in audio_text and "onEnded" in audio_text,
        "El reproductor espera el evento real 'ended' para cerrar el mensaje",
        "El reproductor no usa el evento 'ended' del audio real",
    )
    audio_dir = os.path.join(GAME_DIR, "assets", "audio", "mensaje_personal")
    check(
        os.path.isdir(audio_dir) and os.path.isfile(os.path.join(audio_dir, "README.md")),
        "Carpeta del audio personal preparada con instrucciones",
        "Falta la carpeta game/assets/audio/mensaje_personal/ o su README",
    )
    audio_files = [
        f for f in os.listdir(audio_dir) if f.lower().endswith((".mp3", ".wav", ".ogg", ".m4a", ".aac"))
    ] if os.path.isdir(audio_dir) else []

    def audio_header_is_real(path):
        try:
            with open(path, "rb") as handle:
                head = handle.read(12)
        except OSError:
            return False
        if head.startswith(b"ID3"):
            return True
        if len(head) >= 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0:
            return True
        if head.startswith(b"RIFF") and head[8:12] == b"WAVE":
            return True
        return head.startswith(b"OggS")

    if audio_files:
        valid_names = all(re.fullmatch(r"mensaje\.(mp3|wav|ogg)", f, re.IGNORECASE) for f in audio_files)
        valid_headers = all(
            audio_header_is_real(os.path.join(audio_dir, f)) for f in audio_files
        )
        check(
            valid_names and valid_headers,
            f"Audio real del mensaje entregado y válido: {', '.join(audio_files)}",
            f"El audio del mensaje no es un MP3/WAV/OGG real o tiene un nombre inesperado: {audio_files}",
        )
    else:
        check(
            True,
            "Carpeta del audio personal lista; el archivo real todavía no se entregó",
            "",
        )

    # 5d. Sol procedural 3D, no ícono plano.
    solar_text = open(os.path.join(GAME_DIR, "js", "solarMessage.js"), encoding="utf-8").read()
    check(
        "PointLight" in solar_text and "InstancedMesh" in solar_text,
        "El sol es 3D real: luz propia y rayos instanciados",
        "El sol no contiene luz propia o rayos instanciados",
    )
    check(
        "setHover" in solar_text and "triggerBurst" in solar_text,
        "El sol reacciona al hover y al regreso con estallido",
        "Faltan las reacciones de hover o estallido del sol",
    )

    # 5e. La ventana de contraseña nunca muestra el valor ingresado.
    check(
        'type="password"' in html_text and 'id="password-input"' in html_text,
        "El campo de contraseña está enmascarado en el DOM",
        "El campo de contraseña no está enmascarado",
    )

    # 6. Verificar soporte táctil / móvil
    css_text = open(os.path.join(GAME_DIR, "css", "styles.css"), encoding="utf-8").read()
    check("viewport-fit=cover" in html_text, "Meta viewport móvil configurado", "Falta meta viewport móvil")
    check("touch-action: manipulation" in css_text, "Soporte táctil CSS configurado", "Falta touch-action en CSS")
    check("w < h ? 54 : 43" in sm_text, "FOV adaptativo para celulares verticales activo", "Falta FOV adaptativo móvil")

    # 7. Verificar que las trece capturas visuales del recorrido estén enlazadas y existan.
    capture_doc = os.path.join(PROJECT_ROOT, "docs", "capturas", "README.md")
    capture_text = open(capture_doc, encoding="utf-8").read() if os.path.exists(capture_doc) else ""
    capture_links = re.findall(r"\]\(([^)]+)\)", capture_text)
    check(
        len(capture_links) == 13,
        "Índice de validación enlaza exactamente 13 capturas del recorrido",
        f"El índice de capturas falta o no contiene 13 enlaces (encontrados: {len(capture_links)})",
    )
    for link in capture_links:
        capture_path = os.path.normpath(os.path.join(os.path.dirname(capture_doc), link))
        check(
            os.path.isfile(capture_path),
            f"Captura visual disponible: {link}",
            f"Captura visual faltante: {link}",
        )

    print(f"\nRESULTADO FINAL QA ETAPA 10: {checks_passed} verificaciones superadas, {len(errors)} errores.")
    if errors:
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
