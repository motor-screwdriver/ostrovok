"""Этап city_extra: дополнительные слои city_points для агентов (аддитивно, датасет перезаливается целиком).

ДТП с пешеходами (Guàrdia Urbana, три года), уличная парковка BSM с тарифами, пешеходные улицы BCN, сводки пляжей
Generalitat (флаги, медузы, вода), скорость интернета Ookla (мобильный и домашний), перепись помещений первых этажей
2024 (открыто 24 ч, ночной досуг), круизы Порта Барселоны и пыльца CAMS по месяцам (для дат поездки). Сбой одного
источника не роняет остальные: его прежние строки остаются.
"""

import datetime
from collections.abc import Callable, Iterable
from pathlib import Path

import structlog

from odin_data.bootstrap import Settings
from odin_data.domain.city_stats import beach_summary
from odin_data.infrastructure import bcn, city, city_extra, city_seasonal, db
from odin_data.infrastructure.http import SourceUnavailable, download, get_json
from odin_data.interface.stage_city import store_layer

log = structlog.get_logger()
Layer = tuple[str, list[city.Row], str]
ACCIDENT_YEARS = (2023, 2024, 2025)
BEACHES_URL = "https://analisi.transparenciacatalunya.cat/resource/4baz-cjv2.json"
BEACH_FIELDS = "codiplatja,platja,coordenada_x,coordenada_y,estat_data,estat_bandera,estat_meduses,temps_maraigua"
OOKLA_QUARTER = (2026, 3)  # ponytail: квартал зафиксирован ради воспроизводимости среза; свежий — поменять здесь
PORT_CKAN = "https://opendata.portdebarcelona.cat/api/3/action"
PORT_PACKAGE = "estadistiques-de-trfic-de-passatgers"
CRUISE_YEARS = (2024, 2025)  # полные годы; среднее по ним сглаживает разовые заходы
POLLEN_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
POLLEN_YEARS = (2023, 2025)  # история CAMS Europe по пыльце в Open-Meteo — с 2023 года
CAR_FREE = (
    ("no_motor", "carrers-vianants-bcn", r"^Carrers_Sense_Vehicles_Motoritzats\.zip$"),
    ("pedestrian_priority", "carrers-plataforma-unica-bcn", r"^Carrers_Amb_Prioritat_Vianants\.zip$"),
)


def _text(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:  # старые выгрузки ГУ — Windows-1252
        return raw.decode("cp1252")


def _accidents(s: Settings) -> Iterable[Layer]:
    files, version = [], "unknown"
    for year in ACCIDENT_YEARS:
        pattern = rf"^{year}_accidents_persones_gu_bcn\.csv$"
        path, pkg = bcn.resource("accidents-persones-gu-bcn", pattern, s.cache_dir, ".csv")
        files.append((year, _text(path)))
        version = bcn.version_of(pkg)
    yield "accident", list(city_extra.pedestrian_accidents(files)), version


def _parking(s: Settings) -> Iterable[Layer]:
    trams, pkg = bcn.resource("trams-aparcament-superficie", r"^TRAMS\.csv$", s.cache_dir, ".csv")
    tariffs, _ = bcn.resource("tarifes-aparcament-superficie", r"^TARIFES\.csv$", s.cache_dir, ".csv")
    yield "street_parking", list(city_extra.street_parking(_text(trams), _text(tariffs))), bcn.version_of(pkg)


def _car_free(s: Settings) -> Iterable[Layer]:
    rows: list[city.Row] = []
    version = "unknown"
    for kind, package, pattern in CAR_FREE:
        path, pkg = bcn.resource(package, pattern, s.cache_dir, ".zip")
        rows += city_extra.car_free_streets(path, kind)
        version = bcn.version_of(pkg)
    yield "car_free_street", rows, version


def _beaches(s: Settings) -> Iterable[Layer]:
    today = datetime.date.today().isoformat()
    params = {"$where": "municipi_municipi='Barcelona'", "$limit": 50000, "$select": BEACH_FIELDS}
    data = get_json(BEACHES_URL, s.cache_dir / "generalitat" / f"beaches_{today}.json", params=params)
    yield "beach_status", list(city_extra.beaches(beach_summary(city_extra.beach_reports(data)))), today


def _ookla(s: Settings) -> Iterable[Layer]:
    year, quarter = OOKLA_QUARTER
    for kind in ("mobile", "fixed"):
        yield f"ookla_{kind}", list(city_extra.ookla_tiles(kind, year, quarter, s.bbox)), f"{year}Q{quarter}"


def _cruise(s: Settings) -> Iterable[Layer]:
    pkg = get_json(f"{PORT_CKAN}/package_show", s.cache_dir / "port" / "passatgers.json", params={"id": PORT_PACKAGE})
    texts = []
    for res in pkg.get("result", {}).get("resources", []):
        year = next((y for y in CRUISE_YEARS if str(y) in (res.get("name") or "")), None)
        if year is not None:
            texts.append(_text(download(res["url"], s.cache_dir / "port" / f"trafic_passatgers_{year}.csv")))
    if len(texts) < len(CRUISE_YEARS):
        raise SourceUnavailable(f"port: нашлось {len(texts)} из {len(CRUISE_YEARS)} годов статистики")
    yield "cruise_month", list(city_seasonal.cruise_rows(texts)), "-".join(map(str, CRUISE_YEARS))


def _pollen(s: Settings) -> Iterable[Layer]:
    first, last = POLLEN_YEARS
    lon, lat = city_seasonal.POLLEN_POINT
    params = {"latitude": lat, "longitude": lon, "start_date": f"{first}-01-01", "end_date": f"{last}-12-31",
              "hourly": ",".join(city_seasonal.POLLEN_KINDS), "domains": "cams_europe"}  # fmt: skip
    doc = get_json(POLLEN_URL, s.cache_dir / "open_meteo" / f"pollen_{first}_{last}.json", params=params)
    years = f"{first}-{last}"
    yield "pollen_month", list(city_seasonal.pollen_rows(doc, years)), years


def _premises(s: Settings) -> Iterable[Layer]:
    package = "cens-locals-planta-baixa-act-economica"
    path, pkg = bcn.resource(package, r"^2024_CensComercial_BCN\.csv$", s.cache_dir, ".csv")
    yield "premise", list(city_extra.premises(_text(path))), bcn.version_of(pkg)


SOURCES: tuple[tuple[str, Callable[[Settings], Iterable[Layer]]], ...] = (
    ("accident", _accidents),
    ("street_parking", _parking),
    ("car_free_street", _car_free),
    ("beach_status", _beaches),
    ("ookla", _ookla),
    ("premise", _premises),
    ("cruise_month", _cruise),
    ("pollen_month", _pollen),
)


def layers(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        for name, source in SOURCES:
            try:
                for dataset, rows, version in source(s):
                    store_layer(conn, dataset, rows, version)
            except SourceUnavailable as exc:
                log.warning("city_source_unavailable", dataset=name, error=str(exc))
