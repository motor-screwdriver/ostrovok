from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from fakes import CATALOG, spec_of
from odin_common.website_evidence import make_proof

from odin_agents.application.collect import to_observation
from odin_agents.domain.fold import Obs, fold
from odin_agents.infrastructure.files import load_trust

TEXT = "Breakfast is served daily from 7:30 to 10:30."
URL = "https://hotel.test/breakfast"
NOW = datetime(2026, 10, 25, tzinfo=UTC)


def envelope():
    origin = {"url": URL, "requested_url": URL, "website": "https://hotel.test/", "origin_verified": True}
    proof = make_proof(TEXT, TEXT, True, origin)
    return {
        "source": "hotel_website_quote",
        "method": "text_extract",
        "source_version": "fixture",
        "result": {"items": [{"feature_code": "breakfast", "value": True, "quote": TEXT}]},
        "evidence": {**origin, "document_sha256": proof["document_sha256"], "verified_claims": {"breakfast": proof}},
    }


def observation(env):
    spec = spec_of("breakfast")
    return to_observation(
        spec.tool_hints[0], 0, spec, env, unit_id="u", job_key="j", trust=load_trust(CATALOG), now=NOW
    )


def test_proof_is_required_to_raise_trust_and_original_evidence_is_kept():
    obs = observation(envelope())
    assert obs.source == "hotel_website_quote" and obs.confidence == pytest.approx(0.595)
    assert obs.evidence["quote"] == TEXT and obs.evidence["claim_validation"]["context"] == TEXT
    old = envelope()
    old.update(source="hotel_website")
    old["evidence"] = {"url": URL}
    assert observation(old).confidence == pytest.approx(0.385)


@pytest.mark.parametrize("tamper", ["missing", "url", "hash", "value"])
def test_claimed_quote_source_cannot_bypass_proof_validation(tamper):
    env = envelope()
    if tamper == "missing":
        env["evidence"].pop("verified_claims")
    elif tamper == "url":
        env["evidence"]["url"] = "https://external.test/"
    elif tamper == "hash":
        env["evidence"]["document_sha256"] = "mismatch"
    else:
        env["result"]["items"][0]["value"] = False
    with pytest.raises(ValueError, match="доказательств"):
        observation(env)


def test_same_website_categories_are_not_independent_support():
    trust = load_trust(CATALOG)
    old = Obs("old", True, "hotel_website", "text_extract", 0.385, NOW - timedelta(hours=1))
    latest = replace(old, id="new", source="hotel_website_keywords", observed_at=NOW)
    pasted = replace(latest, id="pasted", source="provided_text_keywords")
    folded = fold([old, latest, pasted], tolerance=0, ttl_days=365, trust=trust, now=NOW)
    assert folded.status == "unknown" and folded.confidence == 0
    confirmed = replace(
        latest, id="proof", source="hotel_website_quote", confidence=0.595, evidence=observation(envelope()).evidence
    )
    folded = fold([old, latest, confirmed], tolerance=0, ttl_days=365, trust=trust, now=NOW)
    assert folded.status == "unknown" and folded.confidence == 0
    assert folded.details["verification_status"] == "hotelier_attested"


def test_verified_quote_does_not_override_conflicting_independent_source():
    quote = Obs("quote", True, "hotel_website_quote", "text_extract", 0.595, NOW)
    other = Obs("osm", False, "osm", "osm_tag", 0.6, NOW)
    folded = fold([quote, other], tolerance=0, ttl_days=365, trust=load_trust(CATALOG), now=NOW)
    assert folded.status == "known" and folded.value is False and folded.confidence == 0.6
    assert not folded.has_conflict  # malformed quote without a citation proof is not usable evidence
