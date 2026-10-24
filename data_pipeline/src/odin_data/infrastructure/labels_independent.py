"""Независимые метки (origin = independent): источник, которого система не использует для значения признака.

Сейчас это этажность по Wikidata P1101 (система берёт этажи из Catastro и OSM). Звёзды из OSM/Open Data BCN
независимыми не считаем: система сверяет реестр именно с тегом OSM stars, а список BCN построен по тому же реестру.
"""

from typing import Any

import psycopg

from odin_data.infrastructure.wikidata import building_facts

SOURCE = "wikidata_p1101"


def build_rows(conn: psycopg.Connection[Any], facts: dict[str, dict[str, float]]) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT h.id, l.raw->'tags'->>'wikidata' FROM hotels h JOIN hotel_source_links l "
        "ON l.hotel_id = h.id AND l.source = 'osm' WHERE l.raw->'tags' ? 'wikidata' ORDER BY h.id"
    ).fetchall()
    return [
        (hid, "hotel", "floors", int(facts[q]["floors"]), SOURCE, False)
        for hid, q in rows
        if "floors" in facts.get(q, {})
    ]


def wikidata_ids(conn: psycopg.Connection[Any]) -> list[str]:
    rows = conn.execute(
        "SELECT DISTINCT l.raw->'tags'->>'wikidata' FROM hotel_source_links l "
        "WHERE l.source = 'osm' AND l.raw->'tags' ? 'wikidata'"
    ).fetchall()
    return [r[0] for r in rows if r[0]]


def load(conn: psycopg.Connection[Any], cache: Any) -> list[tuple[Any, ...]]:
    return build_rows(conn, building_facts(wikidata_ids(conn), cache))
