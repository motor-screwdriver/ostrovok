"""Пост-обработка ответа LLM для Query Understanding: LLM может ошибиться, мы — нет.

- неизвестный код признака, несуществующее поле details, недопустимый оператор/значение → условие
  отбрасывается, его source_text уходит в unmapped (кандидат в новый признак);
- противоречивые условия («тихо» + «рядом ночная жизнь») остаются оба — разберётся скоринг;
- район не из справочника → location = null; дубли условий схлопываются (must важнее nice).
"""

from typing import Any, Literal

from pydantic import ValidationError

from odin_api.domain.models import CatalogEntry, Condition, ParsedQuery

MAX_UNMAPPED_LEN = 300


def _is_number(x: object) -> bool:
    return isinstance(x, int | float) and not isinstance(x, bool)


def _valid(c: Condition, entry: CatalogEntry) -> bool:
    if c.detail is not None and c.detail not in entry.detail_keys:
        return False
    if c.op in ("lte", "gte"):
        return _is_number(c.value)
    if c.op == "in":
        return bool(c.values) or c.value is not None
    if c.detail is None and entry.value_type == "boolean":
        return isinstance(c.value, bool)
    return c.value is not None


def _clean(item: Any, catalog: dict[str, CatalogEntry], rejected: list[str]) -> Condition | None:
    try:
        c = Condition.model_validate(item)
    except ValidationError:
        if isinstance(item, dict) and isinstance(item.get("source_text"), str):
            rejected.append(item["source_text"])
        return None
    entry = catalog.get(c.feature_code)
    if entry is not None and c.value is None and c.op in ("eq", "neq") and c.detail is None:
        c = c.model_copy(update={"value": entry.default_value})
    if entry is None or not _valid(c, entry):
        if c.source_text:
            rejected.append(c.source_text)
        return None
    return c


def _strings(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for s in raw:
        text = " ".join(s.split())[:MAX_UNMAPPED_LEN] if isinstance(s, str) else ""
        if text and text not in out:
            out.append(text)
    return out


def postprocess(
    raw: dict[str, Any],
    catalog: dict[str, CatalogEntry],
    district_codes: set[str],
    parsed_by: Literal["llm", "cassette", "rules"],
) -> ParsedQuery:
    rejected: list[str] = []
    seen: set[tuple[str, str, str | None, str]] = set()
    lists: dict[str, list[Condition]] = {"must": [], "nice": []}
    for kind in ("must", "nice"):
        items = raw.get(kind)
        for item in items if isinstance(items, list) else []:
            c = _clean(item, catalog, rejected)
            if c is not None and c.key() not in seen:
                seen.add(c.key())
                lists[kind].append(c)
    location = raw.get("location")
    used = {c.source_text for cs in lists.values() for c in cs}
    unmapped = [u for u in _strings([*_strings(raw.get("unmapped")), *rejected]) if u not in used]
    return ParsedQuery(
        must=lists["must"],
        nice=lists["nice"],
        location=location if isinstance(location, str) and location in district_codes else None,
        unmapped=unmapped,
        parsed_by=parsed_by,
    )
