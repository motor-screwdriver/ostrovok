"""Кэш не хранит ошибки; запись/воспроизведение сохраняют общий контракт."""

import json
from pathlib import Path

import httpx
import pytest

from odin_common.llm.gateway import Cassette, RecordingLLM, ReplayLLM
from odin_common.llm.openrouter import OpenRouterLLM
from odin_common.llm.runtime import FREE_MODEL
from odin_common.llm.types import LLMRequest, LLMUnavailable

REQ = LLMRequest(
    "test",
    "fast",
    "s",
    "u",
    {
        "type": "object",
        "required": ["ok"],
        "properties": {"ok": {"type": "boolean"}},
    },
)


def body(content: str = '{"ok":true}') -> dict:
    return {"choices": [{"finish_reason": "stop", "message": {"content": content}}]}


async def test_openrouter_record_then_replay(tmp_path: Path) -> None:
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json=body()))
    llm = OpenRouterLLM("test-key", {"smart": FREE_MODEL, "fast": FREE_MODEL}, transport=transport)
    cassette = Cassette(tmp_path)
    result = await RecordingLLM(llm, cassette).complete_json(REQ)
    replayed = await ReplayLLM(cassette).complete_json(REQ)
    assert replayed.data == result.data == {"ok": True}
    assert replayed.from_cassette and replayed.model == FREE_MODEL


async def test_invalid_result_is_not_cached_or_recorded(tmp_path: Path) -> None:
    responses = [body('{"ok":"bad"}'), body()]

    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=responses.pop(0))

    llm = OpenRouterLLM("test-key", {"smart": FREE_MODEL, "fast": FREE_MODEL}, transport=httpx.MockTransport(handler))
    cassette = Cassette(tmp_path)
    recorder = RecordingLLM(llm, cassette)
    with pytest.raises(LLMUnavailable):
        await recorder.complete_json(REQ)
    assert not cassette.path(REQ).exists()
    assert (await recorder.complete_json(REQ)).data == {"ok": True}
    assert len(responses) == 0 and llm.runtime.daily == 2


@pytest.mark.parametrize("count", [-1, "many", True, None])
async def test_invalid_usage_is_unavailable(count: object) -> None:
    payload = {**body(), "usage": {"prompt_tokens": count}}
    llm = OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=payload)),
    )
    with pytest.raises(LLMUnavailable):
        await llm.complete_json(REQ)


async def test_non_json_http_body_is_unavailable() -> None:
    llm = OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        transport=httpx.MockTransport(lambda _: httpx.Response(200, text="upstream broken")),
    )
    with pytest.raises(LLMUnavailable):
        await llm.complete_json(REQ)


async def test_read_only_record_target_uses_fallback_error(tmp_path: Path) -> None:
    class ReadOnlyCassette(Cassette):
        def save(self, *args: object, **kwargs: object) -> None:
            raise PermissionError("read only")

    llm = OpenRouterLLM(
        "test-key",
        {"smart": FREE_MODEL, "fast": FREE_MODEL},
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=body())),
    )
    with pytest.raises(LLMUnavailable, match="записи"):
        await RecordingLLM(llm, ReadOnlyCassette(tmp_path)).complete_json(REQ)
    assert not list(tmp_path.rglob("*.json"))


def test_validation_rejects_infinite_number() -> None:
    from odin_common.llm.validation import parse_json  # noqa: PLC0415

    with pytest.raises(LLMUnavailable):
        parse_json(json.dumps({"value": float("inf")}), {"type": "object"})
