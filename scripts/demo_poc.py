"""Three executable synthetic demonstrations; no network, main DB or worker."""

import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend/src"), str(ROOT / "agents/src")]
os.environ["LLM_MODE"] = "replay"
os.environ["LLM_FALLBACK_ENABLED"] = "1"

from odin_agents.infrastructure.files import load_specs  # noqa: E402
from odin_api.domain.entries import to_entry  # noqa: E402
from odin_api.domain.qu_rules import parse_rules  # noqa: E402
from odin_api.domain.scoring import partition_rank  # noqa: E402
from poc_eval.facts import evaluate_claim  # noqa: E402
from poc_eval.search import candidates  # noqa: E402


async def main():
    fixtures = ROOT / "tests/e2e/fixtures/poc"
    claims = json.loads((fixtures / "claims.json").read_text())["claims"]
    demo1 = await evaluate_claim(claims[0])
    demo2 = await evaluate_claim(claims[24])
    dataset = json.loads((fixtures / "search.json").read_text())
    hotels = [h for h in dataset["hotels"] if h["id"] in {"S00", "S03", "S06", "S09", "S15"}]
    catalog = [to_entry(s.code, s.model_dump()) for s in load_specs(ROOT / "catalog")]
    query = "Только с завтраком и только с парковкой"
    parsed = parse_rules(query, catalog, [])
    matched, pending = partition_rank(candidates(hotels), parsed, 15)
    demo3 = {
        "query": query,
        "confirmed_count": len(matched),
        "map_hotel_ids": [h.hotel_id for h in matched],
        "needs_verification_ids": [h.hotel_id for h in pending],
        "rejected": ["S00"],
    }
    assert demo1["actual"] == "conflict" and demo2["actual"] == "confirmed"
    assert len(matched) == 3 and len(pending) == 1
    print(
        json.dumps(
            {
                "data_type": "synthetic",
                "demo_1": demo1,
                "demo_2": demo2,
                "demo_3": demo3,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
