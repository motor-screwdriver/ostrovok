"""Загрузка выбранной страницы официального сайта через общий HTTP-кэш/лимитер."""

from dataclasses import dataclass
from urllib.parse import urlsplit

from odin_common.website_evidence import same_website

from odin_mcp.application.ports import Deps
from odin_mcp.domain.model import ToolFailure
from odin_mcp.domain.parse_knowledge import html_to_text, robots_allows
from odin_mcp.domain.site_links import site_links

PAGE_TTL_S = 7 * 86400.0
LANG_PATHS = frozenset({"es", "en", "ca", "fr", "de", "it", "ru", "es-es", "en-gb", "en-us", "es-ww", "index.html"})


@dataclass(frozen=True)
class HotelPage:
    url: str
    text: str
    allowed: bool
    links: list[str]
    requested_url: str = ""
    origin_verified: bool = False


def target(website: str | None, path: str | None) -> tuple[str, str]:
    if not website:
        raise ToolFailure("not_found", "у отеля нет сайта")
    try:
        base = urlsplit(website if "://" in website else "https://" + website)
        chosen = urlsplit(path) if path is not None else base
    except ValueError as exc:
        raise ToolFailure("invalid_input", "некорректный адрес сайта") from exc
    if base.scheme not in {"http", "https"} or not base.netloc:
        raise ToolFailure("invalid_input", "некорректный адрес сайта")
    if path is not None and (chosen.scheme or chosen.netloc or not path.startswith("/") or path.startswith("//")):
        raise ToolFailure("invalid_input", "path должен быть относительным путём того же сайта")
    home = f"{base.scheme}://{base.netloc}/"
    tail = (chosen.path or "/").lstrip("/") + ("?" + chosen.query if chosen.query else "")
    return home, home + tail


def _root_page(url: str) -> bool:
    parts = [p for p in urlsplit(url if "://" in url else "https://" + url).path.lower().split("/") if p]
    return not parts or (len(parts) == 1 and parts[0] in LANG_PATHS)


def chain_homepage(website: str | None, shared: int) -> bool:
    """Главная сайта, общего у нескольких отелей (cataloniahotels.com/, nh-hotels.com/es): факты там про всю сеть."""
    return bool(website) and shared >= 2 and _root_page(website or "")


def redirected_home(requested: str, final: str) -> bool:
    """Страница отеля (старый адрес сети) редиректит на главную сайта: это уже не текст про этот отель."""
    return not _root_page(requested) and _root_page(final)


async def load_page(d: Deps, website: str | None, path: str | None = None, shared: int = 1) -> HotelPage:
    if path is None and chain_homepage(website, shared):
        raise ToolFailure("not_found", "в карточке отеля главная сайта сети, а не страница этого отеля")
    home, url = target(website, path)
    try:
        robots: str | None = (await d.sources.get_text("hotel_site", home + "robots.txt", ttl_s=86400.0)).data["text"]
    except ToolFailure as failure:
        if failure.code != "not_found":
            raise
        robots = None
    if not robots_allows(robots, url):
        return HotelPage(url, "", False, [])
    page = await d.sources.get_text("hotel_site", url, ttl_s=PAGE_TTL_S)
    html = str(page.data["text"])
    final_url = str(page.data.get("url") or url)
    if redirected_home(url, final_url):
        raise ToolFailure("not_found", "страница отеля перенаправляет на главную сайта, текста про отель нет")
    verified = bool(page.data.get("url")) and same_website(final_url, website or "")
    return HotelPage(final_url, html_to_text(html), True, site_links(html, final_url), url, verified)
