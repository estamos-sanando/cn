"""
serve_game.py — Servidor Web Local Optimizado para UN CUMPLEAÑOS FUERA DEL TIEMPO
Configura MIME types estrictos para ES Modules (.js) y binarios glTF 2.0 (.glb) en Windows/macOS/Linux.

Uso:
  python serve_game.py [puerto]
"""
import http.server
import os
import socketserver
import sys

GAME_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8123


class GameHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".mjs": "text/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".glb": "model/gltf-binary",
        ".gltf": "model/gltf+json",
        ".png": "image/png",
        ".svg": "image/svg+xml",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".ogg": "audio/ogg",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=GAME_ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), GameHTTPRequestHandler) as httpd:
        print(f"Servidor listo en http://localhost:{PORT} (sirviendo {GAME_ROOT})", flush=True)
        httpd.serve_forever()
