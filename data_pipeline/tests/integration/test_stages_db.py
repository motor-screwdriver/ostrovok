import csv
import json

import osmium
import pytest
import shapely
from shapely.geometry import MultiPolygon, box

from odin_data.infrastructure import city, db
from odin_data.interface import stage_buildings, stage_city, stage_eval, stage_files

pytestmark = pytest.mark.integration
HOTEL = "11111111-1111-1111-1111-111111111111"


def add_hotel(conn, building_ref: str | None = "R1", x: float = 430020, y: float = 4582010) -> None:  # type: ignore[no-untyped-def]
    conn.execute(
        "INSERT INTO hotels (id, name, lat, lon, geom, building_ref) VALUES (%s, 'H', 41.38, 2.17, "
        "ST_GeomFromEWKB(decode(%s, 'hex')), %s)", (HOTEL, db.ewkb(shapely.Point(x, y)), building_ref),
    )  # fmt: skip


def add_building(conn, source: str, ref: str, floors: int | None, geom=None) -> None:  # type: ignore[no-untyped-def]
    geom = geom or MultiPolygon([box(430000, 4582000, 430040, 4582020)])
    conn.execute(
        "INSERT INTO buildings (source, ref, floors_above, geom) "
        "VALUES (%s, %s, %s, ST_GeomFromEWKB(decode(%s, 'hex')))",
        (source, ref, floors, db.ewkb(geom)),
    )


def unit_rows(conn):  # type: ignore[no-untyped-def]
    return conn.execute("SELECT id, level, facade_side, floor_to FROM units ORDER BY level, facade_side").fetchall()


def test_units_creates_hotel_and_four_facades_with_floors(conn, settings) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn)
    add_building(conn, "catastro", "R1", 6)
    conn.commit()

    stage_buildings.units(settings)

    rows = unit_rows(conn)
    conn.commit()
    assert [r[2] for r in rows if r[1] == "facade"] == ["E", "N", "S", "W"]
    assert {r[3] for r in rows} == {5}


def test_units_rerun_keeps_ids_and_does_not_duplicate(conn, settings) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn)
    add_building(conn, "catastro", "R1", 6)
    conn.commit()
    stage_buildings.units(settings)
    first = unit_rows(conn)
    conn.commit()

    stage_buildings.units(settings)

    assert unit_rows(conn) == first


def test_units_without_building_gives_only_hotel_unit_with_default_floors(conn, settings) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn, building_ref=None)
    conn.commit()

    stage_buildings.units(settings)

    assert [(r[1], r[3]) for r in unit_rows(conn)] == [("hotel", 4)]


def test_link_hotels_prefers_catastro_over_osm(conn) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn, building_ref=None)
    add_building(conn, "osm", "way/1", 3)
    add_building(conn, "catastro", "R9", 5)

    stage_buildings._link_hotels(conn)

    assert conn.execute("SELECT building_ref FROM hotels").fetchone()[0] == "R9"


def test_city_rows_reload_replaces_dataset_without_duplicates(conn) -> None:  # type: ignore[no-untyped-def]
    recs = [{"register_id": i, "name": f"w{i}", "addresses": [{"main_address": True, "location_25831":
            {"geometries": [{"coordinates": [430000 + i, 4582000]}]}}]} for i in range(3)]  # fmt: skip
    cols = ("dataset", "id", "name", "props", "valid_from", "valid_to", "geom")

    for _ in range(2):
        db.replace_rows(conn, "city_points", cols, list(city.wifi(recs)), "dataset = 'wifi'")

    assert conn.execute("SELECT count(*) FROM city_points WHERE dataset='wifi'").fetchone()[0] == 3


def test_link_hotels_reaches_catastro_building_forty_meters_away(conn) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn, building_ref=None, x=430020, y=4582060)  # 40 м севернее здания (Vincci Marítimo был в 25.8 м)
    add_building(conn, "catastro", "R9", 5)

    stage_buildings._link_hotels(conn)

    assert conn.execute("SELECT building_ref FROM hotels").fetchone()[0] == "R9"


def test_link_hotels_ignores_catastro_beyond_limit(conn) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn, building_ref=None, x=430020, y=4582100)
    add_building(conn, "catastro", "R9", 5)

    stage_buildings._link_hotels(conn)

    assert conn.execute("SELECT building_ref FROM hotels").fetchone()[0] is None


def test_hut_layer_is_stored_idempotently_with_source_version(conn) -> None:  # type: ignore[no-untyped-def]
    head = "N_EXPEDIENT,NOM_DISTRICTE,NOM_BARRI,TIPUS_CARRER,CARRER,NUM1,NUMERO_REGISTRE_GENERALITAT,NUMERO_PLACES,"
    rows = list(
        city.hut(
            head + "LONGITUD_X,LATITUD_Y\nA-1,D,B,Carrer,X,1,HUTB-1,4,2.17,41.38\nA-2,D,B,Carrer,X,2,,2,2.18,41.39\n"
        )
    )

    for _ in range(2):
        stage_city.store_layer(conn, "hut", rows, "2026-10-01")

    assert conn.execute("SELECT count(*) FROM city_points WHERE dataset='hut'").fetchone()[0] == 2
    assert conn.execute("SELECT version FROM source_versions WHERE source='city_hut'").fetchone()[0] == "2026-10-01"


def test_load_trees_replaces_only_tree_kind_and_sets_osm_version(conn, settings) -> None:  # type: ignore[no-untyped-def]
    pbf = settings.demo_dir / "osm" / "barcelona.osm.pbf"
    pbf.parent.mkdir(parents=True)
    with osmium.SimpleWriter(str(pbf)) as w:
        w.add_node(osmium.osm.mutable.Node(id=1, location=(2.17, 41.38), tags={"natural": "tree"}))
        w.add_node(osmium.osm.mutable.Node(id=2, location=(2.18, 41.39), tags={"natural": "tree", "name": "Ficus"}))
        w.add_node(osmium.osm.mutable.Node(id=3, location=(2.19, 41.39), tags={"amenity": "bench"}))
    conn.execute(
        "INSERT INTO osm_features (osm_type, osm_id, kind, tags, geom) VALUES ('node', 9, 'poi', '{}', "
        "ST_SetSRID(ST_MakePoint(430000, 4582000), 25831))"
    )
    conn.commit()

    for _ in range(2):
        stage_files.trees(settings)

    kinds = dict(conn.execute("SELECT kind, count(*) FROM osm_features GROUP BY 1").fetchall())
    conn.commit()
    assert kinds == {"tree": 2, "poi": 1}
    version, meta = conn.execute("SELECT version, meta FROM source_versions WHERE source='osm'").fetchone()
    assert meta["trees"] == 2 and version.startswith("geofabrik-")


def test_set_source_version_merge_keeps_other_meta_keys(conn) -> None:  # type: ignore[no-untyped-def]
    db.set_source_version(conn, "osm", "geofabrik-2026-10-22", {"sea_km2": 12.5})
    db.set_source_version(conn, "osm", "geofabrik-2026-10-22", {"trees": 7}, merge=True)

    assert conn.execute("SELECT meta FROM source_versions WHERE source='osm'").fetchone()[0] == {
        "sea_km2": 12.5,
        "trees": 7,
    }


def test_eval_matches_feature_values_with_labels(conn, settings, tmp_path) -> None:  # type: ignore[no-untyped-def]
    add_hotel(conn)
    add_building(conn, "catastro", "R1", 6)
    conn.execute("INSERT INTO features (code, spec) VALUES ('floors', '{}')")
    conn.commit()
    stage_buildings.units(settings)
    uid = conn.execute("SELECT id FROM units WHERE level = 'hotel'").fetchone()[0]
    conn.execute("INSERT INTO feature_values (unit_id, feature_code, value, status) VALUES (%s, 'floors', %s, 'known')",
                 (uid, json.dumps(6)))  # fmt: skip
    conn.commit()
    head = ["hotel_id", "unit", "feature_code", "true_value", "label_source", "needs_human_check", "origin"]
    write_labels(settings.labels_dir / "labels.csv", head, [
        [HOTEL, "hotel", "floors", "6", "catastro", "false", "same_source"],
        [HOTEL, "hotel", "floors", "9", "catastro", "false", "same_source"],
    ])  # fmt: skip
    write_labels(settings.labels_dir / "labels_independent.csv", head, [
        [HOTEL, "hotel", "floors", "7", "wikidata_p1101", "false", "independent"],
    ])  # fmt: skip

    stage_eval.run_eval(settings)

    prom = (settings.labels_dir / "metrics.prom").read_text()
    assert "odin_eval_coverage_ratio 1.0" in prom
    assert 'odin_eval_accuracy_ratio{kind="same_source"} 0.5' in prom
    assert 'odin_eval_accuracy_ratio{kind="independent"} 1.0' in prom  # 6 против 7 — в допуске ±1 этаж
    assert 'odin_eval_accuracy_ratio{kind="synthetic"} NaN' in prom
    assert "Независимых меток: **1**" in (settings.labels_dir / "report.md").read_text()


def test_eval_without_origin_column_derives_it_from_label_source(settings) -> None:  # type: ignore[no-untyped-def]
    head = ["hotel_id", "unit", "feature_code", "true_value", "label_source", "needs_human_check"]
    write_labels(settings.labels_dir / "labels.csv", head, [
        [HOTEL, "hotel", "pets_allowed", "true", "synthetic_for_simulator", "true"],
        [HOTEL, "hotel", "floors", "6", "catastro", "false"],
    ])  # fmt: skip

    assert [r["origin"] for r in stage_eval.read_rows(settings.labels_dir)] == ["synthetic", "same_source"]


def write_labels(path, head, rows) -> None:  # type: ignore[no-untyped-def]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)
