"""Измерение текущего SearchService на настоящей БД без LLM/MCP и записей search_log.

DATABASE_URL=... uv run --directory backend python ../scripts/benchmark_search.py --requests 50
"""

import argparse
import asyncio
import json
import math
import statistics
import time
from typing import Any

from odin_api.application.catalog import CatalogService
from odin_api.application.explanation import FactExplainer
from odin_api.application.hybrid_query import HybridQueryUnderstanding
from odin_api.application.search import SearchService
from odin_api.infrastructure.catalog_repo import CatalogRepo
from odin_api.infrastructure.hotel_repo import HotelRepo
from odin_api.infrastructure.search_repo import SearchRepo
from odin_common.db.session import make_engine
from odin_common.llm import LLMRequest, LLMResult
from odin_common.settings import CommonSettings
from sqlalchemy import event, text

QUERIES = [
    "тихий номер у моря",
    "вид на море",
    "завтрак",
    "без мероприятий рядом",
    "с собакой до 10 кг",
]


class NoExternal:
    llm_calls = 0
    mcp_calls = 0

    async def complete_json(self, request: LLMRequest) -> LLMResult:
        self.llm_calls += 1
        raise AssertionError("бенчмарк не должен вызывать LLM")

    async def events(self, *args: Any) -> dict[str, Any]:
        self.mcp_calls += 1
        raise AssertionError("бенчмарк не должен вызывать MCP")

    async def get(self, key: str) -> str | None:
        return None

    async def set(self, key: str, value: str, ttl_s: int) -> None:
        return None


class ReadOnlySearchRepo(SearchRepo):
    async def log_search(
        self,
        query: str,
        parsed: dict[str, Any],
        unmapped: list[str],
        count: int,
        latency_ms: float,
    ) -> str:
        return "00000000-0000-0000-0000-000000000000"


def summary(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    return {
        "p50_ms": round(statistics.median(values), 3),
        "p95_ms": round(ordered[math.ceil(len(values) * 0.95) - 1], 3),
    }


async def measure(service: SearchService, external: NoExternal, sql: list[float], requests: int) -> dict[str, Any]:
    latencies, queries_ms = [], []
    counts = []
    for i in range(requests + 5):
        sql.clear()
        start = time.perf_counter()
        body = await service.search(QUERIES[i % len(QUERIES)], 10, False, "2026-11-01", "2026-11-05")
        elapsed = (time.perf_counter() - start) * 1000
        if i >= 5:
            latencies.append(elapsed)
            queries_ms.append(sum(sql))
            counts.append(len(sql))
        assert body["results"]
    return {
        "requests": requests,
        "warmup": 5,
        "search": summary(latencies),
        "sql": summary(queries_ms),
        "sql_statements_per_request": [min(counts), max(counts)],
        "llm_calls": external.llm_calls,
        "mcp_calls": external.mcp_calls,
        "mode": "SearchService, rules/facts, dates included, log_search disabled, sequential",
    }


async def main(requests: int) -> None:
    engine = make_engine(CommonSettings().database_url)
    external, sql = NoExternal(), []
    event.listen(
        engine.sync_engine,
        "before_cursor_execute",
        lambda *args: sql.append(-time.perf_counter() * 1000),
    )
    event.listen(
        engine.sync_engine,
        "after_cursor_execute",
        lambda *args: sql.append(time.perf_counter() * 1000),
    )
    qu = HybridQueryUnderstanding(external, external, "replay", use_llm=False)
    service = SearchService(
        ReadOnlySearchRepo(engine),
        HotelRepo(engine),
        qu,
        FactExplainer(external),
        CatalogService(CatalogRepo(engine)),
        events=external,
    )
    try:
        async with engine.connect() as conn:
            hotels = (await conn.execute(text("SELECT count(*) FROM hotels"))).scalar_one()
        result = await measure(service, external, sql, requests)
        result["hotels"] = hotels
        result["sql_statements_per_request"] = [n // 2 for n in result["sql_statements_per_request"]]
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=50)
    asyncio.run(main(max(1, parser.parse_args().requests)))
