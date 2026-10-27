"""Агент нового признака: текст → FeatureSpec (LLM со строгой схемой или лексикон) → features → fan_out."""

import json
import re
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.feature_policy import safe_feature_text
from odin_common.llm import LLMUnavailable, normalize_text
from odin_common.llm.diagnostics import safe_error
from odin_common.llm.types import LLMRefused

from odin_agents.application.context import PRIORITY_INTERACTIVE, Ctx
from odin_agents.application.feature_author import author_spec, validate_spec
from odin_agents.application.feature_matching import equivalent_spec, inflected_phrase
from odin_agents.application.lexicon import in_hotel
from odin_agents.application.orchestrator import fanout_units
from odin_agents.application.phrase_feature import clean_phrase, has_substance
from odin_agents.application.ports import DeadLetter, Job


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
    duplicate = _candidate_duplicate(candidate, existing) if candidate else None
    if duplicate:
        return duplicate
    equivalent = equivalent_spec(text, existing)
    if equivalent:
        return equivalent
    best: tuple[int, FeatureSpec | None] = (0, None)
    inside = in_hotel(norm)
    for e in existing:
        if inside and any(h.tool.startswith("geo.nearest") for h in e.tool_hints):
            continue  # «бар внизу» — не «бар рядом»
        for n in (*e.query.synonyms_ru, e.title_ru):
            n_norm = normalize_text(n)
            if len(n) > 3 and len(n_norm) > best[0] and (_has_phrase(norm, n_norm) or inflected_phrase(norm, n_norm)):
                best = (len(n_norm), e)
    return best[1]


def _candidate_duplicate(candidate: FeatureSpec, existing: list[FeatureSpec]) -> FeatureSpec | None:
    for spec in existing:
        same_filter = bool(_filter_of(candidate)) and _filter_of(candidate) == _filter_of(spec)
        if spec.code == candidate.code or same_filter:
            return spec
    return equivalent_spec(candidate.title_ru, [e for e in existing if e.level == candidate.level])


def _has_phrase(text: str, phrase: str) -> bool:
    """Фраза целыми словами (допускаем окончание до 2 букв): «pool» не найдётся внутри «whirlpool»."""
    return re.search(rf"(?<!\w){re.escape(phrase)}\w{{0,2}}(?!\w)", text) is not None


def _reply(status: str, code: str | None, reason: str, reused: bool = False) -> dict[str, Any]:
    return {"status": status, "feature_code": code, "reason": reason, "reused": reused}


async def _authored(ctx: Ctx, text: str, existing: list[FeatureSpec]) -> tuple[FeatureSpec | None, str, dict[str, Any]]:
    """→ (спецификация, откуда, ответ-отказ). Отказ или дубль превращаются в готовый результат задачи."""
    try:
        spec, by = await author_spec(ctx, text)
    except LLMRefused:
        return None, "rejected", _reply("rejected", None, "Запрос отклонён политикой провайдера")
    except (DeadLetter, LLMUnavailable, ValueError) as exc:
        return None, "failed", _reply("failed", None, "Ошибка генерации: " + safe_error(str(exc)))
    if spec is None:
        hint = "Назовите конкретное удобство или место: «джакузи», «рядом аптека», «зарядка для электромобиля»."
        return None, by, _reply("rejected", None, "Фраза слишком общая, чтобы быть признаком отеля. " + hint)
    errs = validate_spec(spec, ctx)
    if errs:
        return None, by, _reply("failed", None, "Не получилось описать проверку: " + "; ".join(errs))
    dup = find_duplicate(spec, "", existing)
    if dup:
        return None, by, _reply("ready", dup.code, f"Такой признак уже есть: «{dup.title_ru}».", True)
    return spec, by, {}


async def handle_new_feature(ctx: Ctx, job: Job) -> dict[str, Any]:
    text = str(job.payload.get("text", "")).strip()
    if not safe_feature_text(text) or not has_substance(clean_phrase(text)):
        return _reply("rejected", None, "Опишите признак подробнее: что именно должно быть рядом или в отеле.")
    async with ctx.uow() as repo:
        existing = await repo.list_specs()
    dup = find_duplicate(None, text, existing)
    if dup:
        await _schedule(ctx, job, dup)
        return _reply("ready", dup.code, f"Такой признак уже есть: «{dup.title_ru}».", True)
    spec, by, rejection = await _authored(ctx, text, existing)
    if spec is None:
        reused = next((s for s in existing if s.code == rejection.get("feature_code")), None)
        if reused:
            await _schedule(ctx, job, reused)
        return rejection
    await _schedule(ctx, job, spec, create=True)
    return _reply("computing", spec.code, _created_reason(spec, by))


async def _schedule(ctx: Ctx, job: Job, spec: FeatureSpec, *, create: bool = False) -> None:
    async with ctx.uow() as repo:
        targets = await fanout_units(repo, spec, {**job.payload, "limit": 20})
        if create:
            await repo.insert_feature(spec)
        for target in targets:
            payload = {"feature_code": spec.code, "spec_version": spec.version, "unit_id": target}
            key = f"fanout:{spec.code}:v{spec.version}:unit:{target}"
            await repo.enqueue("fan_out", payload, key, PRIORITY_INTERACTIVE)


def _created_reason(spec: FeatureSpec, by: str) -> str:
    head = f"Создан признак «{spec.title_ru}» (источник описания: {by})."
    if not spec.tool_hints:
        return head + " Автоматического источника данных нет: значения придут только из ответов отельеров."
    if by == "view":
        return (
            head + " Видимость считается лучами по модели рельефа и зданий, координаты и высота ориентира — Wikidata."
        )
    if spec.ask_hotelier is not None:
        return head + " Часть значений берётся из тегов OSM, остальные придут из ответов отельеров."
    return head
