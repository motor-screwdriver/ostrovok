import json
from datetime import datetime

import pytest
import shapely

from odin_data.domain import osm_kinds
from odin_data.infrastructure import catastro, city, hotel_sources, http, noise
from odin_data.interface import stage_city
from odin_data.interface.cli import expand, main


@pytest.mark.parametrize(("value", "bucket"), [(49.9, "45-50"), (50.0, "50-55"), (72.3, "70-75"), (9.0, "5-10")])
def test_noise_db_range_buckets_by_five(value: float, bucket: str) -> None:
    assert noise.db_range(value) == bucket


@pytest.mark.parametrize(
    ("text", "year"),
    [("1850-01-01T00:00:00", 1850), (None, None), ("", None), ("abcd", None), ("0001-01-01T00:00:00", None)],
)
def test_parse_year_rejects_garbage_and_sentinels(text: str | None, year: int | None) -> None:
    assert catastro.parse_year(text) == year


def test_construction_row_has_validity_period_and_polygon() -> None:
    rec = {"codi": "X1", "titol": "Obra", "geometria_etrs89": "POLYGON ((0 0, 10 0, 10 10, 0 0))",
           "data_inici": "2026-03-02 00:00:00", "data_fi": "2027-09-03 00:00:00", "estat": "En execució"}  # fmt: skip

    (row,) = list(city.construction([rec]))

    assert row[0] == "construction" and isinstance(row[4], datetime) and row[4] < row[5]  # type: ignore[operator]


def test_construction_without_geometry_is_skipped() -> None:
    assert list(city.construction([{"codi": "X2", "geometria_etrs89": ""}])) == []


def test_event_without_coordinates_is_skipped() -> None:
    assert list(city.event([{"register_id": 1, "name": "x", "addresses": []}])) == []


def test_bicing_projects_lonlat_to_utm() -> None:
    doc = {"data": {"stations": [{"station_id": "1", "name": "A", "lat": 41.3979, "lon": 2.1801, "capacity": 20}]}}

    (row,) = list(city.bicing(doc))

    pt = shapely.from_wkb(row[6])
    assert 430000 < pt.x < 433000 and 4582000 < pt.y < 4585000


def test_ev_charging_counts_stations_per_location() -> None:
    doc = json.loads('{"locations":[{"id":"7","coordinates":{"latitude":41.4,"longitude":2.1},"stations":[{},{}]}]}')

    (row,) = list(city.ev_charging(doc))

    assert json.loads(row[3])["stations"] == 2


def test_air_station_dedups_pollutant_rows() -> None:
    head = "Estacio,nom_cabina,codi_eoi,Longitud,Latitud,ubicacio,Clas_1,Clas_2\n"
    csv_text = head + "4,P,1,2.2,41.4,x,U,F\n" * 2

    assert len(list(city.air_station(csv_text))) == 1


def test_expand_unfolds_groups_in_order() -> None:
    names = expand(["all"])

    assert (
        names.index("osm")
        < names.index("hotels")
        < names.index("buildings")
        < names.index("units")
        < names.index("dsm")
    )


def test_main_rejects_unknown_stage() -> None:
    assert main(["nope"]) == 2
    assert main([]) == 2


def test_hut_row_is_one_licence_with_projected_point() -> None:
    head = "N_EXPEDIENT,NOM_DISTRICTE,NOM_BARRI,TIPUS_CARRER,CARRER,NUM1,NUMERO_REGISTRE_GENERALITAT,NUMERO_PLACES,"
    csv_text = (
        head + "LONGITUD_X,LATITUD_Y\n01-2009-0354,CIUTAT VELLA,el Raval,Carrer,SANT JOSEP ORIOL,19,HUTB-002222,3,"
    )
    csv_text += "2.17017206787341,41.3784454355655\n02-2010-1,X,Y,Carrer,Z,1,,,,\n"

    rows = list(city.hut(csv_text))

    assert len(rows) == 1  # строка без координат пропущена
    assert rows[0][:3] == ("hut", "01-2009-0354", "Carrer SANT JOSEP ORIOL 19")
    assert json.loads(rows[0][3])["places"] == 3 and 430000 < shapely.from_wkb(rows[0][6]).x < 433000


@pytest.mark.parametrize(
    ("category", "stars"),
    [("4 estrelles", 4), ("4 estrelles superior", 4), ("1 estrella", 1), ("Gran luxe", 5), ("No aplica", None),
     (None, None)],
)  # fmt: skip
def test_parse_stars_reads_gran_luxe_as_five(category: str | None, stars: int | None) -> None:
    assert hotel_sources.parse_stars(category) == stars


def test_registry_row_keeps_gran_luxe_category_and_five_stars() -> None:
    (c,) = hotel_sources.parse_registry([{"n_mero_inscripci": "HB-1", "categoria": "Gran luxe", "r_tol": "Alma"}])

    assert c.raw["stars"] == 5 and c.raw["categoria"] == "Gran luxe"


def test_tree_nodes_get_their_own_kind_but_poi_trees_stay_poi() -> None:
    assert osm_kinds.classify({"natural": "tree"}, "point") == "tree"
    assert osm_kinds.classify({"natural": "tree", "amenity": "bench"}, "point") == "poi"


def test_city_event_version_is_download_date_when_package_metadata_is_stale(tmp_path) -> None:  # type: ignore[no-untyped-def]
    f = tmp_path / "events.json"
    f.write_text("[]")
    got = stage_city._version(f, {"metadata_modified": "2023-10-11T11:41:42"}, datetime.now().date())

    assert got == datetime.now().date().isoformat()
    assert stage_city._version(f, {"metadata_modified": datetime.now().date().isoformat()}, datetime.now().date()) == (
        datetime.now().date().isoformat()
    )


def test_md5_of_matches_hashlib(tmp_path) -> None:  # type: ignore[no-untyped-def]
    f = tmp_path / "x.bin"
    f.write_bytes(b"abc")

    assert http.md5_of(f) == "900150983cd24fb0d6963f7d28e17f72"
