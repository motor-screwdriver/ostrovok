"""Flickr API (FLICKR_API_KEY, бесплатный ключ для некоммерческого использования): фото под CC и без известных
ограничений с геометкой в радиусе от отеля и именем отеля в тексте. Без ключа источник пропускается."""

from typing import Any

import httpx

from odin_data.domain.media_match import Photo
from odin_data.infrastructure.http import UA, SourceUnavailable

API = "https://www.flickr.com/services/rest/"
LICENSES = {
    "1": "CC BY-NC-SA 2.0", "2": "CC BY-NC 2.0", "3": "CC BY-NC-ND 2.0", "4": "CC BY 2.0", "5": "CC BY-SA 2.0",
    "6": "CC BY-ND 2.0", "7": "No known copyright restrictions", "9": "CC0", "10": "Public domain",
}  # fmt: skip


def _coord(value: Any) -> float | None:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return v or None  # Flickr пишет 0, если геометки нет


def parse(doc: dict[str, Any]) -> list[Photo]:
    out = []
    for p in (doc.get("photos") or {}).get("photo") or []:
        url = p.get("url_l") or p.get("url_z")
        if not url:
            continue
        out.append(Photo(
            url, p.get("url_z") or url, str(p.get("title") or ""), LICENSES.get(str(p.get("license"))),
            p.get("ownername"), _coord(p.get("latitude")), _coord(p.get("longitude")),
            tuple(str(p.get("tags") or "").split()), str((p.get("description") or {}).get("_content") or ""), "flickr",
        ))  # fmt: skip
    return out


def search(api_key: str, text: str, lat: float, lon: float, radius_km: float = 0.3) -> list[Photo]:
    params: dict[str, str | int | float] = {
        "method": "flickr.photos.search", "api_key": api_key, "text": text, "lat": lat, "lon": lon,
        "radius": radius_km, "license": ",".join(LICENSES), "per_page": 50, "sort": "relevance", "content_types": 0,
        "extras": "url_l,url_z,owner_name,license,geo,tags,description", "format": "json", "nojsoncallback": 1,
    }  # fmt: skip
    try:
        resp = httpx.get(API, params=params, headers=UA, timeout=30)
        resp.raise_for_status()
        doc: dict[str, Any] = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise SourceUnavailable(f"flickr: {exc}") from exc
    if doc.get("stat") != "ok":
        raise SourceUnavailable(f"flickr: {doc.get('message') or doc.get('stat')}")
    return parse(doc)
