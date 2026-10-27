"""Миниатюрный «город» в БД odin_test_mcp: один отель с двумя фасадами и слоями вокруг. EPSG:25831, метры.

Отель: здание x 430980..431000, y 4580900..4581100 (14 этажей). Фасад E — точка (431001, 4581000), нормаль 90°;
фасад W — (430979, 4581000), нормаль 270°. Море — x > 431500. Магистраль primary — линия x = 430900.
"""

from odin_common.db.testing import fresh_database
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

HOTEL_ID = "11111111-1111-4111-8111-111111111111"
UNIT_HOTEL = "21111111-1111-4111-8111-111111111111"
UNIT_E = "22222222-2222-4222-8222-222222222222"
UNIT_W = "23333333-3333-4333-8333-333333333333"
FAR_HOTEL = "33333333-3333-4333-8333-333333333333"
FAR_UNIT = "34444444-4444-4444-8444-444444444444"
NOWHERE = "99999999-9999-4999-8999-999999999999"
X0, Y0 = 430990.0, 4581000.0


def pt(x: float, y: float) -> str:
    return f"ST_SetSRID(ST_MakePoint({x}, {y}), 25831)"


def line(*xy: tuple[float, float]) -> str:
    return f"ST_GeomFromText('LINESTRING({', '.join(f'{x} {y}' for x, y in xy)})', 25831)"


def box(x1: float, y1: float, x2: float, y2: float) -> str:
    return f"ST_GeomFromText('POLYGON(({x1} {y1}, {x2} {y1}, {x2} {y2}, {x1} {y2}, {x1} {y1}))', 25831)"


def osm(kind: str, name: str | None, tags: str, geom: str, oid: int) -> str:
    n = "NULL" if name is None else f"'{name}'"
    return f"INSERT INTO osm_features (osm_type, osm_id, kind, name, tags, geom) VALUES ('node', {oid}, '{kind}', {n}, '{tags}'::jsonb, {geom})"


def core(lat: float, lon: float) -> list[str]:
    return [
        f"INSERT INTO hotels (id, name, lat, lon, geom, osm_id, website, building_ref, address) VALUES ('{HOTEL_ID}', 'Hotel Test', {lat}, {lon}, {pt(X0, Y0)}, 'node/1', 'https://hotel.test', 'REF1', 'C Peatonal 1')",
        f"INSERT INTO buildings (source, ref, floors_above, year_built, height_m, geom) VALUES ('catastro', 'REF1', 14, 1900, 44.8, ST_Multi({box(430980, 4580900, 431000, 4581100)}))",
        f"INSERT INTO units (id, hotel_id, level, label, geom) VALUES ('{UNIT_HOTEL}', '{HOTEL_ID}', 'hotel', 'отель', {pt(X0, Y0)})",
        f"INSERT INTO units (id, hotel_id, level, facade_side, azimuth_deg, label, geom) VALUES ('{UNIT_E}', '{HOTEL_ID}', 'facade', 'E', 90, 'восточный фасад', {pt(431001, 4581000)})",
        f"INSERT INTO units (id, hotel_id, level, facade_side, azimuth_deg, label, geom) VALUES ('{UNIT_W}', '{HOTEL_ID}', 'facade', 'W', 270, 'западный фасад', {pt(430979, 4581000)})",
        "INSERT INTO hotel_source_links (hotel_id, source, source_id, name, raw) VALUES "
        f'(\'{HOTEL_ID}\', \'osm\', \'node/1\', \'Hotel Test\', \'{{"tags": {{"tourism": "hotel", "stars": "4", "dog": "yes", "wheelchair": "limited"}}}}\'), '
        f"('{HOTEL_ID}', 'tourism_registry', 'HB-000001', 'Hotel Test', '{{\"categoria\": \"Hotel 4 estrelles\", \"total_places\": \"250\", \"stars\": 4}}')",
        f"INSERT INTO hotels (id, name, lat, lon, geom) VALUES ('{FAR_HOTEL}', 'Hotel Lejano', 40.0, -3.7, {pt(600000, 4400000)})",
        f"INSERT INTO units (id, hotel_id, level, label, geom) VALUES ('{FAR_UNIT}', '{FAR_HOTEL}', 'hotel', 'отель', {pt(600000, 4400000)})",
    ]


def layers() -> list[str]:
    return [
        osm("sea", "Mar", "{}", box(431500, 4570000, 440000, 4590000), 1),
        osm("beach", "Platja Test", '{"natural": "beach"}', box(431470, 4580800, 431500, 4581200), 2),
        osm("poi", None, '{"amenity": "charging_station", "operator": "Endolla"}', pt(431050, 4581030), 3),
        osm("road", "Carrer Gran", '{"highway": "primary"}', line((430900, 4579000), (430900, 4583000)), 4),
        osm("road", "Carrer Petit", '{"highway": "residential"}', line((430800, 4579000), (430800, 4583000)), 5),
        osm("road", "Carrer Peatonal", '{"highway": "pedestrian"}', line((431010, 4580900), (431010, 4581100)), 13),
        osm("road", "Carrer Rodat", '{"highway": "residential"}', line((430950, 4580900), (430950, 4581100)), 14),
        osm("road", None, '{"highway": "footway"}', line((431005, 4580900), (431005, 4581100)), 15),
        osm("railway", None, '{"railway": "rail"}', line((431300, 4579000), (431300, 4583000)), 6),
        osm("poi", "Bar 1", '{"amenity": "bar"}', pt(430950, 4581040), 7),
        osm("poi", "Bar 2", '{"amenity": "pub"}', pt(430960, 4581050), 8),
        osm("poi", "Farmacia 24h", '{"amenity": "pharmacy", "opening_hours": "24/7"}', pt(431290, 4581000), 9),
        osm(
            "poi",
            "Farmacia día",
            '{"amenity": "pharmacy", "opening_hours": "Mo-Fr 09:00-14:00"}',
            pt(431090, 4581000),
            10,
        ),
        osm("poi", "Farmacia ???", '{"amenity": "pharmacy", "opening_hours": "abc xyz"}', pt(431140, 4581000), 11),
        osm("poi", "Farmacia sin horario", '{"amenity": "pharmacy"}', pt(431190, 4581000), 12),
        "INSERT INTO noise_facades (layer, period, db_value, db_range, geom) VALUES "
        f"('total', 'ln', 57.7, '55-60', {line((431001, 4580995), (431001, 4581005))}), "
        f"('total', 'ln', 47.0, '45-50', {line((430979, 4580995), (430979, 4581005))}), "
        f"('total', 'lden', 62.0, '60-65', {line((431001, 4580995), (431001, 4581005))})",
        f"INSERT INTO districts (code, kind, name, geom) VALUES ('b:001', 'neighbourhood', 'El Test', ST_Multi({box(430000, 4580000, 432000, 4582000)}))",
        f"INSERT INTO overture_places (id, name, category, website, geom) VALUES ('ovt1', 'Cafe Uno', 'cafe', 'https://cafe.test', {pt(431020, 4581010)})",
        "INSERT INTO city_points (dataset, id, name, props, valid_from, valid_to, geom) VALUES "
        f"('wifi', 'w1', 'WiFi 1', '{{}}', NULL, NULL, {pt(431100, 4581000)}), ('wifi', 'w2', 'WiFi 2', '{{}}', NULL, NULL, {pt(431200, 4581000)}), "
        f"('construction', 'c1', 'Obra activa', '{{}}', '2020-01-01', '2099-01-01', {pt(431060, 4581000)}), "
        f"('construction', 'c2', 'Obra vieja', '{{}}', '2010-01-01', '2012-01-01', {pt(431030, 4581000)}), "
        f"('event', 'e1', 'Festa', '{{}}', '2026-10-20', '2026-10-30', {pt(431200, 4581000)}), "
        f"('event', 'e2', 'Concert futur', '{{}}', '2027-05-01', '2027-05-02', {pt(431150, 4581000)}), "
        + ", ".join(f"('hut', 'h{i}', NULL, '{{}}', NULL, NULL, {pt(431000 + i * 10, 4581100)})" for i in range(6)),
        "INSERT INTO source_versions (source, version) VALUES ('osm', '2026-10-01'), ('catastro_buildings', '2026-08-21'), "
        "('bcn_noise_facades', '2017'), ('overture_places', '2026-10-21.0'), ('bcn_districts', '2025-09-23'), "
        "('tourism_registry', '2026-10-24'), ('city_wifi', '2026-07-01'), ('city_construction', '2026-10-01')",
    ]


def underground() -> list[str]:
    """Rodalies в тоннеле прямо под отелем: окна его не слышат, noise_proxy берёт ж/д на поверхности (321 м)."""
    return [
        osm("railway", None, '{"railway": "rail", "tunnel": "yes"}', line((430970, 4579000), (430970, 4583000)), 16)
    ]


def statements(lat: float, lon: float) -> list[str]:
    return core(lat, lon) + layers() + underground()


async def build_database(lat: float, lon: float) -> str:
    url = await fresh_database("odin_test_mcp")
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        for stmt in statements(lat, lon):
            await conn.execute(text(stmt))
    await engine.dispose()
    return url


def hotel_latlon() -> tuple[float, float]:
    from rasterio.warp import transform

    lon, lat = transform("EPSG:25831", "EPSG:4326", [X0], [Y0])
    return lat[0], lon[0]
