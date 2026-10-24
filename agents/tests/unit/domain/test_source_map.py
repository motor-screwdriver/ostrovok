from odin_agents.domain.source_map import outdated, version_key

VERSIONS = {
    "osm": "geofabrik-2",
    "catastro_buildings": "2026-08-21",
    "city_bicing": "2026-10-24",
    "city_wifi": "2026-07-01",
}


def test_version_key_maps_renamed_sources_and_feature_exceptions() -> None:
    assert version_key("catastro", "floors") == "catastro_buildings"
    assert version_key("bicing_gbfs", "bike_share_nearby") == "city_bicing"
    assert version_key("bcn_opendata", "city_wifi_nearby") == "city_wifi"
    assert version_key("osm", "car_access") == "bcn_districts"
    assert version_key("hotelier", "pool") is None


def test_outdated_flags_only_differing_versions_of_known_sources() -> None:
    latest = [
        ("u1", "floors", "catastro", "2026-08-21"),  # актуально
        ("u2", "floors", "catastro", "2020-01-01"),  # вышла новая версия
        ("u3", "bike_share_nearby", "bicing_gbfs", "2026-10-23"),  # имя расходится — раньше не находилось
        ("u4", "city_wifi_nearby", "bcn_opendata", "2026-07-01"),
        ("u5", "air_quality", "xvpca", "2026-10-24"),  # источник без реестровой версии
        ("u7", "x", "city_wifi", "2020"),  # имя совпадает с реестром — сравниваем напрямую
        ("u6", "car_access", "osm", "2025-09-23"),  # bcn_districts нет в реестре — не сравниваем
    ]
    assert outdated(latest, VERSIONS) == [
        ("u2", "floors", "catastro"),
        ("u3", "bike_share_nearby", "bicing_gbfs"),
        ("u7", "x", "city_wifi"),
    ]
