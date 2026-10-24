"""Чистка выдуманных симулятором ответов: отбор (чистая логика). SQL — в infrastructure/purge.py."""

from collections.abc import Iterable
from dataclasses import dataclass

from odin_agents.application.ports import TruthPort


@dataclass(frozen=True)
class SimAnswer:
    """Вопрос, на который отвечал симулятор."""

    question_id: str
    hotel_id: str
    unit_id: str | None
    feature_code: str
    side: str  # «hotel» или сторона фасада — ключ разметки


def unit_side(level: str | None, facade_side: str | None) -> str:
    return facade_side if level == "facade" and facade_side else "hotel"


def invented(answers: Iterable[SimAnswer], truth: TruthPort) -> list[SimAnswer]:
    """Ответы без строки в разметке: симулятор сочинил их сам (как раньше делал plausible_truth)."""
    out = []
    for a in answers:
        has, value = truth.truth(a.hotel_id, a.side, a.feature_code)
        if not has or value is None:
            out.append(a)
    return out
