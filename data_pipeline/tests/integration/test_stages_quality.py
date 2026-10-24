import json

import pytest
import shapely
from shapely.geometry import MultiPolygon, box

from odin_data.infrastructure import db
from odin_data.infrastructure.catastro import Part
from odin_data.interface import building_floors, stage_quality

pytestmark = pytest.mark.integration


def add(conn, hid: str, name: str, x: float, links: list[tuple[str, str, dict]], address: str | None = None) -> None:  # type: ignore[no-untyped-def,type-arg]
    conn.execute(
        "INSERT INTO hotels (id, name, lat, lon, geom, address, district_code) VALUES (%s, %s, 41.38, 2.17, "
        "ST_GeomFromEWKB(decode(%s, 'hex')), %s, 'd:01')", (hid, name, db.ewkb(shapely.Point(x, 4582000)), address),
    )  # fmt: skip
    for src, sid, raw in links:
        conn.execute("INSERT INTO hotel_source_links (hotel_id, source, source_id, raw) VALUES (%s, %s, %s, %s)",
                     (hid, src, sid, json.dumps(raw)))  # fmt: skip


A = "aaaaaaaa-0000-0000-0000-000000000001"
B = "aaaaaaaa-0000-0000-0000-000000000002"
C = "aaaaaaaa-0000-0000-0000-000000000003"
REG = {"modalitat": "Hotel", "categoria": "4 estrelles", "stars": 4, "total_places": "99", "total_estances": "50",
       "n_mero_inscripci": "HB-1"}  # fmt: skip


def seed(conn) -> None:  # type: ignore[no-untyped-def]
    conn.execute("INSERT INTO districts (code, name, kind, geom) VALUES ('d:01', 'Ciutat Vella', 'district', "
                 "ST_GeomFromText('MULTIPOLYGON(((0 0,1 0,1 1,0 0)))', 25831))")  # fmt: skip
    add(conn, A, "Hotel Front Maritim", 430000, [("bcn_hotels", "1", {}), ("tourism_registry", "HB-1", REG)])
    add(conn, B, "Front Maritim", 430030, [("osm", "node/1", {"tags": {}})])
    add(conn, C, "Bed and Beach", 435000, [("osm", "node/2", {"tags": {}})])
    conn.commit()


def exclusions(conn) -> dict[str, str]:  # type: ignore[no-untyped-def]
    rows = conn.execute("SELECT DISTINCT hotel_id::text, raw->'exclude'->>'reason' FROM hotel_source_links "
                        "WHERE raw ? 'exclude'").fetchall()  # fmt: skip
    return dict(rows)


def test_flags_marks_duplicate_and_non_hotel_without_deleting_anyone(conn, settings) -> None:  # type: ignore[no-untyped-def]
    seed(conn)

    for _ in range(2):  # идемпотентно
        stage_quality.flags(settings)

    assert exclusions(conn) == {B: "duplicate", C: "not_hotel"}
    assert conn.execute("SELECT count(*) FROM hotels").fetchone()[0] == 3


def test_flags_are_lifted_when_the_reason_disappears(conn, settings) -> None:  # type: ignore[no-untyped-def]
    seed(conn)
    stage_quality.flags(settings)
    conn.execute("UPDATE hotels SET geom = ST_SetSRID(ST_MakePoint(439000, 4582000), 25831) WHERE id = %s", (B,))
    conn.execute("UPDATE hotels SET name = 'Hotel Bed' WHERE id = %s", (C,))
    conn.execute("UPDATE hotels SET website = 'https://example.org' WHERE id = %s", (B,))
    conn.commit()

    stage_quality.flags(settings)

    assert exclusions(conn) == {}


def test_descriptions_come_from_registry_and_osm_note(conn, settings) -> None:  # type: ignore[no-untyped-def]
    seed(conn)
    conn.execute("UPDATE hotel_source_links SET raw = %s WHERE hotel_id = %s AND source = 'osm'",
                 (json.dumps({"tags": {"description": "Near   the beach"}}), B))  # fmt: skip
    conn.commit()

    stage_quality.descriptions(settings)

    text = dict(conn.execute("SELECT id::text, description FROM hotels").fetchall())
    conn.commit()
    assert text[A] == "Отель 4★ в реестре туризма Каталонии (HB-1): 50 номеров, 99 мест. Район: Ciutat Vella."
    assert text[B] == "Район: Ciutat Vella. Описание из OSM: Near the beach"


def test_floors_reconcile_applies_part_level_value_when_osm_agrees(conn) -> None:  # type: ignore[no-untyped-def]
    hotel = shapely.Point(430020, 4582010)
    conn.execute("INSERT INTO hotels (id, name, lat, lon, geom, building_ref) VALUES (%s, 'H', 41.38, 2.17, "
                 "ST_GeomFromEWKB(decode(%s, 'hex')), 'R1')", (A, db.ewkb(hotel)))  # fmt: skip
    sql = (
        "INSERT INTO buildings (source, ref, floors_above, geom) "
        "VALUES (%s, %s, %s, ST_GeomFromEWKB(decode(%s, 'hex')))"
    )
    for source, ref, floors, g in [
        ("catastro", "R1", 25, box(430000, 4582000, 430040, 4582020)),
        ("osm", "way/1", 14, box(430010, 4582000, 430030, 4582020)),
    ]:
        conn.execute(sql, (source, ref, floors, db.ewkb(MultiPolygon([g]))))
    parts = [
        Part("R1", box(430000, 4582000, 430040, 4582020), 15),
        Part("R1", box(430500, 4582000, 430540, 4582020), 25),
    ]

    fixed = building_floors.reconcile(conn, parts)

    assert fixed == 1
    assert conn.execute("SELECT floors_above FROM buildings WHERE ref = 'R1'").fetchone()[0] == 15
