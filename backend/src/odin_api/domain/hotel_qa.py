"""Вопрос гостя об отеле без LLM: детерминированный подбор фактов по словам вопроса.

Фолбэк чата «агент по отелю»: живёт без ключа (LLM_MODE=replay) и на отказах LLM.
Совпадение то же, что в поиске (qu_text.Token): стемы, опечатки, перестановки букв.
"""

from typing import Any

from odin_api.domain.labels import format_value
from odin_api.domain.qu_text import tokenize

Json = dict[str, Any]

STOP = {
    "есть", "нет", "про", "отель", "отеле", "отеля", "какой", "какая", "какие", "сколько", "где",
    "как", "можно", "будет", "или", "чем", "что", "нужно", "хочу", "нужен", "хорошо", "правда",
    "скажите", "у", "в", "на", "с", "и", "а", "о",
}  # fmt: skip


def matched_facts(question: str, facts: list[Json]) -> list[Json]:
    """Факты, чьё название или код пересекается со словами вопроса («тихо» → «тихая сторона»)."""
    asked = [t for t in tokenize(question) if t.kind == "word" and t.text not in STOP and len(t.text) >= 3]
    if not asked:
        return []
    out = []
    for f in facts:
        hay = [t for t in tokenize(f"{f['title']} {f['feature_code'].replace('_', ' ')}") if t.kind == "word"]
        if any(q.matches(h) for q in asked for h in hay):
            out.append(f)
    return out


def fallback_answer(question: str, facts: list[Json]) -> tuple[str, list[Json]]:
    """Ответ по сохранённым данным: перечисляем значения или честно говорим, что данных нет."""
    found = matched_facts(question, facts)
    if found:
        parts = [
            f"{f['title']}: {format_value(f.get('value'), f.get('value_unit'))}"
            + (f" ({f['unit_label']})" if f.get("unit_label") else "")
            for f in found[:4]
        ]
        return "По сохранённым данным — " + "; ".join(parts) + ".", found
    known = [f for f in facts if f.get("value") is not None][:3]
    hint = ", ".join(f["title"] for f in known) if known else "пока ничего"
    return f"Про это данных по отелю нет. Известно про: {hint}.", []
