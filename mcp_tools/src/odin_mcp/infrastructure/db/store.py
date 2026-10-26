"""PgStore: реализация порта Store поверх общей БД (PostGIS, EPSG:25831)."""

import json
from typing import Any

from odin_common.catalog import FeatureSpec
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from odin_mcp.application.ports import Filter
from odin_mcp.domain.model import Feature, UnitContext
from odin_mcp.infrastructure.db.filters import POINT, compile_filter
from odin_mcp.infrastructure.db.units import load_unit

MAJOR_ROADS = ("motorway", "trunk", "primary", "secondary")
HOTEL_TOURISM = ("hotel", "hostel", "guest_house", "apartment", "motel")
# Пайплайн пишет версию OSM как osm_cataluna (старые загрузки — osm): читаем оба имени, новое предпочтительнее
SOURCE_ALIASES = {"osm": ("osm_cataluna", "osm")}
# Источник шума только на поверхности: метро и Rodalies в тоннелях (379 из 1563 участков рельсов) и крытые
# участки магистралей окна не слышат — без фильтра «рядом ж/д» получали 28 отелей вместо 4.
ON_SURFACE = "COALESCE(tags ->> 'tunnel', 'no') = 'no' AND COALESCE(tags ->> 'covered', 'no') = 'no'"


def _feature(r: Any) -> Feature:
    return Feature(str(r.id), r.name, dict(r.tags or {}), float(r.dist), float(r.lat), float(r.lon), r.kind)


class PgStore:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def _rows(self, sql: str, params: dict[str, Any]) -> list[Any]:
        async with self.engine.connect() as conn:
            return list((await conn.execute(text(sql), params)).all())

    async def _one(self, sql: str, params: dict[str, Any]) -> Any | None:
        rows = await self._rows(sql, params)
        return rows[0] if rows else None

    async def check(self) -> bool:
        try:
            await self._rows("SELECT 1", {})
        except Exception:
            return False
        return True

    async def unit(self, unit_id: str) -> UnitContext:
        async with self.engine.connect() as conn:
            return await load_unit(conn, unit_id)

    async def load_feature_spec(self, code: str) -> FeatureSpec | None:
        row = await self._one("SELECT spec FROM features WHERE code = :code", {"code": code})
        return FeatureSpec.model_validate(row.spec) if row else None

    async def source_version(self, *sources: str) -> str:
        names = [n for s in sources for n in SOURCE_ALIASES.get(s, (s,))]
        rows = await self._rows(
            "SELECT source, version FROM source_versions WHERE source = ANY(CAST(:s AS text[]))", {"s": names}
        )
        found = {r.source: r.version for r in rows}
        return next((found[n] for n in names if n in found), "unknown")

    async def features(self, flt: Filter, x: float, y: float, radius_m: float, limit: int = 1) -> list[Feature]:
        lay = compile_filter(flt)
        sql = f"""
SELECT {lay.id_sql} AS id, {lay.name_sql} AS name, {lay.tags_sql} AS tags, {lay.kind_sql} AS kind,
       ST_Distance(t.geom, {POINT}) AS dist,
       ST_Y(ST_Transform(ST_ClosestPoint(t.geom, {POINT}), 4326)) AS lat,
       ST_X(ST_Transform(ST_ClosestPoint(t.geom, {POINT}), 4326)) AS lon
FROM {lay.table} t
WHERE ST_DWithin(t.geom, {POINT}, :r) AND {lay.where_sql}
ORDER BY t.geom <-> {POINT} LIMIT :n"""
        return [_feature(r) for r in await self._rows(sql, {**lay.params, "x": x, "y": y, "r": radius_m, "n": limit})]

    async def count(self, flt: Filter, x: float, y: float, radius_m: float) -> int:
        lay = compile_filter(flt)
        sql = f"SELECT count(*) AS n FROM {lay.table} t WHERE ST_DWithin(t.geom, {POINT}, :r) AND {lay.where_sql}"
        return int((await self._rows(sql, {**lay.params, "x": x, "y": y, "r": radius_m}))[0].n)

    async def dataset_size(self, flt: Filter) -> int:
        lay = compile_filter(flt)
        return int(
            (await self._rows(f"SELECT count(*) AS n FROM {lay.table} t WHERE {lay.where_sql}", lay.params))[0].n
        )

    async def zone(self, flt: Filter, x: float, y: float) -> tuple[str | None, str | None] | None:
        if flt.get("layer") == "district":
            sql = f"SELECT name, code FROM districts WHERE kind = :kind AND ST_Contains(geom, {POINT}) LIMIT 1"
            row = await self._one(sql, {"kind": flt.get("kind", "neighbourhood"), "x": x, "y": y})
            return (row.name, row.code) if row else None
        lay = compile_filter(flt)
        sql = (
            f"SELECT {lay.name_sql} AS name, {lay.id_sql} AS code FROM {lay.table} t "
            f"WHERE ST_Contains(t.geom, {POINT}) AND {lay.where_sql} LIMIT 1"
        )
        row = await self._one(sql, {**lay.params, "x": x, "y": y})
        return (row.name, str(row.code)) if row else None

    async def noise_facade(
        self, x: float, y: float, layer: str, period: str, max_m: float
    ) -> tuple[float | None, str | None, float] | None:
        sql = f"""SELECT db_value, db_range, ST_Distance(geom, {POINT}) AS d FROM noise_facades
WHERE layer = :l AND period = :p AND ST_DWithin(geom, {POINT}, :m) ORDER BY geom <-> {POINT} LIMIT 1"""
        row = await self._one(sql, {"l": layer, "p": period, "m": max_m, "x": x, "y": y})
        return (row.db_value, row.db_range, float(row.d)) if row else None

    async def road_context(self, x: float, y: float) -> dict[str, Any]:
        p = {"x": x, "y": y}
        road = await self._one(
            f"""SELECT replace(tags ->> 'highway', '_link', '') AS hw, ST_Distance(geom, {POINT}) AS d,
       ST_X(ST_ClosestPoint(geom, {POINT})) AS rx, ST_Y(ST_ClosestPoint(geom, {POINT})) AS ry
FROM osm_features WHERE kind = 'road' AND replace(tags ->> 'highway', '_link', '') = ANY(CAST(:hw AS text[]))
  AND {ON_SURFACE} AND ST_DWithin(geom, {POINT}, 400) ORDER BY geom <-> {POINT} LIMIT 1""",
            {**p, "hw": list(MAJOR_ROADS)},
        )
        rail = await self._one(
            f"""SELECT min(ST_Distance(geom, {POINT})) AS d FROM osm_features
WHERE kind = 'railway' AND tags ->> 'railway' IN ('rail', 'light_rail') AND {ON_SURFACE}
  AND ST_DWithin(geom, {POINT}, 500)""",
            p,
        )
        bars = await self._one(
            f"""SELECT count(*) AS n FROM osm_features WHERE kind = 'poi'
AND tags ->> 'amenity' IN ('bar', 'pub', 'nightclub') AND ST_DWithin(geom, {POINT}, 100)""",
            p,
        )
        return {
            "road_class": road.hw if road else None,
            "road_m": float(road.d) if road else None,
            "road_x": road.rx if road else None,
            "road_y": road.ry if road else None,
            "railway_m": float(rail.d) if rail and rail.d is not None else None,
            "bars_100m": int(bars.n) if bars else 0,
        }

    async def major_roads_crossed(self, lonlat: list[tuple[float, float]]) -> list[str]:
        """Классы магистралей (не тоннель/мост), которые пересекает линия маршрута."""
        if len(lonlat) < 2:
            return []
        wkt = "LINESTRING(" + ",".join(f"{lon} {lat}" for lon, lat in lonlat) + ")"
        rows = await self._rows(
            """SELECT DISTINCT replace(tags ->> 'highway', '_link', '') AS hw FROM osm_features
WHERE kind = 'road' AND replace(tags ->> 'highway', '_link', '') IN ('motorway', 'trunk', 'primary')
  AND NOT jsonb_exists(tags, 'tunnel') AND NOT jsonb_exists(tags, 'bridge')
  AND ST_Intersects(geom, ST_Transform(ST_GeomFromText(:wkt, 4326), 25831))""",
            {"wkt": wkt},
        )
        return sorted(r.hw for r in rows)

    async def hotel_tags(self, unit: UnitContext) -> tuple[str | None, dict[str, Any]]:
        link = await self._one(
            "SELECT source_id, raw -> 'tags' AS tags FROM hotel_source_links "
            "WHERE hotel_id = CAST(:h AS uuid) AND source = 'osm' LIMIT 1",
            {"h": unit.hotel_id},
        )
        if link and link.tags:
            return str(link.source_id), dict(link.tags)
        row = await self._one(
            f"""SELECT (osm_type || '/' || osm_id) AS id, tags FROM osm_features
WHERE tags ->> 'tourism' = ANY(CAST(:t AS text[])) AND ST_DWithin(geom, {POINT}, 40)
ORDER BY geom <-> {POINT} LIMIT 1""",
            {"t": list(HOTEL_TOURISM), "x": unit.x, "y": unit.y},
        )
        return (str(row.id), dict(row.tags)) if row else (None, {})

    async def building(self, unit: UnitContext, source: str) -> dict[str, Any] | None:
        row = await self._one(
            f"""SELECT floors_above, year_built, height_m, ref FROM buildings WHERE source = :s
AND (ref = :ref OR ST_Contains(geom, {POINT})) ORDER BY (ref = :ref) DESC LIMIT 1""",
            {"s": source, "ref": unit.extra.get("building_ref") or "", "x": unit.x, "y": unit.y},
        )
        return dict(row._mapping) if row else None

    async def footprint(self, unit: UnitContext) -> list[list[tuple[float, float]]]:
        """Кольца футпринта здания отеля (+1 м): по building_ref, иначе здание в 2 м от точки юнита. Нет — пусто."""
        row = await self._one(
            f"""SELECT ST_AsGeoJSON(ST_Buffer(geom, 1.0)) AS g FROM buildings
WHERE ref = :ref OR ST_DWithin(geom, {POINT}, 2)
ORDER BY (ref = :ref) DESC, (source = 'catastro') DESC, ST_Distance(geom, {POINT}) LIMIT 1""",
            {"ref": unit.extra.get("building_ref") or "", "x": unit.x, "y": unit.y},
        )
        if row is None:
            return []
        geo = json.loads(row.g)
        polygons = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        return [[(float(x), float(y)) for x, y in ring] for poly in polygons for ring in poly]

    async def registry(self, unit: UnitContext) -> dict[str, Any] | None:
        row = await self._one(
            "SELECT source_id, raw FROM hotel_source_links "
            "WHERE hotel_id = CAST(:h AS uuid) AND source = 'tourism_registry' LIMIT 1",
            {"h": unit.hotel_id},
        )
        return {"registry_id": row.source_id, **row.raw} if row else None
