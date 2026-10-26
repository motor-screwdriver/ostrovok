"""Этап городских слоёв -> city_points (идемпотентно по dataset)."""

import datetime
import json
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import bcn, city, db
from odin_data.infrastructure.http import SourceUnavailable, download

log = structlog.get_logger()
GBFS = "https://barcelona.publicbikesystem.net/customer/gbfs/v2/en/station_information"
EVENT_KEEP_DAYS = 30  # ponytail: храним события, закончившиеся не раньше чем 30 суток назад (архив — сотни МБ)
STALE_META_DAYS = 365  # метаданные пакета старше файла больше чем на год — версией берём дату загрузки
COLUMNS = ("dataset", "id", "name", "props", "valid_from", "valid_to", "geom")
# (датасет, пакет CKAN, regex имени ресурса, парсер)
JSON_SOURCES: tuple[tuple[str, str, str, Callable[[Any], Iterable[city.Row]]], ...] = (
    ("wifi", "punts-wifi", r"Wifi-BCN-JSON\.json$", city.wifi),
    ("playground", "culturailleure-espaisinfantils", r"AreesJocsInfantils\.json$", city.playground),
    ("construction", "obres", r"^obres_espai_public\.json$", city.construction),
    ("event", "agenda-cultural", r"agenda-cultural\.json$", city.event),
    ("ev_charging", "informacio-punts-recarrega-electric", r"^locations_punts_recarrega_mi\.json$", city.ev_charging),
)


def _version(path: Path, pkg: dict[str, Any], today: datetime.date) -> str:
    """Версия слоя = metadata_modified пакета; если файл скачан сильно позже метаданных (agenda-cultural: пакет 2023,
    данные живые) — дата фактической загрузки файла, иначе версия врёт о свежести."""
    meta = bcn.version_of(pkg)
    got = datetime.date.fromtimestamp(path.stat().st_mtime)
    stale = meta == "unknown" or (got - datetime.date.fromisoformat(meta)).days > STALE_META_DAYS
    return min(got, today).isoformat() if stale else meta


def _load(s: Settings, package: str, pattern: str) -> Any:
    path, pkg = bcn.resource(package, pattern, s.cache_dir, ".json")
    return city.load_json(path), _version(path, pkg, datetime.date.today())


def _keep_event(row: city.Row, today: datetime.datetime) -> bool:
    end = row[5] or row[4]
    return end is None or end >= today - datetime.timedelta(days=EVENT_KEEP_DAYS)


def _datasets(s: Settings) -> Iterable[tuple[str, list[city.Row], str]]:
    today = datetime.datetime.now(city.MADRID)
    for name, package, pattern, parser in JSON_SOURCES:
        try:
            data, version = _load(s, package, pattern)
        except SourceUnavailable as exc:
            log.warning("city_source_unavailable", dataset=name, error=str(exc))
            continue
        rows = list(parser(data))
        yield name, [r for r in rows if name != "event" or _keep_event(r, today)], version
    gbfs = download(GBFS, s.cache_dir / "city" / f"bicing_{today.date()}.json")
    yield "bicing", list(city.bicing(json.loads(gbfs.read_text(encoding="utf-8")))), str(today.date())
    yield from _air(s)
    yield from _hut(s)


def _air(s: Settings) -> Iterable[tuple[str, list[city.Row], str]]:
    path, pkg = bcn.resource("qualitat-aire-estacions-bcn", r"^2026_qualitat_aire_estacions\.csv$", s.cache_dir, ".csv")
    yield "air_station", list(city.air_station(path.read_text(encoding="utf-8-sig"))), bcn.version_of(pkg)


def _hut(s: Settings) -> Iterable[tuple[str, list[city.Row], str]]:
    """HUT — основа tourist_crowd; сбой источника не должен ронять остальные слои."""
    try:
        path, pkg = bcn.resource("habitatges-us-turistic", r"^hut_comunicacio_opendata\.csv$", s.cache_dir, ".csv")
    except SourceUnavailable as exc:
        log.warning("city_source_unavailable", dataset="hut", error=str(exc))
        return
    yield "hut", list(city.hut(path.read_text(encoding="utf-8-sig"))), bcn.version_of(pkg)


def store_layer(conn: Any, name: str, found: list[city.Row], version: str) -> None:
    rows = list({r[1]: r for r in found}.values())  # id уникален в датасете: дубли — повторы строк источника
    n = db.replace_rows(conn, "city_points", COLUMNS, rows, "dataset = %s", (name,))
    db.set_source_version(conn, f"city_{name}", version, {"rows": n})
    conn.commit()
    log.info("city_loaded", dataset=name, rows=n)


def layers(s: Settings) -> None:
    with db.connect(s.database_url) as conn:
        for name, found, version in _datasets(s):
            store_layer(conn, name, found, version)


def hut(s: Settings) -> None:
    """Только слой city:hut (аддитивно, без перезаливки остальных городских слоёв)."""
    with db.connect(s.database_url) as conn:
        for name, found, version in _hut(s):
            store_layer(conn, name, found, version)
