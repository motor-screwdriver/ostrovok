"""text-mcp: главная страница сайта отеля и извлечение признаков с проверкой цитат (LLM, без неё — ключевые слова)."""

from typing import Any

from odin_common.feature_value import valid_value
from odin_common.llm import LLMRequest, LLMUnavailable
from odin_common.llm.policy import require_fallback

from odin_mcp.application.common import envelope
from odin_mcp.application.hotel_site import load_page
from odin_mcp.application.ports import Deps, Handler
from odin_mcp.application.text_claims import extraction_result
from odin_mcp.domain.keywords import RULES, extract_keywords
from odin_mcp.domain.model import Envelope, ToolFailure
from odin_mcp.domain.quotes import normalize

SYSTEM = (
    "Ты извлекаешь факты об отеле строго из переданного текста сайта. Для каждого найденного признака верни "
    "feature_code, value и quote — ДОСЛОВНУЮ цитату из текста (не пересказ), подтверждающую значение. "
    "Нет прямого подтверждения в тексте — не возвращай признак. Ничего не додумывай."
)


async def fetch_hotel_text(d: Deps, args: dict[str, Any]) -> Envelope:
    u = await d.store.unit(args["unit_id"])
    page = await load_page(d, u.extra.get("website"), args.get("path"), int(u.extra.get("website_hotels") or 1))
    return envelope(
        {"text": page.text, "url": page.url, "robots_allowed": page.allowed, "links": page.links},
        "hotel_website",
        d.now().date().isoformat(),
        "text_extract",
        {"chars": len(page.text), "url": page.url},
    )


def _schema(codes: list[str]) -> dict[str, Any]:
    item = {
        "type": "object",
        "additionalProperties": False,
        "required": ["feature_code", "value", "quote"],
        "properties": {
            "feature_code": {"type": "string", "enum": codes},
            "value": {"type": ["boolean", "number", "string"]},
            "quote": {"type": "string"},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["items"],
        "properties": {"items": {"type": "array", "items": item}},
    }


def _keywords_fallback(
    d: Deps, codes: list[str], text: str, version: str, why: str, origin: dict[str, Any]
) -> Envelope:
    """LLM нет — разбор ключевыми словами (domain.keywords). Ничего не нашли — пустой ответ, не ошибка."""
    require_fallback(why)
    typed = [i for i in extract_keywords(text, codes) if valid_value(d.features[i["feature_code"]], i["value"])]
    evidence = {
        "model": None,
        "mode": "keywords",
        "llm_unavailable": why[:200],
        "supported_codes": sorted(RULES),
        "languages": "es ca en ru fr de",
    }
    return extraction_result(typed, text, version, origin, evidence)


async def extract(d: Deps, args: dict[str, Any]) -> Envelope:
    codes = await _codes(d, args)
    text, origin = await _input_text(d, args)
    version = d.now().date().isoformat()
    if not text.strip():
        return extraction_result([], text, version, origin, {"reason": "пустой текст"})
    catalog = "\n".join(f"- {c}: {d.features[c].description_ru} (тип {d.features[c].value_schema.type})" for c in codes)
    req = LLMRequest(
        "extract",
        "fast",
        SYSTEM,
        f"Признаки:\n{catalog}\n\nТекст сайта:\n{_llm_text(text)}",
        _schema(codes),
        replay_key=f"{sorted(codes)}\n{normalize(text)}",
        max_tokens=700,
    )
    try:
        res = await d.llm.complete_json(req)
    except LLMUnavailable as exc:
        return _keywords_fallback(d, codes, text, version, str(exc), origin)
    raw = [i for i in res.data.get("items", []) if isinstance(i, dict) and i.get("feature_code") in codes]
    typed = [i for i in raw if valid_value(d.features[i["feature_code"]], i.get("value"))]
    evidence = {
        "model": res.model,
        "mode": "llm",
        "from_cassette": res.from_cassette,
        "dropped_input": len(res.data.get("items", [])) - len(typed),
    }
    return extraction_result(typed, text, version, origin, evidence)


async def _input_text(d: Deps, args: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    if args.get("text"):
        return str(args["text"]), {"url": None, "origin_verified": False}
    u = await d.store.unit(args["unit_id"])
    website = u.extra.get("website")
    page = await load_page(d, website, args.get("path"), int(u.extra.get("website_hotels") or 1))
    return page.text, {
        "url": page.url,
        "website": website,
        "requested_url": page.requested_url,
        "origin_verified": page.allowed and page.origin_verified,
    }


TOOLS: dict[str, Handler] = {"text.fetch_hotel_text": fetch_hotel_text, "text.extract": extract}


async def _codes(d: Deps, args: dict[str, Any]) -> list[str]:
    codes = list(args["feature_codes"])
    if d.feature_loader is not None:
        for code in codes:
            if loaded := await d.feature_loader(code):
                d.features[code] = loaded
    unknown = [c for c in codes if c not in d.features]
    if unknown or not codes:
        raise ToolFailure(
            "invalid_input", f"feature_codes: неизвестные коды {unknown}" if unknown else "feature_codes пуст"
        )
    return codes


def _llm_text(text: str) -> str:
    # ponytail: до 16 КБ текста на запрос бесплатной модели; дальше — отбор релевантных фрагментов.
    return text.encode("utf-8")[:16000].decode("utf-8", errors="ignore")
