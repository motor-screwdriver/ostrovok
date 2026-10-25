"""knowledge-mcp: здание и отель (Catastro/OSM, реестр туризма, Wikidata, Commons, Mapillary)."""

import re
from typing import Any

from odin_mcp.application.common import envelope, number
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.domain import parse_knowledge as pk
from odin_mcp.domain.model import Envelope, ToolFailure

WIKIDATA = "https://query.wikidata.org/sparql"
COMMONS = "https://commons.wikimedia.org/w/api.php"
MAPILLARY = "https://graph.mapillary.com/images"
DAY = 86400.0


async def hotel_tags(d: Deps, args: dict[str, Any]) -> Envelope:
    keys = args["keys"]
    if not all(isinstance(k, str) for k in keys):
        raise ToolFailure("invalid_input", "keys: ожидается список строк")
    u = await d.store.unit(args["unit_id"])
    osm_id, tags = await d.store.hotel_tags(u)
    picked = {k: tags[k] for k in keys if k in tags}
    evidence = {
        "osm_record_found": osm_id is not None,
        "identity_verified": bool(osm_id and str(u.extra.get("osm_id")) == str(osm_id)),
        "hotel_id": u.hotel_id,
        "keys_requested": keys,
        "keys_missing": [k for k in keys if k not in tags],
    }
    if osm_id and re.fullmatch(r"(?:node|way|relation)/\d+", osm_id):
        evidence["url"] = f"https://www.openstreetmap.org/{osm_id}"
    return envelope({"tags": picked, "osm_id": osm_id}, "osm", await d.store.source_version("osm"), "osm_tag", evidence)


async def building_facts(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    source = args.get("source", "catastro")
    row = await d.store.building(u, source)
    if row is None:
        raise ToolFailure("not_found", f"здание отеля не найдено в источнике {source}")
    result = {k: row.get(k) for k in ("floors_above", "year_built", "height_m", "ref")}
    return envelope(
        result,
        source,
        await d.store.source_version({"catastro": "catastro_buildings"}.get(source, source)),
        "official_dataset",
        {"building_ref": row.get("ref")},
    )


async def registry_record(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    rec = await d.store.registry(u)
    version = await d.store.source_version("tourism_registry")
    if rec is None:
        return envelope(
            {"found": False, "stars": None, "category": None, "places": None, "registry_id": None},
            "tourism_registry",
            version,
            "official_dataset",
        )
    places = rec.get("total_places")
    result = {
        "found": True,
        "stars": rec.get("stars"),
        "category": rec.get("categoria"),
        "places": int(str(places)) if str(places).isdigit() else None,
        "registry_id": rec.get("registry_id"),
    }
    return envelope(result, "tourism_registry", version, "official_dataset", {"dataset": "t2h3-cgys"})


async def wikidata_near(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    radius = number(args, "radius_m", 50)
    query = pk.SPARQL_AROUND.format(lon=round(u.lon, 6), lat=round(u.lat, 6), km=radius / 1000)
    got = await d.sources.get_json("wikidata", WIKIDATA, {"query": query, "format": "json"}, ttl_s=30 * DAY)
    try:
        items = pk.parse_wikidata(got.data)
    except ValueError as exc:
        raise ToolFailure("source_unavailable", str(exc)) from exc
    return envelope(
        {"items": items}, "wikidata", got.version, "official_dataset", {"radius_m": radius, "stale_cache": got.stale}
    )


async def commons_photos(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    radius, limit = number(args, "radius_m", 60), int(number(args, "limit", 6))
    params = {
        "action": "query",
        "list": "geosearch",
        "gscoord": f"{u.lat}|{u.lon}",
        "gsradius": int(max(10, min(radius, 10000))),
        "gslimit": limit,
        "gsnamespace": 6,
        "format": "json",
    }
    got = await d.sources.get_json("commons", COMMONS, params, ttl_s=30 * DAY)
    try:
        photos = pk.parse_commons(got.data, limit)
    except ValueError as exc:
        raise ToolFailure("source_unavailable", str(exc)) from exc
    result = {"photos": photos, "count": len(photos), "first_url": photos[0]["url"] if photos else None}
    return envelope(result, "commons", got.version, "official_dataset", {"radius_m": radius, "stale_cache": got.stale})


async def street_images(d: Deps, args: dict[str, Any]) -> Envelope:
    token = d.keys.get("mapillary")
    if not token:
        raise ToolFailure("source_unavailable", "Mapillary: нет токена MAPILLARY_CLIENT_TOKEN")
    u = await d.store.unit(args["unit_id"])
    e = 0.0006  # ≈ 50 м
    params = {
        "access_token": token,
        "fields": "id,thumb_1024_url,captured_at,compass_angle",
        "limit": 5,
        "bbox": f"{u.lon - e},{u.lat - e},{u.lon + e},{u.lat + e}",
    }
    got = await d.sources.get_json("mapillary", MAPILLARY, params, ttl_s=30 * DAY)
    rows = got.data.get("data") if isinstance(got.data, dict) else None
    if rows is None:
        raise ToolFailure("source_unavailable", "Mapillary: неожиданный ответ")
    images = [
        {
            "id": r.get("id"),
            "url": r.get("thumb_1024_url"),
            "captured_at": r.get("captured_at"),
            "compass": r.get("compass_angle"),
        }
        for r in rows
    ]
    return envelope({"images": images}, "mapillary", got.version, "official_dataset", {"stale_cache": got.stale})


TOOLS: dict[str, Handler] = {
    "knowledge.hotel_tags": hotel_tags,
    "knowledge.building_facts": building_facts,
    "knowledge.registry_record": registry_record,
    "knowledge.wikidata_near": wikidata_near,
    "knowledge.commons_photos": commons_photos,
    "knowledge.street_images": street_images,
}
