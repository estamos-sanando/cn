"""
stage3_char_visitor.py — ETAPA 3 (Personaje A): Visitante del Futuro
Criatura extraterrestre pequeña (~1.05 m con antenas), simpática, flotante y misteriosa.
Modelado propio: cabeza gota estelar, orejas-aleta, antenas con orbes luminosos,
grandes ojos galácticos con párpados articulados, traje crono-artesanal con núcleo,
mochila antigravedad, brazos con manos de 3 dedos y piernas cortas con botitas.
Animaciones NLA: Idle_Float (flotar + parpadear), Gesture_Talk (flotar + parpadear + gesticular).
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


def create_visitor_armature():
    arm_data = bpy.data.armatures.new("Visitor_Armature")
    arm_obj = bpy.data.objects.new("Visitor_Rig", arm_data)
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

    make_bone("Root", (0, 0, 0.0), (0, 0, 0.16))
    make_bone("Body", (0, 0, 0.30), (0, 0, 0.60), "Root")
    make_bone("Head", (0, 0, 0.60), (0, 0, 0.92), "Body")
    make_bone("HoverRing", (0, 0, 0.08), (0, 0, 0.18), "Root")

    for side, sx in (("L", 1.0), ("R", -1.0)):
        make_bone(f"Antenna.{side}", (sx * 0.08, -0.02, 0.88), (sx * 0.17, -0.05, 1.06), "Head")
        make_bone(f"Eyelid.{side}", (sx * 0.082, -0.15, 0.75), (sx * 0.082, -0.20, 0.75), "Head")
        make_bone(f"Arm.{side}", (sx * 0.15, 0.0, 0.54), (sx * 0.28, -0.03, 0.38), "Body")
        make_bone(f"Hand.{side}", (sx * 0.28, -0.03, 0.38), (sx * 0.32, -0.05, 0.31), f"Arm.{side}")
        make_bone(f"Leg.{side}", (sx * 0.075, 0.0, 0.32), (sx * 0.085, -0.02, 0.15), "Body")

    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def model_visitor_parts(mats):
    parts = []

    # Anillo antigravedad flotante bajo la criatura
    hover_outer = add_torus(
        "Visitor_HoverRing", major_radius=0.19, minor_radius=0.018, major_seg=22, minor_seg=10,
        location=(0, 0, 0.07), mat=mats["Mat_AntiqueGold_Brass"]
    )
    hover_glow = add_torus(
        "Visitor_HoverGlow", major_radius=0.14, minor_radius=0.012, major_seg=20, minor_seg=8,
        location=(0, 0, 0.055), mat=mats["Mat_Turquoise_Glow"]
    )
    parts.extend([(hover_outer, "HoverRing"), (hover_glow, "HoverRing")])

    # Cuerpo compacto en cápsula espacial artesanal
    suit_profile = [
        (0.06, 0.29),
        (0.14, 0.34),
        (0.165, 0.43),
        (0.155, 0.53),
        (0.12, 0.59),
    ]
    torso = add_lathe_object("Visitor_Torso", suit_profile, segments=20, mat=mats["Mat_DeepNavy_Metal"])
    collar = add_torus(
        "Visitor_Collar", major_radius=0.125, minor_radius=0.024, major_seg=20, minor_seg=10,
        location=(0, 0, 0.59), mat=mats["Mat_AntiqueGold_Brass"]
    )
    belt = add_torus(
        "Visitor_Belt", major_radius=0.162, minor_radius=0.018, major_seg=20, minor_seg=8,
        location=(0, 0, 0.39), mat=mats["Mat_RetroOrange_Paint"]
    )
    # Núcleo temporal luminoso en el pecho
    core_frame = add_cylinder(
        "Visitor_CoreFrame", radius1=0.052, radius2=0.046, depth=0.03, segments=14,
        location=(0, -0.152, 0.48), rotation=(math.radians(84), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    core_gem = add_uv_sphere(
        "Visitor_CoreGem", radius=0.034, u_segments=12, v_segments=10,
        location=(0, -0.164, 0.48), mat=mats["Mat_Violet_Portal"]
    )
    # Mochila crono-propulsora en la espalda
    pack = add_rounded_box(
        "Visitor_Backpack", size=(0.17, 0.09, 0.18), location=(0, 0.155, 0.47),
        bevel_width=0.028, mat=mats["Mat_Copper_Aged"]
    )
    pack_cell = add_cylinder(
        "Visitor_PackCell", radius1=0.036, radius2=0.036, depth=0.12, segments=12,
        location=(0, 0.20, 0.47), mat=mats["Mat_Turquoise_Glow"]
    )
    parts.extend([
        (torso, "Body"), (collar, "Body"), (belt, "Body"),
        (core_frame, "Body"), (core_gem, "Body"), (pack, "Body"), (pack_cell, "Body")
    ])

    # Cabeza alienígena simpática (ancha en mejillas, frente bulbosa suave)
    head_profile = [
        (0.08, 0.59),
        (0.185, 0.64),
        (0.228, 0.72),
        (0.215, 0.81),
        (0.160, 0.88),
        (0.075, 0.915),
    ]
    head = add_lathe_object("Visitor_Head", head_profile, segments=24, mat=mats["Mat_Alien_TealSkin"])
    head.scale = (1.08, 0.94, 1.0)
    parts.append((head, "Head"))

    # Cresta frontal sutil y boca simpática
    crest = add_uv_sphere(
        "Visitor_ForeheadGem", radius=0.022, u_segments=10, v_segments=8,
        scale=(0.8, 0.5, 1.2), location=(0, -0.198, 0.825),
        mat=mats["Mat_Gold_Glow"]
    )
    mouth = add_tube_curve(
        "Visitor_Mouth",
        [(-0.042, -0.198, 0.658), (-0.02, -0.207, 0.648), (0.0, -0.204, 0.655),
         (0.02, -0.207, 0.648), (0.042, -0.198, 0.658)],
        radius=0.007, bevel_res=3, mat=mats["Mat_DeepNavy_Metal"]
    )
    parts.extend([(crest, "Head"), (mouth, "Head")])

    # Orejas tipo aleta cósmica, ojos enormes con párpados y antenas luminosas
    for side, sx in (("L", 1.0), ("R", -1.0)):
        ear = add_tube_curve(
            f"Visitor_EarFin_{side}",
            [(sx * 0.21, 0.0, 0.73), (sx * 0.29, 0.03, 0.77), (sx * 0.34, 0.07, 0.82)],
            radius=0.038, bevel_res=4, taper_end=0.25, mat=mats["Mat_Alien_TealSkin"]
        )
        # Ojo grande expresivo
        eye_rim = add_torus(
            f"Visitor_EyeRim_{side}", major_radius=0.056, minor_radius=0.009, major_seg=18, minor_seg=8,
            location=(sx * 0.088, -0.184, 0.735),
            rotation=(math.radians(82), 0, sx * math.radians(-14)),
            mat=mats["Mat_WarmWood_Dark"]
        )
        eye_ball = add_uv_sphere(
            f"Visitor_Eye_{side}", radius=0.054, u_segments=16, v_segments=12,
            scale=(1.0, 0.55, 1.08), location=(sx * 0.086, -0.182, 0.735),
            mat=mats["Mat_Eye_Dark"]
        )
        iris_ring = add_uv_sphere(
            f"Visitor_Iris_{side}", radius=0.034, u_segments=12, v_segments=10,
            scale=(1.0, 0.45, 1.08), location=(sx * 0.088, -0.200, 0.735),
            mat=mats["Mat_Turquoise_Glow"]
        )
        pupil_core = add_uv_sphere(
            f"Visitor_Pupil_{side}", radius=0.022, u_segments=10, v_segments=8,
            scale=(1.0, 0.45, 1.08), location=(sx * 0.089, -0.206, 0.735),
            mat=mats["Mat_Eye_Dark"]
        )
        spark1 = add_uv_sphere(
            f"Visitor_SparkA_{side}", radius=0.011, u_segments=8, v_segments=8,
            location=(sx * 0.102, -0.212, 0.754), mat=mats["Mat_Cream_Frosting"]
        )
        spark2 = add_uv_sphere(
            f"Visitor_SparkB_{side}", radius=0.0055, u_segments=8, v_segments=6,
            location=(sx * 0.074, -0.212, 0.718), mat=mats["Mat_Cream_Frosting"]
        )
        # Párpado superior retráctil (en reposo arriba del ojo, baja al parpadear)
        eyelid = add_uv_sphere(
            f"Visitor_Eyelid_{side}", radius=0.058, u_segments=14, v_segments=10,
            scale=(1.04, 0.56, 0.42), location=(sx * 0.086, -0.184, 0.778),
            mat=mats["Mat_Alien_TealSkin"]
        )

        # Antena curva con bulbo luminoso dorado
        ant_stem = add_tube_curve(
            f"Visitor_AntStem_{side}",
            [(sx * 0.075, -0.02, 0.885), (sx * 0.125, -0.04, 0.985), (sx * 0.175, -0.07, 1.055)],
            radius=0.016, bevel_res=4, taper_end=0.6, mat=mats["Mat_Alien_TealSkin"]
        )
        ant_ring = add_torus(
            f"Visitor_AntRing_{side}", major_radius=0.022, minor_radius=0.006, major_seg=12, minor_seg=6,
            location=(sx * 0.155, -0.058, 1.028), mat=mats["Mat_AntiqueGold_Brass"]
        )
        ant_orb = add_uv_sphere(
            f"Visitor_AntOrb_{side}", radius=0.030, u_segments=12, v_segments=10,
            location=(sx * 0.182, -0.075, 1.068), mat=mats["Mat_Gold_Glow"]
        )

        parts.extend([
            (ear, "Head"), (eye_rim, "Head"), (eye_ball, "Head"),
            (iris_ring, "Head"), (pupil_core, "Head"), (spark1, "Head"), (spark2, "Head"),
            (eyelid, f"Eyelid.{side}"),
            (ant_stem, f"Antenna.{side}"), (ant_ring, f"Antenna.{side}"), (ant_orb, f"Antenna.{side}"),
        ])

    # Extremidades: bracitos expresivos con 3 deditos y piernas cortas con botitas de latón
    for side, sx in (("L", 1.0), ("R", -1.0)):
        sh_pad = add_uv_sphere(
            f"Visitor_Shoulder_{side}", radius=0.045, u_segments=12, v_segments=10,
            location=(sx * 0.155, 0.0, 0.54), mat=mats["Mat_RetroOrange_Paint"]
        )
        arm_tube = add_tube_curve(
            f"Visitor_Arm_{side}",
            [(sx * 0.155, 0.0, 0.54), (sx * 0.225, -0.015, 0.46), (sx * 0.278, -0.03, 0.385)],
            radius=0.034, bevel_res=4, taper_end=0.85, mat=mats["Mat_DeepNavy_Metal"]
        )
        cuff = add_torus(
            f"Visitor_Wrist_{side}", major_radius=0.031, minor_radius=0.009, major_seg=12, minor_seg=6,
            location=(sx * 0.278, -0.03, 0.385),
            rotation=(0, sx * math.radians(-35), 0),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        palm = add_uv_sphere(
            f"Visitor_Palm_{side}", radius=0.034, u_segments=12, v_segments=10,
            scale=(0.85, 1.0, 1.1), location=(sx * 0.30, -0.04, 0.35),
            mat=mats["Mat_Alien_TealSkin"]
        )
        for d_idx, dy in enumerate((-0.018, 0.0, 0.018)):
            finger = add_uv_sphere(
                f"Visitor_Finger_{side}_{d_idx}", radius=0.013, u_segments=8, v_segments=8,
                scale=(0.8, 0.8, 1.4), location=(sx * 0.316, -0.04 + dy, 0.318),
                mat=mats["Mat_Alien_TealSkin"]
            )
            parts.append((finger, f"Hand.{side}"))

        leg_tube = add_cylinder(
            f"Visitor_Leg_{side}", radius1=0.036, radius2=0.042, depth=0.14, segments=12,
            location=(sx * 0.08, -0.005, 0.255), mat=mats["Mat_DeepNavy_Metal"]
        )
        boot = add_rounded_box(
            f"Visitor_Boot_{side}", size=(0.078, 0.125, 0.062),
            location=(sx * 0.085, -0.032, 0.165),
            rotation=(math.radians(10), 0, 0),
            bevel_width=0.02, mat=mats["Mat_AntiqueGold_Brass"]
        )
        parts.extend([
            (sh_pad, f"Arm.{side}"), (arm_tube, f"Arm.{side}"), (cuff, f"Arm.{side}"),
            (palm, f"Hand.{side}"),
            (leg_tube, f"Leg.{side}"), (boot, f"Leg.{side}"),
        ])

    return parts


def animate_visitor(arm_obj):
    pb = arm_obj.pose.bones

    # 1. Idle_Float (flotar + parpadear + balanceo de antenas, 48 frames)
    act_idle = begin_action(arm_obj, "Idle_Float")
    blink_frames = {21, 25}  # frame 23 cerrado
    frames = [1, 13, 21, 23, 25, 37, 49]
    for f in frames:
        reset_pose(arm_obj)
        phase = (2.0 * math.pi * (f - 1)) / 48.0
        s = math.sin(phase)
        c = math.cos(phase)
        pb["Body"].location = (0, 0, 0.048 * s)
        pb["Body"].rotation_euler = (math.radians(3.0 * c), 0, math.radians(4.0 * s))
        pb["Head"].rotation_euler = (math.radians(-4.0 * c), math.radians(3.5 * s), math.radians(-5.0 * s))
        pb["HoverRing"].location = (0, -0.015 * s, 0)
        pb["HoverRing"].rotation_euler = (0, phase * 0.5, 0)
        pb["Antenna.L"].rotation_euler = (math.radians(8.0 * s), 0, math.radians(-6.0 * c))
        pb["Antenna.R"].rotation_euler = (math.radians(8.0 * s), 0, math.radians(6.0 * c))
        pb["Arm.L"].rotation_euler = (math.radians(10.0 * s), 0, math.radians(-8.0 - 5.0 * c))
        pb["Arm.R"].rotation_euler = (math.radians(-10.0 * s), 0, math.radians(8.0 + 5.0 * c))
        pb["Leg.L"].rotation_euler = (math.radians(8.0 + 6.0 * s), 0, 0)
        pb["Leg.R"].rotation_euler = (math.radians(8.0 - 6.0 * s), 0, 0)

        if f == 23:
            pb["Eyelid.L"].location = (0, 0, -0.036)
            pb["Eyelid.R"].location = (0, 0, -0.036)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Body", "HoverRing", "Eyelid.L", "Eyelid.R"))
    push_action_to_nla(arm_obj, act_idle)

    # 2. Gesture_Talk (flotar entusiasta + parpadeo + gesticular con ambos brazos, 48 frames)
    act_talk = begin_action(arm_obj, "Gesture_Talk")
    talk_keys = [
        (1, 0.0, 0.0, 0.0, False),
        (10, 0.06, 58.0, 10.0, False),
        (14, 0.05, 64.0, -8.0, True),
        (18, 0.03, 52.0, -10.0, False),
        (28, -0.03, 72.0, 12.0, False),
        (38, 0.04, 45.0, -6.0, False),
        (49, 0.0, 0.0, 0.0, False),
    ]
    for f, z_off, arm_up, head_tilt, blink in talk_keys:
        reset_pose(arm_obj)
        pb["Body"].location = (0, 0, z_off)
        pb["Body"].rotation_euler = (math.radians(5.0 if arm_up > 0 else 0), 0, math.radians(head_tilt * 0.4))
        pb["Head"].rotation_euler = (math.radians(-6.0 if arm_up > 0 else 0), math.radians(head_tilt), math.radians(head_tilt * 0.8))
        pb["Arm.L"].rotation_euler = (math.radians(arm_up * 0.85), 0, math.radians(-18.0 if arm_up > 0 else 0))
        pb["Arm.R"].rotation_euler = (math.radians(arm_up), 0, math.radians(22.0 if arm_up > 0 else 0))
        pb["Hand.R"].rotation_euler = (math.radians(18.0 if arm_up > 0 else 0), 0, 0)
        pb["Antenna.L"].rotation_euler = (math.radians(-12.0 if arm_up > 0 else 0), 0, math.radians(-10.0))
        pb["Antenna.R"].rotation_euler = (math.radians(-12.0 if arm_up > 0 else 0), 0, math.radians(10.0))
        if blink:
            pb["Eyelid.L"].location = (0, 0, -0.036)
            pb["Eyelid.R"].location = (0, 0, -0.036)
        key_all_bones(arm_obj, f, loc_bones=("Root", "Body", "HoverRing", "Eyelid.L", "Eyelid.R"))
    push_action_to_nla(arm_obj, act_talk)
    reset_pose(arm_obj)


def build_visitor_asset(export_files=True):
    mats = ensure_material_library()
    arm_obj = create_visitor_armature()
    parts = model_visitor_parts(mats)
    mesh_obj = bind_rigid_parts_to_bones(arm_obj, parts, "VisitorFuture_Mesh")
    animate_visitor(arm_obj)

    if export_files:
        glb_path = export_glb("visitor_future.glb", export_animations=True)
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = (tr.name != "Idle_Float")
        bpy.context.scene.frame_set(8)

        pedestal = add_cylinder(
            "QA_Pedestal", radius1=0.65, radius2=0.72, depth=0.05, segments=24,
            location=(0, 0, -0.025), mat=mats["Mat_Stone_Dimension"]
        )
        setup_cinematic_lighting(energy_scale=1.25)
        render_path = render_preview(
            "stage3_charA_visitor.png",
            cam_location=(0.95, -1.95, 0.78),
            cam_target=(0.0, 0.0, 0.56),
            resolution=(800, 900),
            lens=46,
        )
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = False
        bpy.context.scene.frame_set(1)
        bpy.data.objects.remove(pedestal, do_unlink=True)
        blend_path = save_blend("visitor_future.blend")
        tri_count = sum(len(p.vertices) - 2 for p in mesh_obj.data.polygons)
        print(f"STAGE3A_OK | tris={tri_count} | blend={blend_path} | glb={glb_path} | render={render_path}")

    return arm_obj, mesh_obj


if __name__ == "__main__":
    clear_scene(keep_materials=False)
    build_visitor_asset(export_files=True)
