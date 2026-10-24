"""Оценка точности QU на золотом наборе catalog/golden/qu.yaml (пишет ai-агент). Маркер eval, `make eval`."""

from pathlib import Path

import pytest
import yaml
from odin_common.catalog import load_catalog

from odin_api.domain.entries import to_entry
from odin_api.domain.qu_rules import parse_rules

GOLDEN = Path(__file__).resolve().parents[4] / "catalog" / "golden" / "qu.yaml"
RULES_THRESHOLD = 0.90  # LLM-режим: 0.90 (проверяется при LLM_MODE=live/record отдельным прогоном)

pytestmark = pytest.mark.eval


def _signature(items):
    return sorted((c["feature_code"], c["op"], c.get("value"), c.get("detail")) for c in items)


@pytest.mark.skipif(not GOLDEN.exists(), reason="catalog/golden/qu.yaml ещё не создан")
def test_rules_accuracy_on_golden_set_meets_threshold(districts):
    catalog = [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(GOLDEN.parents[1] / "features")]
    cases = yaml.safe_load(GOLDEN.read_text(encoding="utf-8"))
    cases = cases["cases"] if isinstance(cases, dict) else cases
    ok = 0
    for case in cases:
        got = parse_rules(case["query"], catalog, districts)
        want = case.get("expected", case)
        mine = {"must": _signature(c.model_dump(exclude_none=True) for c in got.must),
                "nice": _signature(c.model_dump(exclude_none=True) for c in got.nice)}  # fmt: skip
        expected = {"must": _signature(want.get("must", [])), "nice": _signature(want.get("nice", []))}
        ok += mine == expected
        if mine != expected:
            print(f"MISS {case['query']!r}: got {mine} want {expected}")
    accuracy = ok / len(cases)
    print(f"rules accuracy: {accuracy:.2%} ({ok}/{len(cases)})")
    assert accuracy >= RULES_THRESHOLD
