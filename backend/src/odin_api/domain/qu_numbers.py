"""Числа с единицами в запросе: «до 10 минут», «не дальше 500 м», «до 10 кг».

Число привязывается к ближайшему условию, у которого совпадает единица скаляра (walk_to_beach: min)
или есть поле details с таким суффиксом (distance_m, max_weight_kg). Для полей max_* смысл
«до X» переворачивается: собака до 10 кг → отель принимает max_weight_kg ≥ 10.
"""

from dataclasses import dataclass

from odin_api.domain.models import CatalogEntry, Condition, Op
from odin_api.domain.qu_text import Hit, Token

_LTE_WORDS = frozenset(["до", "меньше", "менее", "максимум", "за", "within", "under"])
_GTE_WORDS = frozenset(["от", "больше", "более", "минимум", "over"])
_NOT_LTE = frozenset(["дальше", "дольше", "больше", "более", "длиннее", "выше"])  # «не дальше» = ≤
_NOT_GTE = frozenset(["меньше", "менее", "ближе", "ниже"])  # «не меньше» = ≥
# (префикс слова-единицы, каноническая единица, множитель). Порядок важен: «мин» раньше «м».
_UNITS = (
    ("мин", "min", 1.0),
    ("min", "min", 1.0),
    ("час", "min", 60.0),
    ("hour", "min", 60.0),
    ("ч", "min", 60.0),
    ("км", "m", 1000.0),
    ("km", "m", 1000.0),
    ("килом", "m", 1000.0),
    ("кг", "kg", 1.0),
    ("kg", "kg", 1.0),
    ("килог", "kg", 1.0),
    ("м", "m", 1.0),
    ("m", "m", 1.0),
    ("дб", "db", 1.0),
    ("db", "db", 1.0),
    ("децибел", "db", 1.0),
)
_CANON = {"min": "min", "мин": "min", "m": "m", "м": "m", "kg": "kg", "кг": "kg", "db": "db", "дб": "db"}


@dataclass(frozen=True)
class NumberHit:
    position: int
    value: float
    unit: str
    op: Op
    positions: tuple[int, ...]


def _unit(token: Token | None) -> tuple[str, float] | None:
    if token is None or token.kind != "word":
        return None
    for prefix, unit, mult in _UNITS:
        if token.text.startswith(prefix):
            return unit, mult
    return None


def _comparator(tokens: list[Token], i: int) -> tuple[Op, list[int]]:
    prev = tokens[i - 1].text if i >= 1 else ""
    prev2 = tokens[i - 2].text if i >= 2 else ""
    if prev2 == "не" and prev in _NOT_LTE:
        return "lte", [i - 2, i - 1]
    if prev2 == "не" and prev in _NOT_GTE:
        return "gte", [i - 2, i - 1]
    if prev2 == "в" and prev == "пределах":
        return "lte", [i - 2, i - 1]
    if prev in _LTE_WORDS:
        return "lte", [i - 1]
    if prev in _GTE_WORDS:
        return "gte", [i - 1]
    return "lte", []


def _postfix_comparator(tokens: list[Token], i: int) -> tuple[Op, list[int]]:
    """«4 звезды или выше» → ≥ 4; работает для любого числового признака."""
    words = {"выше": "gte", "больше": "gte", "ниже": "lte", "меньше": "lte"}
    for j in range(i + 2, min(i + 5, len(tokens))):
        if tokens[j].text in words and tokens[j - 1].text in {"и", "или", "and", "or"}:
            return words[tokens[j].text], [j - 1, j]  # type: ignore[return-value]
    return "lte", []


def _is_stars(tokens: list[Token], i: int) -> bool:
    return i < len(tokens) and tokens[i].text.startswith(("звезд", "star"))


def find_numbers(tokens: list[Token], consumed: set[int]) -> list[NumberHit]:
    out = []
    for i, t in enumerate(tokens):
        unit = _unit(tokens[i + 1] if i + 1 < len(tokens) else None)
        if t.kind != "num" or i in consumed:
            continue
        op, cmp_pos = _comparator(tokens, i)
        if not cmp_pos:
            op, cmp_pos = _postfix_comparator(tokens, i)
        if not cmp_pos and _is_stars(tokens, i + 1):
            op, cmp_pos = "gte", [i]  # «5 звёзд» — не ниже пяти, как в фильтре категории
        if unit is None and not cmp_pos:
            continue  # число без единицы берём только с «до/не выше/…»: «индекс не выше 30»
        name, mult = unit or ("", 1.0)
        positions = (*(p for p in cmp_pos if p not in consumed), i, *([i + 1] if unit else []))
        out.append(NumberHit(i, round(float(t.text) * mult, 3), name, op, positions))
    return out


def _target(entry: CatalogEntry, unit: str) -> tuple[bool, str | None] | None:
    """(скаляр?, поле details) или None, если единица не подходит."""
    if unit == "":
        return (True, None) if entry.value_type in {"number", "integer"} else None
    if _CANON.get((entry.unit or "").lower()) == unit:
        return True, None
    detail = next((k for k in entry.detail_keys if k.lower().endswith(f"_{unit}")), None)
    return (False, detail) if detail else None


def _nearest(num: NumberHit, hits: list[Hit]) -> tuple[int, bool, str | None] | None:
    best: tuple[int, int, bool, str | None] | None = None
    for idx, h in enumerate(hits):
        if not isinstance(h.target, CatalogEntry) or (target := _target(h.target, num.unit)) is None:
            continue
        dist = min(abs(p - num.position) for p in h.positions)
        if best is None or dist < best[0]:
            best = (dist, idx, *target)
    return None if best is None else best[1:]


def _numeric(value: float) -> int | float:
    return int(value) if value.is_integer() else value


def apply_numbers(
    tokens: list[Token], hits: list[Hit], conditions: dict[int, Condition | None], consumed: set[int]
) -> None:
    for num in find_numbers(tokens, consumed):
        found = _nearest(num, hits)
        if found is None:
            continue
        idx, scalar, detail = found
        entry = hits[idx].target
        assert isinstance(entry, CatalogEntry)
        text = " ".join(tokens[p].text for p in num.positions)
        if scalar:
            conditions[idx] = Condition(feature_code=entry.code, op=num.op, value=_numeric(num.value), source_text=text)
        else:
            # число гостя (вес собаки «до 10» или «больше 5») — лимит отеля max_* должен быть не меньше
            op: Op = "gte" if (detail or "").startswith("max_") else num.op
            hits[idx].extra.append(
                Condition(feature_code=entry.code, op=op, value=_numeric(num.value), detail=detail, source_text=text)
            )
            if entry.value_type != "boolean":
                conditions[idx] = None  # явное расстояние заменяет умолчание «≤ 15 мин»
        consumed.update(num.positions)
        consumed.update(_measure_label(tokens, num))
        if num.unit in {"min", "m"}:
            consumed.update(_travel_verb(tokens, hits[idx], num))


def _measure_label(tokens: list[Token], number: NumberHit) -> list[int]:
    labels = {
        "kg": {"вес", "весом", "массой", "масса", "weight", "weighing"},
        "m": {"расстояние", "расстоянием", "дистанция"},
        "min": {"время", "длительность"},
        "db": {"уровень", "громкость"},
    }
    start = min(number.positions)
    return [start - 1] if start and tokens[start - 1].text in labels.get(number.unit, set()) else []


def _travel_verb(tokens: list[Token], hit: Hit, number: NumberHit) -> list[int]:
    """Числовое условие пути объясняет глагол движения в той же клаузе."""
    lo, hi = min(*hit.positions, *number.positions), max(*hit.positions, *number.positions)
    start = max((i + 1 for i in range(lo) if tokens[i].kind == "sep" or tokens[i].text in {"и", "чтобы"}), default=0)
    if any(t.kind == "sep" or t.text in {"и", "чтобы"} for t in tokens[lo:hi]):
        return []
    verbs = {"дойти", "доходить", "идти", "дойду", "дойдем", "дойдём"}
    return [i for i in range(start, hi + 1) if tokens[i].text in verbs]
