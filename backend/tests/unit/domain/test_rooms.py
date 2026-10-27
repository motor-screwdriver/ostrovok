"""Номера в поиске и сравнении: сводка «подходят номера 501–510» и номера в ячейке сравнения."""

from odin_api.domain.compare import CellIn, compare_rows
from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.rooms import compress, room_number, split_rooms
from odin_api.domain.scoring import score_candidate

SEA = Condition(feature_code="sea_view", op="eq", value=True)
QUIET = Condition(feature_code="quiet_side", op="eq", value=True)


def uv(unit: str, level: str, label: str, code: str, value: object, side: str = "W") -> UnitValue:
    return UnitValue(unit_id=unit, level=level, label=label, feature_code=code, value=value,  # type: ignore[arg-type]
                     confidence=0.8, status="known", facade_side=side)  # fmt: skip


def test_compress_and_room_number() -> None:
    assert compress(["503", "501", "502", "601", "603"]) == "501–503, 601, 603"
    assert compress([]) == ""
    assert (room_number("номер 501"), room_number("западный фасад"), room_number(None)) == ("501", None, None)


def test_search_result_says_which_rooms_match_all_room_conditions() -> None:
    values = [
        uv("w", "facade", "западный фасад", "sea_view", True),
        uv("w", "facade", "западный фасад", "quiet_side", True),
        uv("r301", "room", "номер 301", "sea_view", False),  # ниже этажа, с которого видно море
        uv("r501", "room", "номер 501", "sea_view", True),
        uv("r501", "room", "номер 501", "quiet_side", True),
        uv("r502", "room", "номер 502", "sea_view", True),
        uv("r502", "room", "номер 502", "quiet_side", True),
    ]
    facades, rooms = split_rooms(values)

    ranked = score_candidate(Candidate("h", "Hotel", tuple(facades), tuple(rooms)), ParsedQuery(must=[SEA, QUIET]))

    assert ranked is not None and ranked.rooms == {"rooms": "501–502", "count": 2, "total": 3}
    assert all(m.unit_label == "западный фасад" for m in ranked.matches)  # лучший юнит — по-прежнему фасад


def test_no_room_summary_without_rooms_or_room_conditions() -> None:
    hotel = uv("h", "hotel", "отель", "pets_allowed", True)
    room = uv("r501", "room", "номер 501", "sea_view", True)
    pets = ParsedQuery(must=[Condition(feature_code="pets_allowed", op="eq", value=True)])

    assert score_candidate(Candidate("h", "Hotel", (hotel,)), ParsedQuery(must=[SEA])).rooms is None  # type: ignore[union-attr]
    assert score_candidate(Candidate("h", "Hotel", (hotel,), (room,)), pets).rooms is None  # type: ignore[union-attr]


def test_compare_cell_keeps_facade_as_best_and_lists_rooms() -> None:
    def cell(label: str, value: bool) -> CellIn:
        return CellIn("h", "sea_view", "Вид на море", None, value, status="known", confidence=0.8, unit_label=label)

    cells = [cell("западный фасад", True), cell("восточный фасад", False), cell("номер 501", True),
             cell("номер 502", True), cell("номер 301", False)]  # fmt: skip

    (row,) = compare_rows(["h"], cells)

    c = row["cells"][0]
    assert (c["unit_label"], c["units_total"], c["units_positive"]) == ("западный фасад", 2, 1)
    assert (c["rooms_total"], c["rooms_positive"]) == (3, "501–502")
