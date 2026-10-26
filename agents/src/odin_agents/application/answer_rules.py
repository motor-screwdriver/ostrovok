"""Детерминированный разбор свободного ответа отельера по полям ask_hotelier.fields (фолбэк без LLM).

# ponytail: регулярки покрывают частые формы ответа (да/нет/не знаю, «до 8 кг», «15 € в сутки», виды
# животных, «с 5-го этажа», «номера 501–510»). Сложные ответы разбирает LLM; без неё — understood=false.
"""

import re
from collections.abc import Sequence
from typing import Any

from odin_common.llm import normalize_text

NUM = r"(\d+(?:[.,]\d+)?)"
VAGUE = re.compile(
    r"не знаю|не уверен|затрудняюсь|сложно сказать|трудно сказать|смотря|зависит|уточн|понятия не имею|"
    r"возможн|вероятн|может быть|наверное|как когда|по-разному"
)
NO_START = re.compile(r"^(нет|неа|no|нельзя|никак|к сожалению)\b")
YES_START = re.compile(r"^(да|ага|конечно|разумеется|yes|безусловно|естественно)\b")
NO_ANY = re.compile(
    r"\bне (принима|разреш|допуска|пуска|видн|получится|можем|бывает)|\bнельзя\b|\bзапрещ|\bнет\b|\bникаких\b"
)
YES_ANY = re.compile(r"\bможно\b|\bпринимаем\b|\bразреш|\bвидн[оы]\b|\bесть\b|\bпускаем\b|\bприветствуем\b")
QUIET_YES = re.compile(r"\bтих|\bспокойн|\bне слышно\b|\bшумоизоляц|\bво двор")
QUIET_NO = re.compile(r"\bшумн|\bшум\b|(?<!не )\bслышно\b|\bгромко\b|\bмашины\b")
SPECIES = {
    "dog": r"собак|пс[ыа]|пёс|пес\b|щен",
    "cat": r"кош|кот",
    "bird": r"птиц|попуга",
    "rodent": r"хомяк|кролик|грызун",
}
WEIGHT = re.compile(NUM + r"\s*(?:кг|килограм|kg)")
PRICE = re.compile(NUM + r"\s*(?:€|евро|eur)|€\s*" + NUM)
FLOOR = re.compile(
    r"(?:с|от|начиная с)\s*" + r"(\d+)" + r"\s*-?\s*(?:го|ого|й|ый|м)?\s*этаж|(\d+)\s*-?\s*(?:го|й|ый|м)?\s*этаж"
)
ROOMS = re.compile(r"\b(\d{2,4})\s*(?:[-–—]|до|по)\s*(\d{2,4})\b")
FIRST_NUM = re.compile(NUM)


def _num(raw: str) -> float | int:
    x = float(raw.replace(",", "."))
    return int(x) if x.is_integer() else x


CLAUSE = re.compile(r"[,;.!?—]| но | а | зато | однако | хотя ")
GENERIC = {"отель", "отеле", "отеля", "номер", "номере", "номера", "наличие", "услуга", "есть", "рядом"}


def _topic_stems(topic: Sequence[str]) -> set[str]:
    """Основы значимых слов названия/синонимов признака («бассейн», «саун»); общие слова отеля не считаются."""
    words = (w for t in topic for w in re.findall(r"\w+", normalize_text(t).replace("ё", "е")))
    return {w[: max(4, len(w) - 2)] for w in words if len(w) > 3 and w not in GENERIC}


def _topic_clauses(text: str, topic: Sequence[str]) -> str:
    """Части фразы, где говорится о спрашиваемом признаке («бассейн есть, сауны нет» про сауну → «сауны нет»)."""
    stems = _topic_stems(topic)
    if not stems:
        return ""
    parts = [c for c in CLAUSE.split(text) if any(w.startswith(tuple(stems)) for w in re.findall(r"\w+", c))]
    return ", ".join(parts)


def _verdict(text: str) -> bool | None:
    if YES_START.search(text):
        return None if NO_ANY.search(text) else True
    if NO_START.search(text) or NO_ANY.search(text):
        return False
    return True if YES_ANY.search(text) else None


def yes_no(text: str, quiet: bool = False, topic: Sequence[str] = ()) -> bool | None:
    """topic — названия признака: отрицание при другом объекте («сауны нет» про бассейн) не даёт «нет»."""
    if quiet:
        if QUIET_YES.search(text):
            return True
        if QUIET_NO.search(text):
            return False
    if YES_START.search(text) and NO_ANY.search(text) and len([c for c in CLAUSE.split(text) if c.strip()]) <= 2:
        return None
    scoped = _topic_clauses(text, topic)
    verdict = _verdict(scoped) if scoped else None
    return verdict if verdict is not None else _verdict(text)


def _number_field(name: str, kind: str, text: str) -> Any:
    if "weight" in name or "kg" in name:
        m = WEIGHT.search(text)
        return _num(m.group(1)) if m else None
    if any(k in name for k in ("fee", "price", "eur", "cost")):
        m = PRICE.search(text)
        return _num(m.group(1) or m.group(2)) if m else None
    if "floor" in name:
        m = FLOOR.search(text)
        return int(m.group(1) or m.group(2)) if m else None
    m = FIRST_NUM.search(text)
    if not m:
        return None
    n = _num(m.group(1))
    return int(n) if kind == "integer" else n


def _qualified_bool(name: str, text: str) -> bool | None:
    positive = {"free": r"бесплат", "private": r"собствен", "included": r"включ[её]н"}[name]
    negative = {"free": r"платн", "private": r"обществен", "included": r"не включ[её]н"}[name]
    if re.search(positive, text):
        return not bool(re.search(r"не\s+" + positive, text))
    return False if re.search(negative, text) else None


def _field(name: str, kind: str, text: str, raw: str, topic: Sequence[str] = ()) -> Any:
    if kind == "boolean":
        if name in {"free", "private", "included"}:
            return _qualified_bool(name, text)
        return yes_no(text, quiet="quiet" in name, topic=topic)
    if kind in ("number", "integer"):
        return _number_field(name, kind, text)
    if kind.startswith("list"):
        found = [k for k, rx in SPECIES.items() if re.search(rx, text)]
        return found or None
    if "room" in name:
        m = ROOMS.search(text)
        return f"{m.group(1)}-{m.group(2)}" if m else None
    return raw.strip()[:300] or None


def parse_answer(text: str, fields: dict[str, str], value_field: str, topic: Sequence[str] = ()) -> dict[str, Any]:
    """→ {understood, value, details, fields, note}. «Не знаю» и ответ не по теме → understood=false."""
    norm = normalize_text(text).replace("ё", "е")
    got = {name: _field(name, kind, norm, text, topic) for name, kind in fields.items()}
    vague = bool(VAGUE.search(norm)) and not (YES_START.search(norm) or NO_START.search(norm))
    informative = [k for k, v in got.items() if v is not None and fields[k] not in ("string",)]
    if fields.get(value_field) == "boolean" and got.get(value_field) is None and len(informative) > 0:
        got[value_field] = True  # «только кошек до 5 кг» — по сути «да»
    uncertain = bool(re.search(r"возможн|вероятн|наверное|может быть|не уверен", norm))
    value = None if vague or uncertain else got.get(value_field)
    details = {k: v for k, v in got.items() if k != value_field and v is not None and fields[k] != "string"}
    return {
        "understood": value is not None,
        "value": value,
        "details": details if value is not None else {},
        "fields": got,
        "note": "расплывчатый ответ" if vague else ("" if value is not None else "ответ не по теме вопроса"),
    }
