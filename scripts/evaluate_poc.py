"""Run from repo root: backend/.venv/bin/python scripts/evaluate_poc.py. Entirely offline."""

import asyncio
import hashlib
import json
import os
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend/src"), str(ROOT / "agents/src")]
os.environ["LLM_MODE"] = "replay"
os.environ["LLM_FALLBACK_ENABLED"] = "1"

from odin_common.clock import SystemClock  # noqa: E402
from poc_eval.collection import evaluate_collection  # noqa: E402
from poc_eval.facts import evaluate_facts  # noqa: E402
from poc_eval.harness import NOW  # noqa: E402
from poc_eval.report import render  # noqa: E402
from poc_eval.search import evaluate_search  # noqa: E402


def load_fixture(name):
    path = ROOT / "tests/e2e/fixtures/poc" / f"{name}.json"
    return json.loads(path.read_text()), hashlib.sha256(path.read_bytes()).hexdigest()


async def main():
    search_data, search_hash = load_fixture("search")
    claim_data, claim_hash = load_fixture("claims")
    search, search_runs = evaluate_search(search_data)
    facts, claim_runs = await evaluate_facts(claim_data)
    collection, collection_runs = await evaluate_collection(claim_data["claims"])
    result = {
        "data_type": "synthetic",
        "experiment_clock": NOW.isoformat(),
        "measured_at": SystemClock().now().isoformat(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "configuration": {
            "network": False,
            "worker": False,
            "llm": "FakeLLM/replay",
            "search_limit": 15,
            "ranking_policy": "partial matches; only explicit hard constraints filter",
            "qrels_policy": "frozen strict full-match rubric; diagnostic, not partial-relevance ground truth",
            "baseline_search_limit": 10,
            "latency_scope": "local QU + ranking; excludes HTTP/DB/LLM",
            "fixture_sha256": {"search": search_hash, "claims": claim_hash},
            "rubric": search_data["rubric"],
            "relevant_grade_min": 2,
            "zero_denominators": "null; no-relevant queries excluded from macro recall",
            "evidence_validity": "structural synthetic evidence only, not external source truth",
        },
        "search": search,
        "facts": facts,
        "collection": collection,
        "predictions": {
            "search": search_runs,
            "claims": claim_runs,
            "collection": collection_runs,
        },
    }
    save_result(result)


def save_result(result):
    (ROOT / "EVALUATION_RESULTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "EVALUATION_REPORT.md").write_text(render(result))
    print(
        json.dumps(
            {key: result[key] for key in ("search", "facts", "collection")},
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
