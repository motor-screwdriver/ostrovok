"""Ориентир для view.visibility: код из трёх зашитых, иначе Wikidata — QID («Q336246») или имя («Torre Glòries»)."""

import math
import re
from dataclasses import dataclass
from typing import Any

import numpy as np

from odin_mcp.application.ports import Deps
from odin_mcp.domain import landmark_lookup as ll
from odin_mcp.domain.analysis import KM_PER_DEG
from odin_mcp.domain.landmarks import LANDMARKS, Landmark
from odin_mcp.domain.model import ToolFailure, UnitContext
from odin_mcp.domain.viewshed import Surface

WIKIDATA = "https://query.wikidata.org/sparql"
DAY = 86400.0
CYRILLIC = re.compile(r"[а-яё]", re.IGNORECASE)
RING_M = (60.0, 150.0)  # земля под ориентиром — нижние 10% DSM в кольце вокруг (улицы, а не крыши)


@dataclass(frozen=True)
class Resolved:
    landmark: Landmark
    evidence: dict[str, Any]


def _ground(s: Surface, u: UnitContext, lat: float, lon: float) -> float | None:
    """# ponytail: высота земли по DSM вокруг ориентира (нет DTM в окне); апгрейд — DTM из Copernicus как слой."""
    dx = (lon - u.lon) * KM_PER_DEG * math.cos(math.radians(u.lat))
    dy = (lat - u.lat) * KM_PER_DEG
    angles = np.radians(np.arange(0.0, 360.0, 7.5))
    radii = np.array(RING_M)
    xs = (u.x + dx + np.outer(radii, np.sin(angles))).ravel()
    ys = (u.y + dy + np.outer(radii, np.cos(angles))).ravel()
    h, _ = s.sample(xs, ys)
    return float(np.nanpercentile(h, 10)) if np.isfinite(h).any() else None


async def _candidate(d: Deps, name: str) -> tuple[ll.Candidate, str]:
    if ll.QID.match(name):
        query = ll.SPARQL_QID.format(qid=name, lang="en")
    else:
        lang = "ru" if CYRILLIC.search(name) else "en"
        query = ll.SPARQL_SEARCH.format(name=ll.sparql_literal(name), lang=lang)
    got = await d.sources.get_json("wikidata", WIKIDATA, {"query": query, "format": "json"}, ttl_s=30 * DAY)
    try:
        found = ll.pick(ll.parse_candidates(got.data))
    except ValueError as exc:
        raise ToolFailure("source_unavailable", str(exc)) from exc
    if found is None:
        raise ToolFailure(
            "invalid_input", f"ориентир «{ll.sparql_literal(name)}» не найден в Wikidata с высотой в Барселоне"
        )
    return found, got.version


async def resolve(d: Deps, u: UnitContext, s: Surface, raw: Any) -> Resolved:
    name = str(raw or "").strip()
    if name in LANDMARKS:
        lm = LANDMARKS[name]
        return Resolved(lm, {"landmark": name, "landmark_qid": lm.qid, "landmark_lat": lm.lat, "landmark_lon": lm.lon})
    if not name:
        raise ToolFailure("invalid_input", f"landmark: один из {sorted(LANDMARKS)}, QID Wikidata или название")
    c, version = await _candidate(d, name)
    ground = _ground(s, u, c.lat, c.lon)
    if ground is None and c.height_m:
        raise ToolFailure("out_of_region", "ориентир вне окна растра высот (дальше 5 км от отеля)")
    lm = ll.to_landmark(c, ground or 0.0)
    evidence = {"landmark": c.label, "landmark_qid": c.qid, "landmark_lat": c.lat, "landmark_lon": c.lon,
                "landmark_top_m": round(lm.top_m, 1), "wikidata_version": version}  # fmt: skip
    return Resolved(lm, evidence)
