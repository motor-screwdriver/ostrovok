import pytest

from odin_common.llm.gateway import (
    AnthropicLLM,
    Cassette,
    LLMRequest,
    LLMResult,
    LLMUnavailable,
    RecordingLLM,
    ReplayLLM,
    build_llm,
    cassette_key,
)


def _req(user: str = "тихий номер", purpose: str = "query_understanding", replay_key: str | None = None) -> LLMRequest:
    return LLMRequest(
        purpose=purpose, tier="fast", system="s", user=user, schema={"type": "object"}, replay_key=replay_key
    )


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Тихий  номер", "тихий номер"),
        ("тихий номер", "тихий номер"),
        ("  тихий номер ", "тихий номер"),
    ],
)
def test_cassette_key_when_replay_key_differs_only_in_case_and_spaces_then_same(a: str, b: str) -> None:
    assert cassette_key(_req(replay_key=a)) == cassette_key(_req(replay_key=b))


def test_cassette_key_when_purpose_differs_then_different() -> None:
    assert cassette_key(_req(purpose="a", replay_key="x")) != cassette_key(_req(purpose="b", replay_key="x"))


async def test_replay_when_record_missing_then_unavailable(tmp_path) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(LLMUnavailable):
        await ReplayLLM(Cassette(tmp_path)).complete_json(_req())


async def test_replay_when_saved_then_returns_saved_data(tmp_path) -> None:  # type: ignore[no-untyped-def]
    cassette = Cassette(tmp_path)
    cassette.save(_req(replay_key="тихий номер"), LLMResult(data={"must": []}, model="m"))
    res = await ReplayLLM(cassette).complete_json(_req(replay_key="Тихий номер"))
    assert res.data == {"must": []}
    assert res.from_cassette


async def test_recording_when_inner_answers_then_cassette_written(tmp_path) -> None:  # type: ignore[no-untyped-def]
    class Inner:
        async def complete_json(self, req: LLMRequest) -> LLMResult:
            return LLMResult(data={"ok": True}, model="m")

    llm = RecordingLLM(Inner(), Cassette(tmp_path))  # type: ignore[arg-type]
    await llm.complete_json(_req())
    assert (await ReplayLLM(Cassette(tmp_path)).complete_json(_req())).data == {"ok": True}


@pytest.mark.parametrize("mode", ["live", "record", "replay", "garbage"])
def test_build_llm_when_no_key_then_replay(mode: str, tmp_path) -> None:  # type: ignore[no-untyped-def]
    assert isinstance(build_llm(mode, None, tmp_path, {"smart": "a", "fast": "b"}), ReplayLLM)


def test_build_llm_when_key_and_live_then_anthropic(tmp_path) -> None:  # type: ignore[no-untyped-def]
    assert isinstance(build_llm("live", "sk-test", tmp_path, {"smart": "a", "fast": "b"}), AnthropicLLM)


async def test_anthropic_response_without_text_block_is_llm_unavailable() -> None:
    from types import SimpleNamespace  # noqa: PLC0415

    async def create(**_: object) -> SimpleNamespace:
        return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="thinking")], usage=None)

    llm = AnthropicLLM.__new__(AnthropicLLM)
    llm._client = SimpleNamespace(messages=SimpleNamespace(create=create))  # type: ignore[attr-defined]
    llm._errors = ()  # type: ignore[attr-defined]
    llm.models = {"fast": "m", "smart": "m"}  # type: ignore[attr-defined]

    with pytest.raises(LLMUnavailable, match="текстового блока"):
        await llm.complete_json(_req())
