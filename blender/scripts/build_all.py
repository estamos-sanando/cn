"""
build_all.py — Script Maestro Reproducible del Pipeline 3D Completo
Ejecuta en orden:
  Etapa 1: Biblioteca de materiales y paleta (base_materials.blend)
  Etapa 2: Protagonista + rig + 5 animaciones (protagonist.blend / .glb)
  Etapa 3: Visitante, fuentes humanas legacy y compañera temporal con rigs + animaciones
  Etapa 4: Biblioteca de objetos y máquina del tiempo (props_library.blend / .glb)
  Etapa 5 y 6: Los 4 escenarios completos con animaciones NLA (.blend / .glb)

Uso CLI:
  blender --background --python blender/scripts/build_all.py
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from common_utils import clear_scene
from stage1_materials import build_stage1_showcase
from stage2_protagonist import build_protagonist_asset
from stage3_char_visitor import build_visitor_asset
from stage3_char_inventor import build_inventor_asset
from stage3_char_guardian import build_guardian_asset
from stage3_char_temporal_companion import build_temporal_companion_asset
from stage4_props import build_stage4_library
from stage6_animations import build_all_animated_scenes


def main():
    print("=== INICIANDO PIPELINE COMPLETO: UN CUMPLEAÑOS FUERA DEL TIEMPO ===")
    build_stage1_showcase()

    clear_scene(keep_materials=False)
    build_protagonist_asset(export_files=True)

    clear_scene(keep_materials=False)
    build_visitor_asset(export_files=True)

    clear_scene(keep_materials=False)
    build_inventor_asset(export_files=True)

    clear_scene(keep_materials=False)
    build_guardian_asset(export_files=True)

    clear_scene(keep_materials=False)
    build_temporal_companion_asset(export_files=True)

    build_stage4_library()
    build_all_animated_scenes()
    print("=== PIPELINE 3D COMPLETADO CON ÉXITO ===")


if __name__ == "__main__":
    main()
