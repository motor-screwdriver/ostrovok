"""Когда спрашивать отельера: конфликт, пробел, низкая уверенность, устаревший факт только от отельера."""

import pytest
from fakes import spec_of

from odin_agents.application.collect_jobs import ask_reason
from odin_agents.domain.fold import Folded


def folded(status: str, value: object = True, conflict: bool = False) -> Folded:
    return Folded(value, {}, 0.5, status, conflict, None, [], None)  # type: ignore[arg-type]


PETS, SEA = spec_of("pets_allowed"), spec_of("romantic_sunset_stay")


@pytest.mark.parametrize(
    ("spec", "f", "reason"),
    [
        (PETS, folded("conflict", conflict=True), "conflict"),
        (PETS, folded("unknown", None), "missing"),
        (PETS, folded("unknown", True), "low_confidence"),
        (PETS, folded("known"), None),
        (PETS, folded("stale", None), None),  # у pets_allowed есть инструменты, последнее значение не от отельера
        (SEA, folded("unknown", None), None),
    ],
)
def test_ask_reason_table(spec, f, reason) -> None:
    assert SEA.ask_hotelier is None
    assert ask_reason(spec, f) == reason


def test_conflict_without_own_question_is_asked_but_missing_is_not() -> None:
    floors = spec_of("floors")

    assert floors.ask_hotelier is None
    assert ask_reason(floors, folded("conflict", conflict=True)) == "conflict"
    assert ask_reason(floors, folded("unknown", None)) is None


def test_composite_conflict_is_never_asked() -> None:
    comp = spec_of("family_quiet")

    assert comp.composite_of
    assert ask_reason(comp, folded("conflict", conflict=True)) is None


def test_stale_fact_known_only_to_hotelier_is_asked_again() -> None:
    crib = spec_of("crib_available")
    assert crib.ask_hotelier is not None and not crib.tool_hints

    assert ask_reason(crib, folded("stale")) == "stale"


def test_stale_fact_last_answered_by_hotelier_is_asked_again() -> None:
    f = Folded(True, {}, 0.5, "stale", False, None, [], None, "hotelier")

    assert ask_reason(PETS, f) == "stale"
    assert ask_reason(SEA, f) is None  # составной через части
