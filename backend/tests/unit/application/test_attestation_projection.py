"""Read old facts safely while the worker is stopped; source level is independent of confidence."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace as NS

import pytest

from odin_api.infrastructure.knowledge import snapshot

NOW = datetime(2026, 10, 25, tzinfo=UTC)


def fixture(*, actor="hotelier", value=True, version=1, age=0):
    obs = NS(
        id="o",
        unit_id="u",
        feature_code="storage",
        value=value,
        details={},
        confidence=0.95,
        observed_at=NOW - timedelta(days=age),
        method="hotelier",
        source="hotelier",
        evidence={"quote": "Конкретный ответ", "answered_by": actor, "feature_spec_version": version},
    )
    row = NS(
        unit_id="u",
        feature_code="storage",
        value=None,
        details={},
        confidence=0,
        status="unknown",
        observation_ids=["o"],
        next_check_at=None,
        spec_version=1,
        spec_updated_at=NOW,
        spec={"ttl_days": 30, "value_schema": {"type": "boolean"}},
    )
    return row, obs


def test_real_hotelier_claim_is_shown_and_keeps_zero_independent_confidence():
    row, obs = fixture()
    result = snapshot(row, {"o": obs}, NOW)
    assert result["value"] is True and result["confidence"] == 0 and result["status"] == "unknown"
    assert result["details"]["verification_status"] == "hotelier_attested"
    assert result["details"]["attestation_confidence"] == 0.95


@pytest.mark.parametrize("bad", ["test", "simulator", "expired", "old_spec", "wrong_unit", "wrong_type"])
def test_invalid_and_test_claims_do_not_become_attestations(bad):
    row, obs = fixture(
        actor=bad if bad in {"test", "simulator"} else "hotelier",
        version=0 if bad == "old_spec" else 1,
        age=31 if bad == "expired" else 0,
    )
    if bad == "wrong_unit":
        obs.unit_id = "another"
    if bad == "wrong_type":
        obs.value = "true"
    assert snapshot(row, {"o": obs}, NOW)["value"] is None


def test_independent_fact_is_never_overwritten_by_a_self_report():
    row, claim = fixture()
    row.status, row.value, row.confidence, row.observation_ids = "known", False, 0.8, ["o", "external"]
    external = NS(
        **{
            **vars(claim),
            "id": "external",
            "value": False,
            "method": "official_dataset",
            "source": "registry",
            "evidence": {},
        }
    )
    result = snapshot(row, {"o": claim, "external": external}, NOW)
    assert result["value"] is False and result["confidence"] == 0.8
    assert result["details"]["verification_status"] == "independently_verified"
