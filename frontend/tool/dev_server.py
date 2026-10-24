"""Локальный аналог nginx из infra/web: статика build/web + прокси /api, /health на бэкенд и /tiles на файл.

Запуск: python3 tool/dev_server.py [порт=8090]; сборка: flutter build web --dart-define=API_BASE_URL=/
Бэкенд: API_UPSTREAM (по умолчанию http://localhost:8000); тайлы: TILES_FILE (по умолчанию data/demo/tiles/barcelona.pmtiles).
"""

import os
import re
import sys
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UP = os.environ.get("API_UPSTREAM", "http://localhost:8000")
TILES = Path(os.environ.get("TILES_FILE", ROOT.parent / "data/demo/tiles/barcelona.pmtiles"))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT / "build/web"), **k)

    def _proxy(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))) if self.command == "POST" else None
        req = urllib.request.Request(UP + self.path, data=body, method=self.command)
        req.add_header("Content-Type", self.headers.get("Content-Type", "application/json"))
        try:
            r = urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as e:
            r = e
        data = r.read()
        self.send_response(r.status if hasattr(r, "status") else r.code)
        self.send_header("Content-Type", r.headers.get("Content-Type", "application/json"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _tiles(self) -> None:
        n = TILES.stat().st_size
        m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        a, b = (int(m[1]), min(int(m[2] or n - 1), n - 1)) if m else (0, n - 1)
        self.send_response(206 if m else 200)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        if m:
            self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        self.end_headers()
        with TILES.open("rb") as f:
            f.seek(a)
            self.wfile.write(f.read(b - a + 1))

    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith(("/api/", "/health")):
            self._proxy()
        elif self.path.startswith("/tiles/"):
            self._tiles()
        else:
            super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        self._proxy()


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8090), Handler).serve_forever()
