"""Wikimedia Commons: кандидаты фото отеля — геопоиск, поиск по имени, категория Commons и P18/P373 из Wikidata."""

import re
import time
from typing import Any

import httpx

from odin_data.domain.media_match import NEAR_M, Photo
from odin_data.infrastructure.http import UA, SourceUnavailable

API = "https://commons.wikimedia.org/w/api.php"
WIKIDATA = "https://www.wikidata.org/w/api.php"
PHOTO_EXT = (".jpg", ".jpeg", ".png")
#: webm играет в Chrome/Android, но не в iOS Safari — рилс тогда показывает слайдшоу из фото.
VIDEO_EXT = (".webm", ".ogv")
PROPS = {
    "prop": "imageinfo|coordinates|categories", "iiprop": "url|extmetadata", "iiurlwidth": 320,
    "iiextmetadatafilter": "ImageDescription|Artist|LicenseShortName", "cllimit": "max", "colimit": "max",
}  # fmt: skip
_TAG = re.compile(r"<[^>]+>")


def _plain(html: str | None) -> str | None:
    return _TAG.sub("", html).strip() or None if html else None


def parse_pages(doc: dict[str, Any], via: str) -> list[Photo]:
    out = []
    for page in (doc.get("query") or {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        if not info.get("url", "").split("?")[0].lower().endswith(PHOTO_EXT + VIDEO_EXT):
            continue  # фото и видео (для рилса); прочие форматы — мимо
        co = (page.get("coordinates") or [{}])[0]
        out.append(Photo(
            info["url"], info.get("thumburl"), page.get("title", ""),
            (meta.get("LicenseShortName") or {}).get("value"), _plain((meta.get("Artist") or {}).get("value")),
            co.get("lat"), co.get("lon"),
            tuple(c["title"].removeprefix("Category:") for c in page.get("categories") or []),
            _plain((meta.get("ImageDescription") or {}).get("value")) or "", via,
        ))  # fmt: skip
    return out


def _get(url: str, params: dict[str, Any]) -> dict[str, Any]:
    error: Exception | None = None
    for attempt in range(4):
        try:
            resp = httpx.get(url, params={"format": "json", **params}, headers=UA, timeout=30)
            if resp.status_code in {429, 503}:  # лимит запросов: ждём и повторяем
                time.sleep(2 * (attempt + 1))
                continue
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()
            return data
        except (httpx.HTTPError, ValueError) as exc:
            error = exc
            time.sleep(1)
    raise SourceUnavailable(f"commons: {error or 'лимит запросов'}")


def nearby(lat: float, lon: float, radius: float = NEAR_M, limit: int = 20) -> list[Photo]:
    params = {"action": "query", "generator": "geosearch", "ggscoord": f"{lat}|{lon}", "ggsradius": int(radius),
              "ggsnamespace": 6, "ggslimit": limit, **PROPS}  # fmt: skip
    return parse_pages(_get(API, params), "geo")


def _by_titles(titles: list[str], via: str) -> list[Photo]:
    if not titles:
        return []
    return parse_pages(_get(API, {"action": "query", "titles": "|".join(titles[:40]), **PROPS}), via)


def search(query: str, limit: int = 15) -> list[Photo]:
    """Полнотекстовый поиск файлов (название/описание) и категорий Commons с именем отеля."""
    found = _get(API, {"action": "query", "list": "search", "srsearch": query, "srnamespace": "6|14", "srlimit": limit})
    hits = [h["title"] for h in found.get("query", {}).get("search", [])]
    photos = _by_titles([t for t in hits if t.startswith("File:")], "search")
    for cat in [t for t in hits if t.startswith("Category:")][:2]:
        photos += category_files(cat.removeprefix("Category:"))
    return photos


def category_files(category: str, via: str = "category", limit: int = 12) -> list[Photo]:
    params = {"action": "query", "generator": "categorymembers", "gcmtitle": f"Category:{category}",
              "gcmtype": "file", "gcmlimit": limit, **PROPS}  # fmt: skip
    return parse_pages(_get(API, params), via)


def wikidata_photos(qid: str) -> list[Photo]:
    """Главное фото (P18) и файлы категории Commons (P373) объекта Wikidata."""
    claims = _get(WIKIDATA, {"action": "wbgetclaims", "entity": qid}).get("claims", {})

    def first(prop: str) -> str | None:
        for c in claims.get(prop, []):
            if (v := c.get("mainsnak", {}).get("datavalue", {}).get("value")) and isinstance(v, str):
                return v
        return None

    out: list[Photo] = []
    if image := first("P18"):
        out += _by_titles([f"File:{image}"], "wikidata")
    if cat := first("P373"):
        out += category_files(cat, "wikidata")
    return out
