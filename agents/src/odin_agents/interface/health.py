"""GET /health и GET /metrics на порту 9101 (стандартный asyncio, без веб-фреймворка)."""

import asyncio
import json

from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


async def _health(engine: AsyncEngine) -> tuple[int, bytes, str]:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        return 503, json.dumps({"status": "down", "error": type(exc).__name__}).encode(), "application/json"
    return 200, b'{"status":"ok"}', "application/json"


async def _handle(engine: AsyncEngine, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        line = (await asyncio.wait_for(reader.readline(), 5)).decode("latin-1").split()
        path = line[1].split("?")[0] if len(line) > 1 else ""
        if path == "/health":
            code, body, ctype = await _health(engine)
        elif path == "/metrics":
            code, body, ctype = 200, generate_latest(), CONTENT_TYPE_LATEST
        else:
            code, body, ctype = 404, b'{"error":"not found"}', "application/json"
        head = f"HTTP/1.1 {code} X\r\nContent-Type: {ctype}\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n"
        writer.write(head.encode() + body)
        await writer.drain()
    except (TimeoutError, ConnectionError):
        pass
    finally:
        writer.close()


async def start_health(engine: AsyncEngine, port: int) -> asyncio.Server:
    return await asyncio.start_server(lambda r, w: _handle(engine, r, w), "0.0.0.0", port)
