"""Сценарии: части составного признака собираются по лучшим юнитам отеля и попадают в FeatureMatch."""

from odin_api.application.scenario_parts import part_codes, scenario_index
from odin_api.application.search_progress import match_view
from odin_api.domain.models import CatalogEntry, Match, Ranked


def _entry(code: str, composite_of: tuple[str, ...] = ()) -> CatalogEntry:
    return CatalogEntry(code=code, title=code, composite_of=composite_of)


def _view(hotel: str, code: str, *, value: object, status: str = "known", label: str | None = None) -> dict:
    return {
        "hotel_id": hotel,
        "feature_code": code,
        "title": f"Title {code}",
        "value": value,
        "status": status,
        "confidence": 0.8,
        "unit_label": label,
        "details": {},
    }


def _ranked(code: str, hotel: str = "h1") -> Ranked:
    m = Match(feature_code=code, status="match", required=True, confidence=0.9)
    return Ranked(hotel_id=hotel, name="H", score=1.0, matches=(m,))


def test_part_codes_union_of_composites_only():
    entries = {
        "romantic": _entry("romantic", ("sunset", "sea")),
        "plain": _entry("plain"),
    }
    ranked = [_ranked("romantic"), _ranked("plain")]
    assert part_codes(ranked, entries) == ["sea", "sunset"]


def test_scenario_index_orders_parts_like_catalog_and_picks_best_unit():
    entries = {"romantic": _entry("romantic", ("sunset", "sea", "quiet"))}
    ranked = [_ranked("romantic")]
    views = [
        _view("h1", "sunset", value=True, label="западный фасад"),
        # два юнита тишины: тихий фасад должен победить шумный
        _view("h1", "quiet", value=False, status="known", label="южный фасад"),
        _view("h1", "quiet", value=True, status="known", label="северный фасад"),
    ]
    index = scenario_index(views, ranked, entries)
    parts = index[("h1", "romantic")]
    assert [p["feature_code"] for p in parts] == ["sunset", "sea", "quiet"]
    assert parts[0]["unit_label"] == "западный фасад"
    quiet = parts[2]
    assert (quiet["value"], quiet["unit_label"]) == (True, "северный фасад")
    # части без значений — unknown, а не пропуск: сценарий всегда разобран целиком
    assert parts[1]["status"] == "unknown"
    assert parts[1]["value"] is None


def test_match_view_attaches_parts_only_for_composite():
    entries = {"romantic": _entry("romantic", ("sunset",)), "plain": _entry("plain")}
    parts = [
        {
            "feature_code": "sunset",
            "title": "Title sunset",
            "status": "known",
            "value": True,
            "confidence": 0.8,
            "unit_label": None,
        }
    ]
    m = Match(feature_code="romantic", status="match", required=True)
    assert match_view(m, entries, {}, parts)["parts"] == parts
    assert "parts" not in match_view(Match(feature_code="plain", status="match", required=True), entries, {})
    # составной признак без догруженных значений получает пустой разбор, а не отсутствие поля
    assert match_view(m, entries, {})["parts"] == []
