"""
stage3_char_guardian.py — ETAPA 3 (Personaje C): Guardián del Tiempo
Criatura sobrenatural antigua (~2.35 m con astrolabio).
Silueta diferenciada sin piernas humanas: manto astral flotante en capas azul noche
y violeta con ribetes de oro antiguo, rostro-máscara ancestral con ojos dorados y
gema temporal, hombreras de media luna, mangas rituales, orbe temporal y gran
halo-astrolabio mecánico giratorio tras la espalda con cristales orbitales.
Animaciones NLA: Appear, Idle_Mystic, Final_Blessing.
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
    add_crystal,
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


def create_guardian_armature():
    arm_data = bpy.data.armatures.new("Guardian_Armature")
    arm_obj = bpy.data.objects.new("Guardian_Rig", arm_data)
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

    make_bone("Root", (0, 0, 0.0), (0, 0, 0.30))
    make_bone("LowerRobe", (0, 0, 0.22), (0, 0, 1.05), "Root")
    make_bone("UpperTorso", (0, 0, 1.05), (0, 0, 1.62), "LowerRobe")
    make_bone("Head", (0, 0, 1.66), (0, 0, 2.08), "UpperTorso")
    # Astrolabio dorsal con eje hacia +Y para rotar en su plano XZ al girar Y local o global
    make_bone("Astrolabe", (0, 0.24, 1.68), (0, 0.44, 1.68), "UpperTorso")
    make_bone("ChronoOrb", (0, -0.32, 1.24), (0, -0.32, 1.38), "UpperTorso")

    for side, sx in (("L", 1.0), ("R", -1.0)):
        make_bone(f"Arm.{side}", (sx * 0.28, 0.0, 1.54), (sx * 0.46, -0.06, 1.22), "UpperTorso")
        make_bone(f"Hand.{side}", (sx * 0.46, -0.06, 1.22), (sx * 0.42, -0.20, 1.16), f"Arm.{side}")

    bpy.ops.object.mode_set(mode='OBJECT')
    return arm_obj


def model_guardian_parts(mats):
    parts = []

    # 1. MANTO ASTRAL FLOTANTE EN CAPAS (silueta etérea sin piernas)
    inner_vortex = add_cylinder(
        "Guard_InnerVortex", radius1=0.14, radius2=0.22, depth=0.75, segments=16,
        location=(0, 0, 0.52), mat=mats["Mat_Violet_Portal"]
    )
    robe_lower_profile = [
        (0.46, 0.16),
        (0.39, 0.36),
        (0.32, 0.62),
        (0.25, 0.88),
        (0.21, 1.08),
    ]
    robe_lower = add_lathe_object(
        "Guard_LowerRobe", robe_lower_profile, segments=24,
        cap_bottom=False, cap_top=True, mat=mats["Mat_NightBlue_Wall"]
    )
    robe_lower.scale = (1.05, 0.82, 1.0)

    gold_hem = add_torus(
        "Guard_GoldHem", major_radius=0.455, minor_radius=0.018, major_seg=24, minor_seg=8,
        location=(0, 0, 0.165), scale=(1.05, 0.82, 1.0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    # Estola ritual frontal colgante
    stole = add_rounded_box(
        "Guard_FrontStole", size=(0.17, 0.03, 0.82),
        location=(0, -0.25, 0.66), rotation=(math.radians(-12), 0, 0),
        bevel_width=0.008, mat=mats["Mat_Fabric_Purple"]
    )
    stole_trim = add_rounded_box(
        "Guard_StoleRune", size=(0.08, 0.036, 0.56),
        location=(0, -0.258, 0.66), rotation=(math.radians(-12), 0, 0),
        bevel_width=0.005, mat=mats["Mat_AntiqueGold_Brass"]
    )
    parts.extend([
        (inner_vortex, "LowerRobe"), (robe_lower, "LowerRobe"), (gold_hem, "LowerRobe"),
        (stole, "LowerRobe"), (stole_trim, "LowerRobe")
    ])

    # 2. TORSO SUPERIOR, CAPA Y HOMBRERAS DE MEDIA LUNA
    torso_profile = [
        (0.20, 1.04),
        (0.24, 1.24),
        (0.29, 1.46),
        (0.22, 1.60),
        (0.11, 1.65),
    ]
    upper_robe = add_lathe_object(
        "Guard_UpperTorso", torso_profile, segments=22, mat=mats["Mat_Fabric_Purple"]
    )
    upper_robe.scale = (1.08, 0.80, 1.0)

    collar_high = add_torus(
        "Guard_ArcaneCollar", major_radius=0.17, minor_radius=0.036, major_seg=20, minor_seg=10,
        location=(0, 0.01, 1.62), scale=(1.12, 0.85, 1.15),
        mat=mats["Mat_AntiqueGold_Brass"]
    )

    chest_medallion = add_torus(
        "Guard_ChestRing", major_radius=0.095, minor_radius=0.018, major_seg=18, minor_seg=8,
        location=(0, -0.20, 1.40), rotation=(math.radians(82), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    chest_gem = add_crystal(
        "Guard_ChestCrystal", radius=0.048, height=0.14, sides=6,
        location=(0, -0.215, 1.33), mat=mats["Mat_Turquoise_Glow"]
    )
    parts.extend([
        (upper_robe, "UpperTorso"), (collar_high, "UpperTorso"),
        (chest_medallion, "UpperTorso"), (chest_gem, "UpperTorso")
    ])

    for side, sx in (("L", 1.0), ("R", -1.0)):
        pauldron = add_torus(
            f"Guard_Pauldron_{side}", major_radius=0.13, minor_radius=0.024, major_seg=18, minor_seg=8,
            location=(sx * 0.30, 0.0, 1.56),
            rotation=(0, sx * math.radians(32), 0),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        p_gem = add_uv_sphere(
            f"Guard_PauldronGem_{side}", radius=0.026, u_segments=10, v_segments=8,
            location=(sx * 0.34, -0.04, 1.61), mat=mats["Mat_Violet_Portal"]
        )
        parts.extend([(pauldron, "UpperTorso"), (p_gem, "UpperTorso")])

    # 3. ROSTRO MISTERIOSO Y CORONA SOLAR
    hood = add_uv_sphere(
        "Guard_Hood", radius=0.185, u_segments=18, v_segments=14,
        scale=(1.04, 1.08, 1.18), location=(0, 0.025, 1.85),
        mat=mats["Mat_NightBlue_Wall"]
    )
    mask = add_uv_sphere(
        "Guard_Mask", radius=0.145, u_segments=18, v_segments=14,
        scale=(0.88, 0.76, 1.18), location=(0, -0.092, 1.84),
        mat=mats["Mat_Cream_Frosting"]
    )
    mask_rim = add_torus(
        "Guard_MaskRim", major_radius=0.136, minor_radius=0.016, major_seg=20, minor_seg=8,
        location=(0, -0.125, 1.84), rotation=(math.radians(90), 0, 0),
        scale=(0.88, 1.18, 1.0), mat=mats["Mat_AntiqueGold_Brass"]
    )
    third_eye = add_crystal(
        "Guard_ForeheadCrystal", radius=0.025, height=0.085, sides=6,
        location=(0, -0.192, 1.89), mat=mats["Mat_Turquoise_Glow"]
    )
    parts.extend([(hood, "Head"), (mask, "Head"), (mask_rim, "Head"), (third_eye, "Head")])

    for side, sx in (("L", 1.0), ("R", -1.0)):
        eye = add_rounded_box(
            f"Guard_MysticEye_{side}", size=(0.048, 0.024, 0.020),
            location=(sx * 0.052, -0.188, 1.845),
            rotation=(0, sx * math.radians(-14), 0),
            bevel_width=0.006, mat=mats["Mat_Gold_Glow"]
        )
        horn = add_tube_curve(
            f"Guard_CrownHorn_{side}",
            [(sx * 0.08, -0.06, 1.96), (sx * 0.16, -0.04, 2.08), (sx * 0.13, -0.02, 2.20)],
            radius=0.022, bevel_res=4, taper_end=0.22, mat=mats["Mat_AntiqueGold_Brass"]
        )
        parts.extend([(eye, "Head"), (horn, "Head")])

    crown_spire = add_crystal(
        "Guard_CrownCenter", radius=0.032, height=0.18, sides=6,
        location=(0, -0.05, 1.98), mat=mats["Mat_AntiqueGold_Brass"]
    )
    parts.append((crown_spire, "Head"))

    # 4. GRAN HALO / ASTROLABIO GIRATORIO DORSAL
    outer_halo = add_torus(
        "Guard_AstrolabeOuter", major_radius=0.56, minor_radius=0.022, major_seg=28, minor_seg=8,
        location=(0, 0.24, 1.68), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    inner_halo = add_torus(
        "Guard_AstrolabeInner", major_radius=0.38, minor_radius=0.015, major_seg=24, minor_seg=8,
        location=(0, 0.24, 1.68), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_Copper_Aged"]
    )
    parts.extend([(outer_halo, "Astrolabe"), (inner_halo, "Astrolabe")])

    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cz = 0.56 * ca, 1.68 + 0.56 * sa
        spoke = add_cylinder(
            f"Guard_HaloSpoke_{k}", radius1=0.010, radius2=0.004, depth=0.22, segments=8,
            location=(0.48 * ca, 0.24, 1.68 + 0.48 * sa),
            rotation=(0, math.pi * 0.5 - ang, 0),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        parts.append((spoke, "Astrolabe"))
        if k % 2 == 0:
            orb_mat = mats["Mat_Turquoise_Glow"] if (k % 4 == 0) else mats["Mat_Violet_Portal"]
            r_gem = add_crystal(
                f"Guard_HaloGem_{k}", radius=0.036, height=0.11, sides=6,
                location=(0.64 * ca, 0.24, 1.68 + 0.64 * sa - 0.055),
                mat=orb_mat
            )
            parts.append((r_gem, "Astrolabe"))

    # 5. MANGAS ANCHAS RITUALES, MANOS FLOTANTES DORADAS Y ORBE TEMPORAL
    orb_core = add_uv_sphere(
        "Guard_ChronoOrb", radius=0.072, u_segments=14, v_segments=12,
        location=(0, -0.32, 1.24), mat=mats["Mat_Turquoise_Glow"]
    )
    orb_ring = add_torus(
        "Guard_ChronoOrbRing", major_radius=0.105, minor_radius=0.010, major_seg=18, minor_seg=6,
        location=(0, -0.32, 1.24), rotation=(math.radians(32), math.radians(24), 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    parts.extend([(orb_core, "ChronoOrb"), (orb_ring, "ChronoOrb")])

    for side, sx in (("L", 1.0), ("R", -1.0)):
        sleeve = add_tube_curve(
            f"Guard_Sleeve_{side}",
            [(sx * 0.28, 0.0, 1.54), (sx * 0.39, -0.03, 1.38), (sx * 0.46, -0.06, 1.22)],
            radius=0.062, bevel_res=5, taper_end=1.45, mat=mats["Mat_NightBlue_Wall"]
        )
        sleeve_trim = add_torus(
            f"Guard_SleeveTrim_{side}", major_radius=0.088, minor_radius=0.012, major_seg=16, minor_seg=6,
            location=(sx * 0.46, -0.06, 1.22),
            rotation=(0, sx * math.radians(-28), 0),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        # Mano ritual flotante dorada separada ligeramente de la manga
        hand_palm = add_rounded_box(
            f"Guard_Hand_{side}", size=(0.045, 0.088, 0.11),
            location=(sx * 0.41, -0.20, 1.18),
            rotation=(math.radians(42), sx * math.radians(18), sx * math.radians(-22)),
            bevel_width=0.014, mat=mats["Mat_AntiqueGold_Brass"]
        )
        parts.extend([
            (sleeve, f"Arm.{side}"), (sleeve_trim, f"Arm.{side}"),
            (hand_palm, f"Hand.{side}"),
        ])

    return parts


def animate_guardian(arm_obj):
    pb = arm_obj.pose.bones

    # 1. Appear (aparición mística ascendente, 40 frames)
    act_app = begin_action(arm_obj, "Appear")
    app_keys = [
        (1, -0.45, 0.35, -35.0, 0.0),
        (16, 0.08, 1.02, 48.0, 1.6),
        (28, 0.02, 1.0, 18.0, 2.6),
        (40, 0.0, 1.0, 0.0, 3.14),
    ]
    for f, z_off, sc, arm_deg, halo_rot in app_keys:
        reset_pose(arm_obj)
        pb["LowerRobe"].location = (0, 0, z_off)
        pb["LowerRobe"].scale = (sc, sc, sc)
        pb["Astrolabe"].rotation_euler = (0, halo_rot, 0)
        pb["Arm.L"].rotation_euler = (math.radians(arm_deg), 0, math.radians(-abs(arm_deg) * 0.4))
        pb["Arm.R"].rotation_euler = (math.radians(arm_deg), 0, math.radians(abs(arm_deg) * 0.4))
        for b in arm_obj.pose.bones:
            b.keyframe_insert(data_path="rotation_euler", frame=f)
        pb["LowerRobe"].keyframe_insert(data_path="location", frame=f)
        pb["LowerRobe"].keyframe_insert(data_path="scale", frame=f)
    push_action_to_nla(arm_obj, act_app)

    # 2. Idle_Mystic (levitación suave + rotación continua del astrolabio, 60 frames)
    act_idle = begin_action(arm_obj, "Idle_Mystic")
    for idx in range(6):
        f = 1 + idx * 12
        phase = (2.0 * math.pi * idx) / 5.0
        s = math.sin(phase)
        c = math.cos(phase)
        reset_pose(arm_obj)
        pb["LowerRobe"].location = (0, 0, 0.045 * s)
        pb["UpperTorso"].rotation_euler = (math.radians(2.5 * c), 0, math.radians(2.5 * s))
        pb["Head"].rotation_euler = (math.radians(-2.0 * c), 0, math.radians(-3.0 * s))
        pb["Astrolabe"].rotation_euler = (0, phase, 0)
        pb["ChronoOrb"].location = (0, 0.03 * s, 0)
        pb["ChronoOrb"].rotation_euler = (phase, phase * 0.5, 0)
        pb["Arm.L"].rotation_euler = (math.radians(8.0 * s), 0, math.radians(-6.0))
        pb["Arm.R"].rotation_euler = (math.radians(-8.0 * s), 0, math.radians(6.0))
        pb["LowerRobe"].scale = (1.0, 1.0, 1.0)
        pb["LowerRobe"].keyframe_insert(data_path="scale", frame=f)
        key_all_bones(arm_obj, f, loc_bones=("Root", "LowerRobe", "ChronoOrb"))
    push_action_to_nla(arm_obj, act_idle)

    # 3. Final_Blessing (gesto final solemne de bendición y despedida, 54 frames)
    act_fin = begin_action(arm_obj, "Final_Blessing")
    fin_keys = [
        (1, 0.0, 0.0, 0.0, 0.0, 0.0),
        (18, 0.09, 105.0, -10.0, 0.20, 1.5),
        (34, 0.06, 92.0, 14.0, 0.14, 3.0),
        (54, 0.0, 0.0, 0.0, 0.0, 4.5),
    ]
    for f, z_off, arm_up, head_bow, orb_up, halo_r in fin_keys:
        reset_pose(arm_obj)
        pb["LowerRobe"].location = (0, 0, z_off)
        pb["LowerRobe"].scale = (1.0, 1.0, 1.0)
        pb["LowerRobe"].keyframe_insert(data_path="scale", frame=f)
        pb["Head"].rotation_euler = (math.radians(head_bow), 0, 0)
        pb["Astrolabe"].rotation_euler = (0, halo_r, 0)
        pb["ChronoOrb"].location = (0, orb_up, 0)
        pb["Arm.L"].rotation_euler = (math.radians(arm_up), 0, math.radians(-28.0 if arm_up > 0 else 0))
        pb["Arm.R"].rotation_euler = (math.radians(arm_up), 0, math.radians(28.0 if arm_up > 0 else 0))
        pb["Hand.L"].rotation_euler = (math.radians(-20.0 if arm_up > 0 else 0), 0, 0)
        pb["Hand.R"].rotation_euler = (math.radians(-20.0 if arm_up > 0 else 0), 0, 0)
        key_all_bones(arm_obj, f, loc_bones=("Root", "LowerRobe", "ChronoOrb"))
    push_action_to_nla(arm_obj, act_fin)
    reset_pose(arm_obj)


def build_guardian_asset(export_files=True):
    mats = ensure_material_library()
    arm_obj = create_guardian_armature()
    parts = model_guardian_parts(mats)
    mesh_obj = bind_rigid_parts_to_bones(arm_obj, parts, "TimeGuardian_Mesh")
    animate_guardian(arm_obj)

    if export_files:
        glb_path = export_glb("time_guardian.glb", export_animations=True)
        reset_pose(arm_obj)
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = (tr.name != "Idle_Mystic")
        bpy.context.scene.frame_set(12)

        pedestal = add_cylinder(
            "QA_Pedestal", radius1=0.95, radius2=1.05, depth=0.06, segments=28,
            location=(0, 0, -0.03), mat=mats["Mat_NightBlue_Wall"]
        )
        setup_cinematic_lighting(energy_scale=1.3)
        render_path = render_preview(
            "stage3_charC_guardian.png",
            cam_location=(1.65, -3.55, 1.55),
            cam_target=(0.0, 0.0, 1.25),
            resolution=(840, 1024),
            lens=44,
        )
        for tr in arm_obj.animation_data.nla_tracks:
            tr.mute = False
        bpy.context.scene.frame_set(1)
        bpy.data.objects.remove(pedestal, do_unlink=True)
        blend_path = save_blend("time_guardian.blend")
        tri_count = sum(len(p.vertices) - 2 for p in mesh_obj.data.polygons)
        print(f"STAGE3C_OK | tris={tri_count} | blend={blend_path} | glb={glb_path} | render={render_path}")

    return arm_obj, mesh_obj


if __name__ == "__main__":
    clear_scene(keep_materials=False)
    build_guardian_asset(export_files=True)
