"""MCP читает выбранную страницу и новые FeatureSpec из БД без перезапуска."""

from dataclasses import replace

import httpx
import pytest
from odin_common.db.tables import features
from odin_common.llm.fake import FakeLLM
from sqlalchemy import delete

from tests.support.helpers import run, with_http
from tests.support.world_db import UNIT_HOTEL

pytestmark = pytest.mark.integration


async def test_fetch_and_extract_follow_faq_and_preserve_url(server):
    def handler(req):
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /private")
        if req.url.path == "/faq":
            return httpx.Response(200, text="<p>Pets are welcome.</p>")
        return httpx.Response(200, text='<a href="/faq">FAQ</a>')

    deps = with_http(server.deps, handler)
    deps = replace(
        deps,
        llm=FakeLLM(
            {
                "extract": {
                    "items": [
                        {"feature_code": "pets_allowed", "value": True, "quote": "Pets are welcome."},
                    ]
                }
            }
        ),
    )
    home = await run(deps, "text.fetch_hotel_text", unit_id=UNIT_HOTEL)
    assert home["result"]["links"] == ["/faq"]
    page = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pets_allowed"], path="/faq")
    assert page["result"]["items"][0]["value"] is True
    assert page["evidence"]["url"] == "https://hotel.test/faq"
    blocked = await run(deps, "text.fetch_hotel_text", unit_id=UNIT_HOTEL, path="/private")
    assert blocked["result"]["text"] == "" and blocked["result"]["robots_allowed"] is False


async def test_new_feature_is_loaded_from_database_on_first_extract(server):
    spec = server.deps.features["pool"].model_copy(update={"code": "dynamic_test_pool", "version": 7})
    store = server.deps.store
    async with store.engine.begin() as conn:
        await conn.execute(features.insert().values(code=spec.code, spec=spec.model_dump(mode="json"), version=7))
    deps = replace(
        server.deps,
        features={},
        feature_loader=store.load_feature_spec,
        llm=FakeLLM(
            {
                "extract": {
                    "items": [
                        {"feature_code": spec.code, "value": True, "quote": "We have a pool"},
                    ]
                }
            }
        ),
    )
    try:
        out = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=[spec.code], text="We have a pool")
        assert out["result"]["items"][0]["value"] is True and deps.features[spec.code].version == 7
    finally:
        async with store.engine.begin() as conn:
            await conn.execute(delete(features).where(features.c.code == spec.code))
