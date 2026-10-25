"""Runs the real rule parser and ranker; qrels are read only after predictions."""

import time

from odin_agents.infrastructure.files import load_specs
from odin_api.domain.entries import to_entry
from odin_api.domain.models import Candidate, District, UnitValue
from odin_api.domain.qu_rules import parse_rules
from odin_api.domain.scoring import legacy_rank, partition_rank
from poc_eval.harness import ROOT
from poc_eval.metrics import search_metrics


def candidates(hotels):
    return [
        Candidate(
            h["id"],
            h["name"],
            tuple(
                UnitValue(
                    h["id"],
                    "hotel",
                    "отель",
                    code,
                    None if code in h["unknown"] else value,
                    details=h["details"].get(code, {}),
                    status="unknown" if code in h["unknown"] else "known",
                    confidence=0.8,
                    observation_ids=(f"synthetic-{h['id']}-{code}",),
                )
                for code, value in h["facts"].items()
            ),
        )
        for h in hotels
    ]


def evaluate_search(dataset):
    catalog = [to_entry(s.code, s.model_dump()) for s in load_specs(ROOT / "catalog")]
    districts = [District("d:06", "Gràcia", ("Грасия", "Грасии"))]
    runs = {"baseline": [], "hotelness": []}
    predictions = []
    for row in dataset["queries"]:
        for mode, measurements in runs.items():
            start = time.perf_counter()
            parsed = parse_rules(row["text"], catalog, districts)
            hotels = [h for h in dataset["hotels"] if not parsed.location or h["district"] == parsed.location]
            pool = candidates(hotels)
            shown, pending = (
                (legacy_rank(pool, parsed, 10), []) if mode == "baseline" else partition_rank(pool, parsed, 15)
            )
            elapsed = (time.perf_counter() - start) * 1000
            # Gold is attached to predictions only at the scoring boundary.
            measurements.append(
                {
                    "shown": [r.hotel_id for r in shown],
                    "qrels": row["qrels"],
                    "violations": row["must_violations"],
                    "latency_ms": elapsed,
                }
            )
            predictions.append(
                {
                    "query_id": row["id"],
                    "mode": mode,
                    "parsed": parsed.model_dump(),
                    "shown": [r.hotel_id for r in shown],
                    "needs_verification": [r.hotel_id for r in pending],
                    "latency_ms": elapsed,
                }
            )
    return {k: search_metrics(v) for k, v in runs.items()}, predictions
