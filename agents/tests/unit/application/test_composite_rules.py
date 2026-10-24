"""Составной признак: условие части, правило свёртки, отбраковка утверждений LLM со ссылкой в пустоту."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fakes import FakeMcp, make_ctx, spec_of
from odin_common.clock import FixedClock
from odin_common.llm.fake import FakeLLM

from odin_agents.application.composite import decide, part_state, rule_confidence, rule_value, satisfied
from odin_agents.application.ports import DeadLetter

SPEC = spec_of("romantic_sunset_stay")
NOISE = spec_of("night_leisure_noise")


def part(code: str, ok: bool | None, ids: list[str]) -> dict:
    return {"code": code, "value": ok, "ok": ok, "observation_ids": ids}


@pytest.mark.parametrize(
    ("parts", "expected"),
    [
        ([part("a", True, []), part("b", True, [])], True),
        ([part("a", True, []), part("b", False, [])], False),
        ([part("a", None, []), part("b", True, [])], None),
        ([part("a", None, []), part("b", False, [])], False),  # вердикт ясен и без неизвестной части
        ([], True),
    ],
)
def test_rule_value_table(parts, expected) -> None:
    assert rule_value(parts) is expected


@pytest.mark.parametrize("value", [True, False, None])
def test_satisfied_bool_and_missing_pass_through(value) -> None:
    assert satisfied(SPEC, value) is value


def test_satisfied_number_compares_with_part_limit_by_op() -> None:
    lte = NOISE.model_copy(update={"query": NOISE.query.model_copy(update={"default_op": "lte", "default_value": 40})})
    gte = lte.model_copy(update={"query": lte.query.model_copy(update={"default_op": "gte"})})

    assert (satisfied(lte, 40), satisfied(lte, 41)) == (True, False)
    assert (satisfied(gte, 40), satisfied(gte, 39)) == (True, False)


def make(llm: FakeLLM):
    return make_ctx(None, FakeMcp(), FixedClock(datetime(2026, 10, 1, tzinfo=UTC)), llm)


async def test_decide_llm_claim_with_unknown_observation_is_rejected_then_corrected() -> None:
    answers = [
        {"value": True, "claims": [{"text": "вид", "observation_id": "ghost"}]},
        {"value": True, "claims": [{"text": "вид", "observation_id": "o1"}]},
    ]
    llm = FakeLLM({"composite": lambda req: answers.pop(0)})

    value, claims, by = await decide(make(llm), SPEC, [part("a", True, ["o1"])])

    assert (value, by, claims[0]["observation_id"]) == (True, "llm", "o1")
    assert "ghost" in llm.requests[1].user


async def test_decide_llm_always_invents_ids_goes_to_dead_letter() -> None:
    llm = FakeLLM({"composite": {"value": True, "claims": []}})

    with pytest.raises(DeadLetter):
        await decide(make(llm), SPEC, [part("a", True, ["o1"])])


async def test_decide_llm_unavailable_uses_rule_with_real_observation_ids() -> None:
    value, claims, by = await decide(make(FakeLLM()), SPEC, [part("a", True, ["o1", "o2"]), part("b", True, ["o3"])])

    assert (value, by) == (True, "rule")
    assert [c["observation_id"] for c in claims] == ["o1", "o3"]


@pytest.mark.parametrize(
    ("oks", "expected"),
    [
        ([True, False, None], True),  # хоть один ориентир виден
        ([False, False, False], False),
        ([False, None, False], None),  # ещё не по всем есть данные
        ([None, None], None),
        ([], None),
    ],
)
def test_rule_value_any_of_landmarks(oks, expected) -> None:
    assert rule_value([part(f"p{i}", ok, []) for i, ok in enumerate(oks)], any_of=True) is expected


def cpart(ok: bool | None, conf: float) -> dict:
    return {"code": "p", "value": ok, "ok": ok, "confidence": conf, "observation_ids": []}


@pytest.mark.parametrize(
    ("parts", "value", "any_of", "expected"),
    [
        ([cpart(True, 0.9), cpart(True, 0.6)], True, False, 0.6),  # «все части»: держится на слабейшей
        ([cpart(False, 0.8), cpart(True, 0.5)], False, False, 0.8),  # одна ложная часть достаточна
        ([cpart(True, 0.9), cpart(False, 0.7)], True, True, 0.9),  # «любая из»: сильнейшая истинная
        ([cpart(False, 0.9), cpart(False, 0.4)], False, True, 0.4),  # «любая из» ложна: все части
        ([cpart(None, 0.0), cpart(True, 0.7)], True, False, 0.7),
    ],
)
def test_rule_confidence_follows_parts(parts, value, any_of, expected) -> None:
    assert rule_confidence(parts, value, any_of) == expected


class _Repo:
    def __init__(self, values: dict) -> None:
        self.values = values

    async def hotel_units(self, hotel_id):
        return [SimpleNamespace(id="u1", level="hotel")]

    async def get_value(self, unit_id, code):
        return self.values.get(unit_id)


@pytest.mark.parametrize("status", ["unknown", "conflict", "stale"])
async def test_part_state_ignores_values_that_are_not_known(status) -> None:
    cur = SimpleNamespace(value=True, status=status, confidence=0.9, observation_ids=["o"])

    got = await part_state(_Repo({"u1": cur}), "h", SPEC)

    assert (got["ok"], got["value"], got["observation_ids"]) == (None, None, [])


async def test_part_state_known_value_carries_confidence() -> None:
    cur = SimpleNamespace(value=True, status="known", confidence=0.77, observation_ids=["o"])

    got = await part_state(_Repo({"u1": cur}), "h", SPEC)

    assert (got["ok"], got["confidence"], got["observation_ids"]) == (True, 0.77, ["o"])
