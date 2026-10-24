"""События рядом на даты поездки: MCP city.events_near (JSON-RPC по HTTP, stateless) для набора юнитов."""

import asyncio
import json
from typing import Any

import httpx
import structlog

log = structlog.get_logger()
CONCURRENCY = 10


class McpEvents:
    def __init__(self, base_url: str, timeout_s: float = 3.0, client: httpx.AsyncClient | None = None) -> None:
        self.url = base_url.rstrip("/") + "/city/mcp"
        self.timeout_s = timeout_s
        self.client = client or httpx.AsyncClient(timeout=timeout_s)

    async def events(self, unit_ids: list[str], date_from: str, date_to: str) -> dict[str, dict[str, Any]]:
        """{unit_id: {count, names}}; юниты, для которых вызов не удался или не уложился в таймаут, пропущены."""
        gate = asyncio.Semaphore(CONCURRENCY)

        async def one(unit_id: str) -> tuple[str, dict[str, Any] | None]:
            async with gate:
                return unit_id, await self._call(unit_id, date_from, date_to)

        try:
            pairs = await asyncio.wait_for(asyncio.gather(*(one(u) for u in unit_ids)), self.timeout_s * 2)
        except TimeoutError:
            log.warning("mcp_events_timeout", units=len(unit_ids))
            return {}
        return {u: r for u, r in pairs if r is not None}

    async def _call(self, unit_id: str, date_from: str, date_to: str) -> dict[str, Any] | None:
        args = {"unit_id": unit_id, "radius_m": 1000, "date_from": date_from, "date_to": date_to}
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "events_near", "arguments": args}}
        try:
            resp = await self.client.post(
                self.url, json=body, headers={"accept": "application/json, text/event-stream"}
            )
            return _parse(resp)
        except (httpx.HTTPError, OSError, ValueError) as exc:
            log.warning("mcp_events_failed", error=type(exc).__name__)
            return None


def _parse(resp: httpx.Response) -> dict[str, Any] | None:
    if resp.status_code >= 300:
        return None
    result = resp.json().get("result") or {}
    if result.get("isError"):
        return None
    payload = result.get("structuredContent")
    if payload is None and result.get("content"):
        payload = json.loads(result["content"][0].get("text") or "null")
    data = (payload or {}).get("result") or {}
    if not isinstance(data.get("count"), int):
        return None
    names = [i.get("name") for i in data.get("items") or [] if isinstance(i, dict) and i.get("name")]
    return {"count": data["count"], "names": names[:3]}
