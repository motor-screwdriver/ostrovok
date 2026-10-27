"""«Какой номер просить»: лучшая сторона здания, этаж и тексты просьбы на ресепшен."""

from typing import Any

from odin_api.domain.room_request import room_request

UNITS = [
    {"id": "h", "level": "hotel", "label": "отель"},
    {"id": "w", "level": "facade", "label": "фасад W", "facade_side": "W", "azimuth_deg": 270.0},
    {"id": "e", "level": "facade", "label": "фасад E", "facade_side": "E", "azimuth_deg": 90.0},
]


def fv(code: str, unit: str, value: Any = True, floor: int | None = None, **over: Any) -> dict[str, Any]:
    titles = {"sea_view": "Вид на море", "sunset_view": "Закат из окна", "quiet_side": "Тихая сторона"}
    return {"feature_code": code, "unit_id": unit, "value": value, "status": "known", "title": titles.get(code, code),
            "details": {"from_floor": floor} if floor is not None else {}, **over}  # fmt: skip


def test_side_with_most_wishes_and_its_floor() -> None:
    features = [fv("sunset_view", "w", floor=5), fv("quiet_side", "w"), fv("sea_view", "e", floor=2)]

    r = room_request(UNITS, features, ["sunset_view", "quiet_side"])

    assert (r["available"], r["side"], r["min_floor"], r["missing"]) == (True, "W", 5, [])
    assert r["texts"]["en"] == (
        "Hello! Could we please have a room facing west, where we can watch the sunset, "
        "on the quiet side of the building, on the 5th floor or higher? Thank you!"
    )
    assert "orientada al oeste" in r["texts"]["es"] and "planta 5 o superior" in r["texts"]["es"]
    assert r["texts"]["ru"].startswith("Здравствуйте! Можно, пожалуйста, номер окнами на запад")


def test_unknown_false_and_hotel_level_values_do_not_count() -> None:
    features = [
        fv("sea_view", "e", value=False),
        fv("sunset_view", "w", status="unknown"),
        fv("quiet_side", "h"),  # не фасад
    ]

    r = room_request(UNITS, features, ["sea_view"])

    assert (r["available"], r["side"], r["texts"], r["missing"]) == (False, None, {}, ["sea_view"])


def test_hotelier_attested_and_agent_landmark_feature() -> None:
    attested = fv("sea_view", "e", status="unknown", details={"verification_status": "hotelier_attested"})
    torre = fv("view_torre_glories_ab12cd", "e", floor=11, title="Вид на Torre Glòries")

    r = room_request(UNITS, [attested, torre], ["sea_view", "view_torre_glories_ab12cd"])

    assert r["side"] == "E" and r["min_floor"] == 11 and r["missing"] == []
    assert "with a sea view, with a view of Torre Glòries, on the 11th floor or higher" in r["texts"]["en"]


def test_missing_wish_is_reported_and_tie_prefers_lower_floor() -> None:
    features = [fv("sea_view", "w", floor=8), fv("sea_view", "e", floor=3)]

    r = room_request(UNITS, features, ["sea_view", "quiet_side"])

    assert (r["side"], r["min_floor"], r["missing"]) == ("E", 3, ["quiet_side"])


def test_without_codes_agent_landmark_does_not_raise_the_floor() -> None:
    torre = fv("view_torre_glories_ab12cd", "e", floor=11, title="Вид на Torre Glòries")

    default = room_request(UNITS, [fv("sea_view", "e", floor=2), torre], [])
    asked = room_request(UNITS, [fv("sea_view", "e", floor=2), torre], ["view_torre_glories_ab12cd"])

    assert (default["min_floor"], [w["feature_code"] for w in default["wishes"]]) == (2, ["sea_view"])
    assert asked["min_floor"] == 11
