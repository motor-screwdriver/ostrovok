"""Реальные схемы planner, feature generator и parser поверх Groq HTTP-фейка."""

import json
from datetime import UTC, datetime

import httpx
from fakes import CONTRACTS, FakeMcp, make_ctx, spec_of
from odin_common.clock import FixedClock
from odin_common.llm.groq import GroqLLM
from odin_common.llm.groq_quota import GROQ_MODEL

from odin_agents.application.hotelier_text import parse_reply
from odin_agents.application.llm_call import Budget
from odin_agents.application.new_feature import author_spec
from odin_agents.application.plan import make_plan
from odin_agents.infrastructure.files import load_tools


def provider(data, expected_mode):
    def handler(req):
        assert json.loads(req.content)["response_format"]["type"] == expected_mode
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(data)},
                    }
                ]
            },
        )

    return GroqLLM("test-key", {"smart": GROQ_MODEL, "fast": GROQ_MODEL}, transport=httpx.MockTransport(handler))


async def test_full_tool_catalog_planner_uses_groq():
    llm = provider(
        {
            "steps": [
                {
                    "tool": "view.visibility",
                    "args_json": '{"unit_id":"{unit_id}","target":"sea"}',
                    "value_path": "result.visible",
                    "transform": None,
                    "details_paths_json": "{}",
                }
            ]
        },
        "json_schema",
    )
    steps, by = await make_plan(spec_of("sea_view"), load_tools(CONTRACTS), llm, Budget())
    assert by == "llm" and steps[0].tool == "view.visibility"


async def test_feature_generator_json_mode_validates_full_pydantic_schema():
    data = spec_of("pets_allowed").model_dump(mode="json")
    ctx = make_ctx(None, FakeMcp(), FixedClock(datetime(2026, 10, 24, tzinfo=UTC)))
    ctx.llm = provider(data, "json_object")
    spec, by = await author_spec(ctx, "можно ли с питомцем")
    assert by == "llm" and spec is not None
    assert spec.created_by == "agent" and spec.status == "experimental"


async def test_hotelier_parser_uses_groq_strict_json():
    llm = provider(
        {
            "understood": True,
            "note": "",
            "fields": {
                "allowed": True,
                "species": ["dog"],
                "max_weight_kg": 10,
                "fee_eur_per_night": 15,
            },
        },
        "json_schema",
    )
    result = await parse_reply(llm, spec_of("pets_allowed"), "Можно с собакой?", "Да, до 10 кг, 15 €", Budget())
    assert result["parser"] == "llm" and result["value"] is True
    assert result["details"]["max_weight_kg"] == 10
