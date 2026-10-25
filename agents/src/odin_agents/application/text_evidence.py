"""Высокое доверие text.extract требует детерминированного доказательства от MCP."""

from typing import Any

from odin_common.website_evidence import QUOTE_SOURCE, valid_proof

from odin_agents.domain.trust import METHODS


def observation_origin(
    tool: str,
    code: str,
    value: Any,
    env: dict[str, Any],
    extra: dict[str, Any],
) -> tuple[str, str]:
    source = str(env.get("source") or tool.split(".", maxsplit=1)[0])
    method = env.get("method") if env.get("method") in METHODS else "geo_compute"
    if tool != "text.extract":
        return source, str(method)
    evidence = env.get("evidence") or {}
    proof = (evidence.get("verified_claims") or {}).get(code)
    if proof:
        valid = (
            evidence.get("origin_verified") is True
            and evidence.get("document_sha256") == proof.get("document_sha256")
            and valid_proof(proof, code, value, extra.get("quote", ""), evidence.get("url"))
        )
        if not valid:
            raise ValueError("некорректное доказательство цитаты text.extract")
        extra["claim_validation"] = proof
        return QUOTE_SOURCE, "text_extract"
    if source == QUOTE_SOURCE and value is not None:
        raise ValueError("источник hotel_website_quote без доказательства")
    low_source = "hotel_website_keywords" if source.startswith("hotel_website") else "provided_text_keywords"
    return low_source, "text_extract"
