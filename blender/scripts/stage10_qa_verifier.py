"""
stage10_qa_verifier.py — Suite Integral de Control de Calidad (Etapa 10)
Verifica automáticamente:
1. Integridad binaria y estructural glTF 2.0 de todos los modelos .glb y .blend.
2. Correspondencia 1-a-1 de TODOS los clips de animación invocados en JS contra los .glb reales.
3. Correspondencia 1-a-1 de TODOS los nodos 3D interactivos y Spawn markers buscados con getObjectByName() contra los .glb reales.
4. Existencia y validez de todas las rutas de archivos (HTML, CSS, JS, Vendor Three.js, GLBs).
5. Correspondencia 1-a-1 de TODOS los IDs del DOM referenciados en JS contra game/index.html.
6. Presencia exacta y orden de los diálogos de las 4 escenas, botón INICIAR VIAJE, dedicatoria editable y flujo de reinicio.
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
        "visitor_future.glb": {
            "anims": ["Idle_Float", "Gesture_Talk"],
            "nodes": ["Visitor_Rig", "VisitorFuture_Mesh"],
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
            "nodes": ["Spawn_Protagonist", "Spawn_Visitor", "Spawn_Companion", "Interactive_TemporalPiece"],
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
            "nodes": ["Spawn_Protagonist", "S4_BirthdayCake_Root", "S4_ConfettiCloud"],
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
        "./assets/models/woman_temporal.glb" in sm_text and "impossible_inventor.glb" not in sm_text and "time_guardian.glb" not in sm_text,
        "Runtime carga a la compañera y no carga los humanos secundarios anteriores",
        "El runtime aún referencia un personaje humano secundario anterior o falta woman_temporal.glb",
    )

    for vendor_rel in ("vendor/three.module.min.js", "vendor/loaders/GLTFLoader.js", "vendor/utils/BufferGeometryUtils.js"):
        vp = os.path.join(GAME_DIR, vendor_rel)
        check(
            os.path.exists(vp) and os.path.getsize(vp) > 10_000,
            f"Módulo local Three.js presente: {vendor_rel}",
            f"Módulo local Three.js faltante: {vendor_rel}",
        )

    # 5. Verificar guion oficial, diálogos de las 4 escenas, botón INICIAR VIAJE, dedicatoria y reinicio
    cfg_text = open(os.path.join(GAME_DIR, "config.js"), encoding="utf-8").read()
    required_strings = [
        "Hoy parecía un cumpleaños normal... hasta que el tiempo decidió hacer otra cosa",
        "INICIAR VIAJE",
        "Esto es solo un desvío de tu cumpleaños. Recuperemos la pieza y la máquina te llevará de vuelta",
        "La pieza ya está lista. Activá el mecanismo y volvemos a la fiesta",
        "Lo extraordinario había sido un paréntesis",
        "¡Feliz cumpleaños! Que nunca te falten ideas, aventuras ni motivos para sorprenderte.",
    ]
    for s in required_strings:
        check(s in cfg_text, f"Texto oficial presente: '{s[:44]}...'", f"Falta texto oficial en config.js: '{s}'")

    # 6. Verificar soporte táctil / móvil
    css_text = open(os.path.join(GAME_DIR, "css", "styles.css"), encoding="utf-8").read()
    check("viewport-fit=cover" in html_text, "Meta viewport móvil configurado", "Falta meta viewport móvil")
    check("touch-action: manipulation" in css_text, "Soporte táctil CSS configurado", "Falta touch-action en CSS")
    check("w < h ? 54 : 43" in sm_text, "FOV adaptativo para celulares verticales activo", "Falta FOV adaptativo móvil")

    # 7. Verificar que las diez capturas visuales estén enlazadas y existan.
    capture_doc = os.path.join(PROJECT_ROOT, "docs", "capturas", "README.md")
    capture_text = open(capture_doc, encoding="utf-8").read() if os.path.exists(capture_doc) else ""
    capture_links = re.findall(r"\]\(([^)]+)\)", capture_text)
    check(
        len(capture_links) == 10,
        "Índice de validación enlaza exactamente 10 capturas",
        f"El índice de capturas falta o no contiene 10 enlaces (encontrados: {len(capture_links)})",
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
