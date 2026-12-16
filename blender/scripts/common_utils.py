"""
common_utils.py — Utilidades compartidas de geometría procedural, materiales,
rigging, animaciones NLA (Blender 5.2 LTS), iluminación cinematográfica y exportación GLB.
Proyecto: UN CUMPLEAÑOS FUERA DEL TIEMPO
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler, Matrix

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FILES_DIR = os.path.join(PROJECT_ROOT, "blender", "files")
RENDERS_DIR = os.path.join(PROJECT_ROOT, "blender", "renders")
GLB_DIR = os.path.join(PROJECT_ROOT, "game", "assets", "models")


def ensure_dirs():
    for d in (FILES_DIR, RENDERS_DIR, GLB_DIR):
        os.makedirs(d, exist_ok=True)


def clear_scene(keep_materials=False):
    """Limpia objetos, mallas, armatures, luces, cámaras y acciones sin romper el contexto."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for block_group in (
        bpy.data.meshes,
        bpy.data.armatures,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.curves,
        bpy.data.actions,
    ):
        for b in list(block_group):
            block_group.remove(b)
    if not keep_materials:
        for m in list(bpy.data.materials):
            bpy.data.materials.remove(m)

    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = 24


def srgb_channel_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r = srgb_channel_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_channel_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_channel_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def assign_material(obj, mat):
    if obj.data is None or not hasattr(obj.data, "materials"):
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def shade_smooth(obj):
    if obj.type != 'MESH':
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True


def shade_flat(obj):
    if obj.type != 'MESH':
        return
    for poly in obj.data.polygons:
        poly.use_smooth = False


def link_obj(obj, collection=None):
    target = collection if collection is not None else bpy.context.scene.collection
    if obj.name not in target.objects:
        target.objects.link(obj)
    return obj


def make_bmesh_object(name, bm, mat=None, smooth=True, collection=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, collection)
    if smooth:
        shade_smooth(obj)
    if mat is not None:
        assign_material(obj, mat)
    return obj


def add_rounded_box(name, size=(1, 1, 1), location=(0, 0, 0), rotation=(0, 0, 0),
                    bevel_width=0.04, bevel_segments=2, mat=None, smooth=True, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel_width > 0:
        bmesh.ops.bevel(
            bm,
            geom=list(bm.edges),
            offset=bevel_width,
            segments=bevel_segments,
            profile=0.5,
            affect='EDGES',
        )
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_cylinder(name, radius1=0.5, radius2=None, depth=1.0, segments=16,
                 location=(0, 0, 0), rotation=(0, 0, 0), bevel_ends=0.0,
                 mat=None, smooth=True, collection=None):
    if radius2 is None:
        radius2 = radius1
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    if bevel_ends > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_ends, segments=2, affect='EDGES')
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_uv_sphere(name, radius=0.5, u_segments=18, v_segments=14, scale=(1, 1, 1),
                  location=(0, 0, 0), rotation=(0, 0, 0), mat=None, smooth=True, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u_segments, v_segments=v_segments, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_ico_sphere(name, radius=0.5, subdivisions=2, scale=(1, 1, 1),
                   location=(0, 0, 0), rotation=(0, 0, 0), mat=None, smooth=False, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_torus(name, major_radius=0.5, minor_radius=0.1, major_seg=24, minor_seg=12,
              location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1),
              mat=None, smooth=True, collection=None):
    bm = bmesh.new()
    for i in range(major_seg):
        theta = (2.0 * math.pi * i) / major_seg
        ct, st = math.cos(theta), math.sin(theta)
        for j in range(minor_seg):
            phi = (2.0 * math.pi * j) / minor_seg
            r = major_radius + minor_radius * math.cos(phi)
            z = minor_radius * math.sin(phi)
            bm.verts.new((r * ct * scale[0], r * st * scale[1], z * scale[2]))
    bm.verts.ensure_lookup_table()
    for i in range(major_seg):
        ni = (i + 1) % major_seg
        for j in range(minor_seg):
            nj = (j + 1) % minor_seg
            v0 = bm.verts[i * minor_seg + j]
            v1 = bm.verts[ni * minor_seg + j]
            v2 = bm.verts[ni * minor_seg + nj]
            v3 = bm.verts[i * minor_seg + nj]
            bm.faces.new((v0, v1, v2, v3))
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_lathe_object(name, profile_rz, segments=20, location=(0, 0, 0), rotation=(0, 0, 0),
                     cap_bottom=True, cap_top=True, mat=None, smooth=True, collection=None):
    """Genera una malla revolucionada alrededor del eje Z a partir de una lista [(r, z), ...]."""
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        r_safe = max(r, 0.0005)
        for s in range(segments):
            ang = (2.0 * math.pi * s) / segments
            ring.append(bm.verts.new((r_safe * math.cos(ang), r_safe * math.sin(ang), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segments):
            ns = (s + 1) % segments
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    if cap_bottom and len(rings) > 0:
        c_bot = bm.verts.new((0.0, 0.0, profile_rz[0][1]))
        for s in range(segments):
            ns = (s + 1) % segments
            bm.faces.new((c_bot, rings[0][ns], rings[0][s]))
    if cap_top and len(rings) > 0:
        c_top = bm.verts.new((0.0, 0.0, profile_rz[-1][1]))
        for s in range(segments):
            ns = (s + 1) % segments
            bm.faces.new((c_top, rings[-1][s], rings[-1][ns]))
    obj = make_bmesh_object(name, bm, mat=mat, smooth=smooth, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_gear(name, teeth=12, outer_r=0.35, inner_r=0.26, hole_r=0.09, thickness=0.06,
             location=(0, 0, 0), rotation=(0, 0, 0), mat=None, collection=None):
    """Genera un engranaje mecánico real con dientes biselados y agujero central."""
    bm = bmesh.new()
    total_steps = teeth * 4
    top_outer = []
    bot_outer = []
    top_inner = []
    bot_inner = []
    hz = thickness * 0.5
    for i in range(total_steps):
        ang = (2.0 * math.pi * i) / total_steps
        phase = i % 4
        rad = outer_r if phase in (1, 2) else inner_r
        x, y = rad * math.cos(ang), rad * math.sin(ang)
        hx, hy = hole_r * math.cos(ang), hole_r * math.sin(ang)
        top_outer.append(bm.verts.new((x, y, hz)))
        bot_outer.append(bm.verts.new((x, y, -hz)))
        top_inner.append(bm.verts.new((hx, hy, hz)))
        bot_inner.append(bm.verts.new((hx, hy, -hz)))
    for i in range(total_steps):
        ni = (i + 1) % total_steps
        bm.faces.new((bot_outer[i], bot_outer[ni], top_outer[ni], top_outer[i]))
        bm.faces.new((top_inner[i], top_inner[ni], bot_inner[ni], bot_inner[i]))
        bm.faces.new((top_inner[i], top_outer[i], top_outer[ni], top_inner[ni]))
        bm.faces.new((bot_outer[i], bot_inner[i], bot_inner[ni], bot_outer[ni]))
    obj = make_bmesh_object(name, bm, mat=mat, smooth=False, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def add_tube_curve(name, points, radius=0.03, bevel_res=4, taper_end=1.0,
                   mat=None, collection=None):
    """Crea un tubo/cable/antena convertido a malla limpia siguiendo una lista de puntos 3D."""
    bm = bmesh.new()
    segs = max(6, bevel_res * 2)
    pts = [Vector(p) for p in points]
    rings = []
    n_pts = len(pts)
    for idx, p in enumerate(pts):
        if idx == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif idx == n_pts - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[idx + 1] - pts[idx - 1]).normalized()
        up = Vector((0, 0, 1)) if abs(tangent.z) < 0.95 else Vector((1, 0, 0))
        side = tangent.cross(up).normalized()
        normal = side.cross(tangent).normalized()
        t = idx / max(1, n_pts - 1)
        r_curr = radius * (1.0 * (1.0 - t) + taper_end * t)
        ring = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            offset = (side * math.cos(ang) + normal * math.sin(ang)) * r_curr
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((rings[k][s], rings[k][ns], rings[k + 1][ns], rings[k + 1][s]))
    c0 = bm.verts.new(pts[0])
    c1 = bm.verts.new(pts[-1])
    for s in range(segs):
        ns = (s + 1) % segs
        bm.faces.new((c0, rings[0][ns], rings[0][s]))
        bm.faces.new((c1, rings[-1][s], rings[-1][ns]))
    return make_bmesh_object(name, bm, mat=mat, smooth=True, collection=collection)


def add_crystal(name, radius=0.18, height=0.55, sides=6, location=(0, 0, 0),
                rotation=(0, 0, 0), mat=None, collection=None):
    """Crea un cristal facetado estilizado de doble punta asimétrica."""
    bm = bmesh.new()
    bot = bm.verts.new((0, 0, 0))
    ring_low = []
    ring_high = []
    for s in range(sides):
        ang = (2.0 * math.pi * s) / sides
        jit = 1.0 + 0.08 * math.sin(s * 2.3)
        ring_low.append(bm.verts.new((radius * jit * math.cos(ang), radius * jit * math.sin(ang), height * 0.18)))
        ring_high.append(bm.verts.new((radius * 0.82 * jit * math.cos(ang), radius * 0.82 * jit * math.sin(ang), height * 0.72)))
    top = bm.verts.new((0, 0, height))
    for s in range(sides):
        ns = (s + 1) % sides
        bm.faces.new((bot, ring_low[ns], ring_low[s]))
        bm.faces.new((ring_low[s], ring_low[ns], ring_high[ns], ring_high[s]))
        bm.faces.new((ring_high[s], ring_high[ns], top))
    obj = make_bmesh_object(name, bm, mat=mat, smooth=False, collection=collection)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


# =========================================================================
# RIGGING & BLENDER 5.2 LTS SLOTTED ACTIONS / NLA
# =========================================================================

def bind_rigid_parts_to_bones(arm_obj, parts_bone_map, joined_name):
    """
    Une múltiples partes modeladas (conservando todos sus materiales multimaterial)
    en una sola malla limpia vinculada al Armature con pesos exactos por hueso.
    Ideal para personajes estilizados low-poly sin artefactos de deformación.
    """
    bpy.context.view_layer.update()
    combined_bm = bmesh.new()
    mat_list = []
    mat_index_map = {}
    vert_bone_weights = []

    for obj, bone_name in parts_bone_map:
        if obj is None or obj.type != 'MESH':
            continue
        mat = obj.data.materials[0] if len(obj.data.materials) > 0 else None
        if mat is not None and mat.name not in mat_index_map:
            mat_index_map[mat.name] = len(mat_list)
            mat_list.append(mat)
        m_idx = mat_index_map.get(mat.name, 0) if mat else 0

        temp_bm = bmesh.new()
        temp_bm.from_mesh(obj.data)
        temp_bm.transform(obj.matrix_world)

        v_map = {}
        for v in temp_bm.verts:
            nv = combined_bm.verts.new(v.co)
            v_map[v.index] = nv
            vert_bone_weights.append(bone_name)
        for f in temp_bm.faces:
            try:
                nf = combined_bm.faces.new([v_map[v.index] for v in f.verts])
                nf.material_index = m_idx
                nf.smooth = f.smooth
            except ValueError:
                pass
        temp_bm.free()
        bpy.data.objects.remove(obj, do_unlink=True)

    bmesh.ops.recalc_face_normals(combined_bm, faces=combined_bm.faces)
    mesh = bpy.data.meshes.new(joined_name + "_Mesh")
    combined_bm.to_mesh(mesh)
    combined_bm.free()
    for m in mat_list:
        mesh.materials.append(m)
    mesh.update()

    char_obj = bpy.data.objects.new(joined_name, mesh)
    link_obj(char_obj)
    char_obj.parent = arm_obj

    bone_groups = {}
    for v_idx, b_name in enumerate(vert_bone_weights):
        bone_groups.setdefault(b_name, []).append(v_idx)

    for b_name, indices in bone_groups.items():
        vg = char_obj.vertex_groups.new(name=b_name)
        vg.add(indices, 1.0, 'REPLACE')

    mod = char_obj.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = arm_obj
    return char_obj


def begin_action(obj, action_name):
    """Prepara una Action compatible con ActionSlot de Blender 5.2 LTS en un objeto o Armature."""
    if obj.animation_data is None:
        obj.animation_data_create()
    act = bpy.data.actions.new(name=action_name)
    act.use_fake_user = True
    obj.animation_data.action = act
    if hasattr(act, "slots"):
        if len(act.slots) == 0:
            slot = act.slots.new(id_type='OBJECT', name=obj.name)
        else:
            slot = act.slots[0]
        obj.animation_data.action_slot = slot
    return act


def push_action_to_nla(obj, act, start_frame=1):
    """Empuja la Action actual a su propia pista NLA para exportación limpia a GLB."""
    track = obj.animation_data.nla_tracks.new()
    track.name = act.name
    strip = track.strips.new(act.name, start_frame, act)
    strip.name = act.name
    track.mute = False
    obj.animation_data.action = None


def reset_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def key_all_bones(arm_obj, frame, loc_bones=("Root",)):
    for pb in arm_obj.pose.bones:
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if pb.name in loc_bones:
            pb.keyframe_insert(data_path="location", frame=frame)


# =========================================================================
# ILUMINACIÓN CINEMATOGRÁFICA & RENDER QA & EXPORT GLB
# =========================================================================

def setup_cinematic_lighting(bg_hex="#0E162B", key_hex="#FFB56B", rim_hex="#1FE0C8",
                             fill_hex="#8A52FF", energy_scale=1.0):
    """Iluminación cinematográfica cálida retrofuturista de 3 puntos."""
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("RetroWorld")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = hex_to_rgba(bg_hex)
        bg_node.inputs["Strength"].default_value = 0.65 * energy_scale

    key_data = bpy.data.lights.new(name="KeyLight_Warm", type='AREA')
    key_data.color = hex_to_rgba(key_hex)[:3]
    key_data.energy = 260.0 * energy_scale
    key_data.size = 3.5
    key_obj = bpy.data.objects.new("KeyLight_Warm", key_data)
    link_obj(key_obj)
    key_obj.location = (3.2, -3.4, 4.2)
    key_obj.rotation_euler = (math.radians(48), 0, math.radians(42))

    rim_data = bpy.data.lights.new(name="RimLight_Turquoise", type='AREA')
    rim_data.color = hex_to_rgba(rim_hex)[:3]
    rim_data.energy = 190.0 * energy_scale
    rim_data.size = 2.8
    rim_obj = bpy.data.objects.new("RimLight_Turquoise", rim_data)
    link_obj(rim_obj)
    rim_obj.location = (-3.4, 2.8, 3.0)
    rim_obj.rotation_euler = (math.radians(55), 0, math.radians(-130))

    fill_data = bpy.data.lights.new(name="FillLight_Violet", type='POINT')
    fill_data.color = hex_to_rgba(fill_hex)[:3]
    fill_data.energy = 90.0 * energy_scale
    fill_data.shadow_soft_size = 1.5
    fill_obj = bpy.data.objects.new("FillLight_Violet", fill_data)
    link_obj(fill_obj)
    fill_obj.location = (-2.6, -2.5, 1.8)
    return [key_obj, rim_obj, fill_obj]


def render_preview(filename, cam_location=(0, -4.2, 1.5), cam_target=(0, 0, 0.9),
                   resolution=(960, 720), lens=42):
    ensure_dirs()
    cam_data = bpy.data.cameras.new("QA_Camera")
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new("QA_Camera", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector(cam_location)
    direction = Vector(cam_target) - Vector(cam_location)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    scene = bpy.context.scene
    scene.camera = cam_obj
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = resolution[0]
    scene.render.resolution_y = resolution[1]
    scene.render.image_settings.file_format = 'PNG'
    out_path = os.path.join(RENDERS_DIR, filename)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    return out_path


def save_blend(filename):
    ensure_dirs()
    path = os.path.join(FILES_DIR, filename)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path


def export_glb(filename, export_animations=True, use_selection=False):
    ensure_dirs()
    path = os.path.join(GLB_DIR, filename)
    kwargs = dict(
        filepath=path,
        export_format='GLB',
        use_selection=use_selection,
        export_yup=True,
        export_apply=True,
        export_tangents=False,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
        export_shared_accessors=True,
        export_unused_images=False,
        export_unused_textures=False,
        export_animations=export_animations,
    )
    if export_animations:
        kwargs["export_animation_mode"] = 'NLA_TRACKS'
        kwargs["export_optimize_animation_size"] = True
        kwargs["export_anim_slide_to_zero"] = True
        kwargs["export_def_bones"] = True
    bpy.ops.export_scene.gltf(**kwargs)
    return path
