"""Фото с официального сайта отеля: og:image / twitter:image и image из schema.org JSON-LD главной страницы, затем
крупные снимки со страницы галереи (ссылка «galería / gallery / fotos» того же домена), а без неё — с главной.

Это снимки именно этого отеля, но права у отеля: прототип показывает их со ссылкой на сайт (license=None, author =
домен), а в продукте фото приходят по договору с отельером. Главную сайта сети этап не читает: там фото всей сети.
"""

import html
import json
import re
from typing import Any
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from odin_data.domain.media_match import Photo
from odin_data.infrastructure.http import UA, SourceUnavailable

META = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
META_IMAGE = re.compile(
    r"""(?:property|name)\s*=\s*["'](?:og:image(?::url|:secure_url)?|twitter:image(?::src)?)["']""", re.I
)
CONTENT = re.compile(r"""content\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
LD = re.compile(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
IMAGE = re.compile(r"\.(?:jpe?g|webp)(?:\?|$)", re.IGNORECASE)  # png на сайтах отелей — почти всегда логотипы
# Scene7 CDN сетей (IHG, Marriott): адрес без расширения, фото узнаём по суффиксу кропа «-2x1»/«-original»
S7 = re.compile(r"^https?://[^/]+/is/image/.+-(?:original|\d+x\d+)$", re.IGNORECASE)
S7_CROP = re.compile(r"-(?:original|\d+x\d+)$", re.IGNORECASE)
NOT_PHOTO = re.compile(
    r"logo|icon|favicon|sprite|placeholder|avatar|badge|award|tripadvisor|booking|[-_/]maps?[-_./]|mapa|flag|bandera"
    r"|visa|mastercard|paypal|cookie|whatsapp|instagram|facebook|twitter|qr[-_.]",
    re.IGNORECASE,
)
HREF = re.compile(r"""<a\b[^>]*?href\s*=\s*["']([^"'#]+)["']""", re.IGNORECASE)
GALLERY = re.compile(r"galer|gallery|fotos|photos|imagenes|imatges", re.IGNORECASE)
IMG_ATTR = re.compile(
    r"""(?:src|data-src|data-lazy-src|data-original|data-bg|href)\s*=\s*["']([^"'\s]+?(?:\.(?:jpe?g|webp)(?:\?[^"'\s]*)?|/is/image/[^"'\s]+))["']""",
    re.IGNORECASE,
)
SRCSET = re.compile(r"""(?:data-)?srcset\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
SMALL = re.compile(
    r"[-_]\d{2,3}x\d{2,3}\.|thumb|[-_/]mini[-_.]|[-_/]small[-_.]", re.IGNORECASE
)  # превью WordPress и т.п.
LIMIT = 6


def _ld_images(node: Any, out: list[str]) -> None:
    if isinstance(node, list):
        for item in node:
            _ld_images(item, out)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in {"image", "photo"}:
                for item in value if isinstance(value, list) else [value]:
                    url = item if isinstance(item, str) else (item or {}).get("url") or (item or {}).get("contentUrl")
                    if isinstance(url, str):
                        out.append(url)
            else:
                _ld_images(value, out)


def _photo_url(url: str) -> bool:
    path = url.split("?", maxsplit=1)[0]
    if S7.match(path):
        return "fmt=png" not in url.lower()  # Scene7 без расширения: фото по суффиксу кропа, не png-графика
    return bool(IMAGE.search(url))


def _dedupe_crops(urls: list[str]) -> list[str]:
    """Кропы одного снимка Scene7 («-2x1», «-4x3», «-original») — одна фотография, не шесть."""
    best: dict[str, str] = {}
    for u in urls:
        base = S7_CROP.sub("", u.split("?")[0])
        if base == u.split("?")[0] or not S7.match(u.split("?")[0]):
            best.setdefault(u, u)
            continue
        if base not in best or u.endswith("-original"):
            best[base] = u
    return list(best.values())


def _clean(found: list[str], base: str, *, skip_small: bool = False) -> list[str]:
    out: list[str] = []
    for raw in found:
        url = urljoin(base, html.unescape(raw.strip()))
        photo = url.startswith("http") and _photo_url(url) and not NOT_PHOTO.search(url)
        if photo and not (skip_small and SMALL.search(url)) and url not in out:
            out.append(url)
    return _dedupe_crops(out)


def page_images(text: str, base: str) -> list[str]:
    found = [m.group(1) for tag in META.findall(text) if META_IMAGE.search(tag) and (m := CONTENT.search(tag))]
    for block in LD.findall(text):
        try:
            _ld_images(json.loads(block), found)
        except ValueError:
            continue
    return _clean(found, base)[:LIMIT]


def gallery_link(text: str, base: str) -> str | None:
    """Первая ссылка того же сайта, чей путь похож на галерею."""
    host = urlsplit(base).netloc
    for raw in HREF.findall(text):
        url = urljoin(base, html.unescape(raw.strip()))
        parts = urlsplit(url)
        if parts.netloc == host and GALLERY.search(parts.path):
            return url
    return None


def gallery_images(text: str, base: str) -> list[str]:
    """Снимки из <img>/<a> и самые крупные кандидаты srcset; превью и логотипы отброшены."""
    found = IMG_ATTR.findall(text)
    for srcset in SRCSET.findall(text):
        candidates = [c.strip().split(" ")[0] for c in srcset.split(",") if c.strip()]
        found += candidates[-1:]  # в srcset кандидаты по возрастанию ширины
    return _clean(found, base, skip_small=True)


def _allowed(url: str) -> bool:
    parts = urlsplit(url)
    try:
        resp = httpx.get(f"{parts.scheme}://{parts.netloc}/robots.txt", headers=UA, timeout=10, follow_redirects=True)
    except httpx.HTTPError:
        return True  # robots.txt недоступен — ограничений не объявлено
    if resp.status_code != 200:
        return True
    rules = RobotFileParser()
    rules.parse(resp.text.splitlines())
    return rules.can_fetch(UA["User-Agent"], url)


def _fetch(url: str) -> tuple[str, str]:
    try:
        resp = httpx.get(url, headers=UA, timeout=20, follow_redirects=True)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise SourceUnavailable(f"{url}: {exc}") from exc
    return resp.text, str(resp.url)


def _more(home: str, base: str) -> list[str]:
    """Галерея сайта (если есть и robots разрешает), иначе крупные снимки с главной."""
    link = gallery_link(home, base)
    if link is None or not _allowed(link):
        return gallery_images(home, base)
    try:
        return gallery_images(*_fetch(link))
    except SourceUnavailable:
        return gallery_images(home, base)


def photos(website: str, hotel_name: str) -> list[Photo]:
    if not _allowed(website):
        return []
    home, base = _fetch(website)
    urls = page_images(home, base)
    if len(urls) < LIMIT:
        urls += [u for u in _more(home, base) if u not in urls]
    site = urlsplit(base).netloc.removeprefix("www.")
    title = f"{hotel_name} — официальный сайт"
    return [Photo(u, u, title, None, site, via="website", extra={"page": base}) for u in urls[:LIMIT]]
