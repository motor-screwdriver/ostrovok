"""Классификация объектов OSM в kind таблицы osm_features (одна запись — один kind).

Порядок проверки важен: побережье > пляж > вода > парк > ж/д линия > дорога > POI > дерево > здание > landuse.
POI раньше здания: отель/музей, нарисованный контуром здания, нужен как POI (здания отдельно грузятся
в таблицу buildings).
"""

from collections.abc import Mapping

POI_KEYS = (
    "amenity", "shop", "tourism", "leisure", "craft", "office", "healthcare", "historic", "sport",
    "emergency", "public_transport",
)  # fmt: skip
RAIL_LINES = frozenset({"rail", "light_rail", "subway", "tram", "narrow_gauge", "funicular", "monorail"})
RAIL_POI = frozenset({"station", "halt", "tram_stop", "subway_entrance", "platform"})
WATER_NATURAL = frozenset({"water", "bay", "strait"})
WATER_WAYS = frozenset({"river", "stream", "canal", "riverbank", "dock"})
PARKS = frozenset({"park", "garden", "nature_reserve", "dog_park"})
LINEAR_KEYS = ("highway", "railway", "barrier", "waterway")


def classify(  # noqa: C901, PLR0911
    tags: Mapping[str, str], shape: str
) -> str | None:
    """shape: point | line | area."""
    natural, leisure = tags.get("natural"), tags.get("leisure")
    if natural == "coastline":
        return "coastline"
    if natural == "beach":
        return "beach"
    if natural in WATER_NATURAL or tags.get("waterway") in WATER_WAYS or tags.get("landuse") in {"reservoir", "basin"}:
        return "water"
    if leisure in PARKS or tags.get("landuse") == "recreation_ground":
        return "park"
    railway = tags.get("railway")
    if railway in RAIL_LINES and shape == "line":
        return "railway"
    if "highway" in tags and shape == "line":
        return "road"
    if railway in RAIL_POI or tags.get("highway") == "bus_stop" or any(k in tags for k in POI_KEYS):
        return "poi"
    if natural == "tree" and shape == "point":
        return "tree"  # деревья OSM — вход green_shade (tags natural=tree); отдельный kind, чтобы не мешать POI
    if "building" in tags and shape == "area":
        return "building"
    if ("landuse" in tags or natural in {"wood", "scrub", "grassland", "heath", "sand"}) and shape == "area":
        return "landuse"
    return None


def is_area_way(tags: Mapping[str, str]) -> bool:
    """Замкнутая линия — площадной объект? (иначе это кольцевая дорога, забор, береговая линия)."""
    if tags.get("area") == "yes":
        return True
    if tags.get("area") == "no" or tags.get("natural") == "coastline":
        return False
    return not any(k in tags for k in LINEAR_KEYS) or tags.get("waterway") == "riverbank"
