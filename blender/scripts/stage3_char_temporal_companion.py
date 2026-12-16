"""
ETAPA 3D — Compañera humana del mundo temporal.
Modelo estilizado, rig humano articulado y acciones glTF para el juego web.
"""
import math
import os
import sys

import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common_utils import (
    add_cylinder,
    add_lathe_object,
    add_rounded_box,
    add_torus,
    add_tube_curve,
    add_uv_sphere,
    bind_rigid_parts_to_bones,
    begin_action,
    export_glb,
    key_all_bones,
    link_obj,
    push_action_to_nla,
    render_preview,
    reset_pose,
    save_blend,
    setup_cinematic_lighting,
)
from character_materials import ensure_character_materials
from stage1_materials import ensure_material_library


def create_companion_armature():
    arm_data = bpy.data.armatures.new("TemporalCompanion_Armature")
    arm_obj = bpy.data.objects.new("TemporalCompanion_Rig", arm_data)
    link_obj(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def bone(name, head, tail, parent=None):
        item = eb.new(name)
        item.head, item.tail = head, tail
        if parent:
            item.parent = eb[parent]
        return item

    bone("Root", (0, 0, 0.0), (0, 0, 0.25))
    bone("Hips", (0, 0, 0.79), (0, 0, 0.91), "Root")
    bone("Spine", (0, 0, 0.91), (0, 0, 1.07), "Hips")
    bone("Chest", (0, 0, 1.07), (0, 0, 1.25), "Spine")
    bone("Neck", (0, 0, 1.25), (0, 0, 1.34), "Chest")
    bone("Head", (0, 0, 1.34), (0, 0, 1.62), "Neck")
    bone("Brow.L", (0.06, -0.15, 1.51), (0.11, -0.15, 1.515), "Head")
    bone("Brow.R", (-0.06, -0.15, 1.51), (-0.11, -0.15, 1.515), "Head")
    bone("Mouth", (0, -0.16, 1.40), (0, -0.18, 1.40), "Head")

    for side, sx in (("L", 1.0), ("R", -1.0)):
        bone(f"UpperArm.{side}", (sx * 0.19, 0, 1.21), (sx * 0.34, 0, 1.01), "Chest")
        bone(f"ForeArm.{side}", (sx * 0.34, 0, 1.01), (sx * 0.43, -0.02, 0.82), f"UpperArm.{side}")
        bone(f"Hand.{side}", (sx * 0.43, -0.02, 0.82), (sx * 0.47, -0.03, 0.72), f"ForeArm.{side}")
        bone(f"Thigh.{side}", (sx * 0.11, 0, 0.79), (sx * 0.11, 0, 0.44), "Hips")
        bone(f"Shin.{side}", (sx * 0.11, 0, 0.44), (sx * 0.11, 0, 0.11), f"Thigh.{side}")
        bone(f"Foot.{side}", (sx * 0.11, 0.01, 0.11), (sx * 0.11, -0.16, 0.04), f"Shin.{side}")

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def model_companion_parts(mats):
    parts = []

    # Rostro ovalado, ojos oscuros y sonrisa natural.
    head_profile = [
        (0.045, 1.33), (0.095, 1.35), (0.135, 1.39), (0.153, 1.45),
        (0.149, 1.52), (0.119, 1.58), (0.055, 1.615),
    ]
    head = add_lathe_object("Companion_Head_Oval", head_profile, segments=24, mat=mats["Mat_Skin_Warm"])
    head.scale = (0.98, 0.95, 1.0)
    parts.append((head, "Head"))

    for side, sx in (("L", 1.0), ("R", -1.0)):
        ear = add_uv_sphere(
            f"Companion_Ear_{side}", radius=0.033, u_segments=12, v_segments=10,
            scale=(0.55, 0.82, 1.2), location=(sx * 0.145, -0.005, 1.455),
            mat=mats["Mat_Skin_Warm"],
        )
        sclera = add_uv_sphere(
            f"Companion_Eye_{side}", radius=0.027, u_segments=14, v_segments=12,
            scale=(0.95, 0.5, 1.13), location=(sx * 0.052, -0.142, 1.472),
            mat=mats["Mat_Cream_Frosting"],
        )
        iris = add_uv_sphere(
            f"Companion_Iris_{side}", radius=0.017, u_segments=12, v_segments=10,
            scale=(0.9, 0.48, 1.05), location=(sx * 0.052, -0.154, 1.472),
            mat=mats["Mat_Eye_Dark"],
        )
        glint = add_uv_sphere(
            f"Companion_EyeGlint_{side}", radius=0.005, u_segments=8, v_segments=8,
            location=(sx * 0.058, -0.161, 1.481), mat=mats["Mat_Cream_Frosting"],
        )
        brow = add_tube_curve(
            f"Companion_Brow_{side}",
            [(sx * 0.018, -0.145, 1.516), (sx * 0.060, -0.151, 1.525), (sx * 0.098, -0.140, 1.516)],
            radius=0.009, bevel_res=3, taper_end=0.75, mat=mats["Mat_Hair_Chestnut"],
        )
        parts.extend([
            (ear, "Head"), (sclera, "Head"), (iris, "Head"), (glint, "Head"),
            (brow, f"Brow.{side}"),
        ])

    nose = add_uv_sphere(
        "Companion_Nose", radius=0.016, u_segments=12, v_segments=10,
        scale=(0.82, 1.15, 0.9), location=(0, -0.157, 1.442), mat=mats["Mat_Skin_Warm"],
    )
    smile = add_tube_curve(
        "Companion_Smile",
        [(-0.031, -0.145, 1.405), (-0.016, -0.152, 1.398), (0, -0.154, 1.397),
         (0.016, -0.152, 1.398), (0.031, -0.145, 1.405)],
        radius=0.0055, bevel_res=3, taper_end=0.8, mat=mats["Mat_Copper_Aged"],
    )
    parts.extend([(nose, "Head"), (smile, "Mouth")])

    # Cabello oscuro recogido: volumen de coronilla, coleta/moño posterior y mechones sueltos.
    hair_cap = add_uv_sphere(
        "Companion_Hair_Crown", radius=0.158, u_segments=18, v_segments=14,
        scale=(1.02, 1.0, 0.84), location=(0, 0.022, 1.535),
        mat=mats["Mat_Hair_Chestnut"],
    )
    hair_bun = add_uv_sphere(
        "Companion_Hair_Bun", radius=0.064, u_segments=14, v_segments=12,
        scale=(0.94, 1.1, 0.86), location=(0.058, 0.145, 1.495),
        mat=mats["Mat_Hair_Chestnut"],
    )
    parts.extend([(hair_cap, "Head"), (hair_bun, "Head")])
    hair_strands = [
        ("Companion_Flyaway_L", [(-0.105, -0.04, 1.56), (-0.14, -0.10, 1.52), (-0.155, -0.13, 1.47), (-0.145, -0.12, 1.42)], 0.010),
        ("Companion_Flyaway_R", [(0.105, -0.04, 1.56), (0.14, -0.10, 1.52), (0.155, -0.13, 1.47), (0.145, -0.12, 1.42)], 0.010),
        ("Companion_LooseStrand", [(0.125, -0.11, 1.55), (0.145, -0.14, 1.50), (0.15, -0.145, 1.45), (0.135, -0.13, 1.41)], 0.008),
        ("Companion_NapeStrand", [(-0.08, 0.09, 1.49), (-0.11, 0.13, 1.42), (-0.08, 0.14, 1.37)], 0.014),
    ]
    for name, points, radius in hair_strands:
        parts.append((add_tube_curve(
            name, points, radius=radius, bevel_res=4, taper_end=0.55,
            mat=mats["Mat_Hair_Chestnut"],
        ), "Head"))

    neck = add_cylinder(
        "Companion_Neck", radius1=0.050, radius2=0.046, depth=0.10, segments=14,
        location=(0, 0.005, 1.285), mat=mats["Mat_Skin_Warm"],
    )
    parts.append((neck, "Neck"))

    # Blusa beige sin mangas, con escote abierto, caída frontal y pliegues suaves.
    blouse = add_rounded_box(
        "Companion_Blouse_Body", size=(0.32, 0.18, 0.36), location=(0, 0.005, 1.075),
        bevel_width=0.052, mat=mats["Mat_Blouse_Beige"],
    )
    shoulder_straps = []
    for side, sx in (("L", 1.0), ("R", -1.0)):
        strap = add_tube_curve(
            f"Companion_Blouse_Strap_{side}",
            [(sx * 0.08, -0.06, 1.26), (sx * 0.11, -0.08, 1.235), (sx * 0.15, -0.055, 1.19)],
            radius=0.027, bevel_res=4, taper_end=0.9, mat=mats["Mat_Blouse_Beige"],
        )
        shoulder_straps.append(strap)
        # Línea del escote en V y caída superpuesta de tela.
        neckline = add_tube_curve(
            f"Companion_Neckline_{side}",
            [(sx * 0.075, -0.096, 1.255), (sx * 0.052, -0.108, 1.205), (0, -0.112, 1.145)],
            radius=0.008, bevel_res=4, taper_end=0.82, mat=mats["Mat_Cream_Frosting"],
        )
        drape = add_tube_curve(
            f"Companion_Blouse_Drape_{side}",
            [(0, -0.110, 1.145), (sx * 0.032, -0.112, 1.075), (sx * 0.023, -0.102, 0.965)],
            radius=0.009, bevel_res=4, taper_end=0.72, mat=mats["Mat_Blouse_Beige"],
        )
        parts.extend([(strap, "Chest"), (neckline, "Chest"), (drape, "Chest")])

    blouse_hem = add_rounded_box(
        "Companion_Blouse_Hem", size=(0.30, 0.18, 0.035), location=(0, 0.005, 0.895),
        bevel_width=0.012, mat=mats["Mat_Blouse_Beige"],
    )
    parts.extend([(blouse, "Chest"), (blouse_hem, "Chest")])

    pelvis = add_uv_sphere(
        "Companion_Jeans_Hips", radius=0.145, u_segments=16, v_segments=12,
        scale=(1.06, 0.80, 0.68), location=(0, 0.005, 0.79), mat=mats["Mat_Jeans_Blue"],
    )
    waistband = add_rounded_box(
        "Companion_Jeans_Waist", size=(0.29, 0.18, 0.055), location=(0, 0.005, 0.855),
        bevel_width=0.018, mat=mats["Mat_Jeans_Blue"],
    )
    parts.extend([(pelvis, "Hips"), (waistband, "Hips")])

    # Brazos al descubierto y manos; los hombros mantienen la línea natural de la blusa.
    for side, sx in (("L", 1.0), ("R", -1.0)):
        shoulder = add_uv_sphere(
            f"Companion_Shoulder_{side}", radius=0.052, u_segments=12, v_segments=10,
            location=(sx * 0.19, 0, 1.205), mat=mats["Mat_Skin_Warm"],
        )
        upper = add_tube_curve(
            f"Companion_UpperArm_{side}",
            [(sx * 0.19, 0, 1.205), (sx * 0.27, 0, 1.105), (sx * 0.34, 0, 1.005)],
            radius=0.042, bevel_res=5, taper_end=0.82, mat=mats["Mat_Skin_Warm"],
        )
        elbow = add_uv_sphere(
            f"Companion_Elbow_{side}", radius=0.038, u_segments=12, v_segments=10,
            location=(sx * 0.34, 0, 1.005), mat=mats["Mat_Skin_Warm"],
        )
        forearm = add_tube_curve(
            f"Companion_Forearm_{side}",
            [(sx * 0.34, 0, 1.005), (sx * 0.39, -0.01, 0.91), (sx * 0.43, -0.02, 0.83)],
            radius=0.034, bevel_res=5, taper_end=0.78, mat=mats["Mat_Skin_Warm"],
        )
        hand = add_uv_sphere(
            f"Companion_Hand_{side}", radius=0.044, u_segments=12, v_segments=10,
            scale=(0.8, 0.72, 1.05), location=(sx * 0.45, -0.025, 0.77),
            mat=mats["Mat_Skin_Warm"],
        )
        parts.extend([
            (shoulder, f"UpperArm.{side}"), (upper, f"UpperArm.{side}"),
            (elbow, f"ForeArm.{side}"), (forearm, f"ForeArm.{side}"),
            (hand, f"Hand.{side}"),
        ])

    # Pantalón azul de pierna ancha y calzado discreto.
    for side, sx in (("L", 1.0), ("R", -1.0)):
        thigh = add_cylinder(
            f"Companion_Jeans_Thigh_{side}", radius1=0.078, radius2=0.092, depth=0.35,
            segments=18, location=(sx * 0.11, 0, 0.605), mat=mats["Mat_Jeans_Blue"],
        )
        knee = add_uv_sphere(
            f"Companion_Jeans_Knee_{side}", radius=0.082, u_segments=14, v_segments=10,
            location=(sx * 0.11, 0, 0.44), mat=mats["Mat_Jeans_Blue"],
        )
        shin = add_cylinder(
            f"Companion_Jeans_Shin_{side}", radius1=0.074, radius2=0.082, depth=0.31,
            segments=18, location=(sx * 0.11, 0, 0.28), mat=mats["Mat_Jeans_Blue"],
        )
        hem = add_torus(
            f"Companion_Jeans_Hem_{side}", major_radius=0.074, minor_radius=0.008,
            major_seg=16, minor_seg=6, location=(sx * 0.11, 0, 0.135),
            mat=mats["Mat_Jeans_Blue"],
        )
        shoe = add_rounded_box(
            f"Companion_Shoe_{side}", size=(0.096, 0.20, 0.066),
            location=(sx * 0.11, -0.04, 0.055), bevel_width=0.020,
            mat=mats["Mat_Sneaker_Dark"],
        )
        sole = add_rounded_box(
            f"Companion_Sole_{side}", size=(0.104, 0.218, 0.025),
            location=(sx * 0.11, -0.045, 0.018), bevel_width=0.008,
            mat=mats["Mat_DeepNavy_Metal"],
        )
        parts.extend([
            (thigh, f"Thigh.{side}"), (knee, f"Shin.{side}"), (shin, f"Shin.{side}"),
            (hem, f"Shin.{side}"), (shoe, f"Foot.{side}"), (sole, f"Foot.{side}"),
        ])

    return parts


def animate_companion(arm_obj):
    pb = arm_obj.pose.bones

    act = begin_action(arm_obj, "Idle")
    for frame, phase in ((1, 0), (13, math.pi / 2), (25, math.pi), (37, 3 * math.pi / 2), (49, 2 * math.pi)):
        reset_pose(arm_obj)
        s, c = math.sin(phase), math.cos(phase)
        pb["Hips"].location = (0, 0, 0.008 * s)
        pb["Chest"].rotation_euler = (math.radians(1.5 * s), 0, math.radians(1.2 * c))
        pb["Head"].rotation_euler = (math.radians(-1.8 * s), math.radians(1.2 * c), math.radians(2.0 * s))
        pb["UpperArm.L"].rotation_euler = (math.radians(3 * s), 0, math.radians(-3))
        pb["UpperArm.R"].rotation_euler = (math.radians(-3 * s), 0, math.radians(3))
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Walk")
    for idx in range(9):
        frame = 1 + idx * 4
        phase = 2 * math.pi * idx / 8
        s = math.sin(phase)
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0, abs(math.cos(phase)) * 0.025)
        pb["Chest"].rotation_euler = (math.radians(3), 0, math.radians(4 * s))
        pb["Head"].rotation_euler = (math.radians(-1.5), 0, math.radians(-2 * s))
        pb["Thigh.L"].rotation_euler = (math.radians(25 * s), 0, 0)
        pb["Thigh.R"].rotation_euler = (math.radians(-25 * s), 0, 0)
        pb["Shin.L"].rotation_euler = (math.radians(-max(0, -s) * 27), 0, 0)
        pb["Shin.R"].rotation_euler = (math.radians(-max(0, s) * 27), 0, 0)
        pb["UpperArm.L"].rotation_euler = (math.radians(-18 * s), 0, math.radians(-3))
        pb["UpperArm.R"].rotation_euler = (math.radians(18 * s), 0, math.radians(3))
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Wave")
    for frame, arm, elbow, yaw in ((1, 12, 18, 0), (10, 72, 76, -4), (19, 80, 67, 5), (28, 72, 78, -3), (37, 76, 70, 4), (45, 12, 18, 0)):
        reset_pose(arm_obj)
        pb["Head"].rotation_euler = (0, 0, math.radians(yaw))
        pb["UpperArm.L"].rotation_euler = (math.radians(arm), 0, math.radians(-16))
        pb["ForeArm.L"].rotation_euler = (math.radians(elbow), 0, math.radians(-10))
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Gesture_Talk")
    for frame, arm_l, arm_r, yaw in ((1, 8, 10, 0), (12, 28, 36, -5), (24, 17, 30, 4), (36, 31, 20, -4), (49, 8, 10, 0)):
        reset_pose(arm_obj)
        pb["Chest"].rotation_euler = (math.radians(-2), 0, math.radians(yaw * 0.3))
        pb["Head"].rotation_euler = (math.radians(-2), 0, math.radians(yaw))
        pb["UpperArm.L"].rotation_euler = (math.radians(arm_l), 0, math.radians(-8))
        pb["ForeArm.L"].rotation_euler = (math.radians(28 + arm_l * 0.3), 0, 0)
        pb["UpperArm.R"].rotation_euler = (math.radians(arm_r), 0, math.radians(8))
        pb["ForeArm.R"].rotation_euler = (math.radians(24 + arm_r * 0.25), 0, 0)
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Point")
    for frame, amount in ((1, 0), (10, 0.7), (20, 1), (30, 0.8), (40, 0)):
        reset_pose(arm_obj)
        pb["Head"].rotation_euler = (0, 0, math.radians(-8 * amount))
        pb["UpperArm.R"].rotation_euler = (math.radians(54 * amount), 0, math.radians(18 * amount))
        pb["ForeArm.R"].rotation_euler = (math.radians(12 * amount), 0, math.radians(-8 * amount))
        pb["UpperArm.L"].rotation_euler = (math.radians(18 * amount), 0, math.radians(-8 * amount))
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Surprise")
    for frame, amount in ((1, 0), (8, 1), (18, 0.85), (28, 0.45), (38, 0)):
        reset_pose(arm_obj)
        pb["Hips"].location = (0, 0, 0.04 * amount)
        pb["Chest"].rotation_euler = (math.radians(-7 * amount), 0, 0)
        pb["Head"].rotation_euler = (math.radians(-8 * amount), 0, math.radians(3 * amount))
        pb["UpperArm.L"].rotation_euler = (math.radians(48 * amount), 0, math.radians(-20 * amount))
        pb["UpperArm.R"].rotation_euler = (math.radians(48 * amount), 0, math.radians(20 * amount))
        pb["ForeArm.L"].rotation_euler = (math.radians(42 * amount), 0, 0)
        pb["ForeArm.R"].rotation_euler = (math.radians(42 * amount), 0, 0)
        pb["Brow.L"].location = (0, 0.014 * amount, 0)
        pb["Brow.R"].location = (0, 0.014 * amount, 0)
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips", "Brow.L", "Brow.R"))
    push_action_to_nla(arm_obj, act)

    act = begin_action(arm_obj, "Interact")
    for frame, reach in ((1, 0), (12, 0.7), (22, 1), (32, 0.7), (42, 0)):
        reset_pose(arm_obj)
        pb["Chest"].rotation_euler = (math.radians(-7 * reach), 0, 0)
        pb["Head"].rotation_euler = (math.radians(-5 * reach), 0, math.radians(-3 * reach))
        pb["UpperArm.R"].rotation_euler = (math.radians(36 * reach), 0, math.radians(6 * reach))
        pb["ForeArm.R"].rotation_euler = (math.radians(48 * reach), 0, 0)
        pb["UpperArm.L"].rotation_euler = (math.radians(20 * reach), 0, math.radians(-8 * reach))
        pb["ForeArm.L"].rotation_euler = (math.radians(30 * reach), 0, 0)
        key_all_bones(arm_obj, frame, loc_bones=("Root", "Hips"))
    push_action_to_nla(arm_obj, act)
    reset_pose(arm_obj)


def build_temporal_companion_asset(export_files=True):
    mats = ensure_material_library()
    mats.update(ensure_character_materials())
    arm_obj = create_companion_armature()
    mesh_obj = bind_rigid_parts_to_bones(arm_obj, model_companion_parts(mats), "TemporalCompanion_Mesh")
    animate_companion(arm_obj)

    if export_files:
        glb_path = export_glb("woman_temporal.glb", export_animations=True)
        for track in arm_obj.animation_data.nla_tracks:
            track.mute = track.name != "Idle"
        bpy.context.scene.frame_set(8)
        pedestal = add_cylinder(
            "QA_Pedestal", radius1=0.72, radius2=0.78, depth=0.06, segments=28,
            location=(0, 0, -0.03), mat=mats["Mat_WarmWood_Dark"],
        )
        setup_cinematic_lighting(energy_scale=1.25)
        full_render = render_preview(
            "stage3_temporal_companion_full.png",
            cam_location=(1.15, -2.65, 1.18), cam_target=(0, 0, 0.88),
            resolution=(820, 960), lens=45,
        )
        face_render = render_preview(
            "stage3_temporal_companion_face.png",
            cam_location=(0.30, -1.03, 1.49), cam_target=(0, 0, 1.46),
            resolution=(760, 760), lens=55,
        )
        for track in arm_obj.animation_data.nla_tracks:
            track.mute = False
        bpy.context.scene.frame_set(1)
        bpy.data.objects.remove(pedestal, do_unlink=True)
        blend_path = save_blend("woman_temporal.blend")
        tris = sum(len(poly.vertices) - 2 for poly in mesh_obj.data.polygons)
        print(
            f"TEMPORAL_COMPANION_OK | tris={tris} | blend={blend_path} | "
            f"glb={glb_path} | renders={full_render},{face_render}"
        )
    return arm_obj, mesh_obj


if __name__ == "__main__":
    from common_utils import clear_scene
    clear_scene(keep_materials=False)
    build_temporal_companion_asset(export_files=True)
