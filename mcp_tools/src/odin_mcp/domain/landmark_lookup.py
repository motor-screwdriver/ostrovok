"""Произвольный ориентир из Wikidata для view.visibility: «вид на Torre Glòries» вместо трёх зашитых ориентиров.

Поиск по имени — EntitySearch через SPARQL (wikibase:mwapi), у кандидата нужны координаты (P625) и высота постройки
(P2048) или отметка вершины выше 100 м (P2044, холмы). Берётся первый кандидат в рамке Барселоны. Узнаваемая часть:
у постройки — выше 40% её высоты над землёй (как «верхушка над кварталом» у Саграды), у холма — 60 м под вершиной.
"""

import re
from dataclasses import dataclass
from typing import Any

from odin_mcp.domain.landmarks import Landmark

BBOX = (2.0, 41.28, 2.3, 41.52)  # lon_min, lat_min, lon_max, lat_max: Барселона с запасом (Тибидабо, Монжуик)
QID = re.compile(r"^Q\d+$")
HILL_DROP_M = 60.0
HILL_MIN_M = 100.0  # отметка без высоты постройки — холм, только если он выше 100 м (у Casa Batlló P2044 = 33 м: земля)
BUILDING_SHARE = 0.4
_POINT = re.compile(r"Point\(([-\d.]+) ([-\d.]+)\)")
_FIELDS = """?item wdt:P625 ?coord . OPTIONAL {{ ?item wdt:P2048 ?height }} OPTIONAL {{ ?item wdt:P2044 ?elev }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "{lang},en,es,ca". }}"""
SPARQL_SEARCH = (
    """SELECT ?item ?itemLabel ?coord ?height ?elev WHERE {{
  SERVICE wikibase:mwapi {{ bd:serviceParam wikibase:endpoint "www.wikidata.org"; wikibase:api "EntitySearch";
    mwapi:search "{name}"; mwapi:language "{lang}".
    ?item wikibase:apiOutputItem mwapi:item. ?num wikibase:apiOrdinal true. }}
  """
    + _FIELDS
    + "\n}} ORDER BY ?num LIMIT 25"
)
SPARQL_QID = (
    "SELECT ?item ?itemLabel ?coord ?height ?elev WHERE {{\n  VALUES ?item {{ wd:{qid} }}\n  " + _FIELDS + "\n}}"
)


@dataclass(frozen=True)
class Candidate:
    qid: str
    label: str
    lat: float
    lon: float
    height_m: float | None
    elevation_m: float | None


def sparql_literal(text: str) -> str:
    """Имя для строкового литерала SPARQL: без кавычек, обратных слэшей и переводов строк."""
    return re.sub(r"[\"\\\n\r]", " ", text).strip()[:80]


def _num(b: dict[str, Any], key: str) -> float | None:
    raw = (b.get(key) or {}).get("value")
    try:
        return float(raw) if raw is not None else None
    except ValueError:
        return None


def parse_candidates(data: Any) -> list[Candidate]:
    """Строки SPARQL → кандидаты по порядку поиска; у сущности с несколькими высотами — наибольшая."""
    bindings = ((data or {}).get("results") or {}).get("bindings") if isinstance(data, dict) else None
    if bindings is None:
        raise ValueError("Wikidata: нет results.bindings")
    out: dict[str, Candidate] = {}
    for b in bindings:
        qid = str((b.get("item") or {}).get("value") or "").rsplit("/", 1)[-1]
        m = _POINT.search(str((b.get("coord") or {}).get("value") or ""))
        if not QID.match(qid) or not m:
            continue
        prev = out.get(qid)
        height = max(filter(None, (_num(b, "height"), prev.height_m if prev else None)), default=None)
        elev = _num(b, "elev") if prev is None or prev.elevation_m is None else prev.elevation_m
        label = str((b.get("itemLabel") or {}).get("value") or qid)
        out[qid] = Candidate(qid, label, float(m.group(2)), float(m.group(1)), height, elev)
    return list(out.values())


def in_region(c: Candidate) -> bool:
    lon0, lat0, lon1, lat1 = BBOX
    tall = (c.height_m or 0) > 0 or (c.elevation_m or 0) >= HILL_MIN_M
    return lon0 <= c.lon <= lon1 and lat0 <= c.lat <= lat1 and tall


def pick(cands: list[Candidate]) -> Candidate | None:
    return next((c for c in cands if in_region(c)), None)


def to_landmark(c: Candidate, ground_m: float) -> Landmark:
    """Постройка: вершина = земля + высота, узнаваемая часть — выше 40% высоты; холм: 60 м под отметкой вершины."""
    if c.height_m is not None and c.height_m > 0:
        base = c.elevation_m if c.elevation_m is not None else ground_m
        return Landmark(c.qid, c.qid, c.lat, c.lon, base + c.height_m, base + BUILDING_SHARE * c.height_m)
    top = c.elevation_m or ground_m
    return Landmark(c.qid, c.qid, c.lat, c.lon, top, top - HILL_DROP_M)
