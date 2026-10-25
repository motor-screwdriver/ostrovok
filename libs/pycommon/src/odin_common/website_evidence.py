"""Проверяемая атрибуция цитаты к полученному тексту официального сайта."""

import hashlib
import re
from typing import Any
from urllib.parse import urlsplit

from odin_common.breakfast_claim import claim_check

QUOTE_SOURCE = "hotel_website_quote"
VALIDATOR = "breakfast_quote_v1"


def same_website(url: str, website: str) -> bool:
    try:
        actual, official = urlsplit(url), urlsplit(website if "://" in website else "https://" + website)
        hosts = [p.hostname.lower().removeprefix("www.").rstrip(".") if p.hostname else "" for p in (actual, official)]
        ports = [p.port for p in (actual, official)]
        return (
            all(p.scheme in {"http", "https"} and not p.username and not p.password for p in (actual, official))
            and bool(hosts[0])
            and hosts[0] == hosts[1]
            and all(port in (None, 80, 443) for port in ports)
        )
    except (ValueError, AttributeError):
        return False


def make_proof(text: str, quote: str, value: bool, origin: dict[str, Any]) -> dict[str, Any]:
    url, website, requested_url = origin.get("url", ""), origin.get("website", ""), origin.get("requested_url", "")
    if not same_website(url, website) or not same_website(requested_url, website):
        return {}
    status, context = claim_check(text, quote, value)
    if status != "confirmed":
        return {}
    start = text.find(quote)
    return {
        "validator": VALIDATOR,
        "feature_code": "breakfast",
        "value": value,
        "quote": quote,
        "context": context,
        "url": url,
        "website": website,
        "requested_url": requested_url,
        "quote_start": start,
        "quote_end": start + len(quote),
        "document_sha256": hashlib.sha256(text.encode()).hexdigest(),
    }


def valid_proof(proof: dict[str, Any], code: str, value: Any, quote: str, url: Any) -> bool:
    try:
        status, _ = claim_check(proof["context"], quote, value)
        return (
            code == "breakfast"
            and isinstance(value, bool)
            and proof["value"] is value
            and proof["validator"] == VALIDATOR
            and proof["feature_code"] == code
            and proof["quote"] == quote
            and proof["url"] == url
            and same_website(url, proof["website"])
            and same_website(proof["requested_url"], proof["website"])
            and status == "confirmed"
            and bool(re.fullmatch(r"[0-9a-f]{64}", proof["document_sha256"]))
            and proof["quote_start"] >= 0
            and proof["quote_end"] - proof["quote_start"] == len(quote)
        )
    except (KeyError, TypeError, ValueError, AttributeError):
        return False
