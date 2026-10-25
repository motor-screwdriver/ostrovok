from datetime import UTC, datetime

import pytest
from fakes import FakeMcp, env, spec_of

from odin_agents.application.collect import run_plan, substitute
from odin_agents.application.ports import ToolError
from odin_agents.domain.trust import Trust

NOW = datetime(2026, 10, 1, tzinfo=UTC)
TRUST = Trust.from_dict(
    {
        "source_reliability": {"dsm_view": 0.85, "osm": 0.75},
        "method_quality": {"geo_compute": 0.9, "osm_tag": 0.8, "text_extract": 0.7},
    }
)


async def collect(code: str, mcp: FakeMcp, timeout_s: float = 5):
    spec = spec_of(code)
    return await run_plan(
        list(spec.tool_hints),
        spec,
        mcp,
        unit_id="U1",
        hotel_id="H1",
        job_key="K",
        trust=TRUST,
        now=NOW,
        timeout_s=timeout_s,
    )


def test_substitute_replaces_placeholders_recursively() -> None:
    assert substitute({"a": ["{unit_id}", {"b": "x{hotel_id}"}], "n": 1}, {"unit_id": "U", "hotel_id": "H"}) == {
        "a": ["U", {"b": "xH"}],
        "n": 1,
    }


async def test_run_plan_builds_observation_from_envelope_with_confidence_and_evidence() -> None:
    mcp = FakeMcp(
        {
            "view.visibility": env(
                {"visible": True, "share": 0.1, "from_floor": 4}, source="dsm_view", version="dsm-2024"
            )
        }
    )

    got = await collect("sea_view", mcp)

    (o,) = got.observations
    assert (o.value, o.source, o.source_version, o.method, o.idempotency_key) == (
        True,
        "dsm_view",
        "dsm-2024",
        "geo_compute",
        "K:dsm_view:0",
    )
    assert o.confidence == pytest.approx(0.765) and o.details == {"share": 0.1, "from_floor": 4}
    assert o.evidence["tool"] == "view.visibility" and mcp.calls[0][1]["unit_id"] == "U1"


async def test_run_plan_null_value_becomes_observation_with_none() -> None:
    got = await collect("sea_view", FakeMcp({"view.visibility": env({"visible": None}, source="dsm_view")}))

    assert [o.value for o in got.observations] == [None]


async def test_run_plan_retryable_error_is_reported_and_others_continue() -> None:
    mcp = FakeMcp(
        {"env.air_quality": [ToolError("source_unavailable", "x"), env({"index": 20}, "xvpca", "official_dataset")]}
    )

    got = await collect("air_quality", mcp)

    assert len(got.retryable) == 1 and len(got.observations) == 2


async def test_run_plan_non_retryable_error_is_skipped_not_retried() -> None:
    got = await collect("sea_view", FakeMcp({"view.visibility": ToolError("out_of_region", "вне Барселоны")}))

    assert (got.observations, got.retryable, len(got.skipped)) == ([], [], 1)


async def test_run_plan_text_extract_without_quote_is_dropped() -> None:
    mcp = FakeMcp(
        {
            "text.extract": env(
                {"items": [{"feature_code": "pool", "value": True, "quote": ""}]}, "hotel_website", "text_extract"
            )
        }
    )

    got = await collect("pool", FakeMcp({**mcp.answers, "knowledge.hotel_tags": env({"tags": {}}, "osm", "osm_tag")}))

    assert [o.method for o in got.observations] == ["osm_tag"] and len(got.skipped) == 1


async def test_run_plan_text_extract_keeps_quote_in_evidence() -> None:
    items = {"items": [{"feature_code": "pool", "value": True, "quote": "Nuestro bonito pool"}]}
    got = await collect(
        "pool",
        FakeMcp(
            {
                "text.extract": env(items, "hotel_website", "text_extract"),
                "knowledge.hotel_tags": env({"tags": {"swimming_pool": "yes"}}, "osm", "osm_tag"),
            }
        ),
    )

    texts = [o for o in got.observations if o.method == "text_extract"]
    assert texts[0].evidence["quote"] == "Nuestro bonito pool" and texts[0].value is True
    assert [o.value for o in got.observations if o.method == "osm_tag"] == [True]


async def test_run_plan_num_transform_parses_osm_stars_string() -> None:
    mcp = FakeMcp(
        {
            "knowledge.registry_record": env({"found": True, "stars": 4}, "tourism_registry", "official_dataset"),
            "knowledge.hotel_tags": env({"tags": {"stars": "4S"}}, "osm", "osm_tag"),
        }
    )

    got = await collect("stars_official", mcp)

    assert sorted(o.value for o in got.observations) == [4, 4.0]


async def test_run_plan_timeout_raises() -> None:
    class Slow(FakeMcp):
        async def call(self, tool, args):
            import asyncio

            await asyncio.sleep(1)

    with pytest.raises(TimeoutError):
        await collect("sea_view", Slow(), timeout_s=0.05)


@pytest.mark.parametrize(
    "message",
    [
        "OpenCellID: нет ключа OPENCELLID_API_KEY",
        "OTP не настроен (OTP_URL)",
        "источник не поддерживается",
        "LLM недоступна: нет записи в кассете для text_extract",
        "LLM недоступна: FakeLLM: нет ответа для text_extract",
    ],
)
async def test_run_plan_unconfigured_source_is_skipped_without_retry(message: str) -> None:
    got = await collect("sea_view", FakeMcp({"view.visibility": ToolError("source_unavailable", message)}))

    assert (got.observations, got.retryable, len(got.skipped)) == ([], [], 1)


async def test_run_plan_rate_limit_stays_retryable() -> None:
    got = await collect("sea_view", FakeMcp({"view.visibility": ToolError("rate_limited", "локальный лимит")}))

    assert len(got.retryable) == 1 and got.skipped == []


@pytest.mark.parametrize("message", ["osm: HTTP 403", "wikidata: HTTP 410"])
async def test_run_plan_blocked_source_is_skipped_without_retry(message: str) -> None:
    got = await collect("sea_view", FakeMcp({"view.visibility": ToolError("source_unavailable", message)}))

    assert (got.observations, got.retryable, len(got.skipped)) == ([], [], 1)


@pytest.mark.parametrize("code", ["night_pharmacy", "store_24h", "late_food", "cafe_nearby", "pediatric_hospital"])
async def test_run_plan_nothing_in_radius_gives_radius_and_beyond_flag(code: str) -> None:
    tool = spec_of(code).tool_hints[0].tool
    radius = spec_of(code).tool_hints[0].args["radius_m"]

    got = await collect(code, FakeMcp({tool: env({"found": False, "distance_m": None, "name": None})}))

    (o,) = got.observations
    assert (o.value, o.details) == (radius, {"beyond_radius": True})


async def test_run_plan_found_object_ignores_if_none() -> None:
    got = await collect("night_pharmacy", FakeMcp({"geo.nearest_open": env({"found": True, "distance_m": 340.0})}))

    assert [(o.value, o.details) for o in got.observations] == [(340.0, {})]


@pytest.mark.parametrize("value", [{"made_up": True}, [True], "yes", float("nan")])
async def test_invalid_tool_value_is_not_persisted_as_boolean(value):
    got = await collect("sea_view", FakeMcp({"view.visibility": env({"visible": value}, "dsm_view")}))
    assert not got.observations and got.skipped
