from odin_data.domain.selection import Pick, round_robin, select_diverse


def picks(n: int, district: str, coastal: bool = False) -> list[Pick]:
    return [Pick(f"{district}{i}", district, coastal, 1) for i in range(n)]


def test_select_diverse_spreads_over_districts() -> None:
    chosen = select_diverse(picks(10, "a") + picks(10, "b") + picks(10, "c"), 6, coastal_share=0)

    assert sorted(k[0] for k in chosen) == ["a", "a", "b", "b", "c", "c"]


def test_select_diverse_takes_coastal_share_first() -> None:
    chosen = select_diverse(picks(20, "a") + picks(5, "s", coastal=True), 10, coastal_share=0.3)

    assert all(k.startswith("s") for k in chosen[:3])


def test_select_diverse_is_stable_between_calls() -> None:
    data = picks(15, "a") + picks(15, "b")

    assert select_diverse(data, 7) == select_diverse(list(reversed(data)), 7)


def test_select_diverse_returns_all_when_fewer_than_requested() -> None:
    assert len(select_diverse(picks(3, "a"), 10)) == 3
    assert select_diverse(picks(3, "a"), 0) == []


def test_round_robin_prefers_higher_quality() -> None:
    items = [Pick("low", "a", False, 1), Pick("high", "a", False, 4)]

    assert round_robin(items, 1)[0].key == "high"
