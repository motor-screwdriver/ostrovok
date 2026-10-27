"""Feature authoring with catalogue output contracts, bounded correction and validated fallback."""

import re
from typing import Any

import structlog
from odin_common.catalog import FeatureSpec
from odin_common.feature_policy import safe_feature_text
from odin_common.feature_value import valid_value
from odin_common.llm import LLMRequest
from odin_common.llm.diagnostics import safe_error
from odin_common.llm.policy import require_fallback

from odin_agents.application.context import Ctx
from odin_agents.application.lexicon import match_lexicon, spec_from_entry
from odin_agents.application.llm_call import call_json
from odin_agents.application.phrase_feature import spec_from_phrase
from odin_agents.application.plan import validate_plan
from odin_agents.application.ports import DeadLetter
from odin_agents.application.prompts import FEATURE_GENERATOR
from odin_agents.application.view_feature import spec_from_view

log = structlog.get_logger()


def validate_spec(spec: FeatureSpec, ctx: Ctx) -> list[str]:
    question = spec.ask_hotelier
    if not safe_feature_text(" ".join((spec.title_ru, spec.description_ru, question.template_ru if question else ""))):
        return ["недопустимое описание признака или вопроса"]
    if spec.value_schema.type == "enum" and not spec.value_schema.enum_values:
        return ["value_schema.enum_values: непустой список обязателен для enum"]
    if not valid_value(spec, spec.query.default_value):
        return ["query.default_value: значение не соответствует value_schema"]
    if question and question.value_field not in question.fields:
        return ["ask_hotelier.value_field: поле отсутствует в fields"]
    if not spec.tool_hints:
        return [] if question else ["нет инструмента, который умеет это проверять"]
    return validate_plan(list(spec.tool_hints), spec, ctx.tools, ctx.limits.max_steps)


def parse_spec(data: dict[str, Any], ctx: Ctx) -> FeatureSpec:
    spec = FeatureSpec.model_validate({**data, "status": "experimental", "created_by": "agent", "version": 1})
    spec = _tag_paths(spec, ctx)
    errors = validate_spec(spec, ctx)
    if errors:
        raise ValueError("; ".join(errors))
    return spec


def _tag_paths(spec: FeatureSpec, ctx: Ctx) -> FeatureSpec:
    hints = []
    for hint in spec.tool_hints:
        # Only repair an unambiguous requested key under the actual contract's tags object.
        repaired = hint
        key = hint.value_path.removeprefix("result.")
        if (
            hint.tool == "knowledge.hotel_tags"
            and key in hint.args.get("keys", [])
            and ctx.tools.output_type(hint.tool, hint.value_path) is None
            and ctx.tools.output_type(hint.tool, "result.tags." + key) is not None
        ):
            repaired = hint.model_copy(update={"value_path": "result.tags." + key})
            log.info("feature_path_normalized", tool=hint.tool, value_path=safe_error(hint.value_path, 100))
        hints.append(repaired)
    return spec.model_copy(update={"tool_hints": hints})


def author_request(ctx: Ctx, text: str) -> LLMRequest:
    return LLMRequest(
        "feature_author",
        "smart",
        FEATURE_GENERATOR,
        f"Фраза: {text}\nИнструменты (входы и выходы):\n{ctx.tools.describe(include_output=True)}",
        FeatureSpec.model_json_schema(),
        replay_key=text,
        max_tokens=2000,
    )


async def author_spec(ctx: Ctx, text: str) -> tuple[FeatureSpec | None, str]:
    if not safe_feature_text(text):
        return None, "none"
    try:
        spec = await call_json(
            ctx.llm, author_request(ctx, text), lambda data: parse_spec(data, ctx), ctx.limits.budget(), attempts=2
        )
    except DeadLetter as exc:
        require_fallback(safe_error(str(exc)))
        log.warning("feature_author_fallback", reason=safe_error(str(exc)))
        spec = None
    if spec is not None:
        return spec, "llm"
    return _fallback(ctx, text)


def _template(ctx: Ctx, text: str) -> tuple[FeatureSpec | None, str]:
    """Лексикон → «вид на <ориентир>» (Wikidata) → признак, который знает только отельер."""
    entry = match_lexicon(text, ctx.lexicon)
    if entry:
        return spec_from_entry(entry), "lexicon"
    view = spec_from_view(text)
    return (view, "view") if view else (spec_from_phrase(text), "hotelier")


def _fallback(ctx: Ctx, text: str) -> tuple[FeatureSpec | None, str]:
    spec, by = _template(ctx, text)
    requested = text.lower()
    expected = "enum" if re.search(r"\bтип\b", requested) else "string" if "описани" in requested else None
    numeric = bool(re.search(r"\b(?:сколько|минут\w*)\b", requested))
    if (
        (expected and (spec is None or spec.value_schema.type != expected))
        or (numeric and (spec is None or spec.value_schema.type not in {"number", "integer"}))
        or ("минут" in requested and spec is not None and spec.value_schema.unit != "min")
    ):
        raise DeadLetter("Нет проверенного шаблона для запрошенного типа или единиц признака")
    if spec is None:
        return None, "none"
    # Fallback goes through precisely the same Pydantic, moderation and tool checks.
    return parse_spec(spec.model_dump(mode="json"), ctx), by
