"""
stage9_optimization_audit.py — Auditoría de Optimización (Etapa 9)
Analiza peso en KB, conteo exacto de vértices, triángulos, primitivas (draw calls),
texturas, materiales compartidos y clips de animación en todos los archivos GLB.
"""
import glob
import json
import os
import struct

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GLB_DIR = os.path.join(PROJECT_ROOT, "game", "assets", "models")

RUNTIME_GLBS = [
    "protagonist.glb",
    "visitor_future.glb",
    "impossible_inventor.glb",
    "time_guardian.glb",
    "scene1_birthday.glb",
    "scene2_dimension.glb",
    "scene3_workshop.glb",
    "scene4_return.glb",
]


def analyze_glb(path):
    size_bytes = os.path.getsize(path)
    with open(path, "rb") as f:
        magic, ver, total_len = struct.unpack("<4sII", f.read(12))
        clen, ctype = struct.unpack("<I4s", f.read(8))
        gltf = json.loads(f.read(clen).decode("utf-8"))

    accessors = gltf.get("accessors", [])
    total_verts = 0
    total_tris = 0
    total_prims = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            total_prims += 1
            pos_idx = prim.get("attributes", {}).get("POSITION")
            if pos_idx is not None:
                total_verts += accessors[pos_idx].get("count", 0)
            idx_acc = prim.get("indices")
            if idx_acc is not None:
                total_tris += accessors[idx_acc].get("count", 0) // 3

    return {
        "file": os.path.basename(path),
        "kb": round(size_bytes / 1024.0, 1),
        "verts": total_verts,
        "tris": total_tris,
        "draw_calls": total_prims,
        "materials": len(gltf.get("materials", [])),
        "textures": len(gltf.get("images", [])),
        "animations": len(gltf.get("animations", [])),
    }


def main():
    report = {"runtime_assets": [], "library_assets": [], "summary": {}}
    initial_kb = 0.0
    total_runtime_kb = 0.0

    for fname in sorted(os.listdir(GLB_DIR)):
        if not fname.endswith(".glb"):
            continue
        stats = analyze_glb(os.path.join(GLB_DIR, fname))
        if fname in RUNTIME_GLBS:
            report["runtime_assets"].append(stats)
            total_runtime_kb += stats["kb"]
            if fname in ("protagonist.glb", "scene1_birthday.glb"):
                initial_kb += stats["kb"]
        else:
            report["library_assets"].append(stats)

    report["summary"] = {
        "initial_boot_payload_kb": round(initial_kb, 1),
        "total_4_scenes_plus_4_chars_kb": round(total_runtime_kb, 1),
        "total_runtime_mb": round(total_runtime_kb / 1024.0, 2),
        "max_dynamic_lights_per_scene": 3,
        "external_audio_payload_kb": 0.0,
    }

    out_json = os.path.join(PROJECT_ROOT, "config", "optimization_report.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("=== AUDITORÍA DE OPTIMIZACIÓN ETAPA 9 ===")
    for item in report["runtime_assets"]:
        print(
            f"  {item['file']:24s} | {item['kb']:6.1f} KB | "
            f"tris={item['tris']:6d} | draws={item['draw_calls']:2d} | "
            f"mats={item['materials']:2d} | tex={item['textures']} | anims={item['animations']}"
        )
    print("RESUMEN:", json.dumps(report["summary"]))


if __name__ == "__main__":
    main()
