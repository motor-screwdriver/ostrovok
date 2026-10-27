"""Ориентир из Wikidata: разбор SPARQL, выбор кандидата в Барселоне, высоты постройки и холма."""

from odin_mcp.domain import landmark_lookup as ll


def row(qid: str, lon: float, lat: float, height: str | None = None, elev: str | None = None) -> dict[str, object]:
    b: dict[str, object] = {"item": {"value": f"http://www.wikidata.org/entity/{qid}"}, "itemLabel": {"value": qid},
                            "coord": {"value": f"Point({lon} {lat})"}}  # fmt: skip
    if height:
        b["height"] = {"value": height}
    if elev:
        b["elev"] = {"value": elev}
    return b


def test_candidates_keep_search_order_and_largest_height() -> None:
    data = {
        "results": {"bindings": [row("Q1", 2.19, 41.40, "140"), row("Q1", 2.19, 41.40, "144"), row("Q2", 2.1, 41.4)]}
    }

    cands = ll.parse_candidates(data)

    assert [c.qid for c in cands] == ["Q1", "Q2"] and cands[0].height_m == 144.0


def test_pick_skips_far_and_flat_candidates() -> None:
    paris = row("Q243", 2.29, 48.86, "330")
    batllo = row("Q461371", 2.16492, 41.39158, elev="33")  # отметка земли, не холм
    tibidabo = row("Q658271", 2.1186, 41.4225, elev="512")

    picked = ll.pick(ll.parse_candidates({"results": {"bindings": [paris, batllo, tibidabo]}}))

    assert picked is not None and picked.qid == "Q658271"


def test_landmark_heights_for_building_and_hill() -> None:
    (tower,) = ll.parse_candidates({"results": {"bindings": [row("Q336246", 2.1895, 41.4035, "144")]}})
    (hill,) = ll.parse_candidates({"results": {"bindings": [row("Q658271", 2.1186, 41.4225, elev="512")]}})

    t = ll.to_landmark(tower, ground_m=10.0)
    h = ll.to_landmark(hill, ground_m=300.0)

    assert (t.top_m, round(t.base_m, 1)) == (154.0, 67.6)
    assert (h.top_m, h.base_m) == (512.0, 452.0)


def test_name_is_safe_inside_sparql_literal() -> None:
    assert ll.sparql_literal('Torre" } DROP\n') == "Torre  } DROP"
