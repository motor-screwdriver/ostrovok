"""Composition root: собирает адаптеры и use case'ы."""

import os
import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from odin_common.audit import AuditLog
from odin_common.clock import SystemClock
from odin_common.db.service_tables import request_audit
from odin_common.db.session import make_engine
from odin_common.llm import LLMPort, build_llm
from odin_common.logging import setup_logging
from odin_common.settings import CommonSettings

from odin_api.application.batch_explanation import BatchExplainer
from odin_api.application.catalog import CatalogService
from odin_api.application.explanation import Explainer, FactExplainer
from odin_api.application.hotel_ask import HotelAskService
from odin_api.application.hotelier import HotelierService
from odin_api.application.hotelier_access import HotelierAccess
from odin_api.application.hotelier_rooms import HotelierRooms
from odin_api.application.hotels import HotelService
from odin_api.application.hybrid_query import HybridQueryUnderstanding
from odin_api.application.media import MediaService
from odin_api.application.ports import Cache
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.search import SearchService
from odin_api.application.status import StatusService
from odin_api.infrastructure.cache import RedisCache
from odin_api.infrastructure.catalog_repo import CatalogRepo
from odin_api.infrastructure.db_metrics import refresh_db_metrics
from odin_api.infrastructure.health import Probes
from odin_api.infrastructure.hotel_repo import HotelRepo
from odin_api.infrastructure.hotelier_repo import HotelierRepo
from odin_api.infrastructure.ip_geo import IpGeo
from odin_api.infrastructure.mcp import HttpMcpProbe
from odin_api.infrastructure.rooms_repo import RoomsRepo
from odin_api.infrastructure.search_repo import SearchRepo
from odin_api.infrastructure.site_photos import SitePhotoProxy
from odin_api.interface.app import build_app
from odin_api.interface.container import Container


def find_contract() -> Path:
    """contracts/openapi.yaml: рядом с репозиторием или в образе (/app/contracts)."""
    env = os.environ.get("OPENAPI_PATH")
    candidates = [Path(env)] if env else []
    candidates += [
        Path(__file__).resolve().parents[3] / "contracts" / "openapi.yaml",
        Path("../contracts/openapi.yaml"),
    ]
    return next((p for p in candidates if p.exists()), candidates[0])


def _cassette_records(root: Path) -> int:
    """Сколько записей в кассете LLM (README и прочее не считаются)."""
    try:
        return sum(1 for _ in Path(root).rglob("*.json"))
    except OSError:
        return 0


def _llm(s: CommonSettings) -> object:
    return build_llm(
        s.llm_mode,
        s.llm_api_key,
        s.cassette_dir,
        s.models,
        provider=s.llm_provider,
        options=s.llm_options,
    )


def build_container(settings: CommonSettings | None = None, *, llm: object | None = None) -> Container:
    s = settings or CommonSettings()
    engine = make_engine(s.database_url)
    cache = RedisCache(s.redis_url)
    clock = SystemClock(s.clock_offset)
    built = llm or _llm(s)
    effective_mode = s.effective_llm_mode
    hotel_repo = HotelRepo(engine)
    catalog_repo = CatalogRepo(engine, clock)
    catalog = CatalogService(catalog_repo)
    qu = _query(s, built, cache)  # type: ignore[arg-type]
    explainer = _explainer(s, built)  # type: ignore[arg-type]
    search = SearchService(SearchRepo(engine, clock), hotel_repo, qu, explainer, catalog, clock=clock)
    mcp, photos, geo = HttpMcpProbe(s.mcp_url), SitePhotoProxy(engine), IpGeo(engine)

    async def close() -> None:
        await cache.close()
        await mcp.client.aclose()
        await photos.client.aclose()
        await geo.client.aclose()
        await engine.dispose()

    return Container(
        search=search,
        hotels=HotelService(hotel_repo),
        ask=HotelAskService(hotel_repo, built, HotelierRepo(engine)),  # type: ignore[arg-type]
        catalog=catalog,
        hotelier=HotelierService(HotelierRepo(engine), hotel_repo, catalog_repo, clock, hotelier_access()),
        status=StatusService(Probes(engine, cache), mcp, effective_mode, clock, _cassette_records(s.cassette_dir)),
        openapi_path=find_contract(),
        on_close=[close],
        refresh_db_metrics=lambda: refresh_db_metrics(engine),
        media=MediaService(photos),
        rooms=HotelierRooms(RoomsRepo(engine), hotelier_access()),
        audit=AuditLog(s.database_url, request_audit),
        geo=geo,
    )


def hotelier_access() -> HotelierAccess:
    return HotelierAccess(os.environ.get("HOTELIER_TOKEN_SECRET") or None)


def _query(s: CommonSettings, llm: LLMPort, cache: Cache) -> QueryUnderstanding:
    if s.search_mode == "llm":
        return QueryUnderstanding(llm, cache, s.effective_llm_mode)
    if s.search_mode not in {"hybrid", "rules"}:
        raise ValueError("SEARCH_MODE: hybrid/rules/llm")
    return HybridQueryUnderstanding(
        llm,
        cache,
        s.effective_llm_mode,
        use_llm=s.search_mode == "hybrid" and s.search_llm_enabled,
        timeout_s=s.search_llm_timeout_s,
    )


def _explainer(s: CommonSettings, llm: LLMPort) -> Explainer:
    if s.explanation_mode == "facts":
        return FactExplainer(llm)
    if s.explanation_mode != "llm":
        raise ValueError("EXPLANATION_MODE: facts/llm")
    return Explainer(llm) if s.effective_llm_mode == "replay" else BatchExplainer(llm)


def create_app() -> FastAPI:
    """Фабрика для uvicorn (`python -m odin_api`)."""
    settings = CommonSettings()
    setup_logging("api", settings.log_level)
    return build_app(build_container(settings))


def main() -> None:
    """`python -m odin_api` — сервер; `python -m odin_api hotelier-link <hotel_id>` — ссылка входа отельера."""
    if sys.argv[1:2] == ["hotelier-link"] and len(sys.argv) == 3:
        print(hotelier_access().link(os.environ.get("PUBLIC_URL", "http://localhost:8080"), sys.argv[2]))
        return
    uvicorn.run("odin_api.bootstrap:create_app", factory=True, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
