"""Европейский индекс качества воздуха (EAQI, EEA) из концентраций, мкг/м³.

Границы категорий — часовые пороги EEA (good, fair, moderate, poor, very poor, extremely poor).
Индекс — шкала Open-Meteo/CAMS: каждая категория линейно занимает 20 пунктов (0–20 good, …,
80–100 very poor, >100 extremely poor), итог — максимум по загрязнителям. Extremely poor в контракте
нет — отдаём very_poor с индексом > 100.
"""

from typing import Literal

Category = Literal["good", "fair", "moderate", "poor", "very_poor"]
CATEGORIES: tuple[Category, ...] = ("good", "fair", "moderate", "poor", "very_poor", "very_poor")
BANDS: dict[str, tuple[float, ...]] = {
    "pm25": (0, 10, 20, 25, 50, 75, 800),
    "pm10": (0, 20, 40, 50, 100, 150, 1200),
    "no2": (0, 40, 90, 120, 230, 340, 1000),
    "o3": (0, 50, 100, 130, 240, 380, 800),
    "so2": (0, 100, 200, 350, 500, 750, 1250),
}
MAX_INDEX = 500.0


def pollutant_index(pollutant: str, value: float) -> float:
    edges = BANDS[pollutant]
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        if value < hi:
            return 20.0 * i + 20.0 * (max(value, 0.0) - lo) / (hi - lo)
    return MAX_INDEX


def category_of(index: float) -> Category:
    return CATEGORIES[min(int(index // 20), 5)]


def eaqi(concentrations: dict[str, float | None]) -> tuple[float, Category] | None:
    """(индекс, категория) по известным загрязнителям; None — нет ни одного значения."""
    idx = [pollutant_index(p, v) for p, v in concentrations.items() if v is not None and p in BANDS]
    if not idx:
        return None
    worst = min(max(idx), MAX_INDEX)
    return round(worst, 1), category_of(worst)  # категория по неокруглённому индексу: 19.98 — ещё good
