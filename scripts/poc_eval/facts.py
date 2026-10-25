"""Production parser + independent MCP checker, with frozen synthetic tool responses."""

from dataclasses import replace

from odin_agents.application.claim_verification import verify_claims
from odin_agents.application.hotelier_text import parse_reply
from odin_agents.application.llm_call import Budget
from odin_agents.domain.fold import Obs, fold
from poc_eval.harness import NOW, context
from poc_eval.metrics import fact_metrics, ratio


async def evaluate_claim(row):
    ctx, repo = context(row["feature_code"], row["responses"])
    if row["feature_code"] == "quiet_side":
        repo.unit = replace(repo.unit, level="facade")
    parsed = await parse_reply(ctx.llm, repo.spec, "Уточните характеристику", row["text"], Budget())
    obs = _stated_obs(row, parsed)
    repo.obs.append(obs)
    await verify_claims(ctx, repo.spec, repo.unit, [obs])
    proof = next(o for o in repo.obs if o.id == obs.id).evidence["verification"]
    independent = [o for o in repo.obs if o.method != "hotelier" and o.value is not None]
    result = fold(
        repo.obs,
        tolerance=repo.spec.value_schema.tolerance,
        ttl_days=repo.spec.ttl_days,
        trust=ctx.trust,
        now=NOW,
    )
    return {
        "id": row["id"],
        "actual": proof["status"],
        "expected": row["expected"],
        "kind": row["kind"],
        "parsed_correct": parsed["value"] == row["claim_value"],
        "proof": proof,
        "evidence_valid": all(k in proof for k in ("claim", "reason", "checked_at", "sources", "status")),
        "found_facts": len(independent),
        "correct_facts": sum(o.value == row["source_value"] for o in independent),
        "verified_facts": len(independent) if result.status == "known" else 0,
        "llm_calls": len(ctx.llm.requests),
        "mcp_calls": len(ctx.mcp.calls),
        "folded_status": result.status,
    }


async def evaluate_facts(dataset):
    rows = [await evaluate_claim(row) for row in dataset["claims"]]
    hotelness = fact_metrics(rows)
    found, correct = (
        sum(r["found_facts"] for r in rows),
        sum(r["correct_facts"] for r in rows),
    )
    hotelness.update(
        **{"Evidence validity rate": ratio(sum(r["found_facts"] for r in rows if r["evidence_valid"]), found)},
        independent_facts_found=found,
        independent_fact_precision=ratio(correct, found),
        parsed_claim_accuracy=ratio(sum(r["parsed_correct"] for r in rows), len(rows)),
        facts_in_known_values=sum(r["verified_facts"] for r in rows),
        llm_calls=sum(r["llm_calls"] for r in rows),
        mcp_calls=sum(r["mcp_calls"] for r in rows),
    )
    return {"baseline": fact_metrics(rows, baseline=True), "hotelness": hotelness}, rows


def _stated_obs(row, parsed):
    return Obs(
        row["id"],
        parsed["value"],
        "hotelier",
        "hotelier",
        0.95,
        NOW,
        parsed["details"],
        {"quote": row["text"], "answered_by": "hotelier"},
    )
