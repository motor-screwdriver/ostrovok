"""M6: события на даты поездки — пересчёт через MCP для лучших кандидатов, деградация, клиент MCP."""

from datetime import date

import httpx

from odin_api.application.trip_events import with_trip_events
from odin_api.domain.models import Candidate, Condition, ParsedQuery, UnitValue
from odin_api.domain.scoring import rank
from odin_api.domain.trip import Trip
from odin_api.infrastructure.mcp_events import McpEvents

TRIP = Trip(date(2026, 7, 1), date(2026, 7, 5))


def ev(unit, value):
    return UnitValue(unit, "hotel", "отель", "events_on_dates", value, {}, 0.8, "known", (f"o-{unit}",))


def cand(hotel, stored, extra=()):
    return Candidate(hotel, hotel.upper(), (ev(f"u-{hotel}", stored), *extra))


class FakeEvents:
    def __init__(self, counts, fail=()):
        self.counts, self.fail, self.calls = counts, set(fail), []

    async def events(self, unit_ids, date_from, date_to):
        self.calls.append((unit_ids, date_from, date_to))
        return {u: {"count": self.counts[u], "names": ["Фестиваль"]} for u in unit_ids if u not in self.fail}


QUERY = ParsedQuery(must=[Condition(feature_code="events_on_dates", op="lte", value=0)])


async def test_events_are_recounted_for_trip_dates_and_decide_the_match():
    cands = [cand("a", 138), cand("b", 5)]  # сохранённое: у обоих много событий
    events = FakeEvents({"u-a": 0, "u-b": 3})

    pool, degraded = await with_trip_events(events, cands, QUERY, TRIP, 10)
    ranked = rank(pool, QUERY, 10, TRIP)

    assert degraded == [] and events.calls[0][1:] == ("2026-07-01", "2026-07-05")
    assert [r.hotel_id for r in ranked] == [
        "a"
    ]  # b на даты поездки не подходит, a — подходит, хотя по сохранённому нет
    match = ranked[0].matches[0]
    assert match.value == 0 and match.details["trip_dates"] == "01.07–05.07" and match.status == "match"


async def test_mcp_failure_degrades_to_stored_values():
    cands = [cand("a", 0), cand("b", 5)]
    events = FakeEvents({"u-a": 0, "u-b": 0}, fail={"u-b"})

    pool, degraded = await with_trip_events(events, cands, QUERY, TRIP, 10)

    assert degraded == ["mcp:city"]
    assert {c.hotel_id: c.values[0].value for c in pool} == {"a": 0, "b": 5}


async def test_without_mcp_client_candidates_stay_and_service_is_degraded():
    cands = [cand("a", 0)]

    assert await with_trip_events(None, cands, QUERY, TRIP, 10) == (cands, ["mcp:city"])


async def test_only_best_candidates_by_other_conditions_are_sent_to_mcp():
    quiet = [UnitValue("q", "hotel", "отель", "quiet_side", True, {}, 0.9, "known", ("oq",))]
    query = ParsedQuery(
        must=[Condition(feature_code="events_on_dates", op="lte", value=0)],
        nice=[Condition(feature_code="quiet_side", op="eq", value=True)],
    )
    cands = [cand(f"h{i:02d}", 0, quiet if i < 3 else ()) for i in range(100)]
    events = FakeEvents({f"u-h{i:02d}": 0 for i in range(100)})

    pool, _ = await with_trip_events(events, cands, query, TRIP, 5)

    assert len(pool) == 40 and len(events.calls[0][0]) == 40
    assert {"h00", "h01", "h02"} <= {c.hotel_id for c in pool}  # лучшие по тишине попали в пул


def make_client(handler):
    return McpEvents("http://mcp", client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def rpc(count, items=()):
    body = {"result": {"count": count, "items": [{"name": n} for n in items]}}
    return {"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": body, "isError": False}}


async def test_mcp_client_calls_events_near_with_dates_and_reads_count():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(200, json=rpc(2, ["A", "B", "C", "D"]))

    got = await make_client(handler).events(["u1"], "2026-07-01", "2026-07-05")

    import json

    sent = json.loads(seen[0].content)["params"]
    assert seen[0].url.path == "/city/mcp" and sent["name"] == "events_near"
    assert sent["arguments"] == {"unit_id": "u1", "radius_m": 1000, "date_from": "2026-07-01", "date_to": "2026-07-05"}
    assert got == {"u1": {"count": 2, "names": ["A", "B", "C"]}}


async def test_mcp_client_skips_failed_units_instead_of_raising():
    def handler(request):
        unit = request.content.decode()
        if "bad500" in unit:
            return httpx.Response(500)
        if "badtool" in unit:
            return httpx.Response(200, json={"result": {"isError": True, "content": []}})
        if "down" in unit:
            raise httpx.ConnectError("нет связи")
        return httpx.Response(200, json=rpc(0))

    got = await make_client(handler).events(["ok", "bad500", "badtool", "down"], "2026-07-01", "2026-07-02")

    assert got == {"ok": {"count": 0, "names": []}}
