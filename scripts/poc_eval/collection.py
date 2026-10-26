"""Measure actual collect/verify/ask handlers. Done is never used as a fact-found proxy."""

import time

from odin_agents.application.collect_jobs import handle_collect, handle_verify
from odin_agents.application.hotelier_jobs import handle_ask
from odin_agents.application.ports import Job, Retry
from poc_eval.harness import context
from poc_eval.metrics import percentile, ratio


def collection_cases(claims):
    # Fixed coverage selection, independent of whether a case succeeds.
    selected = [0, 1, 13, 18, 26, 27, 28, 29, 30, 31, 32]
    return [claims[i] for i in selected]


async def run_case(row):
    ctx, repo = context(row["feature_code"], row["responses"])
    start, retries = time.perf_counter(), 0
    payload = {"unit_id": repo.unit.id, "feature_code": repo.spec.code}
    try:
        report = await handle_collect(ctx, Job(1, "collect", payload, row["id"], max_attempts=2))
    except Retry:
        retries += 1
        report = await handle_collect(ctx, Job(1, "collect", payload, row["id"], attempts=1, max_attempts=2))
    verified = await handle_verify(ctx, Job(2, "verify", payload, "verify"))
    for kind, data, key in list(repo.jobs):
        if kind == "ask_hotelier":
            await handle_ask(ctx, Job(3, kind, data, key))
    return {
        "id": row["id"],
        "report": report,
        "known": verified["status"] == "known",
        "found": any(o.value is not None for o in repo.obs),
        "mcp_calls": len(ctx.mcp.calls),
        "source_errors": ctx.mcp.failures,
        "llm_calls": len(ctx.llm.requests),
        "retries": retries,
        "questions": len(repo.questions),
        "elapsed_ms": (time.perf_counter() - start) * 1000,
    }


async def evaluate_collection(claims):
    rows = [await run_case(row) for row in collection_cases(claims)]
    found = sum(r["found"] for r in rows)
    errors = {}
    for row in rows:
        for message in row["source_errors"]:
            label = next(
                (s for s in ("HTTP 403", "HTTP 410", "quota", "connection refused") if s in message),
                "other",
            )
            errors[label] = errors.get(label, 0) + 1
    metrics = {
        "data_type": "synthetic",
        "tasks_submitted": len(rows),
        "tasks_with_non_null_observation": found,
        "observation_yield": ratio(found, len(rows)),
        "verified_task_rate": ratio(sum(r["known"] for r in rows), len(rows)),
        "verified_fraction_of_found": ratio(sum(r["known"] for r in rows), found),
        "source_failures": errors,
        "llm_calls": sum(r["llm_calls"] for r in rows),
        "retries": sum(r["retries"] for r in rows),
        "hotelier_questions": sum(r["questions"] for r in rows),
        "processing_p50_ms": percentile([r["elapsed_ms"] for r in rows], 0.5),
        "processing_p95_ms": percentile([r["elapsed_ms"] for r in rows], 0.95),
    }
    return metrics, rows
