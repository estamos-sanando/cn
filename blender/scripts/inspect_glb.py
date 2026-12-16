"""
inspect_glb.py — Validador rápido de archivos GLB exportados (tamaño, animaciones, mallas, materiales, skins).
"""
import json
import os
import struct
import sys


def inspect_glb(filepath):
    size_kb = os.path.getsize(filepath) / 1024.0
    with open(filepath, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))
    anims = [a.get("name", f"anim_{i}") for i, a in enumerate(gltf.get("animations", []))]
    mats = [m.get("name", f"mat_{i}") for i, m in enumerate(gltf.get("materials", []))]
    meshes = len(gltf.get("meshes", []))
    nodes = len(gltf.get("nodes", []))
    skins = len(gltf.get("skins", []))
    images = len(gltf.get("images", []))
    print(
        f"{os.path.basename(filepath)} | {size_kb:.1f} KB | "
        f"nodes={nodes} meshes={meshes} skins={skins} mats={len(mats)} imgs={images} | "
        f"anims={anims}"
    )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        inspect_glb(arg)
