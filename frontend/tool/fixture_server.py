"""Мини-сервер API на фикстурах из test/fixtures: смотреть интерфейс без бэкенда.

Запуск: python3 tool/fixture_server.py [порт=8001]; приложение: --dart-define=API_BASE_URL=http://localhost:8001
Ответы статичные (поиск возвращает одну и ту же выдачу), поллинг признака «готовится» отдаёт прогресс по шагам.
"""

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIX = Path(__file__).resolve().parent.parent / "test" / "fixtures"
GET = [
    (r"^/health$", {"status": "ok", "deps": {"db": "ok"}}),
    (r"^/api/v1/status$", "status_degraded.json"),
    (r"^/api/v1/hotels/[^/]+$", "hotel_detail.json"),
    (r"^/api/v1/compare$", "compare_response.json"),
    (r"^/api/v1/catalog/features$", "features.json"),
    (r"^/api/v1/catalog/requests/[^/]+$", "feature_progress.json"),
    (r"^/api/v1/hotelier/hotels$", "hotelier_hotels.json"),
    (r"^/api/v1/hotelier/[^/]+/questions$", "hotelier_questions.json"),
    (r"^/api/v1/hotelier/[^/]+/facts$", "hotelier_facts.json"),
    (r"^/api/v1/hotelier/questions/[^/]+$", "hotelier_question_answered.json"),
]
POST = [
    (r"^/api/v1/search$", "search_response.json", 200),
    (r"^/api/v1/catalog/features$", "new_feature_accepted.json", 202),
    (r"^/api/v1/hotelier/questions/[^/]+/answer$", "hotelier_question_parsing.json", 202),
    (r"^/api/v1/hotelier/[^/]+/facts/[^/]+$", {"status": "accepted"}, 202),
]


def body(spec: str | dict) -> bytes:
    return json.dumps(spec if isinstance(spec, dict) else json.loads((FIX / spec).read_text())).encode()


class Handler(BaseHTTPRequestHandler):
    def _send(self, payload: bytes, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(payload)

    def _route(self, table: list, post: bool) -> None:
        path = self.path.split("?")[0]
        for row in table:
            if re.match(row[0], path):
                self._send(body(row[1]), row[2] if post else 200)
                return
        self._send(json.dumps({"error": {"code": "not_found", "message": "нет такого маршрута"}}).encode(), 404)

    def do_GET(self) -> None:  # noqa: N802
        self._route(GET, post=False)

    def do_POST(self) -> None:  # noqa: N802
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self._route(POST, post=True)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self._send(b"")


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8001), Handler).serve_forever()
