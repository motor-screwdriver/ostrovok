"""Hand-calculated metrics and denominator edge cases, independent of ranking implementation."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
from poc_eval.metrics import dcg, fact_metrics, search_metrics


def test_known_precision_recall_and_violation_denominators():
    rows = [
        {"shown": ["a", "b"], "qrels": {"a": 3, "b": 0, "c": 2}, "violations": {"a": False, "b": True}, "latency_ms": 4}
    ]
    metrics = search_metrics(rows)
    assert metrics["Precision@shown"] == 0.5 and metrics["Recall@15"] == 0.5
    assert metrics["Must-condition violation rate"] == 0.5
    assert metrics["nDCG@10"] == pytest.approx(dcg([3, 0]) / dcg([3, 2, 0]))


def test_empty_prediction_has_undefined_precision_and_zero_recall():
    metrics = search_metrics([{"shown": [], "qrels": {"a": 3}, "violations": {}, "latency_ms": 1}])
    assert metrics["Precision@shown"] is None and metrics["Recall@15"] == 0


def test_absent_conflict_predictions_have_undefined_precision_and_zero_recall():
    rows = [{"actual": "insufficient_evidence", "expected": "conflict", "evidence_valid": True}]
    metrics = fact_metrics(rows)
    assert metrics["Conflict detection precision"] is None and metrics["Conflict detection recall"] == 0
