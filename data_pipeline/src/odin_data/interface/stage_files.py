"""Файловые этапы: download, clip (PBF), osm (osm_features + море), trees, tiles."""

import datetime
import platform
import subprocess
import zipfile
from pathlib import Path
from typing import Any

import httpx
import psycopg
import shapely
import structlog

from odin_data.bootstrap import Settings
from odin_data.infrastructure import bcn, catastro, db, dsm, osm, sea
from odin_data.infrastructure.geo import to_utm
from odin_data.infrastructure.http import UA, download

log = structlog.get_logger()
GEOFABRIK = "https://download.geofabrik.de/europe/spain/cataluna-latest.osm.pbf"
OSM_SOURCE = "osm"  # имя в source_versions, которое читают MCP-инструменты
PMTILES_RELEASE = "https://github.com/protomaps/go-pmtiles/releases/download/v1.31.2/go-pmtiles-1.31.2_{os}_{arch}.zip"
PMTILES_BUILD = "https://build.protomaps.com/{day}.pmtiles"


def _pinned_geofabrik() -> str:
    """cataluna-latest редиректит на датированный файл (cataluna-YYMMDD): качаем его — снимок зафиксирован."""
    try:
        loc = httpx.head(GEOFABRIK, headers=UA, timeout=60).headers.get("location")
    except httpx.HTTPError:
        loc = None
    return loc if loc and loc.endswith(".osm.pbf") else GEOFABRIK


def fetch(s: Settings) -> None:
    c = s.cache_dir
    pinned = _pinned_geofabrik()
    download(pinned, c / "osm" / "cataluna-latest.osm.pbf", md5_url=pinned + ".md5")
    download(catastro.URL, c / "catastro" / f"{catastro.NAME}.zip")
    download(dsm.DEM_URL, c / "dem" / "cop30_N41_E002.tif")
    path, _ = bcn.resource("facanes-mapa-estrategic-soroll", r"Facanes_Mapa_Estrategic_Soroll_BCN\.gpkg$", c, ".gpkg")
    (c / "noise").mkdir(exist_ok=True)
    if not (c / "noise" / "facanes.gpkg").exists():
        path.replace(c / "noise" / "facanes.gpkg")
    log.info("download_done")  # BCN-слои и Overture скачивают свои этапы (city, districts, hotels, overture)


def clip(s: Settings) -> None:
    dest = s.demo_dir / "osm" / "barcelona.osm.pbf"
    if dest.exists():
        log.info("clip_skip", dest=str(dest))
        return
    src = s.cache_dir / "osm" / "cataluna-latest.osm.pbf"
    osm.clip_pbf(src, dest, s.bbox)
    osm.snapshot_meta(dest, src)  # sidecar с датой снимка Geofabrik (заголовок клипа её теряет)


def _osm_version(s: Settings) -> tuple[str, dict[str, str]]:
    pbf = s.demo_dir / "osm" / "barcelona.osm.pbf"
    meta = osm.snapshot_meta(pbf, s.cache_dir / "osm" / "cataluna-latest.osm.pbf")
    return f"geofabrik-{meta['snapshot']}" if meta else "geofabrik-unknown", meta


def osm_features(s: Settings) -> None:
    pbf = s.demo_dir / "osm" / "barcelona.osm.pbf"
    with db.connect(s.database_url) as conn:
        osm.load_osm(conn, pbf)
        km2 = sea.build_sea(conn, _utm_bounds(s))
        version, meta = _osm_version(s)
        db.set_source_version(
            conn, OSM_SOURCE, version, {"sea_km2": round(km2, 1), "trees": _count_trees(conn), **meta}
        )
        conn.commit()
    log.info("osm_done", sea_km2=km2, version=version)


def _count_trees(conn: psycopg.Connection[Any]) -> int:
    return int(conn.execute("SELECT count(*) FROM osm_features WHERE tags->>'natural' = 'tree'").fetchone()[0])  # type: ignore[index]


def trees(s: Settings) -> None:
    """Деревья OSM (natural=tree) в osm_features: аддитивно, трогает только kind='tree'; green_shade читает их."""
    pbf = s.demo_dir / "osm" / "barcelona.osm.pbf"
    with db.connect(s.database_url) as conn:
        n = osm.load_trees(conn, pbf)
        version, meta = _osm_version(s)
        db.set_source_version(conn, OSM_SOURCE, version, {"trees": _count_trees(conn), **meta}, merge=True)
        conn.commit()
    log.info("trees_loaded", kind_tree=n, version=version)


def _utm_bounds(s: Settings) -> tuple[float, float, float, float]:
    return tuple(to_utm(shapely.box(*s.bbox)).bounds)


def _pmtiles_bin(s: Settings) -> Path:
    exe = s.cache_dir / "bin" / "pmtiles"
    if not exe.exists():
        arch = "arm64" if platform.machine() in {"arm64", "aarch64"} else "x86_64"
        zpath = download(PMTILES_RELEASE.format(os=platform.system(), arch=arch), s.cache_dir / "bin" / "pmtiles.zip")
        with zipfile.ZipFile(zpath) as zf:
            zf.extract("pmtiles", exe.parent)
        exe.chmod(0o755)
    return exe


def tiles(s: Settings) -> None:
    dest = s.demo_dir / "tiles" / "barcelona.pmtiles"
    dest.parent.mkdir(parents=True, exist_ok=True)
    box = ",".join(str(v) for v in s.bbox)
    for back in range(1, 6):  # ночная сборка может ещё не появиться — берём ближайшую из последних
        day = (datetime.date.today() - datetime.timedelta(days=back)).strftime("%Y%m%d")
        cmd = [
            str(_pmtiles_bin(s)),
            "extract",
            PMTILES_BUILD.format(day=day),
            str(dest),
            f"--bbox={box}",
            "--maxzoom=15",
        ]
        res = subprocess.run(cmd, check=False)
        if res.returncode == 0:
            log.info("tiles_done", build=day, mb=round(dest.stat().st_size / 1e6, 1))
            return
    raise SystemExit("pmtiles: ни одна из последних сборок build.protomaps.com недоступна")
