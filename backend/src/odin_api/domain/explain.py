"""Объяснение выбора: валидатор ответа LLM и шаблонный фолбэк.

Правило: каждое предложение ссылается хотя бы на одно наблюдение из переданных фактов. Нарушение —
ответ LLM отбракован целиком, работает шаблон (он строится только из фактов, ссылки есть всегда).
"""

from dataclasses import dataclass, field
from typing import Any

from odin_api.domain.labels import format_beyond, format_details, format_value, trip_phrase
from odin_api.domain.models import Scalar

MAX_SENTENCES = 3
MAX_SENTENCE_LEN = 400
# ponytail: человеческие имена только для источников стартового каталога; прочие — «источник <id>».
SOURCE_PHRASES = {
    "bcn_noise_map": "официальной карте шума",
    "dsm_view": "расчёту видимости по модели рельефа и зданий",
    "graphhopper": "пешему маршруту",
    "xvpca": "данным станции XVPCA",
    "openaq": "данным OpenAQ",
    "open_meteo": "модели Open-Meteo",
    "hotelier": "ответу отельера",
    "osm": "данным OpenStreetMap",
    "catastro": "кадастру",
    "tourism_registry": "реестру туризма",
    # источники из observations.source демо-базы
    "dsm_raster": "расчёту видимости по модели рельефа и зданий",
    "astral+dsm_raster": "расчёту положения солнца и видимости по модели рельефа и зданий",
    "bcn_opendata": "открытым данным Барселоны",
    "bicing_gbfs": "данным Bicing (GBFS)",
    "eea_bathing": "данным EEA о воде на пляжах",
    "open_meteo_marine": "морской модели Open-Meteo",
    "open_meteo_archive": "климатическому архиву Open-Meteo",
    "rules_composite": "сводке по другим признакам",
    "llm_composite": "сводке по другим признакам",
    "overture": "данным Overture Maps",
    "osm_noise_proxy": "оценке по OpenStreetMap (дороги, ж/д, бары рядом)",
    "ookla": "замерам Speedtest by Ookla",
    "generalitat_beaches": "сводкам спасателей Generalitat",
    "port_barcelona": "статистике Порта Барселоны",
    "open_meteo_cams": "модели пыльцы CAMS (Open-Meteo)",
}


@dataclass(frozen=True)
class Fact:
    feature_code: str
    title: str
    status: str  # match | mismatch | unknown | conflict
    value: Scalar = None
    value_unit: str | None = None
    details: dict[str, Any] = field(default_factory=dict)
    unit_label: str | None = None
    observation_ids: tuple[str, ...] = ()
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class Sentence:
    text: str
    observation_ids: tuple[str, ...]


def validate_sentences(data: Any, allowed_ids: set[str]) -> list[Sentence] | None:
    """None — ответ отбракован (нет ссылок, чужие id, пустой текст, не 1–3 предложения)."""
    items = data.get("sentences") if isinstance(data, dict) else None
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_SENTENCES:
        return None
    out = []
    for item in items:
        text = item.get("text") if isinstance(item, dict) else None
        ids = item.get("observation_ids") if isinstance(item, dict) else None
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_SENTENCE_LEN:
            return None
        if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i in allowed_ids for i in ids):
            return None
        out.append(Sentence(" ".join(text.split()), tuple(ids)))
    return out


def _source(f: Fact) -> str:
    return next(
        (SOURCE_PHRASES[s] for s in f.sources if s in SOURCE_PHRASES), f"источнику {f.sources[0]}" if f.sources else ""
    )


def _shown(f: Fact) -> str:
    """Значение для текста: «дальше 1,5 км» для if_none-признаков, иначе как есть."""
    if f.details.get("beyond_radius") is True:
        return format_beyond(f.value, f.value_unit)
    if f.details.get("map_layer_absent") is True:
        return "заведения досуга не шумят на фасад"
    return format_value(f.value, f.value_unit)


def _matched_sentence(f: Fact) -> str:
    parts = format_details(f.details)
    head = ", ".join(parts) if isinstance(f.value, bool) and f.value and parts else _shown(f)
    if parts and not isinstance(f.value, bool):
        head = ", ".join([head, *parts])
    src = _source(f)
    if f.details.get("knowledge_status") == "stale":
        head += " (данные устарели, требуется перепроверка)"
    return f"{f.title}: {head}" + (f" по {src}" if src else "") + (f" ({f.unit_label})" if f.unit_label else "") + "."


def _weak_sentence(f: Fact) -> str:
    if f.status == "conflict":
        reason = "источники расходятся, уточняем у отеля"
    elif f.status == "mismatch" and f.details.get("season_share") == 0:
        reason = f"{trip_phrase(f.details.get('trip_months')) or 'в эти даты'} — не сезон"
    elif f.status == "mismatch":
        reason = f"{_shown(f)} — не то, что просили"
    elif f.details.get("knowledge_status") == "stale":
        reason = "данные устарели, требуется перепроверка"
    else:
        reason = "данных пока недостаточно"
    return f"Не дотягивает: {f.title.lower()} — {reason}" + (f" ({f.unit_label})" if f.unit_label else "") + "."


def template(facts: list[Fact]) -> tuple[str, list[Sentence]]:
    sentences = [
        Sentence(_matched_sentence(f), f.observation_ids) for f in facts if f.status == "match" and f.observation_ids
    ]
    sentences += [
        Sentence(_weak_sentence(f), f.observation_ids) for f in facts if f.status != "match" and f.observation_ids
    ]
    sentences = list({s.text: s for s in sentences}.values())  # два условия одного признака — одно предложение
    silent = [f.title for f in facts if not f.observation_ids]
    text = " ".join(s.text for s in sentences)
    if silent:
        text = (text + " " if text else "") + f"Нет данных: {', '.join(silent)}."
    if not facts:
        text = "В запросе не нашлось условий из каталога — отели показаны по алфавиту."
    return text, sentences
