"""Исходы collect-задачи в result: found / no_data / source_unavailable (limit_wait и техотказ — в очереди)."""

from datetime import UTC, datetime

from odin_agents.application.collect import Collected
from odin_agents.application.collect_jobs import _report
from odin_agents.application.ports import NewObs

NOW = datetime(2026, 10, 1, tzinfo=UTC)


def obs(value: object) -> NewObs:
    return NewObs(
        unit_id="u",
        feature_code="f",
        value=value,  # type: ignore[arg-type]
        source="osm",
        source_version="v1",
        method="geo_compute",
        confidence=0.5,
        observed_at=NOW,
        idempotency_key="k",
    )


def test_report_outcomes() -> None:
    assert _report(Collected(observations=[obs(True)]), 1)["outcome"] == "found"
    assert _report(Collected(observations=[obs(None)]), 1)["outcome"] == "no_data"
    assert _report(Collected(retryable=["timeout: x"]), 0)["outcome"] == "source_unavailable"
    assert _report(Collected(skipped=["t: HTTP 403"]), 0)["outcome"] == "source_unavailable"
    assert _report(Collected(), 0)["outcome"] == "no_data"
