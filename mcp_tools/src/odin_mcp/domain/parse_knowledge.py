"""Разбор ответов Wikidata SPARQL, Commons geosearch, Bicing GBFS, OpenCellID, robots.txt и HTML сайта отеля."""

from html.parser import HTMLParser
from typing import Any, ClassVar
from urllib.parse import quote
from urllib.robotparser import RobotFileParser

from odin_mcp.domain.parse_env import flat_distance_m

SPARQL_AROUND = """SELECT ?item ?itemLabel ?architectLabel ?styleLabel ?inception ?dist WHERE {{
  SERVICE wikibase:around {{ ?item wdt:P625 ?loc .
    bd:serviceParam wikibase:center "Point({lon} {lat})"^^geo:wktLiteral .
    bd:serviceParam wikibase:radius "{km}" . bd:serviceParam wikibase:distance ?dist . }}
  OPTIONAL {{ ?item wdt:P84 ?architect }} OPTIONAL {{ ?item wdt:P149 ?style }} OPTIONAL {{ ?item wdt:P571 ?inception }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,es,ca". }}
}} ORDER BY ?dist LIMIT 15"""
MAX_TEXT_CHARS = 20_000


def _val(b: dict[str, Any], key: str) -> str | None:
    v = b.get(key)
    return v.get("value") if isinstance(v, dict) else None


def parse_wikidata(data: Any) -> list[dict[str, Any]]:
    bindings = ((data or {}).get("results") or {}).get("bindings") if isinstance(data, dict) else None
    if bindings is None:
        raise ValueError("Wikidata: нет results.bindings")
    seen: dict[str, dict[str, Any]] = {}
    for b in bindings:
        uri = _val(b, "item") or ""
        qid = uri.rsplit("/", 1)[-1]
        if not qid.startswith("Q") or qid in seen:
            continue
        year = (_val(b, "inception") or "")[:4]
        seen[qid] = {
            "qid": qid,
            "label": _val(b, "itemLabel"),
            "architect": _val(b, "architectLabel"),
            "style": _val(b, "styleLabel"),
            "year": int(year) if year.isdigit() else None,
            "distance_m": round(float(_val(b, "dist") or 0) * 1000),
        }
    return list(seen.values())


def parse_commons(data: Any, limit: int) -> list[dict[str, Any]]:
    rows = ((data or {}).get("query") or {}).get("geosearch") if isinstance(data, dict) else None
    if rows is None:
        raise ValueError("Commons: нет query.geosearch")
    out = []
    for r in rows[:limit]:
        title = str(r.get("title", ""))
        name = title.removeprefix("File:")
        out.append(
            {
                "title": title,
                "url": f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(name.replace(' ', '_'))}?width=800",
                "page": f"https://commons.wikimedia.org/wiki/{quote(title.replace(' ', '_'))}",
                "distance_m": round(r.get("dist", 0)),
            }
        )
    return out


def parse_gbfs_stations(data: Any, lat: float, lon: float) -> list[float]:
    """Расстояния (м) до всех станций, по возрастанию."""
    stations = ((data or {}).get("data") or {}).get("stations") if isinstance(data, dict) else None
    if stations is None:
        raise ValueError("GBFS: нет data.stations")
    return sorted(flat_distance_m(lat, lon, s["lat"], s["lon"]) for s in stations if "lat" in s and "lon" in s)


def parse_cells(data: Any) -> dict[str, int]:
    cells = data.get("cells") if isinstance(data, dict) else None
    if cells is None:
        raise ValueError("OpenCellID: нет cells")
    radios = [str(c.get("radio", "")).upper() for c in cells]
    return {"lte": radios.count("LTE"), "nr": radios.count("NR")}


class _Text(HTMLParser):
    SKIP: ClassVar[set[str]] = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.SKIP:
            self._skip += 1
        elif tag in ("br", "p", "div", "li", "h1", "h2", "h3", "tr"):
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    """Видимый текст страницы: без script/style, пробелы схлопнуты, абзацы разделены переводом строки."""
    p = _Text()
    p.feed(html)
    p.close()
    lines = (" ".join(line.split()) for line in "".join(p.parts).splitlines())
    return "\n".join(line for line in lines if line)[:MAX_TEXT_CHARS]


def robots_allows(robots_txt: str | None, url: str, agent: str = "odin-mcp") -> bool:
    """robots.txt нет (None) → разрешено; иначе правила RFC 9309 через stdlib."""
    if robots_txt is None:
        return True
    rp = RobotFileParser()
    rp.parse(robots_txt.splitlines())
    return rp.can_fetch(agent, url)
