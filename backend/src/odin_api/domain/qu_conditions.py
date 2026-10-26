"""Сбор условий поиска из найденных синонимов каталога."""

from odin_api.domain.models import CatalogEntry, Condition, Op
from odin_api.domain.qu_text import Hit, Token

_INVERT: dict[Op, Op] = {"eq": "neq", "neq": "eq", "lte": "gte", "gte": "lte", "in": "neq"}


def base_condition(hit: Hit, tokens: list[Token]) -> Condition:
    entry = hit.target
    assert isinstance(entry, CatalogEntry)
    op, value = entry.default_op, entry.default_value
    if hit.negated:
        if isinstance(value, bool) and op == "eq" and entry.negation_op is None:
            value = not value
        else:
            op = entry.negation_op or _INVERT[op]
    text = " ".join(tokens[p].text for p in range(hit.positions[0], hit.positions[-1] + 1))
    return Condition(feature_code=entry.code, op=op, value=value, source_text=text)


def assemble(hits: list[Hit], conditions: dict[int, Condition | None]) -> tuple[list[Condition], list[Condition]]:
    must: list[Condition] = []
    nice: list[Condition] = []
    seen: set[tuple[str, str, str | None, str]] = set()
    for i, hit in enumerate(hits):
        if not isinstance(hit.target, CatalogEntry):
            continue
        for condition in [conditions.get(i), *hit.extra]:
            if condition is None or condition.key() in seen:
                continue
            seen.add(condition.key())
            (nice if hit.nice else must).append(condition)
    return must, nice
