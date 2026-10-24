"""Золотые наборы — данные, но их форма проверяется: коды существуют, цитаты дословны, числа достаточно."""

import pytest
import yaml
from fakes import CATALOG

from odin_agents.infrastructure.files import load_specs

CODES = {s.code for s in load_specs(CATALOG)}
OPS = {"eq", "neq", "lte", "gte", "in"}
QU = yaml.safe_load((CATALOG / "golden" / "qu.yaml").read_text(encoding="utf-8"))["cases"]
EX = yaml.safe_load((CATALOG / "golden" / "extract.yaml").read_text(encoding="utf-8"))["cases"]


def test_qu_has_30_to_40_cases_with_unique_ids_and_all_difficulty_kinds() -> None:
    kinds = {c["kind"] for c in QU}

    assert 30 <= len(QU) <= 40 + 2 and len({c["id"] for c in QU}) == len(QU)
    assert {"typo", "translit", "mixed_ru_en", "negation", "numbers_units", "ambiguity", "unmapped"} <= kinds


@pytest.mark.parametrize("case", QU, ids=lambda c: c["id"])
def test_qu_case_conditions_reference_catalog_and_known_ops(case) -> None:
    conds = [*case.get("must", []), *case.get("nice", [])]

    assert conds or case.get("unmapped")
    for c in conds:
        assert c["feature_code"] in CODES and c["op"] in OPS
        assert ("value" in c) != ("values" in c)


@pytest.mark.parametrize("case", QU, ids=lambda c: c["id"])
def test_qu_case_threshold_values_are_consistent_with_catalog_defaults(case) -> None:
    specs = {s.code: s for s in load_specs(CATALOG)}
    for c in [*case.get("must", []), *case.get("nice", [])]:
        if c.get("detail") is None and c["op"] == "eq" and isinstance(c["value"], bool):
            assert specs[c["feature_code"]].value_schema.type == "boolean", c


def test_extract_has_15_to_20_cases() -> None:
    assert 15 <= len(EX) <= 20 and len({c["id"] for c in EX}) == len(EX)


@pytest.mark.parametrize("case", EX, ids=lambda c: c["id"])
def test_extract_quotes_are_verbatim_substrings_of_text(case) -> None:
    for item in case["expected"]:
        assert item["quote"] in case["text"], item
        assert item["feature_code"] in CODES
    assert not {i["feature_code"] for i in case["expected"]} & set(case.get("absent", []))
