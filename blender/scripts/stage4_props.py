"""
stage4_props.py — ETAPA 4: Biblioteca Completa y Reutilizable de Objetos 3D
Modelado individual detallado sin primitivas crudas:
1. Máquina del tiempo (estructura, consola frontal, relojes, indicadores, botones,
   palancas, luces, bobinas Tesla y portal central en sub-nodos animables).
2. Objetos interactivos (pieza temporal, artefacto de activación con botón pulsable,
   engranajes, cristales, pequeños mecanismos de relojería).
3. Taller del inventor (mesa con tornillo de banco y cajones, estantes, herramientas,
   relojes de pared y despertador, frascos luminosos, libros, lámparas, cables).
4. Escena final (torta de 2 pisos, plato pedestal, velas con llama, confeti 3D,
   guirnaldas de banderines, globos y cajas de regalo).
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Euler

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
    link_obj,
    setup_cinematic_lighting,
    render_preview,
    save_blend,
    export_glb,
)
from stage1_materials import ensure_material_library


def create_empty(name, location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent=None):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = 0.25
    link_obj(emp)
    emp.location = location
    emp.rotation_euler = rotation
    emp.scale = scale
    if parent is not None:
        emp.parent = parent
    return emp


def join_parts_into_mesh(name, objs, location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent=None):
    """Combina objetos multimaterial estáticos en una sola malla limpia y optimizada."""
    bpy.context.view_layer.update()
    combined_bm = bmesh.new()
    mat_list = []
    mat_map = {}

    for obj in objs:
        if obj is None or obj.type != 'MESH':
            continue
        for m in obj.data.materials:
            if m and m.name not in mat_map:
                mat_map[m.name] = len(mat_list)
                mat_list.append(m)

        tbm = bmesh.new()
        tbm.from_mesh(obj.data)
        tbm.transform(obj.matrix_world)
        vmap = {v.index: combined_bm.verts.new(v.co) for v in tbm.verts}
        for f in tbm.faces:
            try:
                nf = combined_bm.faces.new([vmap[v.index] for v in f.verts])
                nf.smooth = f.smooth
                if len(obj.data.materials) > f.material_index and obj.data.materials[f.material_index]:
                    nf.material_index = mat_map[obj.data.materials[f.material_index].name]
            except ValueError:
                pass
        tbm.free()
        bpy.data.objects.remove(obj, do_unlink=True)

    bmesh.ops.recalc_face_normals(combined_bm, faces=combined_bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    combined_bm.to_mesh(mesh)
    combined_bm.free()
    for m in mat_list:
        mesh.materials.append(m)
    mesh.update()

    out = bpy.data.objects.new(name, mesh)
    link_obj(out)
    out.location = location
    out.rotation_euler = rotation
    out.scale = scale
    if parent is not None:
        out.parent = parent
    return out


# =========================================================================
# 1. MÁQUINA DEL TIEMPO (con sub-objetos listos para animar en Etapa 6)
# =========================================================================

def build_analog_clock_parts(prefix, center, radius, mats, normal_rot=(math.radians(90), 0, 0)):
    """Construye las piezas de un reloj analógico de latón con esfera, agujas y cristal."""
    cx, cy, cz = center
    rim = add_cylinder(
        f"{prefix}_Rim", radius1=radius, radius2=radius * 0.95, depth=0.05, segments=20,
        location=(cx, cy, cz), rotation=normal_rot, mat=mats["Mat_AntiqueGold_Brass"]
    )
    face = add_cylinder(
        f"{prefix}_Face", radius1=radius * 0.84, radius2=radius * 0.84, depth=0.054, segments=20,
        location=(cx, cy - 0.004, cz), rotation=normal_rot, mat=mats["Mat_Cream_Frosting"]
    )
    pin = add_uv_sphere(
        f"{prefix}_Pin", radius=radius * 0.11, u_segments=8, v_segments=8,
        location=(cx, cy - 0.035, cz), mat=mats["Mat_Copper_Aged"]
    )
    hand_h = add_rounded_box(
        f"{prefix}_HandH", size=(radius * 0.10, 0.015, radius * 0.50),
        location=(cx + radius * 0.12, cy - 0.034, cz + radius * 0.14),
        rotation=(0, math.radians(38), 0), bevel_width=0.003, mat=mats["Mat_NightBlue_Wall"]
    )
    hand_m = add_rounded_box(
        f"{prefix}_HandM", size=(radius * 0.07, 0.015, radius * 0.68),
        location=(cx - radius * 0.16, cy - 0.036, cz + radius * 0.18),
        rotation=(0, math.radians(-45), 0), bevel_width=0.002, mat=mats["Mat_RetroOrange_Paint"]
    )
    return [rim, face, pin, hand_h, hand_m]


def build_time_machine(name="TimeMachine", location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), mats=None):
    """
    Construye la Máquina del Tiempo completa (~2.55 m alto x 2.0 m ancho).
    Retorna un diccionario con root y sub-objetos animables:
    - root: Empty raíz (para aparición/escala/vibración)
    - chassis: estructura principal + panel + relojes + botones + palancas
    - coils: bobinas y mecanismos laterales luminosos
    - lights: faros y balizas superiores
    - portal_ring: anillo mecánico exterior del portal
    - portal_core: vórtice luminoso central (para apertura/escala/rotación)
    - levers: palancas animables
    """
    if mats is None:
        mats = ensure_material_library()

    root = create_empty(f"{name}_Root", location=location, rotation=rotation, scale=scale)
    chassis_objs = []

    # A. ESTRUCTURA PRINCIPAL (plataforma octogonal escalonada + columnas + arco superior)
    base_low = add_cylinder(
        "TM_BaseOct", radius1=1.22, radius2=1.14, depth=0.18, segments=8,
        location=(0, 0, 0.09), mat=mats["Mat_WarmWood_Dark"]
    )
    base_trim = add_cylinder(
        "TM_BaseBrass", radius1=1.16, radius2=1.08, depth=0.06, segments=8,
        location=(0, 0, 0.20), mat=mats["Mat_AntiqueGold_Brass"]
    )
    base_plate = add_cylinder(
        "TM_DeckSteel", radius1=0.98, radius2=0.95, depth=0.06, segments=16,
        location=(0, 0, 0.25), mat=mats["Mat_DeepNavy_Metal"]
    )
    step_front = add_rounded_box(
        "TM_FrontStep", size=(0.82, 0.34, 0.12), location=(0, -1.16, 0.06),
        bevel_width=0.02, mat=mats["Mat_WarmWood_Light"]
    )
    chassis_objs.extend([base_low, base_trim, base_plate, step_front])

    # Columnas laterales del pórtico
    for side, sx in (("L", 1.0), ("R", -1.0)):
        pillar = add_rounded_box(
            f"TM_Pillar_{side}", size=(0.24, 0.30, 1.62),
            location=(sx * 0.84, 0.06, 1.06), bevel_width=0.03,
            mat=mats["Mat_WarmWood_Dark"]
        )
        p_plate = add_rounded_box(
            f"TM_PillarSteel_{side}", size=(0.27, 0.22, 1.44),
            location=(sx * 0.84, 0.06, 1.06), bevel_width=0.02,
            mat=mats["Mat_DeepNavy_Metal"]
        )
        for bz in (0.45, 0.95, 1.45, 1.80):
            band = add_rounded_box(
                f"TM_Band_{side}_{bz}", size=(0.30, 0.33, 0.07),
                location=(sx * 0.84, 0.06, bz), bevel_width=0.012,
                mat=mats["Mat_AntiqueGold_Brass"]
            )
            chassis_objs.append(band)
        pipe = add_tube_curve(
            f"TM_CopperPipe_{side}",
            [(sx * 0.98, 0.18, 0.30), (sx * 1.08, 0.18, 1.05), (sx * 0.92, 0.16, 1.85)],
            radius=0.038, bevel_res=4, mat=mats["Mat_Copper_Aged"]
        )
        chassis_objs.extend([pillar, p_plate, pipe])

    # Cabezal/arco superior retrofuturista
    header = add_rounded_box(
        "TM_HeaderBeam", size=(2.05, 0.36, 0.28), location=(0, 0.06, 1.98),
        bevel_width=0.04, mat=mats["Mat_DeepNavy_Metal"]
    )
    header_crest = add_rounded_box(
        "TM_HeaderCrest", size=(1.35, 0.40, 0.20), location=(0, 0.06, 2.20),
        bevel_width=0.035, mat=mats["Mat_WarmWood_Dark"]
    )
    header_brass = add_rounded_box(
        "TM_HeaderTrim", size=(2.12, 0.40, 0.06), location=(0, 0.06, 1.85),
        bevel_width=0.015, mat=mats["Mat_AntiqueGold_Brass"]
    )
    chassis_objs.extend([header, header_crest, header_brass])

    # B. RELOJES ANALÓGICOS (reloj maestro superior + 2 relojes auxiliares)
    chassis_objs.extend(build_analog_clock_parts("TM_MainClock", (0, -0.15, 2.22), 0.22, mats))
    chassis_objs.extend(build_analog_clock_parts("TM_SubClockL", (0.84, -0.11, 1.62), 0.12, mats))
    chassis_objs.extend(build_analog_clock_parts("TM_SubClockR", (-0.84, -0.11, 1.62), 0.12, mats))

    # C. PANEL FRONTAL / CONSOLA DE CONTROL (ubicada al frente-derecha sin bloquear el portal)
    console_ped = add_cylinder(
        "TM_ConsoleStand", radius1=0.14, radius2=0.10, depth=0.68, segments=12,
        location=(-0.74, -0.66, 0.56), mat=mats["Mat_DeepNavy_Metal"]
    )
    console_box = add_rounded_box(
        "TM_ConsoleDesk", size=(0.62, 0.42, 0.20),
        location=(-0.74, -0.68, 0.94),
        rotation=(math.radians(26), 0, math.radians(-16)),
        bevel_width=0.025, mat=mats["Mat_WarmWood_Light"]
    )
    console_plate = add_rounded_box(
        "TM_ConsolePlate", size=(0.54, 0.34, 0.04),
        location=(-0.74, -0.69, 1.03),
        rotation=(math.radians(26), 0, math.radians(-16)),
        bevel_width=0.01, mat=mats["Mat_DeepNavy_Metal"]
    )
    chassis_objs.extend([console_ped, console_box, console_plate])

    # D. BOTONES E INDICADORES EN EL PANEL FRONTAL Y COLUMNAS
    btn_mats = [
        mats["Mat_RetroOrange_Paint"],
        mats["Mat_Turquoise_Glow"],
        mats["Mat_AntiqueGold_Brass"],
        mats["Mat_Orange_Glow"],
    ]
    for b_idx in range(4):
        bx = -0.90 + b_idx * 0.105
        btn = add_cylinder(
            f"TM_Button_{b_idx}", radius1=0.032, radius2=0.028, depth=0.045, segments=12,
            location=(bx, -0.76 + b_idx * 0.025, 1.05),
            rotation=(math.radians(26), 0, 0),
            mat=btn_mats[b_idx]
        )
        chassis_objs.append(btn)

    # Barras indicadoras luminosas en ambos pilares
    for side, sx in (("L", 1.0), ("R", -1.0)):
        ind_frame = add_rounded_box(
            f"TM_IndFrame_{side}", size=(0.09, 0.04, 0.42),
            location=(sx * 0.84, -0.10, 1.18), bevel_width=0.008,
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        ind_bar = add_rounded_box(
            f"TM_IndGlow_{side}", size=(0.052, 0.048, 0.36),
            location=(sx * 0.84, -0.105, 1.18), bevel_width=0.006,
            mat=mats["Mat_Turquoise_Glow"]
        )
        chassis_objs.extend([ind_frame, ind_bar])

    # E. PALANCAS MECÁNICAS (sub-objeto independiente animable)
    lever_objs = []
    for l_idx, lx in enumerate((-0.54, -0.44)):
        slot = add_rounded_box(
            f"TM_LeverSlot_{l_idx}", size=(0.04, 0.14, 0.04),
            location=(lx, -0.60, 1.03), rotation=(math.radians(26), 0, 0),
            bevel_width=0.006, mat=mats["Mat_AntiqueGold_Brass"]
        )
        chassis_objs.append(slot)
        rod = add_cylinder(
            f"TM_LeverRod_{l_idx}", radius1=0.013, radius2=0.013, depth=0.22, segments=10,
            location=(lx, -0.63, 1.14), rotation=(math.radians(32 - l_idx * 18), 0, 0),
            mat=mats["Mat_Silver_Steel"]
        )
        knob = add_uv_sphere(
            f"TM_LeverKnob_{l_idx}", radius=0.034, u_segments=12, v_segments=10,
            location=(lx, -0.69 + l_idx * 0.04, 1.24),
            mat=mats["Mat_RetroOrange_Paint"] if l_idx == 0 else mats["Mat_AntiqueGold_Brass"]
        )
        lever_objs.extend([rod, knob])

    # F. LUCES / FAROS SUPERIORES (sub-objeto independiente para encendido luminoso)
    light_objs = []
    for lx in (-0.72, 0.0, 0.72):
        zz = 2.38 if lx != 0 else 2.50
        housing = add_cylinder(
            f"TM_LampHousing_{lx}", radius1=0.09, radius2=0.06, depth=0.14, segments=14,
            location=(lx, -0.06, zz), rotation=(math.radians(75), 0, 0),
            mat=mats["Mat_Copper_Aged"]
        )
        chassis_objs.append(housing)
        bulb = add_uv_sphere(
            f"TM_LampBulb_{lx}", radius=0.072, u_segments=12, v_segments=10,
            location=(lx, -0.12, zz - 0.01),
            mat=mats["Mat_Gold_Glow"] if lx != 0 else mats["Mat_Orange_Glow"]
        )
        light_objs.append(bulb)

    # G. BOBINAS TESLA Y MECANISMOS LATERALES (sub-objeto animable)
    coil_objs = []
    for side, sx in (("L", 1.0), ("R", -1.0)):
        c_core = add_cylinder(
            f"TM_CoilCore_{side}", radius1=0.11, radius2=0.08, depth=0.68, segments=14,
            location=(sx * 1.14, 0.06, 1.48), rotation=(0, sx * math.radians(16), 0),
            mat=mats["Mat_Copper_Aged"]
        )
        for r_i, rz in enumerate((1.25, 1.42, 1.59, 1.74)):
            c_ring = add_torus(
                f"TM_CoilRing_{side}_{r_i}", major_radius=0.15 - r_i * 0.012, minor_radius=0.020,
                major_seg=18, minor_seg=8,
                location=(sx * (1.10 + r_i * 0.025), 0.06, rz),
                rotation=(0, sx * math.radians(16), 0),
                mat=mats["Mat_Turquoise_Glow"]
            )
            coil_objs.append(c_ring)
        top_orb = add_uv_sphere(
            f"TM_CoilTop_{side}", radius=0.09, u_segments=14, v_segments=10,
            location=(sx * 1.24, 0.06, 1.86), mat=mats["Mat_Turquoise_Glow"]
        )
        side_gear = add_gear(
            f"TM_SideGear_{side}", teeth=12, outer_r=0.24, inner_r=0.18, hole_r=0.06, thickness=0.05,
            location=(sx * 1.02, 0.06, 0.76), rotation=(0, math.radians(90), 0),
            mat=mats["Mat_AntiqueGold_Brass"]
        )
        chassis_objs.append(c_core)
        coil_objs.extend([top_orb, side_gear])

    # H. PORTAL CENTRAL (aro mecánico exterior + núcleo/vórtice dimensional animable)
    portal_ring_objs = []
    outer_ring = add_torus(
        "TM_PortalOuterRing", major_radius=0.66, minor_radius=0.075, major_seg=28, minor_seg=12,
        location=(0, 0.08, 1.12), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_AntiqueGold_Brass"]
    )
    portal_ring_objs.append(outer_ring)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0
        node = add_rounded_box(
            f"TM_PortalClamp_{k}", size=(0.09, 0.18, 0.11),
            location=(0.66 * math.cos(ang), 0.08, 1.12 + 0.66 * math.sin(ang)),
            rotation=(0, -ang, 0), bevel_width=0.015, mat=mats["Mat_Copper_Aged"]
        )
        portal_ring_objs.append(node)

    portal_core_objs = []
    vortex_disc = add_cylinder(
        "TM_PortalDisc", radius1=0.59, radius2=0.59, depth=0.035, segments=28,
        location=(0, 0.08, 1.12), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_Violet_Portal"]
    )
    vortex_swirl = add_torus(
        "TM_PortalSwirlA", major_radius=0.40, minor_radius=0.028, major_seg=24, minor_seg=8,
        location=(0, 0.06, 1.12), rotation=(math.radians(90), 0, 0),
        mat=mats["Mat_Turquoise_Glow"]
    )
    vortex_center = add_uv_sphere(
        "TM_PortalEye", radius=0.17, u_segments=16, v_segments=12,
        scale=(1.0, 0.25, 1.0), location=(0, 0.06, 1.12),
        mat=mats["Mat_Turquoise_Glow"]
    )
    portal_core_objs.extend([vortex_disc, vortex_swirl, vortex_center])

    # Unir cada subsistema conservando pivotes exactos para animación limpia
    chassis_mesh = join_parts_into_mesh(f"{name}_Chassis", chassis_objs, parent=root)

    # Para sub-objetos que rotan alrededor de su propio centro, centramos pivote
    portal_center = Vector((0, 0.08, 1.12))
    for o in portal_ring_objs:
        o.location -= portal_center
    p_ring_mesh = join_parts_into_mesh(
        f"{name}_PortalRing", portal_ring_objs, location=tuple(portal_center), parent=root
    )

    for o in portal_core_objs:
        o.location -= portal_center
    p_core_mesh = join_parts_into_mesh(
        f"{name}_PortalCore", portal_core_objs, location=tuple(portal_center), parent=root
    )

    coils_mesh = join_parts_into_mesh(f"{name}_Coils", coil_objs, parent=root)
    lights_mesh = join_parts_into_mesh(f"{name}_Lights", light_objs, parent=root)

    lever_pivot = Vector((-0.49, -0.60, 1.03))
    for o in lever_objs:
        o.location -= lever_pivot
    levers_mesh = join_parts_into_mesh(
        f"{name}_Levers", lever_objs, location=tuple(lever_pivot), parent=root
    )

    return {
        "root": root,
        "chassis": chassis_mesh,
        "portal_ring": p_ring_mesh,
        "portal_core": p_core_mesh,
        "coils": coils_mesh,
        "lights": lights_mesh,
        "levers": levers_mesh,
    }


# =========================================================================
# 2. OBJETOS INTERACTIVOS
# =========================================================================

def build_temporal_piece(name="Interactive_TemporalPiece", location=(0, 0, 0), scale=(1, 1, 1), mats=None):
    """Pieza temporal recogible en Escena 2: núcleo crono-cristal dentro de giroscopio de latón."""
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_crystal("TP_CoreCrystal", radius=0.11, height=0.34, sides=6, location=(0, 0, -0.17), mat=mats["Mat_Turquoise_Glow"]),
        add_torus("TP_GyroRingA", major_radius=0.22, minor_radius=0.020, major_seg=24, minor_seg=8, rotation=(math.radians(65), 0, 0), mat=mats["Mat_AntiqueGold_Brass"]),
        add_torus("TP_GyroRingB", major_radius=0.26, minor_radius=0.018, major_seg=24, minor_seg=8, rotation=(math.radians(25), math.radians(55), 0), mat=mats["Mat_Copper_Aged"]),
        add_uv_sphere("TP_TopNode", radius=0.032, u_segments=10, v_segments=8, location=(0, 0, 0.25), mat=mats["Mat_Gold_Glow"]),
        add_uv_sphere("TP_BotNode", radius=0.032, u_segments=10, v_segments=8, location=(0, 0, -0.25), mat=mats["Mat_Gold_Glow"]),
    ]
    return join_parts_into_mesh(name, objs, location=location, scale=scale)


def build_activation_artifact(name="ActivationArtifact", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    """
    Artefacto de activación de Escena 3: pedestal mecánico + gran botón interactivo separado
    (Interactive_ActivationButton) para hundirse y brillar al hacer clic o toque.
    """
    if mats is None:
        mats = ensure_material_library()
    root = create_empty(f"{name}_Root", location=location, rotation=rotation)
    base_objs = [
        add_cylinder("AA_Foot", radius1=0.46, radius2=0.40, depth=0.14, segments=8, location=(0, 0, 0.07), mat=mats["Mat_WarmWood_Dark"]),
        add_cylinder("AA_Col", radius1=0.26, radius2=0.30, depth=0.68, segments=8, location=(0, 0, 0.46), mat=mats["Mat_DeepNavy_Metal"]),
        add_cylinder("AA_ColBand1", radius1=0.31, radius2=0.31, depth=0.05, segments=8, location=(0, 0, 0.28), mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("AA_ColBand2", radius1=0.31, radius2=0.31, depth=0.05, segments=8, location=(0, 0, 0.64), mat=mats["Mat_AntiqueGold_Brass"]),
        add_rounded_box("AA_TopConsole", size=(0.56, 0.52, 0.14), location=(0, 0, 0.85), bevel_width=0.025, mat=mats["Mat_WarmWood_Light"]),
        add_cylinder("AA_ButtonCollar", radius1=0.21, radius2=0.18, depth=0.07, segments=20, location=(0, 0, 0.94), mat=mats["Mat_AntiqueGold_Brass"]),
        add_gear("AA_SideGearL", teeth=10, outer_r=0.16, inner_r=0.12, hole_r=0.04, thickness=0.04, location=(0.30, 0, 0.50), rotation=(0, math.radians(90), 0), mat=mats["Mat_Copper_Aged"]),
        add_gear("AA_SideGearR", teeth=10, outer_r=0.16, inner_r=0.12, hole_r=0.04, thickness=0.04, location=(-0.30, 0, 0.50), rotation=(0, math.radians(90), 0), mat=mats["Mat_Copper_Aged"]),
    ]
    base_objs.extend(build_analog_clock_parts("AA_Gauge", (0, -0.29, 0.52), 0.13, mats))
    pedestal_mesh = join_parts_into_mesh(f"{name}_Pedestal", base_objs, parent=root)

    # Gran botón único interactivo centrado en z = 1.00
    btn_pivot = Vector((0, 0, 1.00))
    b_cap = add_cylinder(
        "AA_BtnCap", radius1=0.155, radius2=0.140, depth=0.09, segments=20,
        location=(0, 0, 0.0), mat=mats["Mat_RetroOrange_Paint"]
    )
    b_ring = add_torus(
        "AA_BtnGlowRing", major_radius=0.148, minor_radius=0.014, major_seg=20, minor_seg=8,
        location=(0, 0, 0.035), mat=mats["Mat_Gold_Glow"]
    )
    button_mesh = join_parts_into_mesh(
        "Interactive_ActivationButton", [b_cap, b_ring], location=tuple(btn_pivot), parent=root
    )
    return {"root": root, "pedestal": pedestal_mesh, "button": button_mesh}


def build_crystal_cluster(name="CrystalCluster", location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1),
                          glow_mat_key="Mat_Turquoise_Glow", mats=None):
    if mats is None:
        mats = ensure_material_library()
    rock = add_ico_sphere("CC_BaseRock", radius=0.26, subdivisions=1, scale=(1.2, 1.1, 0.55), location=(0, 0, 0.08), mat=mats["Mat_Stone_Dimension"])
    c1 = add_crystal("CC_Main", radius=0.12, height=0.58, sides=6, location=(0, 0, 0.10), rotation=(math.radians(6), 0, 0), mat=mats[glow_mat_key])
    c2 = add_crystal("CC_SubA", radius=0.085, height=0.40, sides=6, location=(0.12, -0.05, 0.08), rotation=(math.radians(-14), math.radians(24), 0), mat=mats[glow_mat_key])
    c3 = add_crystal("CC_SubB", radius=0.075, height=0.34, sides=5, location=(-0.11, 0.07, 0.08), rotation=(math.radians(18), math.radians(-28), 0), mat=mats[glow_mat_key])
    return join_parts_into_mesh(name, [rock, c1, c2, c3], location=location, rotation=rotation, scale=scale)


def build_small_mechanism(name="ClockworkMechanism", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    """Pequeño mecanismo de escape/relojería con placa, ejes, dos engranajes y bobina."""
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_rounded_box("CM_Plate", size=(0.32, 0.22, 0.03), location=(0, 0, 0.015), bevel_width=0.008, mat=mats["Mat_WarmWood_Dark"]),
        add_gear("CM_GearA", teeth=12, outer_r=0.10, inner_r=0.075, hole_r=0.02, thickness=0.024, location=(-0.06, 0, 0.05), mat=mats["Mat_AntiqueGold_Brass"]),
        add_gear("CM_GearB", teeth=8, outer_r=0.068, inner_r=0.050, hole_r=0.016, thickness=0.024, location=(0.085, 0.02, 0.055), mat=mats["Mat_Copper_Aged"]),
        add_cylinder("CM_PinA", radius1=0.018, radius2=0.018, depth=0.10, segments=10, location=(-0.06, 0, 0.07), mat=mats["Mat_Silver_Steel"]),
        add_cylinder("CM_CrystalDome", radius1=0.055, radius2=0.055, depth=0.11, segments=14, location=(0.085, -0.05, 0.085), mat=mats["Mat_Turquoise_Glow"]),
    ]
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


# =========================================================================
# 3. TALLER DEL INVENTOR (mesa, estantes, herramientas, relojes, frascos, libros, lámparas, cables)
# =========================================================================

def build_workbench(name="Workbench", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_rounded_box("WB_Top", size=(1.95, 0.86, 0.08), location=(0, 0, 0.84), bevel_width=0.018, mat=mats["Mat_WarmWood_Light"]),
        add_rounded_box("WB_BackRail", size=(1.95, 0.06, 0.14), location=(0, 0.40, 0.92), bevel_width=0.01, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("WB_ShelfLow", size=(1.70, 0.64, 0.045), location=(0, 0, 0.22), bevel_width=0.01, mat=mats["Mat_WarmWood_Dark"]),
    ]
    for sx in (-0.84, 0.84):
        for sy in (-0.34, 0.34):
            leg = add_rounded_box(f"WB_Leg_{sx}_{sy}", size=(0.10, 0.10, 0.80), location=(sx, sy, 0.40), bevel_width=0.012, mat=mats["Mat_WarmWood_Dark"])
            objs.append(leg)
    for dx in (-0.48, 0.48):
        drw = add_rounded_box(f"WB_Drawer_{dx}", size=(0.68, 0.72, 0.14), location=(dx, -0.02, 0.72), bevel_width=0.012, mat=mats["Mat_WarmWood_Dark"])
        hnd = add_torus(f"WB_Handle_{dx}", major_radius=0.045, minor_radius=0.010, major_seg=12, minor_seg=6, location=(dx, -0.39, 0.72), mat=mats["Mat_AntiqueGold_Brass"])
        objs.extend([drw, hnd])
    # Tornillo de banco lateral
    vise_body = add_rounded_box("WB_Vise", size=(0.16, 0.22, 0.14), location=(0.98, -0.22, 0.85), bevel_width=0.015, mat=mats["Mat_DeepNavy_Metal"])
    vise_bar = add_cylinder("WB_ViseHandle", radius1=0.012, radius2=0.012, depth=0.24, segments=10, location=(1.08, -0.22, 0.85), rotation=(math.radians(90), 0, 0), mat=mats["Mat_Silver_Steel"])
    objs.extend([vise_body, vise_bar])
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_bookshelf(name="WorkshopShelf", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_rounded_box("SH_SideL", size=(0.08, 0.42, 2.15), location=(-0.68, 0, 1.075), bevel_width=0.012, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("SH_SideR", size=(0.08, 0.42, 2.15), location=(0.68, 0, 1.075), bevel_width=0.012, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("SH_Back", size=(1.36, 0.04, 2.10), location=(0, 0.19, 1.06), bevel_width=0.008, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("SH_Crown", size=(1.48, 0.48, 0.10), location=(0, 0, 2.18), bevel_width=0.018, mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    for sz in (0.14, 0.66, 1.18, 1.70):
        plank = add_rounded_box(f"SH_Plank_{sz}", size=(1.32, 0.40, 0.05), location=(0, 0, sz), bevel_width=0.008, mat=mats["Mat_WarmWood_Light"])
        objs.append(plank)
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_tools_set(name="WorkshopTools", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    """Juego de herramientas modeladas: llave inglesa, destornillador y martillo de latón."""
    if mats is None:
        mats = ensure_material_library()
    objs = [
        # Llave inglesa
        add_rounded_box("TL_WrenchBar", size=(0.038, 0.26, 0.016), location=(-0.14, 0, 0.012), bevel_width=0.004, mat=mats["Mat_Silver_Steel"]),
        add_torus("TL_WrenchJawA", major_radius=0.034, minor_radius=0.012, major_seg=12, minor_seg=6, location=(-0.14, -0.14, 0.012), mat=mats["Mat_Silver_Steel"]),
        add_torus("TL_WrenchJawB", major_radius=0.028, minor_radius=0.010, major_seg=12, minor_seg=6, location=(-0.14, 0.14, 0.012), mat=mats["Mat_Silver_Steel"]),
        # Destornillador
        add_lathe_object("TL_ScrewHandle", [(0.018, 0.0), (0.026, 0.04), (0.024, 0.11), (0.014, 0.13)], segments=12, location=(0.0, 0.08, 0.024), rotation=(math.radians(90), 0, 0), mat=mats["Mat_RetroOrange_Paint"]),
        add_cylinder("TL_ScrewShaft", radius1=0.006, radius2=0.005, depth=0.16, segments=8, location=(0.0, -0.12, 0.024), rotation=(math.radians(90), 0, 0), mat=mats["Mat_Silver_Steel"]),
        # Martillo de relojero
        add_cylinder("TL_HammerStick", radius1=0.014, radius2=0.011, depth=0.28, segments=10, location=(0.15, 0.02, 0.018), rotation=(math.radians(90), 0, math.radians(12)), mat=mats["Mat_WarmWood_Light"]),
        add_cylinder("TL_HammerHead", radius1=0.026, radius2=0.024, depth=0.11, segments=12, location=(0.13, -0.11, 0.028), rotation=(0, math.radians(90), math.radians(12)), mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_tall_clock(name="GrandfatherClock", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    """Reloj alto de taller con caja de madera, esfera, agujas y ventana con péndulo de latón."""
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_rounded_box("GC_Base", size=(0.62, 0.40, 0.34), location=(0, 0, 0.17), bevel_width=0.02, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("GC_Trunk", size=(0.48, 0.32, 1.10), location=(0, 0, 0.88), bevel_width=0.02, mat=mats["Mat_WarmWood_Dark"]),
        add_rounded_box("GC_Window", size=(0.30, 0.04, 0.78), location=(0, -0.15, 0.88), bevel_width=0.008, mat=mats["Mat_NightBlue_Wall"]),
        add_cylinder("GC_PendRod", radius1=0.009, radius2=0.009, depth=0.58, segments=8, location=(0, -0.175, 0.96), rotation=(0, math.radians(8), 0), mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("GC_PendBob", radius1=0.085, radius2=0.085, depth=0.03, segments=16, location=(0.04, -0.18, 0.68), rotation=(math.radians(90), 0, 0), mat=mats["Mat_AntiqueGold_Brass"]),
        add_rounded_box("GC_Head", size=(0.58, 0.38, 0.58), location=(0, 0, 1.70), bevel_width=0.025, mat=mats["Mat_WarmWood_Light"]),
        add_gear("GC_TopCrownGear", teeth=12, outer_r=0.16, inner_r=0.12, hole_r=0.04, thickness=0.04, location=(0, -0.05, 2.06), rotation=(math.radians(90), 0, 0), mat=mats["Mat_AntiqueGold_Brass"]),
    ]
    objs.extend(build_analog_clock_parts("GC_Dial", (0, -0.18, 1.70), 0.21, mats))
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_glowing_jar(name="GlowingJar", location=(0, 0, 0), glow_key="Mat_Turquoise_Glow", scale=(1, 1, 1), mats=None):
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_cylinder("JR_Glass", radius1=0.085, radius2=0.085, depth=0.22, segments=14, location=(0, 0, 0.11), bevel_ends=0.015, mat=mats["Mat_Glass_Tinted"]),
        add_cylinder("JR_Core", radius1=0.058, radius2=0.052, depth=0.15, segments=12, location=(0, 0, 0.095), mat=mats[glow_key]),
        add_cylinder("JR_Lid", radius1=0.068, radius2=0.062, depth=0.045, segments=12, location=(0, 0, 0.235), mat=mats["Mat_Copper_Aged"]),
    ]
    return join_parts_into_mesh(name, objs, location=location, scale=scale)


def build_book_stack(name="BookStack", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    if mats is None:
        mats = ensure_material_library()
    cover_mats = [mats["Mat_Fabric_Purple"], mats["Mat_RetroOrange_Paint"], mats["Mat_Fabric_Navy"], mats["Mat_WarmWood_Dark"]]
    objs = []
    z_curr = 0.0
    for i in range(4):
        h = 0.052
        w, d = 0.24 - i * 0.012, 0.31 - i * 0.01
        yaw = math.radians((i - 1.5) * 9.0)
        cover = add_rounded_box(f"BK_Cover_{i}", size=(w, d, h), location=(0, 0, z_curr + h * 0.5), rotation=(0, 0, yaw), bevel_width=0.006, mat=cover_mats[i])
        pages = add_rounded_box(f"BK_Pages_{i}", size=(w * 0.90, d * 0.92, h * 0.74), location=(0.01, 0, z_curr + h * 0.5), rotation=(0, 0, yaw), bevel_width=0.003, mat=mats["Mat_Cream_Frosting"])
        objs.extend([cover, pages])
        z_curr += h
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_workshop_lamp(name="WorkshopLamp", location=(0, 0, 0), rotation=(0, 0, 0), mats=None):
    if mats is None:
        mats = ensure_material_library()
    objs = [
        add_cylinder("WL_Base", radius1=0.11, radius2=0.09, depth=0.04, segments=16, location=(0, 0, 0.02), mat=mats["Mat_DeepNavy_Metal"]),
        add_tube_curve("WL_Arm", [(0, 0, 0.04), (0, 0.08, 0.28), (0, -0.08, 0.48)], radius=0.014, bevel_res=4, mat=mats["Mat_AntiqueGold_Brass"]),
        add_cylinder("WL_Shade", radius1=0.11, radius2=0.04, depth=0.13, segments=16, location=(0, -0.13, 0.45), rotation=(math.radians(42), 0, 0), mat=mats["Mat_Copper_Aged"]),
        add_uv_sphere("WL_Bulb", radius=0.045, u_segments=10, v_segments=8, location=(0, -0.14, 0.42), mat=mats["Mat_Gold_Glow"]),
    ]
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_cable_run(name, points, radius=0.028, mat_key="Mat_DeepNavy_Metal", mats=None):
    if mats is None:
        mats = ensure_material_library()
    tube = add_tube_curve(f"{name}_Wire", points, radius=radius, bevel_res=4, mat=mats[mat_key])
    c0 = add_cylinder(f"{name}_PlugA", radius1=radius * 1.45, radius2=radius * 1.45, depth=0.06, segments=10, location=points[0], mat=mats["Mat_AntiqueGold_Brass"])
    c1 = add_cylinder(f"{name}_PlugB", radius1=radius * 1.45, radius2=radius * 1.45, depth=0.06, segments=10, location=points[-1], mat=mats["Mat_AntiqueGold_Brass"])
    return join_parts_into_mesh(name, [tube, c0, c1])


# =========================================================================
# 4. ESCENA FINAL (Torta, plato, velas con llama, confeti y decoración festiva)
# =========================================================================

def build_birthday_cake_set(name="BirthdayCakeSet", location=(0, 0, 0), scale=(1, 1, 1), mats=None):
    """Construye el plato de pedestal dorado, la torta artesanal de 2 pisos y 5 velas encendidas."""
    if mats is None:
        mats = ensure_material_library()
    objs = []

    # Plato pedestal torneado en oro antiguo
    stand_profile = [
        (0.18, 0.0),
        (0.16, 0.025),
        (0.055, 0.05),
        (0.050, 0.13),
        (0.36, 0.155),
        (0.38, 0.175),
    ]
    objs.append(add_lathe_object("CK_Stand", stand_profile, segments=24, mat=mats["Mat_AntiqueGold_Brass"]))

    # Piso inferior y superior de la torta
    objs.append(add_cylinder("CK_Tier1_Sponge", radius1=0.29, radius2=0.29, depth=0.14, segments=24, location=(0, 0, 0.245), bevel_ends=0.015, mat=mats["Mat_Cream_Frosting"]))
    objs.append(add_torus("CK_Tier1_Icing", major_radius=0.285, minor_radius=0.024, major_seg=24, minor_seg=8, location=(0, 0, 0.185), mat=mats["Mat_RetroOrange_Paint"]))
    objs.append(add_cylinder("CK_Tier2_Sponge", radius1=0.195, radius2=0.195, depth=0.12, segments=22, location=(0, 0, 0.37), bevel_ends=0.015, mat=mats["Mat_Cream_Frosting"]))
    objs.append(add_torus("CK_Tier2_Icing", major_radius=0.19, minor_radius=0.020, major_seg=22, minor_seg=8, location=(0, 0, 0.318), mat=mats["Mat_Turquoise_Glow"]))

    # Perlas decorativas alrededor del piso inferior
    for p_i in range(10):
        ang = (2.0 * math.pi * p_i) / 10.0
        p_mat = mats["Mat_Turquoise_Glow"] if p_i % 2 == 0 else mats["Mat_Violet_Portal"]
        pearl = add_uv_sphere(
            f"CK_Pearl_{p_i}", radius=0.022, u_segments=8, v_segments=8,
            location=(0.25 * math.cos(ang), 0.25 * math.sin(ang), 0.32),
            mat=p_mat
        )
        objs.append(pearl)

    # 5 Velas festivas con llama cálida luminosa
    candle_positions = [(0, 0), (0.10, 0), (-0.10, 0), (0, 0.10), (0, -0.10)]
    candle_mats = [
        mats["Mat_RetroOrange_Paint"],
        mats["Mat_Turquoise_Glow"],
        mats["Mat_Violet_Portal"],
        mats["Mat_Amber_Warm"],
        mats["Mat_AntiqueGold_Brass"],
    ]
    flame_objs = []
    for c_i, (cx, cy) in enumerate(candle_positions):
        stick = add_cylinder(
            f"CK_Candle_{c_i}", radius1=0.015, radius2=0.014, depth=0.11, segments=10,
            location=(cx, cy, 0.485), mat=candle_mats[c_i]
        )
        wick = add_cylinder(
            f"CK_Wick_{c_i}", radius1=0.003, radius2=0.003, depth=0.018, segments=6,
            location=(cx, cy, 0.546), mat=mats["Mat_WarmWood_Dark"]
        )
        flame = add_lathe_object(
            f"CK_Flame_{c_i}",
            [(0.002, 0.552), (0.016, 0.566), (0.012, 0.585), (0.001, 0.606)],
            segments=10, location=(cx, cy, 0.0), mat=mats["Mat_Gold_Glow"]
        )
        objs.extend([stick, wick])
        flame_objs.append(flame)

    root = create_empty(f"{name}_Root", location=location, scale=scale)
    cake_mesh = join_parts_into_mesh(f"{name}_Body", objs, parent=root)
    flames_mesh = join_parts_into_mesh(f"{name}_Flames", flame_objs, parent=root)
    return {"root": root, "cake": cake_mesh, "flames": flames_mesh}


def build_gift_box(name="GiftBox", size=(0.34, 0.34, 0.30), location=(0, 0, 0), rotation=(0, 0, 0),
                   box_mat_key="Mat_Fabric_Purple", ribbon_mat_key="Mat_AntiqueGold_Brass", mats=None):
    if mats is None:
        mats = ensure_material_library()
    w, d, h = size
    objs = [
        add_rounded_box("GB_Body", size=(w, d, h * 0.85), location=(0, 0, h * 0.425), bevel_width=0.012, mat=mats[box_mat_key]),
        add_rounded_box("GB_Lid", size=(w * 1.06, d * 1.06, h * 0.22), location=(0, 0, h * 0.89), bevel_width=0.012, mat=mats[box_mat_key]),
        add_rounded_box("GB_RibX", size=(w * 1.08, d * 0.16, h * 1.02), location=(0, 0, h * 0.51), bevel_width=0.004, mat=mats[ribbon_mat_key]),
        add_rounded_box("GB_RibY", size=(w * 0.16, d * 1.08, h * 1.02), location=(0, 0, h * 0.51), bevel_width=0.004, mat=mats[ribbon_mat_key]),
        add_torus("GB_BowA", major_radius=w * 0.16, minor_radius=0.016, major_seg=14, minor_seg=6, location=(-w * 0.10, 0, h * 1.05), rotation=(math.radians(70), math.radians(-25), 0), mat=mats[ribbon_mat_key]),
        add_torus("GB_BowB", major_radius=w * 0.16, minor_radius=0.016, major_seg=14, minor_seg=6, location=(w * 0.10, 0, h * 1.05), rotation=(math.radians(70), math.radians(25), 0), mat=mats[ribbon_mat_key]),
    ]
    return join_parts_into_mesh(name, objs, location=location, rotation=rotation)


def build_balloon_bunch(name="BalloonBunch", location=(0, 0, 0), mats=None):
    if mats is None:
        mats = ensure_material_library()
    specs = [
        ((-0.14, 0.04, 1.45), "Mat_RetroOrange_Paint"),
        ((0.15, -0.05, 1.58), "Mat_Turquoise_Glow"),
        ((0.0, 0.10, 1.72), "Mat_Violet_Portal"),
    ]
    objs = [
        add_cylinder("BL_Weight", radius1=0.08, radius2=0.06, depth=0.06, segments=12, location=(0, 0, 0.03), mat=mats["Mat_AntiqueGold_Brass"])
    ]
    for idx, (pos, m_key) in enumerate(specs):
        bal = add_uv_sphere(f"BL_Orb_{idx}", radius=0.19, u_segments=14, v_segments=12, scale=(1.0, 1.0, 1.18), location=pos, mat=mats[m_key])
        knot = add_cylinder(f"BL_Knot_{idx}", radius1=0.025, radius2=0.01, depth=0.03, segments=8, location=(pos[0], pos[1], pos[2] - 0.22), mat=mats[m_key])
        cord = add_tube_curve(f"BL_String_{idx}", [(0, 0, 0.06), (pos[0] * 0.5, pos[1] * 0.5, pos[2] * 0.5), (pos[0], pos[1], pos[2] - 0.22)], radius=0.005, bevel_res=3, mat=mats["Mat_AntiqueGold_Brass"])
        objs.extend([bal, knot, cord])
    return join_parts_into_mesh(name, objs, location=location)


def build_bunting_garland(name="PartyGarland", p_start=(-2.5, 0, 2.6), p_end=(2.5, 0, 2.6), sag=0.42, flags=9, mats=None):
    """Guirnalda festiva con cuerda curva y banderines triangulares 3D multicolores."""
    if mats is None:
        mats = ensure_material_library()
    p0, p1 = Vector(p_start), Vector(p_end)
    rope_pts = []
    for i in range(flags + 2):
        t = i / (flags + 1)
        p = p0.lerp(p1, t)
        p.z -= sag * math.sin(math.pi * t)
        rope_pts.append(tuple(p))

    objs = [add_tube_curve(f"{name}_Cord", rope_pts, radius=0.010, bevel_res=3, mat=mats["Mat_AntiqueGold_Brass"])]
    flag_mats = [mats["Mat_RetroOrange_Paint"], mats["Mat_Turquoise_Glow"], mats["Mat_AntiqueGold_Brass"], mats["Mat_Violet_Portal"]]
    tangent = (p1 - p0).normalized()
    yaw = math.atan2(tangent.y, tangent.x)

    for i in range(1, flags + 1):
        fp = Vector(rope_pts[i])
        bm = bmesh.new()
        v0 = bm.verts.new((-0.11, -0.008, 0.0))
        v1 = bm.verts.new((0.11, -0.008, 0.0))
        v2 = bm.verts.new((0.0, -0.008, -0.24))
        v3 = bm.verts.new((-0.11, 0.008, 0.0))
        v4 = bm.verts.new((0.11, 0.008, 0.0))
        v5 = bm.verts.new((0.0, 0.008, -0.24))
        bm.faces.new((v0, v2, v1))
        bm.faces.new((v3, v4, v5))
        bm.faces.new((v0, v1, v4, v3))
        bm.faces.new((v1, v2, v5, v4))
        bm.faces.new((v2, v0, v3, v5))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(f"{name}_FlagM_{i}")
        bm.to_mesh(m)
        bm.free()
        m.materials.append(flag_mats[i % len(flag_mats)])
        fo = bpy.data.objects.new(f"{name}_Flag_{i}", m)
        link_obj(fo)
        fo.location = fp
        fo.rotation_euler = (0, 0, yaw)
        objs.append(fo)

    return join_parts_into_mesh(name, objs)


def build_confetti_cloud(name="ConfettiCloud", center=(0, 0, 2.2), radius=1.8, height_span=1.6, count=42, mats=None):
    """Nube 3D de piezas geométricas de confeti multicolor lista para animar caída/giro."""
    if mats is None:
        mats = ensure_material_library()
    c_mats = [
        mats["Mat_AntiqueGold_Brass"],
        mats["Mat_Turquoise_Glow"],
        mats["Mat_RetroOrange_Paint"],
        mats["Mat_Violet_Portal"],
        mats["Mat_Gold_Glow"],
    ]
    objs = []
    cx, cy, cz = center
    for i in range(count):
        ang = i * 2.39996  # ángulo áureo para distribución orgánica uniforme
        r = radius * math.sqrt((i + 0.5) / count)
        z = cz + ((i % 7) / 6.0 - 0.5) * height_span
        px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
        rot = (ang * 0.7, i * 0.9, ang * 1.3)
        mat = c_mats[i % len(c_mats)]
        if i % 3 == 0:
            p = add_rounded_box(f"CF_Tile_{i}", size=(0.065, 0.035, 0.008), location=(px, py, z), rotation=rot, bevel_width=0.0, smooth=False, mat=mat)
        elif i % 3 == 1:
            p = add_cylinder(f"CF_Disc_{i}", radius1=0.032, radius2=0.032, depth=0.008, segments=6, location=(px, py, z), rotation=rot, smooth=False, mat=mat)
        else:
            p = add_tube_curve(
                f"CF_Streamer_{i}",
                [(px, py, z), (px + 0.04, py - 0.02, z - 0.06), (px - 0.02, py + 0.03, z - 0.12)],
                radius=0.010, bevel_res=3, mat=mat
            )
        objs.append(p)
    return join_parts_into_mesh(name, objs, location=(0, 0, 0))


# =========================================================================
# CATÁLOGO COMPLETO DE VERIFICACIÓN Y BIBLIOTECA DE ASSETS (ETAPA 4)
# =========================================================================

def build_stage4_library():
    clear_scene(keep_materials=False)
    mats = ensure_material_library()

    # 1. Máquina del tiempo central
    tm = build_time_machine("TimeMachine", location=(0.0, 1.3, 0.0), mats=mats)

    # 2. Objetos interactivos al frente
    build_temporal_piece("Interactive_TemporalPiece", location=(-1.8, -1.1, 0.55), mats=mats)
    build_activation_artifact("ActivationArtifact", location=(-0.7, -1.2, 0.0), mats=mats)
    build_crystal_cluster("CrystalCluster_Teal", location=(-2.6, -0.7, 0.0), glow_mat_key="Mat_Turquoise_Glow", mats=mats)
    build_small_mechanism("ClockworkMechanism", location=(0.35, -1.45, 0.0), mats=mats)
    add_gear("Prop_BigGear", teeth=14, outer_r=0.32, inner_r=0.24, hole_r=0.08, thickness=0.06, location=(-1.75, -1.65, 0.03), mat=mats["Mat_AntiqueGold_Brass"])

    # 3. Objetos del taller a la derecha/fondo
    build_workbench("Workbench", location=(2.45, 0.0, 0.0), rotation=(0, 0, math.radians(-28)), mats=mats)
    build_tools_set("WorkshopTools", location=(2.25, -0.15, 0.88), mats=mats)
    build_book_stack("BookStack", location=(2.75, 0.15, 0.88), mats=mats)
    build_workshop_lamp("WorkshopLamp", location=(2.95, -0.25, 0.88), mats=mats)
    build_glowing_jar("GlowingJar_A", location=(1.85, 0.22, 0.88), glow_key="Mat_Turquoise_Glow", mats=mats)
    build_glowing_jar("GlowingJar_B", location=(2.05, 0.28, 0.88), glow_key="Mat_Violet_Portal", scale=(0.85, 0.85, 1.15), mats=mats)
    build_bookshelf("WorkshopShelf", location=(3.1, 2.0, 0.0), rotation=(0, 0, math.radians(-35)), mats=mats)
    build_tall_clock("GrandfatherClock", location=(-2.7, 1.6, 0.0), rotation=(0, 0, math.radians(30)), mats=mats)
    build_cable_run("PowerCable", [(-0.7, -0.95, 0.12), (-0.4, -0.1, 0.05), (-0.2, 0.9, 0.22)], mats=mats)

    # 4. Escena final: torta, plato, velas, regalos, globos, guirnalda y confeti
    build_birthday_cake_set("BirthdayCakeSet", location=(1.25, -1.35, 0.0), mats=mats)
    build_gift_box("GiftBox_A", location=(2.0, -1.55, 0.0), rotation=(0, 0, 0.3), mats=mats)
    build_balloon_bunch("BalloonBunch", location=(-2.9, 0.2, 0.0), mats=mats)
    build_bunting_garland("PartyGarland", p_start=(-3.0, 2.4, 2.8), p_end=(3.0, 2.4, 2.8), mats=mats)
    build_confetti_cloud("ConfettiCloud", center=(1.25, -1.35, 1.25), radius=0.75, height_span=0.8, count=24, mats=mats)

    # Exportar biblioteca GLB limpia antes de añadir piso/luces de estudio QA
    glb_path = export_glb("props_library.glb", export_animations=False)

    floor = add_cylinder(
        "QA_CatalogFloor", radius1=5.2, radius2=5.4, depth=0.10, segments=36,
        location=(0, 0.4, -0.05), mat=mats["Mat_NightBlue_Wall"]
    )
    setup_cinematic_lighting(energy_scale=1.35)

    r_catalog = render_preview(
        "stage4_props_catalog.png",
        cam_location=(0.2, -5.6, 3.1),
        cam_target=(0.1, 0.4, 1.0),
        resolution=(1200, 800),
        lens=35,
    )
    r_machine = render_preview(
        "stage4_time_machine_closeup.png",
        cam_location=(-1.45, -2.35, 1.55),
        cam_target=(-0.1, 1.25, 1.18),
        resolution=(920, 920),
        lens=40,
    )

    bpy.data.objects.remove(floor, do_unlink=True)
    blend_path = save_blend("props_library.blend")
    total_tris = sum(
        sum(len(p.vertices) - 2 for p in o.data.polygons)
        for o in bpy.data.objects if o.type == 'MESH'
    )
    print(f"STAGE4_OK | tris={total_tris} | blend={blend_path} | glb={glb_path} | renders={r_catalog},{r_machine}")


if __name__ == "__main__":
    build_stage4_library()
