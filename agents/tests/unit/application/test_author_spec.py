"""Агент нового признака: LLM-спецификация проверяется детерминированно, отказы объяснимы."""

import re
from datetime import UTC, datetime
from typing import Any

import pytest
from fakes import CATALOG, FakeMcp, make_ctx, spec_of
from odin_common.catalog import CODE_PATTERN
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

from odin_agents.application.new_feature import author_spec, find_duplicate, validate_spec
from odin_agents.infrastructure.files import load_lexicon

CLOCK = FixedClock(datetime(2026, 10, 1, tzinfo=UTC))
BASE = spec_of("cafe_nearby")


def authored(**over: Any) -> dict[str, Any]:
    data = BASE.model_dump(mode="json")
    data.update({"code": "kiosk_nearby", "title_ru": "Киоск рядом", **over})
    return data


def ctx_with(resp: dict[str, Any] | None):
    llm = FakeLLM({"feature_author": resp} if resp is not None else {})
    return make_ctx(None, FakeMcp(), CLOCK, llm), llm


async def test_author_spec_valid_llm_spec_is_marked_experimental_agent() -> None:
    ctx, _ = ctx_with(authored())

    spec, by = await author_spec(ctx, "киоск рядом")

    assert by == "llm" and spec is not None
    assert (spec.status, spec.created_by, spec.version) == ("experimental", "agent", 1)


async def test_author_spec_unknown_tool_is_rejected_with_reason_in_retry() -> None:
    hints = [{**BASE.tool_hints[0].model_dump(mode="json"), "tool": "geo.teleport"}]
    ctx, llm = ctx_with(authored(tool_hints=hints))

    spec, by = await author_spec(ctx, "киоск рядом")
    assert by == "hotelier" and spec is not None
    assert validate_spec(spec, ctx) == []

    assert "geo.teleport" in llm.requests[1].user


async def test_author_spec_no_tools_is_rejected() -> None:
    ctx, _ = ctx_with(authored(tool_hints=[]))

    spec, by = await author_spec(ctx, "киоск рядом")
    assert by == "hotelier" and spec is not None
    assert validate_spec(spec, ctx) == []


async def test_author_spec_invalid_value_type_fails_pydantic_and_dead_letters() -> None:
    schema = {**BASE.value_schema.model_dump(mode="json"), "type": "colour"}
    ctx, _ = ctx_with(authored(value_schema=schema))

    spec, by = await author_spec(ctx, "киоск рядом")
    assert by == "hotelier" and spec is not None
    assert validate_spec(spec, ctx) == []


async def test_author_spec_llm_unavailable_and_generic_phrase_gives_none() -> None:
    ctx, _ = ctx_with(None)

    assert await author_spec(ctx, "отель недалеко") == (None, "none")
    assert await author_spec(ctx, "хороший номер") == (None, "none")


async def test_author_spec_without_llm_unknown_phrase_becomes_hotelier_feature() -> None:
    ctx, _ = ctx_with(None)

    spec, by = await author_spec(ctx, "место для йоги на крыше")

    assert by == "hotelier" and spec is not None
    assert (spec.level, spec.value_schema.type, spec.tool_hints) == ("hotel", "boolean", [])
    assert (
        spec.ask_hotelier is not None and spec.ask_hotelier.template_ru == "Есть ли в отеле: место для йоги на крыше?"
    )
    assert (spec.status, spec.created_by) == ("experimental", "agent")
    assert validate_spec(spec, ctx) == []  # проверять нечем, но вопрос отельеру есть — это допустимо


async def test_author_spec_phrase_code_is_stable_and_valid() -> None:
    ctx, _ = ctx_with(None)

    first, _ = await author_spec(ctx, "С камином в номере")
    again, _ = await author_spec(ctx, "камином в номере")

    assert first is not None and again is not None and first.code == again.code
    assert first.title_ru == "Камином в номере" and re.fullmatch(CODE_PATTERN, first.code)


@pytest.mark.parametrize(
    ("text", "code"), [("с джакузи", "hot_tub"), ("хочу сауну", "hotel_sauna"), ("hot tub", "hot_tub")]
)
async def test_author_spec_amenity_from_lexicon_uses_osm_tag_then_hotelier(text, code) -> None:
    ctx = make_ctx(None, FakeMcp(), CLOCK, FakeLLM({}))
    ctx.lexicon.extend(load_lexicon(CATALOG))

    spec, by = await author_spec(ctx, text)

    assert by == "lexicon" and spec is not None and spec.code == code
    hint = spec.tool_hints[0]
    assert (hint.tool, hint.transform) == ("knowledge.hotel_tags", "osm_yesno")
    assert spec.ask_hotelier is not None and spec.value_schema.type == "boolean"
    assert validate_spec(spec, ctx) == []


def test_find_duplicate_candidate_with_same_code_is_reused() -> None:
    assert find_duplicate(BASE, "", [BASE]) is BASE


def test_find_duplicate_unrelated_text_and_empty_catalog_gives_none() -> None:
    assert find_duplicate(None, "лечебный иппокамп", [BASE]) is None
    assert find_duplicate(None, "аптека", []) is None


def test_validate_spec_spec_without_hints_has_reason() -> None:
    ctx, _ = ctx_with(None)

    assert validate_spec(BASE.model_copy(update={"tool_hints": []}), ctx) == [
        "нет инструмента, который умеет это проверять"
    ]
