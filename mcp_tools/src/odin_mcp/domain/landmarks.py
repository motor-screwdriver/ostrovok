"""Ориентиры для view.visibility(target=landmark). Координаты и высоты — Wikidata.

top_m/base_m — высоты над уровнем моря верхней точки и нижней границы «узнаваемой» части
(видна только верхушка над кварталом — это уже вид на ориентир).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Landmark:
    code: str
    qid: str
    lat: float
    lon: float
    top_m: float
    base_m: float


LANDMARKS: dict[str, Landmark] = {
    # Q48435: P625 41.40369 2.17433, P2048 высота 172.5 м; земля ~40 м н.у.м. → вершина 212.5;
    # узнаваемая часть — башни выше ~60 м над землёй.
    "sagrada_familia": Landmark("sagrada_familia", "Q48435", 41.40369, 2.17433, 212.5, 100.0),
    # Q1122701: вершина горы Монжуик 177.7 м н.у.м. (P2044), склон виден от ~120 м.
    "montjuic": Landmark("montjuic", "Q1122701", 41.364167, 2.158056, 178.0, 120.0),
    # Q658271: Тибидабо 512 м н.у.м. (P2044) + храм Святого Сердца (~60 м) → ~570.
    "tibidabo": Landmark("tibidabo", "Q658271", 41.4225, 2.118611, 570.0, 420.0),
}
