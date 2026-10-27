"""LLM-шлюз: один метод `complete_json` со строгой JSON-схемой ответа.

Режимы (`LLM_MODE`):
- live   — API выбранного провайдера (нужен его ключ);
- record — live + запись ответа в кассету;
- replay — только кассета (`data/demo/llm_cassette/<purpose>/<sha256>.json`), промах -> LLMUnavailable.

Вызывающий код ОБЯЗАН ловить LLMUnavailable и иметь детерминированный фолбэк.
"""

import hashlib
import json
import unicodedata
from pathlib import Path

from odin_common.llm.anthropic import AnthropicLLM
from odin_common.llm.audited import AuditedLLM
from odin_common.llm.cloudru import CloudRuLLM
from odin_common.llm.gemini import GeminiLLM
from odin_common.llm.groq import GroqLLM
from odin_common.llm.openrouter import OpenRouterLLM
from odin_common.llm.runtime import OpenRouterOptions
from odin_common.llm.types import (
    LLM_CALLS,
    LLMPort,
    LLMRequest,
    LLMResult,
    LLMUnavailable,
    Tier,
)
from odin_common.llm.validation import validate_data

__all__ = [
    "AnthropicLLM",
    "Cassette",
    "CloudRuLLM",
    "GeminiLLM",
    "GroqLLM",
    "LLMPort",
    "LLMRequest",
    "LLMResult",
    "LLMUnavailable",
    "OpenRouterLLM",
    "RecordingLLM",
    "ReplayLLM",
    "Tier",
    "build_llm",
    "cassette_key",
    "normalize_text",
]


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
        try:
            res = self.cassette.load(req)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise LLMUnavailable("кассета повреждена или недоступна") from exc
        LLM_CALLS.labels(req.purpose, "replay", "hit" if res else "miss").inc()
        if res is None:
            raise LLMUnavailable(f"нет записи в кассете для {req.purpose}")
        validate_data(res.data, req.schema)
        return res


class RecordingLLM:
    def __init__(self, inner: LLMPort, cassette: Cassette) -> None:
        self.inner, self.cassette = inner, cassette

    async def complete_json(self, req: LLMRequest) -> LLMResult:
        res = await self.inner.complete_json(req)
        validate_data(res.data, req.schema)
        try:
            self.cassette.save(req, res)
        except OSError as exc:
            raise LLMUnavailable("кассета недоступна для записи") from exc
        return res


def build_llm(  # noqa: PLR0913 — старый API + выбор провайдера
    mode: str,
    api_key: str | None,
    cassette_dir: Path,
    models: dict[Tier, str],
    *,
    provider: str = "anthropic",
    options: OpenRouterOptions | None = None,
) -> LLMPort:
    """Без ключа — replay. Старый вызов с четырьмя аргументами сохраняет Anthropic.
    С общей БД (options.shared_database_url) каждый вызов пишется в llm_audit."""
    llm = _build(mode, api_key, Cassette(cassette_dir), models, provider=provider, options=options)
    if options is None or not options.shared_database_url:
        return llm
    name = "replay" if isinstance(llm, ReplayLLM) else provider
    return AuditedLLM(llm, options.shared_database_url, provider=name, models=models, options=options)


def _build(  # noqa: PLR0913
    mode: str,
    api_key: str | None,
    cassette: Cassette,
    models: dict[Tier, str],
    *,
    provider: str,
    options: OpenRouterOptions | None,
) -> LLMPort:
    if mode not in ("live", "record") or not api_key:
        return ReplayLLM(cassette)
    live: LLMPort
    if provider == "gemini":
        live = GeminiLLM(api_key, models, options=options)
    elif provider == "groq":
        live = GroqLLM(api_key, models, options=options)
    elif provider == "cloudru":
        live = CloudRuLLM(api_key, models, options=options)
    elif provider == "openrouter":
        live = OpenRouterLLM(api_key, models, options=options)
    elif provider == "anthropic":
        live = AnthropicLLM(api_key, models)
    else:
        raise ValueError("неизвестный LLM_PROVIDER")
    return RecordingLLM(live, cassette) if mode == "record" else live
