"""Страница отеля на сайте сети по шаблону из имени: реестр даёт главную сети, а фото и факты
нужны со страницы конкретного отеля.

Только сети с прямым шаблоном URL: адрес собирается из имени отеля, промах даёт 404/редирект
на «не найдено», и страница просто не используется. Сложные шаблоны не угадываем — потолок:
добавлять домен сюда только после проверки, что шаблон стабилен на живых страницах.
"""

import re
import unicodedata

from odin_data.domain.websites import chain_root, domain

_NON_WORD = re.compile(r"[^a-z0-9]+")


def _slug(name: str) -> str:
    """Слаг из имени: без пунктуации и акцентов, все слова кроме «hotel» (в адресе сайта его нет)."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return "-".join(w for w in _NON_WORD.split(text) if w and w != "hotel")


def _bypillow(name: str) -> str:
    words = [w for w in _slug(name).split("-") if w not in {"bypillow", "by", "pillow"}]
    return f"https://www.bypillow.com/alojamientos/hoteles-en-barcelona/{'-'.join(words)}-by-pillow"


BUILDERS = {
    "cataloniahotels.com": lambda name: f"https://www.cataloniahotels.com/es/hotel/{_slug(name)}",
    "bypillow.com": _bypillow,
}
# Старый домен Catalonia: SSL-цепочка сломана, любая ссылка на нём недоступна — строим новую и с глубокой
ANY_PAGE = {"hoteles-catalonia.com": BUILDERS["cataloniahotels.com"]}


def hotel_page(url: str | None, hotel_name: str, shared: set[str]) -> str | None:
    """Адрес страницы отеля, если url — главная сети с известным шаблоном; None — не строим."""
    if not url:
        return None
    found = domain(url)
    build = ANY_PAGE.get(found) or BUILDERS.get(found)
    if build is None:
        return None
    return build(hotel_name) if (found in ANY_PAGE or chain_root(url, shared)) else None
