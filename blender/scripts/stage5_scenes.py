"""
stage5_scenes.py — ETAPA 5: Construcción de los Cuatro Escenarios 3D Completos
1. Escenario 1 — El cumpleaños (scene1_birthday.blend / .glb)
2. Escenario 2 — Dimensión desconocida (scene2_dimension.blend / .glb)
3. Escenario 3 — Taller del inventor (scene3_workshop.blend / .glb)
4. Escenario 4 — Regreso (scene4_return.blend / .glb)

Cada escenario incluye suelo/terreno, paredes o envolvente de fondo, iluminación,
elementos decorativos, objetos clave con nombres semánticos y composición visual completa.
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
    add_ico_sphere,
    add_lathe_object,
    add_torus,
    add_gear,
    add_tube_curve,
    add_crystal,
    setup_cinematic_lighting,
    render_preview,
    save_blend,
    export_glb,
)
from stage1_materials import ensure_material_library
from stage4_props import (
    create_empty,
    join_parts_into_mesh,
    build_analog_clock_parts,
    build_time_machine,
    build_temporal_piece,
    build_activation_artifact,
    build_crystal_cluster,
    build_small_mechanism,
    build_workbench,
    build_bookshelf,
    build_tools_set,
    build_tall_clock,
    build_glowing_jar,
    build_book_stack,
    build_workshop_lamp,
    build_cable_run,
    build_birthday_cake_set,
    build_gift_box,
    build_balloon_bunch,
    build_bunting_garland,
    build_confetti_cloud,
)


def build_curved_backdrop_room(prefix, radius=4.8, wall_height=3.6, panels=5,
                               wall_mat_key="Mat_NightBlue_Wall", wainscot_mat_key="Mat_WarmWood_Dark",
                               arch_glow_key="Mat_Gold_Glow", mats=None):
    """Construye un hemiciclo arquitectónico cálido (paneles, zócalo de madera, pilastras y ventanales)."""
    objs = []
    start_ang = math.radians(15)
    end_ang = math.radians(165)
    panel_w = (2.0 * radius * math.sin((end_ang - start_ang) / (2.0 * panels))) * 1.04

    for i in range(panels):
        t0 = start_ang + (end_ang - start_ang) * (i / panels)
        t1 = start_ang + (end_ang - start_ang) * ((i + 1) / panels)
        tm = 0.5 * (t0 + t1)
        px, py = radius * math.cos(tm), radius * math.sin(tm)
        rot_z = tm - math.pi * 0.5

        # Muro principal azul noche + zócalo artesanal de madera
        wall = add_rounded_box(
            f"{prefix}_Wall_{i}", size=(panel_w, 0.16, wall_height),
            location=(px, py, wall_height * 0.5), rotation=(0, 0, rot_z),
            bevel_width=0.02, mat=mats[wall_mat_key]
        )
        wainscot = add_rounded_box(
            f"{prefix}_Wainscot_{i}", size=(panel_w * 0.96, 0.20, 1.05),
            location=(px, py, 0.525), rotation=(0, 0, rot_z),
            bevel_width=0.02, mat=mats[wainscot_mat_key]
        )
        crown = add_rounded_box(
            f"{prefix}_Crown_{i}", size=(panel_w * 1.02, 0.24, 0.12),
            location=(px, py, wall_height + 0.04), rotation=(0, 0, rot_z),
            bevel_width=0.015, mat=mats["Mat_WarmWood_Light"]
        )
        objs.extend([wall, wainscot, crown])

        # Ventanales arqueados cálidos en los paneles laterales-intermedios
        if i in (1, 3):
            win_frame = add_rounded_box(
                f"{prefix}_WinFrame_{i}", size=(0.95, 0.22, 1.45),
                location=(px, py, 2.15), rotation=(0, 0, rot_z),
                bevel_width=0.025, mat=mats["Mat_WarmWood_Light"]
            )
            win_pane = add_rounded_box(
                f"{prefix}_WinGlow_{i}", size=(0.76, 0.24, 1.24),
                location=(px, py, 2.15), rotation=(0, 0, rot_z),
                bevel_width=0.01, mat=mats[arch_glow_key]
            )
            win_bar_v = add_rounded_box(
                f"{prefix}_WinBarV_{i}", size=(0.05, 0.26, 1.26),
                location=(px, py, 2.15), rotation=(0, 0, rot_z),
                bevel_width=0.005, mat=mats["Mat_WarmWood_Dark"]
            )
            win_bar_h = add_rounded_box(
                f"{prefix}_WinBarH_{i}", size=(0.78, 0.26, 0.05),
                location=(px, py, 2.15), rotation=(0, 0, rot_z),
                bevel_width=0.005, mat=mats["Mat_WarmWood_Dark"]
            )
            objs.extend([win_frame, win_pane, win_bar_v, win_bar_h])

    # Pilastras entre paneles con apliques de luz cálida
    for i in range(panels + 1):
        ang = start_ang + (end_ang - start_ang) * (i / panels)
        px, py = (radius - 0.06) * math.cos(ang), (radius - 0.06) * math.sin(ang)
        pil = add_cylinder(
            f"{prefix}_Pilaster_{i}", radius1=0.14, radius2=0.12, depth=wall_height + 0.12, segments=12,
            location=(px, py, (wall_height + 0.12) * 0.5), mat=mats["Mat_WarmWood_Dark"]
        )
        cap = add_cylinder(
            f"{prefix}_PilCap_{i}", radius1=0.17, radius2=0.17, depth=0.10, segments=12,
            location=(px, py, wall_height + 0.12), mat=mats["Mat_AntiqueGold_Brass"]
        )
        objs.extend([pil, cap])
        if i in (1, 2, 3, 4):
            lx, ly = (radius - 0.22) * math.cos(ang), (radius - 0.22) * math.sin(ang)
            sconce_arm = add_cylinder(
                f"{prefix}_SconceArm_{i}", radius1=0.02, radius2=0.02, depth=0.18, segments=8,
                location=(lx, ly, 2.35), rotation=(math.radians(90), 0, ang - math.pi * 0.5),
                mat=mats["Mat_AntiqueGold_Brass"]
            )
            sconce_orb = add_uv_sphere(
                f"{prefix}_SconceBulb_{i}", radius=0.075, u_segments=10, v_segments=8,
                location=((radius - 0.28) * math.cos(ang), (radius - 0.28) * math.sin(ang), 2.40),
                mat=mats["Mat_Gold_Glow"]
            )
            objs.extend([sconce_arm, sconce_orb])

    return join_parts_into_mesh(f"{prefix}_Architecture", objs)


# =========================================================================
# ESCENARIO 1 — EL CUMPLEAÑOS
# =========================================================================

def populate_scene1_birthday():
    mats = ensure_material_library()

    # Suelo artesanal de madera con borde de latón y alfombra circular tejida
    floor_objs = [
        add_cylinder("S1_MainFloor", radius1=5.0, radius2=5.15, depth=0.22, segments=32, location=(0, 0, -0.11), mat=mats["Mat_WarmWood_Dark"]),
        add_torus("S1_FloorRim", major_radius=5.02, minor_radius=0.055, major_seg=32, minor_seg=8, location=(0, 0, -0.01), mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("S1_RugOuter", radius1=2.35, radius2=2.35, depth=0.025, segments=28, location=(0, -0.45, 0.012), mat=mats["Mat_Fabric_Navy"]),
        add_torus("S1_RugTrim", major_radius=2.30, minor_radius=0.032, major_seg=28, minor_seg=8, location=(0, -0.45, 0.02), mat=mats["Mat_RetroOrange_Paint"]),
        add_torus("S1_RugInnerRing", major_radius=1.45, minor_radius=0.022, major_seg=24, minor_seg=6, location=(0, -0.45, 0.022), mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    join_parts_into_mesh("Scene1_Floor", floor_objs)

    # Paredes y fondo acogedor/misterioso
    build_curved_backdrop_room(
        "Scene1", radius=4.75, wall_height=3.55, panels=5,
        wall_mat_key="Mat_NightBlue_Wall", wainscot_mat_key="Mat_WarmWood_Dark",
        arch_glow_key="Mat_DeepNavy_Metal", mats=mats
    )

    # Máquina del tiempo protagonista en el centro-fondo
    tm = build_time_machine("S1_TimeMachine", location=(0.0, 1.35, 0.0), mats=mats)

    # Elementos de cumpleaños discretos y mobiliario cálido
    side_table = add_lathe_object(
        "S1_SideTable",
        [(0.28, 0.0), (0.24, 0.04), (0.06, 0.08), (0.06, 0.62), (0.46, 0.66), (0.48, 0.70)],
        segments=20, location=(-2.55, 0.35, 0.0), mat=mats["Mat_WarmWood_Light"]
    )
    build_workshop_lamp("S1_WarmLamp", location=(-2.55, 0.35, 0.70), rotation=(0, 0, math.radians(-35)), mats=mats)
    build_book_stack("S1_TableBooks", location=(-2.38, 0.22, 0.70), mats=mats)

    # Regalos discretos y globos suaves en los laterales
    build_gift_box("S1_Gift1", size=(0.36, 0.36, 0.30), location=(2.35, 0.55, 0.0), rotation=(0, 0, -0.35), box_mat_key="Mat_Fabric_Purple", ribbon_mat_key="Mat_AntiqueGold_Brass", mats=mats)
    build_gift_box("S1_Gift2", size=(0.26, 0.28, 0.24), location=(2.70, 0.20, 0.0), rotation=(0, 0, 0.25), box_mat_key="Mat_RetroOrange_Paint", ribbon_mat_key="Mat_Turquoise_Glow", mats=mats)
    build_balloon_bunch("S1_DiscreetBalloons", location=(2.65, 1.05, 0.0), mats=mats)
    build_bunting_garland("S1_DiscreetGarland", p_start=(-3.3, 2.75, 3.15), p_end=(3.3, 2.75, 3.15), sag=0.38, flags=9, mats=mats)

    # Estantería hogareña lateral
    build_bookshelf("S1_HomeShelf", location=(-3.35, 1.95, 0.0), rotation=(0, 0, math.radians(48)), mats=mats)
    build_book_stack("S1_ShelfBooks", location=(-3.30, 1.90, 1.21), rotation=(0, 0, math.radians(48)), mats=mats)

    # Marcadores de posición para Three.js
    create_empty("Spawn_Protagonist", location=(-1.15, -1.35, 0.0), rotation=(0, 0, math.radians(-25)))
    return tm


# =========================================================================
# ESCENARIO 2 — DIMENSIÓN DESCONOCIDA
# =========================================================================

def build_glowing_mushroom(name, location, height=0.85, cap_r=0.34, glow_key="Mat_Turquoise_Glow", tilt=(0, 0, 0), mats=None):
    stem = add_tube_curve(
        f"{name}_Stem",
        [(0, 0, 0), (0.04, -0.02, height * 0.48), (0.0, 0.0, height * 0.92)],
        radius=cap_r * 0.22, bevel_res=4, taper_end=0.72, mat=mats["Mat_Cream_Frosting"]
    )
    cap = add_lathe_object(
        f"{name}_Cap",
        [(cap_r * 0.18, height * 0.84), (cap_r, height * 0.86), (cap_r * 0.78, height * 1.04), (0.02, height * 1.14)],
        segments=18, location=(0, 0, 0), mat=mats[glow_key]
    )
    spots = []
    for k in range(5):
        ang = (2.0 * math.pi * k) / 5.0
        sp = add_uv_sphere(
            f"{name}_Spot_{k}", radius=cap_r * 0.11, u_segments=8, v_segments=6,
            location=(cap_r * 0.52 * math.cos(ang), cap_r * 0.52 * math.sin(ang), height * 1.02),
            mat=mats["Mat_Gold_Glow"]
        )
        spots.append(sp)
    return join_parts_into_mesh(name, [stem, cap] + spots, location=location, rotation=tilt)


def build_alien_flora(name, location, height=1.6, scale=1.0, mats=None):
    pts = [(0, 0, 0), (0.12 * scale, 0.05, height * 0.4), (-0.08 * scale, -0.04, height * 0.78), (0.14 * scale, 0.0, height)]
    stalk = add_tube_curve(f"{name}_Stalk", pts, radius=0.07 * scale, bevel_res=4, taper_end=0.35, mat=mats["Mat_Flora_Teal"])
    bulb = add_uv_sphere(f"{name}_Bulb", radius=0.14 * scale, u_segments=12, v_segments=10, location=pts[-1], mat=mats["Mat_Violet_Portal"])
    leaf1 = add_tube_curve(f"{name}_LeafA", [(0.05, 0, height * 0.35), (0.36 * scale, -0.1, height * 0.55), (0.28 * scale, -0.14, height * 0.70)], radius=0.04 * scale, bevel_res=3, taper_end=0.2, mat=mats["Mat_Flora_Teal"])
    leaf2 = add_tube_curve(f"{name}_LeafB", [(-0.04, 0, height * 0.52), (-0.34 * scale, 0.1, height * 0.72), (-0.25 * scale, 0.12, height * 0.86)], radius=0.036 * scale, bevel_res=3, taper_end=0.2, mat=mats["Mat_Flora_Teal"])
    return join_parts_into_mesh(name, [stalk, bulb, leaf1, leaf2], location=location)


def populate_scene2_dimension():
    mats = ensure_material_library()

    # Terreno sobrenatural (isla flotante principal con raíz cónica rocosa y sendero)
    terrain_objs = [
        add_cylinder("S2_IslandTop", radius1=5.1, radius2=4.85, depth=0.34, segments=14, location=(0, 0, -0.17), smooth=False, mat=mats["Mat_Stone_Dimension"]),
        add_cylinder("S2_IslandRoot", radius1=1.4, radius2=4.6, depth=1.65, segments=12, location=(0, 0, -1.15), smooth=False, mat=mats["Mat_NightBlue_Wall"]),
        add_torus("S2_IslandRuneRing", major_radius=3.45, minor_radius=0.045, major_seg=28, minor_seg=6, location=(0, 0, 0.01), mat=mats["Mat_Violet_Portal"]),
    ]
    # Rocas perimetrales y monolitos sobrenaturales al fondo
    rock_specs = [
        ((-3.6, 2.2, 0.45), (1.3, 1.0, 1.9), 0.75),
        ((3.5, 2.4, 0.55), (1.4, 1.1, 2.3), 0.80),
        ((0.3, 4.1, 0.70), (2.2, 1.0, 2.6), 0.85),
        ((-2.2, 3.8, 0.40), (1.2, 0.9, 1.6), 0.72),
        ((2.3, 3.7, 0.50), (1.5, 1.0, 1.8), 0.76),
    ]
    for idx, (loc, sc, rad) in enumerate(rock_specs):
        rk = add_ico_sphere(f"S2_Rock_{idx}", radius=rad, subdivisions=1, scale=sc, location=loc, smooth=False, mat=mats["Mat_Stone_Dimension"])
        terrain_objs.append(rk)

    # Pedestal/altar para la pieza temporal interactiva
    altar_base = add_cylinder("S2_AltarBase", radius1=0.62, radius2=0.46, depth=0.42, segments=6, location=(1.45, -0.35, 0.21), smooth=False, mat=mats["Mat_Stone_Dimension"])
    altar_ring = add_torus("S2_AltarRing", major_radius=0.48, minor_radius=0.03, major_seg=18, minor_seg=6, location=(1.45, -0.35, 0.44), mat=mats["Mat_AntiqueGold_Brass"])
    terrain_objs.extend([altar_base, altar_ring])
    join_parts_into_mesh("Scene2_TerrainAndRocks", terrain_objs)

    # Portal dimensional antiguo al fondo-izquierda
    p_arch_objs = [
        add_cylinder("S2_PortalBase", radius1=1.18, radius2=1.08, depth=0.22, segments=8, location=(0, 0, 0.11), mat=mats["Mat_Stone_Dimension"]),
        add_torus("S2_PortalStoneArch", major_radius=0.95, minor_radius=0.14, major_seg=18, minor_seg=8, location=(0, 0, 1.18), rotation=(math.radians(90), 0, 0), mat=mats["Mat_Stone_Dimension"]),
        add_torus("S2_PortalBrassRing", major_radius=0.80, minor_radius=0.055, major_seg=24, minor_seg=8, location=(0, 0, 1.18), rotation=(math.radians(90), 0, 0), mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    portal_root = create_empty("S2_Portal_Root", location=(-1.85, 2.15, 0.0), rotation=(0, 0, math.radians(-24)))
    join_parts_into_mesh("S2_PortalArch", p_arch_objs, parent=portal_root)

    vortex_objs = [
        add_cylinder("S2_VortexDisc", radius1=0.76, radius2=0.76, depth=0.035, segments=24, location=(0, 0, 0), rotation=(math.radians(90), 0, 0), mat=mats["Mat_Violet_Portal"]),
        add_torus("S2_VortexInner", major_radius=0.46, minor_radius=0.03, major_seg=20, minor_seg=8, location=(0, -0.02, 0), rotation=(math.radians(90), 0, 0), mat=mats["Mat_Turquoise_Glow"]),
    ]
    vortex_mesh = join_parts_into_mesh("S2_PortalVortex", vortex_objs, location=(0, 0, 1.18), parent=portal_root)

    # Vegetación fantástica, cristales y hongos luminosos
    build_glowing_mushroom("S2_MushA", (-2.65, -0.85, 0.0), height=1.05, cap_r=0.42, glow_key="Mat_Turquoise_Glow", tilt=(0.08, -0.1, 0), mats=mats)
    build_glowing_mushroom("S2_MushB", (-3.05, -0.35, 0.0), height=0.68, cap_r=0.28, glow_key="Mat_Orange_Glow", tilt=(-0.1, 0.12, 0), mats=mats)
    build_glowing_mushroom("S2_MushC", (2.85, 0.65, 0.0), height=1.15, cap_r=0.46, glow_key="Mat_Violet_Portal", tilt=(0.06, 0.08, 0), mats=mats)
    build_glowing_mushroom("S2_MushD", (3.25, 0.05, 0.0), height=0.72, cap_r=0.30, glow_key="Mat_Turquoise_Glow", mats=mats)
    build_glowing_mushroom("S2_MushE", (0.25, 2.85, 0.0), height=0.92, cap_r=0.36, glow_key="Mat_Orange_Glow", mats=mats)

    build_alien_flora("S2_FloraL", (-3.55, 0.95, 0.0), height=2.1, scale=1.1, mats=mats)
    build_alien_flora("S2_FloraR", (3.35, 1.85, 0.0), height=2.3, scale=1.2, mats=mats)
    build_alien_flora("S2_FloraBack", (0.85, 3.25, 0.0), height=1.9, scale=1.0, mats=mats)

    build_crystal_cluster("S2_CrystalA", location=(-1.05, 3.10, 0.0), scale=(1.4, 1.4, 1.5), glow_mat_key="Mat_Turquoise_Glow", mats=mats)
    build_crystal_cluster("S2_CrystalB", location=(2.45, -1.55, 0.0), scale=(1.1, 1.1, 1.2), glow_mat_key="Mat_Violet_Portal", mats=mats)

    # Elementos flotantes (islotes + anillos dorados en el aire listos para animar)
    floating_objs = []
    float_specs = [
        ("S2_FloatingIsle_0", (-3.1, 2.6, 2.45), 0.42, "Mat_Turquoise_Glow"),
        ("S2_FloatingIsle_1", (2.8, 2.5, 2.75), 0.48, "Mat_Violet_Portal"),
        ("S2_FloatingIsle_2", (0.2, 3.7, 3.05), 0.52, "Mat_Gold_Glow"),
    ]
    for f_name, f_loc, f_rad, g_key in float_specs:
        f_rock = add_ico_sphere(f"{f_name}_R", radius=f_rad, subdivisions=1, scale=(1.3, 1.1, 0.65), location=(0, 0, 0), smooth=False, mat=mats["Mat_Stone_Dimension"])
        f_crys = add_crystal(f"{f_name}_C", radius=f_rad * 0.35, height=f_rad * 1.2, sides=6, location=(0, 0, f_rad * 0.35), mat=mats[g_key])
        f_ring = add_torus(f"{f_name}_T", major_radius=f_rad * 1.45, minor_radius=0.02, major_seg=18, minor_seg=6, location=(0, 0, 0), rotation=(0.3, -0.2, 0), mat=mats["Mat_AntiqueGold_Brass"])
        floating_objs.append(join_parts_into_mesh(f_name, [f_rock, f_crys, f_ring], location=f_loc))

    # PIEZA TEMPORAL INTERACTIVA levitando sobre el altar
    temporal_piece = build_temporal_piece("Interactive_TemporalPiece", location=(1.45, -0.35, 1.05), scale=(1.25, 1.25, 1.25), mats=mats)

    create_empty("Spawn_Protagonist", location=(-1.35, -0.95, 0.0), rotation=(0, 0, math.radians(-20)))
    create_empty("Spawn_Visitor", location=(0.05, 0.65, 0.0), rotation=(0, 0, math.radians(10)))
    return {
        "portal_vortex": vortex_mesh,
        "temporal_piece": temporal_piece,
        "floating_isles": floating_objs,
    }


# =========================================================================
# ESCENARIO 3 — TALLER DEL INVENTOR
# =========================================================================

def populate_scene3_workshop():
    mats = ensure_material_library()

    # Piso de taller octogonal con brújula/esfera de reloj de latón incrustada
    floor_objs = [
        add_cylinder("S3_FloorWood", radius1=5.15, radius2=5.30, depth=0.22, segments=16, location=(0, 0, -0.11), mat=mats["Mat_WarmWood_Light"]),
        add_cylinder("S3_CenterPlate", radius1=2.25, radius2=2.25, depth=0.03, segments=24, location=(0, -0.20, 0.015), mat=mats["Mat_DeepNavy_Metal"]),
        add_torus("S3_DialRingOuter", major_radius=2.22, minor_radius=0.04, major_seg=28, minor_seg=8, location=(0, -0.20, 0.025), mat=mats["Mat_AntiqueGold_Brass"]),
        add_torus("S3_DialRingInner", major_radius=1.05, minor_radius=0.028, major_seg=24, minor_seg=6, location=(0, -0.20, 0.028), mat=mats["Mat_Copper_Aged"]),
    ]
    join_parts_into_mesh("Scene3_WorkshopFloor", floor_objs)

    # Envolvente de taller con ventanales ámbar cálidos
    build_curved_backdrop_room(
        "Scene3", radius=4.85, wall_height=3.75, panels=5,
        wall_mat_key="Mat_DeepNavy_Metal", wainscot_mat_key="Mat_WarmWood_Dark",
        arch_glow_key="Mat_Amber_Warm", mats=mats
    )

    # Estanterías repletas de libros, frascos y mecanismos
    build_bookshelf("S3_ShelfL", location=(-3.35, 2.05, 0.0), rotation=(0, 0, math.radians(-38)), mats=mats)
    build_bookshelf("S3_ShelfR", location=(3.35, 2.05, 0.0), rotation=(0, 0, math.radians(38)), mats=mats)
    build_book_stack("S3_BooksA", location=(-3.45, 1.95, 1.21), mats=mats)
    build_book_stack("S3_BooksB", location=(3.25, 2.10, 0.69), mats=mats)
    build_glowing_jar("S3_JarA", location=(-3.15, 2.18, 1.73), glow_key="Mat_Turquoise_Glow", mats=mats)
    build_glowing_jar("S3_JarB", location=(3.50, 1.92, 1.21), glow_key="Mat_Violet_Portal", mats=mats)
    build_glowing_jar("S3_JarC", location=(3.20, 2.15, 1.73), glow_key="Mat_Orange_Glow", mats=mats)

    # Gran mesa de trabajo con herramientas, lámpara, mecanismos y frascos
    build_workbench("S3_Workbench", location=(2.55, -0.25, 0.0), rotation=(0, 0, math.radians(65)), mats=mats)
    build_tools_set("S3_DeskTools", location=(2.42, -0.35, 0.88), rotation=(0, 0, math.radians(65)), mats=mats)
    build_workshop_lamp("S3_DeskLamp", location=(2.72, 0.35, 0.88), rotation=(0, 0, math.radians(110)), mats=mats)
    build_small_mechanism("S3_DeskMech", location=(2.35, 0.15, 0.88), mats=mats)
    build_book_stack("S3_DeskBooks", location=(2.68, -0.82, 0.88), mats=mats)

    # Reloj de péndulo y relojes murales
    build_tall_clock("S3_GrandClock", location=(-2.85, 0.15, 0.0), rotation=(0, 0, math.radians(55)), mats=mats)
    wall_clocks = []
    wall_clocks.extend(build_analog_clock_parts("S3_WallClockA", (-1.55, 4.15, 2.55), 0.34, mats))
    wall_clocks.extend(build_analog_clock_parts("S3_WallClockB", (1.65, 4.10, 2.60), 0.28, mats))
    join_parts_into_mesh("S3_WallClocks", wall_clocks)

    # Gran mecanismo mural central de engranajes entrelazados (animables en Etapa 6)
    wall_gears = []
    gear_specs = [
        ("S3_WallGear_0", (0.0, 4.25, 2.15), 16, 0.62, 0.48, "Mat_AntiqueGold_Brass"),
        ("S3_WallGear_1", (0.86, 4.18, 2.58), 12, 0.42, 0.32, "Mat_Copper_Aged"),
        ("S3_WallGear_2", (-0.84, 4.18, 1.72), 12, 0.42, 0.32, "Mat_Copper_Aged"),
        ("S3_WallGear_3", (0.0, 4.10, 1.22), 10, 0.35, 0.26, "Mat_Silver_Steel"),
    ]
    for g_name, g_loc, teeth, orad, irad, m_key in gear_specs:
        g = add_gear(
            g_name, teeth=teeth, outer_r=orad, inner_r=irad, hole_r=orad * 0.24, thickness=0.08,
            location=g_loc, rotation=(math.radians(90), 0, 0), mat=mats[m_key]
        )
        wall_gears.append(g)

    # Bobinas generadoras al fondo conectadas con cables al Artefacto de Activación central
    gen_objs = []
    for sx in (-1.35, 1.35):
        ped = add_cylinder(f"S3_GenBase_{sx}", radius1=0.34, radius2=0.28, depth=0.45, segments=10, location=(sx, 2.55, 0.225), mat=mats["Mat_DeepNavy_Metal"])
        core = add_cylinder(f"S3_GenCore_{sx}", radius1=0.14, radius2=0.10, depth=0.85, segments=12, location=(sx, 2.55, 0.85), mat=mats["Mat_Copper_Aged"])
        for rz in (0.62, 0.85, 1.08):
            ring = add_torus(f"S3_GenRing_{sx}_{rz}", major_radius=0.19, minor_radius=0.022, major_seg=16, minor_seg=6, location=(sx, 2.55, rz), mat=mats["Mat_Turquoise_Glow"])
            gen_objs.append(ring)
        orb = add_uv_sphere(f"S3_GenOrb_{sx}", radius=0.12, u_segments=12, v_segments=10, location=(sx, 2.55, 1.34), mat=mats["Mat_Turquoise_Glow"])
        gen_objs.extend([ped, core, orb])
    join_parts_into_mesh("S3_ChronoGenerators", gen_objs)

    # ARTEFACTO DE ACTIVACIÓN CENTRAL con su único botón interactivo (Interactive_ActivationButton)
    artifact = build_activation_artifact("S3_ActivationArtifact", location=(0.0, -0.30, 0.0), mats=mats)

    # Cables trenzados por el suelo
    build_cable_run("S3_CableL", [(-1.35, 2.35, 0.12), (-0.95, 1.15, 0.04), (-0.32, -0.20, 0.10)], radius=0.032, mat_key="Mat_DeepNavy_Metal", mats=mats)
    build_cable_run("S3_CableR", [(1.35, 2.35, 0.12), (0.95, 1.15, 0.04), (0.32, -0.20, 0.10)], radius=0.032, mat_key="Mat_Copper_Aged", mats=mats)

    create_empty("Spawn_Protagonist", location=(-1.35, -1.15, 0.0), rotation=(0, 0, math.radians(-28)))
    create_empty("Spawn_Inventor", location=(1.15, 0.55, 0.0), rotation=(0, 0, math.radians(24)))
    return {
        "artifact": artifact,
        "wall_gears": wall_gears,
    }


# =========================================================================
# ESCENARIO 4 — REGRESO Y CELEBRACIÓN FINAL
# =========================================================================

def populate_scene4_return():
    mats = ensure_material_library()

    # Plataforma festiva con anillos dorados y turquesa luminosos
    plat_objs = [
        add_cylinder("S4_StageBase", radius1=5.25, radius2=5.45, depth=0.26, segments=32, location=(0, 0, -0.13), mat=mats["Mat_WarmWood_Dark"]),
        add_torus("S4_StageGoldRim", major_radius=5.22, minor_radius=0.06, major_seg=32, minor_seg=8, location=(0, 0, -0.01), mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("S4_CenterDais", radius1=2.65, radius2=2.75, depth=0.08, segments=28, location=(0, -0.25, 0.04), mat=mats["Mat_Fabric_Purple"]),
        add_torus("S4_DaisGlowRing", major_radius=2.72, minor_radius=0.032, major_seg=28, minor_seg=8, location=(0, -0.25, 0.05), mat=mats["Mat_Gold_Glow"]),
    ]
    join_parts_into_mesh("Scene4_CelebrationPlatform", plat_objs)

    # Fondo festivo cálido con ventanales dorados brillantes
    build_curved_backdrop_room(
        "Scene4", radius=4.85, wall_height=3.65, panels=5,
        wall_mat_key="Mat_NightBlue_Wall", wainscot_mat_key="Mat_WarmWood_Light",
        arch_glow_key="Mat_Gold_Glow", mats=mats
    )

    # Máquina del tiempo estabilizada al fondo-izquierda tras el regreso
    tm = build_time_machine("S4_TimeMachine", location=(-1.65, 1.55, 0.0), rotation=(0, 0, math.radians(-24)), mats=mats)

    # Mesa central de celebración con la TORTA, PLATO Y VELAS ENCENDIDAS
    table_objs = [
        add_cylinder("S4_TableBase", radius1=0.45, radius2=0.38, depth=0.08, segments=20, location=(0, 0, 0.04), mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("S4_TableLeg", radius1=0.12, radius2=0.10, depth=0.66, segments=16, location=(0, 0, 0.37), mat=mats["Mat_WarmWood_Dark"]),
        add_cylinder("S4_TableTop", radius1=0.76, radius2=0.72, depth=0.07, segments=24, location=(0, 0, 0.72), mat=mats["Mat_WarmWood_Light"]),
        add_torus("S4_TableClothTrim", major_radius=0.75, minor_radius=0.032, major_seg=24, minor_seg=8, location=(0, 0, 0.71), mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    join_parts_into_mesh("S4_CakeTable", table_objs, location=(0.20, -0.55, 0.08))
    cake_set = build_birthday_cake_set("S4_BirthdayCake", location=(0.20, -0.55, 0.83), scale=(1.15, 1.15, 1.15), mats=mats)

    # Decoración festiva abundante: guirnaldas, globos, regalos y confeti 3D
    build_bunting_garland("S4_GarlandMain", p_start=(-3.8, 1.9, 3.25), p_end=(3.8, 1.9, 3.25), sag=0.48, flags=11, mats=mats)
    build_bunting_garland("S4_GarlandLeft", p_start=(-4.1, -0.4, 3.05), p_end=(-0.2, 3.6, 3.35), sag=0.35, flags=8, mats=mats)
    build_bunting_garland("S4_GarlandRight", p_start=(0.2, 3.6, 3.35), p_end=(4.1, -0.4, 3.05), sag=0.35, flags=8, mats=mats)

    build_balloon_bunch("S4_BalloonsL", location=(-3.35, -0.35, 0.0), mats=mats)
    build_balloon_bunch("S4_BalloonsR", location=(3.15, 0.15, 0.0), mats=mats)
    build_balloon_bunch("S4_BalloonsBack", location=(2.25, 2.35, 0.0), mats=mats)

    build_gift_box("S4_GiftA", size=(0.40, 0.40, 0.34), location=(2.25, -0.55, 0.0), rotation=(0, 0, -0.4), box_mat_key="Mat_RetroOrange_Paint", ribbon_mat_key="Mat_AntiqueGold_Brass", mats=mats)
    build_gift_box("S4_GiftB", size=(0.32, 0.34, 0.28), location=(2.72, -0.25, 0.0), rotation=(0, 0, 0.3), box_mat_key="Mat_Turquoise_Glow", ribbon_mat_key="Mat_Fabric_Purple", mats=mats)
    build_gift_box("S4_GiftC", size=(0.28, 0.28, 0.24), location=(2.48, -0.35, 0.34), rotation=(0, 0, 0.15), box_mat_key="Mat_Fabric_Purple", ribbon_mat_key="Mat_Gold_Glow", mats=mats)

    confetti = build_confetti_cloud("S4_ConfettiCloud", center=(0.15, -0.25, 2.05), radius=2.55, height_span=1.85, count=54, mats=mats)

    create_empty("Spawn_Protagonist", location=(-0.85, -0.85, 0.08), rotation=(0, 0, math.radians(-22)))
    create_empty("Spawn_Guardian", location=(1.45, 1.35, 0.08), rotation=(0, 0, math.radians(24)))
    return {
        "time_machine": tm,
        "cake_set": cake_set,
        "confetti": confetti,
    }


# =========================================================================
# CONSTRUCCIÓN Y EXPORTACIÓN DE LOS 4 ESCENARIOS (ETAPA 5)
# =========================================================================

SCENES_BUILDERS = [
    ("scene1_birthday", populate_scene1_birthday, "#0D152B", "#FFB469", "#1FE0C8", "#7A3EF0", (0.0, -5.8, 2.65), (0.0, 0.6, 1.15)),
    ("scene2_dimension", populate_scene2_dimension, "#120B29", "#A86BFF", "#1FE0C8", "#FF8C42", (0.3, -5.9, 2.75), (-0.1, 0.8, 1.05)),
    ("scene3_workshop", populate_scene3_workshop, "#10182E", "#FFB963", "#1FE0C8", "#C96A3B", (0.0, -5.8, 2.75), (0.0, 0.7, 1.20)),
    ("scene4_return", populate_scene4_return, "#121A36", "#FFD075", "#1FE0C8", "#B85CFF", (0.2, -5.9, 2.75), (0.0, 0.5, 1.15)),
]


def build_all_stage5_scenes():
    for slug, builder_fn, bg_h, key_h, rim_h, fill_h, cam_loc, cam_tgt in SCENES_BUILDERS:
        clear_scene(keep_materials=False)
        builder_fn()
        glb_path = export_glb(f"{slug}.glb", export_animations=False)
        setup_cinematic_lighting(bg_hex=bg_h, key_hex=key_h, rim_hex=rim_h, fill_hex=fill_h, energy_scale=1.35)
        render_path = render_preview(
            f"stage5_{slug}.png",
            cam_location=cam_loc,
            cam_target=cam_tgt,
            resolution=(1152, 720),
            lens=34,
        )
        blend_path = save_blend(f"{slug}.blend")
        tris = sum(
            sum(len(p.vertices) - 2 for p in o.data.polygons)
            for o in bpy.data.objects if o.type == 'MESH'
        )
        print(f"STAGE5_SCENE_OK | {slug} | tris={tris} | blend={blend_path} | glb={glb_path} | render={render_path}")


if __name__ == "__main__":
    build_all_stage5_scenes()
