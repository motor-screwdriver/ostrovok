"""Действующие записи city-слоёв: события без дат не считаются, стройки без дат — да."""

from datetime import date

from odin_mcp.application.tools_city import _active
from odin_mcp.domain.model import Feature


def feat(vf, vt):
    return Feature("1", "x", {"_valid_from": vf, "_valid_to": vt}, 1.0, 0.0, 0.0)


def test_undated_event_is_not_active_but_undated_construction_is():
    d = date(2026, 10, 24)

    assert _active(feat(None, None), d, d, dated_only=True) is False
    assert _active(feat(None, None), d, d) is True


def test_interval_overlap():
    f = feat("2026-10-20T00:00:00+00:00", "2026-10-30T00:00:00+00:00")

    assert _active(f, date(2026, 10, 29), date(2026, 11, 5), dated_only=True)
    assert not _active(f, date(2026, 11, 1), date(2026, 11, 5), dated_only=True)
