from datetime import UTC, datetime

import pytest
from fakes import CONTRACTS, FakeMcp, make_ctx, spec_of
from odin_common.catalog import ToolHint
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

from odin_agents.application.llm_call import Budget
from odin_agents.application.plan import make_plan, validate_plan, validate_step
from odin_agents.application.ports import DeadLetter
from odin_agents.infrastructure.files import load_tools

TOOLS = load_tools(CONTRACTS)
SEA = spec_of("sea_view")
GOOD = {
    "tool": "view.visibility",
    "args_json": '{"unit_id": "{unit_id}", "target": "sea"}',
    "value_path": "result.visible",
    "transform": None,
    "details_paths_json": "{}",
}


def hint(**kw):
    base = {
        "tool": "view.visibility",
        "args": {"unit_id": "{unit_id}", "target": "sea"},
        "value_path": "result.visible",
    }
    return ToolHint(**{**base, **kw})


@pytest.mark.parametrize(
    ("step", "fragment"),
    [
        (hint(tool="view.teleport"), "нет в contracts"),
        (hint(args={"unit_id": "{unit_id}"}), "target: обязательный"),
        (hint(args={"unit_id": "{unit_id}", "target": "moon"}), "target"),
        (hint(args={"unit_id": "{unit_id}", "target": "sea", "zzz": 1}), "нет такого аргумента"),
        (hint(value_path="result.nothing"), "нет поля"),
        (hint(value_path="result.share"), "не даёт тип"),
        (hint(transform="rot13"), "неизвестный transform"),
    ],
)
def test_validate_step_rejects_bad_plans_with_reason(step, fragment) -> None:
    errors = validate_step(step, SEA, TOOLS)

    assert any(fragment in e for e in errors), errors


def test_validate_step_accepts_good_step() -> None:
    assert validate_step(hint(), SEA, TOOLS) == []


def test_validate_plan_empty_and_too_long_are_errors() -> None:
    assert validate_plan([], SEA, TOOLS, 3) == ["план пуст"]
    assert "лимита" in validate_plan([hint()] * 4, SEA, TOOLS, 3)[0]


async def test_make_plan_without_llm_uses_tool_hints() -> None:
    steps, by = await make_plan(SEA, TOOLS, FakeLLM(), Budget())

    assert (by, [s.tool for s in steps]) == ("hints", ["view.visibility"])


async def test_make_plan_valid_llm_plan_is_used() -> None:
    steps, by = await make_plan(SEA, TOOLS, FakeLLM({"plan": {"steps": [GOOD]}}), Budget())

    assert by == "llm" and steps[0].args["target"] == "sea"


async def test_make_plan_invalid_then_valid_retries_with_error_text() -> None:
    answers = [{"steps": [{**GOOD, "tool": "view.sky_openness"}]}, {"steps": [GOOD]}]
    llm = FakeLLM({"plan": lambda req: answers.pop(0)})

    steps, by = await make_plan(SEA, TOOLS, llm, Budget())

    assert by == "llm" and len(llm.requests) == 2
    assert "отклонён валидатором" in llm.requests[1].user


async def test_make_plan_llm_always_invalid_falls_back_to_catalog_hints() -> None:
    bad = {"steps": [{**GOOD, "value_path": "result.nope"}]}

    steps, by = await make_plan(SEA, TOOLS, FakeLLM({"plan": bad}), Budget(llm_attempts=3))

    assert by == "hints" and steps == list(SEA.tool_hints)


async def test_make_plan_llm_always_invalid_without_hints_is_dead_letter() -> None:
    bad = {"steps": [{**GOOD, "value_path": "result.nope"}]}
    bare = SEA.model_copy(update={"tool_hints": [], "ask_hotelier": None})

    with pytest.raises(DeadLetter):
        await make_plan(bare, TOOLS, FakeLLM({"plan": bad}), Budget(llm_attempts=3))


async def test_make_plan_token_budget_exhausted_without_hints_is_dead_letter() -> None:
    bad = {"steps": [{**GOOD, "value_path": "result.nope"}]}
    bare = SEA.model_copy(update={"tool_hints": [], "ask_hotelier": None})

    with pytest.raises(DeadLetter, match="бюджет"):
        await make_plan(bare, TOOLS, FakeLLM({"plan": bad}), Budget(max_tokens=25, llm_attempts=5))


async def test_job_budget_is_shared_between_llm_calls_of_one_task() -> None:
    ctx = make_ctx(None, FakeMcp(), FixedClock(datetime(2026, 1, 1, tzinfo=UTC)))
    ctx.limits.begin_job()

    assert ctx.limits.budget() is ctx.limits.budget()
    ctx.limits.budget().spend(5)
    assert ctx.limits.budget().tokens == 5


async def test_make_plan_ask_only_feature_has_empty_plan() -> None:
    steps, by = await make_plan(spec_of("crib_available"), TOOLS, FakeLLM(), Budget())

    assert (steps, by) == ([], "ask_only")
