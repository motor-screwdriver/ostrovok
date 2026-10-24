"""Один MCP-сервер (FastMCP, streamable HTTP, без сессий). Инструменты и схемы — из contracts/mcp-tools.yaml."""

import json
import time
from typing import Any

import jsonschema
import structlog
from mcp import types
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from prometheus_client import Counter, Histogram

from odin_mcp.application.ports import Deps, Handler
from odin_mcp.domain.model import ToolFailure

log = structlog.get_logger()
TOOL_CALLS = Counter("odin_tool_calls_total", "Вызовы MCP-инструментов", ["tool", "status"])
TOOL_LATENCY = Histogram("odin_tool_latency_seconds", "Задержка MCP-инструментов", ["tool"])


def error_result(failure: ToolFailure) -> types.CallToolResult:
    body = failure.to_dict()
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=json.dumps(body, ensure_ascii=False))],
        structuredContent=body,
        isError=True,
    )


async def run_tool(full_name: str, schema: dict[str, Any], handler: Handler, deps: Deps, args: dict[str, Any]) -> Any:
    started = time.perf_counter()
    status = "ok"
    try:
        try:
            jsonschema.validate(args, schema)
        except jsonschema.ValidationError as exc:
            raise ToolFailure("invalid_input", exc.message) from exc
        body = (await handler(deps, args)).to_dict()
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(body, ensure_ascii=False))],
            structuredContent=body,
            isError=False,
        )
    except ToolFailure as failure:
        status = failure.code
        return error_result(failure)
    except Exception as exc:  # неожиданное (БД упала, баг) — клиенту «источник недоступен», в логе — трейс
        status = "internal"
        log.exception("tool_crashed", tool=full_name)
        return error_result(ToolFailure("source_unavailable", f"внутренняя ошибка: {type(exc).__name__}"))
    finally:
        TOOL_CALLS.labels(full_name, status).inc()
        TOOL_LATENCY.labels(full_name).observe(time.perf_counter() - started)


def build_server(name: str, spec: dict[str, Any], handlers: dict[str, Handler], deps: Deps) -> FastMCP:
    """Сервер `name`; `spec` — его раздел контракта; `handlers` — {'<server>.<tool>': handler}."""
    mcp = FastMCP(
        f"odin-{name}",
        instructions=spec["description"],
        stateless_http=True,
        json_response=True,
        streamable_http_path="/mcp",
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )
    tools = spec["tools"]
    listing = [
        types.Tool(name=t, description=f"{s['description']} [{s['method']}]", inputSchema=s["input"])
        for t, s in tools.items()
    ]

    async def list_tools() -> list[types.Tool]:
        return listing

    async def call_tool(tool: str, arguments: dict[str, Any]) -> Any:
        if tool not in tools:
            return error_result(ToolFailure("invalid_input", f"неизвестный инструмент {name}.{tool}"))
        return await run_tool(f"{name}.{tool}", tools[tool]["input"], handlers[f"{name}.{tool}"], deps, arguments)

    mcp._mcp_server.list_tools()(list_tools)  # type: ignore[no-untyped-call]
    mcp._mcp_server.call_tool(validate_input=False)(call_tool)
    return mcp
