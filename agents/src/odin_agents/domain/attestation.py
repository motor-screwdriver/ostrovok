"""Attested information remains useful without becoming independent confidence."""

from datetime import datetime
from typing import Any

from odin_agents.domain.trust import age_days, is_expired


def statement_source(obs: Any) -> bool:
    return bool(obs.method == "hotelier" or obs.source.startswith(("hotel_website", "provided_text")))


def eligible(obs: Any, *, now: datetime, ttl_days: int, spec_version: int = 1) -> bool:
    evidence = obs.evidence
    if not statement_source(obs) or obs.value is None or is_expired(age_days(obs.observed_at, now), ttl_days):
        return False
    if evidence.get("test") or evidence.get("answered_by") in {"test", "simulator"}:
        return False
    if evidence.get("spec_compatible") is False:
        return False
    version = evidence.get("feature_spec_version", 1)
    if version != spec_version and evidence.get("spec_compatible") is not True:
        return False
    if obs.method == "hotelier":
        return bool(evidence.get("quote") or evidence.get("review"))
    return bool(
        obs.source == "hotel_website_quote"
        and evidence.get("quote")
        and evidence.get("url")
        and evidence.get("claim_validation")
    )
