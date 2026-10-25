"""Реальные обработчики MCP с HTTP/LLM фикстурами, без внешних API."""

import httpx
import pytest
from odin_common.llm import LLMUnavailable
from odin_common.llm.fake import FakeLLM

from odin_mcp.domain.model import ToolFailure
from tests.support.helpers import run, with_http
from tests.support.world_db import UNIT_HOTEL

YES = "Breakfast is served daily from 7:30 to 10:30."


def deps_for(server, text, quote=YES, value=True, unavailable=False):
    def http(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        return httpx.Response(200, text=f"<p>{text}</p>")

    deps = with_http(server.deps, http)
    response = (
        LLMUnavailable("fixture unavailable")
        if unavailable
        else {"items": [{"feature_code": "breakfast", "value": value, "quote": quote}]}
    )
    deps.llm = FakeLLM({"extract": response})
    return deps


@pytest.mark.parametrize("unavailable", [False, True])
async def test_confirmation_depends_on_proof_not_on_model_or_keyword_origin(server, unavailable):
    env = await run(
        deps_for(server, YES, unavailable=unavailable), "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"]
    )
    assert env["source"] == "hotel_website_quote" and env["method"] == "text_extract"
    assert env["evidence"]["url"] == "https://hotel.test/"
    proof = env["evidence"]["verified_claims"]["breakfast"]
    assert proof["quote"] == YES and proof["context"] == YES
    assert env["evidence"]["mode"] == ("keywords" if unavailable else "llm")


@pytest.mark.parametrize(
    ("text", "quote", "value", "count"),
    [
        (YES, "", True, 0),
        (YES, "We offer breakfast on the roof.", True, 0),
        ("Our hotel does not serve breakfast.", "serve breakfast", True, 0),
        ("Breakfast is served only on weekends.", "Breakfast is served only on weekends.", True, 1),
        ("Breakfast buffet", "Breakfast buffet", True, 1),
        ("Breakfast is not included.", "Breakfast is not included.", False, 1),
        (YES + " Our hotel does not serve breakfast.", YES, True, 0),
    ],
)
async def test_unconfirmed_or_contradictory_claims_never_receive_quote_source(server, text, quote, value, count):
    env = await run(
        deps_for(server, text, quote, value), "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"]
    )
    assert env["source"] == "hotel_website_keywords" and len(env["result"]["items"]) == count
    assert env["evidence"]["verified_claims"] == {}


async def test_verified_negation_is_a_false_fact_not_an_unknown_positive(server):
    text = "Our hotel does not serve breakfast."
    env = await run(
        deps_for(server, text, text, False), "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"]
    )
    assert env["source"] == "hotel_website_quote" and env["result"]["items"][0]["value"] is False


async def test_supplied_text_cannot_claim_an_official_website_url(server):
    env = await run(deps_for(server, YES), "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"], text=YES)
    assert env["source"] == "provided_text_keywords" and env["evidence"]["url"] is None
    assert env["evidence"]["verified_claims"] == {}


async def test_unavailable_website_never_creates_a_quote_or_calls_llm(server):
    def http(request):
        return httpx.Response(503)

    deps = with_http(server.deps, http)
    deps.llm = FakeLLM()
    with pytest.raises(ToolFailure) as err:
        await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"])
    assert err.value.code == "source_unavailable" and not deps.llm.requests


@pytest.mark.parametrize(
    ("destination", "source"),
    [
        ("https://hotel.test/breakfast", "hotel_website_quote"),
        ("https://external.test/breakfast", "hotel_website_keywords"),
    ],
)
async def test_final_response_url_is_preserved_and_cross_site_redirect_is_not_confirmed(server, destination, source):
    def http(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /")
        if request.url.path == "/":
            return httpx.Response(302, headers={"Location": destination})
        return httpx.Response(200, text=f"<p>{YES}</p>")

    deps = with_http(server.deps, http)
    deps.sources.http.follow_redirects = True
    deps.llm = FakeLLM({"extract": {"items": [{"feature_code": "breakfast", "value": True, "quote": YES}]}})
    env = await run(deps, "text.extract", unit_id=UNIT_HOTEL, feature_codes=["breakfast"])
    assert env["evidence"]["url"] == destination and env["source"] == source
