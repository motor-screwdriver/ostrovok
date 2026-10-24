"""Ссылки HTML в пределах исходного сайта: только HTTP(S), без сторонних хостов."""

from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit


class Links(HTMLParser):
    def __init__(self, url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.url = url
        self.paths: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if not href:
            return
        try:
            base, link = urlsplit(self.url), urlsplit(urljoin(self.url, href))
        except ValueError:
            return
        if link.scheme != base.scheme or link.netloc.lower() != base.netloc.lower():
            return
        path = (link.path or "/") + ("?" + link.query if link.query else "")
        if path not in self.paths and len(self.paths) < 30:
            self.paths.append(path)


def site_links(html: str, url: str) -> list[str]:
    parser = Links(url)
    parser.feed(html)
    return parser.paths
