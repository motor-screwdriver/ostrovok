"""MCP-клиент на официальном SDK `mcp` (streamable HTTP): «geo.nearest» → {MCP_URL}/geo/mcp, инструмент nearest.

# ponytail: сессия на вызов (рукопожатие ~10 мс в пределах docker-сети). Упрётся в пропускную способность —
# держать по сессии на сервер и воркер-корутину.
"""

import asyncio
import json
from typing import Any

from mcp import Client

from odin_agents.application.ports import ToolError

TRANSPORT_ERRORS = (OSError, TimeoutError, RuntimeError, ExceptionGroup)


def _error(text: str) -> ToolError:
    try:
        err = json.loads(text).get("error", {})
        return ToolError(str(err.get("code", "invalid_input")), str(err.get("message", text)))
    except (ValueError, AttributeError):
        return ToolError("invalid_input", text[:300])


def _text(result: Any) -> str:
    return str(next((c.text for c in result.content if getattr(c, "text", None)), ""))


def _payload(result: Any) -> dict[str, Any]:
    if result.structured_content is not None:
        return dict(result.structured_content)
    text = _text(result)
    try:
        return dict(json.loads(text))
    except ValueError as exc:
        raise ToolError("source_unavailable", "инструмент вернул не JSON") from exc


class McpHttpClient:
    def __init__(self, base_url: str, timeout_s: float = 30.0, concurrency: int = 2) -> None:
        self.base, self.timeout_s = base_url.rstrip("/"), timeout_s
        self.semaphore = asyncio.Semaphore(concurrency)

    async def call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        async with self.semaphore:
            return await self._call(tool, args)

    async def _call(self, tool: str, args: dict[str, Any]) -> dict[str, Any]:
        server, _, name = tool.partition(".")
        try:
            async with Client(f"{self.base}/{server}/mcp", read_timeout_seconds=self.timeout_s) as client:
                result = await client.call_tool(name, args)
        except TRANSPORT_ERRORS as exc:
            raise ToolError("source_unavailable", f"{type(exc).__name__}: {exc}"[:300]) from exc
        if result.is_error:
            text = _text(result)
            raise _error(text if text else json.dumps(result.structured_content or {}))
        return _payload(result)
