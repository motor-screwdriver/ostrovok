"""Read projection for real, fresh and schema-compatible hotelier statements."""

from datetime import datetime
from typing import Any

from odin_common.feature_value import is_test_evidence, value_matches_schema


def statement_source(obs: Any) -> bool:
    return bool(obs.method == "hotelier" or obs.source.startswith(("hotel_website", "provided_text")))


def eligible(r: Any, obs: Any, now: datetime) -> bool:
    evidence = obs.evidence or {}
    if is_test_evidence(evidence) or obs.value is None or not statement_source(obs):
        return False
    schema = (r.spec or {}).get("value_schema") or {}
    if not value_matches_schema(obs.value, schema):
        return False
    if evidence.get("feature_spec_version") is not None:
        compatible = evidence["feature_spec_version"] == getattr(r, "spec_version", 1)
    else:
        compatible = obs.observed_at >= getattr(r, "spec_updated_at", obs.observed_at)
    ttl = (r.spec or {}).get("ttl_days", 0)
    expired = ttl > 0 and (now - obs.observed_at).total_seconds() > ttl * 86400
    bound = getattr(r, "unit_id", None) in (None, obs.unit_id) and obs.feature_code == r.feature_code
    concrete = (
        (evidence.get("quote") or evidence.get("review"))
        if obs.method == "hotelier"
        else (
            obs.source == "hotel_website_quote"
            and evidence.get("quote")
            and evidence.get("url")
            and evidence.get("claim_validation")
        )
    )
    return bool(compatible and not expired and bound and concrete)


def projection(r: Any, rows: list[Any], now: datetime) -> dict[str, Any] | None:
    claims = [o for o in rows if eligible(r, o, now)]
    if not claims:
        return None
    claim = max(claims, key=lambda o: (o.observed_at, str(o.id)))
    ttl = (r.spec or {}).get("ttl_days", 0)
    age = max(0.0, (now - claim.observed_at).total_seconds() / 86400)
    confidence = claim.confidence * (0.5 ** (age / ttl) if ttl > 0 else 1)
    return {
        "value": claim.value,
        "status": "unknown",
        "confidence": 0.0,
        "details": {
            **(claim.details or {}),
            "verification_status": "hotelier_attested",
            "attestation_confidence": confidence,
            "attested_at": claim.observed_at.isoformat(),
            "attestation_method": claim.method,
        },
        "observation_ids": [str(o.id) for o in rows],
    }
