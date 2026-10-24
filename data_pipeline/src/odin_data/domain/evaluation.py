"""Метрики качества: сравнение вычисленных значений признаков с разметкой, раздельно по происхождению метки.

Точность считается только по независимым меткам (origin = independent). Остальные виды меток — не точность,
а согласованность конвейера с тем же источником (same_source), с эвристикой (estimate) или с симуляцией (synthetic).
"""

import math
from dataclasses import dataclass
from typing import Any

from odin_data.domain.labels import ORIGINS

ESTIMATE_REL_TOLERANCE = 0.2  # разброс самой оценки «по прямой × коэффициент обхода» (p10–p90 ≈ 0.85–1.19)
INDEPENDENT_INT_SLACK = 1.0  # независимые источники считают этажи по-разному (мезонин, цоколь): допуск ±1 этаж
WILSON_Z = 1.96


@dataclass(frozen=True)
class Item:
    feature: str
    verified: bool  # метка из официального источника (needs_human_check = false)
    truth: str
    value: Any  # None — значения нет
    status: str | None  # known | unknown | conflict | stale | None (строки в feature_values нет)
    tolerance: float = 0.0
    origin: str = "same_source"  # independent | same_source | estimate | synthetic


def parse_truth(text: str) -> bool | float | str:
    if text in {"true", "false"}:
        return text == "true"
    try:
        return float(text)
    except ValueError:
        return text


def is_correct(item: Item) -> bool:
    truth, value = parse_truth(item.truth), item.value
    if isinstance(truth, bool) or isinstance(value, bool):
        return bool(truth == value)
    if isinstance(truth, float) and isinstance(value, int | float):
        tol = item.tolerance if item.verified else max(item.tolerance, ESTIMATE_REL_TOLERANCE * abs(truth))
        if item.origin == "independent" and truth.is_integer():
            tol = max(tol, INDEPENDENT_INT_SLACK)
        return abs(truth - value) <= tol
    return str(truth) == str(value)


def _ratio(num: int, den: int) -> float:
    return round(num / den, 4) if den else 0.0


def wilson(correct: int, covered: int) -> tuple[float, float]:
    """95% доверительный интервал доли (Уилсон): при малой выборке показывает, как мало можно утверждать."""
    if not covered:
        return 0.0, 1.0
    p, z2 = correct / covered, WILSON_Z**2
    centre = (p + z2 / (2 * covered)) / (1 + z2 / covered)
    half = WILSON_Z * math.sqrt(p * (1 - p) / covered + z2 / (4 * covered**2)) / (1 + z2 / covered)
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


@dataclass(frozen=True)
class Metrics:
    labels: int
    covered: int
    correct: int
    conflicts: int
    questions: int
    hotels: int
    features: int
    pairs: int = 0  # все пары юнит × признак в feature_values (знаменатель доли вопросов)

    @property
    def coverage(self) -> float:
        return _ratio(self.covered, self.labels)

    @property
    def accuracy(self) -> float:
        return _ratio(self.correct, self.covered)

    @property
    def interval(self) -> tuple[float, float]:
        return wilson(self.correct, self.covered)

    @property
    def conflict_share(self) -> float:
        return _ratio(self.conflicts, self.covered)

    @property
    def question_share(self) -> float:
        return _ratio(self.questions, self.pairs or self.hotels * self.features)


def compute(items: list[Item], questions: int, hotels: int, pairs: int = 0) -> Metrics:
    covered = [i for i in items if i.status in {"known", "conflict", "stale"} and i.value is not None]
    return Metrics(
        len(items), len(covered), sum(1 for i in covered if is_correct(i)),
        sum(1 for i in items if i.status == "conflict"), questions, hotels, len({i.feature for i in items}), pairs,
    )  # fmt: skip


def by_origin(items: list[Item]) -> dict[str, Metrics]:
    """Метрики по каждому виду происхождения (виды без меток тоже присутствуют, с нулями)."""
    return {o: compute([i for i in items if i.origin == o], 0, 0) for o in ORIGINS}


def per_feature(items: list[Item]) -> dict[tuple[str, str], Metrics]:
    keys = sorted({(i.feature, i.origin) for i in items})
    return {k: compute([i for i in items if (i.feature, i.origin) == k], 0, 0) for k in keys}
