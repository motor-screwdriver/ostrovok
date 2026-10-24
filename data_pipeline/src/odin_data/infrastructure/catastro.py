"""Catastro INSPIRE Buildings (GML из zip): контуры, этажи над землёй (по частям), год постройки."""

import re
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import shapely
from pyogrio.raw import read
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry

URL = "https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/08/08900-BARCELONA/A.ES.SDGC.BU.08900.zip"
NAME = "A.ES.SDGC.BU.08900"


@dataclass(frozen=True)
class CatastroBuilding:
    ref: str
    geom: MultiPolygon
    floors_above: int | None
    year_built: int | None
    condition: str | None


def unpack(zip_path: Path, dest: Path) -> Path:
    """Распаковывает building/buildingpart GML (один раз). Возвращает каталог."""
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        for n in zf.namelist():
            if n.endswith((".building.gml", ".buildingpart.gml", f".MD.{NAME[-5:]}.xml")) and not (dest / n).exists():
                zf.extract(n, dest)
    return dest


def metadata_date(folder: Path) -> str:
    """Дата набора из метаданных INSPIRE (первое gco:Date); нет файла — «unknown»."""
    md = folder / f"A.ES.SDGC.BU.MD.{NAME[-5:]}.xml"
    m = (
        re.search(r"<gco:Date>(\d{4}-\d{2}-\d{2})</gco:Date>", md.read_text(encoding="utf-8", errors="ignore"))
        if md.exists()
        else None
    )
    return m.group(1) if m else "unknown"


def _fields(path: Path, bbox: tuple[float, float, float, float]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    meta, _, geoms, data = read(str(path), bbox=bbox)
    return geoms, dict(zip(meta["fields"], data, strict=True))


def parse_year(text: str | None) -> int | None:
    if not text or len(text) < 4 or not text[:4].isdigit():
        return None
    year = int(text[:4])
    return year if 1000 < year < 2100 else None


def _multi(g: BaseGeometry) -> MultiPolygon:
    return MultiPolygon([g]) if isinstance(g, Polygon) else g


@dataclass(frozen=True)
class Part:
    ref: str
    geom: BaseGeometry
    floors: int


def read_parts(folder: Path, bbox: tuple[float, float, float, float]) -> list[Part]:
    """Части зданий (этажи по частям) с геометрией: нужны, чтобы отделить башню соседнего здания на том же участке."""
    geoms, f = _fields(folder / f"{NAME}.buildingpart.gml", bbox)
    out = []
    for i, w in enumerate(geoms):
        n = f["numberOfFloorsAboveGround"][i]
        if n is not None and int(n) > 0:
            out.append(Part(str(f["localId"][i]).split("_part")[0], shapely.from_wkb(w), int(n)))
    return out


def read_buildings(folder: Path, bbox: tuple[float, float, float, float]) -> list[CatastroBuilding]:
    geoms, f = _fields(folder / f"{NAME}.building.gml", bbox)
    _, pf = _fields(folder / f"{NAME}.buildingpart.gml", bbox)
    floors: dict[str, int] = defaultdict(int)
    for lid, n in zip(pf["localId"], pf["numberOfFloorsAboveGround"], strict=True):
        if n is not None:
            ref = str(lid).split("_part")[0]
            floors[ref] = max(floors[ref], int(n))
    out: dict[str, CatastroBuilding] = {}
    for i, w in enumerate(geoms):
        g = shapely.from_wkb(w)
        if g.is_empty or not g.is_valid or g.geom_type not in {"Polygon", "MultiPolygon"}:
            g = shapely.make_valid(g) if g is not None and not g.is_empty else g
            if g.is_empty or g.geom_type not in {"Polygon", "MultiPolygon"}:
                continue
        ref = str(f["reference"][i])
        n = floors.get(ref) or None
        cond = f["conditionOfConstruction"][i]
        b = CatastroBuilding(ref, _multi(g), n, parse_year(f["beginning"][i]), None if cond in (None, "-") else cond)
        if ref not in out or b.geom.area > out[ref].geom.area:
            out[ref] = b
    return list(out.values())
