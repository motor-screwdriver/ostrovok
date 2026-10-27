"""Соответствие имён источника в observations.source и в source_versions.source.

Имена исторически разошлись (catastro / catastro_buildings, bicing_gbfs / city_bicing). Источник без записи здесь
сравнивается под своим именем; если такого нет в source_versions (живые API: open_meteo*, xvpca, eea_bathing; DSM с
другим форматом версии; hotelier, rules_composite), перепроверки по версии для него нет.
"""

from collections.abc import Iterable

# observations.source -> source_versions.source
SOURCE_VERSION_KEY = {
    "osm": "osm",
    "osm_noise_proxy": "osm",  # оценка шума по дорогам/ж/д/барам того же экстракта OSM
    "graphhopper": "osm",  # маршрутизатор строится на том же экстракте OSM
    "catastro": "catastro_buildings",
    "bicing_gbfs": "city_bicing",
    "bcn_noise_map": "bcn_noise_facades",
    "tourism_registry": "tourism_registry",
}

# исключения по признаку: один и тот же источник берёт данные из разных наборов
FEATURE_VERSION_KEY = {
    ("osm", "car_access"): "bcn_districts",
    ("bcn_opendata", "events_on_dates"): "city_event",
    ("bcn_opendata", "city_wifi_nearby"): "city_wifi",
    ("bcn_opendata", "construction_nearby"): "city_construction",
}

MAPPED_SOURCES = {s for s, _ in FEATURE_VERSION_KEY} | set(SOURCE_VERSION_KEY)


def version_key(source: str, feature_code: str) -> str | None:
    return FEATURE_VERSION_KEY.get((source, feature_code)) or SOURCE_VERSION_KEY.get(source)


def watched_sources(versions: dict[str, str]) -> list[str]:
    """Какие observations.source стоит читать: с явным соответствием или совпадающие по имени."""
    return sorted(MAPPED_SOURCES | set(versions))


def outdated(latest: Iterable[tuple[str, str, str, str]], versions: dict[str, str]) -> list[tuple[str, str, str]]:
    """latest: (unit_id, feature_code, source, source_version) последних наблюдений; versions: source_versions.
    → (unit_id, feature_code, source) там, где реестр знает другую версию."""
    out = []
    for unit_id, code, source, seen in latest:
        key = version_key(source, code) or source
        if key in versions and versions[key] != seen:
            out.append((unit_id, code, source))
    return out
