"""Materiales PBR de vestuario para los dos humanos principales."""
from stage1_materials import build_material


CHARACTER_MATERIAL_SPECS = {
    "Mat_Birthday_Shirt_Green": {
        "hex": "#438653", "metallic": 0.0, "roughness": 0.78, "sheen": 0.2,
        "role": "Remera verde mate del cumpleañero",
    },
    "Mat_Jeans_LightBlue": {
        "hex": "#75A8D2", "metallic": 0.0, "roughness": 0.84, "sheen": 0.18,
        "role": "Denim celeste del cumpleañero",
    },
    "Mat_Jeans_Blue": {
        "hex": "#426C9A", "metallic": 0.0, "roughness": 0.84, "sheen": 0.18,
        "role": "Denim azul de pierna ancha de la compañera temporal",
    },
    "Mat_Blouse_Beige": {
        "hex": "#CBB493", "metallic": 0.0, "roughness": 0.8, "sheen": 0.25,
        "role": "Blusa beige de tela de la compañera temporal",
    },
    "Mat_Sneaker_Dark": {
        "hex": "#252B35", "metallic": 0.0, "roughness": 0.68,
        "role": "Calzado oscuro discreto",
    },
}


def ensure_character_materials():
    return {
        name: build_material(name, spec)
        for name, spec in CHARACTER_MATERIAL_SPECS.items()
    }
