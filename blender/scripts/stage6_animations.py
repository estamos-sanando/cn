"""
stage6_animations.py — ETAPA 6: Animaciones Funcionales de Escenas, Máquina, Portales y Objetos
Integra animaciones simples, eficientes y sin simulaciones físicas pesadas en los 4 escenarios:
- Escenario 1: Aparición de la máquina (TM_Appear), activación de luces/bobinas (TM_LightsOn),
  accionamiento de palancas (TM_LeversPull), apertura del portal (TM_PortalOpen),
  pulso de teletransportación (TM_TeleportPulse) y giro continuo del anillo (TM_RingSpin).
- Escenario 2: Giro continuo del vórtice (S2_VortexSpin), levitación de islotes (S2_IsleFloat_0..2),
  flotación giroscópica idle de la pieza temporal (TP_IdleFloat) y recogida (TP_Collect).
- Escenario 3: Rotación engranada de los 4 engranajes murales (S3_GearSpin_0..3),
  pulso idle del botón (Btn_IdlePulse) y activación mecánica del botón único (Btn_Activate).
- Escenario 4: Regreso/estabilización de la máquina (S4_ReturnPulse), aparición festiva de la torta
  (S4_CakeAppear), parpadeo cálido de velas (S4_FlamesFlicker) y celebración de confeti (S4_ConfettiSpin).
"""
import bpy
import math
import os
import sys
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common_utils import (
    clear_scene,
    begin_action,
    push_action_to_nla,
    setup_cinematic_lighting,
    render_preview,
    save_blend,
    export_glb,
)
from stage5_scenes import (
    populate_scene1_birthday,
    populate_scene2_dimension,
    populate_scene3_workshop,
    populate_scene4_return,
)


def make_linear_interpolation(act):
    """Configura interpolación lineal en rotaciones continuas si aplica."""
    if not hasattr(act, "layers"):
        return
    for layer in act.layers:
        for strip in getattr(layer, "strips", []):
            for cbag in getattr(strip, "channelbags", []):
                for fc in getattr(cbag, "fcurves", []):
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'LINEAR'


def key_transform(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)


# =========================================================================
# ANIMACIONES ESCENARIO 1 — EL CUMPLEAÑOS
# =========================================================================

def animate_scene1(tm):
    root = tm["root"]
    lights = tm["lights"]
    coils = tm["coils"]
    levers = tm["levers"]
    p_ring = tm["portal_ring"]
    p_core = tm["portal_core"]

    base_root_loc = tuple(root.location)
    base_ring_loc = tuple(p_ring.location)
    base_core_loc = tuple(p_core.location)
    base_lev_loc = tuple(levers.location)

    # 1. Aparición de la máquina (escala elástica y asentamiento, 36 frames)
    act = begin_action(root, "TM_Appear")
    key_transform(root, 1, loc=(base_root_loc[0], base_root_loc[1], -0.25), scale=(0.05, 0.05, 0.05))
    key_transform(root, 20, loc=(base_root_loc[0], base_root_loc[1], 0.08), scale=(1.05, 1.05, 1.06))
    key_transform(root, 28, loc=(base_root_loc[0], base_root_loc[1], -0.02), scale=(0.98, 0.98, 0.98))
    key_transform(root, 36, loc=base_root_loc, scale=(1.0, 1.0, 1.0))
    push_action_to_nla(root, act)
    root.location = base_root_loc
    root.scale = (1.0, 1.0, 1.0)

    # 2. Activación de luces superiores y pulso de bobinas (32 frames)
    act_l = begin_action(lights, "TM_LightsActivate")
    key_transform(lights, 1, scale=(0.15, 0.15, 0.15))
    key_transform(lights, 14, scale=(1.22, 1.22, 1.22))
    key_transform(lights, 24, scale=(0.94, 0.94, 0.94))
    key_transform(lights, 32, scale=(1.0, 1.0, 1.0))
    push_action_to_nla(lights, act_l)
    lights.scale = (1.0, 1.0, 1.0)

    act_c = begin_action(coils, "TM_CoilsPulse")
    key_transform(coils, 1, scale=(1.0, 1.0, 1.0))
    key_transform(coils, 24, scale=(1.03, 1.03, 1.04))
    key_transform(coils, 48, scale=(1.0, 1.0, 1.0))
    push_action_to_nla(coils, act_c)
    coils.scale = (1.0, 1.0, 1.0)

    # 3. Accionamiento de palancas para iniciar viaje (28 frames)
    act_lev = begin_action(levers, "TM_LeversPull")
    key_transform(levers, 1, loc=base_lev_loc, rot=(0.0, 0.0, 0.0))
    key_transform(levers, 16, loc=base_lev_loc, rot=(math.radians(38.0), 0.0, 0.0))
    key_transform(levers, 28, loc=base_lev_loc, rot=(math.radians(32.0), 0.0, 0.0))
    push_action_to_nla(levers, act_lev)
    levers.rotation_euler = (0.0, 0.0, 0.0)

    # 4. Giro mecánico del anillo del portal (loop 72 frames)
    act_ring = begin_action(p_ring, "TM_RingSpin")
    key_transform(p_ring, 1, loc=base_ring_loc, rot=(0.0, 0.0, 0.0))
    key_transform(p_ring, 73, loc=base_ring_loc, rot=(0.0, 2.0 * math.pi, 0.0))
    make_linear_interpolation(act_ring)
    push_action_to_nla(p_ring, act_ring)
    p_ring.rotation_euler = (0.0, 0.0, 0.0)

    # 5. Apertura del portal y pulso de teletransportación
    act_open = begin_action(p_core, "TM_PortalOpen")
    key_transform(p_core, 1, loc=base_core_loc, rot=(0.0, 0.0, 0.0), scale=(0.02, 1.0, 0.02))
    key_transform(p_core, 22, loc=base_core_loc, rot=(0.0, -1.8, 0.0), scale=(1.12, 1.0, 1.12))
    key_transform(p_core, 36, loc=base_core_loc, rot=(0.0, -3.14, 0.0), scale=(1.0, 1.0, 1.0))
    push_action_to_nla(p_core, act_open)

    act_tp = begin_action(p_core, "TM_TeleportPulse")
    key_transform(p_core, 1, loc=base_core_loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0))
    key_transform(p_core, 12, loc=base_core_loc, rot=(0.0, -2.2, 0.0), scale=(1.32, 1.4, 1.32))
    key_transform(p_core, 28, loc=base_core_loc, rot=(0.0, -6.28, 0.0), scale=(0.85, 1.0, 0.85))
    key_transform(p_core, 36, loc=base_core_loc, rot=(0.0, -6.28, 0.0), scale=(1.0, 1.0, 1.0))
    push_action_to_nla(p_core, act_tp)
    p_core.rotation_euler = (0.0, 0.0, 0.0)
    p_core.scale = (1.0, 1.0, 1.0)


# =========================================================================
# ANIMACIONES ESCENARIO 2 — DIMENSIÓN DESCONOCIDA
# =========================================================================

def animate_scene2(refs):
    vortex = refs["portal_vortex"]
    piece = refs["temporal_piece"]
    isles = refs["floating_isles"]

    # Vórtice dimensional girando (loop 60 frames)
    v_loc = tuple(vortex.location)
    act_v = begin_action(vortex, "S2_VortexSpin")
    key_transform(vortex, 1, loc=v_loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0))
    key_transform(vortex, 31, loc=v_loc, rot=(0.0, math.pi, 0.0), scale=(1.05, 1.0, 1.05))
    key_transform(vortex, 61, loc=v_loc, rot=(0.0, 2.0 * math.pi, 0.0), scale=(1.0, 1.0, 1.0))
    make_linear_interpolation(act_v)
    push_action_to_nla(vortex, act_v)
    vortex.rotation_euler = (0.0, 0.0, 0.0)

    # Islotes flotantes con fase escalonada
    for idx, isle in enumerate(isles):
        b_loc = tuple(isle.location)
        act_i = begin_action(isle, f"S2_IsleFloat_{idx}")
        dz = 0.14 if idx % 2 == 0 else -0.14
        key_transform(isle, 1, loc=b_loc, rot=(0.0, 0.0, 0.0))
        key_transform(isle, 37, loc=(b_loc[0], b_loc[1], b_loc[2] + dz), rot=(0.0, 0.0, math.radians(15.0)))
        key_transform(isle, 73, loc=b_loc, rot=(0.0, 0.0, 0.0))
        push_action_to_nla(isle, act_i)
        isle.location = b_loc
        isle.rotation_euler = (0.0, 0.0, 0.0)

    # Pieza Temporal: Idle flotando y girando + Recogida (TP_Collect)
    p_loc = tuple(piece.location)
    p_sc = tuple(piece.scale)

    act_pidle = begin_action(piece, "TP_IdleFloat")
    key_transform(piece, 1, loc=p_loc, rot=(0.0, 0.0, 0.0), scale=p_sc)
    key_transform(piece, 31, loc=(p_loc[0], p_loc[1], p_loc[2] + 0.14), rot=(0.15, 0.0, math.pi), scale=p_sc)
    key_transform(piece, 61, loc=p_loc, rot=(0.0, 0.0, 2.0 * math.pi), scale=p_sc)
    make_linear_interpolation(act_pidle)
    push_action_to_nla(piece, act_pidle)

    act_pcol = begin_action(piece, "TP_Collect")
    key_transform(piece, 1, loc=p_loc, rot=(0.0, 0.0, 0.0), scale=p_sc)
    key_transform(piece, 12, loc=(p_loc[0], p_loc[1], p_loc[2] + 0.55), rot=(0.25, 0.25, 2.8), scale=(1.55, 1.55, 1.55))
    key_transform(piece, 26, loc=(p_loc[0], p_loc[1], p_loc[2] + 1.15), rot=(0.5, 0.5, 6.28), scale=(0.01, 0.01, 0.01))
    push_action_to_nla(piece, act_pcol)

    piece.location = p_loc
    piece.rotation_euler = (0.0, 0.0, 0.0)
    piece.scale = p_sc


# =========================================================================
# ANIMACIONES ESCENARIO 3 — TALLER DEL INVENTOR
# =========================================================================

def animate_scene3(refs):
    button = refs["artifact"]["button"]
    gears = refs["wall_gears"]

    # Rotación engranada real de los 4 engranajes murales (72 frames loop)
    # Engranaje 0 central gira +2pi, los acoplados 1, 2, 3 giran en sentido inverso
    directions = [1.0, -1.0, -1.0, -1.0]
    for idx, (gear, dir_s) in enumerate(zip(gears, directions)):
        g_loc = tuple(gear.location)
        act_g = begin_action(gear, f"S3_GearSpin_{idx}")
        key_transform(gear, 1, loc=g_loc, rot=(math.radians(90), 0.0, 0.0))
        key_transform(gear, 73, loc=g_loc, rot=(math.radians(90), dir_s * 2.0 * math.pi, 0.0))
        make_linear_interpolation(act_g)
        push_action_to_nla(gear, act_g)
        gear.rotation_euler = (math.radians(90), 0.0, 0.0)

    # Botón único interactivo: pulso de espera (Btn_IdlePulse) y pulsación mecánica (Btn_Activate)
    b_loc = tuple(button.location)
    act_bidle = begin_action(button, "Btn_IdlePulse")
    key_transform(button, 1, loc=b_loc, scale=(1.0, 1.0, 1.0))
    key_transform(button, 21, loc=(b_loc[0], b_loc[1], b_loc[2] + 0.015), scale=(1.05, 1.05, 1.05))
    key_transform(button, 41, loc=b_loc, scale=(1.0, 1.0, 1.0))
    push_action_to_nla(button, act_bidle)

    act_bpress = begin_action(button, "Btn_Activate")
    key_transform(button, 1, loc=b_loc, scale=(1.0, 1.0, 1.0))
    key_transform(button, 8, loc=(b_loc[0], b_loc[1], b_loc[2] - 0.058), scale=(1.04, 1.04, 0.82))
    key_transform(button, 18, loc=(b_loc[0], b_loc[1], b_loc[2] + 0.012), scale=(1.08, 1.08, 1.05))
    key_transform(button, 28, loc=(b_loc[0], b_loc[1], b_loc[2] - 0.030), scale=(1.0, 1.0, 0.95))
    push_action_to_nla(button, act_bpress)

    button.location = b_loc
    button.scale = (1.0, 1.0, 1.0)


# =========================================================================
# ANIMACIONES ESCENARIO 4 — REGRESO Y CELEBRACIÓN
# =========================================================================

def animate_scene4(refs):
    tm = refs["time_machine"]
    cake_root = refs["cake_set"]["root"]
    flames = refs["cake_set"]["flames"]
    confetti = refs["confetti"]

    # Máquina del tiempo estabilizándose al regresar + anillo girando suave
    p_core = tm["portal_core"]
    p_ring = tm["portal_ring"]
    c_loc = tuple(p_core.location)
    r_loc = tuple(p_ring.location)

    act_ret = begin_action(p_core, "S4_ReturnArrival")
    key_transform(p_core, 1, loc=c_loc, rot=(0.0, 0.0, 0.0), scale=(1.35, 1.2, 1.35))
    key_transform(p_core, 20, loc=c_loc, rot=(0.0, -3.14, 0.0), scale=(0.92, 1.0, 0.92))
    key_transform(p_core, 40, loc=c_loc, rot=(0.0, -6.28, 0.0), scale=(1.0, 1.0, 1.0))
    push_action_to_nla(p_core, act_ret)
    p_core.rotation_euler = (0.0, 0.0, 0.0)
    p_core.scale = (1.0, 1.0, 1.0)

    act_rspin = begin_action(p_ring, "S4_RingSpin")
    key_transform(p_ring, 1, loc=r_loc, rot=(0.0, 0.0, 0.0))
    key_transform(p_ring, 97, loc=r_loc, rot=(0.0, 2.0 * math.pi, 0.0))
    make_linear_interpolation(act_rspin)
    push_action_to_nla(p_ring, act_rspin)
    p_ring.rotation_euler = (0.0, 0.0, 0.0)

    # Aparición festiva de la torta y parpadeo de llamas de las velas
    ck_loc = tuple(cake_root.location)
    ck_sc = tuple(cake_root.scale)
    act_cake = begin_action(cake_root, "S4_CakeAppear")
    key_transform(cake_root, 1, loc=(ck_loc[0], ck_loc[1], ck_loc[2] + 0.35), scale=(0.05, 0.05, 0.05))
    key_transform(cake_root, 16, loc=ck_loc, scale=(ck_sc[0] * 1.12, ck_sc[1] * 1.12, ck_sc[2] * 1.14))
    key_transform(cake_root, 24, loc=ck_loc, scale=(ck_sc[0] * 0.96, ck_sc[1] * 0.96, ck_sc[2] * 0.95))
    key_transform(cake_root, 32, loc=ck_loc, scale=ck_sc)
    push_action_to_nla(cake_root, act_cake)
    cake_root.location = ck_loc
    cake_root.scale = ck_sc

    act_fl = begin_action(flames, "S4_FlamesFlicker")
    key_transform(flames, 1, scale=(1.0, 1.0, 1.0))
    key_transform(flames, 8, scale=(1.06, 0.95, 1.12))
    key_transform(flames, 16, scale=(0.95, 1.05, 0.92))
    key_transform(flames, 24, scale=(1.04, 1.04, 1.08))
    key_transform(flames, 33, scale=(1.0, 1.0, 1.0))
    push_action_to_nla(flames, act_fl)
    flames.scale = (1.0, 1.0, 1.0)

    # Lluvia y giro festivo de la nube de confeti 3D (72 frames loop)
    act_cf = begin_action(confetti, "S4_ConfettiCelebrate")
    key_transform(confetti, 1, loc=(0.0, 0.0, 0.22), rot=(0.0, 0.0, 0.0))
    key_transform(confetti, 37, loc=(0.0, 0.0, -0.18), rot=(0.06, -0.05, math.pi))
    key_transform(confetti, 73, loc=(0.0, 0.0, 0.22), rot=(0.0, 0.0, 2.0 * math.pi))
    make_linear_interpolation(act_cf)
    push_action_to_nla(confetti, act_cf)
    confetti.location = (0.0, 0.0, 0.0)
    confetti.rotation_euler = (0.0, 0.0, 0.0)


def build_all_animated_scenes():
    jobs = [
        ("scene1_birthday", populate_scene1_birthday, animate_scene1, "#0D152B", "#FFB469", "#1FE0C8", "#7A3EF0", (0.0, -5.8, 2.65), (0.0, 0.6, 1.15)),
        ("scene2_dimension", populate_scene2_dimension, animate_scene2, "#120B29", "#A86BFF", "#1FE0C8", "#FF8C42", (0.3, -5.9, 2.75), (-0.1, 0.8, 1.05)),
        ("scene3_workshop", populate_scene3_workshop, animate_scene3, "#10182E", "#FFB963", "#1FE0C8", "#C96A3B", (0.0, -5.8, 2.75), (0.0, 0.7, 1.20)),
        ("scene4_return", populate_scene4_return, animate_scene4, "#121A36", "#FFD075", "#1FE0C8", "#B85CFF", (0.2, -5.9, 2.75), (0.0, 0.5, 1.15)),
    ]

    for slug, pop_fn, anim_fn, bg_h, key_h, rim_h, fill_h, cam_loc, cam_tgt in jobs:
        clear_scene(keep_materials=False)
        refs = pop_fn()
        anim_fn(refs)
        glb_path = export_glb(f"{slug}.glb", export_animations=True)
        setup_cinematic_lighting(bg_hex=bg_h, key_hex=key_h, rim_hex=rim_h, fill_hex=fill_h, energy_scale=1.35)

        # Renderizar un fotograma intermedio activo para verificar que las animaciones no deformen la escena
        bpy.context.scene.frame_set(18)
        if slug == "scene3_workshop":
            render_preview(
                "stage6_scene3_animated_check.png",
                cam_location=cam_loc,
                cam_target=cam_tgt,
                resolution=(1152, 720),
                lens=34,
            )
        bpy.context.scene.frame_set(1)
        blend_path = save_blend(f"{slug}.blend")
        print(f"STAGE6_ANIM_OK | {slug} | blend={blend_path} | glb={glb_path}")


if __name__ == "__main__":
    build_all_animated_scenes()
