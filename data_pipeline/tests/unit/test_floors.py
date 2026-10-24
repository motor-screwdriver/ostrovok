from odin_data.domain.floors import reconcile_floors


def test_parcel_inflated_by_far_tower_is_fixed_only_when_osm_agrees_with_nearby_parts() -> None:
    assert reconcile_floors(25, 15, [14]) == 15  # Hilton Diagonal Mar: башня соседнего здания на том же участке


def test_osm_agreeing_with_parcel_keeps_parcel() -> None:
    assert reconcile_floors(13, 4, [13]) == 13  # Catalonia Rigoletto: отель в высотном корпусе, точка у низкой части


def test_no_osm_evidence_keeps_parcel() -> None:
    assert reconcile_floors(12, 4, []) == 12


def test_small_gap_is_not_a_conflict() -> None:
    assert reconcile_floors(9, 8, [8]) == 9


def test_missing_parts_keep_parcel() -> None:
    assert reconcile_floors(7, None, [3]) == 7 and reconcile_floors(None, 5, [5]) is None
