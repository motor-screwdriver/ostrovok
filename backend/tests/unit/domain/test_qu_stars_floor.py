"""«5 звёзд», «пять звёзд», «4 stars» — порог категории; «на высоком этаже» — фильтр этажа с 5-го."""

from pathlib import Path

import pytest
from odin_common.catalog import load_catalog

from odin_api.domain.entries import to_entry
from odin_api.domain.qu_rules import parse_rules

CATALOG_DIR = next(p / "catalog" / "features" for p in Path(__file__).resolve().parents if (p / "catalog").is_dir())


@pytest.fixture(scope="module")
def stars() -> list:
    codes = {"stars_official", "sea_view", "pool"}
    return [to_entry(s.code, s.model_dump(mode="json")) for s in load_catalog(CATALOG_DIR) if s.code in codes]


@pytest.mark.parametrize(("text", "value"), [("5 звёзд", 5), ("пять звёзд", 5), ("4 stars hotel", 4), ("звёзд", 4)])
def test_star_count_is_the_threshold(stars, text, value):
    (cond,) = parse_rules(text, stars, []).must

    assert (cond.feature_code, cond.op, cond.value) == ("stars_official", "gte", value)


def test_high_floor_without_number_is_from_fifth_and_leftover_is_clean(stars):
    parsed = parse_rules("5 звёзд с бассейном на крыше, вид на море на высоком этаже", stars, [])

    assert parsed.unit_filter is not None and parsed.unit_filter.floor_from == 5
    assert parsed.unmapped == ["на крыше"]
