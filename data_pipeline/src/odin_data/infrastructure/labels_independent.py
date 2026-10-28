"""Независимые метки (origin = independent): источник, которого система не использует для значения признака.

Этажность по Wikidata P1101 (система берёт этажи из Catastro и OSM) и карточки Островка: звёзды, удобства,
категории номеров (domain/ostrovok_labels.py; Островок системе даёт только фото). Звёзды из OSM/Open Data BCN
независимыми не считаем: система сверяет реестр именно с тегом OSM stars, а список BCN построен по тому же реестру.
"""

from concurrent.futures import ThreadPoolExecutor
from typing import Any

import psycopg

from odin_data.domain import ostrovok_labels
from odin_data.infrastructure import ostrovok
from odin_data.infrastructure.http import SourceUnavailable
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


def cards(conn: psycopg.Connection[Any], cache: Any) -> list[tuple[Any, ostrovok.Facts]]:
    """(hotel_id, карточка Островка) отелей выдачи; карточки кэшируются в cache/ostrovok."""
    hotels = conn.execute(
        "SELECT h.id, h.name, h.address FROM hotels h WHERE NOT EXISTS (SELECT 1 FROM hotel_source_links l "
        "WHERE l.hotel_id = h.id AND l.raw ? 'exclude') ORDER BY h.id"
    ).fetchall()

    def one(h: tuple[Any, ...]) -> ostrovok.Facts | None:
        try:
            return ostrovok.facts(h[1], h[2], cache / "ostrovok")
        except SourceUnavailable:
            return None

    with ThreadPoolExecutor(2) as pool:  # больше — Островок отвечает 429
        return [(h[0], f) for h, f in zip(hotels, pool.map(one, hotels), strict=True) if f]


def card_rows(conn: psycopg.Connection[Any], cache: Any) -> list[tuple[Any, ...]]:
    return [
        (hid, unit, code, value, ostrovok_labels.SOURCE, False)
        for hid, f in cards(conn, cache)
        for unit, code, value in ostrovok_labels.labels(f.stars, f.amenities, f.rooms)
    ]


def load(conn: psycopg.Connection[Any], cache: Any) -> list[tuple[Any, ...]]:
    return build_rows(conn, building_facts(wikidata_ids(conn), cache)) + card_rows(conn, cache)
