"""Ограничения на юниты в запросе: этаж («с 5 этажа», «не ниже 3-го», «выше пятого») и сторона света
(«западная сторона», «окна на запад», «юго-восточный фасад») → UnitFilter.

Нумерация этажей — как в units.floor_from/floor_to и details.from_floor (0 — первый уровень над улицей),
чтобы «с 5-го этажа» в запросе и в подписи юнита значило одно и то же.
"""

from odin_api.domain.models import ParsedQuery, UnitFilter
from odin_api.domain.qu_text import Token

_ORD_SUFFIX = frozenset(["й", "го", "ый", "ой", "ая", "е", "м", "ом", "ого", "ий"])
_ORD_WORDS = {
    "перв": 1, "втор": 2, "трет": 3, "четвер": 4, "пят": 5, "шест": 6, "седьм": 7, "восьм": 8, "девят": 9, "десят": 10,
}  # fmt: skip
_GTE = frozenset(["с", "со", "от", "минимум", "начиная", "ранее"])
_GT = frozenset(["выше", "больше", "более", "после"])
_LTE = frozenset(["до", "максимум", "по"])
_LT = frozenset(["ниже", "меньше", "менее"])
_NOT_GTE = frozenset(["ниже", "меньше", "менее", "раньше"])  # «не ниже 3» = ≥ 3
_NOT_LTE = frozenset(["выше", "больше", "более", "позже"])  # «не выше 3» = ≤ 3
_CMP = _GTE | _GT | _LTE | _LT
_NOUN_SIDES = {"запад": "W", "восток": "E", "север": "N", "юг": "S"}
_ADJ_SIDES = (("западн", "W"), ("восточн", "E"), ("северн", "N"), ("южн", "S"))
_DIAGONAL = {("юго", "W"): "SW", ("юго", "E"): "SE", ("северо", "W"): "NW", ("северо", "E"): "NE"}
_ANCHORS = ("сторон", "фасад", "окн", "окон", "ориентац", "выход", "номер")  # после прилагательного: «западная сторона»
_LEAD_WORDS = ("окн", "окон", "номер", "выход", "ориентир", "ориентац")  # перед «на запад»: «окна выходят на запад»


def _num(tokens: list[Token], j: int) -> int | None:
    t = tokens[j] if j >= 0 else None
    if t is None:
        return None
    if t.kind == "num" and t.text.isdigit():
        return int(t.text)
    return next((v for k, v in _ORD_WORDS.items() if t.kind == "word" and t.text.startswith(k)), None)


def _bounds(tokens: list[Token], j: int, n: int) -> tuple[int | None, int | None, int]:
    """(этаж ≥, этаж ≤, сколько токенов перед числом входит в оборот). Без сравнения — ровно этот этаж."""
    prev = tokens[j - 1].text if j >= 1 else ""
    prev2 = tokens[j - 2].text if j >= 2 else ""
    if prev2 == "не":  # «не ниже 3», «не выше 3»
        for words, bounds in ((_NOT_GTE | _GTE, (n, None)), (_NOT_LTE, (None, n))):
            if prev in words:
                return (*bounds, 2)
    for words, bounds in ((_GTE, (n, None)), (_GT, (n + 1, None)), (_LTE, (None, n)), (_LT, (None, n - 1))):
        if prev in words:
            return (*bounds, 2 if prev2 == "начиная" else 1)
    return n, n, 1 if prev == "на" else 0


def _floor_refs(tokens: list[Token], taken: set[int]) -> list[tuple[int, int]]:
    """(позиция числа, последняя позиция оборота): «5 этажа», «5-го этажа», «пятого этажа», а также «выше 5-го»."""
    out = []
    for i, t in enumerate(tokens):
        if t.kind != "word" or i in taken:
            continue
        if t.text.startswith("этаж"):
            j = i - 2 if i >= 1 and tokens[i - 1].text in _ORD_SUFFIX else i - 1
            if _num(tokens, j) is not None and j not in taken:
                out.append((j, i))
            elif (k := _after_floor(tokens, i)) is not None and k not in taken:
                out.append((k, k))  # «этаж не ниже 7», «этаж выше 5»
        elif t.text in ("го", "й") and i >= 1 and tokens[i - 1].kind == "num":
            nxt = tokens[i + 1].text if i + 1 < len(tokens) else ""
            if not nxt.startswith("этаж") and _bounds(tokens, i - 1, 0)[2] > 0 and (i - 1) not in taken:
                out.append((i - 1, i))  # «выше 5-го» без слова «этаж»
    return out


def _after_floor(tokens: list[Token], i: int) -> int | None:
    """Позиция числа в обороте «этаж [не] ниже/выше/от N»; без сравнения число не берём («этаж 2 корпуса»)."""
    k = i + 1
    if k < len(tokens) and tokens[k].text == "не":
        k += 1
    if k + 1 < len(tokens) and tokens[k].text in _CMP and tokens[k + 1].kind == "num" and tokens[k + 1].text.isdigit():
        return k + 1
    return None


def _floors(tokens: list[Token], taken: set[int]) -> tuple[int | None, int | None, set[int]]:
    lo: int | None = None
    hi: int | None = None
    used: set[int] = set()
    for j, end in _floor_refs(tokens, taken):
        n = _num(tokens, j) or 0
        a, b, extra = _bounds(tokens, j, n)
        lo = a if lo is None or (a is not None and a > lo) else lo
        hi = b if hi is None or (b is not None and b < hi) else hi
        start = max(j - extra, 0)
        if start >= 1 and tokens[start - 1].text.startswith("этаж"):
            start -= 1
        used.update(range(start, end + 1))
    high = _high_floor(tokens, taken | used)
    if high is not None:  # «на высоком этаже» без числа — с HIGH_FLOOR
        lo = max(lo or 0, HIGH_FLOOR)
        used.update(high)
    return lo, hi, used


HIGH_FLOOR = 5  # ponytail: «высокий этаж» для Барселоны (Эшампле — 6–8 этажей) = с 5-го; апгрейд — от этажности здания


def _high_floor(tokens: list[Token], taken: set[int]) -> list[int] | None:
    for i in range(len(tokens) - 1):
        if {i, i + 1} & taken:
            continue
        a, b = tokens[i].text, tokens[i + 1].text
        if (a.startswith("высок") or a in ("верхн", "верхнем", "верхний", "high", "higher")) and b.startswith(
            ("этаж", "floor")
        ):
            return [i, i + 1]
    return None


def _side_of(tokens: list[Token], i: int) -> tuple[str, int] | None:
    """(код стороны, число слов впереди, входящих в название: «юго» в «юго-запад»)."""
    t = tokens[i].text
    if t in ("юго", "северо"):
        return None
    side = _NOUN_SIDES.get(t) or next((s for stem, s in _ADJ_SIDES if t.startswith(stem)), None)
    if side is None:
        return None
    prefix = tokens[i - 1].text if i >= 1 and tokens[i - 1].text in ("юго", "северо") else ""
    if prefix:
        return _DIAGONAL.get((prefix, side), side), 1
    return side, 0


def _anchored(tokens: list[Token], i: int, adjective: bool, used: set[int]) -> list[int] | None:
    """Позиции оборота вокруг стороны света или None, если это не про окна («на западе города»)."""
    if adjective:  # «западная сторона», «юго-восточные окна»
        nxt = i + 1
        return [nxt] if nxt < len(tokens) and tokens[nxt].text.startswith(_ANCHORS) else None
    first = i - 1 if i >= 1 and tokens[i - 1].text in ("юго", "северо") else i  # «на юго-запад»
    before = tokens[first - 1].text if first >= 1 else ""
    if before in ("или", "и") and first >= 2 and first - 2 in used:  # «на запад или юг»
        return [first - 1]
    if before == "на":  # «на запад», «окна на юг»
        lead = [first - 1]
        k = first - 2
        while k >= 0 and tokens[k].text.startswith(_LEAD_WORDS):
            lead.append(k)
            k -= 1
        return lead
    return None


def _sides(tokens: list[Token], taken: set[int]) -> tuple[list[str], set[int]]:
    sides: list[str] = []
    used: set[int] = set()
    for i, t in enumerate(tokens):
        found = _side_of(tokens, i) if t.kind == "word" and i not in taken else None
        if found is None:
            continue
        side, prefix = found
        extra = _anchored(tokens, i, t.text not in _NOUN_SIDES, used)
        if extra is None or any(p in taken for p in extra):
            continue
        if side not in sides:
            sides.append(side)
        used.update([i, *extra, *([i - 1] if prefix else [])])
    return sides, used


def extract_unit_filter(tokens: list[Token], taken: set[int]) -> tuple[UnitFilter | None, set[int]]:
    """→ (фильтр или None, позиции токенов, которые он объясняет). taken — уже разобранные позиции."""
    lo, hi, floor_used = _floors(tokens, taken)
    sides, side_used = _sides(tokens, taken | floor_used)
    used = floor_used | side_used
    if lo is None and hi is None and not sides:
        return None, set()
    text = " ".join(tokens[p].text for p in sorted(used))
    return UnitFilter(floor_from=lo, floor_to=hi, sides=sides, source_text=text), used


def attach_unit_filter(parsed: ParsedQuery, text: str, tokens: list[Token]) -> ParsedQuery:
    """Ответ LLM/кассеты не знает про этаж и сторону: достраиваем детерминированно и вычищаем unmapped."""
    unit_filter, used = extract_unit_filter(tokens, set())
    if unit_filter is None:
        return parsed
    words = {tokens[p].text for p in used}
    rest = [" ".join(w for w in u.split() if w.lower() not in words) for u in parsed.unmapped]
    unmapped = [u for u in rest if any(len(w) > 2 for w in u.split())]
    return parsed.model_copy(update={"unit_filter": parsed.unit_filter or unit_filter, "unmapped": unmapped})
