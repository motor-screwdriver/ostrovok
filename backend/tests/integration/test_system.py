import httpx
import pytest
from helpers import H1
from odin_common.db.tables import hotels
from sqlalchemy import update

pytestmark = pytest.mark.integration


async def test_health_reports_degraded_when_redis_and_mcp_are_down(make_client):
    r = await make_client(redis_url="redis://127.0.0.1:1/0").get("/health")

    assert r.status_code == 200
    assert r.json() == {"status": "degraded", "deps": {"db": "ok", "redis": "down", "llm": "disabled", "mcp": "down"}}


async def test_health_ok_when_everything_works(make_client):
    mcp = httpx.MockTransport(lambda req: httpx.Response(200, json={"servers": {"noise": "ok"}}))
    client = make_client()
    probe = client._transport.app.state.container.status.mcp  # type: ignore[attr-defined]
    probe.client = httpx.AsyncClient(transport=mcp)

    r = await client.get("/health")

    assert r.json()["status"] == "ok" and r.json()["deps"]["mcp"] == "ok"


async def test_health_database_down_is_503_with_health_body(make_client):
    r = await make_client(database_url="postgresql+asyncpg://odin:odin@127.0.0.1:1/odin").get("/health")

    assert r.status_code == 503 and r.json()["status"] == "down" and r.json()["deps"]["db"] == "down"


async def test_status_lists_components_for_degradation_indicator(make_client):
    r = await make_client(redis_url="redis://127.0.0.1:1/0").get("/api/v1/status")

    body = r.json()
    states = {c["name"]: (c["kind"], c["status"]) for c in body["components"]}
    assert r.status_code == 200 and body["llm_mode"] == "replay" and body["generated_at"]
    assert states["postgres"] == ("dependency", "ok") and states["redis"] == ("dependency", "down")
    assert states["mcp-tools"] == ("mcp", "down")


async def test_status_live_mode_without_key_reports_effective_replay(make_client):
    from odin_common.settings import CommonSettings

    from odin_api.bootstrap import build_container

    container = build_container(CommonSettings(llm_mode="live", anthropic_api_key=None))

    assert container.status.llm_mode == "replay"


async def test_metrics_expose_search_and_http_counters(client):
    await client.post(
        "/api/v1/search", json={"query": "тихая сторона, ледяной каток", "create_missing_features": False}
    )

    text = (await client.get("/metrics")).text

    assert "odin_search_requests_total" in text and "odin_search_latency_seconds_bucket" in text
    assert "odin_search_unmapped_requests_total" in text and 'odin_http_requests_total{method="POST"' in text


async def test_quality_metrics_refresh_sets_gauges(client):
    from prometheus_client import generate_latest

    from odin_api.interface.app import refresh_quality_metrics

    await refresh_quality_metrics(client._transport.app.state.container)  # type: ignore[attr-defined]

    text = generate_latest().decode()
    assert 'odin_feature_values{feature_code="pets_allowed",status="conflict"} 1.0' in text
    assert 'odin_feature_coverage_ratio{feature_code="quiet_side"} 1.0' in text


async def test_request_id_is_echoed_and_used_in_errors(client):
    r = await client.get("/api/v1/hotels/zzz", headers={"x-request-id": "abc-123"})

    assert r.headers["x-request-id"] == "abc-123" and r.json()["error"]["request_id"] == "abc-123"


async def test_unknown_route_and_wrong_method_return_error_objects(client):
    missing = await client.get("/api/v1/nothing")
    wrong = await client.delete("/api/v1/hotels")

    assert (missing.status_code, missing.json()["error"]["code"]) == (404, "not_found")
    assert (wrong.status_code, wrong.json()["error"]["code"]) == (405, "invalid_input")


async def test_unexpected_exception_becomes_500_error_without_traceback(client):
    container = client._transport.app.state.container  # type: ignore[attr-defined]

    async def boom(*args, **kwargs):
        raise RuntimeError("секретная деталь")

    container.hotels.store.list_hotels = boom

    r = await client.get("/api/v1/hotels")

    assert r.status_code == 500 and r.json()["error"]["code"] == "internal"
    assert "секретная" not in r.text and "Traceback" not in r.text


async def test_docs_and_openapi_serve_the_contract(client):
    spec = (await client.get("/openapi.json")).json()
    docs = await client.get("/docs")

    assert spec["info"]["title"] == "О!дин шаг API" and "/api/v1/search" in spec["paths"]
    assert docs.status_code == 200 and "swagger" in docs.text.lower()


async def test_hotel_with_null_optional_fields_is_serializable(client, seeded):
    async with seeded.begin() as conn:
        await conn.execute(update(hotels).values(address=None, website=None))

    assert (await client.get(f"/api/v1/hotels/{H1}")).status_code == 200


async def test_api_requests_are_audited_with_caller(client, engine):
    import asyncio

    from odin_common.db.service_tables import request_audit
    from sqlalchemy import select

    headers = {"x-forwarded-for": "198.51.100.4, 10.0.0.1", "user-agent": "jury-laptop", "accept-language": "ru-RU,ru"}
    await client.post(
        "/api/v1/search", json={"query": "тихий номер", "create_missing_features": False}, headers=headers
    )
    await client.get("/api/v1/hotels?limit=1", headers=headers)
    await client.get("/health", headers=headers)  # служебное — не аудитится
    await asyncio.gather(*client._transport.app.state.container.audit.pending)  # type: ignore[attr-defined]

    async with engine.connect() as conn:
        rows = (await conn.execute(select(request_audit).where(request_audit.c.client_ip == "198.51.100.4"))).all()
    by_path = {r.path: r for r in rows}
    assert set(by_path) == {"/api/v1/search", "/api/v1/hotels"}
    search = by_path["/api/v1/search"]
    assert (search.user_agent, search.accept_language, search.status) == ("jury-laptop", "ru-RU,ru", 200)
    assert "тихий номер" in search.body and by_path["/api/v1/hotels"].query == "limit=1"


async def test_ip_geo_stores_public_ip_once_and_skips_private(engine):
    from odin_common.db.service_tables import client_geo
    from sqlalchemy import select

    from odin_api.infrastructure.ip_geo import IpGeo

    calls = []

    def ipapi(request):
        calls.append(request.url.path)
        return httpx.Response(200, json={"status": "success", "country": "Россия", "countryCode": "RU", "city": "Москва",
                                         "lat": 55.7, "lon": 37.6, "isp": "Ростелеком", "proxy": False, "hosting": False})  # fmt: skip

    geo = IpGeo(engine, httpx.AsyncClient(transport=httpx.MockTransport(ipapi)))
    for ip in ("95.24.1.1", "95.24.1.1", "10.0.0.1", "127.0.0.1", None):
        geo.remember(ip)
    import asyncio

    await asyncio.gather(*geo.pending)
    async with engine.connect() as conn:
        row = (await conn.execute(select(client_geo).where(client_geo.c.ip == "95.24.1.1"))).one()
    assert calls == ["/json/95.24.1.1"] and (row.country_code, row.city, row.isp) == ("RU", "Москва", "Ростелеком")
