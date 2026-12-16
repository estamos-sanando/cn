"""
stage3_char_inventor.py — ETAPA 3 (Personaje B): Inventor Imposible
Inventor extravagante (~1.78 m) conocedor de secretos del tiempo.
Modelado propio: cabeza angulosa expresiva, cabello plateado electrizado, gran bigote
de manillar, gafas multi-lente de relojero en latón y cristal turquesa, abrigo largo
acampanado con solapas de cobre, chaleco dorado, cinturón con herramientas/frasco
y llave cronométrica en la mano derecha.
Animaciones NLA: Idle_Tinker, Gesture_React (gesticular y reaccionar).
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
    add_gear,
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


def create_inventor_armature():
    arm_data = bpy.data.armatures.new("Inventor_Armature")
    arm_obj = bpy.data.objects.new("Inventor_Rig", arm_data)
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
    make_bone("Hips", (0, 0, 0.84), (0, 0, 0.98), "Root")
    make_bone("Chest", (0, 0, 0.98), (0, 0, 1.32), "Hips")
    make_bone("Neck", (0, 0, 1.32), (0, 0, 1.40), "Chest")
    make_bone("Head", (0, 0, 1.40), (0, 0, 1.74), "Neck")
    make_bone("Mustache", (0.0, -0.145, 1.47), (0.0, -0.19, 1.47), "Head")

    for side, sx in (("L", 1.0), ("R", -1.0)):
        make_bone(f"UpperArm.{side}", (sx * 0.21, 0.0, 1.28), (sx * 0.36, 0.0, 1.06), "Chest")
        make_bone(f"ForeArm.{side}", (sx * 0.36, 0.0, 1.06), (sx * 0.46, -0.04, 0.86), f"UpperArm.{side}")
        make_bone(f"Hand.{side}", (sx * 0.46, -0.04, 0.86), (sx * 0.50, -0.06, 0.75), f"ForeArm.{side}")
        make_bone(f"Leg.{side}", (sx * 0.11, 0.0, 0.84), (sx * 0.115, 0.0, 0.12), "Hips")
        make_bone(f"Foot.{side}", (sx * 0.115, 0.01, 0.12), (sx * 0.115, -0.17, 0.04), f"Leg.{side}")

    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def model_inventor_parts(mats):
    parts = []

    # 1. CABEZA EXPRESIVA, BIGOTE, CEJAS Y CABELLO ELECTRIZADO
    head_profile = [
        (0.048, 1.38),
        (0.105, 1.41),
        (0.142, 1.47),
        (0.150, 1.56),
        (0.140, 1.64),
        (0.095, 1.69),
    ]
    head = add_lathe_object("Inv_Head", head_profile, segments=20, mat=mats["Mat_Skin_Warm"])
    head.scale = (0.94, 0.98, 1.0)
    parts.append((head, "Head"))

    for side, sx in (("L", 1.0), ("R", -1.0)):
        ear = add_uv_sphere(
            f"Inv_Ear_{side}", radius=0.036, u_segments=10, v_segments=8,
            scale=(0.5, 0.85, 1.3), location=(sx * 0.142, 0.0, 1.53),
            mat=mats["Mat_Skin_Warm"]
        )
        eye_w = add_uv_sphere(
            f"Inv_EyeW_{side}", radius=0.026, u_segments=12, v_segments=10,
            scale=(0.95, 0.5, 1.1), location=(sx * 0.052, -0.136, 1.545),
            mat=mats["Mat_Cream_Frosting"]
        )
        pupil = add_uv_sphere(
            f"Inv_Pupil_{side}", radius=0.015, u_segments=10, v_segments=8,
            scale=(0.9, 0.5, 1.1), location=(sx * 0.052, -0.146, 1.545),
            mat=mats["Mat_Eye_Dark"]
        )
        spark = add_uv_sphere(
            f"Inv_Spark_{side}", radius=0.005, u_segments=8, v_segments=6,
            location=(sx * 0.058, -0.151, 1.553), mat=mats["Mat_Cream_Frosting"]
        )
        # Cejas pobladas plateadas
        brow = add_tube_curve(
            f"Inv_Brow_{side}",
            [(sx * 0.02, -0.144, 1.578), (sx * 0.058, -0.152, 1.592), (sx * 0.096, -0.138, 1.582)],
            radius=0.015, bevel_res=3, taper_end=0.55, mat=mats["Mat_Hair_Silver"]
        )
        # Gran bigote de manillar simétrico
        stache = add_tube_curve(
            f"Inv_Mustache_{side}",
            [(0.0, -0.152, 1.472), (sx * 0.048, -0.160, 1.468),
             (sx * 0.098, -0.146, 1.475), (sx * 0.125, -0.132, 1.498)],
            radius=0.020, bevel_res=4, taper_end=0.32, mat=mats["Mat_Hair_Silver"]
        )
        parts.extend([
            (ear, "Head"), (eye_w, "Head"), (pupil, "Head"), (spark, "Head"),
            (brow, "Head"), (stache, "Mustache")
        ])

    # Nariz aguileña simpática y sonrisa bajo el bigote
    nose = add_tube_curve(
        "Inv_Nose",
        [(0.0, -0.138, 1.545), (0.0, -0.172, 1.512), (0.0, -0.162, 1.495)],
        radius=0.019, bevel_res=4, taper_end=0.75, mat=mats["Mat_Skin_Warm"]
    )
    chin_beard = add_tube_curve(
        "Inv_Goatee",
        [(0.0, -0.138, 1.425), (0.0, -0.152, 1.395), (0.0, -0.145, 1.365)],
        radius=0.018, bevel_res=3, taper_end=0.3, mat=mats["Mat_Hair_Silver"]
    )
    parts.extend([(nose, "Head"), (chin_beard, "Head")])

    # Cabello blanco/plateado alborotado estilo científico loco 80s
    hair_back = add_uv_sphere(
        "Inv_HairBase", radius=0.148, u_segments=16, v_segments=12,
        scale=(1.04, 0.96, 0.85), location=(0, 0.032, 1.60),
        mat=mats["Mat_Hair_Silver"]
    )
    parts.append((hair_back, "Head"))

    wild_spikes = [
        ("Spike_L1", [(0.11, -0.02, 1.62), (0.21, -0.03, 1.68), (0.28, -0.01, 1.73)], 0.044),
        ("Spike_L2", [(0.12, 0.03, 1.57), (0.23, 0.04, 1.59), (0.30, 0.06, 1.62)], 0.042),
        ("Spike_L3", [(0.11, 0.06, 1.51), (0.20, 0.08, 1.50), (0.26, 0.10, 1.48)], 0.036),
        ("Spike_R1", [(-0.11, -0.02, 1.62), (-0.21, -0.03, 1.68), (-0.28, -0.01, 1.73)], 0.044),
        ("Spike_R2", [(-0.12, 0.03, 1.57), (-0.23, 0.04, 1.59), (-0.30, 0.06, 1.62)], 0.042),
        ("Spike_R3", [(-0.11, 0.06, 1.51), (-0.20, 0.08, 1.50), (-0.26, 0.10, 1.48)], 0.036),
        ("Spike_Top1", [(0.0, 0.0, 1.66), (0.04, -0.04, 1.76), (0.07, -0.07, 1.82)], 0.040),
        ("Spike_Top2", [(-0.03, 0.02, 1.66), (-0.08, 0.0, 1.75), (-0.13, -0.02, 1.80)], 0.038),
    ]
    for sp_name, pts, rad in wild_spikes:
        parts.append((add_tube_curve(sp_name, pts, radius=rad, bevel_res=4, taper_end=0.22, mat=mats["Mat_Hair_Silver"]), "Head"))

    # GAFAS DE RELOJERO MULTI-LENTE EN LA FRENTE
    strap = add_torus(
        "Inv_GoggleStrap", major_radius=0.146, minor_radius=0.014, major_seg=20, minor_seg=8,
        location=(0, 0.005, 1.625), rotation=(math.radians(-10), 0, 0),
        scale=(0.98, 1.03, 1.0), mat=mats["Mat_WarmWood_Dark"]
    )
    parts.append((strap, "Head"))

    for side, sx, l_rad in (("L", 1.0, 0.044), ("R", -1.0, 0.036)):
        g_tube = add_cylinder(
            f"Inv_GoggleRim_{side}", radius1=l_rad, radius2=l_rad, depth=0.038, segments=16,
            location=(sx * 0.058, -0.142, 1.635), rotation=(math.radians(80), 0, sx * math.radians(-8)),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        g_lens = add_cylinder(
            f"Inv_GoggleLens_{side}", radius1=l_rad * 0.82, radius2=l_rad * 0.82, depth=0.042, segments=14,
            location=(sx * 0.058, -0.145, 1.635), rotation=(math.radians(80), 0, sx * math.radians(-8)),
            mat=mats["Mat_Turquoise_Glow"]
        )
        parts.extend([(g_tube, "Head"), (g_lens, "Head")])
    # Lupa extra articulada en el lado izquierdo
    loupe = add_cylinder(
        "Inv_ExtraLoupe", radius1=0.024, radius2=0.024, depth=0.045, segments=12,
        location=(0.105, -0.148, 1.648), rotation=(math.radians(80), 0, math.radians(-18)),
        mat=mats["Mat_Copper_Aged"]
    )
    parts.append((loupe, "Head"))

    # 2. CUELLO, CHALECO Y ABRIGO LARGO ACAMPANADO DE INVENTOR
    neck = add_cylinder(
        "Inv_Neck", radius1=0.052, radius2=0.048, depth=0.11, segments=14,
        location=(0, 0.005, 1.355), mat=mats["Mat_Skin_Warm"]
    )
    cravat = add_rounded_box(
        "Inv_BowTie", size=(0.11, 0.035, 0.045), location=(0, -0.105, 1.295),
        bevel_width=0.01, mat=mats["Mat_RetroOrange_Paint"]
    )
    vest = add_rounded_box(
        "Inv_Vest", size=(0.27, 0.19, 0.36), location=(0, -0.005, 1.13),
        bevel_width=0.045, mat=mats["Mat_Amber_Warm"]
    )
    for b_i, bz in enumerate((1.22, 1.14, 1.06)):
        btn = add_uv_sphere(
            f"Inv_VestBtn_{b_i}", radius=0.012, u_segments=8, v_segments=8,
            location=(0, -0.105, bz), mat=mats["Mat_AntiqueGold_Brass"]
        )
        parts.append((btn, "Chest"))

    # Parte superior del abrigo (violeta oscuro artesanal con cuello alto y solapas de cobre)
    coat_upper = add_rounded_box(
        "Inv_CoatUpper", size=(0.36, 0.21, 0.38), location=(0, 0.02, 1.14),
        bevel_width=0.05, mat=mats["Mat_Fabric_Purple"]
    )
    coat_collar = add_torus(
        "Inv_CoatCollar", major_radius=0.11, minor_radius=0.032, major_seg=18, minor_seg=10,
        location=(0, 0.015, 1.32), scale=(1.15, 1.0, 1.5),
        mat=mats["Mat_Copper_Aged"]
    )
    for side, sx in (("L", 1.0), ("R", -1.0)):
        c_front = add_rounded_box(
            f"Inv_CoatFront_{side}", size=(0.11, 0.21, 0.37),
            location=(sx * 0.13, -0.01, 1.135), bevel_width=0.03,
            mat=mats["Mat_Fabric_Purple"]
        )
        lapel = add_rounded_box(
            f"Inv_Lapel_{side}", size=(0.048, 0.03, 0.28),
            location=(sx * 0.082, -0.112, 1.16),
            rotation=(0, sx * math.radians(-10), 0),
            bevel_width=0.008, mat=mats["Mat_Copper_Aged"]
        )
        parts.extend([(c_front, "Chest"), (lapel, "Chest")])

    # Faldón acampanado del abrigo largo (da silueta única respecto al protagonista)
    coat_skirt_profile = [
        (0.285, 0.38),
        (0.255, 0.56),
        (0.215, 0.74),
        (0.180, 0.94),
    ]
    coat_skirt = add_lathe_object(
        "Inv_CoatTails", coat_skirt_profile, segments=22,
        cap_bottom=False, cap_top=True, mat=mats["Mat_Fabric_Purple"]
    )
    coat_skirt.scale = (1.05, 0.78, 1.0)

    # Cinturón de herramientas y accesorios temporales
    belt = add_cylinder(
        "Inv_ToolBelt", radius1=0.200, radius2=0.200, depth=0.064, segments=20,
        location=(0, 0.005, 0.93), mat=mats["Mat_WarmWood_Dark"]
    )
    belt.scale = (1.06, 0.79, 1.0)
    buckle = add_gear(
        "Inv_GearBuckle", teeth=10, outer_r=0.048, inner_r=0.036, hole_r=0.014, thickness=0.022,
        location=(0, -0.148, 0.93), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    vial_glass = add_cylinder(
        "Inv_BeltVial", radius1=0.024, radius2=0.024, depth=0.09, segments=12,
        location=(-0.185, -0.04, 0.89), rotation=(0, math.radians(16), 0),
        mat=mats["Mat_Turquoise_Glow"]
    )
    pouch = add_rounded_box(
        "Inv_BeltPouch", size=(0.065, 0.085, 0.095),
        location=(0.19, -0.03, 0.89), bevel_width=0.014,
        mat=mats["Mat_WarmWood_Light"]
    )
    parts.extend([
        (neck, "Neck"), (cravat, "Chest"), (vest, "Chest"),
        (coat_upper, "Chest"), (coat_collar, "Chest"),
        (coat_skirt, "Hips"), (belt, "Hips"), (buckle, "Hips"),
        (vial_glass, "Hips"), (pouch, "Hips")
    ])

    # 3. BRAZOS, GUANTES Y HERRAMIENTA (LLAVE CRONOMÉTRICA EN MANO DERECHA)
    for side, sx in (("L", 1.0), ("R", -1.0)):
        sh = add_uv_sphere(
            f"Inv_Shoulder_{side}", radius=0.070, u_segments=12, v_segments=10,
            location=(sx * 0.21, 0.0, 1.28), mat=mats["Mat_Fabric_Purple"]
        )
        u_arm = add_tube_curve(
            f"Inv_UpperArm_{side}",
            [(sx * 0.21, 0.0, 1.28), (sx * 0.29, 0.0, 1.17), (sx * 0.36, 0.0, 1.06)],
            radius=0.054, bevel_res=5, taper_end=0.9, mat=mats["Mat_Fabric_Purple"]
        )
        elb = add_uv_sphere(
            f"Inv_Elbow_{side}", radius=0.052, u_segments=12, v_segments=10,
            location=(sx * 0.36, 0.0, 1.06), mat=mats["Mat_Copper_Aged"]
        )
        f_arm = add_tube_curve(
            f"Inv_ForeArm_{side}",
            [(sx * 0.36, 0.0, 1.06), (sx * 0.41, -0.02, 0.96), (sx * 0.455, -0.038, 0.87)],
            radius=0.048, bevel_res=5, taper_end=0.88, mat=mats["Mat_Fabric_Purple"]
        )
        cuff = add_cylinder(
            f"Inv_Cuff_{side}", radius1=0.052, radius2=0.046, depth=0.055, segments=14,
            location=(sx * 0.455, -0.038, 0.87),
            rotation=(0, sx * math.radians(-26), 0),
            mat=mats["Mat_Copper_Aged"]
        )
        glove = add_rounded_box(
            f"Inv_Glove_{side}", size=(0.052, 0.068, 0.095),
            location=(sx * 0.48, -0.048, 0.80),
            rotation=(0, sx * math.radians(-18), 0),
            bevel_width=0.018, mat=mats["Mat_WarmWood_Dark"]
        )
        thumb = add_rounded_box(
            f"Inv_Thumb_{side}", size=(0.025, 0.028, 0.045),
            location=(sx * 0.455, -0.082, 0.81),
            rotation=(math.radians(22), 0, 0),
            bevel_width=0.01, mat=mats["Mat_WarmWood_Dark"]
        )
        parts.extend([
            (sh, f"UpperArm.{side}"), (u_arm, f"UpperArm.{side}"),
            (elb, f"ForeArm.{side}"), (f_arm, f"ForeArm.{side}"), (cuff, f"ForeArm.{side}"),
            (glove, f"Hand.{side}"), (thumb, f"Hand.{side}"),
        ])

    # Llave cronométrica artesanal en la mano derecha (-X)
    wrench_shaft = add_cylinder(
        "Inv_WrenchShaft", radius1=0.016, radius2=0.016, depth=0.34, segments=12,
        location=(-0.49, -0.16, 0.79), rotation=(math.radians(78), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    wrench_gear = add_gear(
        "Inv_WrenchHead", teeth=8, outer_r=0.062, inner_r=0.044, hole_r=0.020, thickness=0.024,
        location=(-0.49, -0.33, 0.825), rotation=(0, math.radians(90), 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    wrench_core = add_uv_sphere(
        "Inv_WrenchCore", radius=0.022, u_segments=10, v_segments=8,
        location=(-0.49, -0.33, 0.825), mat=mats["Mat_Turquoise_Glow"]
    )
    parts.extend([(wrench_shaft, "Hand.R"), (wrench_gear, "Hand.R"), (wrench_core, "Hand.R")])

    # 4. PIERNAS Y BOTAS DE TALLER
    for side, sx in (("L", 1.0), ("R", -1.0)):
        leg = add_cylinder(
            f"Inv_Trouser_{side}", radius1=0.056, radius2=0.068, depth=0.68, segments=14,
            location=(sx * 0.112, 0.0, 0.48), mat=mats["Mat_DeepNavy_Metal"]
        )
        boot_shaft = add_cylinder(
            f"Inv_BootShaft_{side}", radius1=0.060, radius2=0.064, depth=0.22, segments=14,
            location=(sx * 0.115, 0.0, 0.19), mat=mats["Mat_WarmWood_Dark"]
        )
        boot_foot = add_rounded_box(
            f"Inv_BootFoot_{side}", size=(0.105, 0.24, 0.082),
            location=(sx * 0.115, -0.05, 0.042),
            bevel_width=0.022, mat=mats["Mat_WarmWood_Dark"]
        )
        boot_cap = add_uv_sphere(
            f"Inv_BootToe_{side}", radius=0.052, u_segments=12, v_segments=10,
            scale=(1.0, 1.2, 0.72), location=(sx * 0.115, -0.13, 0.044),
            mat=mats["Mat_Copper_Aged"]
        )
        parts.extend([
            (leg, f"Leg.{side}"), (boot_shaft, f"Leg.{side}"),
            (boot_foot, f"Foot.{side}"), (boot_cap, f"Foot.{side}"),
        ])

    return parts


def animate_inventor(arm_obj):
    pb = arm_obj.pose.bones

    # 1. Idle_Tinker (inspecciona mecanismos y balancea su llave cronométrica, 48 frames)
    act_idle = begin_action(arm_obj, "Idle_Tinker")
    for f, phase in ((1, 0.0), (13, 0.5 * math.pi), (25, math.pi), (37, 1.5 * math.pi), (49, 2.0 * math.pi)):
        reset_pose(arm_obj)
        s = math.sin(phase)
        c = math.cos(phase)
        pb["Hips"].location = (0, 0, 0.012 * s)
        pb["Chest"].rotation_euler = (math.radians(3.0 + 2.0 * s), 0, math.radians(3.0 * c))
        pb["Head"].rotation_euler = (math.radians(-3.0 * s), math.radians(4.0 * c), math.radians(-5.0 * s))
        pb["Mustache"].rotation_euler = (0, math.radians(3.5 * s), 0)
        pb["UpperArm.R"].rotation_euler = (math.radians(24.0 + 6.0 * s), 0, math.radians(8.0))
        pb["ForeArm.R"].rotation_euler = (math.radians(34.0 + 8.0 * c), 0, 0)
        pb["Hand.R"].rotation_euler = (0, math.radians(14.0 * s), 0)
        pb["UpperArm.L"].rotation_euler = (math.radians(8.0 * c), 0, math.radians(-6.0))
        pb["ForeArm.L"].rotation_euler = (math.radians(18.0), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act_idle)

    # 2. Gesture_React (gesticulación teatral y reacción entusiasta, 48 frames)
    act_react = begin_action(arm_obj, "Gesture_React")
    react_keys = [
        (1, 0.0, 20.0, 24.0, 0.0),
        (10, 0.04, 88.0, 62.0, -10.0),
        (20, 0.01, 72.0, 95.0, 12.0),
        (30, 0.035, 102.0, 54.0, -8.0),
        (40, 0.01, 48.0, 35.0, 5.0),
        (49, 0.0, 20.0, 24.0, 0.0),
    ]
    for f, z_hop, r_arm, l_arm, yaw in react_keys:
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0, z_hop)
        pb["Chest"].rotation_euler = (math.radians(-6.0 if z_hop > 0.02 else 4.0), 0, math.radians(yaw * 0.6))
        pb["Head"].rotation_euler = (math.radians(-8.0 if z_hop > 0.02 else 2.0), math.radians(yaw * 0.5), math.radians(yaw))
        pb["Mustache"].rotation_euler = (math.radians(-6.0 if z_hop > 0.02 else 0), math.radians(yaw * 0.4), 0)
        pb["UpperArm.R"].rotation_euler = (math.radians(r_arm), 0, math.radians(18.0))
        pb["ForeArm.R"].rotation_euler = (math.radians(32.0), 0, 0)
        pb["Hand.R"].rotation_euler = (math.radians(-15.0), math.radians(22.0), 0)
        pb["UpperArm.L"].rotation_euler = (math.radians(l_arm), 0, math.radians(-20.0))
        pb["ForeArm.L"].rotation_euler = (math.radians(38.0), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act_react)
    reset_pose(arm_obj)


def build_inventor_asset(export_files=True):
    mats = ensure_material_library()
    arm_obj = create_inventor_armature()
    parts = model_inventor_parts(mats)
    mesh_obj = bind_rigid_parts_to_bones(arm_obj, parts, "ImpossibleInventor_Mesh")
    animate_inventor(arm_obj)

    if export_files:
        glb_path = export_glb("impossible_inventor.glb", export_animations=True)
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = (tr.name != "Idle_Tinker")
        bpy.context.scene.frame_set(8)

        pedestal = add_cylinder(
            "QA_Pedestal", radius1=0.80, radius2=0.88, depth=0.06, segments=28,
            location=(0, 0, -0.03), mat=mats["Mat_WarmWood_Light"]
        )
        setup_cinematic_lighting(energy_scale=1.25)
        render_path = render_preview(
            "stage3_charB_inventor.png",
            cam_location=(1.35, -2.75, 1.25),
            cam_target=(0.0, 0.0, 0.94),
            resolution=(820, 960),
            lens=45,
        )
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = False
        bpy.context.scene.frame_set(1)
        bpy.data.objects.remove(pedestal, do_unlink=True)
        blend_path = save_blend("impossible_inventor.blend")
        tri_count = sum(len(p.vertices) - 2 for p in mesh_obj.data.polygons)
        print(f"STAGE3B_OK | tris={tri_count} | blend={blend_path} | glb={glb_path} | render={render_path}")

    return arm_obj, mesh_obj


if __name__ == "__main__":
    clear_scene(keep_materials=False)
    build_inventor_asset(export_files=True)
