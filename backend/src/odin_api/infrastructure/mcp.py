"""Состояние MCP-серверов: GET {MCP_URL}/health, таймаут 3 с, результат кэшируется на 10 с.

# ponytail: формат ответа /health MCP не зафиксирован контрактом. Понимаем {"servers": {name: "ok"|...}}
# и любой другой 2xx как «один сервер mcp-tools работает»; потолок — когда geo-tools закрепят формат.
"""

import time
from collections.abc import Callable
from typing import Any

import httpx
import structlog

log = structlog.get_logger()
TTL_S = 10.0
_STATUS = {"ok": "ok", "up": "ok", "healthy": "ok", "degraded": "degraded"}


class HttpMcpProbe:
    def __init__(
        self, base_url: str, monotonic: Callable[[], float] = time.monotonic, client: httpx.AsyncClient | None = None
    ) -> None:
        self.url = base_url.rstrip("/") + "/health"
        self.monotonic = monotonic
        # 3 с: /health сам пингует зависимости (graphhopper, otp, бд) и отвечает ~2 с — 1 с давал ложное «down»
        self.client = client or httpx.AsyncClient(timeout=3.0)
        self._cached: tuple[float, list[dict[str, Any]]] | None = None

    async def components(self) -> list[dict[str, Any]]:
        now = self.monotonic()
        if self._cached and now - self._cached[0] < TTL_S:
            return self._cached[1]
        result = await self._fetch()
        self._cached = (now, result)
        return result

    async def _fetch(self) -> list[dict[str, Any]]:
        try:
            resp = await self.client.get(self.url)
        except (httpx.HTTPError, OSError) as exc:
            log.warning("mcp_unavailable", error=type(exc).__name__)
            return [
                {
                    "name": "mcp-tools",
                    "kind": "mcp",
                    "status": "down",
                    "message": "MCP-серверы недоступны: поиск работает на сохранённых значениях",
                }
            ]
        if resp.status_code >= 300:
            return [{"name": "mcp-tools", "kind": "mcp", "status": "down", "message": f"ответ {resp.status_code}"}]
        servers = _servers(resp)
        if not servers:
            return [{"name": "mcp-tools", "kind": "mcp", "status": "ok"}]
        return [
            {"name": name, "kind": "mcp", "status": _STATUS.get(str(st).lower(), "down")}
            for name, st in sorted(servers.items())
        ]


def _servers(resp: httpx.Response) -> dict[str, Any]:
    try:
        body = resp.json()
    except ValueError:
        return {}
    servers = body.get("servers") if isinstance(body, dict) else None
    if isinstance(servers, dict):
        return {k: (v.get("status") if isinstance(v, dict) else v) for k, v in servers.items()}
    return {}
