"""Предупреждения внимания в выдаче: заметный известный дискомфорт виден в карточке поиска."""

from odin_api.application.attention_warnings import attention_codes, attention_warnings
from odin_api.domain.models import CatalogEntry, Match, Ranked


def _entry(code: str, attention: bool = False, op: str = "eq", value: object = True) -> CatalogEntry:
    return CatalogEntry(code=code, title=code, attention=attention, default_op=op, default_value=value)  # type: ignore[arg-type]


def _view(hotel: str, code: str, value: object, status: str = "known") -> dict:
    return {
        "hotel_id": hotel,
        "feature_code": code,
        "title": f"Title {code}",
        "value": value,
        "status": status,
        "confidence": 0.8,
        "value_unit": None,
        "details": {},
    }


def _ranked(hotel: str) -> Ranked:
    m = Match(feature_code="pool", status="match", required=True, confidence=0.9)
    return Ranked(hotel_id=hotel, name="H", score=1.0, matches=(m,))


def test_attention_codes_lists_only_marked_features_sorted():
    entries = {"noise": _entry("noise", attention=True), "beach": _entry("beach"), "build": _entry("build", True)}
    assert attention_codes(entries) == ["build", "noise"]


def test_warnings_use_comfort_bar_from_catalog():
    entries = {  # планка гостя из каталога: стройка lte 0, шум lte 45 дБ, толпа eq low
        "build": _entry("build", True, "lte", 0),
        "noise": _entry("noise", True, "lte", 45),
        "crowd": _entry("crowd", True, "eq", "low"),
    }
    ranked = [_ranked("h1")]
    views = [
        _view("h1", "build", value=2),  # стройка есть — предупреждаем
        _view("h1", "noise", value=40),  # до 45 дБ — не пугаем
        _view("h1", "crowd", value="low"),  # «низкая» толпа — не пугаем
    ]
    assert attention_warnings(views, ranked, entries) == {"h1": [{"feature_code": "build", "title": "Title build"}]}


def test_warnings_skip_unknown_and_conflict_values():
    entries = {"build": _entry("build", True, "lte", 0)}
    ranked = [_ranked("h1")]
    views = [
        _view("h1", "build", value=None, status="unknown"),
        _view("h1", "build", value=None, status="conflict"),
    ]
    assert attention_warnings(views, ranked, entries) == {}


def test_warnings_capped_at_three_and_missing_hotel_skipped():
    entries = {f"a{i}": _entry(f"a{i}", True, "lte", 0) for i in range(5)}
    ranked = [_ranked("h1"), _ranked("h2")]
    views = [_view("h1", f"a{i}", value=i + 1) for i in range(5)]  # h2 без значений
    out = attention_warnings(views, ranked, entries)
    assert list(out) == ["h1"] and len(out["h1"]) == 3
