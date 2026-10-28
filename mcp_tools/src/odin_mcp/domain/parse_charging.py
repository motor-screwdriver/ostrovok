"""Open Charge Map (/v3/poi): зарядки для электромобилей рядом — второй источник к тегам OSM amenity=charging_station.

Статус точки — StatusTypeID справочника OCM: 100 «не работает», 150 «планируется», 200 «удалена» не считаются,
неизвестный (0/нет поля) и рабочие (10/20/50/75) — считаются: данные краудсорсинговые, статус часто не заполнен.
"""

import math
from dataclasses import dataclass
from typing import Any

NOT_WORKING = frozenset({100, 150, 200})
M_PER_DEG = 111_320.0


@dataclass(frozen=True)
class Charger:
    distance_m: float
    name: str | None
    points: int | None


def _distance_m(lat: float, lon: float, lat2: float, lon2: float) -> float:
    dx = (lon2 - lon) * M_PER_DEG * math.cos(math.radians(lat))
    return math.hypot(dx, (lat2 - lat) * M_PER_DEG)


def parse_chargers(data: Any, lat: float, lon: float, radius_m: float) -> list[Charger]:
    """Рабочие точки в радиусе, ближайшие первыми. Не список — сбой источника (ValueError)."""
    if not isinstance(data, list):
        raise ValueError("Open Charge Map: ожидался список точек")
    out = []
    for poi in data:
        addr = poi.get("AddressInfo") if isinstance(poi, dict) else None
        if not isinstance(addr, dict) or poi.get("StatusTypeID") in NOT_WORKING:
            continue
        plat, plon = addr.get("Latitude"), addr.get("Longitude")
        if not isinstance(plat, int | float) or not isinstance(plon, int | float):
            continue
        dist = _distance_m(lat, lon, float(plat), float(plon))
        if dist <= radius_m:
            points = poi.get("NumberOfPoints")
            out.append(Charger(round(dist, 1), addr.get("Title"), points if isinstance(points, int) else None))
    return sorted(out, key=lambda c: c.distance_m)
