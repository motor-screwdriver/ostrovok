"""Этаж номера по его номеру и вид фасада, который достаётся номеру."""

from odin_agents.domain.rooms import room_floor, room_value


def test_floor_from_room_number() -> None:
    assert (room_floor("номер 501"), room_floor("номер 1205"), room_floor("номер 12"), room_floor("люкс")) == (
        5,
        12,
        None,
        None,
    )


def test_room_below_view_floor_does_not_inherit_the_view() -> None:
    details = {"from_floor": 5, "share": 0.4}

    assert room_value(True, details, 3) == (False, {**details, "room_floor": 3, "below_from_floor": True})
    assert room_value(True, details, 6) == (True, {**details, "room_floor": 6})
    assert room_value(True, details, None) == (True, details)  # этаж неизвестен — как у фасада
    assert room_value(False, {}, 2) == (False, {"room_floor": 2})
