"""Wikidata (SPARQL): независимые от Catastro/OSM/реестра факты о зданиях отелей — этажи (P1101), высота, год (P571)."""

import hashlib
from pathlib import Path

from odin_data.infrastructure.http import SourceUnavailable, get_json

SPARQL = "https://query.wikidata.org/sparql"
QUERY = """SELECT ?i ?floors ?height ?inception WHERE {{ VALUES ?i {{ {values} }}
  OPTIONAL {{ ?i wdt:P1101 ?floors }} OPTIONAL {{ ?i wdt:P2048 ?height }} OPTIONAL {{ ?i wdt:P571 ?inception }} }}"""


def building_facts(qids: list[str], cache: Path) -> dict[str, dict[str, float]]:
    """{qid: {floors, height_m, year}} только по найденным полям. Кэшируется по набору идентификаторов."""
    ids = sorted(set(qids))
    if not ids:
        return {}
    query = QUERY.format(values=" ".join(f"wd:{q}" for q in ids))
    key = hashlib.sha1(query.encode()).hexdigest()[:12]
    doc = get_json(SPARQL, cache / "wikidata" / f"building_{key}.json", params={"query": query, "format": "json"})
    try:
        bindings = doc["results"]["bindings"]
    except (KeyError, TypeError) as exc:
        raise SourceUnavailable(f"wikidata: неожиданный ответ ({exc})") from exc
    return _parse(bindings)


def _parse(bindings: list[dict[str, dict[str, str]]]) -> dict[str, dict[str, float]]:
    out: dict[str, dict[str, float]] = {}
    for b in bindings:
        facts = out.setdefault(b["i"]["value"].rsplit("/", 1)[-1], {})
        try:
            if "floors" in b:
                facts["floors"] = int(float(b["floors"]["value"]))
            if "height" in b:
                facts["height_m"] = float(b["height"]["value"])
            if "inception" in b:
                facts["year"] = int(b["inception"]["value"][:4])
        except ValueError:
            continue
    return {q: f for q, f in out.items() if f}
