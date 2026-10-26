"""Explicit denominators; empty predictions have undefined precision, not perfect precision."""

import math
import statistics


def ratio(num, den):
    return num / den if den else None


def percentile(values, percent):
    return sorted(values)[max(0, math.ceil(len(values) * percent) - 1)] if values else None


def dcg(grades):
    return sum((2**grade - 1) / math.log2(i + 2) for i, grade in enumerate(grades))


def search_metrics(runs):
    shown = sum(len(r["shown"]) for r in runs)
    relevant_shown = sum(sum(r["qrels"][h] >= 2 for h in r["shown"]) for r in runs)
    violations = sum(sum(r["violations"][h] for h in r["shown"]) for r in runs)
    ndcg, recalls = [], []
    for r in runs:
        ideal = dcg(sorted(r["qrels"].values(), reverse=True)[:10])
        if ideal:
            ndcg.append(dcg([r["qrels"][h] for h in r["shown"][:10]]) / ideal)
        relevant = sum(g >= 2 for g in r["qrels"].values())
        if relevant:
            recalls.append(sum(r["qrels"][h] >= 2 for h in r["shown"][:15]) / relevant)
    return {
        "queries": len(runs),
        "shown": shown,
        "relevant_shown": relevant_shown,
        "Precision@shown": ratio(relevant_shown, shown),
        "nDCG@10": statistics.mean(ndcg) if ndcg else None,
        "Recall@15": statistics.mean(recalls) if recalls else None,
        "recall_queries": len(recalls),
        "Must-condition violation rate": ratio(violations, shown),
        "must_violations": violations,
        "unknown_must_shown": sum(sum(r["qrels"][h] == 1 for h in r["shown"]) for r in runs),
        "Latency p50 ms": percentile([r["latency_ms"] for r in runs], 0.5),
        "Latency p95 ms": percentile([r["latency_ms"] for r in runs], 0.95),
    }


def fact_metrics(rows, baseline=False):
    actual = ["confirmed" if baseline else r["actual"] for r in rows]
    tp = sum(p == "conflict" and r["expected"] == "conflict" for p, r in zip(actual, rows, strict=True))
    conflicts = sum(p == "conflict" for p in actual)
    gold_conflicts = sum(r["expected"] == "conflict" for r in rows)
    accepted = sum(p == "confirmed" for p in actual)
    correct = sum(p == "confirmed" and r["expected"] == "confirmed" for p, r in zip(actual, rows, strict=True))
    unsupported = sum(r["expected"] == "insufficient_evidence" for r in rows)
    bad_accept = sum(
        p == "confirmed" and r["expected"] == "insufficient_evidence" for p, r in zip(actual, rows, strict=True)
    )
    judged = sum(
        p == "confirmed" and r["expected"] != "insufficient_evidence" for p, r in zip(actual, rows, strict=True)
    )
    return {
        "claims": len(rows),
        "Fact precision": ratio(correct, judged),
        "fact_precision_denominator": judged,
        "accepted_claims": accepted,
        "Evidence validity rate": None,
        "verification_record_validity": None if baseline else ratio(sum(r["evidence_valid"] for r in rows), len(rows)),
        "Verified coverage": 0.0 if baseline else ratio(sum(p != "insufficient_evidence" for p in actual), len(rows)),
        "Conflict detection precision": ratio(tp, conflicts),
        "Conflict detection recall": ratio(tp, gold_conflicts),
        "Unsupported claim acceptance rate": ratio(bad_accept, unsupported),
        "conflicts_found": conflicts,
        "gold_conflicts": gold_conflicts,
        "unknown_claims": sum(p == "insufficient_evidence" for p in actual),
        "correct_decisions": sum(p == r["expected"] for p, r in zip(actual, rows, strict=True)),
    }
