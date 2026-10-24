"""Мелкие помощники обработчиков: разбор аргументов, сборка ответа."""

import math
from typing import Any

from odin_mcp.domain.model import Envelope, Method, ToolFailure
from odin_mcp.domain.model import Feature as Feature  # noqa: PLC0414 — реэкспорт для обработчиков


def number(args: dict[str, Any], key: str, default: float) -> float:
    v = args.get(key, default)
    if isinstance(v, bool) or not isinstance(v, int | float) or not math.isfinite(v):
        raise ToolFailure("invalid_input", f"{key}: ожидается число")
    return float(v)


def envelope(
    result: dict[str, Any],
    source: str,
    version: str,
    method: Method,
    evidence: dict[str, Any] | None = None,
) -> Envelope:
    return Envelope(result=result, source=source, source_version=version, method=method, evidence=evidence or {})


def feature_point(f: Feature) -> dict[str, float]:
    return {"lat": round(f.lat, 6), "lon": round(f.lon, 6)}
