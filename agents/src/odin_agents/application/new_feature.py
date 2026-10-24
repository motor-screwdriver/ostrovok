"""Агент нового признака: текст → FeatureSpec (LLM со строгой схемой или лексикон) → features → fan_out."""

import json
import re
from typing import Any

from odin_common.catalog import FeatureSpec, unit_level
from odin_common.llm import LLMRequest, normalize_text

from odin_agents.application.context import PRIORITY_INTERACTIVE, Ctx
from odin_agents.application.lexicon import in_hotel, match_lexicon, spec_from_entry
from odin_agents.application.llm_call import call_json
from odin_agents.application.phrase_feature import spec_from_phrase
from odin_agents.application.plan import validate_plan
from odin_agents.application.ports import Job
from odin_agents.application.prompts import FEATURE_GENERATOR as SYSTEM


def _filter_of(spec: FeatureSpec) -> str:
    """Фильтр + инструмент + время: «аптека» и «ночная аптека» — один OSM-тег, но разные признаки."""
    for h in spec.tool_hints:
        f = h.args.get("filter")
        if f:
            return json.dumps([h.tool, f, h.args.get("at")], sort_keys=True)
    return ""


def find_duplicate(candidate: FeatureSpec | None, text: str, existing: list[FeatureSpec]) -> FeatureSpec | None:
    """Совпадение по коду, тому же фильтру или (если кандидата нет) по синониму/названию из запроса.

    По тексту выигрывает самое длинное совпавшее имя: «ночная аптека» — night_pharmacy, а не «аптека рядом»."""
    norm = normalize_text(text)
    for e in existing:
        if candidate is not None:
            same_filter = bool(_filter_of(candidate)) and _filter_of(candidate) == _filter_of(e)
            if e.code == candidate.code or same_filter:
                return e
    best: tuple[int, FeatureSpec | None] = (0, None)
    inside = in_hotel(norm)
    for e in existing:
        if inside and any(h.tool.startswith("geo.nearest") for h in e.tool_hints):
            continue  # «бар внизу» — не «бар рядом»
        for n in (*e.query.synonyms_ru, e.title_ru):
            n_norm = normalize_text(n)
            if len(n) > 3 and len(n_norm) > best[0] and _has_phrase(norm, n_norm):
                best = (len(n_norm), e)
    return best[1]


def _has_phrase(text: str, phrase: str) -> bool:
    """Фраза целыми словами (допускаем окончание до 2 букв): «pool» не найдётся внутри «whirlpool»."""
    return re.search(rf"(?<!\w){re.escape(phrase)}\w{{0,2}}(?!\w)", text) is not None


def validate_spec(spec: FeatureSpec, ctx: Ctx) -> list[str]:
    if not spec.tool_hints:
        if spec.ask_hotelier is not None:
            return []  # признак знает только отельер: проверять нечем и не надо
        return ["нет инструмента, который умеет это проверять"]
    return validate_plan(list(spec.tool_hints), spec, ctx.tools, ctx.limits.max_steps)


async def author_spec(ctx: Ctx, text: str) -> tuple[FeatureSpec | None, str]:
    """→ (спецификация, откуда: llm | lexicon | hotelier | none). LLM недоступна → лексикон → вопрос отельерам."""

    def parse(data: dict[str, Any]) -> FeatureSpec:
        spec = FeatureSpec.model_validate({**data, "status": "experimental", "created_by": "agent", "version": 1})
        errs = validate_spec(spec, ctx)
        if errs:
            raise ValueError("; ".join(errs))
        return spec

    req = LLMRequest(
        purpose="feature_author",
        tier="smart",
        system=SYSTEM,
        user=f"Фраза: {text}\nИнструменты:\n{ctx.tools.describe()}",
        schema=FeatureSpec.model_json_schema(),
        replay_key=text,
    )
    spec = await call_json(ctx.llm, req, parse, ctx.limits.budget())
    if spec is not None:
        return spec, "llm"
    entry = match_lexicon(text, ctx.lexicon)
    if entry:
        return spec_from_entry(entry), "lexicon"
    asked = spec_from_phrase(text)
    return (asked, "hotelier") if asked else (None, "none")


def _reply(status: str, code: str | None, reason: str, reused: bool = False) -> dict[str, Any]:
    return {"status": status, "feature_code": code, "reason": reason, "reused": reused}


async def _authored(ctx: Ctx, text: str, existing: list[FeatureSpec]) -> tuple[FeatureSpec | None, str, dict[str, Any]]:
    """→ (спецификация, откуда, ответ-отказ). Отказ или дубль превращаются в готовый результат задачи."""
    spec, by = await author_spec(ctx, text)
    if spec is None:
        hint = "Назовите конкретное удобство или место: «джакузи», «рядом аптека», «зарядка для электромобиля»."
        return None, by, _reply("rejected", None, "Фраза слишком общая, чтобы быть признаком отеля. " + hint)
    errs = validate_spec(spec, ctx)
    if errs:
        return None, by, _reply("rejected", None, "Не получилось описать проверку: " + "; ".join(errs))
    dup = find_duplicate(spec, "", existing)
    if dup:
        return None, by, _reply("ready", dup.code, f"Такой признак уже есть: «{dup.title_ru}».", True)
    return spec, by, {}


async def handle_new_feature(ctx: Ctx, job: Job) -> dict[str, Any]:
    text = str(job.payload.get("text", "")).strip()
    if len(text) < 3:
        return _reply("rejected", None, "Опишите признак подробнее: что именно должно быть рядом или в отеле.")
    async with ctx.uow() as repo:
        existing = await repo.list_specs()
    dup = find_duplicate(None, text, existing)
    if dup:
        return _reply("ready", dup.code, f"Такой признак уже есть: «{dup.title_ru}».", True)
    spec, by, rejection = await _authored(ctx, text, existing)
    if spec is None:
        return rejection
    target_unit_id = str(job.payload.get("unit_id") or "").strip()

    async with ctx.uow() as repo:
        if target_unit_id:
            unit = await repo.get_unit(target_unit_id)
            if unit is None or unit.level != unit_level(spec.level):
                return _reply(
                    "rejected", None,
                    "Юнит не найден или его уровень не подходит признаку",
                )

        if not await repo.insert_feature(spec):
            return _reply(
                "ready", spec.code,
                "Признак только что создан по другой заявке.", True,
            )

        payload = {
            "feature_code": spec.code,
            "spec_version": spec.version,
        }
        key = f"fanout:{spec.code}:v{spec.version}"

        if target_unit_id:
            payload["unit_id"] = target_unit_id
            key += f":unit:{target_unit_id}"

        await repo.enqueue(
            "fan_out", payload, key, PRIORITY_INTERACTIVE,
        )

    return _reply("computing", spec.code, _created_reason(spec, by))


def _created_reason(spec: FeatureSpec, by: str) -> str:
    head = f"Создан признак «{spec.title_ru}» (источник описания: {by})."
    if not spec.tool_hints:
        return head + " Автоматического источника данных нет: значения придут только из ответов отельеров."
    if spec.ask_hotelier is not None:
        return head + " Часть значений берётся из тегов OSM, остальные придут из ответов отельеров."
    return head
