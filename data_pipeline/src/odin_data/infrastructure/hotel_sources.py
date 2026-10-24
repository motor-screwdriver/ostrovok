"""Источники отелей: Open Data BCN (координаты + код реестра), реестр туризма Каталонии, Overture."""

import json
import re
from pathlib import Path
from typing import Any

from odin_data.domain.matching import Candidate, address_key
from odin_data.infrastructure import bcn
from odin_data.infrastructure.http import SourceUnavailable, get_json

REGISTRY_URL = "https://analisi.transparenciacatalunya.cat/resource/t2h3-cgys.json"
REGISTRY_CODE = re.compile(r"\b(H[A-Z]{0,2}B-\d{6})\b")
STARS = re.compile(r"(\d)\s*estrell")
GRAN_LUXE = re.compile(r"gran\s+lux", re.IGNORECASE)  # «Gran luxe» = 5★ GL, звёздной цифры в строке нет


def parse_stars(category: str | None) -> int | None:
    """«4 estrelles superior» -> 4; «1 estrella» -> 1; «Gran luxe» -> 5; «No aplica» -> None."""
    text = category or ""
    if GRAN_LUXE.search(text):
        return 5
    m = STARS.search(text)
    return int(m.group(1)) if m else None


OVERTURE_HOTEL_CATEGORIES = frozenset({"hotel", "resort", "motel", "inn", "bed_and_breakfast"})


def parse_bcn_hotels(records: list[dict[str, Any]]) -> list[Candidate]:
    out = []
    for rec in records:
        addr = next((a for a in rec.get("addresses") or [] if a.get("main_address")), None)
        pts = (addr or {}).get("location_25831", {}).get("geometries") or []
        if not addr or not pts:
            continue
        x, y = pts[0]["coordinates"]
        code = REGISTRY_CODE.search(rec["name"])
        filters = [f.get("full_path", "") for f in rec.get("secondary_filters_data") or []]
        stars = next((int(m.group(1)) for f in filters if "Estrelles" in f and (m := STARS.search(f))), None)
        website = next((v.get("url_value") for v in rec.get("values") or [] if v.get("url_value")), None)
        raw = {
            "register_id": rec["register_id"], "registry_code": code.group(1) if code else None, "stars": stars,
            "district_id": addr.get("district_id"), "neighborhood_id": addr.get("neighborhood_id"),
            "address": f"{addr.get('address_name')} {addr.get('street_number_1') or ''}".strip(), "website": website,
        }  # fmt: skip
        name = REGISTRY_CODE.sub("", rec["name"]).strip(" -")
        key = address_key(addr.get("address_name"), str(addr.get("start_street_number") or ""))
        out.append(Candidate("bcn_hotels", str(rec["register_id"]), name, float(x), float(y), key, raw))
    return out


def load_bcn_hotels(cache: Path) -> tuple[list[Candidate], str]:
    path, pkg = bcn.resource("allotjaments-hotels", r"\.json$", cache, ".json")
    try:
        records = json.loads(path.read_bytes().decode("utf-8-sig"))
    except ValueError as exc:
        raise SourceUnavailable(f"allotjaments-hotels: формат изменился ({exc})") from exc
    return parse_bcn_hotels(records), bcn.version_of(pkg)


def parse_registry(rows: list[dict[str, Any]]) -> list[Candidate]:
    out = []
    for row in rows:
        code = row.get("n_mero_inscripci")
        if not code or row.get("estat", "Alta") != "Alta":
            continue
        raw = {k: row.get(k) for k in ("n_mero_inscripci", "categoria", "modalitat", "total_estances", "total_places",
                                       "tipus_de_via", "nom_de_la_via", "numero", "codi_postal")}  # fmt: skip
        raw["stars"] = parse_stars(row.get("categoria"))
        key = address_key(row.get("nom_de_la_via"), row.get("numero"))
        out.append(Candidate("tourism_registry", code, row.get("r_tol") or code, address_key=key, raw=raw))
    return out


def load_registry(cache: Path) -> list[Candidate]:
    params = {
        "$where": "municipi='Barcelona' AND tipus_establiment='Hotels' AND estat='Alta'",
        "$limit": 5000,
        "$order": "n_mero_inscripci",
    }
    rows = get_json(REGISTRY_URL, cache / "registry" / "hotels_barcelona.json", params=params)
    if not isinstance(rows, list):
        raise SourceUnavailable(f"реестр туризма: ожидался список, пришло {type(rows).__name__}")
    return parse_registry(rows)


def overture_hotels(places: list[dict[str, Any]], to_utm: Any) -> list[Candidate]:
    out = []
    for p in places:
        if p.get("category") in OVERTURE_HOTEL_CATEGORIES and p.get("name") and (p.get("confidence") or 0) >= 0.5:
            x, y = to_utm(p["lon"], p["lat"])
            raw = {k: p.get(k) for k in ("category", "taxonomy", "website", "confidence", "address")}
            out.append(Candidate("overture", p["id"], p["name"], x, y, raw=raw))
    return out
