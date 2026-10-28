"""Сайт конкретного отеля, а не главная сети.

У 35 отелей реестр BCN давал «cataloniahotels.com/» или «nh-hotels.com», и text.extract приписывал отелю факты со
страницы всей сети. Страницу отеля берём из других источников (OSM, Overture).
"""

import re
from collections.abc import Iterable
from urllib.parse import urlsplit

from odin_data.domain.matching import normalize_name

LANG = frozenset({"es", "en", "ca", "fr", "de", "it", "ru", "es-es", "en-gb", "en-us", "es-ww", "index.html"})
_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")


def domain(url: str) -> str:
    return urlsplit(url).netloc.lower().removeprefix("www.")


def root_page(url: str) -> bool:
    """Главная сайта: путь пуст или только язык («/», «/es», «/en/»)."""
    parts = [p for p in urlsplit(url).path.lower().split("/") if p]
    return not parts or (len(parts) == 1 and parts[0] in LANG)


def shared_domains(websites: Iterable[str | None]) -> set[str]:
    """Домены, на которые ссылаются несколько отелей, — сайты сетей."""
    seen: dict[str, int] = {}
    for url in websites:
        if url:
            seen[domain(url)] = seen.get(domain(url), 0) + 1
    return {d for d, n in seen.items() if n > 1}


def chain_root(url: str | None, shared: set[str]) -> bool:
    return bool(url) and root_page(url or "") and domain(url or "") in shared


def _named(url: str, name: set[str]) -> bool:
    """В пути все значимые слова имени отеля: «/es/hotel/catalonia-atenas» для «Hotel Catalonia Atenas».

    CamelCase режем («ByPillow» → «by pillow»), иначе имя одной суммой не совпадает с путём через дефис."""

    def tokens(text: str) -> set[str]:
        return set(normalize_name(_CAMEL.sub(" ", text)).split())

    return bool(name) and name <= tokens(urlsplit(url).path.replace("-", " ").replace("_", " "))


def pick_website(candidates: Iterable[str | None], hotel_name: str, shared: set[str]) -> str | None:
    """Первый кандидат, если это не главная сети; иначе страница с именем отеля или сайт вне сети, иначе как было."""
    urls = [u.strip() for u in candidates if u and u.strip().lower().startswith("http")]
    if not urls:
        return None
    if not chain_root(urls[0], shared):
        return urls[0]
    name = set(normalize_name(hotel_name).split())
    good = [u for u in urls if _named(u, name) or domain(u) not in shared]
    return max(good, key=lambda u: (_named(u, name), not root_page(u))) if good else urls[0]
