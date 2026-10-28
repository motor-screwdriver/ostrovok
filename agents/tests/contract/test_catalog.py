"""Каталог признаков как контракт: каждый YAML валиден, ссылается только на существующие инструменты и не расходится с типами."""

import pytest
import yaml
from fakes import CATALOG, CONTRACTS
from odin_common.catalog import FeatureSpec

from odin_agents.application.lexicon import match_lexicon, spec_from_entry
from odin_agents.application.plan import validate_plan
from odin_agents.infrastructure.files import load_lexicon, load_specs, load_tools

SPECS = load_specs(CATALOG)
TOOLS = load_tools(CONTRACTS)
BY_CODE = {s.code: s for s in SPECS}
LEXICON = load_lexicon(CATALOG)


def test_catalog_has_vertical_slice_and_breadth() -> None:
    slice_codes = {"sea_view", "sunset_view", "quiet_side", "walk_to_beach", "air_quality", "pets_allowed"}

    assert slice_codes <= set(BY_CODE) and len(SPECS) >= 40
    assert len(BY_CODE) == len(SPECS)  # коды уникальны


@pytest.mark.parametrize("spec", [s for s in SPECS if s.tool_hints], ids=lambda s: s.code)
def test_tool_hints_use_existing_tools_valid_args_and_matching_types(spec: FeatureSpec) -> None:
    errors = validate_plan(list(spec.tool_hints), spec, TOOLS, max_steps=8)

    assert errors == []


@pytest.mark.parametrize("spec", SPECS, ids=lambda s: s.code)
def test_spec_is_collectable_or_askable_or_composite(spec: FeatureSpec) -> None:
    assert spec.tool_hints or spec.ask_hotelier or spec.composite_of


@pytest.mark.parametrize("spec", [s for s in SPECS if s.ask_hotelier], ids=lambda s: s.code)
def test_ask_hotelier_value_field_is_declared_and_template_formats(spec: FeatureSpec) -> None:
    ask = spec.ask_hotelier

    assert ask.value_field in ask.fields
    assert ask.template_ru.format(unit_label="западный фасад")


@pytest.mark.parametrize("spec", [s for s in SPECS if s.composite_of], ids=lambda s: s.code)
def test_composite_parts_exist_and_are_not_composite(spec: FeatureSpec) -> None:
    assert all(p in BY_CODE and not BY_CODE[p].composite_of for p in spec.composite_of)
    assert spec.value_schema.type == "boolean" and not spec.tool_hints


# rooms_facing — служебный ответ отельера (диапазон номеров), искать по нему нечего
NOT_SEARCHABLE = {"rooms_facing"}


def test_every_feature_has_search_synonyms_in_russian() -> None:
    assert [s.code for s in SPECS if not s.query.synonyms_ru and s.code not in NOT_SEARCHABLE] == []


def test_lexicon_has_at_least_30_valid_unique_entries() -> None:
    codes = [e["code"] for e in LEXICON]

    assert len(codes) >= 30 and len(set(codes)) == len(codes)
    for entry in LEXICON:
        spec = spec_from_entry(entry)
        assert validate_plan(list(spec.tool_hints), spec, TOOLS, 8) == [], entry["code"]
        assert (spec.status, spec.created_by) == ("experimental", "agent")


@pytest.mark.parametrize("entry", LEXICON, ids=lambda e: e["code"])
def test_lexicon_every_entry_is_found_by_its_first_phrase(entry) -> None:
    found = match_lexicon(entry["phrases"][0], LEXICON)

    assert found is not None and found["code"] == entry["code"]


def test_lexicon_new_feature_demo_is_not_in_seed_catalog() -> None:
    assert "gym_nearby" not in BY_CODE


def test_charging_search_example_is_ready_in_seed_catalog() -> None:
    spec = BY_CODE["ev_charging_nearby"]
    assert spec.query.default_op == "lte" and spec.query.default_value == 500
    assert "зарядка для электромобиля" in spec.query.synonyms_ru
    assert spec.tool_hints[0].args["filter"]["tags"] == {"amenity": "charging_station"}


def test_trust_yaml_covers_all_methods_and_is_consistent() -> None:
    raw = yaml.safe_load((CATALOG / "trust.yaml").read_text(encoding="utf-8"))

    assert set(raw["method_priority"]) == set(raw["method_quality"])
    assert all(0 < v <= 1 for v in {**raw["source_reliability"], **raw["method_quality"]}.values())
