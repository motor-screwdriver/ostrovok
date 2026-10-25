"""text-mcp: сайт отеля (robots, html→текст) и извлечение признаков с проверкой цитат."""

import httpx
import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_mcp.domain.model import ToolFailure
from tests.support import world_http
from tests.support.helpers import run, with_http
from tests.support.world_db import FAR_UNIT, UNIT_HOTEL


async def test_fetch_hotel_text_strips_scripts_and_styles(server):
    r = await run(server.deps, "text.fetch_hotel_text", unit_id=UNIT_HOTEL)

    assert r["result"]["text"] == "Hotel Test\nHotel Test\nPets are welcome in our hotel.\nWe offer free Wi-Fi."
    assert r["result"]["url"] == "https://hotel.test/" and r["result"]["robots_allowed"] is True


async def test_fetch_hotel_text_robots_disallow_returns_empty_text(server):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /")
        raise AssertionError("страницу при Disallow запрашивать нельзя")

    r = (await run(with_http(server.deps, handler), "text.fetch_hotel_text", unit_id=UNIT_HOTEL))["result"]

    assert r["robots_allowed"] is False and r["text"] == ""


async def test_fetch_hotel_text_robots_server_error_blocks_fetch(server):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    with pytest.raises(ToolFailure) as err:
        await run(with_http(server.deps, handler), "text.fetch_hotel_text", unit_id=UNIT_HOTEL)

    assert err.value.code == "source_unavailable"


async def test_fetch_hotel_text_hotel_without_website_is_not_found(server):
    with pytest.raises(ToolFailure) as err:
        await run(server.deps, "text.fetch_hotel_text", unit_id=FAR_UNIT)

    assert err.value.code == "not_found"


TEXT = "Pets are welcome  in our hotel.\nWe say “Free Wi-Fi” everywhere."


def _llm(items):
    return FakeLLM({"extract": {"items": items}})


@pytest.mark.parametrize(
    ("items", "kept", "dropped"),
    [
        (
            [{"feature_code": "pets_allowed", "value": True, "quote": "Pets are welcome in our hotel"}],
            1,
            0,
        ),  # пробелы схлопнуты
        ([{"feature_code": "pets_allowed", "value": True, "quote": "PETS ARE WELCOME"}], 1, 0),  # регистр
        ([{"feature_code": "remote_work_friendly", "value": True, "quote": 'we say "free wi-fi"'}], 1, 0),  # кавычки
        ([{"feature_code": "pets_allowed", "value": True, "quote": "Dogs are welcome"}], 0, 1),  # цитаты нет в тексте
        ([{"feature_code": "pets_allowed", "value": True, "quote": ""}], 0, 1),  # пустая
        ([{"feature_code": "pets_allowed", "value": True, "quote": "x" * 500}], 0, 1),  # длиннее текста
        ([{"feature_code": "pets_allowed", "value": "yes", "quote": "Pets are welcome"}], 0, 1),  # тип не boolean
        ([{"feature_code": "sea_view", "value": True, "quote": "Pets are welcome"}], 0, 1),  # код не запрошен
        (
            [
                {"feature_code": "pets_allowed", "value": True, "quote": "Pets are welcome"},
                {"feature_code": "pets_allowed", "value": True, "quote": "nope"},
            ],
            1,
            1,
        ),
        ([], 0, 0),
    ],
)
async def test_extract_keeps_only_verified_quotes(server, items, kept, dropped):
    deps = with_http(server.deps, world_http.handler)
    deps.llm = _llm(items)

    r = (
        await run(
            deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pets_allowed", "remote_work_friendly"], text=TEXT
        )
    )["result"]

    assert (len(r["items"]), r["dropped"]) == (kept, dropped)


async def test_extract_llm_unavailable_falls_back_to_keywords_with_verified_quote(server):
    deps = with_http(server.deps, world_http.handler)
    deps.llm = FakeLLM({"extract": LLMUnavailable("нет ключа")})

    env = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pets_allowed", "pool"], text=TEXT)

    assert env["result"]["items"] == [
        {"feature_code": "pets_allowed", "value": True, "quote": "Pets are welcome  in our hotel."}
    ]
    assert env["source"] == "provided_text_keywords" and env["evidence"]["mode"] == "keywords"


async def test_extract_keywords_nothing_found_is_empty_not_error(server):
    deps = with_http(server.deps, world_http.handler)
    deps.llm = FakeLLM({"extract": LLMUnavailable("нет ключа")})

    env = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pool"], text="Nice rooms.")

    assert env["result"] == {"items": [], "dropped": 0}


async def test_extract_without_text_fetches_site_and_empty_text_skips_llm(server):
    llm = _llm([{"feature_code": "pets_allowed", "value": True, "quote": "Pets are welcome in our hotel."}])
    deps = with_http(server.deps, world_http.handler)
    deps.llm = llm
    from_site = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pets_allowed"])
    empty_llm = _llm([])
    deps.llm = empty_llm
    empty = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["pets_allowed"], text="   ")

    assert from_site["source"] == "hotel_website_keywords" and len(from_site["result"]["items"]) == 1
    assert llm.requests[0].purpose == "extract" and "Pets are welcome" in llm.requests[0].user
    assert empty["result"] == {"items": [], "dropped": 0} and empty_llm.requests == []


async def test_extract_never_calls_llm_for_other_tools(server):
    llm = _llm([])
    deps = with_http(server.deps, world_http.handler)
    deps.llm = llm

    await run(deps, "text.fetch_hotel_text", unit_id=UNIT_HOTEL)
    await run(deps, "geo.nearest", unit_id=UNIT_HOTEL, filter={"layer": "osm", "kind": "beach"})

    assert llm.requests == []
