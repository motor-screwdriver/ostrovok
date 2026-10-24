"""Composition root: собирает адаптеры и use case'ы."""

import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from odin_common.clock import SystemClock
from odin_common.db.session import make_engine
from odin_common.llm import build_llm
from odin_common.logging import setup_logging
from odin_common.settings import CommonSettings

from odin_api.application.catalog import CatalogService
from odin_api.application.explanation import Explainer
from odin_api.application.hotelier import HotelierService
from odin_api.application.hotels import HotelService
from odin_api.application.query_understanding import QueryUnderstanding
from odin_api.application.search import SearchService
from odin_api.application.status import StatusService
from odin_api.infrastructure.cache import RedisCache
from odin_api.infrastructure.catalog_repo import CatalogRepo
from odin_api.infrastructure.db_metrics import refresh_db_metrics
from odin_api.infrastructure.health import Probes
from odin_api.infrastructure.hotel_repo import HotelRepo
from odin_api.infrastructure.hotelier_repo import HotelierRepo
from odin_api.infrastructure.mcp import HttpMcpProbe
from odin_api.infrastructure.mcp_events import McpEvents
from odin_api.infrastructure.search_repo import SearchRepo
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


def build_container(settings: CommonSettings | None = None, *, llm: object | None = None) -> Container:
    s = settings or CommonSettings()
    engine = make_engine(s.database_url)
    cache = RedisCache(s.redis_url)
    clock = SystemClock(s.clock_offset)
    built = llm or build_llm(s.llm_mode, s.anthropic_api_key, s.cassette_dir, s.models)
    effective_mode = s.llm_mode if s.llm_mode == "replay" or s.anthropic_api_key else "replay"
    hotel_repo = HotelRepo(engine)
    catalog = CatalogService(CatalogRepo(engine))
    qu = QueryUnderstanding(built, cache, effective_mode)  # type: ignore[arg-type]
    events = McpEvents(s.mcp_url)
    search = SearchService(SearchRepo(engine), hotel_repo, qu, Explainer(built), catalog, events=events)  # type: ignore[arg-type]
    mcp = HttpMcpProbe(s.mcp_url)

    async def close() -> None:
        await cache.close()
        await mcp.client.aclose()
        await events.client.aclose()
        await engine.dispose()

    return Container(
        search=search,
        hotels=HotelService(hotel_repo),
        catalog=catalog,
        hotelier=HotelierService(HotelierRepo(engine), hotel_repo, clock),
        status=StatusService(Probes(engine, cache), mcp, effective_mode, clock, _cassette_records(s.cassette_dir)),
        openapi_path=find_contract(),
        on_close=[close],
        refresh_db_metrics=lambda: refresh_db_metrics(engine),
    )


def create_app() -> FastAPI:
    """Фабрика для uvicorn (`python -m odin_api`)."""
    settings = CommonSettings()
    setup_logging("api", settings.log_level)
    return build_app(build_container(settings))


def main() -> None:
    uvicorn.run("odin_api.bootstrap:create_app", factory=True, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
