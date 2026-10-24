"""Текст description отеля из реестра туризма Каталонии и тегов OSM (без выдумок и без LLM)."""

import re
from typing import Any

KIND_RU = {"Hotel": "Отель", "Hotel-apartament": "Апарт-отель"}
_SPACES = re.compile(r"\s+")


def category_ru(raw: dict[str, Any]) -> str | None:
    """«Отель 4★ superior» / «Отель Gran Luxe (5★ GL)»; None — категории в реестре нет."""
    kind = KIND_RU.get(str(raw.get("modalitat")))
    cat = str(raw.get("categoria") or "")
    if not kind or cat in {"", "No aplica"}:
        return None
    stars = raw.get("stars")
    if cat.lower().startswith("gran luxe"):
        return f"{kind} Gran Luxe (5★ GL)"
    return f"{kind} {stars}★" + (" superior" if cat.endswith("superior") else "") if stars else kind


def describe(registry: dict[str, Any] | None, osm_tags: dict[str, str], district: str | None) -> str | None:
    parts: list[str] = []
    if registry:
        cat = category_ru(registry) or "Средство размещения"
        facts = [
            f"{n} {w}" for k, w in (("total_estances", "номеров"), ("total_places", "мест")) if (n := registry.get(k))
        ]
        parts.append(f"{cat} в реестре туризма Каталонии ({registry.get('n_mero_inscripci')})"
                     + (f": {', '.join(facts)}" if facts else "") + ".")  # fmt: skip
    if district:
        parts.append(f"Район: {district}.")
    note = osm_tags.get("description:en") or osm_tags.get("description")
    if note:
        parts.append(f"Описание из OSM: {_SPACES.sub(' ', note).strip()}")
    return " ".join(parts) or None
