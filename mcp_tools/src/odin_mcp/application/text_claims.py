"""Различает кандидат по словам и проверенное утверждение в тексте официального сайта."""

import hashlib
from typing import Any

from odin_common.breakfast_claim import claim_check
from odin_common.website_evidence import QUOTE_SOURCE, make_proof

from odin_mcp.application.common import envelope
from odin_mcp.domain.model import Envelope
from odin_mcp.domain.quotes import keep_verified


def extraction_result(
    items: list[dict[str, Any]],
    text: str,
    version: str,
    origin: dict[str, Any],
    evidence: dict[str, Any],
) -> Envelope:
    kept, bad_quote = keep_verified(items, text)
    proofs, accepted = {}, []
    for item in kept:
        code, value, quote = item["feature_code"], item["value"], item["quote"]
        if code == "breakfast" and isinstance(value, bool):
            status, _ = claim_check(text, quote, value)
            if status in {"wrong_value", "contradiction"}:
                continue
            if origin.get("origin_verified"):
                proof = make_proof(text, quote, value, origin)
                if proof:
                    proofs[code] = proof
        accepted.append(item)
    source = "hotel_website_keywords" if origin.get("url") else "provided_text_keywords"
    if accepted and len(proofs) == len(accepted):
        source = QUOTE_SOURCE
    dropped = len(items) - len(accepted) + evidence.pop("dropped_input", 0)
    evidence = {
        **evidence,
        **origin,
        "document_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "verified_claims": proofs,
        "dropped_bad_quote": bad_quote,
        "dropped_total": dropped,
    }
    return envelope({"items": accepted, "dropped": dropped}, source, version, "text_extract", evidence)
