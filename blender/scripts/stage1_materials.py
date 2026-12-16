"""
stage1_materials.py — ETAPA 1: Sistema Visual y Biblioteca Reutilizable de Materiales
Estética: Fantasía retrofuturista artesanal años 80.
Paleta: Azul noche, turquesa, naranja, dorado, violeta y tonos cálidos de madera.
"""
import bpy
import json
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common_utils import (
    PROJECT_ROOT,
    clear_scene,
    hex_to_rgba,
    add_uv_sphere,
    add_cylinder,
    add_rounded_box,
    setup_cinematic_lighting,
    render_preview,
    save_blend,
)

# Definición central del sistema visual y biblioteca de materiales artesanales
MATERIAL_SPECS = {
    # Paleta principal: Azul noche
    "Mat_NightBlue_Wall": {
        "hex": "#101933", "metallic": 0.08, "roughness": 0.72, "coat": 0.1,
        "role": "Paredes y arquitectura azul noche cinematográfica"
    },
    "Mat_DeepNavy_Metal": {
        "hex": "#1C2D54", "metallic": 0.78, "roughness": 0.36,
        "role": "Chasis metálico azul profundo estilo años 80"
    },
    # Maderas cálidas artesanales
    "Mat_WarmWood_Dark": {
        "hex": "#5C351D", "metallic": 0.0, "roughness": 0.58, "coat": 0.18, "wood_grain": True,
        "role": "Madera noble oscura barnizada (máquina, estantes, pisos)"
    },
    "Mat_WarmWood_Light": {
        "hex": "#9C6239", "metallic": 0.0, "roughness": 0.52, "coat": 0.15, "wood_grain": True,
        "role": "Madera cálida clara (mesa de taller, marcos, cajas)"
    },
    # Dorado, latón y cobre artesanal
    "Mat_AntiqueGold_Brass": {
        "hex": "#E6B44A", "metallic": 0.92, "roughness": 0.27,
        "role": "Latón y dorado artesanal (engranajes, aros, astrolabio, relojes)"
    },
    "Mat_Copper_Aged": {
        "hex": "#C96A3B", "metallic": 0.88, "roughness": 0.33,
        "role": "Cobre cálido envejecido (bobinas, tuberías, herrajes)"
    },
    "Mat_Silver_Steel": {
        "hex": "#C8D2E0", "metallic": 0.9, "roughness": 0.25,
        "role": "Acero pulido (herramientas, agujas, interruptores)"
    },
    # Naranja retro años 80
    "Mat_RetroOrange_Paint": {
        "hex": "#F26A2E", "metallic": 0.12, "roughness": 0.38, "coat": 0.25,
        "role": "Esmalte naranja retro 80s (chaqueta protagonista, botón maestro, paneles)"
    },
    "Mat_Amber_Warm": {
        "hex": "#FF9F43", "metallic": 0.05, "roughness": 0.42,
        "role": "Detalles ámbar cálido, globos y decoración"
    },
    # Emisivos: Turquesa, Violeta, Dorado cálido, Naranja neón
    "Mat_Turquoise_Glow": {
        "hex": "#1FE0C8", "metallic": 0.1, "roughness": 0.2,
        "emission_hex": "#28F5DC", "emission_strength": 4.2,
        "role": "Energía temporal turquesa (bobinas, cristales, hongos, indicadores)"
    },
    "Mat_Violet_Portal": {
        "hex": "#7A3EF0", "metallic": 0.1, "roughness": 0.22,
        "emission_hex": "#A85EFF", "emission_strength": 4.5,
        "role": "Vórtice dimensional violeta y magia del Guardián"
    },
    "Mat_Gold_Glow": {
        "hex": "#FFD46B", "metallic": 0.05, "roughness": 0.2,
        "emission_hex": "#FFCC52", "emission_strength": 4.8,
        "role": "Llamas de velas, filamentos cálidos, ojos místicos y faros"
    },
    "Mat_Orange_Glow": {
        "hex": "#FF6E2E", "metallic": 0.05, "roughness": 0.25,
        "emission_hex": "#FF7B38", "emission_strength": 3.6,
        "role": "Indicadores retro encendidos y esporas cálidas"
    },
    # Vidrio artesanal
    "Mat_Glass_Tinted": {
        "hex": "#AEEFFF", "metallic": 0.0, "roughness": 0.08, "alpha": 0.38, "transmission": 0.75,
        "role": "Vidrio translúcido para frascos, diales de reloj y bulbos"
    },
    # Personajes: Pieles, cabello y telas artesanales
    "Mat_Skin_Warm": {
        "hex": "#F0B690", "metallic": 0.0, "roughness": 0.62, "subsurface": 0.15,
        "role": "Piel estilizada cálida (protagonista e inventor)"
    },
    "Mat_Alien_TealSkin": {
        "hex": "#2BC4B2", "metallic": 0.05, "roughness": 0.46, "subsurface": 0.2,
        "role": "Piel turquesa suave del Visitante del Futuro"
    },
    "Mat_Hair_Chestnut": {
        "hex": "#3D2316", "metallic": 0.04, "roughness": 0.56,
        "role": "Cabello castaño oscuro estilizado y cejas"
    },
    "Mat_Hair_Silver": {
        "hex": "#DCE3F0", "metallic": 0.1, "roughness": 0.48,
        "role": "Cabello y bigote plateado del Inventor Imposible"
    },
    "Mat_Fabric_Navy": {
        "hex": "#1F305E", "metallic": 0.0, "roughness": 0.82, "sheen": 0.35,
        "role": "Tejido azul noche (pantalones, mangas, alfombra)"
    },
    "Mat_Fabric_Purple": {
        "hex": "#4B2682", "metallic": 0.08, "roughness": 0.74, "sheen": 0.45,
        "role": "Manto astral violeta profundo y abrigo artesanal"
    },
    "Mat_Cream_Frosting": {
        "hex": "#FFF1D9", "metallic": 0.0, "roughness": 0.44, "coat": 0.12,
        "role": "Glaseado de torta, esfera de relojes, camisetas y ojos"
    },
    "Mat_Eye_Dark": {
        "hex": "#0B0F1C", "metallic": 0.05, "roughness": 0.12, "coat": 0.6,
        "role": "Pupilas brillantes con reflejo vivo"
    },
    "Mat_Stone_Dimension": {
        "hex": "#281D4A", "metallic": 0.06, "roughness": 0.78,
        "role": "Roca y terreno sobrenatural de la dimensión desconocida"
    },
    "Mat_Flora_Teal": {
        "hex": "#167A78", "metallic": 0.04, "roughness": 0.54,
        "role": "Tallos y vegetación fantástica"
    },
}


def build_material(name, spec):
    """Construye o recupera un material Principled BSDF con detalles artesanales."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_fake_user = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")

    base_rgba = hex_to_rgba(spec["hex"], spec.get("alpha", 1.0))
    bsdf.inputs["Base Color"].default_value = base_rgba
    bsdf.inputs["Metallic"].default_value = spec.get("metallic", 0.0)
    bsdf.inputs["Roughness"].default_value = spec.get("roughness", 0.5)

    if "coat" in spec and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = spec["coat"]
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    if "sheen" in spec and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = spec["sheen"]
    if "subsurface" in spec and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = spec["subsurface"]
    if "transmission" in spec and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = spec["transmission"]
    if "alpha" in spec:
        bsdf.inputs["Alpha"].default_value = spec["alpha"]
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'BLENDED'

    if "emission_hex" in spec:
        bsdf.inputs["Emission Color"].default_value = hex_to_rgba(spec["emission_hex"])
        bsdf.inputs["Emission Strength"].default_value = spec.get("emission_strength", 3.0)

    # Textura diminuta 64x64 empaquetada para veta artesanal 100% compatible con glTF 2.0 y Three.js
    if spec.get("wood_grain"):
        img_name = f"Tex_{name}_64"
        img = bpy.data.images.get(img_name)
        if img is None:
            w, h = 64, 64
            img = bpy.data.images.new(img_name, width=w, height=h, alpha=False)
            # En bpy.data.images (sRGB), guardamos tonos sRGB alrededor del hex base
            hx = spec["hex"].lstrip("#")
            sr = int(hx[0:2], 16) / 255.0
            sg = int(hx[2:4], 16) / 255.0
            sb = int(hx[4:6], 16) / 255.0
            pixels = []
            for y in range(h):
                for x in range(w):
                    wave = 0.5 + 0.5 * math.sin((y * 0.42) + 1.8 * math.sin(x * 0.19))
                    factor = 0.84 + 0.26 * wave
                    pixels.extend([
                        min(1.0, sr * factor),
                        min(1.0, sg * factor),
                        min(1.0, sb * factor),
                        1.0,
                    ])
            img.pixels[:] = pixels
            img.filepath_raw = os.path.join(PROJECT_ROOT, "blender", "renders", f"_{img_name}.png")
            img.file_format = 'PNG'
            img.save()
            img.pack()
            if os.path.exists(img.filepath_raw):
                os.remove(img.filepath_raw)
        tex_node = nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])

    return mat


def ensure_material_library():
    """Garantiza que toda la biblioteca de materiales exista en la escena actual y devuelve un dict."""
    lib = {}
    for name, spec in MATERIAL_SPECS.items():
        lib[name] = build_material(name, spec)
    return lib


def build_stage1_showcase():
    """Construye el archivo base base_materials.blend con muestrario 3D verificable."""
    clear_scene(keep_materials=False)
    mats = ensure_material_library()

    # Pedestal artesanal de exposición
    add_cylinder(
        "Showcase_Floor", radius1=4.2, radius2=4.4, depth=0.18, segments=32,
        location=(0, 0, -0.09), mat=mats["Mat_NightBlue_Wall"]
    )
    add_rounded_box(
        "Showcase_Board", size=(5.6, 2.8, 0.12), location=(0, 0, 0.06),
        bevel_width=0.03, mat=mats["Mat_WarmWood_Dark"]
    )
    add_rounded_box(
        "Showcase_Trim", size=(5.72, 2.92, 0.06), location=(0, 0, 0.03),
        bevel_width=0.02, mat=mats["Mat_AntiqueGold_Brass"]
    )

    # Disponer las 24 muestras en cuadrícula 6x4 sobre pedestales de latón/madera
    names = list(MATERIAL_SPECS.keys())
    cols, rows = 6, 4
    spacing_x, spacing_y = 0.86, 0.64
    start_x = -((cols - 1) * spacing_x) * 0.5
    start_y = -((rows - 1) * spacing_y) * 0.5

    for idx, m_name in enumerate(names):
        c = idx % cols
        r = idx // cols
        x = start_x + c * spacing_x
        y = start_y + r * spacing_y
        add_cylinder(
            f"Base_{idx:02d}", radius1=0.22, radius2=0.19, depth=0.08, segments=16,
            location=(x, y, 0.16), mat=mats["Mat_WarmWood_Light"]
        )
        add_uv_sphere(
            f"Swatch_{m_name}", radius=0.21, u_segments=20, v_segments=16,
            location=(x, y, 0.40), mat=mats[m_name]
        )

    setup_cinematic_lighting(energy_scale=1.15)
    blend_path = save_blend("base_materials.blend")
    render_path = render_preview(
        "stage1_materials_palette.png",
        cam_location=(0.0, -4.6, 3.1),
        cam_target=(0.0, 0.0, 0.28),
        resolution=(1024, 680),
        lens=40,
    )

    manifest_path = os.path.join(PROJECT_ROOT, "config", "materials_library.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(MATERIAL_SPECS, f, indent=2, ensure_ascii=False)

    print(f"STAGE1_OK | materials={len(mats)} | blend={blend_path} | render={render_path}")


if __name__ == "__main__":
    build_stage1_showcase()
