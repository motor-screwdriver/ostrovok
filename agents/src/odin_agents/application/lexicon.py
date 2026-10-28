"""Фолбэк агента нового признака: фраза → запись лексикона (catalog/lexicon.yaml) → FeatureSpec.

Признак — «расстояние до ближайшего объекта, м»."""

import re
from typing import Any

from odin_common.catalog import FeatureSpec
from odin_common.llm import normalize_text

STOP = {"для", "рядом", "около", "возле", "near", "nearby", "the", "нужен", "нужна", "нужно", "хочу", "есть", "чтобы"}
WORD = re.compile(r"[\w/]+", re.UNICODE)


def words(text: str) -> list[str]:
    return [w for w in WORD.findall(normalize_text(text).replace("ё", "е")) if w not in STOP and len(w) > 1]


# «бар внизу», «ресторан в отеле»: объект внутри отеля — это не «рядом с отелем» (признак-расстояние)
IN_HOTEL = re.compile(
    r"\bвнизу\b|\bв (?:самом )?отел[еь]\b|\bпри отеле\b|\bна территории\b|\bна крыше\b|\bв здании\b|"
    r"\bна первом этаже\b|\bна месте\b|\bin the hotel\b|\bon[- ]site\b|\bdownstairs\b|\bin[- ]house\b"
)


def in_hotel(text: str) -> bool:
    return bool(IN_HOTEL.search(normalize_text(text).replace("ё", "е")))


def stem(word: str) -> str:
    """Грубая основа: у длинных русских слов отбрасываем окончание (до 2 букв)."""
    return word[: max(4, len(word) - 2)] if len(word) > 5 else word


def phrase_matches(phrase: str, req_words: list[str]) -> bool:
    pw = words(phrase)
    # короткие слова («бар», «паб») — только целиком: иначе «бар» совпадёт с «барселона»
    return bool(pw) and all(any(w == rw or (len(w) > 3 and rw.startswith(stem(w))) for rw in req_words) for w in pw)


def match_lexicon(text: str, lexicon: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Запись с самой длинной совпавшей фразой (по числу слов, затем по длине)."""
    req, inside = words(text), in_hotel(text)
    nearby = bool(re.search(r"\b(?:рядом|поблизости|недалеко|nearby)\b", normalize_text(text)))
    best: tuple[int, int] = (0, 0)
    found = None
    for entry in lexicon:
        if nearby and not inside and entry.get("kind") == "amenity":
            continue
        if inside and entry.get("kind") != "amenity":
            continue  # «бар внизу» — не «бар рядом»: расстояние до объекта тут не про то
        for phrase in entry["phrases"]:
            if not nearby and re.search(r"\b(?:рядом|поблизости|недалеко|nearby)\b", phrase):
                continue
            score = (len(words(phrase)), len(phrase))
            if score > best and phrase_matches(phrase, req):
                best, found = score, entry
    return found


def spec_from_entry(entry: dict[str, Any]) -> FeatureSpec:
    """kind: nearby (по умолчанию) — расстояние до ближайшего объекта; amenity — удобство отеля (тег OSM + отельер)."""
    return _amenity_spec(entry) if entry.get("kind") == "amenity" else _nearby_spec(entry)


# Инструменты «ближайший объект» со своим источником: результат в nearest_m, фильтр зашит в инструмент
MERGED_NEAREST = {"city.ev_chargers": "OSM и Open Charge Map (с ключом OPENCHARGEMAP_API_KEY), ближайшая из двух"}


def _nearby_hint(entry: dict[str, Any]) -> dict[str, Any]:
    tool = entry.get("tool", "geo.nearest")
    beyond = {"value": 2000, "details": {"beyond_radius": True}}  # в радиусе пусто: «дальше 2000 м»
    if tool in MERGED_NEAREST:
        return {"tool": tool, "args": {"unit_id": "{unit_id}"}, "value_path": "result.nearest_m", "if_none": beyond}
    args: dict[str, Any] = {
        "unit_id": "{unit_id}",
        "filter": {"layer": entry.get("layer", "osm"), "tags": entry["tags"]},
        "radius_m": 2000,
    }
    if tool == "geo.nearest_open":
        args["at"] = entry.get("at", "02:00")
    return {"tool": tool, "args": args, "value_path": "result.distance_m", "if_none": beyond,
            "details_paths": {"name": "result.name"}}  # fmt: skip


def _nearby_spec(entry: dict[str, Any]) -> FeatureSpec:
    title = entry["title_ru"]
    source = MERGED_NEAREST.get(entry.get("tool", ""), "OSM")
    return FeatureSpec.model_validate(
        {
            "code": entry["code"],
            "title_ru": title,
            "description_ru": f"{title}: расстояние по прямой от отеля до ближайшего такого объекта ({source}), "
            "в метрах. Считается геометрически, без угадывания по тексту.",
            "group": entry.get("group", "access"),
            "level": "hotel",
            "ttl_days": 365,
            "value_schema": {"type": "number", "unit": "m", "tolerance": 50, "higher_is_better": False},
            "tool_hints": [_nearby_hint(entry)],
            "query": {
                "synonyms_ru": _synonyms(entry),
                "default_op": "lte",
                "default_value": entry["threshold_m"],
            },
            "status": "experimental",
            "created_by": "agent",
        }
    )


def _synonyms(entry: dict[str, Any]) -> list[str]:
    return [p for p in entry["phrases"] if re.search("[а-яё]", p)] or entry["phrases"]


def _amenity_spec(entry: dict[str, Any]) -> FeatureSpec:
    """Удобство отеля: тег OSM на самом отеле (если размечен), иначе вопрос отельеру — угадывать нельзя."""
    title, key = entry["title_ru"], entry["osm_key"]
    return FeatureSpec.model_validate(
        {
            "code": entry["code"],
            "title_ru": title,
            "description_ru": f"{title}: есть ли у отеля. Тег OSM {key} на объекте отеля; у большинства отелей "
            "он не размечен, тогда значение даёт ответ отельера.",
            "group": entry.get("group", "building"),
            "level": "hotel",
            "ttl_days": 365,
            "value_schema": {"type": "boolean"},
            "tool_hints": [
                {
                    "tool": "knowledge.hotel_tags",
                    "args": {"unit_id": "{unit_id}", "keys": [key]},
                    "value_path": f"result.tags.{key}",
                    "transform": "osm_yesno",
                }
            ],
            "ask_hotelier": {
                "template_ru": f"Есть ли в отеле: {entry.get('ask', title.lower())}?",
                "fields": {"available": "boolean", "note": "string"},
                "value_field": "available",
            },
            "query": {"synonyms_ru": _synonyms(entry), "default_op": "eq", "default_value": True},
            "status": "experimental",
            "created_by": "agent",
        }
    )
