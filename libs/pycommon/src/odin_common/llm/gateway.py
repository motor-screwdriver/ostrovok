"""LLM-шлюз: один метод `complete_json` со строгой JSON-схемой ответа.

Режимы (`LLM_MODE`):
- live   — Anthropic API (нужен ANTHROPIC_API_KEY);
- record — live + запись ответа в кассету;
- replay — только кассета (`data/demo/llm_cassette/<purpose>/<sha256>.json`), промах -> LLMUnavailable.

Вызывающий код ОБЯЗАН ловить LLMUnavailable и иметь детерминированный фолбэк.
"""

import hashlib
import json
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol

from prometheus_client import Counter, Histogram

Tier = Literal["smart", "fast"]

LLM_CALLS = Counter("odin_llm_calls_total", "Вызовы LLM", ["purpose", "mode", "outcome"])
LLM_TOKENS = Counter("odin_llm_tokens_total", "Токены LLM", ["purpose", "direction"])
LLM_LATENCY = Histogram("odin_llm_latency_seconds", "Задержка LLM", ["purpose"])


class LLMUnavailable(Exception):
    """LLM недоступна (нет ключа, нет записи в кассете, ошибка API). Нужен фолбэк."""


@dataclass(frozen=True)
class LLMRequest:
    purpose: str  # query_understanding | explanation | plan | extract | hotelier_parse | feature_author | ...
    tier: Tier
    system: str
    user: str
    schema: dict[str, Any]  # JSON Schema ответа (additionalProperties: false)
    replay_key: str | None = None  # нормализованный вход для кассеты; по умолчанию — весь запрос
    max_tokens: int = 4000


@dataclass(frozen=True)
class LLMResult:
    data: dict[str, Any]
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    from_cassette: bool = False
    meta: dict[str, Any] = field(default_factory=dict)


class LLMPort(Protocol):
    async def complete_json(self, req: LLMRequest) -> LLMResult: ...


def normalize_text(text: str) -> str:
    """NFKC + нижний регистр + схлопнутые пробелы: «Тихий  номер» == «тихий номер»."""
    return " ".join(unicodedata.normalize("NFKC", text).lower().split())


def cassette_key(req: LLMRequest) -> str:
    base = (
        req.replay_key
        if req.replay_key is not None
        else json.dumps(
            {"system": req.system, "user": req.user, "schema": req.schema}, sort_keys=True, ensure_ascii=False
        )
    )
    return hashlib.sha256(f"{req.purpose}\n{normalize_text(base)}".encode()).hexdigest()


class Cassette:
    def __init__(self, root: Path) -> None:
        self.root = root

    def path(self, req: LLMRequest) -> Path:
        return self.root / req.purpose / f"{cassette_key(req)}.json"

    def load(self, req: LLMRequest) -> LLMResult | None:
        p = self.path(req)
        if not p.exists():
            return None
        rec = json.loads(p.read_text(encoding="utf-8"))
        return LLMResult(
            data=rec["response"],
            model=rec.get("model", "cassette"),
            from_cassette=True,
            meta={"recorded_by": rec.get("recorded_by")},
        )

    def save(self, req: LLMRequest, res: LLMResult, recorded_by: str = "live") -> None:
        p = self.path(req)
        p.parent.mkdir(parents=True, exist_ok=True)
        rec = {
            "purpose": req.purpose,
            "replay_key": req.replay_key,
            "model": res.model,
            "recorded_by": recorded_by,
            "response": res.data,
        }
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")


class ReplayLLM:
    def __init__(self, cassette: Cassette) -> None:
        self.cassette = cassette

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        res = self.cassette.load(req)
        LLM_CALLS.labels(req.purpose, "replay", "hit" if res else "miss").inc()
        if res is None:
            raise LLMUnavailable(f"нет записи в кассете для {req.purpose}")
        return res


class AnthropicLLM:
    def __init__(self, api_key: str, models: dict[Tier, str], timeout_s: float = 60.0) -> None:
        import anthropic  # noqa: PLC0415 — импорт только в live-режиме

        self._client = anthropic.AsyncAnthropic(api_key=api_key, timeout=timeout_s, max_retries=2)
        self._errors: tuple[type[Exception], ...] = (anthropic.APIError,)
        self.models = models

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        model = self.models[req.tier]
        started = time.perf_counter()
        try:
            resp = await self._client.messages.create(
                model=model,
                max_tokens=req.max_tokens,
                system=req.system,
                messages=[{"role": "user", "content": req.user}],
                output_config={"format": {"type": "json_schema", "schema": req.schema}},
            )
        except self._errors as exc:
            LLM_CALLS.labels(req.purpose, "live", "error").inc()
            raise LLMUnavailable(f"ошибка API: {type(exc).__name__}") from exc
        finally:
            LLM_LATENCY.labels(req.purpose).observe(time.perf_counter() - started)
        if resp.stop_reason in ("refusal", "max_tokens"):
            LLM_CALLS.labels(req.purpose, "live", resp.stop_reason).inc()
            raise LLMUnavailable(f"stop_reason={resp.stop_reason}")
        text = next((b.text for b in resp.content if b.type == "text"), None)
        if text is None:  # ответ без текстового блока (только tool_use/thinking) — как ошибка LLM, не StopIteration
            LLM_CALLS.labels(req.purpose, "live", "no_text").inc()
            raise LLMUnavailable("в ответе нет текстового блока")
        LLM_CALLS.labels(req.purpose, "live", "ok").inc()
        LLM_TOKENS.labels(req.purpose, "input").inc(resp.usage.input_tokens)
        LLM_TOKENS.labels(req.purpose, "output").inc(resp.usage.output_tokens)
        return LLMResult(
            data=json.loads(text),
            model=model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
        )


class RecordingLLM:
    def __init__(self, inner: AnthropicLLM, cassette: Cassette) -> None:
        self.inner, self.cassette = inner, cassette

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        res = await self.inner.complete_json(req)
        self.cassette.save(req, res)
        return res


def build_llm(mode: str, api_key: str | None, cassette_dir: Path, models: dict[Tier, str]) -> LLMPort:
    """Composition root для LLM. Без ключа live/record деградируют в replay."""
    cassette = Cassette(cassette_dir)
    if mode in ("live", "record") and api_key:
        live = AnthropicLLM(api_key, models)
        return RecordingLLM(live, cassette) if mode == "record" else live
    return ReplayLLM(cassette)
