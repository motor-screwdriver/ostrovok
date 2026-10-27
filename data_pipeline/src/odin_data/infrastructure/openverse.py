"""Openverse (WordPress): поиск фото под открытыми лицензиями без ключа, в основном с Flickr.

Анонимный лимит — порядка 20 запросов в минуту, поэтому этап делает паузу между запросами; 5xx/429 повторяем.
Геометки у Openverse нет: фото подходит, только если имя отеля, «hotel» и Barcelona есть в заголовке или тегах.
"""

import re
import time
from typing import Any

import httpx

from odin_data.domain.media_match import Photo
from odin_data.infrastructure.http import UA, SourceUnavailable

API = "https://api.openverse.org/v1/images/"
PAUSE_S = 3.5
PHOTO = re.compile(r"\.(?:jpe?g|png|webp)(?:\?|$)", re.IGNORECASE)
FLICKR_SIZE = re.compile(r"_[a-z]\.(jpe?g|png)$", re.IGNORECASE)


def license_name(code: str | None, version: str | None) -> str | None:
    """«by-sa», «2.0» → «CC BY-SA 2.0»; cc0 → CC0; pdm → Public domain."""
    code = (code or "").lower()
    if code == "cc0":
        return "CC0"
    if code == "pdm":
        return "Public domain"
    return f"CC {code.upper()} {version or ''}".strip() if code else None


def flickr_thumb(url: str) -> str | None:
    """Превью 640 px того же снимка Flickr (суффикс _z), а не оригинал на мегабайты."""
    if ".staticflickr.com/" not in url:
        return None
    return FLICKR_SIZE.sub(r"_z.\1", url) if FLICKR_SIZE.search(url) else url


def parse(doc: dict[str, Any]) -> list[Photo]:
    out = []
    for r in doc.get("results") or []:
        url = str(r.get("url") or "")
        if not PHOTO.search(url):
            continue
        tags = tuple(str(t["name"]) for t in r.get("tags") or [] if t.get("name"))
        out.append(Photo(
            url, flickr_thumb(url) or r.get("thumbnail"), str(r.get("title") or ""),
            license_name(r.get("license"), r.get("license_version")), r.get("creator"),
            categories=tags, via="openverse", extra={"landing": str(r.get("foreign_landing_url") or "")},
        ))  # fmt: skip
    return out


def search(query: str) -> list[Photo]:
    error: Exception | None = None
    for attempt in range(3):
        try:
            resp = httpx.get(API, params={"q": query, "page_size": 20, "mature": "false"}, headers=UA, timeout=30)
            if resp.status_code in {429, 500, 502, 503, 504}:
                error = httpx.HTTPStatusError(str(resp.status_code), request=resp.request, response=resp)
                time.sleep(5 * (attempt + 1))
                continue
            resp.raise_for_status()
            return parse(resp.json())
        except (httpx.HTTPError, ValueError) as exc:
            error = exc
            time.sleep(2)
    raise SourceUnavailable(f"openverse: {error or 'нет ответа'}")
