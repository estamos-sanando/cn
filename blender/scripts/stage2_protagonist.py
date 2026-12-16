"""
stage2_protagonist.py — ETAPA 2: Modelado, Rigging y Animación del Protagonista
Personaje humano estilizado (~1.65 m) con estética retrofuturista años 80.
Partes modeladas individualmente: cabeza, cabello por mechones, cuello, torso,
chaqueta ochentera, camiseta, detalles/insignia, brazos, manos con pulgar,
piernas, calzado retro, ojos con iris/pupila/brillo, cejas, nariz y boca.
Animaciones exportadas en NLA: Idle, Walk, ArmsMove, Surprise, Celebrate.
"""
import bpy
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common_utils import (
    clear_scene,
    add_rounded_box,
    add_cylinder,
    add_uv_sphere,
    add_lathe_object,
    add_torus,
    add_tube_curve,
    bind_rigid_parts_to_bones,
    begin_action,
    push_action_to_nla,
    reset_pose,
    key_all_bones,
    setup_cinematic_lighting,
    render_preview,
    save_blend,
    export_glb,
    link_obj,
)
from stage1_materials import ensure_material_library
from character_materials import ensure_character_materials


def create_protagonist_armature():
    """Crea el esqueleto articulado del protagonista (altura ~1.65 m, mirando hacia -Y)."""
    arm_data = bpy.data.armatures.new("Protagonist_Armature")
    arm_obj = bpy.data.objects.new("Protagonist_Rig", arm_data)
    link_obj(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def make_bone(name, head, tail, parent=None):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent is not None:
            b.parent = eb[parent]
        return b

    make_bone("Root", (0, 0, 0.0), (0, 0, 0.25))
    make_bone("Hips", (0, 0, 0.78), (0, 0, 0.90), "Root")
    make_bone("Spine", (0, 0, 0.90), (0, 0, 1.06), "Hips")
    make_bone("Chest", (0, 0, 1.06), (0, 0, 1.25), "Spine")
    make_bone("Neck", (0, 0, 1.25), (0, 0, 1.33), "Chest")
    make_bone("Head", (0, 0, 1.33), (0, 0, 1.62), "Neck")

    # Huesos faciales expresivos
    make_bone("Brow.L", (0.065, -0.145, 1.49), (0.115, -0.145, 1.495), "Head")
    make_bone("Brow.R", (-0.065, -0.145, 1.49), (-0.115, -0.145, 1.495), "Head")
    make_bone("Mouth", (0.0, -0.148, 1.385), (0.0, -0.175, 1.385), "Head")

    # Extremidades superiores e inferiores simétricas (L = +X, R = -X)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        make_bone(f"UpperArm.{side}", (sx * 0.19, 0.0, 1.21), (sx * 0.34, 0.0, 1.01), "Chest")
        make_bone(f"ForeArm.{side}", (sx * 0.34, 0.0, 1.01), (sx * 0.44, -0.02, 0.81), f"UpperArm.{side}")
        make_bone(f"Hand.{side}", (sx * 0.44, -0.02, 0.81), (sx * 0.48, -0.03, 0.70), f"ForeArm.{side}")

        make_bone(f"Thigh.{side}", (sx * 0.105, 0.0, 0.78), (sx * 0.11, 0.0, 0.44), "Hips")
        make_bone(f"Shin.{side}", (sx * 0.11, 0.0, 0.44), (sx * 0.11, 0.0, 0.11), f"Thigh.{side}")
        make_bone(f"Foot.{side}", (sx * 0.11, 0.01, 0.11), (sx * 0.11, -0.16, 0.04), f"Shin.{side}")

    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def model_protagonist_parts(mats):
    """Cumpleañero adulto de cabeza rapada, barba corta y remera verde."""
    parts = []  # Lista de tuplas (obj, bone_name)

    # 1. Rostro adulto redondeado, orejas y cuero cabelludo rapado.
    head_profile = [
        (0.045, 1.325),
        (0.105, 1.345),
        (0.151, 1.385),
        (0.170, 1.445),
        (0.164, 1.515),
        (0.130, 1.575),
        (0.060, 1.610),
    ]
    head = add_lathe_object("Head_RoundedShaved", head_profile, segments=24, mat=mats["Mat_Skin_Warm"])
    head.scale = (1.04, 0.98, 1.0)
    parts.append((head, "Head"))

    for side, sx in (("L", 1.0), ("R", -1.0)):
        ear = add_uv_sphere(
            f"Ear_{side}", radius=0.036, u_segments=14, v_segments=10,
            scale=(0.55, 0.82, 1.25), location=(sx * 0.166, -0.005, 1.445),
            mat=mats["Mat_Skin_Warm"]
        )
        parts.append((ear, "Head"))

    # Cejas pobladas, ojos oscuros, nariz redondeada, bigote y barba corta.
    for side, sx in (("L", 1.0), ("R", -1.0)):
        eye_white = add_uv_sphere(
            f"Eye_Sclera_{side}", radius=0.032, u_segments=14, v_segments=12,
            scale=(0.98, 0.45, 1.12), location=(sx * 0.061, -0.150, 1.462),
            mat=mats["Mat_Cream_Frosting"]
        )
        pupil = add_uv_sphere(
            f"Eye_Pupil_{side}", radius=0.020, u_segments=12, v_segments=10,
            scale=(0.9, 0.45, 1.1), location=(sx * 0.059, -0.162, 1.462),
            mat=mats["Mat_Eye_Dark"]
        )
        spark = add_uv_sphere(
            f"Eye_Highlight_{side}", radius=0.0065, u_segments=8, v_segments=8,
            location=(sx * 0.066, -0.168, 1.473),
            mat=mats["Mat_Cream_Frosting"]
        )
        parts.extend([(eye_white, "Head"), (pupil, "Head"), (spark, "Head")])

        brow = add_rounded_box(
            f"Eyebrow_{side}", size=(0.067, 0.020, 0.018),
            location=(sx * 0.063, -0.155, 1.510),
            rotation=(0, sx * math.radians(-5), sx * math.radians(4)),
            bevel_width=0.007, mat=mats["Mat_Hair_Chestnut"]
        )
        parts.append((brow, f"Brow.{side}"))

    nose = add_uv_sphere(
        "Nose", radius=0.024, u_segments=14, v_segments=10,
        scale=(0.9, 1.12, 0.9), location=(0.0, -0.172, 1.432),
        mat=mats["Mat_Skin_Warm"]
    )
    parts.append((nose, "Head"))

    for side, sx in (("L", 1.0), ("R", -1.0)):
        beard_side = add_uv_sphere(
            f"Beard_Jaw_{side}", radius=0.031, u_segments=14, v_segments=10,
            scale=(1.0, 0.82, 1.0), location=(sx * 0.101, -0.099, 1.378),
            mat=mats["Mat_Hair_Chestnut"]
        )
        sideburn = add_tube_curve(
            f"Beard_Sideburn_{side}",
            [(sx * 0.151, -0.065, 1.47), (sx * 0.158, -0.103, 1.425), (sx * 0.132, -0.120, 1.385)],
            radius=0.013, bevel_res=3, taper_end=0.75, mat=mats["Mat_Hair_Chestnut"]
        )
        parts.extend([(beard_side, "Head"), (sideburn, "Head")])

    chin_beard = add_uv_sphere(
        "Beard_ShortChin", radius=0.043, u_segments=14, v_segments=10,
        scale=(1.15, 0.62, 0.46), location=(0.0, -0.105, 1.354),
        mat=mats["Mat_Hair_Chestnut"]
    )
    parts.append((chin_beard, "Head"))

    moustache = add_tube_curve(
        "Moustache_Short",
        [(-0.052, -0.172, 1.405), (-0.025, -0.181, 1.398), (0.0, -0.183, 1.402),
         (0.025, -0.181, 1.398), (0.052, -0.172, 1.405)],
        radius=0.009, bevel_res=3, taper_end=0.8, mat=mats["Mat_Hair_Chestnut"]
    )
    parts.append((moustache, "Head"))

    mouth = add_tube_curve(
        "Mouth_Smile",
        [(-0.034, -0.151, 1.382), (-0.017, -0.157, 1.375), (0.0, -0.159, 1.374),
         (0.017, -0.157, 1.375), (0.034, -0.151, 1.382)],
        radius=0.0055, bevel_res=3, taper_end=0.85, mat=mats["Mat_Eye_Dark"]
    )
    parts.append((mouth, "Mouth"))

    # 2. Cuello y remera verde de manga corta.
    neck = add_cylinder(
        "Neck_Mesh", radius1=0.056, radius2=0.049, depth=0.11, segments=16,
        location=(0, 0.005, 1.285), mat=mats["Mat_Skin_Warm"]
    )
    parts.append((neck, "Neck"))

    shirt = add_rounded_box(
        "Birthday_GreenTee", size=(0.35, 0.205, 0.37), location=(0, 0.0, 1.065),
        bevel_width=0.055, mat=mats["Mat_Birthday_Shirt_Green"]
    )
    collar = add_torus(
        "Tee_Collar", major_radius=0.072, minor_radius=0.012, major_seg=18, minor_seg=8,
        location=(0, -0.005, 1.252), scale=(1.08, 0.82, 1.0),
        mat=mats["Mat_Birthday_Shirt_Green"]
    )
    hem = add_rounded_box(
        "Tee_Hem", size=(0.325, 0.208, 0.035), location=(0, 0.0, 0.891),
        bevel_width=0.012, mat=mats["Mat_Birthday_Shirt_Green"]
    )
    parts.extend([(shirt, "Chest"), (collar, "Chest"), (hem, "Chest")])

    for side, sx in (("L", 1.0), ("R", -1.0)):
        sleeve = add_tube_curve(
            f"Tee_Sleeve_{side}",
            [(sx * 0.165, 0.0, 1.215), (sx * 0.245, 0.0, 1.165), (sx * 0.285, 0.0, 1.075)],
            radius=0.067, bevel_res=4, taper_end=0.95, mat=mats["Mat_Birthday_Shirt_Green"]
        )
        sleeve_cuff = add_torus(
            f"Tee_Cuff_{side}", major_radius=0.053, minor_radius=0.009, major_seg=14, minor_seg=6,
            location=(sx * 0.286, 0.0, 1.075), rotation=(0, sx * math.radians(-28), 0),
            mat=mats["Mat_Birthday_Shirt_Green"]
        )
        parts.extend([(sleeve, f"UpperArm.{side}"), (sleeve_cuff, f"UpperArm.{side}")])

    # Estampado gráfico de reloj y estrella, plano sobre la tela (no es un pin).
    logo_ring = add_torus(
        "Birthday_Print_ClockRing", major_radius=0.047, minor_radius=0.0045,
        major_seg=20, minor_seg=6, location=(0.045, -0.107, 1.115),
        rotation=(math.radians(90), 0, 0), mat=mats["Mat_Cream_Frosting"]
    )
    logo_hand_a = add_tube_curve(
        "Birthday_Print_ClockHandA",
        [(0.045, -0.113, 1.115), (0.045, -0.114, 1.149)],
        radius=0.004, bevel_res=3, taper_end=0.9, mat=mats["Mat_Cream_Frosting"]
    )
    logo_hand_b = add_tube_curve(
        "Birthday_Print_ClockHandB",
        [(0.045, -0.114, 1.115), (0.020, -0.114, 1.103)],
        radius=0.004, bevel_res=3, taper_end=0.9, mat=mats["Mat_Cream_Frosting"]
    )
    logo_star = add_tube_curve(
        "Birthday_Print_Star",
        [(-0.055, -0.112, 1.147), (-0.045, -0.113, 1.126), (-0.065, -0.113, 1.134),
         (-0.044, -0.113, 1.134), (-0.060, -0.112, 1.151)],
        radius=0.0045, bevel_res=3, taper_end=0.85, mat=mats["Mat_AntiqueGold_Brass"]
    )
    parts.extend([(logo_ring, "Chest"), (logo_hand_a, "Chest"), (logo_hand_b, "Chest"), (logo_star, "Chest")])

    # Pelvis y cintura sin chaqueta; el pantalón queda claramente separado de la remera.
    pelvis = add_uv_sphere(
        "Pelvis_Jeans", radius=0.15, u_segments=18, v_segments=12,
        scale=(1.05, 0.80, 0.68), location=(0, 0.005, 0.79),
        mat=mats["Mat_Jeans_LightBlue"]
    )
    waistband = add_rounded_box(
        "Jeans_Waistband", size=(0.30, 0.19, 0.065), location=(0, 0.004, 0.855),
        bevel_width=0.022, mat=mats["Mat_Jeans_LightBlue"]
    )
    fly = add_rounded_box(
        "Jeans_FlySeam", size=(0.012, 0.012, 0.105), location=(0, -0.098, 0.795),
        bevel_width=0.004, mat=mats["Mat_DeepNavy_Metal"]
    )
    parts.extend([(pelvis, "Hips"), (waistband, "Hips"), (fly, "Hips")])

    # 3. Brazos adultos: manga corta verde, antebrazos descubiertos y manos.
    for side, sx in (("L", 1.0), ("R", -1.0)):
        upper_arm = add_tube_curve(
            f"UpperArm_Skin_{side}",
            [(sx * 0.19, 0.0, 1.205), (sx * 0.27, 0.0, 1.10), (sx * 0.34, 0.0, 1.005)],
            radius=0.047, bevel_res=5, taper_end=0.86, mat=mats["Mat_Skin_Warm"]
        )
        elbow = add_uv_sphere(
            f"Elbow_Skin_{side}", radius=0.043, u_segments=12, v_segments=10,
            location=(sx * 0.34, 0.0, 1.005), mat=mats["Mat_Skin_Warm"]
        )
        fore_arm = add_tube_curve(
            f"Forearm_Skin_{side}",
            [(sx * 0.34, 0.0, 1.005), (sx * 0.39, -0.01, 0.91), (sx * 0.432, -0.018, 0.835)],
            radius=0.038, bevel_res=5, taper_end=0.78, mat=mats["Mat_Skin_Warm"]
        )
        palm = add_rounded_box(
            f"Hand_Palm_{side}", size=(0.048, 0.062, 0.072),
            location=(sx * 0.458, -0.024, 0.770),
            rotation=(0, sx * math.radians(-20), 0),
            bevel_width=0.016, mat=mats["Mat_Skin_Warm"]
        )
        fingers = add_rounded_box(
            f"Hand_Fingers_{side}", size=(0.042, 0.056, 0.054),
            location=(sx * 0.472, -0.026, 0.722),
            rotation=(0, sx * math.radians(-12), 0),
            bevel_width=0.015, mat=mats["Mat_Skin_Warm"]
        )
        thumb = add_rounded_box(
            f"Hand_Thumb_{side}", size=(0.024, 0.026, 0.044),
            location=(sx * 0.438, -0.056, 0.760),
            rotation=(math.radians(24), sx * math.radians(15), 0),
            bevel_width=0.010, mat=mats["Mat_Skin_Warm"]
        )
        parts.extend([
            (upper_arm, f"UpperArm.{side}"),
            (elbow, f"ForeArm.{side}"),
            (fore_arm, f"ForeArm.{side}"),
            (palm, f"Hand.{side}"),
            (fingers, f"Hand.{side}"),
            (thumb, f"Hand.{side}"),
        ])

    # 4. Jeans celestes de corte recto y zapatillas oscuras.
    for side, sx in (("L", 1.0), ("R", -1.0)):
        hip_joint = add_uv_sphere(
            f"Jeans_HipJoint_{side}", radius=0.078, u_segments=14, v_segments=10,
            location=(sx * 0.108, 0.0, 0.775), mat=mats["Mat_Jeans_LightBlue"]
        )
        thigh = add_cylinder(
            f"Jeans_Thigh_{side}", radius1=0.077, radius2=0.085, depth=0.34, segments=18,
            location=(sx * 0.108, 0.0, 0.605), mat=mats["Mat_Jeans_LightBlue"]
        )
        knee = add_uv_sphere(
            f"Jeans_Knee_{side}", radius=0.077, u_segments=14, v_segments=10,
            location=(sx * 0.11, -0.004, 0.44), mat=mats["Mat_Jeans_LightBlue"]
        )
        shin = add_cylinder(
            f"Jeans_Shin_{side}", radius1=0.067, radius2=0.077, depth=0.31, segments=18,
            location=(sx * 0.11, 0.0, 0.28), mat=mats["Mat_Jeans_LightBlue"]
        )
        cuff = add_torus(
            f"Jeans_Hem_{side}", major_radius=0.066, minor_radius=0.009, major_seg=16, minor_seg=6,
            location=(sx * 0.11, 0.0, 0.135), mat=mats["Mat_Jeans_LightBlue"]
        )

        shoe_sole = add_rounded_box(
            f"Shoe_Sole_{side}", size=(0.112, 0.23, 0.034),
            location=(sx * 0.11, -0.048, 0.018), bevel_width=0.012,
            mat=mats["Mat_Sneaker_Dark"]
        )
        shoe_body = add_rounded_box(
            f"Shoe_Body_{side}", size=(0.102, 0.195, 0.070),
            location=(sx * 0.11, -0.036, 0.064), bevel_width=0.022,
            mat=mats["Mat_Sneaker_Dark"]
        )
        shoe_collar = add_cylinder(
            f"Shoe_Ankle_{side}", radius1=0.048, radius2=0.050, depth=0.055, segments=14,
            location=(sx * 0.11, 0.002, 0.108), mat=mats["Mat_Sneaker_Dark"]
        )
        parts.extend([
            (hip_joint, f"Thigh.{side}"),
            (thigh, f"Thigh.{side}"),
            (knee, f"Shin.{side}"),
            (shin, f"Shin.{side}"),
            (cuff, f"Shin.{side}"),
            (shoe_sole, f"Foot.{side}"),
            (shoe_body, f"Foot.{side}"),
            (shoe_collar, f"Foot.{side}"),
        ])

    return parts


def animate_protagonist(arm_obj):
    """Crea y empuja a NLA las 5 animaciones obligatorias: Idle, Walk, ArmsMove, Surprise, Celebrate."""
    pb = arm_obj.pose.bones

    # 1. IDLE (frames 1..49, respiración cálida, mirada viva)
    act_idle = begin_action(arm_obj, "Idle")
    for f, phase in ((1, 0.0), (13, 0.5 * math.pi), (25, math.pi), (37, 1.5 * math.pi), (49, 2.0 * math.pi)):
        reset_pose(arm_obj)
        s = math.sin(phase)
        c = math.cos(phase)
        pb["Hips"].location = (0, 0, 0.012 * s)
        pb["Chest"].rotation_euler = (math.radians(2.2) * s, 0, math.radians(1.8) * c)
        pb["Head"].rotation_euler = (math.radians(-2.5) * s, math.radians(2.0) * c, math.radians(3.5) * s)
        pb["UpperArm.L"].rotation_euler = (math.radians(4.0) * s, 0, math.radians(-4.0))
        pb["UpperArm.R"].rotation_euler = (math.radians(-4.0) * s, 0, math.radians(4.0))
        pb["ForeArm.L"].rotation_euler = (math.radians(12.0 + 3.0 * s), 0, 0)
        pb["ForeArm.R"].rotation_euler = (math.radians(12.0 - 3.0 * s), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act_idle)

    # 2. WALK (frames 1..33, ciclo de caminata enérgico)
    act_walk = begin_action(arm_obj, "Walk")
    for idx in range(9):
        f = 1 + idx * 4
        ang = (2.0 * math.pi * idx) / 8.0
        s = math.sin(ang)
        bounce = abs(math.cos(ang)) * 0.032
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0, bounce)
        pb["Hips"].rotation_euler = (0, math.radians(3.0) * s, math.radians(-4.5) * s)
        pb["Chest"].rotation_euler = (math.radians(4.0), 0, math.radians(5.5) * s)
        pb["Head"].rotation_euler = (math.radians(-2.0), 0, math.radians(-3.0) * s)

        pb["Thigh.L"].rotation_euler = (math.radians(28.0) * s, 0, 0)
        pb["Thigh.R"].rotation_euler = (math.radians(-28.0) * s, 0, 0)
        pb["Shin.L"].rotation_euler = (math.radians(-max(0.0, -s) * 34.0 - 6.0), 0, 0)
        pb["Shin.R"].rotation_euler = (math.radians(-max(0.0, s) * 34.0 - 6.0), 0, 0)
        pb["Foot.L"].rotation_euler = (math.radians(-10.0 * s), 0, 0)
        pb["Foot.R"].rotation_euler = (math.radians(10.0 * s), 0, 0)

        pb["UpperArm.L"].rotation_euler = (math.radians(-24.0) * s, 0, math.radians(-5.0))
        pb["UpperArm.R"].rotation_euler = (math.radians(24.0) * s, 0, math.radians(5.0))
        pb["ForeArm.L"].rotation_euler = (math.radians(22.0 + 10.0 * max(0.0, -s)), 0, 0)
        pb["ForeArm.R"].rotation_euler = (math.radians(22.0 + 10.0 * max(0.0, s)), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act_walk)

    # 3. ARMSMOVE (frames 1..41, movimiento expresivo de brazos / interacción)
    act_arms = begin_action(arm_obj, "ArmsMove")
    arms_keyframes = [
        (1, 0.0, 0.0, 0.0),
        (11, 52.0, 35.0, 6.0),
        (21, 68.0, 20.0, -8.0),
        (31, 48.0, 38.0, 5.0),
        (41, 0.0, 0.0, 0.0),
    ]
    for f, raise_deg, bend_deg, head_yaw in arms_keyframes:
        reset_pose(arm_obj)
        pb["Chest"].rotation_euler = (math.radians(4.0 if raise_deg > 0 else 0), 0, math.radians(head_yaw * 0.5))
        pb["Head"].rotation_euler = (math.radians(-5.0 if raise_deg > 0 else 0), 0, math.radians(head_yaw))
        pb["UpperArm.R"].rotation_euler = (math.radians(raise_deg), 0, math.radians(12.0 if raise_deg > 0 else 0))
        pb["ForeArm.R"].rotation_euler = (math.radians(bend_deg), 0, math.radians(-14.0 if raise_deg > 0 else 0))
        pb["UpperArm.L"].rotation_euler = (math.radians(raise_deg * 0.55), 0, math.radians(-10.0 if raise_deg > 0 else 0))
        pb["ForeArm.L"].rotation_euler = (math.radians(bend_deg * 0.8), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act_arms)

    # 4. SURPRISE (frames 1..37, reacción de sorpresa con cejas altas y boca abierta)
    act_surp = begin_action(arm_obj, "Surprise")
    surp_frames = [
        (1, 0.0, 0.0, 0.0),
        (7, 0.075, 1.0, 1.0),
        (18, 0.025, 0.92, 0.9),
        (28, 0.01, 0.5, 0.4),
        (37, 0.0, 0.0, 0.0),
    ]
    for f, jump_z, w, face_w in surp_frames:
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0.03 * w, jump_z)
        pb["Chest"].rotation_euler = (math.radians(-12.0 * w), 0, 0)
        pb["Head"].rotation_euler = (math.radians(-10.0 * w), 0, math.radians(4.0 * w))
        pb["UpperArm.L"].rotation_euler = (math.radians(46.0 * w), math.radians(-28.0 * w), math.radians(-22.0 * w))
        pb["UpperArm.R"].rotation_euler = (math.radians(46.0 * w), math.radians(28.0 * w), math.radians(22.0 * w))
        pb["ForeArm.L"].rotation_euler = (math.radians(48.0 * w), 0, 0)
        pb["ForeArm.R"].rotation_euler = (math.radians(48.0 * w), 0, 0)
        pb["Brow.L"].location = (0, 0.018 * face_w, 0)
        pb["Brow.R"].location = (0, 0.018 * face_w, 0)
        pb["Mouth"].location = (0, -0.012 * face_w, 0)
        pb["Mouth"].rotation_euler = (math.radians(18.0 * face_w), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips", "Brow.L", "Brow.R", "Mouth"))
    push_action_to_nla(arm_obj, act_surp)

    # 5. CELEBRATE (frames 1..49, celebración final festiva con saltos y brazos arriba)
    act_cel = begin_action(arm_obj, "Celebrate")
    for idx in range(9):
        f = 1 + idx * 6
        ang = (2.0 * math.pi * idx) / 4.0
        s = math.sin(ang * 0.5)
        hop = max(0.0, math.sin(ang)) * 0.085
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0, hop)
        pb["Hips"].rotation_euler = (0, math.radians(5.0 * s), math.radians(10.0 * s))
        pb["Chest"].rotation_euler = (math.radians(-8.0), math.radians(-4.0 * s), math.radians(-8.0 * s))
        pb["Head"].rotation_euler = (math.radians(-6.0), math.radians(6.0 * s), math.radians(8.0 * s))

        pb["UpperArm.L"].rotation_euler = (math.radians(142.0), math.radians(-18.0 + 14.0 * s), math.radians(-15.0))
        pb["UpperArm.R"].rotation_euler = (math.radians(142.0), math.radians(18.0 + 14.0 * s), math.radians(15.0))
        pb["ForeArm.L"].rotation_euler = (math.radians(20.0 + 12.0 * s), 0, 0)
        pb["ForeArm.R"].rotation_euler = (math.radians(20.0 - 12.0 * s), 0, 0)

        pb["Thigh.L"].rotation_euler = (math.radians(16.0 * (1 if hop > 0.02 else 0)), 0, math.radians(-5.0))
        pb["Thigh.R"].rotation_euler = (math.radians(16.0 * (1 if hop > 0.02 else 0)), 0, math.radians(5.0))
        pb["Shin.L"].rotation_euler = (math.radians(-22.0 * (1 if hop > 0.02 else 0)), 0, 0)
        pb["Shin.R"].rotation_euler = (math.radians(-22.0 * (1 if hop > 0.02 else 0)), 0, 0)

        pb["Brow.L"].location = (0, 0.012, 0)
        pb["Brow.R"].location = (0, 0.012, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips", "Brow.L", "Brow.R", "Mouth"))
    push_action_to_nla(arm_obj, act_cel)
    reset_pose(arm_obj)


def build_protagonist_asset(export_files=True):
    mats = ensure_material_library()
    mats.update(ensure_character_materials())
    arm_obj = create_protagonist_armature()
    parts = model_protagonist_parts(mats)
    mesh_obj = bind_rigid_parts_to_bones(arm_obj, parts, "Protagonist_Mesh")
    animate_protagonist(arm_obj)

    if export_files:
        glb_path = export_glb("protagonist.glb", export_animations=True)
        # Activar solo pista Idle en frame 6 para pose heroica natural en el render QA
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = (tr.name != "Idle")
        bpy.context.scene.frame_set(6)

        # Configurar iluminación y base solo para el archivo .blend y los renders QA
        pedestal = add_cylinder(
            "QA_Pedestal", radius1=0.75, radius2=0.82, depth=0.06, segments=28,
            location=(0, 0, -0.03), mat=mats["Mat_WarmWood_Dark"]
        )
        lights = setup_cinematic_lighting(energy_scale=1.25)
        render_front = render_preview(
            "stage2_protagonist_3quarter.png",
            cam_location=(1.25, -2.55, 1.15),
            cam_target=(0.0, 0.0, 0.86),
            resolution=(820, 960),
            lens=45,
        )
        render_face = render_preview(
            "stage2_protagonist_closeup.png",
            cam_location=(0.32, -1.08, 1.48),
            cam_target=(0.0, 0.0, 1.43),
            resolution=(760, 760),
            lens=55,
        )
        # Restaurar todas las pistas NLA activas antes de guardar el .blend editable
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = False
        bpy.context.scene.frame_set(1)
        bpy.data.objects.remove(pedestal, do_unlink=True)
        blend_path = save_blend("protagonist.blend")
        tri_count = sum(len(p.vertices) - 2 for p in mesh_obj.data.polygons)
        print(f"STAGE2_OK | tris={tri_count} | blend={blend_path} | glb={glb_path} | renders={render_front},{render_face}")

    return arm_obj, mesh_obj


if __name__ == "__main__":
    clear_scene(keep_materials=False)
    build_protagonist_asset(export_files=True)
